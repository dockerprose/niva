# Niva — AGENT.md (Agentic AI)

> Behaviour spec for the Niva agent: what it does, which tools it may use,
> when it must stop and ask, and how we prove it works.
> Pair file: `DESIGN.md` (screens, visual system). Vision: `PROJECT-VISION.md`.
>
> Niva is an agent, not just a chatbot: it reads the user's private
> documents, answers with proof, extracts dates/amounts, sets reminders
> after approval, and does heavy work in background jobs.

## 1. The two modes (core rule, decided by Abhi 2026-12-18)

| | Document mode | Normal chat mode |
|---|---|---|
| Trigger | A PDF/video is attached or selected | No document attached |
| Source of answers | **Only** that document | The model's general knowledge |
| Citations | Every claim carries a numbered chip → exact page/timestamp | None |
| If not found | Say exactly: **"Not found in your documents."** | Answer normally |
| Outside knowledge | **Never added**, even through the Gemini/OpenAI/Claude API | Allowed |

Examples: with a Java-notes PDF attached, "what is inheritance" is answered
only from those notes, or not-found. With nothing attached, the same
question gets a normal explanation, and "hello" gets a hello.

Languages: English, Hindi and Hinglish questions all work; answer in the
language the user asked in.

## 2. Agent loop

```
Understand intent → pick mode → plan steps → call tools
→ verify proof for every claim → answer with citations
        ↑______ on failure: retry once, else honest not-found / plain error
```

Hard stops inside the loop: no citation = the claim does not ship;
document mode never falls back to general knowledge; anything that
leaves the user's hands (reminder, sending, spending) waits for approval.

## 3. Tools (MCP surface)

| Tool | Does | Approval |
|---|---|---|
| `search_documents` | Find in gallery by spoken name ("bike insurance paper") or inner text | No |
| `ask_document` | RAG Q&A over a PDF, page/line proof per claim | No |
| `ask_video` | Answer with timestamp range; click opens that moment | No |
| `summarize` | PDF/video summary; each point hides its timestamp/page link | No |
| `extract_facts` | Dates, amounts, discounts with their item → pandas chart/table attached to the document | No |
| `set_reminder` | Create a reminder from an extracted date | **Yes, always** |

Heavy work (extract, chunk, embed, transcribe, summarize) runs as
background jobs with live status: queued → running → succeeded / failed
→ retrying with backoff → dead-letter. The user never waits on a spinner
for a big PDF.

## 4. Memory, privacy, keys

- Storage: Supabase PostgreSQL + pgvector for chunk embeddings,
  Row Level Security per user — User A can never see User B's documents,
  enforced in the database, not just the UI.
- Auth: Supabase Auth email + Google + Facebook; Try Demo (sample docs, saves nothing); guest mode inside login has full use with session
  memory that merges into the account on login.
- Bring your own key: Gemini (free), OpenAI, Claude, OpenRouter.
  Keys are encrypted at rest, never shown again, never pasted in chat.
  v1 is API-only; Ollama is built in but disabled until AWS deployment,
  and is not named on the landing page.
- Audit log: which document was accessed, what was sent to which
  provider, when. The user can see it.

## 5. Governance (learned from Paperclip, 2026-12-18)

- **Approval gate:** reminders, anything sent outside, anything that
  spends — user says yes first.
- **Budget:** token usage is visible; the agent stops at the limit
  instead of silently burning the user's key.
- **Honest limits, stated plainly:** poor video captions mean weaker
  video answers; a document with no readable text cannot be answered
  from; free-tier quotas can run out mid-day.

## 6. Backend layer (the job-ready part underneath)

- FastAPI recommended for v1 (stack not finally locked by Abhi;
  Spring Boot is the alternative) + job queue workers + signed webhook
  delivery with retries for "processing ready" / reminder alerts.
- Docker first, then Kubernetes on AWS. Not Vercel.
- Growth path after IGNOU: own MCP server, Ollama/vLLM inference layer,
  evals, Prometheus/Grafana — on this same project.

## 7. Evals — golden scenarios (must pass before any demo)

1. Upload insurance PDF → "bike insurance kab expire hoga?" → correct
   date + citation chip → click opens the exact page.
2. Ask something absent from the document → "Not found in your
   documents." and nothing invented.
3. No document attached → "inheritance kya hai" → normal answer.
4. Gallery search "bike insurance paper" → that file first.
5. Dates chart shows each date with its item, attached to the document.
6. Second user logs in → cannot see the first user's documents (RLS).
7. Reminder is created only after the user approves it.
8. Video question → timestamp range → click lands on that moment.

## 8. Build order (locked by Abhi)

1. **PDF first:** auth + RLS, gallery, processing jobs, cited Q&A with
   honesty gate, date/fact extraction, reminders.
2. **Video later:** YouTube transcript Q&A with timestamps, then
   uploaded-video transcription.

## 9. Open decisions (Abhi's, not assumed)

- FastAPI vs Spring Boot for v1.
- Design confirmation (see `DESIGN.md` §8) before backend build starts.
- Voice input in v1 or later; course code BCSP-064 vs BCSP-165 for the
  IGNOU synopsis (personal fields stay blank for hand-filling).
