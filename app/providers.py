"""Model providers. Ollama runs as its own Docker service (see
docker-compose.yml); the API reaches it at OLLAMA_BASE_URL, so no API
key is needed for it. Other providers are bring-your-own-key."""
import os

import httpx

# trust_env=False below: Ollama is a local/Docker service, so proxy
# environment variables must not reroute or break the call.


class OllamaUnavailable(RuntimeError):
    pass


def ollama_base_url():
    return os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")


def ollama_model():
    return os.environ.get("OLLAMA_MODEL", "llama3.1")


def ollama_chat(question, base_url=None, model=None, client=None, timeout=120):
    """One normal-chat answer from the Ollama service.

    Raises OllamaUnavailable with a plain reason when the service is
    down or the model has not been pulled yet, instead of crashing.
    """
    base = (base_url or ollama_base_url()).rstrip("/")
    name = model or ollama_model()
    payload = {"model": name, "stream": False,
               "messages": [{"role": "user", "content": question}]}
    close = client is None
    client = client or httpx.Client(timeout=timeout, trust_env=False)
    try:
        resp = client.post(f"{base}/api/chat", json=payload)
    except httpx.HTTPError as exc:
        raise OllamaUnavailable(
            f"Ollama service not reachable at {base}. "
            "Start it with: docker compose up ollama") from exc
    finally:
        if close:
            client.close()
    if resp.status_code == 404:
        raise OllamaUnavailable(
            f"Model '{name}' is not pulled yet. Run: "
            f"docker compose exec ollama ollama pull {name}")
    if resp.status_code != 200:
        raise OllamaUnavailable(
            f"Ollama returned HTTP {resp.status_code} for model '{name}'.")
    answer = (resp.json().get("message") or {}).get("content", "").strip()
    if not answer:
        raise OllamaUnavailable(f"Ollama model '{name}' returned an empty answer.")
    return answer


def ollama_status(base_url=None, client=None, timeout=5):
    """Reachability + pulled models, for the settings screen."""
    base = (base_url or ollama_base_url()).rstrip("/")
    close = client is None
    client = client or httpx.Client(timeout=timeout, trust_env=False)
    try:
        resp = client.get(f"{base}/api/tags")
        resp.raise_for_status()
        models = [m.get("name") for m in resp.json().get("models", [])]
        return {"provider": "ollama", "reachable": True, "base_url": base,
                "model": ollama_model(), "models": models,
                "model_ready": ollama_model() in models}
    except httpx.HTTPError:
        return {"provider": "ollama", "reachable": False, "base_url": base,
                "model": ollama_model(), "models": [], "model_ready": False}
    finally:
        if close:
            client.close()
