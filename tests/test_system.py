"""System tests: real uvicorn process + frontend files + static checks."""
import os, socket, subprocess, sys, time
import httpx, pytest
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _free_port():
    s=socket.socket(); s.bind(("127.0.0.1",0)); p=s.getsockname()[1]; s.close(); return p
@pytest.fixture(scope="module")
def server(tmp_path_factory):
    tmp=tmp_path_factory.mktemp("niva-system"); port=_free_port()
    env={**os.environ,"NIVA_DATA_DIR":str(tmp),"NIVA_DB_PATH":str(tmp/"sys.db"),
         "NIVA_PBKDF2_ITERATIONS":"1000","PYTHONPATH":ROOT}
    proc=subprocess.Popen([sys.executable,"-m","uvicorn","app.main:app",
        "--host","127.0.0.1","--port",str(port)],cwd=ROOT,env=env,
        stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    base=f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            try:
                if httpx.get(base+"/health",timeout=2,trust_env=False).status_code==200: break
            except Exception: time.sleep(0.5)
        else: raise RuntimeError("server did not start")
        yield base
    finally:
        proc.terminate()
        try: proc.wait(timeout=10)
        except Exception: proc.kill()
def test_system_full_journey(server):
    from tests.conftest import make_pdf
    c=httpx.Client(base_url=server,timeout=30,trust_env=False)
    assert c.get("/").json()["service"]=="niva"
    assert c.get("/documents").status_code==401
    r=c.post("/auth/signup",json={"email":"sys@test.com","password":"password123"})
    assert r.status_code==200; h={"Authorization":"Bearer "+r.json()["token"]}
    pdf=make_pdf(["Bike insurance expiry date is 15/03/2027. Premium Rs 4,500.",
                  "Notice period is 30 days."])
    r=c.post("/documents",headers=h,files={"file":("bike.pdf",pdf,"application/pdf")},
             data={"spoken_name":"bike insurance paper"})
    assert r.status_code==200; doc=r.json()
    r=c.post("/ask",headers=h,json={"question":"insurance expiry","document_id":doc["id"]})
    assert r.json()["found"] and r.json()["citations"]
    assert c.get(f"/documents/{doc['id']}/page/1",headers=h).status_code==200
    assert c.post("/ask",json={"question":"notice","document_id":"demo-2","demo":True}).json()["found"]
def test_frontend_static_contract():
    html=open(os.path.join(ROOT,"frontend/index.html")).read()
    js=open(os.path.join(ROOT,"frontend/app.js")).read()
    for needle in ("Try Demo","Login","Gemini API key" ,"30 days","API keys"):
        assert needle in html or needle in js, needle
    assert "two months" not in html
    assert "404 page" not in html
    assert "data-oauth" in html and "enterApp(false" not in js  # no fake login
    # Ollama hosted app mein nahi: app view mein option nahi, sach wala note hai.
    app_section=html[html.index('id="view-app"'):html.index('id="view-keys"')]
    assert 'value="ollama"' not in app_section
    assert "Ollama yahan nahi chalta" in js and "GitHub repo" in js
    assert "proof-open" in js and 'id="new-chat"' in html and 'id="provider"' in html
    assert "supa"+"base" not in (html+js).lower()
def test_no_external_auth_db_references():
    bad="supa"+"base"
    for base,_,files in os.walk(ROOT):
        if "__pycache__" in base or ".pytest" in base: continue
        for f in files:
            if f.endswith((".py",".md",".html",".js",".css",".yml",".sh",".example",".txt")):
                text=open(os.path.join(base,f),errors="ignore").read().lower()
                assert bad not in text, os.path.join(base,f)

def test_rate_limit_429(tmp_path,monkeypatch):
    monkeypatch.delenv("NIVA_DISABLE_RATE_LIMIT",raising=False)
    monkeypatch.setenv("NIVA_DISABLE_RATE_LIMIT","0")
    from fastapi.testclient import TestClient
    from app.main import create_app
    c=TestClient(create_app(db_path=str(tmp_path/"r.db"),data_path=str(tmp_path)))
    codes=[c.post("/auth/login",json={"email":"x@test.com","password":"nope"}).status_code
           for _ in range(25)]
    assert 429 in codes
