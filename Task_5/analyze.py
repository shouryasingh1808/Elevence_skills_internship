"""Task 5 analyze: checks, reads and understands one uploaded file and compares it with the customer's message."""

from Task_3.security import find_injection
from Task_5.compare import compare_facts
from Task_5.config import MIN_WORDS, OCR_CONFIDENCE_MIN
from Task_5.extract import extract_facts
from Task_5.ocr import read_image
from Task_5.pdf import read_pdf
from Task_5.quality import assess_quality
from Task_5.safety import check_file


def result(status, problems, stage, **extra):
    return {"status": status, "stage": stage, "problems": problems, "facts": None,
            "comparison": None, "text": "", "confidence": None, **extra}


def text_quality(read):
    problems = []
    if read["confidence"] < OCR_CONFIDENCE_MIN:
        problems.append(f"text is hard to read (OCR confidence {read['confidence']}, needs {OCR_CONFIDENCE_MIN})")
    if len(read["text"].split()) < MIN_WORDS:
        problems.append("almost no readable text found in the file")
    return problems


def analyze_file(path, message=""):
    safety = check_file(path)
    if not safety["safe"]:
        return result("rejected", safety["problems"], "safety")

    if safety["kind"] == "pdf":
        read = read_pdf(path)
        if read["problems"]:
            return result("needs_better_file", read["problems"], "pdf")
    else:
        read = read_image(path)

    if find_injection(read["text"]):
        return result("rejected", ["the file contains hidden instructions"], "injection")

    if safety["kind"] == "pdf":
        problems = text_quality(read)
    else:
        problems = assess_quality(path, read)["problems"]
    if problems:
        return result("needs_better_file", problems, "quality", confidence=read["confidence"])

    facts = extract_facts(read["text"])
    comparison = compare_facts(facts, extract_facts(message))
    status = {"conflict": "conflict", "match": "verified", "unverified": "unverified"}[comparison["status"]]
    problems = [f"{c['field']}: customer wrote {c['message']} but the file shows {c['file']}" for c in comparison["conflicts"]]
    return {"status": status, "stage": "compare", "problems": problems, "facts": facts,
            "comparison": comparison, "text": read["text"], "confidence": read["confidence"]}