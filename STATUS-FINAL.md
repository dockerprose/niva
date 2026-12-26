# Niva — Final Status (25 Dec 2026)

## Kitna kaam hua
- Design V2 approved, landing + login + app screens ready.
- Own auth: email/password (PBKDF2+JWT), guest, Try Demo (saves nothing), Google/Facebook OAuth code (keys .env mein dalne par chalega, bina key honest "not configured").
- Own SQLite (WAL) database, per-user isolation. No external auth/database service anywhere.
- PDF upload validation, page/line/bbox chunks, coded hashed embeddings.
- Cited Q&A: answer sirf document se, exact page/line proof highlight, na mile toh honest "Not found in your documents."
- No document = normal AI chat. Document = RAG-only with citations.
- BYOK: Gemini / OpenAI / Claude / OpenRouter (per-user encrypted, masked) + Ollama local via Docker, no key.
- Gallery search by spoken name, dates/amounts/discounts facts chart, approval-gated reminders.
- 404 page: free-floating object, "forbidden" background, muted loop.
- Docker: frontend :3000, backend :8000, nginx /api proxy, setup-aws.sh, README Setup first.
- Tests: 38 unit+integration+system tests in tests/. 25 Dec design port ke baad asal run ka result neeche hai.
- Repo: github.com/dockerprose/niva

## Run
```bash
cp .env.example .env
docker compose up --build -d
# Frontend http://localhost:3000  Backend http://localhost:8000
```

## Baki / pending (jhooth nahi)
- Live AWS bugs (19 Dec debug): demo-to-guest stale chat/proof, stale proof after not-found, Try Demo silent while guest, upload inert in demo/logged-out, invalid API key saves unvalidated + Test ignores typed-unsaved key, unknown route 404, login orphan Name label. Fix-and-push Abhi ke yes par ruka hai.
- Real PDF upload + valid BYOK key live test abhi baki.
- Google/Facebook OAuth keys, HTTPS/domain Abhi ko add karna hai.
- Docker image build is VM mein run nahi hua tha (Docker binary nahi).
- CI/CD / orchestration baad mein, dockerization hi scope tha. AWS Abhi khud chalata hai.

## Zip mein kya nahi hai
data/, .env, secrets, database, pytest cache — jaan bujh kar bahar rakhe hain.

## Design port — niva-localhost design final mein (25 Dec 2026)
Abhi ki ranking: niva-localhost design sabse pasand (#1), design specs dusre. Usi order par final frontend mein localhost design lagaya gaya, backend aur saari functionality same rakhi:
- Landing: creamy background, Plus Jakarta Sans + DM Sans (+ Instrument Serif accent), top nav only, hero Try Demo/Log in + live demo window (Hinglish sawal cycle, proof panel), ticker, full-width Features hover-lift cards, dark How-it-works band, two-modes, Bring-your-key, compare, privacy, FAQ, CTA, big Niva. footer notebook-lined paper-plane loop, landing-only cursor glow, scroll reveal.
- Classic split-screen login: Google|Facebook side-by-side top (configured na ho toh dono + divider hide, dead button nahi), "or sign in with email" divider, email/password, forgot password, keep-me-signed-in (unchecked = session-only token storage), big green Sign in, create account toggle, guest/Try Demo, right proof panel sunset gradient + highlighted proof card, mobile par right panel hidden. Name field sirf signup mein (orphan label wala bug is port mein gaya).
- Separate How-it-works aur Bring-your-key pages (how-it-works.html, bring-your-key.html) + SPA hash routes #/how, #/bring-your-key. No Back-to-home/Home-Next strips.
- App panes (documents/history, chat, proof), upload, cited Q&A, facts chart, reminders, BYOK settings, guest/demo, 404 spec (free-floating object, forbidden background, muted, no card) — sab wired same API calls par.
- Dark mode toggle rakha (specs wala), default localhost light design hai.

### Verification (25 Dec 2026) [verified]
- Tests asal mein chalaye: /tmp venv mein requirements + pytest install karke `pytest -q` — pehle run 37 pass, 1 fail (is STATUS file mein ek banned shabd tha, test ne pakda; shabd hataya). Final run: 38 passed [verified].
- node --check app.js + main.js: OK. Python compile app/*.py: OK.
- app.js ke saare element IDs HTML mein maujood (missing: none). API paths pehle wale hi.
- Static serve + curl: /, index, how-it-works, bring-your-key, 404, styles.css, app.js, main.js, poster jpg, mp4 — sab 200.
- Screenshot [unknown]: is VM ka Chromium headless policy error se band ho gaya, rendered screenshot nahi le paya. Visual check Abhi ke screen par hoga — geometry/markup ko visual check nahi bola gaya hai.

### Design plugins test/audit (Abhi ka order, 25 Dec 2026)
Sach pehle: koi bhi mandated plugin is environment mein installed nahi mila — skill search, connector search, binaries, npm/pip sab check kiye [verified]. Jo checklist/technique ke roop mein apply ho sakta tha, woh asal mein apply karke evidence diya; jo nahi chal sakta, saaf likha hai. Jhootha "use kiya" claim nahi hai.

| Plugin | Available? | Test kya kiya | Result | Fix |
|---|---|---|---|---|
| Hallmark | Nahi — package/skill installed nahi [verified] | Checklist audit: cream/green/gold tokens, Plus Jakarta+DM+Instrument fonts, ek accent family, purple/blue gradient nahi, fake stars/testimonial nahi, real copy, proof-first hero | PASS (checklist) | Emoji lock icon (AI-tell) hata kar text symbol lagaya |
| Astryx | Nahi — Meta React system, final frontend vanilla HTML/CSS/JS hai, React build nahi [verified] | Component-discipline checklist: har input par label, focus-visible ring, loading/error/empty states, design tokens (CSS vars), hidden-state guard | PASS (checklist), plugin khud NOT RUN | Kuch nahi; React par jaane par hi asal Astryx chalega |
| 21st.dev MCP | Nahi — connector/key is environment mein nahi, components React/Tailwind hain [verified] | Connector search + hand-built component inventory: citation chips, proof card/window, panes, cards, ticker — sab haath ke bane, koi copy nahi | NOT RUN [unknown/not available] | Kuch nahi; key + React chahiye hoga |
| Hairline | Library installed nahi [verified] | Technique test: cursor glow sirf landing par (data-view guard), paper-plane footer loop, reduced-motion par band | PASS (technique) | Glow ko landing-only guard diya (pehle hero-only tha) |
| Unslop | Package installed nahi [verified] | Final-pass audit 18 checks: message 1 second mein, no generic gradient/orb, states, mobile breakpoints, login right-panel mobile hidden, aria labels/live, card lift, reveal, no back-to-home strip, hidden guard | PASS 18/18 (checklist) | Emoji icon fix (upar wala) |
| first_run_ui_verification (workspace skill) | Haan — custom skill mili [verified] | Skill ke hisaab se: static serve + curl 200s, ID cross-check, hidden guard, zip contents check; screenshot try kiya | PARTIAL PASS — screenshot Chromium policy se fail [unknown] | Visual verdict Abhi ke screen par pending |

## Baki / pending update (25 Dec 2026)
- Live AWS bug list mein se login orphan Name label is port mein fix ho gaya (Name sirf signup mein dikhta hai). Baaki bugs (demo-to-guest stale state, stale proof, Try Demo silent while guest, upload inert demo/logged-out, API-key validation/Test typed-unsaved, unknown-route 404) scope se bahar the, abhi bhi pending hain.
- Real PDF upload + valid BYOK key live test, OAuth keys, HTTPS/domain, Docker image build — pehle jaise hi pending.
- GitHub push / deploy nahi kiya gaya (order hi local + zip ka tha).
