# Design tools evaluation (Hallmark · Astryx · 21st.dev · Hairline · Unslop)

Order mandated: Hallmark taste → Astryx foundation → 21st components →
Hairline detail → Unslop audit. Honest record of what was actually used:

| Tool | What it is | Used? | What was applied / why not |
|---|---|---|---|
| Hallmark | Theme/taste + AI-tell checks | Applied as checklist | Warm cream/ink, one accent, Plus Jakarta + DM Sans + Instrument Serif accent, no gradients/orbs/glass, real copy, proof-first hero. No Hallmark package installed (vanilla frontend, no build step). |
| Astryx | Meta React component system | Not installed | Niva frontend is dependency-free HTML/CSS/JS for free-tier/AWS simplicity; React+Astryx would add build/hosting weight. Component discipline copied: labelled inputs, focus rings, states, tokens. Revisit if frontend moves to React. |
| 21st.dev MCP | React/Tailwind component search, free 2/day | Not used | No key configured in this environment and components are React/Tailwind; hand-built equivalents (citation chips, proof card, panes) instead. No false claim of use. |
| Hairline | Cursor-reactive line figures | Applied as technique | Subtle cursor-reactive hero glow + notebook paper-plane footer loop, landing only, reduced-motion respected. Library itself not vendored. |
| Unslop | Finished-screen slop audit | Applied as final pass | Checklist below run on landing/login/app/keys/404. |

## Unslop / anti-slop final pass
- [x] Message understood in one second (hero + proof card, 30 days matches demo)
- [x] No generic gradient/orb/stock/template card; no emoji avatar (SVG Torque)
- [x] Real copy everywhere; no debug/Hinglish leaks; English UI consistent
- [x] Motion quiet and alive: card lift, reveal, cursor hero, plane loop; reduced-motion static
- [x] States: loading/retry/empty/error/not-found on demo, ask, upload, keys, search
- [x] Mobile: panes stack, no horizontal scroll intent; focus visible; aria labels/live regions
- [ ] Live visual check on AWS desktop+mobile still required after deploy (owner run)
