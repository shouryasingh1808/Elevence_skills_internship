"""Task 5 pdf: reads the text of a PDF (text layer first, OCR for scanned pages)."""

import pypdfium2 as pdfium

from Task_5.config import MAX_PDF_PAGES, MIN_TEXT_CHARS, PDF_RENDER_SCALE
from Task_5.ocr import read_pil


def failed(pages, problem):
    return {"pages": pages, "text": "", "confidence": 0.0, "sources": [], "problems": [problem]}


def read_pdf(path):
    try:
        pdf = pdfium.PdfDocument(str(path))
    except Exception:
        return failed(0, "PDF is damaged or protected")

    try:
        count = len(pdf)
        if count == 0:
            return failed(0, "PDF has no pages")
        if count > MAX_PDF_PAGES:
            return failed(count, f"PDF has {count} pages, limit {MAX_PDF_PAGES}")

        texts, confidences, sources = [], [], []
        for index in range(count):
            page = pdf[index]
            text = page.get_textpage().get_text_range().replace("\r\n", "\n").strip()
            if len(text) >= MIN_TEXT_CHARS:
                texts.append(text)
                confidences.append(100.0)
                sources.append("text")
            else:
                result = read_pil(page.render(scale=PDF_RENDER_SCALE).to_pil())
                texts.append(result["text"])
                confidences.append(result["confidence"])
                sources.append("ocr")
        return {"pages": count, "text": "\n".join(texts), "sources": sources,
                "confidence": round(sum(confidences) / len(confidences), 1), "problems": []}
    finally:
        pdf.close()