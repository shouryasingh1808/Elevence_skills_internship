"""Task 5 storage: keeps uploaded files for the retention period only, then deletes them."""

import json
import threading
from datetime import datetime, timedelta
from pathlib import Path

from Task_1 import config as clock
from Task_2.masking import mask_text
from Task_5 import config

lock = threading.RLock()
SAFE_SUFFIXES = (".png", ".jpg", ".jpeg", ".pdf")


def load_index():
    if not config.UPLOAD_INDEX.exists():
        return {}
    return json.loads(config.UPLOAD_INDEX.read_text(encoding="utf-8"))


def save_index(index):
    config.UPLOAD_INDEX.parent.mkdir(parents=True, exist_ok=True)
    config.UPLOAD_INDEX.write_text(json.dumps(index, indent=2), encoding="utf-8")


def upload_path(record):
    return config.UPLOAD_FOLDER / record["file"]


def save_upload(customer_id, data, original_name):
    suffix = Path(original_name).suffix.lower()
    with lock:
        index = load_index()
        record_id = f"up-{len(index) + 1:04d}"
        file_name = record_id + (suffix if suffix in SAFE_SUFFIXES else ".bin")
        config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        (config.UPLOAD_FOLDER / file_name).write_bytes(data)
        now = clock.get_now()
        record = {"id": record_id, "customer": mask_text(str(customer_id)), "file": file_name,
                  "status": "stored", "uploaded_at": now.isoformat(),
                  "expires_at": (now + timedelta(hours=config.RETENTION_HOURS)).isoformat()}
        index[record_id] = record
        save_index(index)
        return record


def delete_upload(record, reason):
    with lock:
        index = load_index()
        entry = index.get(record["id"])
        if entry is None or entry["status"] != "stored":
            return False
        path = upload_path(entry)
        if path.exists():
            path.unlink()
        entry.update(status="deleted", deleted_at=clock.get_now().isoformat(), reason=reason)
        save_index(index)
        return True


def purge_expired():
    now = clock.get_now()
    deleted = []
    with lock:
        for entry in list(load_index().values()):
            if entry["status"] == "stored" and datetime.fromisoformat(entry["expires_at"]) <= now:
                if delete_upload(entry, "retention period over"):
                    deleted.append(entry["id"])
    return deleted


def active_uploads():
    return [e for e in load_index().values() if e["status"] == "stored"]