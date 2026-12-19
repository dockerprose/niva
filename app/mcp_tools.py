"""MCP tool surface (registry; standalone MCP server is growth path).
Called only with the authenticated user's own documents."""
from .gallery import search_documents
from .agent import ask, document_facts
TOOLS={
 "search_documents":{"approval":False,"description":"Find in gallery by spoken name or inner text"},
 "ask_document":{"approval":False,"description":"Cited Q&A over a PDF, page proof per claim"},
 "ask_video":{"approval":False,"description":"Timestamp Q&A (video phase, not v1)","available":False},
 "summarize":{"approval":False,"description":"Summary with page links"},
 "extract_facts":{"approval":False,"description":"Dates/amounts/discounts chart data"},
 "set_reminder":{"approval":True,"description":"Create reminder only after user approval"},
}
def list_tools(): return [{"name":k,**v} for k,v in TOOLS.items()]
def call_tool(name,args,docs=None,reminders=None,audit=None):
    docs=docs or []; args=args or {}
    if name=="search_documents":
        found=search_documents(docs,args.get("q",""))
        return {"documents":[{k:d.get(k) for k in ("id","title","spoken_name","pages","status")} for d in found]}
    if name in ("ask_document","extract_facts","summarize"):
        doc=next((d for d in docs if str(d.get("id"))==str(args.get("document_id"))),None)
        if doc is None: return {"error":"document not found"}
        if name=="ask_document": return ask(args.get("question",""),document=doc,audit=audit)
        if name=="extract_facts": return document_facts(doc)
        return {"summary_points":[{"text":c["text"][:200],"page":c.get("page")} for c in doc.get("chunks",[])[:5]]}
    if name=="set_reminder":
        if not args.get("approved"):
            return {"status":"proposed","needs_approval":True,"message":"Reminder needs user approval first."}
        if reminders is None: return {"error":"approve reminders via POST /reminders/{id}/approve"}
        item=reminders.approve(args.get("reminder_id"))
        return {"status":"approved","reminder":item} if item else {"error":"reminder not found"}
    if name=="ask_video": return {"error":"video phase not in v1"}
    return {"error":f"unknown tool {name}"}
