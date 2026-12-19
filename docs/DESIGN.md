# Niva — DESIGN.md

> Design system for Niva: a private PDF/video Q&A agent for one person.
> Read this before building or changing any screen. Pair file: `AGENT.md`
> (behaviour, tools, grounding rules). Product vision: `PROJECT-VISION.md`.
>
> Status: direction liked by Abhi on 2026-12-18, **not yet confirmed**.
> Do not treat any visual choice here as final until he confirms it.

## 1. Design principles

1. **A beginner understands it in one second.** Few screens, plain labels,
   one clear action per screen. If a screen needs explaining, redesign it.
2. **Classic, not AI slop.** ChatGPT/Torque-like layout. No generic
   gradients, floating orbs, glassmorphism walls, stock-photo heroes,
   or template-looking cards.
3. **Alive, not dead.** Quiet human-crafted design with subtle motion.
   Too still/subtle also fails — the page should feel made by a designer.
4. **Proof is visible.** Every answer from a document shows numbered
   citation chips; clicking a chip opens the exact page/passage.
   Design's job here is trust.
5. **Real content, never filler.** Real copy on the page now, not
   lorem ipsum to be replaced later. Screenshots show the relevant part
   large and readable — never a tiny unreadable dump.

## 2. Screens (keep to five)

| Screen | Purpose | Key rules |
|---|---|---|
| Landing | What Niva does, features | Full-width sections below hero (never one narrow centre column); creamy/warm text, not stark white; "Ask your videos" marked **Coming soon**; top nav only — no "Back to home" / Home–Next strips anywhere |
| How it works | PDF flow, point by point | Separate page; PDF only, step-by-step |
| Bring your key | Free Gemini key + OpenAI + Claude setup | Separate page; all three should work; direct/no-key answers marked **Coming soon**; do not name Ollama on the page |
| Landing buttons | Try Demo + Login | Two buttons only |
| Login | Supabase Auth: email, Google, Facebook, plus guest mode | Guest = full use without login; demo = sample documents, saves nothing |
| App | Chat + documents + proof | Fixed panes (see §4) |

Footer signature: notebook-lined paper plane resting by the dot in a big
"Niva." wordmark; it flies a smooth curved loop right off-screen,
re-enters from the left, and pauses at the dot. Approved in preview.

## 3. Visual system

- **Fonts:** Plus Jakarta Sans (headings), DM Sans (body),
  Instrument Serif italic (small accents only).
- **Colour:** monochrome warm neutrals + one accent, used only for the
  primary action and citation chips. No rainbow gradients.
- **Dark mode:** yes. **Demo mode:** yes (Try Demo button, sample documents, saves nothing) + guest mode inside login.
- **Imagery:** real product screenshots / real photos with credit.
  No generic stock, no AI-art filler.
- **Tools (only these four):** shadcn/ui as foundation, Motion for
  micro-interactions, Lenis for landing scroll, Magic UI for the hero only.
- **Avoid:** Three.js, Spline, WebGL, particles, floating AI orbs.
  Canvas only where pdf.js needs it.

## 4. App layout

- Left menu fixed. Only three regions scroll independently:
  history list, middle chat, right proof pane. The whole page never scrolls.
- Citation chips: small numbered dotted chips (1, 2, 3…) at the end of
  each claim, NotebookLM-style. Click/hover opens the full source
  passage with document name and page — complete proof, not just a number.
- Documents gallery: searchable by the name the user would say out loud
  ("bike insurance paper") and by text inside the document.
- Dates/amounts chart (pandas table) attaches to its document, each value
  shown with the item it belongs to.
- Video summary points hide their timestamp link; hover turns the cursor
  to a link arrow; click opens the video at that moment.

## 5. Motion rules

- Cursor background motion on the landing only, never inside the app.
- Cards lift slightly on hover; citation chip slides in; sidebar glides;
  page jump to proof is instant.
- Loading = text shimmer or blinking cursor, never a generic spinner wall.
- `prefers-reduced-motion` gets a fully static version.

## 6. States every screen must have

Empty (nothing uploaded yet — one clear upload action), loading,
error in plain words with a retry, and honest "Not found in your
documents" for document mode. No dead ends.

## 7. Anti-slop checklist (run on every screen)

- [ ] Message understood in one second?
- [ ] Relevant part of any photo/screenshot shown large, not dumped tiny?
- [ ] Headline hierarchy clear at a glance?
- [ ] No generic gradient / orb / stock / template card?
- [ ] A beginner can use it without being taught?
- [ ] Motion present but quiet; nothing dead, nothing circus?
- [ ] Mobile fits without horizontal scroll or clipped text?

## 8. Open decisions (Abhi's, not assumed)

- Final design confirmation (prototype liked, not confirmed).
- Accent colour final pick; logo/wordmark beyond the "Niva." footer.
- Voice input in v1 or later.

## Design plugins (Abhi ke diye, 2026-12-19 — use karne hain)
1. **Astryx** (github.com/meta/astryx) — Meta design system, 150+ React components, themes, MCP. Foundation.
2. **Hallmark** (github.com/Nutlope/hallmark) — 50 themes, taste, AI-tell check. Shuruaat mein theme chuno.
3. **21st.dev MCP** (21st.dev/mcp) — 10,000+ React/Tailwind components search/generate. Free key, 2 component/day limit.
4. **Hairline** (github.com/lucasmarkes/hairline) — cursor-reactive line figures, landing hero detail.
5. **Unslop** (github.com/heydamir/unslop) — finished screen audit, 9 passes mein slop fix. Final pass.
Order: Hallmark taste → Astryx foundation → 21st components → Hairline detail → Unslop audit.
