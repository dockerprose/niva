import httpx, pytest
from app.providers import ollama_chat, ollama_status, provider_chat, OllamaUnavailable, ProviderError
def _client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler),base_url="http://x")
def test_ollama_chat_calls_docker_service():
    seen={}
    def handler(request):
        seen["url"]=str(request.url)
        return httpx.Response(200,json={"message":{"content":"Hello from Ollama"}})
    assert ollama_chat("hi",base_url="http://ollama:11434",client=_client(handler))=="Hello from Ollama"
    assert seen["url"]=="http://ollama:11434/api/chat"
def test_ollama_model_not_pulled():
    client=_client(lambda r:httpx.Response(404,json={"error":"not found"}))
    with pytest.raises(OllamaUnavailable,match="ollama pull"):
        ollama_chat("hi",base_url="http://ollama:11434",client=client)
def test_ollama_status_ready():
    client=_client(lambda r:httpx.Response(200,json={"models":[{"name":"llama3.1"}]}))
    s=ollama_status(base_url="http://ollama:11434",client=client)
    assert s["reachable"] and s["model_ready"] and s["ready"]
def test_gemini_byok_call_shape():
    seen={}
    def handler(request):
        seen["key"]=request.headers.get("x-goog-api-key"); seen["url"]=str(request.url)
        return httpx.Response(200,json={"candidates":[{"content":{"parts":[{"text":"ok answer"}]}}]})
    assert provider_chat("gemini","hi",api_key="k123",client=_client(handler))=="ok answer"
    assert seen["key"]=="k123" and "generateContent" in seen["url"]
def test_provider_missing_and_bad_key():
    with pytest.raises(ProviderError,match="Add your gemini"):
        provider_chat("gemini","hi",api_key=None)
    client=_client(lambda r:httpx.Response(401,json={}))
    with pytest.raises(ProviderError,match="rejected"):
        provider_chat("openai","hi",api_key="bad",client=client)
