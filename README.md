# Niva

Private document Q&A with cited answers. Ask your PDFs, get answers with
proof — exact page, highlighted line. No proof, honest
"Not found in your documents."

All coded: own auth, own SQLite database, own storage, coded embeddings.
No external auth or database service.

## Setup

### Docker (recommended)
```bash
git clone https://github.com/dockerprose/niva.git
cd niva
cp .env.example .env
docker compose up --build -d
```
- Frontend (website): http://localhost:3000
- Backend (API): http://localhost:8000 — status there, docs at /docs

On AWS open both in the security group: 3000 and 8000. The frontend
proxies /api to the backend, so the browser only talks to port 3000.
Data (database, PDFs, generated secrets) persists in the `niva_data` volume.

One-command AWS essentials (Docker, Compose, Git, secrets, clone):
```bash
./setup-aws.sh
```

### Ollama (optional, local, no key)
```bash
docker compose --profile ollama up -d ollama
docker compose exec ollama ollama pull llama3.1
curl http://localhost:8000/settings/providers/ollama
```
Never open port 11434 to the internet; compose binds it to localhost.

### Local (without Docker)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# second terminal, frontend on its own port:
python -m http.server 3000 --directory frontend
```

### Environment
Copy `.env.example` to `.env`. Everything is optional for first run:
- `NIVA_JWT_SECRET`, `NIVA_KEY_ENCRYPTION_SECRET` — leave blank and Niva
  generates and persists them in the data volume; `setup-aws.sh` also
  generates them into `.env`. Never commit `.env`.
- `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` — optional Google login.
  Create an OAuth client in Google Cloud Console with redirect URI
  `http://<your-host>:8000/auth/oauth/google/callback`.
- `FACEBOOK_CLIENT_ID` / `FACEBOOK_CLIENT_SECRET` — optional Facebook login,
  redirect URI `http://<your-host>:8000/auth/oauth/facebook/callback`.
  Until these are set, those buttons honestly say "not configured yet".
- `SMTP_HOST` etc. — optional password-reset email.
- `NIVA_CORS_ORIGINS`, `NIVA_FRONTEND_URL` — set to your frontend origin on AWS.

## Features
- Own auth: email+password (hashed), Google, Facebook, guest; Try Demo
  with sample documents, saves nothing
- Private per-user gallery, search by spoken name ("bike insurance paper")
  or inner text; upload validation, download, delete
- Cited answers; click a chip to see the exact rendered page, highlighted
- Honesty gate: not found means not found; Hindi/Hinglish questions work
- Normal AI chat when no document is attached
- Bring your own key: Gemini (free tier), OpenAI, Claude, OpenRouter —
  per-user encrypted, masked hint, test/delete; Ollama local, no key
- Document mode sends only matching excerpts to your provider;
  citations are attached in code, never invented by the model
- Dates/amounts/discounts chart with source page; reminders only after approval
- Chat history, audit log, MCP tool surface (auth-scoped)
- 404 page: free-floating object over "forbidden", muted, no card

## Tests
```bash
python -m pytest -q
```
Unit + integration + system tests. See docs/TESTING.md.

## Docs
- docs/API.md · docs/TESTING.md · docs/DEPLOY.md · docs/DESIGN-EVALUATION.md
- SCRUM.md — sprints, mandatory security/frontend gates

## Deploy
Dockerization only; run it on AWS yourself. CI/CD and orchestration later.
