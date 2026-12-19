# Niva

Private document Q&A with cited answers. Ask your PDFs, get answers with proof — exact page, highlighted line. No proof, honest "Not found in your documents."

## Setup

### Docker (recommended)
```bash
git clone https://github.com/dockerprose/niva.git
cd niva
cp .env.example .env
docker compose up --build
```
Frontend and backend run on separate ports:
- Frontend (website): http://localhost:3000
- Backend (API): http://localhost:8000 — status there, interactive docs at
  http://localhost:8000/docs

On AWS open both in the security group: 3000 (frontend) and 8000 (backend).
The frontend calls the backend on the same host, port 8000.

Ollama runs as a Docker service and is fetched from there (no API key).
Pull the model once, then check it is ready:
```bash
docker compose exec ollama ollama pull llama3.1
curl http://localhost:8000/settings/providers/ollama
```
Normal chat uses it when the request sets `"provider": "ollama"`.
Document answers stay cited and extractive either way.

### Local (without Docker)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# in a second terminal, frontend on its own port:
python -m http.server 3000 --directory frontend
```

### Environment
Copy `.env.example` to `.env` and fill:
- `SUPABASE_URL` — your Supabase project URL
- `SUPABASE_ANON_KEY` — publishable/anon key (Settings → API Keys)
- `NIVA_KEY_ENCRYPTION_SECRET` — secret for encrypting user API keys
- `OLLAMA_MODEL` — optional, defaults to `llama3.1` (Docker sets `OLLAMA_BASE_URL` itself)

Never commit `.env`.

## Features
- Documents gallery, search by spoken name ("bike insurance paper")
- Cited answers, click chip opens exact page
- Honesty gate: not found means not found
- Normal AI chat when no document attached
- Try Demo with sample documents, guest mode, email/Google/Facebook login
- Bring your own key: Gemini, OpenAI, Claude, OpenRouter, Ollama via Docker
- Dates/amounts chart, approval-gated reminders
- 404 page with free-floating object over "forbidden"

## Docs
- docs/API.md
- docs/TESTING.md
- docs/DEPLOY.md
- docs/DESIGN.md, docs/AGENT.md, docs/PLAN.md

## Tests
```bash
pytest -q
```
34 tests pass.

## Deploy
Dockerization only. Run on AWS yourself:
```bash
cp .env.example .env && docker compose up --build -d
```
CI/CD and orchestration later.
