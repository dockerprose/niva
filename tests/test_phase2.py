from app.security import encrypt_key, decrypt_key
from app.gallery import search_documents
from app.pdf_job import chunk_pages
def test_byok_encrypted_roundtrip():
    c=encrypt_key("sk-secret"); assert "sk-secret" not in c; assert decrypt_key(c)=="sk-secret"
def test_gallery_spoken_name():
    docs=[{"title":"policy.pdf","spoken_name":"bike insurance paper"},{"title":"rent.pdf","spoken_name":"rent agreement"}]
    assert search_documents(docs,"bike insurance")[0]["spoken_name"]=="bike insurance paper"
def test_chunks_keep_page():
    chunks=chunk_pages(["hello world","notice period 30 days"])
    assert chunks[1]["page"]==2
