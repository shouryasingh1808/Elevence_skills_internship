import shutil
from datetime import datetime, timedelta
from pathlib import Path

from Task_1 import config as clock
from Task_5 import config
import Task_5.storage as storage

root = Path("Data/test_storage")
shutil.rmtree(root, ignore_errors=True)
config.UPLOAD_FOLDER = root / "uploads"
config.UPLOAD_INDEX = root / "index.json"
t0 = datetime(2026, 10, 6, 9, 0, tzinfo=clock.TIMEZONE)


def at(minutes):
    clock.set_time(t0 + timedelta(minutes=minutes))


def show(label):
    deleted = storage.purge_expired()
    files = sorted(p.name for p in config.UPLOAD_FOLDER.iterdir())
    print(f"{label:<26} deleted {deleted} | files left {files}")


at(0)
a = storage.save_upload("rahul.sharma@gmail.com", b"\x89PNG data A", "rahul_sharma_card.PNG")
at(60)
b = storage.save_upload("tara", b"%PDF-1.4 data B", "invoice.pdf")
c = storage.save_upload("zed", b"MZ program", "photo.exe")
print(a["file"], b["file"], c["file"])
index_text = config.UPLOAD_INDEX.read_text(encoding="utf-8")
print("original name hidden:", "rahul_sharma" not in index_text, "| customer masked:", "rahul.sharma@gmail.com" not in index_text)
print("expires:", a["expires_at"][:16], b["expires_at"][:16])

at(100)
print("delete unsafe file now:", storage.delete_upload(c, "rejected as unsafe"), "| again:", storage.delete_upload(c, "x"))
at(1439); show("23h 59m after first")
at(1440); show("exactly 24h after first")
at(1440); show("purge again")
at(1500); show("exactly 24h after second")
print("active uploads:", len(storage.active_uploads()))

clock.clear_time()
shutil.rmtree(root)