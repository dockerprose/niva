# Gemini 5-agent review (2026-12-19)

Roles: Product Manager, CEO, CTO, FDE/Developer, UI/UX. Via Gemini API.

## Common verdict
Over-scoped for a live showing; core loop works in tests but live risks remain: HTTPS/domain, real provider key call, AWS cold start, OAuth/SMTP config, SQLite concurrency, visual check.

## Fixes applied from review
- SQLite WAL + busy_timeout + synchronous=NORMAL
- Document-mode provider failure falls back to cited extract (no hard crash)
- Unconfigured Google/Facebook buttons hidden in UI (no dead-end 503 click)
- Gemini default model updated to gemini-3.5-flash-lite (old model 404 for new users)
- Demo script: docs/DEMO-SCRIPT.md (only working paths)

## Still owner/live dependent
HTTPS+domain, AWS instance start + visual check, real BYOK key smoke test, OAuth client ids, SMTP, reminder email/push.

## Product Manager

**1) Verdict**
Over-scoped resume bait. You built 8 products into one, meaning none are production-grade. For a solo live showing, it’s a single-server ticking time bomb. Drop the hubris; stabilize the core value loop immediately.

**2) Top 5 Risks/Gaps**
1. **Unverified Provider API Calls:** You mocked Gemini/OpenAI, but never tested real outbound traffic. On a live demo, a single unhandled rate limit or malformed prompt will hard-crash the LLM chain.
2. **Raw SQLite in Docker:** No WAL mode, no connection pooling config mentioned. Concurrent writes during a live demo will throw database locks.
3. **No HTTPS / Domain:** Running raw HTTP exposes JWTs in transit and triggers browser mixed-content/CORS blocks if frontend assets load insecurely.
4. **Fragile Custom Crypto/Embeddings:** Coded hashed embeddings + custom JWT revocation is high-risk surface area for zero practical gain over standard libraries.
5. **Incomplete Demo State:** OAuth returns 503 and reminders lack push/email. You will have to talk your way through half your feature list.

**3) Top 5 Fixes (Priority Order)**
1. **Test Live LLM Keys:** Hardcode a real test key for one provider (e.g., OpenRouter) and execute three live end-to-end PDF queries right now. Fix any timeout or streaming breakages.
2. **Harden SQLite:** Enable WAL mode (`PRAGMA journal_mode=WAL;`) in your startup script to prevent lock contention during live queries.
3. **Deploy Free HTTPS:** Spin up a cheap VPS or use Cloudflare Tunnels/Ngrok immediately. Never demo an auth-heavy app over raw HTTP.
4. **Mock the 503s cleanly:** For OAuth/SMTP, replace "honest 503" with sleek UI banners ("Configure in settings") so the app doesn't look broken when clicked.
5. **Freeze the Feature Branch:** Touch zero new code (no reminders, no model tuning). Spend the remaining time writing a rigid 3-minute demo script that *only* hits your 5 working paths (Upload PDF -> Vector search -> Extractive citation -> BYOK query -> Chart/Audit).

## CEO

 (custom crypto, multi-LLM BYOK, hybrid retrieval) into a fragile, single-node foundation. It will fail under live demo scrutiny because basic infrastructure and edge cases are unverified.

### 2) Top 5 Risks/Gaps
1. **Unverified Production Infrastructure:** AWS instance is stopped; no HTTPS/domain configured. Live demo over HTTP will trigger browser security blocks and CORS failures.
2. **Untested Real LLM Calls:** BYOK keys use mock verification. If Gemini/OpenAI rate-limits or throws a 400 error during the live click-through, the app will hard-crash.
3. **Single-Node SQLite Bottleneck:** Concurrent PDF parsing and vector retrieval will lock SQLite. A single heavy query will hang the UI.
4. **Broken OAuth/SMTP Fallbacks:** "Honest 503s" look like broken code to a non-technical evaluator. 
5. **No Email/Push for Reminders:** The reminder feature exists in the UI/DB, but dead-ends functionally, exposing an incomplete feature set.

### 3) Top 5 Fixes (Priority Order)
1. **Deploy to HTTPS Immediately:** Spin up the AWS instance, mount a free Let’s Encrypt SSL cert, and route NGINX properly. Fix all mixed-content and CORS errors today.
2. **Implement Hard LLM Fallbacks:** Wrap all BYOK calls in try/catch blocks. If a real provider key fails or times out, gracefully fallback to local Ollama or a hardcoded canned response instead of throwing a 500 error.
3. **Strip Unfinished Features:** Hide the reminder approval workflow and OAuth buttons entirely if they aren't fully wired. Do not invite evaluators to click dead ends.
4. **Pre-populate SQLite & Cache Embeddings:** Run the PDF upload, parsing, and embedding generation beforehand. Do not process live documents during the demo; load pre-baked state.
5. **Record a Local Video Backup:** Record a full end-to-end Loom walkthrough of the live app working. If AWS drops or SQLite locks during the live show, play the video instantly.

## CTO

**1) Verdict**
Over-scoped architecture for a solo student. You built an enterprise RAG system with custom auth, hybrid search, and multi-model BYOK, but it lacks core production essentials like HTTPS and operational resilience. Do not demo this live in its current state; it will fail on basic network security and edge cases.

**2) Top 5 Risks/Gaps**
1. **No HTTPS / Domain:** Running HTTP exposes JWT tokens and passwords in plaintext over any non-localhost network.
2. **Untested Provider Keys:** BYOK relies on mock verification; real-world API payload failures will crash the demo live.
3. **SQLite Concurrency:** A single-node SQLite instance will lock under concurrent write operations during a live presentation.
4. **Unconfigured OAuth/SMTP:** Manual owner intervention required live risks breaking core user flows if environment variables misalign.
5. **Cold Start AWS Deployment:** The stopped instance has unverified cloud configuration, Docker volumes, and port routing.

**3) Top 5 Fixes (Priority Order)**
1. **Provision HTTPS:** Deploy behind a free Let’s Encrypt SSL certificate via Certbot and Nginx immediately. 
2. **Smoke Test Live API Keys:** Write a hardcoded test script hitting live endpoints for Gemini, OpenAI, and Anthropic to guarantee BYOK payloads work outside mocks.
3. **Spin Up AWS Instance:** Boot the server today, run a full end-to-end integration test suite against the remote host, and verify Docker volume persistence.
4. **Implement Graceful Degradation for OAuth/SMTP:** If client IDs or SMTP are missing, hide those UI buttons entirely instead of throwing a 503 error during the demo.
5. **Freeze DB Writes:** Ensure your demo script operates in read-only or single-user mode to prevent SQLite locking errors during live interaction.

## Forward Deployed Engineer / Developer

**1) Verdict**
Over-engineered for a live student demo. You built an enterprise-grade monolith for a single-user showcase. The architecture is fragile because of unverified external states (OAuth, LLM APIs) and heavy features (custom embeddings, MCP) that invite live failure.

**2) Top 5 Risks/Gaps**
1. **Unverified LLM Integration:** BYOK providers are mock-verified only. Real calls to Gemini/OpenAI will fail live due to payload schema errors, token limits, or missing headers.
2. **OAuth/SMTP Configuration Trap:** Manual owner setup for OAuth/SMTP in a live environment risks hanging requests or 503 errors if environment variables miss a single string.
3. **SQLite Concurrency Bottleneck:** Docker volume SQLite with async FastAPI will lock under rapid evaluation clicks, throwing 500 errors.
4. **No HTTPS / Domain:** Running plain HTTP over a public IP breaks modern browser CORS/Cookie policies, instantly killing Google/Facebook OAuth callbacks.
5. **Cold AWS Instance:** Stopped AWS instance with untried Docker Compose setup guarantees deployment friction during a live walkthrough.

**3) Top 5 Fixes (Priority Order)**
1. **Provision HTTPS and Domain:** Put Niva behind a basic Caddy or Nginx reverse proxy with Let’s Encrypt. OAuth *will* break without secure context cookies.
2. **Execute Live BYOK API Smoke Test:** Write a script that hits real OpenAI and Anthropic endpoints using actual user keys. Fix JSON parsing and error handling for bad keys immediately.
3. **Harden OAuth Fallbacks:** If Google/Facebook client IDs are missing or fail, ensure the UI gracefully hides them instead of throwing raw 503s that confuse evaluators.
4. **Pre-warm and Seed AWS Instance:** Spin up the EC2 instance today. Run `docker compose up --build` and complete one full user journey (Signup -> Upload PDF -> RAG query -> BYOK test) to populate SQLite.
5. **Strip/Disable Dead Code Paths:** Disable

## UI/UX Engineer

**1. Verdict**
Over-scoped, fragile architecture for a live solo demo. You built enterprise plumbing (OAuth, MCP, multi-LLM encryption) while skipping core demo reliability (HTTPS, real API keys, persistent hosting). If the AWS instance drops or an OAuth redirect fails, the demo dies.

**2. Top 5 Risks/Gaps**
1. **Unverified External LLM Calls:** BYOK paths use mock-verified logic; live tokens from Gemini/OpenAI could throw unhandled 400/500 errors on stage.
2. **Missing HTTPS/Domain:** Running HTTP on an IP risks mixed-content blocking for OAuth redirects and browser security warnings.
3. **Fragile SQLite Concurrency:** Docker volume + SQLite under live multi-user test traffic risks database locks.
4. **Unconfigured OAuth/SMTP:** Manual owner setup on a live instance introduces human error before eyes land on the screen.
5. **No Visual Polish Verification:** Instance is stopped; Nginx/Vanilla UI layout shifts, font loads, or PDF bounding-box scaling are entirely unconfirmed.

**3. Top 5 Fixes (Priority Order)**
1. **Spin up AWS and enforce HTTPS:** Attach a free Let's Encrypt SSL via Certbot immediately. Fixes OAuth redirect mismatches and browser blocks.
2. **Hardcode a valid fallback LLM:** Ensure the system defaults to a working local Ollama profile or pre-loaded valid BYOK key so answers never return a provider error.
3. **Smoke-test OAuth flows end-to-end:** Pre-configure Google/Facebook client IDs *today*. Run a manual test sweep on the live domain.
4. **Stub out unbuilt features:** Hide or cleanly disable reminders (email/push) and secondary OAuth if unconfigured, rather than exposing broken buttons.
5. **Record a 60-second video backup:** Screen-record the complete happy path (PDF upload → highlight → chart → BYOK query) to play instantly if the live environment fails.

