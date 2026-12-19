def chunk_pages(pages, size=800):
    chunks=[]
    for page_no, text in enumerate(pages, start=1):
        lines=text.splitlines()
        for i in range(0, max(len(text),1), size):
            piece=text[i:i+size].strip()
            if piece: chunks.append({"page":page_no,"line_start":1,"line_end":len(lines),"text":piece})
    return chunks
def process_pdf_bytes(data: bytes):
    import fitz
    doc=fitz.open(stream=data, filetype="pdf")
    pages=[p.get_text() for p in doc]
    return {"pages":len(pages),"chunks":chunk_pages(pages),"status":"succeeded"}
