"""Dates/amounts/discounts extraction (synopsis Algorithm 3).
Each value related to nearest labelled item in same passage, source page kept.
Chart data is plain rows (pandas-ready); reminder proposal needs approval.
"""
import re
DATE_RE=re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b", re.I)
AMOUNT_RE=re.compile(r"(?:₹|Rs\.?|INR)\s?([\d,]+(?:\.\d+)?)|([\d,]+(?:\.\d+)?)\s*(?:rupees|rs)\b", re.I)
DISCOUNT_RE=re.compile(r"(\d+(?:\.\d+)?)\s*%\s*(?:off|discount)?", re.I)
LABEL_WORDS=["expiry","expire","expires","due","renewal","notice","rent","premium","fee","discount","valid","deadline","payment","salary","bill"]
def _label(text, pos):
    window=text[max(0,pos-80):pos+40].lower()
    found=[w for w in LABEL_WORDS if w in window]
    return found[0] if found else "date"
def extract_facts(chunks):
    rows=[]
    for c in chunks:
        text=c.get("text","") or ""
        for m in DATE_RE.finditer(text):
            rows.append({"kind":"date","label":_label(text,m.start()),"value":m.group(1),
                         "page":c.get("page"),"document_id":c.get("document_id")})
        for m in AMOUNT_RE.finditer(text):
            rows.append({"kind":"amount","label":_label(text,m.start()),
                         "value":(m.group(1) or m.group(2)),"page":c.get("page"),
                         "document_id":c.get("document_id")})
        for m in DISCOUNT_RE.finditer(text):
            if "discount" in text[max(0,m.start()-40):m.end()+20].lower() or "off" in m.group(0).lower():
                rows.append({"kind":"discount","label":"discount","value":m.group(1)+"%",
                             "page":c.get("page"),"document_id":c.get("document_id")})
    return rows
def chart_data(rows):
    """Rows shaped for pandas DataFrame / frontend chart, grouped by kind."""
    return {"columns":["kind","label","value","page"],
            "rows":rows,
            "counts":{k:sum(1 for r in rows if r["kind"]==k) for k in ("date","amount","discount")}}
def propose_reminders(rows):
    return [{"label":r["label"],"remind_on":r["value"],"page":r["page"],
             "document_id":r.get("document_id"),"status":"proposed",
             "needs_approval":True} for r in rows if r["kind"]=="date"]
