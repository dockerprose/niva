def search_documents(docs, q):
    q=(q or "").lower().strip()
    if not q: return docs
    def score(d):
        hay=f"{d.get('title','')} {d.get('spoken_name','')} {d.get('text','')}".lower()
        return sum(1 for w in q.split() if w in hay)
    return sorted([d for d in docs if score(d)>0], key=score, reverse=True)
