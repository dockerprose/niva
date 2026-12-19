"""MCP tool surface (stub registry; own MCP server is growth path).
set_reminder always needs approval. ask_video/summarize: video later.
"""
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
def call_tool(name, args, docs=None, reminders=None, audit=None):
    docs=docs or []
    if name=="search_documents": return {"documents":search_documents(docs, args.get("q",""))}
    if name in ("ask_document","extract_facts","summarize"):
        doc=next((d for d in docs if d.get("id")==args.get("document_id")), None)
        if doc is None: return {"error":"document not found"}
        if name=="ask_document": return ask(args.get("question",""), document=doc, audit=audit)
        if name=="extract_facts": return document_facts(doc)
        chunks=doc.get("chunks",[])
        return {"summary_points":[{"text":c["text"][:200],"page":c.get("page")} for c in chunks[:5]]}
    if name=="set_reminder":
        if not args.get("approved"): return {"status":"proposed","needs_approval":True,
                                              "message":"Reminder needs user approval first."}
        if reminders is None: return {"error":"reminder store unavailable"}
        item=reminders.approve(args.get("reminder_id"))
        return {"status":"approved","reminder":item} if item else {"error":"reminder not found"}
    if name=="ask_video": return {"error":"video phase not in v1"}
    return {"error":f"unknown tool {name}"}
