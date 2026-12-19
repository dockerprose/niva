"""Integration tests: HTTP + DB + files, auth, isolation, BYOK mocks."""
import app.main as main_module
from tests.conftest import signup, make_pdf
PDF=make_pdf(["Bike insurance policy expiry date is 15/03/2027. Premium amount Rs 4,500 paid.",
              "Renewal discount 10% off. Notice period is 30 days."])
def upload(client,h,spoken="bike insurance paper"):
    r=client.post("/documents",headers=h,files={"file":("bike.pdf",PDF,"application/pdf")},
                  data={"spoken_name":spoken})
    assert r.status_code==200, r.text; return r.json()

def test_auth_required_everywhere(client):
    for path in ("/documents","/history","/reminders","/audit-log","/settings/api-keys","/mcp/tools"):
        assert client.get(path).status_code==401, path
    assert client.post("/ask",json={"question":"hi"}).status_code==401
def test_signup_login_logout_guest(client):
    h,user=signup(client)
    assert client.get("/auth/me",headers=h).json()["user"]["email"]=="a@test.com"
    assert client.post("/auth/signup",json={"email":"a@test.com","password":"password123"}).status_code==409
    assert client.post("/auth/login",json={"email":"a@test.com","password":"wrong"}).status_code==401
    r=client.post("/auth/login",json={"email":"a@test.com","password":"password123"})
    assert r.status_code==200
    assert client.post("/auth/logout",headers=h).status_code==200
    assert client.get("/auth/me",headers=h).status_code==401
    g=client.post("/auth/guest"); assert g.status_code==200 and g.json()["user"]["provider"]=="guest"
def test_oauth_honest_when_unconfigured(client,monkeypatch):
    monkeypatch.delenv("GOOGLE_CLIENT_ID",raising=False)
    r=client.get("/auth/oauth/google/start",follow_redirects=False)
    assert r.status_code==503 and "not configured" in r.json()["detail"]
    p=client.get("/auth/providers").json()
    assert {"email","google","facebook","guest"}<=set(p["providers"]) and p["auth"]=="own"
def test_upload_search_ask_proof_facts_delete(client):
    h,_=signup(client); doc=upload(client,h)
    assert doc["spoken_name"]=="bike insurance paper" and doc["pages"]==2
    assert client.get("/documents",headers=h,params={"q":"bike insurance"}).json()["documents"]
    assert client.get(f"/documents/{doc['id']}/status",headers=h).json()["chunks"]>=2
    r=client.post("/ask",headers=h,json={"question":"insurance kab expire hoga","document_id":doc["id"]})
    assert r.json()["found"] and r.json()["citations"][0]["page"]==1
    r=client.post("/ask",headers=h,json={"question":"capital of France","document_id":doc["id"]})
    assert r.json()["answer"]=="Not found in your documents."
    page=client.get(f"/documents/{doc['id']}/page/1",headers=h,params={"quote":"expiry date is 15/03/2027"})
    assert page.status_code==200 and page.headers["content-type"]=="image/png" and len(page.content)>1000
    facts=client.get(f"/documents/{doc['id']}/facts",headers=h).json()
    assert facts["chart"]["counts"]["date"]>=1 and facts["reminder_proposals"]
    facts2=client.get(f"/documents/{doc['id']}/facts",headers=h).json()
    assert len(facts2["reminder_proposals"])==len(facts["reminder_proposals"])  # dedupe
    rid=facts["reminder_proposals"][0]["id"]
    assert client.post(f"/reminders/{rid}/approve",headers=h).json()["reminder"]["status"]=="approved"
    assert client.get("/history",headers=h).json()["messages"]
    assert client.get("/audit-log",headers=h).json()["entries"]
    assert client.delete(f"/documents/{doc['id']}",headers=h).status_code==200
    assert client.get(f"/documents/{doc['id']}",headers=h).status_code==404
def test_second_user_isolation(client):
    ha,_=signup(client,"a@test.com"); hb,_=signup(client,"b@test.com")
    doc=upload(client,ha)
    client.post("/settings/api-keys",headers=ha,json={"provider":"gemini","api_key":"key-a-123456"})
    assert client.get("/documents",headers=hb).json()["documents"]==[]
    for method,path in (("GET",f"/documents/{doc['id']}"),("GET",f"/documents/{doc['id']}/facts"),
                        ("GET",f"/documents/{doc['id']}/download"),("GET",f"/documents/{doc['id']}/page/1"),
                        ("DELETE",f"/documents/{doc['id']}")):
        assert client.request(method,path,headers=hb).status_code==404, path
    assert client.post("/ask",headers=hb,json={"question":"expiry","document_id":doc["id"]}).status_code==404
    assert client.get("/settings/api-keys",headers=hb).json()["keys"]=={}
    assert client.get("/history",headers=hb).json()["messages"]==[]
    assert client.get("/reminders",headers=hb).json()["reminders"]==[]
def test_demo_saves_nothing(client):
    assert client.get("/demo/documents").json()["saves_nothing"] is True
    r=client.post("/ask",json={"question":"notice period","document_id":"demo-2","demo":True})
    assert "30 days" in r.json()["answer"]
    h,_=signup(client)
    assert client.get("/documents",headers=h).json()["documents"]==[]
def test_upload_validation(client):
    h,_=signup(client)
    assert client.post("/documents",headers=h,files={"file":("x.pdf",b"nope","application/pdf")}).status_code==400
    scanned=make_pdf(["x"])
    assert client.post("/documents",headers=h,files={"file":("s.pdf",scanned,"application/pdf")}).status_code==400
def test_byok_keys_masked_test_delete_and_provider_ask(client,monkeypatch):
    h,_=signup(client); doc=upload(client,h)
    r=client.post("/settings/api-keys",headers=h,json={"provider":"gemini","api_key":"gemini-key-9999"})
    assert r.status_code==200 and "gemini-key" not in r.text and r.json()["hint"]=="••••9999"
    listed=client.get("/settings/api-keys",headers=h).json()
    assert listed["keys"]["gemini"]["saved"] and "gemini-key" not in str(listed)
    seen={}
    def fake_chat(provider,prompt,api_key=None,**kw):
        seen.update(provider=provider,prompt=prompt,api_key=api_key)
        return "Expiry is 15/03/2027."
    monkeypatch.setattr(main_module,"provider_chat",fake_chat)
    r=client.post("/ask",headers=h,json={"question":"expiry date","document_id":doc["id"],"provider":"gemini"})
    assert r.json()["answer"].startswith("Expiry") and r.json()["citations"]
    assert seen["api_key"]=="gemini-key-9999" and "15/03/2027" in seen["prompt"]
    assert "whole" not in seen["prompt"].lower() or "only" in seen["prompt"].lower()
    r=client.post("/ask",headers=h,json={"question":"hello","provider":"gemini"})
    assert r.json()["mode"]=="normal" and r.json()["citations"]==[]
    monkeypatch.setattr(main_module,"test_provider",lambda p,api_key=None:{"provider":p,"ok":True})
    assert client.post("/settings/api-keys/gemini/test",headers=h).json()["ok"]
    assert client.delete("/settings/api-keys/gemini",headers=h).status_code==200
    assert client.get("/settings/api-keys",headers=h).json()["keys"]=={}
def test_ollama_status_and_ask(client,monkeypatch):
    h,_=signup(client)
    monkeypatch.setattr(main_module,"ollama_status",
        lambda:{"provider":"ollama","reachable":True,"model":"llama3.1","models":["llama3.1"],
                "model_ready":True,"ready":True})
    s=client.get("/settings/providers/ollama").json()
    assert s["model_ready"] is True and s["ready"] is True
    monkeypatch.setattr(main_module,"provider_chat",lambda p,q,api_key=None:"Ollama answer")
    r=client.post("/ask",headers=h,json={"question":"hi","provider":"ollama"})
    assert r.json()["answer"]=="Ollama answer"
def test_password_reset_flow(client):
    h,user=signup(client)
    r=client.post("/auth/password-reset",json={"email":"a@test.com"})
    assert r.status_code==200 and "SMTP" in r.json()["message"] or "reset" in r.json()["message"]
    assert client.post("/auth/password-reset/confirm",
        json={"token":"bogus","password":"newpassword1"}).status_code==400
def test_mcp_scoped(client):
    h,_=signup(client); doc=upload(client,h)
    assert client.get("/mcp/tools",headers=h).status_code==200
    r=client.post("/mcp/call",headers=h,json={"name":"search_documents","args":{"q":"bike"}})
    assert r.json()["documents"]
    r=client.post("/mcp/call",headers=h,json={"name":"set_reminder","args":{}})
    assert r.json()["needs_approval"] is True
def test_unknown_api_json_404_and_headers(client):
    r=client.get("/no-such-route")
    assert r.status_code==404 and r.json()["detail"]=="Not found."
    assert r.headers.get("x-content-type-options")=="nosniff"

def test_persistence_across_restart(tmp_path):
    from fastapi.testclient import TestClient
    from app.main import create_app
    db=str(tmp_path/"p.db")
    c1=TestClient(create_app(db_path=db,data_path=str(tmp_path)))
    h,_=signup(c1); doc=upload(c1,h)
    c2=TestClient(create_app(db_path=db,data_path=str(tmp_path)))
    assert c2.get("/documents",headers=h).json()["documents"][0]["id"]==doc["id"]
def test_account_delete_removes_data(client):
    h,_=signup(client); upload(client,h)
    assert client.delete("/auth/account",headers=h).status_code==200
    assert client.get("/documents",headers=h).status_code==401
def test_cors_restricted(client):
    r=client.options("/documents",headers={"Origin":"http://evil.example",
        "Access-Control-Request-Method":"GET"})
    assert r.headers.get("access-control-allow-origin")!="*"
    assert "evil.example" not in (r.headers.get("access-control-allow-origin") or "")

def test_provider_failure_falls_back_to_cited_extract(client,monkeypatch):
    from app.providers import ProviderError
    h,_=signup(client); doc=upload(client,h)
    def boom(*a,**k): raise ProviderError("provider down")
    monkeypatch.setattr(main_module,"provider_chat",boom)
    r=client.post("/ask",headers=h,json={"question":"insurance expiry","document_id":doc["id"],"provider":"gemini"})
    assert r.status_code==200 and r.json()["found"] and r.json()["provider_error"]
