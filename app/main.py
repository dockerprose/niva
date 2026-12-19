from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel
from .security import encrypt_key
from .gallery import search_documents
from .pdf_job import process_pdf_bytes
app=FastAPI(title="Niva")
_docs=[]; _keys={}
class KeyIn(BaseModel): provider:str; api_key:str
@app.get("/health")
def health(): return {"status":"ok","service":"niva"}
@app.get("/auth/providers")
def providers(): return {"providers":["email","google","facebook","guest"],"auth":"supabase"}
@app.post("/settings/api-keys")
def store_key(body:KeyIn):
    _keys[body.provider]=encrypt_key(body.api_key)
    return {"provider":body.provider,"stored":True}  # key never returned
@app.get("/documents")
def gallery(q:str=""): return {"documents":search_documents(_docs,q)}
@app.post("/documents")
async def upload(file:UploadFile):
    data=await file.read()
    try: result=process_pdf_bytes(data)
    except Exception as e: raise HTTPException(400,f"PDF processing failed: {e}")
    doc={"id":str(len(_docs)+1),"title":file.filename,"spoken_name":file.filename,"pages":result["pages"],"status":result["status"],"text":" ".join(c["text"] for c in result["chunks"])[:2000]}
    _docs.append(doc); return doc
@app.post("/ask")
def ask(body:dict):
    if not body.get("document_id"): return {"mode":"normal","answer":"Normal chat mode (Phase 3 wires provider).","citations":[]}
    return {"mode":"document","answer":"Not found in your documents.","citations":[]}
