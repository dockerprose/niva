"""Unit tests: pure logic, no HTTP."""
from app.security import hash_password, verify_password, make_jwt, verify_jwt, encrypt_key, decrypt_key, masked_hint
from app.embeddings import embed, cosine, DIM
from app.retrieval import ask_document, NOT_FOUND, similarity, tokens
from app.facts import extract_facts, chart_data, propose_reminders
from app.gallery import search_documents
from app.pdf_job import chunk_pages, process_pdf_bytes, PdfError
from app.agent import ask, document_facts, DEMO_DOCS, ReminderStore
from tests.conftest import make_pdf
import pytest

def test_password_hashed_never_plaintext():
    h=hash_password("password123")
    assert "password123" not in h and h.startswith("pbkdf2_sha256$")
    assert verify_password("password123",h) and not verify_password("wrong",h)
def test_jwt_roundtrip_and_tamper():
    token,payload=make_jwt(7,"a@test.com")
    assert verify_jwt(token)["sub"]=="7"
    assert verify_jwt(token[:-2]+"xx") is None
    assert verify_jwt("not-a-jwt") is None
def test_key_encryption_and_hint():
    c=encrypt_key("sk-secret-1234"); assert "sk-secret" not in c
    assert decrypt_key(c)=="sk-secret-1234" and masked_hint("sk-secret-1234")=="••••1234"
def test_coded_embedding_shape_and_similarity():
    a,b=embed("bike insurance expiry"),embed("insurance expiry date")
    assert len(a)==DIM and cosine(a,b)>cosine(a,embed("quantum cooking recipe"))
def test_hindi_tokens_map():
    assert "insurance" in tokens("बीमा कब समाप्त होगा")
CHUNKS=[{"id":1,"document_id":1,"page":1,"line_start":1,"line_end":2,
         "text":"Bike insurance policy expiry date is 15/03/2027. Premium Rs 4,500."},
        {"id":2,"document_id":1,"page":2,"line_start":1,"line_end":2,
         "text":"Notice period is 30 days for termination."}]
def test_cited_answer_and_honesty():
    r=ask_document("bike insurance kab expire hoga",CHUNKS)
    assert r["found"] and "15/03/2027" in r["answer"] and r["citations"][0]["page"]==1
    r2=ask_document("what is the capital of France",CHUNKS)
    assert r2["answer"]==NOT_FOUND and r2["citations"]==[]
def test_hindi_question():
    assert ask_document("बीमा कब समाप्त होगा",CHUNKS)["found"]
def test_similarity_threshold():
    assert similarity("insurance expiry","insurance expiry date")>0.18
    assert similarity("quantum physics","insurance expiry date")<0.18
def test_facts_labels_pages_ambiguity():
    rows=extract_facts(CHUNKS+[{"document_id":1,"page":3,"text":"Renewal discount 10% off. Rent 12000 monthly."}])
    kinds={r["kind"] for r in rows}; assert {"date","amount","discount"}<=kinds
    assert all("page" in r for r in rows)
    assert chart_data(rows)["counts"]["date"]>=1
    props=propose_reminders(rows); assert props and props[0]["needs_approval"]
def test_gallery_spoken_name_ranking():
    docs=[{"title":"x.pdf","spoken_name":"rent agreement","text":""},
          {"title":"y.pdf","spoken_name":"bike insurance paper","text":""}]
    assert search_documents(docs,"bike insurance paper")[0]["spoken_name"]=="bike insurance paper"
def test_chunk_true_lines_and_overlap():
    chunks=chunk_pages(["\n".join(f"line {i} notice rent insurance" for i in range(1,40))],size=200)
    assert chunks[0]["line_start"]==1 and chunks[1]["line_start"]>1
    assert all(c["line_end"]>=c["line_start"] for c in chunks)
def test_pdf_validation():
    with pytest.raises(PdfError): process_pdf_bytes(b"not a pdf")
    with pytest.raises(PdfError): process_pdf_bytes(make_pdf(["x"]))
    ok=process_pdf_bytes(make_pdf(["Bike insurance expiry 15/03/2027 premium Rs 4500 notice",
                                   "Notice period is 30 days for termination of agreement"]))
    assert ok["pages"]==2 and ok["chunks"] and ok["chunks"][0]["bbox"]
def test_demo_and_reminder_gate():
    assert ask("insurance expiry",document=DEMO_DOCS[0])["found"]
    store=ReminderStore(); p=store.propose(extract_facts(CHUNKS))
    assert p[0]["status"]=="proposed" and store.approve(p[0]["id"])["status"]=="approved"
    assert document_facts(DEMO_DOCS[0])["chart"]["counts"]["date"]>=1
