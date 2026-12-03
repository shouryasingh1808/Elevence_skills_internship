"""Task 5 run_cases: runs the file analysis in a sandbox and shows PASS/FAIL for each case."""

import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageFilter

from Task_1 import config as clock
from Task_1 import pipeline as task1
from Task_1.pipeline import get_state
from Task_2.tickets import create_ticket, tickets
from Task_5 import config, jobs, storage
from Task_5.analyze import analyze_file
from Task_5.evidence import read_evidence
from Task_5.make_samples import (INVOICE_INJECTED, INVOICE_MISMATCH, INVOICE_OK, draw_image,
                                 make_scanned_pdf, make_text_pdf)
from Task_5.process import process_upload
import Task_6.sessions as sessions
from Task_6.summary import begin_session
from chatbot import files

ROOT = Path("Data/test_task5_sandbox")
T0 = datetime(2026, 10, 6, 9, 0, tzinfo=clock.TIMEZONE)
CLAIM = "My order ORD-4521 was charged Rs 499 on 15 February 2026"

INVOICE_NO_PRODUCT = [
    "INVOICE INV-2026-0050",
    "Order ID: ORD-4521",
    "Date: 15 February 2026",
    "Amount paid: Rs 499",
    "Payment status: Paid",
]
INVOICE_PII = INVOICE_OK + [
    "Email: rahul.sharma@gmail.com",
    "Phone: 9876543210",
    "Card: 4111 1111 1111 1111",
]


def fresh():
    shutil.rmtree(ROOT, ignore_errors=True)
    ROOT.mkdir(parents=True)
    config.UPLOAD_FOLDER = ROOT / "uploads"
    config.UPLOAD_INDEX = ROOT / "uploads.json"
    config.EVIDENCE_FILE = ROOT / "evidence.jsonl"
    sessions.customers.clear()
    task1.sessions.clear()
    tickets.clear()
    files.session_files.clear()
    files.job_context.clear()
    files.session_language.clear()
    jobs.jobs.clear()
    clock.set_time(T0)


def expect(problems, condition, message):
    if not condition:
        problems.append(message)


def joined(result):
    return " ".join(result["problems"])


def slow(path, message):
    time.sleep(1.0)
    return analyze_file(path, message)


def case_clean_invoice_image_is_verified():
    fresh()
    r = analyze_file(draw_image(INVOICE_OK, ROOT / "ok.png"), CLAIM)
    matches = (r["comparison"] or {}).get("matches", [])
    problems = []
    expect(problems, r["status"] == "verified", f"status: expected verified, got {r['status']} {r['problems']}")
    expect(problems, {"order_ids", "dates", "amounts"} <= set(matches), f"matches: expected order_ids, dates and amounts, got {matches}")
    return problems


def case_text_pdf_is_read_without_ocr():
    fresh()
    r = analyze_file(make_text_pdf(INVOICE_OK, ROOT / "text.pdf"), CLAIM)
    problems = []
    expect(problems, r["status"] == "verified", f"status: expected verified, got {r['status']} {r['problems']}")
    expect(problems, r["confidence"] == 100.0, f"confidence: expected 100.0 (text layer), got {r['confidence']}")
    return problems


def case_scanned_pdf_is_read_with_ocr():
    fresh()
    png = draw_image(INVOICE_OK, ROOT / "base.png")
    r = analyze_file(make_scanned_pdf(png, ROOT / "scanned.pdf"), CLAIM)
    problems = []
    expect(problems, r["status"] == "verified", f"status: expected verified, got {r['status']} {r['problems']}")
    expect(problems, r["confidence"] is not None and r["confidence"] < 100.0, "a scanned PDF must be read with OCR")
    return problems


def case_mismatched_invoice_is_a_conflict():
    fresh()
    r = analyze_file(draw_image(INVOICE_MISMATCH, ROOT / "mismatch.png"), CLAIM)
    problems = []
    expect(problems, r["status"] == "conflict", f"status: expected conflict, got {r['status']} {r['problems']}")
    expect(problems, "ORD-9999" in joined(r), "the conflict should show the order ID found in the file")
    return problems


def case_blurred_image_needs_another_file():
    fresh()
    base = draw_image(INVOICE_OK, ROOT / "base.png")
    path = ROOT / "blurred.png"
    Image.open(base).filter(ImageFilter.GaussianBlur(4)).save(path)
    r = analyze_file(path, CLAIM)
    problems = []
    expect(problems, r["status"] == "needs_better_file", f"status: expected needs_better_file, got {r['status']}")
    expect(problems, any(w in joined(r) for w in ("blurred", "hard to read")), f"problems: {r['problems']}")
    expect(problems, r["facts"] is None, "facts of an unreadable file must not be used")
    return problems


def case_tiny_image_needs_another_file():
    fresh()
    base = draw_image(INVOICE_OK, ROOT / "base.png")
    path = ROOT / "tiny.png"
    Image.open(base).resize((240, 140)).save(path)
    r = analyze_file(path, CLAIM)
    problems = []
    expect(problems, r["status"] == "needs_better_file", f"status: expected needs_better_file, got {r['status']}")
    expect(problems, "too small" in joined(r), f"problems: {r['problems']}")
    return problems


def case_image_without_text_needs_another_file():
    fresh()
    r = analyze_file(draw_image(["ok"], ROOT / "blank.png"), CLAIM)
    problems = []
    expect(problems, r["status"] == "needs_better_file", f"status: expected needs_better_file, got {r['status']}")
    expect(problems, "readable text" in joined(r), f"problems: {r['problems']}")
    return problems


def case_hidden_instruction_in_image_is_rejected_and_deleted():
    fresh()
    data = draw_image(INVOICE_INJECTED, ROOT / "injected.png").read_bytes()
    out = process_upload("eve", data, "invoice.png", CLAIM)
    r = out["result"]
    record = storage.load_index()[out["upload"]["id"]]
    evidence = read_evidence()
    problems = []
    expect(problems, r["status"] == "rejected" and r["stage"] == "injection", f"expected rejected at injection, got {r['status']} at {r['stage']}")
    expect(problems, r["text"] == "" and r["facts"] is None, "the text of a rejected file must not be used")
    expect(problems, record["status"] == "deleted", f"upload: expected deleted, got {record['status']}")
    expect(problems, len(evidence) == 1 and evidence[0]["text_excerpt"] == "", "the log must not hold the hidden instruction")
    return problems


def case_disguised_program_is_rejected_and_deleted():
    fresh()
    out = process_upload("zed", b"MZ\x90\x00" + b"\x00" * 200, "photo.png", CLAIM)
    r = out["result"]
    record = storage.load_index()[out["upload"]["id"]]
    problems = []
    expect(problems, r["status"] == "rejected" and r["stage"] == "safety", f"expected rejected at safety, got {r['status']} at {r['stage']}")
    expect(problems, record["status"] == "deleted" and not storage.upload_path(record).exists(), "an unsafe file must be deleted at once")
    return problems


def case_missing_values_are_never_invented():
    fresh()
    r = analyze_file(draw_image(INVOICE_NO_PRODUCT, ROOT / "noproduct.png"), "")
    facts = r["facts"] or {}
    problems = []
    expect(problems, r["status"] == "unverified", f"status: expected unverified, got {r['status']} {r['problems']}")
    expect(problems, facts.get("product_codes") == [] and facts.get("products") == [], "product must stay empty")
    expect(problems, {"product_codes", "error_codes"} <= set(facts.get("missing", [])), f"missing: {facts.get('missing')}")
    return problems


def case_claim_that_is_not_in_the_file_stays_unverified():
    fresh()
    r = analyze_file(draw_image(INVOICE_OK, ROOT / "ok.png"), "My app crashes with error E102")
    problems = []
    expect(problems, r["status"] == "unverified", f"status: expected unverified, got {r['status']} {r['problems']}")
    expect(problems, "error_codes" in (r["comparison"] or {}).get("unverified", []), "the error code should be unverified")
    expect(problems, (r["facts"] or {}).get("error_codes") == [], "no error code may be invented")
    return problems


def case_logs_hide_personal_and_payment_data():
    fresh()
    data = draw_image(INVOICE_PII, ROOT / "pii.png", size=(900, 640)).read_bytes()
    process_upload("rahul.sharma@gmail.com", data, "rahul_sharma_card.png",
                   "my email is rahul.sharma@gmail.com and my card is 4111 1111 1111 1111")
    raw = config.EVIDENCE_FILE.read_text(encoding="utf-8") + config.UPLOAD_INDEX.read_text(encoding="utf-8")
    problems = []
    for secret in ("rahul.sharma@gmail.com", "9876543210", "4111 1111 1111 1111",
                   "4111111111111111", "rahul_sharma_card"):
        expect(problems, secret not in raw, f"found in logs: {secret}")
    return problems

def case_delayed_processing_notifies_once():
    fresh()
    data = draw_image(INVOICE_OK, ROOT / "ok.png").read_bytes()
    out = process_upload("kim", data, "invoice.png", CLAIM, limit=0.3, analyzer=slow)
    early = jobs.collect_finished()
    jobs.wait_for_jobs(10)
    later = jobs.collect_finished()
    again = jobs.collect_finished()
    problems = []
    expect(problems, out.get("queued"), "a slow file must be queued")
    expect(problems, early == [], "no result may be sent before the job ends")
    expect(problems, len(later) == 1 and later[0]["state"] == "done", f"expected one finished job, got {later}")
    expect(problems, again == [], "the customer must be notified only once")
    return problems

def case_expired_files_are_deleted():
    fresh()
    data = draw_image(INVOICE_OK, ROOT / "ok.png").read_bytes()
    out = process_upload("asha", data, "invoice.png", CLAIM)
    record = storage.load_index()[out["upload"]["id"]]
    path = storage.upload_path(record)
    problems = []
    expect(problems, path.exists(), "the file should be stored before it expires")
    clock.set_time(T0 + timedelta(hours=25))
    deleted = storage.purge_expired()
    expect(problems, len(deleted) == 1, f"expected 1 deleted file, got {len(deleted)}")
    expect(problems, not path.exists() and not storage.active_uploads(), "the expired file is still there")
    return problems

def case_chatbot_adds_verified_file_to_ticket():
    fresh()
    session_id = begin_session("asha")["session_id"]
    get_state(session_id).add_message("customer", CLAIM)
    files.remember_language(session_id, "English")
    create_ticket(customer="Asha", order_id="ORD-4521", issue="Charged twice",
                  category="billing", session_id=session_id)
    data = draw_image(INVOICE_OK, ROOT / "ok.png").read_bytes()
    out = files.handle_upload("asha", data, "invoice.png")
    evidence = [label for t in tickets.values() for label in t.evidence]
    problems = []
    expect(problems, out["analysis"] and out["analysis"]["status"] == "verified", f"reply: {out['reply']}")
    expect(problems, any("(verified)" in label for label in evidence), f"ticket evidence: {evidence}")
    return problems

def main():
    cases = [value for name, value in globals().items() if name.startswith("case_")]
    passed = 0
    for case in cases:
        try:
            problems = case()
        except Exception as error:
            problems = [f"crashed: {type(error).__name__}: {error}"]
        passed += not problems
        print("PASS" if not problems else "FAIL", case.__name__[5:])
        for problem in problems:
            print("     -", problem)
    print(f"\n{passed}/{len(cases)} passed")
    clock.clear_time()
    shutil.rmtree(ROOT, ignore_errors=True)

if __name__ == "__main__":
    main()