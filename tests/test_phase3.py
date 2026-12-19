from app.retrieval import ask_document, NOT_FOUND
from app.agent import ask, document_facts, AuditLog, ReminderStore, DEMO_DOCS
from app.facts import extract_facts
from app.mcp_tools import call_tool, list_tools
CHUNKS=[{"document_id":"1","page":1,"line_start":1,"line_end":2,
         "text":"Bike insurance policy expiry date is 15/03/2027. Premium Rs 4,500."},
        {"document_id":"1","page":2,"line_start":1,"line_end":2,
         "text":"Notice period is 30 days for termination."}]
def test_cited_answer_chip_from_code():
    r=ask_document("bike insurance kab expire hoga", CHUNKS)
    assert r["found"] and "[1]" in r["answer"]
    assert r["citations"][0]["page"]==1 and "15/03/2027" in r["citations"][0]["quote"]
def test_honesty_gate_not_found():
    r=ask_document("what is the capital of France", CHUNKS)
    assert r["answer"]==NOT_FOUND and r["citations"]==[]
def test_normal_chat_no_citations():
    r=ask("inheritance kya hai", provider=lambda q:"Inheritance is ...")
    assert r["mode"]=="normal" and r["citations"]==[]
def test_demo_doc_cited():
    r=ask("insurance expiry", document=DEMO_DOCS[0])
    assert r["found"] and r["citations"]
def test_facts_dates_amounts_discount():
    rows=extract_facts(CHUNKS+[{"document_id":"1","page":3,"text":"Renewal discount 10% off."}])
    kinds={r["kind"] for r in rows}
    assert {"date","amount","discount"} <= kinds
    assert all("page" in r for r in rows)
def test_reminder_needs_approval():
    store=ReminderStore(); proposed=store.propose(extract_facts(CHUNKS))
    assert proposed and proposed[0]["status"]=="proposed"
    assert store.approve(proposed[0]["id"])["status"]=="approved"
def test_mcp_set_reminder_gate_and_audit():
    audit=AuditLog(); store=ReminderStore()
    r=call_tool("set_reminder",{"reminder_id":1},reminders=store,audit=audit)
    assert r["needs_approval"] is True
    assert any(t["name"]=="ask_document" for t in list_tools())
    ask("expiry", document=DEMO_DOCS[0], audit=audit)
    assert audit.list() and audit.list()[0]["action"]=="ask"
def test_document_facts_chart():
    r=document_facts(DEMO_DOCS[0])
    assert r["chart"]["counts"]["date"]>=1 and r["reminder_proposals"]
