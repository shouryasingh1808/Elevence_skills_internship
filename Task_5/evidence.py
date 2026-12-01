"""Task 5 evidence: a masked record of every analysed file (no raw personal or payment data in logs)."""

import hashlib
import json
from pathlib import Path

from Task_1 import config as clock
from Task_2.masking import mask_text
from Task_5 import config
from Task_5.extract import FIELDS

SAFE_SUFFIXES = (".png", ".jpg", ".jpeg", ".pdf")


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe_name(path, digest):
    suffix = Path(path).suffix.lower()
    return digest[:12] + (suffix if suffix in SAFE_SUFFIXES else ".bin")


def short(text, limit=150):
    return mask_text(" ".join((text or "").split()))[:limit]


def build_evidence(customer_id, path, analysis, message=""):
    digest = file_digest(path)
    facts = analysis["facts"] or {}
    return {
        "time": clock.get_now().isoformat(),
        "customer": mask_text(str(customer_id)),
        "file": safe_name(path, digest),
        "sha256": digest[:16],
        "status": analysis["status"],
        "stage": analysis["stage"],
        "problems": [mask_text(p) for p in analysis["problems"]],
        "ocr_confidence": analysis["confidence"],
        "found": [f for f in FIELDS if facts.get(f)],
        "missing": facts.get("missing", []),
        "text_excerpt": short(analysis["text"]),
        "message_excerpt": short(message),
    }


def log_evidence(record):
    try:
        config.EVIDENCE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(config.EVIDENCE_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return record


def read_evidence():
    if not config.EVIDENCE_FILE.exists():
        return []
    lines = config.EVIDENCE_FILE.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]