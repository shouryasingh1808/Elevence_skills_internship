import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageFilter

from Task_1 import config as clock
from Task_1 import pipeline as task1
from Task_1.pipeline import get_state
from Task_2.tickets import create_ticket, tickets
from Task_5 import config
import Task_5.jobs as jobs
import Task_5.storage as storage
from Task_5.analyze import analyze_file
from Task_5.make_samples import INVOICE_INJECTED, INVOICE_MISMATCH, INVOICE_OK, draw_image
import Task_6.sessions as sessions
from Task_6.summary import begin_session
from chatbot import files

root = Path("Data/test_files")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)
config.UPLOAD_FOLDER = root / "uploads"
config.UPLOAD_INDEX = root / "uploads.json"
config.EVIDENCE_FILE = root / "evidence.jsonl"

sessions.customers.clear()
task1.sessions.clear()
tickets.clear()
files.session_files.clear()
files.job_context.clear()
files.session_language.clear()
clock.set_time(datetime(2026, 10, 6, 9, 0, tzinfo=clock.TIMEZONE))

CLAIM = "My order ORD-4521 was charged Rs 499 on 15 February 2026"
good = draw_image(INVOICE_OK, root / "ok.png")
Image.open(good).filter(ImageFilter.GaussianBlur(4)).save(root / "blurred.png")
draw_image(INVOICE_MISMATCH, root / "mismatch.png")
draw_image(INVOICE_INJECTED, root / "injected.png")


def customer(name):
    info = begin_session(name)
    get_state(info["session_id"]).add_message("customer", CLAIM)
    files.remember_language(info["session_id"], "English")
    return info["session_id"]


def send(name, data, **kw):
    return files.handle_upload(name, data, "photo.png", **kw)


def show(label, r):
    status = r["analysis"]["status"] if r["analysis"] else ("queued" if r["queued"] else "error")
    print(f"{label:<9} {status:<18} | {r['reply'][:150]}")
    return r


def slow(path, message):
    time.sleep(1.5)
    return analyze_file(path, message)


sid = customer("asha")
create_ticket(customer="Asha", order_id="ORD-4521", issue="Charged twice", category="billing", session_id=sid)
show("verified", send("asha", good.read_bytes()))
print("   ticket evidence:", [t.evidence for t in tickets.values()])

customer("ravi")
show("conflict", send("ravi", (root / "mismatch.png").read_bytes()))

customer("blur")
show("blurred", send("blur", (root / "blurred.png").read_bytes()))

customer("eve")
r = show("injected", send("eve", (root / "injected.png").read_bytes()))
print("   upload:", storage.load_index()[r["upload"]["id"]]["status"])

customer("zed")
r = show("unsafe", send("zed", b"MZ\x90\x00" + b"\x00" * 200))
print("   upload:", storage.load_index()[r["upload"]["id"]]["status"])

customer("kim")
show("slow", send("kim", good.read_bytes(), limit=0.5, analyzer=slow))
print("   now:", files.deliver_finished())
jobs.wait_for_jobs(10)
for n in files.deliver_finished():
    print("   later:", n["customer"], n["job_id"], "|", n["reply"][:70])
print("   again:", files.deliver_finished())

clock.set_time(datetime(2026, 10, 7, 9, 1, tzinfo=clock.TIMEZONE))
print("retention:", len(files.housekeeping()["files_deleted"]), "deleted | active left:", len(storage.active_uploads()))

clock.clear_time()
shutil.rmtree(root)