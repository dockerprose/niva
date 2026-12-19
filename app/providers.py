"""BYOK providers: Gemini (free tier), OpenAI, Claude, OpenRouter, Ollama local.
Only retrieved chunks are sent in document mode (enforced by caller prompt)."""
import os
import httpx
class ProviderError(RuntimeError): pass
class OllamaUnavailable(ProviderError): pass
PROVIDERS=("gemini","openai","claude","openrouter","ollama")
MODELS={"gemini":os.environ.get("GEMINI_MODEL","gemini-3.5-flash-lite"),
 "openai":os.environ.get("OPENAI_MODEL","gpt-4o-mini"),
 "claude":os.environ.get("CLAUDE_MODEL","claude-3-5-haiku-latest"),
 "openrouter":os.environ.get("OPENROUTER_MODEL","openai/gpt-4o-mini")}
def ollama_base_url(): return os.environ.get("OLLAMA_BASE_URL","http://localhost:11434").rstrip("/")
def ollama_model(): return os.environ.get("OLLAMA_MODEL","llama3.1")
def _client(client,timeout):
    return client or httpx.Client(timeout=timeout,trust_env=False)
def ollama_chat(question,base_url=None,model=None,client=None,timeout=120):
    base=(base_url or ollama_base_url()).rstrip("/"); name=model or ollama_model()
    close=client is None; client=_client(client,timeout)
    try:
        resp=client.post(f"{base}/api/chat",json={"model":name,"stream":False,
            "messages":[{"role":"user","content":question}]})
    except httpx.HTTPError as exc:
        raise OllamaUnavailable(f"Ollama is not reachable. Start it with: docker compose --profile ollama up ollama") from exc
    finally:
        if close: client.close()
    if resp.status_code==404:
        raise OllamaUnavailable(f"Model '{name}' is not pulled yet. Run: docker compose exec ollama ollama pull {name}")
    if resp.status_code!=200:
        raise OllamaUnavailable(f"Ollama returned HTTP {resp.status_code} for model '{name}'.")
    answer=(resp.json().get("message") or {}).get("content","").strip()
    if not answer: raise OllamaUnavailable(f"Ollama model '{name}' returned an empty answer.")
    return answer
def ollama_status(base_url=None,client=None,timeout=5):
    base=(base_url or ollama_base_url()).rstrip("/")
    close=client is None; client=_client(client,timeout)
    try:
        resp=client.get(f"{base}/api/tags"); resp.raise_for_status()
        models=[m.get("name") for m in resp.json().get("models",[])]
        ready=ollama_model() in models
        return {"provider":"ollama","reachable":True,"base_url":base,"model":ollama_model(),
                "models":models,"model_ready":ready,"ready":ready}
    except httpx.HTTPError:
        return {"provider":"ollama","reachable":False,"base_url":base,"model":ollama_model(),
                "models":[],"model_ready":False,"ready":False}
    finally:
        if close: client.close()

def provider_chat(provider,prompt,api_key=None,client=None,timeout=60):
    provider=(provider or "").lower()
    if provider=="ollama": return ollama_chat(prompt,client=client)
    if provider not in MODELS: raise ProviderError(f"Unknown provider '{provider}'.")
    if not api_key: raise ProviderError(f"Add your {provider} API key in API keys first, or choose Ollama.")
    close=client is None; client=_client(client,timeout)
    try:
        if provider=="gemini":
            r=client.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELS['gemini']}:generateContent",
                headers={"x-goog-api-key":api_key},
                json={"contents":[{"parts":[{"text":prompt}]}]})
            _raise(r,provider)
            parts=r.json()["candidates"][0]["content"]["parts"]
            return "".join(p.get("text","") for p in parts).strip()
        if provider=="claude":
            r=client.post("https://api.anthropic.com/v1/messages",
                headers={"x-api-key":api_key,"anthropic-version":"2023-06-01"},
                json={"model":MODELS["claude"],"max_tokens":1024,
                      "messages":[{"role":"user","content":prompt}]})
            _raise(r,provider)
            return "".join(b.get("text","") for b in r.json().get("content",[])).strip()
        base="https://api.openai.com/v1" if provider=="openai" else "https://openrouter.ai/api/v1"
        r=client.post(f"{base}/chat/completions",
            headers={"Authorization":f"Bearer {api_key}"},
            json={"model":MODELS[provider],"messages":[{"role":"user","content":prompt}]})
        _raise(r,provider)
        return r.json()["choices"][0]["message"]["content"].strip()
    except ProviderError: raise
    except httpx.HTTPError as exc:
        raise ProviderError(f"Could not reach {provider}. Check your connection and try again.") from exc
    except (KeyError,IndexError,TypeError,ValueError) as exc:
        raise ProviderError(f"{provider} returned an unexpected response.") from exc
    finally:
        if close: client.close()
def _raise(r,provider):
    if r.status_code in (401,403):
        raise ProviderError(f"Your {provider} API key was rejected. Check it in API keys.")
    if r.status_code==429:
        raise ProviderError(f"{provider} rate limit hit. Wait a minute and try again.")
    if r.status_code!=200:
        raise ProviderError(f"{provider} returned HTTP {r.status_code}.")
def test_provider(provider,api_key=None,client=None):
    if provider=="ollama":
        s=ollama_status(client=client); return {"provider":provider,"ok":bool(s["model_ready"]),**s}
    answer=provider_chat(provider,"Reply with exactly: ok",api_key=api_key,client=client,timeout=30)
    return {"provider":provider,"ok":bool(answer)}
