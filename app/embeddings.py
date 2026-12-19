"""Coded local embeddings: hashed token + char-ngram vectors.

Honest scope: this is a deterministic local embedding (no model download,
no API cost), stronger than keyword-only for morphology/typos, weaker than
a trained semantic model. Provider embeddings can replace embed() later;
vectors are versioned in the DB (embedding_model column).
"""
import hashlib, math, re
DIM=256
MODEL="niva-hash-v1"
SYNONYMS={"expiry":["expire","expires","validity"],"expire":["expiry"],"notice":["termination"],
 "rent":["monthly"],"premium":["insurance"],"discount":["off","offer"],"due":["deadline","payment"],
 "salary":["pay"],"bill":["invoice","payment"]}
def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+|[\u0900-\u097f]+",(text or "").lower()) if len(w)>1]
def embed(text):
    vec=[0.0]*DIM
    words=tokens(text)
    expanded=list(words)
    for w in words: expanded+=SYNONYMS.get(w,[])
    feats=[("w:"+w,1.0) for w in expanded]
    for w in words:
        padded=f"#{w}#"
        for n in (3,4):
            for i in range(len(padded)-n+1): feats.append((f"g:{padded[i:i+n]}",0.35))
    for feat,weight in feats:
        h=int(hashlib.sha256(feat.encode()).hexdigest()[:8],16)
        vec[h%DIM]+=weight*(1 if (h>>8)%2==0 else -1)
    norm=math.sqrt(sum(v*v for v in vec)) or 1.0
    return [round(v/norm,6) for v in vec]
def cosine(a,b):
    if not a or not b: return 0.0
    return sum(x*y for x,y in zip(a,b))
