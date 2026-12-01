import shutil
import time
from pathlib import Path

from Task_5 import config
import Task_5.jobs as jobs
import Task_5.storage as storage
from Task_5.analyze import analyze_file
from Task_5.evidence import read_evidence
from Task_5.make_samples import INVOICE_OK, draw_image
from Task_5.process import process_upload

root = Path("Data/test_process")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)
config.UPLOAD_FOLDER = root / "uploads"
config.UPLOAD_INDEX = root / "uploads.json"
config.EVIDENCE_FILE = root / "evidence.jsonl"
good = draw_image(INVOICE_OK, root / "invoice.png").read_bytes()
message = "My order ORD-4521 was charged Rs 499 on 15 February 2026"


def slow(path, msg):
    time.sleep(1.5)
    return analyze_file(path, msg)


def crash(path, msg):
    raise RuntimeError("OCR engine crashed")


r = process_upload("tara", good, "invoice.png", message)
print("fast   :", r["queued"], r["result"]["status"], "| stored:", r["upload"]["status"])

r = process_upload("zed", b"MZ\x90\x00" + b"\x00" * 200, "photo.png", message)
rec = storage.load_index()[r["upload"]["id"]]
print("unsafe :", r["result"]["status"], "| upload:", rec["status"], "| file exists:", storage.upload_path(rec).exists())

r = process_upload("asha", good, "invoice.png", message, limit=0.5, analyzer=slow)
print("slow   :", r["queued"], r["job_id"], "|", r["notice"][:44], "...")
print("running:", jobs.job_status(r["job_id"])["state"], "| notifications now:", jobs.collect_finished())
jobs.wait_for_jobs(10)
done = jobs.collect_finished()
print("later  :", [(d["job_id"], d["customer"], d["state"], d["result"]["status"]) for d in done])
print("again  :", jobs.collect_finished())

r = process_upload("kim", good, "invoice.png", message, analyzer=crash)
print("crash  :", r["queued"], r["error"])
print("evidence:", [(e["customer"], e["status"]) for e in read_evidence()])

shutil.rmtree(root)