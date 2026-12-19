from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel
from .security import encrypt_key
from .gallery import search_documents
from .pdf_job import process_pdf_bytes
from .agent import ask as agent_ask, document_facts, AuditLog, ReminderStore, DEMO_DOCS
from .mcp_tools import list_tools, call_tool
from .providers import ollama_chat, ollama_status, OllamaUnavailable
app=FastAPI(title="Niva")
from fastapi.middleware.cors import CORSMiddleware
# Frontend runs on its own port (3000), backend on 8000 — different origin,
# same host on localhost/AWS, so CORS must allow the frontend to call us.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])
from pathlib import Path
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
_static=Path(__file__).resolve().parent.parent/"static"
if _static.exists(): app.mount("/static", StaticFiles(directory=_static), name="static")
@app.exception_handler(404)
async def not_found(request, exc):
    page=_static/"404.html"
    if page.exists(): return HTMLResponse(page.read_text(), status_code=404)
    return HTMLResponse("<h1>404 forbidden</h1>", status_code=404)
_docs=[]; _keys={}; _audit=AuditLog(); _reminders=ReminderStore()
class KeyIn(BaseModel): provider:str; api_key:str
def _public(doc): return {k:v for k,v in doc.items() if k!="chunks"}
def _find(doc_id, demo=False):
    pool=DEMO_DOCS if demo else _docs
    return next((d for d in pool if d.get("id")==str(doc_id)), None)
@app.get("/")
def root(): return {"service":"niva","status":"ok","docs":"/docs",
                    "health":"/health","demo_documents":"/demo/documents"}
@app.get("/health")
def health(): return {"status":"ok","service":"niva"}
@app.get("/settings/providers/ollama")
def ollama_provider_status(): return ollama_status()
@app.get("/auth/providers")
def providers(): return {"providers":["email","google","facebook","guest"],"auth":"supabase"}
@app.post("/settings/api-keys")
def store_key(body:KeyIn):
    _keys[body.provider]=encrypt_key(body.api_key)
    _audit.record("api_key_stored", target=body.provider)
    return {"provider":body.provider,"stored":True}  # key never returned
@app.get("/documents")
def gallery(q:str=""): return {"documents":[_public(d) for d in search_documents(_docs,q)]}
@app.post("/documents")
async def upload(file:UploadFile):
    data=await file.read()
    try: result=process_pdf_bytes(data)
    except Exception as e: raise HTTPException(400,f"PDF processing failed: {e}")
    doc_id=str(len(_docs)+1)
    chunks=[{**c,"document_id":doc_id} for c in result["chunks"]]
    doc={"id":doc_id,"title":file.filename,"spoken_name":file.filename,
         "pages":result["pages"],"status":result["status"],"chunks":chunks,
         "text":" ".join(c["text"] for c in chunks)[:2000]}
    _docs.append(doc); _audit.record("document_uploaded", target=doc_id)
    return _public(doc)
@app.post("/ask")
def ask(body:dict):
    demo=bool(body.get("demo"))
    doc=_find(body["document_id"], demo=demo) if body.get("document_id") else None
    if body.get("document_id") and doc is None:
        raise HTTPException(404,"document not found")
    # Ollama needs no key: it is fetched from its Docker service.
    # Document mode stays extractive with citations either way.
    provider = ollama_chat if body.get("provider") == "ollama" else None
    try:
        return agent_ask(body.get("question",""), document=doc,
                         provider=provider,
                         api_key_present=bool(_keys) or demo, audit=_audit)
    except OllamaUnavailable as e:
        raise HTTPException(503, str(e))
@app.get("/demo/documents")
def demo_documents(): return {"documents":[_public(d) for d in DEMO_DOCS],"saves_nothing":True}
@app.get("/documents/{doc_id}/facts")
def facts(doc_id:str, demo:bool=False):
    doc=_find(doc_id, demo=demo)
    if doc is None: raise HTTPException(404,"document not found")
    result=document_facts(doc)
    result["reminder_proposals"]=_reminders.propose(
        [r for r in result["chart"]["rows"]]) if not demo else result["reminder_proposals"]
    return result
@app.get("/reminders")
def reminders(): return {"reminders":_reminders.list()}
@app.post("/reminders/{reminder_id}/approve")
def approve_reminder(reminder_id:int):
    item=_reminders.approve(reminder_id)
    if item is None: raise HTTPException(404,"reminder not found")
    _audit.record("reminder_approved", target=str(reminder_id))
    return {"reminder":item}
@app.get("/audit-log")
def audit_log(): return {"entries":_audit.list()}
@app.get("/mcp/tools")
def mcp_tools(): return {"tools":list_tools()}
@app.post("/mcp/call")
def mcp_call(body:dict):
    return call_tool(body.get("name",""), body.get("args",{}),
                     docs=_docs, reminders=_reminders, audit=_audit)
