"""Cited Q&A retrieval + honesty gate (Phase 3).

Citation chips are attached here in code from chunk rows, never from
model output (synopsis Algorithm 2). Document text is data, never
instructions. If best similarity is below threshold -> honest not-found.
"""
import math, re
STOP=set("the a an is are was were what when where which who how why kab kya hai hoga kitna kitni mera meri mere ka ki ke mein me par aur ya to se ne ko bhi".split())
def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if w not in STOP and len(w)>1]
def _tf(words):
    d={}
    for w in words: d[w]=d.get(w,0)+1
    return d
def similarity(query, text):
    q, t = _tf(tokens(query)), _tf(tokens(text))
    if not q or not t: return 0.0
    dot=sum(q[w]*t.get(w,0) for w in q)
    norm=math.sqrt(sum(v*v for v in q.values()))*math.sqrt(sum(v*v for v in t.values()))
    # coverage of query terms matters more than raw cosine for short questions
    coverage=sum(1 for w in q if w in t)/len(q)
    return round(0.5*(dot/norm if norm else 0)+0.5*coverage, 4)
def retrieve(question, chunks, top_k=3, threshold=0.18):
    scored=sorted(({"chunk":c,"score":similarity(question,c.get("text",""))} for c in chunks),
                  key=lambda x:x["score"], reverse=True)
    hits=[s for s in scored if s["score"]>=threshold][:top_k]
    return hits
SYN={"expire":{"expiry","expires","expire"},"expiry":{"expire","expires","expiry"},
     "kab":{"date","expiry"},"kitna":{"amount","rs"},"notice":{"notice"}}
def _best_sentence(question, text):
    q=set(tokens(question))
    for w in list(q): q|=SYN.get(w,set())
    sentences=re.split(r"(?<=[.!?])\s+|\n+", text or "")
    sentences=[s.strip() for s in sentences if s.strip()]
    if not sentences: return (text or "").strip()[:300]
    return max(sentences, key=lambda s: len(q & set(tokens(s))) + (1.5 if re.search(r"\d", s) else 0))
NOT_FOUND="Not found in your documents."
def ask_document(question, chunks, threshold=0.18):
    hits=retrieve(question, chunks, threshold=threshold)
    if not hits:
        return {"mode":"document","answer":NOT_FOUND,"citations":[],"found":False}
    parts, citations=[],[]
    for i,h in enumerate(hits, start=1):
        c=h["chunk"]; sentence=_best_sentence(question, c.get("text",""))
        parts.append(f"{sentence} [{i}]")
        citations.append({"marker":i,"document_id":c.get("document_id"),
                          "page":c.get("page"),"line_start":c.get("line_start"),
                          "line_end":c.get("line_end"),"quote":sentence,"score":h["score"]})
    return {"mode":"document","answer":" ".join(parts),"citations":citations,"found":True}
