"""Dates/amounts/discounts with nearest item label + source page."""
import re
DATE_RE=re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b",re.I)
AMOUNT_RE=re.compile(r"(?:₹|Rs\.?|INR)\s?([\d,]+(?:\.\d+)?)|([\d,]+(?:\.\d+)?)\s*(?:rupees|rs)\b",re.I)
BARE_AMOUNT_RE=re.compile(r"\b(?:amount|rent|premium|fee|salary|bill|payment|total)\b[^.\d]{0,25}([\d,]{3,}(?:\.\d+)?)",re.I)
DISCOUNT_RE=re.compile(r"(\d+(?:\.\d+)?)\s*%\s*(?:off|discount)?",re.I)
LABEL_WORDS=["expiry","expire","expires","due","renewal","notice","rent","premium","fee","discount","valid","deadline","payment","salary","bill","validity"]
def _label(text,pos):
    window=text[max(0,pos-100):pos+50].lower(); best=None; bestdist=10**9
    center=100
    for w in LABEL_WORDS:
        for m in re.finditer(re.escape(w),window):
            d=abs(m.start()-center)
            if d<bestdist: bestdist=d; best=w
    return best or "date"
def _ambiguous(value):
    m=re.match(r"(\d{1,2})[/-](\d{1,2})[/-]",value)
    return bool(m and int(m.group(1))<=12 and int(m.group(2))<=12 and m.group(1)!=m.group(2))
def extract_facts(chunks):
    rows=[]; seen=set()
    def add(kind,label,value,page,doc,extra=None):
        key=(kind,label,value,page)
        if key in seen: return
        seen.add(key); row={"kind":kind,"label":label,"value":value,"page":page,"document_id":doc}
        if extra: row.update(extra)
        rows.append(row)
    for c in chunks:
        text=c.get("text","") or ""
        for m in DATE_RE.finditer(text):
            add("date",_label(text,m.start()),m.group(1),c.get("page"),c.get("document_id"),
                {"needs_check":_ambiguous(m.group(1))})
        amount_spans=[]
        for m in AMOUNT_RE.finditer(text):
            amount_spans.append(m.span())
            add("amount",_label(text,m.start()),m.group(1) or m.group(2),c.get("page"),c.get("document_id"))
        for m in BARE_AMOUNT_RE.finditer(text):
            if any(s<=m.start(1)<e for s,e in amount_spans): continue
            add("amount",_label(text,m.start()),m.group(1),c.get("page"),c.get("document_id"),
                {"currency_missing":True})
        for m in DISCOUNT_RE.finditer(text):
            if "discount" in text[max(0,m.start()-40):m.end()+20].lower() or "off" in m.group(0).lower():
                add("discount","discount",m.group(1)+"%",c.get("page"),c.get("document_id"))
    return rows
def chart_data(rows):
    return {"columns":["kind","label","value","page"],"rows":rows,
            "counts":{k:sum(1 for r in rows if r["kind"]==k) for k in ("date","amount","discount")},
            "bars":[{"label":f'{r["label"]} · p.{r["page"]}',
                     "value":float(str(r["value"]).replace(",","").replace("%","")) if re.match(r"^[\d,.%]+$",str(r["value"])) else 0,
                     "kind":r["kind"]} for r in rows if r["kind"] in ("amount","discount")]}
def propose_reminders(rows):
    out=[]; seen=set()
    for r in rows:
        if r["kind"]!="date": continue
        key=(r.get("document_id"),r["label"],r["value"])
        if key in seen: continue
        seen.add(key)
        out.append({"label":r["label"],"remind_on":r["value"],"page":r["page"],
                    "document_id":r.get("document_id"),"status":"proposed","needs_approval":True})
    return out
