import httpx
import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.providers import ollama_chat, ollama_status, OllamaUnavailable


def _client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler),
                        base_url="http://ollama:11434")


def test_ollama_chat_calls_docker_service():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        return httpx.Response(200, json={
            "message": {"role": "assistant", "content": "Hello from Ollama"}})

    answer = ollama_chat("hi", base_url="http://ollama:11434",
                         client=_client(handler))
    assert answer == "Hello from Ollama"
    assert seen["url"] == "http://ollama:11434/api/chat"


def test_ollama_model_not_pulled_says_pull_command():
    client = _client(lambda r: httpx.Response(404, json={"error": "not found"}))
    with pytest.raises(OllamaUnavailable, match="ollama pull llama3.1"):
        ollama_chat("hi", base_url="http://ollama:11434", client=client)


def test_ollama_status_reports_ready_model():
    client = _client(lambda r: httpx.Response(
        200, json={"models": [{"name": "llama3.1"}]}))
    status = ollama_status(base_url="http://ollama:11434", client=client)
    assert status["reachable"] and status["model_ready"]


def test_root_is_not_the_404_page():
    resp = TestClient(main.app).get("/")
    assert resp.status_code == 200
    assert resp.json()["service"] == "niva"


def test_ask_with_ollama_provider(monkeypatch):
    monkeypatch.setattr(main, "ollama_chat", lambda q: "Ollama answer")
    resp = TestClient(main.app).post(
        "/ask", json={"question": "hi", "provider": "ollama"})
    assert resp.status_code == 200
    assert resp.json() == {"mode": "normal", "answer": "Ollama answer",
                           "citations": []}


def test_readme_env_names_match_code():
    readme = open("README.md").read()
    assert "NIVA_KEY_ENCRYPTION_SECRET" in readme
    assert "NIVA_MASTER_KEY" not in readme
    assert readme.index("## Setup") < readme.index("## Features")
