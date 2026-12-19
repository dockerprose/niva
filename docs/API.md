# API (backend :8000, frontend :3000 via /api proxy)
Public: GET / · GET /health · GET /auth/providers · POST /auth/signup|login|guest
· POST /auth/password-reset(+/confirm) · GET /auth/oauth/{google,facebook}/start|callback
· GET /demo/documents · GET /demo/documents/{id}/facts · POST /ask {demo:true}
Auth (Bearer JWT from own auth): GET /auth/me · POST /auth/logout · DELETE /auth/account
· GET/POST /documents (spoken_name form field) · GET/DELETE /documents/{id}
· GET /documents/{id}/status|download|facts · GET /documents/{id}/page/{n}?quote=
· POST /ask {question, document_id?, provider?} cited / normal / honest not-found
· GET /history · GET/POST/DELETE /settings/api-keys[/{provider}[/test]]
· GET /settings/providers/ollama · GET /reminders[/due] · POST /reminders/{id}/approve|reject
· GET /audit-log · GET /mcp/tools · POST /mcp/call
Errors: JSON {detail}; 401 unauthenticated, 404 other-user/missing, 413 too large, 429 rate limit.
