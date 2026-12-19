def search_documents(docs,q):
    q=(q or "").lower().strip()
    if not q: return list(docs)
    words=q.split()
    def score(d):
        title=(d.get("title") or "").lower(); spoken=(d.get("spoken_name") or "").lower()
        text=(d.get("text") or "").lower()
        s=0
        if q in spoken: s+=10
        if q in title: s+=8
        for w in words:
            if w in spoken: s+=3
            if w in title: s+=2
            if w in text: s+=1
        return s
    ranked=[(score(d),d) for d in docs]
    return [d for s,d in sorted(ranked,key=lambda x:x[0],reverse=True) if s>0]
