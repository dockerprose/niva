"""Cited Q&A: hybrid coded-embedding + lexical retrieval, honesty gate.
Citations attached in code from chunk rows, never from model output.
Document text is data, never instructions."""
import math, re
from .embeddings import embed, cosine, tokens as emb_tokens
STOP=set("the a an is are was were what when where which who how why kab kya hai hoga kitna kitni mera meri mere ka ki ke mein me par aur ya to se ne ko bhi please tell document".split())
HINDI={"कब":["date","expiry"],"कितना":["amount","rs"],"कितनी":["amount"],"समाप्त":["expiry","expire"],
 "नोटिस":["notice"],"किराया":["rent"],"बीमा":["insurance"],"प्रीमियम":["premium"],"छूट":["discount"],
 "तारीख":["date"],"राशि":["amount"]}
SYN={"expire":{"expiry","expires","expire"},"expiry":{"expire","expires","expiry","validity"},
 "kab":{"date","expiry"},"kitna":{"amount","rs"},"notice":{"notice","termination"},
 "rent":{"rent","monthly"},"discount":{"discount","off"},"due":{"due","deadline","payment"}}
def tokens(text):
    out=[]
    for w in re.findall(r"[a-z0-9]+|[\u0900-\u097f]+",(text or "").lower()):
        if w in STOP or len(w)<=1: continue
        out.append(w); out+=HINDI.get(w,[])
    return out
def _tf(words):
    d={}
    for w in words: d[w]=d.get(w,0)+1
    return d
def similarity(query,text):
    q,t=_tf(tokens(query)),_tf(tokens(text))
    if not q or not t: return 0.0
    expanded=dict(q)
    for w in list(q):
        for s in SYN.get(w,set()): expanded.setdefault(s,0.7)
    dot=sum(expanded[w]*t.get(w,0) for w in expanded)
    norm=math.sqrt(sum(v*v for v in expanded.values()))*math.sqrt(sum(v*v for v in t.values()))
    coverage=sum(1 for w in q if w in t or SYN.get(w,set()) & set(t))/len(q)
    lexical=0.5*(dot/norm if norm else 0)+0.5*coverage
    emb=max(0.0,cosine(embed(query),embed(text)))
    return round(0.75*lexical+0.25*emb,4)
def retrieve(question,chunks,top_k=3,threshold=0.18):
    qemb=embed(question); scored=[]
    for c in chunks:
        lex=similarity(question,c.get("text",""))
        vec=c.get("embedding")
        if isinstance(vec,str):
            import json
            try: vec=json.loads(vec)
            except Exception: vec=None
        emb=max(0.0,cosine(qemb,vec)) if vec else 0.0
        score=round(max(lex,0.6*lex+0.4*emb),4)
        scored.append({"chunk":c,"score":score})
    scored.sort(key=lambda x:x["score"],reverse=True)
    return [s for s in scored if s["score"]>=threshold][:top_k]
def _best_sentence(question,text):
    q=set(tokens(question))
    for w in list(q): q|=SYN.get(w,set())
    sentences=[s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+",text or "") if s.strip()]
    if not sentences: return (text or "").strip()[:300]
    return max(sentences,key=lambda s:len(q & set(tokens(s)))+(1.5 if re.search(r"\d",s) else 0))
NOT_FOUND="Not found in your documents."
def ask_document(question,chunks,threshold=0.18):
    hits=retrieve(question,chunks,threshold=threshold)
    if not hits:
        return {"mode":"document","answer":NOT_FOUND,"citations":[],"found":False}
    parts,citations,seen=[],[],set()
    for h in hits:
        c=h["chunk"]; sentence=_best_sentence(question,c.get("text",""))
        if sentence.lower() in seen: continue
        seen.add(sentence.lower()); i=len(citations)+1
        parts.append(f"{sentence} [{i}]")
        citations.append({"marker":i,"chunk_id":c.get("id"),"document_id":c.get("document_id"),
            "document_title":c.get("document_title"),
            "page":c.get("page"),"line_start":c.get("line_start"),"line_end":c.get("line_end"),
            "quote":sentence,"score":h["score"]})
    if not citations:
        return {"mode":"document","answer":NOT_FOUND,"citations":[],"found":False}
    return {"mode":"document","answer":" ".join(parts),"citations":citations,"found":True}
