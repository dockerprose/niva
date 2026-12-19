# API
GET /health | GET /auth/providers (email,google,facebook,guest)
POST /settings/api-keys (write-only, key never returned)
GET /documents?q= | POST /documents (PDF upload)
POST /ask {question, document_id?, demo?} cited or normal or not-found
GET /demo/documents | GET /documents/{id}/facts
GET /reminders | POST /reminders/{id}/approve
GET /audit-log | GET /mcp/tools | POST /mcp/call
