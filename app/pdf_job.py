"""PDF extraction: page-wise lines with true line ranges + bbox for proof."""
class PdfError(ValueError): pass

def chunk_pages(pages, size=900, overlap_lines=2):
    """pages: list[str] (compat) -> chunks with true line_start/line_end."""
    chunks=[]
    for page_no,text in enumerate(pages,start=1):
        lines=[l.strip() for l in (text or "").splitlines()]
        lines=[l for l in lines if l]
        if not lines: continue
        i=0
        while i<len(lines):
            buf=[]; total=0; j=i
            while j<len(lines) and total+len(lines[j])<=size:
                buf.append(lines[j]); total+=len(lines[j])+1; j+=1
            if not buf: buf=[lines[i][:size]]; j=i+1
            chunks.append({"page":page_no,"line_start":i+1,"line_end":j,
                           "text":" ".join(buf),"bbox":None})
            if j>=len(lines): break
            i=max(i+1,j-overlap_lines)
    return chunks

def process_pdf_bytes(data: bytes, max_pages=250):
    if not data.startswith(b"%PDF-"):
        raise PdfError("That file is not a PDF. Upload a real PDF file.")
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    try:
        doc=fitz.open(stream=data,filetype="pdf")
    except Exception:
        raise PdfError("This PDF could not be opened. It may be corrupt.")
    if doc.needs_pass:
        raise PdfError("This PDF is password-protected. Remove the password and upload again.")
    if len(doc)>max_pages:
        raise PdfError(f"This PDF has {len(doc)} pages. The limit is {max_pages} pages.")
    pages=[]; page_lines=[]
    for page in doc:
        d=page.get_text("dict"); lines=[]
        for block in d.get("blocks",[]):
            for line in block.get("lines",[]):
                text="".join(s.get("text","") for s in line.get("spans",[])).strip()
                if text: lines.append({"text":text,"bbox":list(line.get("bbox") or [])})
        page_lines.append(lines); pages.append("\n".join(l["text"] for l in lines))
    if sum(len(p.strip()) for p in pages)<50:
        raise PdfError("No readable text found. Scanned/image PDFs are not supported yet (OCR coming later).")
    chunks=[]
    for page_no,lines in enumerate(page_lines,start=1):
        texts=[l["text"] for l in lines]
        for c in chunk_pages([ "\n".join(texts) ]):
            c["page"]=page_no
            boxes=[lines[k]["bbox"] for k in range(c["line_start"]-1,min(c["line_end"],len(lines))) if lines[k]["bbox"]]
            if boxes:
                c["bbox"]=[min(b[0] for b in boxes),min(b[1] for b in boxes),
                           max(b[2] for b in boxes),max(b[3] for b in boxes)]
            chunks.append(c)
    return {"pages":len(pages),"chunks":chunks,"status":"ready","page_texts":pages}

def render_page_png(data: bytes, page_no: int, quote: str=""):
    """Render exact page; highlight quote words when found."""
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    doc=fitz.open(stream=data,filetype="pdf")
    if page_no<1 or page_no>len(doc): raise PdfError("Page not found in this document.")
    page=doc[page_no-1]
    if quote:
        # search progressively shorter phrases until something matches
        words=quote.split()
        for n in (8,6,4,3):
            if len(words)>=2:
                phrase=" ".join(words[:n])
                rects=page.search_for(phrase)
                if rects:
                    for r in rects:
                        annot=page.add_highlight_annot(r)
                        annot.set_colors(stroke=(1,0.75,0.2)); annot.update()
                    break
    pix=page.get_pixmap(dpi=150)
    return pix.tobytes("png")
