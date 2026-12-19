# Niva — Full Plan (Design, Code, Testing, Documentation)

Synopsis reference: NIVA-SYNOPSIS-REFERENCE.docx (bilkul aisa hi). 12 weeks, 7 modules.

## Phase 0 — Setup (Week 0)
- Repo, Docker, Supabase project, env, CI
- Asana project: har module = section, har task = ticket, tum dekh sakte ho kaise proceed hua
- Design plugins install: Astryx, Hallmark, 21st.dev MCP, Hairline, Unslop

## Phase 1 — Design (Week 1)
- Hallmark se theme chuno (3 options, tum pick karo)
- Astryx foundation + tokens (creamy text, Plus Jakarta/DM Sans)
- Landing (Try Demo + Login), How it works, Bring your key, Login (email/Google/Facebook/guest), App fixed panes
- Hairline hero detail, paper-plane footer
- Unslop audit pass, tumhari approval par design lock

## Phase 2 — Backend core (Weeks 2-4)
- FastAPI, Supabase Auth + RLS, API key encrypted store (BYOK)
- Documents gallery, spoken-name search
- PDF processing: PyMuPDF page-wise, chunks, embeddings, pgvector, status/retry

## Phase 3 — Agent (Weeks 5-7)
- Cited Q&A: retrieval, honesty gate, citation chips code se (model se nahi)
- Normal chat mode alag, demo mode sample docs
- Dates/amounts extraction, pandas chart, approval reminders
- MCP tools, audit log, rate limit

## Phase 4 — Testing (Weeks 8-9)
- Synopsis ke TC-01 to TC-18, unit/integration/system
- Golden evals AGENT.md se, second-user RLS test
- First-run test tumhare laptop par

## Phase 5 — Documentation (Weeks 10-11)
- README, API reference, user guide
- Project report synopsis format mein, diagrams DFD/ER/Gantt
- Demo script 2 minute

## Phase 6 — Deploy (Week 12)
- Docker, AWS, monitoring, final demo rehearsal

## Process dikhane ke liye
- Asana: tasks, status, comments har step par
- Jira: connector nahi hai yahan, Asana hi chalega (ya Composio se Jira baad mein)
- Har phase ke end par tumhe report: kya bana, kya verify hua, kya bacha
