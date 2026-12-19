# Niva — Scrum (all-coded, own auth/db)

Updated 2026-12-19. Owner decision: **all coded, own auth, own database.**
No external auth/database service anywhere in product, plan or stories.

## Locked decisions
- Backend Python FastAPI :8000, frontend :3000 (nginx, /api proxy to backend).
- **Own auth:** email+password (PBKDF2-HMAC-SHA256 hashed, never plaintext),
  coded HS256 JWT, Google/Facebook OAuth code flow (owner adds client id/secret
  in .env; honest 503 until then, never fake entry), guest account, demo saves nothing.
- **Own DB:** SQLite (WAL) in Docker volume, per-user isolation enforced in
  every query by JWT subject (coded RLS-equivalent for single node).
  Tables: users, documents, chunks, messages, api_keys, reminders, audit_logs,
  revoked_tokens, password_resets. Postgres is a later scale swap, not v1.
- **Coded embeddings:** local hashed token+ngram vectors stored per chunk,
  hybrid with lexical retrieval. No model download, no API cost.
  Honest limit: weaker than a trained semantic model.
- **BYOK:** Gemini free tier first; OpenAI/Claude/OpenRouter keys per-user
  encrypted + masked hint + test/delete. Ollama local Docker profile, no key.
  Document mode sends only retrieved chunks; citations attached in code.
- Free tier: AWS free + $100 credit guard (budget alarms $10/$25/$50, stop
  idle, no GPU/ALB/NAT). Target $0 out-of-pocket while credit lasts [assumed].
- Product cut: single-document cited Q&A, proof page, dates/amounts,
  approval reminders, deletion. Defer OCR, multi-doc, teams, billing, video.

## Mandatory security gates (every story, no Done without evidence)
401 unauthenticated · second-user isolation (docs/chunks/keys/history/
reminders/audit/proof/download) · CORS restricted, never `*` · rate limits
429 · upload magic-byte/size/page validation, scanned/corrupt honest error ·
no default/placeholder secret (generated+persisted or env) · keys per-user
encrypted, masked, delete/test · audit log authenticated with user_id ·
Ollama 127.0.0.1 only · security headers · JSON API errors, no stack/debug
copy · dependency scan each sprint.

## Mandatory frontend solutions
Loading/retry/empty states, disabled-while-pending, routing URLs+titles+Back,
real auth only, session+logout, signup/forgot/show-password, 404 spec with
no white box and no public footer link, copy cleanup (30 days), a11y
(labels/focus/aria-live), invalid-state guards, API-keys saved hint/test/
delete/clear, Ollama status correct.

## Sprint 1 — Spine: own auth + isolation + gallery
- NIVA-26 Backend reachability :8000 + frontend :3000, health, proxy/CORS.
- NIVA-27 Own auth email/Google/Facebook/guest/demo, session, logout.
- NIVA-28 Per-user isolation in own DB, persistence across restart, audit.
- NIVA-29 Demo saves nothing; upload blocked in demo.
- NIVA-30 Upload/gallery: validation, spoken name, status, preview page,
  download, delete, full-text + spoken-name search.
- NIVA-31 Hardening: CORS, rate limit, secrets, per-user encrypted keys.
- NIVA-47 Sprint 1 security gate.

## Sprint 2 — Cited answers, embeddings, proof
- NIVA-32 Coded embeddings per chunk, true page/line/bbox chunking.
- NIVA-33 Live BYOK calls Gemini/OpenAI/Claude/OpenRouter + Ollama local.
- NIVA-34 Cited generation from chunks only, honesty gate, Hindi/Hinglish.
- NIVA-35 Proof page: rendered PDF page, quote highlighted, citation chips.
- NIVA-36 Search ranking + dates/amounts chart attached to document.
- NIVA-37 Ollama status/model_ready, honest 503 + pull guidance.
- NIVA-45 Sprint 2 security gate.

## Sprint 3 — Reminders, design, states, routing, 404
- NIVA-38 Reminder proposals deduped, approve/reject UI, due list.
- NIVA-39 Design parity: alive landing, avatar, paper-plane footer, panes.
- NIVA-40 Loading/error/empty/retry states everywhere.
- NIVA-41 Routing URLs, titles, Back/refresh, canonical /.
- NIVA-42 404 fixes: spec kept, JSON API errors, correct status.
- NIVA-43 API-keys panel completion, copy cleanup, accessibility.
- NIVA-44 Unit + integration + system tests, live AWS verification.
- NIVA-46 Mandatory frontend solutions gate.
- NIVA-48 Sprint 3 security gate.

## Definition of Done
Acceptance met + relevant security gate evidence + frontend checks if UI +
tests pass (real assertions) + live first-run check recorded. Gate fail =
story stays open.

## Design tools evaluation
See docs/DESIGN-EVALUATION.md (Hallmark, Astryx, 21st.dev, Hairline, Unslop:
what was applied, what was not used and why — no false claims).
