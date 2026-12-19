import os, sys
os.environ.setdefault("NIVA_PBKDF2_ITERATIONS","1000")
os.environ.setdefault("NIVA_DISABLE_RATE_LIMIT","1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from fastapi.testclient import TestClient
from app.main import create_app

@pytest.fixture()
def client(tmp_path):
    app=create_app(db_path=str(tmp_path/"test.db"), data_path=str(tmp_path))
    return TestClient(app)

def signup(client,email="a@test.com",password="password123"):
    r=client.post("/auth/signup",json={"email":email,"password":password})
    assert r.status_code==200, r.text
    return {"Authorization":"Bearer "+r.json()["token"]}, r.json()["user"]

def make_pdf(pages):
    try: import pymupdf as fitz
    except ImportError: import fitz
    doc=fitz.open()
    for text in pages:
        page=doc.new_page(); page.insert_text((72,72),text)
    return doc.tobytes()
