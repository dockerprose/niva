# Deploy (Docker only — Abhi runs on AWS himself)
docker compose up --build  # api on :8000
Env: copy .env.example to .env, set NIVA_KEY_ENCRYPTION_SECRET + Supabase keys.
CI/CD and orchestration: later phase, not now (Abhi decision 2026-12-19).
