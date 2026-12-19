# Testing
Run: python -m pytest -q
- tests/test_unit.py — passwords/JWT/keys, coded embeddings, retrieval/Hindi,
  facts, gallery, chunk lines/bbox, PDF validation, demo/reminders.
- tests/test_integration.py — HTTP+DB+files: auth required, signup/login/
  logout/guest, OAuth honest-503, upload/search/ask/proof/facts/reminders,
  second-user isolation, demo saves nothing, BYOK mocks, Ollama status, MCP.
- tests/test_providers.py — Ollama + Gemini/OpenAI call shapes with mock transport.
- tests/test_system.py — real uvicorn process journey + frontend contract +
  no external auth/db references anywhere in repo.
Live still required: AWS first run desktop+mobile, real Gemini key call,
real Google/Facebook OAuth after owner adds client ids, Ollama model pull.
