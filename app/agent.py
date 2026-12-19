"""Niva agent: two modes, demo mode, approval reminders, audit log."""
import datetime, itertools
from .retrieval import ask_document, NOT_FOUND
from .facts import extract_facts, chart_data, propose_reminders

class AuditLog:
    def __init__(self): self.entries=[]; self._ids=itertools.count(1)
    def record(self, action, target=None, provider=None, user_id=None):
        e={"id":next(self._ids),"action":action,"target":target,"provider":provider,
           "user_id":user_id,"at":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        self.entries.append(e); return e
    def list(self, user_id=None):
        return [e for e in self.entries if user_id is None or e["user_id"]==user_id]

DEMO_DOCS=[{"id":"demo-1","title":"Bike Insurance Policy.pdf","spoken_name":"bike insurance paper",
            "pages":2,"status":"ready",
            "chunks":[{"document_id":"demo-1","page":1,"line_start":1,"line_end":3,
                       "text":"Bike insurance policy. Premium amount Rs 4,500 paid. Policy expiry date is 15/03/2027."},
                      {"document_id":"demo-1","page":2,"line_start":1,"line_end":3,
                       "text":"Renewal discount 10% off if renewed before expiry. Claim intimation within 7 days."}]},
           {"id":"demo-2","title":"Rent Agreement.pdf","spoken_name":"rent agreement",
            "pages":1,"status":"ready",
            "chunks":[{"document_id":"demo-2","page":1,"line_start":1,"line_end":3,
                       "text":"Rent agreement. Monthly rent Rs 12,000 due on 05/01/2027. Notice period is 30 days."}]}]

class ReminderStore:
    """Approval gate: proposed -> approved only by explicit user action."""
    def __init__(self): self.items=[]; self._ids=itertools.count(1)
    def propose(self, rows):
        out=[]
        for p in propose_reminders(rows):
            item={"id":next(self._ids),**p}; self.items.append(item); out.append(item)
        return out
    def approve(self, reminder_id):
        for it in self.items:
            if it["id"]==reminder_id:
                it["status"]="approved"; it["needs_approval"]=False; return it
        return None
    def list(self): return self.items

def normal_chat(question, provider=None, api_key_present=False):
    """No document attached: general chat, no citations.
    Provider call is injected (BYOK); without a key we say so plainly."""
    if provider is not None:
        return {"mode":"normal","answer":provider(question),"citations":[]}
    if not api_key_present:
        return {"mode":"normal","citations":[],
                "answer":"Connect your own API key (free Gemini key works) in Settings to use normal chat. Document answers need a key too, and only matching text pieces are sent to your provider."}
    return {"mode":"normal","answer":"Provider configured; live call wired in deployment.","citations":[]}

def ask(question, document=None, provider=None, api_key_present=False, audit=None, user_id=None):
    if document is None:
        result=normal_chat(question, provider=provider, api_key_present=api_key_present)
    else:
        result=ask_document(question, document.get("chunks",[]))
        result["document_id"]=document.get("id")
    if audit is not None:
        audit.record("ask", target=(document or {}).get("id"), user_id=user_id)
    return result

def document_facts(document):
    rows=extract_facts(document.get("chunks",[]))
    return {"document_id":document.get("id"),"chart":chart_data(rows),
            "reminder_proposals":propose_reminders(rows)}
