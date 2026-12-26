"""Agent logic compat layer: demo docs, two modes, facts. Persistence/auth
live in main.py + db.py; this module stays pure for unit tests."""
import datetime, itertools
from .retrieval import ask_document, NOT_FOUND
from .facts import extract_facts, chart_data, propose_reminders
class AuditLog:
    def __init__(self): self.entries=[]; self._ids=itertools.count(1)
    def record(self,action,target=None,provider=None,user_id=None):
        e={"id":next(self._ids),"action":action,"target":target,"provider":provider,
           "user_id":user_id,"at":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        self.entries.append(e); return e
    def list(self,user_id=None):
        return [e for e in self.entries if user_id is None or e["user_id"]==user_id]
DEMO_DOCS=[
 {"id":"demo-1","title":"Bike Insurance Policy.pdf","spoken_name":"bike insurance paper","pages":2,"status":"ready",
  "chunks":[{"id":"demo-1-1","document_id":"demo-1","page":1,"line_start":1,"line_end":3,
             "text":"Bike insurance policy. Premium amount Rs 4,500 paid. Policy expiry date is 15/03/2027."},
            {"id":"demo-1-2","document_id":"demo-1","page":2,"line_start":1,"line_end":3,
             "text":"Renewal discount 10% off if renewed before expiry. Claim intimation within 7 days."}]},
 {"id":"demo-2","title":"Rent Agreement.pdf","spoken_name":"rent agreement","pages":1,"status":"ready",
  "chunks":[{"id":"demo-2-1","document_id":"demo-2","page":1,"line_start":1,"line_end":3,
             "text":"Rent agreement. Monthly rent Rs 12,000 due on 05/01/2027. Notice period is 30 days."}]}]
_demo_pdf_cache={}
def demo_pdf_bytes(doc):
    """Asal PDF banao demo sample text se — viewer mein wahi file khulti hai,
    koi nakli image nahi. Sample hai, isliye page par saaf likha hai."""
    if doc["id"] in _demo_pdf_cache: return _demo_pdf_cache[doc["id"]]
    try: import pymupdf as fitz
    except ImportError: import fitz
    pdf=fitz.open()
    by_page={}
    for c in doc.get("chunks",[]): by_page.setdefault(c.get("page",1),[]).append(c.get("text",""))
    for page_no in range(1,(doc.get("pages") or 1)+1):
        page=pdf.new_page()  # A4
        page.insert_text((56,64),doc.get("title","Sample document"),fontsize=17)
        page.insert_text((56,86),"Niva demo sample document — saves nothing",fontsize=10)
        body="\n\n".join(by_page.get(page_no,[])) or "Sample page."
        page.insert_textbox(fitz.Rect(56,116,539,760),body,fontsize=13,lineheight=1.7)
        page.insert_text((56,800),f"Page {page_no} of {doc.get('pages') or 1}",fontsize=10)
    data=pdf.tobytes(); _demo_pdf_cache[doc["id"]]=data; return data
class ReminderStore:
    def __init__(self): self.items=[]; self._ids=itertools.count(1)
    def propose(self,rows):
        out=[]
        for p in propose_reminders(rows):
            if any(i["label"]==p["label"] and i["remind_on"]==p["remind_on"]
                   and i.get("document_id")==p.get("document_id") for i in self.items): continue
            item={"id":next(self._ids),**p}; self.items.append(item); out.append(item)
        return out
    def approve(self,reminder_id):
        for it in self.items:
            if it["id"]==reminder_id:
                it["status"]="approved"; it["needs_approval"]=False; return it
        return None
    def list(self): return self.items
def normal_chat(question,provider=None,api_key_present=False):
    if provider is not None:
        return {"mode":"normal","answer":provider(question),"citations":[]}
    return {"mode":"normal","citations":[],
            "answer":"Add your own API key (a free Gemini key works) in API keys, or choose Ollama, to use normal chat."}
def ask(question,document=None,provider=None,api_key_present=False,audit=None,user_id=None):
    if document is None:
        result=normal_chat(question,provider=provider,api_key_present=api_key_present)
    else:
        result=ask_document(question,document.get("chunks",[]))
        result["document_id"]=document.get("id")
    if audit is not None: audit.record("ask",target=(document or {}).get("id"),user_id=user_id)
    return result
def document_facts(document):
    rows=extract_facts(document.get("chunks",[]))
    return {"document_id":document.get("id"),"chart":chart_data(rows),
            "reminder_proposals":propose_reminders(rows)}
