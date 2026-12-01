import shutil
from datetime import datetime
from pathlib import Path

from Task_1 import config as clock
from Task_5 import config
from Task_5.evidence import build_evidence, log_evidence, read_evidence
from Task_5.make_samples import INVOICE_OK, draw_image

root = Path("Data/test_evidence")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)
config.EVIDENCE_FILE = root / "evidence.jsonl"
clock.set_time(datetime(2026, 10, 6, 11, 0, tzinfo=clock.TIMEZONE))
path = draw_image(INVOICE_OK, root / "rahul_sharma_card.png")

verified = {"status": "verified", "stage": "compare", "problems": [], "confidence": 91.5,
            "facts": {"order_ids": ["ORD-4521"], "dates": ["2026-02-15"], "amounts": [499.0],
                      "missing": ["product_codes", "error_codes"]},
            "text": "Order ORD-4521 paid Rs 499. Customer rahul.sharma@gmail.com phone 9876543210 card 4111 1111 1111 1111"}
rejected = {"status": "rejected", "stage": "injection", "problems": ["the file contains hidden instructions"],
            "confidence": None, "facts": None, "text": ""}

log_evidence(build_evidence("rahul.sharma@gmail.com", path, verified,
                            "My email is rahul.sharma@gmail.com, charge on card 4111 1111 1111 1111"))
log_evidence(build_evidence("tara", path, rejected, "see the attached file"))

raw = config.EVIDENCE_FILE.read_text(encoding="utf-8")
for secret in ["rahul.sharma@gmail.com", "9876543210", "4111 1111 1111 1111"]:
    print("LEAK" if secret in raw else "SAFE", "-", secret)
print("original file name hidden:", "rahul_sharma" not in raw, "| order id kept:", "ORD-4521" in raw)
for r in read_evidence():
    print(r["status"], r["stage"], r["customer"], "| found:", r["found"], "| missing:", r["missing"])
    print("   text:", r["text_excerpt"])
    print("   message:", r["message_excerpt"])

clock.clear_time()
shutil.rmtree(root)