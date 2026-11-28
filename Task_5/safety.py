"""Task 5 safety: checks that an uploaded file is a safe image or PDF before anything reads it."""

import re
from pathlib import Path

from PIL import Image

from Task_5.config import MAX_FILE_MB, MAX_PIXELS

SIGNATURES = [(b"\x89PNG\r\n\x1a\n", "png"), (b"\xff\xd8\xff", "jpeg"), (b"%PDF-", "pdf")]
EXTENSIONS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".pdf": "pdf"}
ACTIVE_PDF = re.compile(rb"/(JavaScript|JS|Launch|OpenAction|EmbeddedFile)(?![A-Za-z0-9])")


def detect_kind(path):
    with open(path, "rb") as f:
        head = f.read(16)
    for signature, kind in SIGNATURES:
        if head.startswith(signature):
            return kind
    return None


def check_file(path):
    path = Path(path)
    if not path.exists() or path.stat().st_size == 0:
        return {"safe": False, "kind": None, "problems": ["file is missing or empty"]}

    problems = []
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_FILE_MB:
        problems.append(f"file is too large ({size_mb:.1f} MB, limit {MAX_FILE_MB} MB)")

    kind = detect_kind(path)
    if kind is None:
        problems.append("unsupported or unsafe file type (only real PNG, JPEG and PDF files are accepted)")
    elif EXTENSIONS.get(path.suffix.lower()) != kind:
        problems.append(f"file extension '{path.suffix}' does not match the content ({kind})")
    if problems:
        return {"safe": False, "kind": kind, "problems": problems}

    if kind == "pdf":
        if ACTIVE_PDF.search(path.read_bytes()):
            problems.append("PDF contains active content (scripts or embedded files)")
    else:
        try:
            with Image.open(path) as image:
                width, height = image.size
            if width * height > MAX_PIXELS:
                problems.append(f"image is too large ({width * height} pixels, limit {MAX_PIXELS})")
        except Image.DecompressionBombError:
            problems.append("image is too large (possible decompression bomb)")
        except Exception:
            problems.append("image is damaged and cannot be opened")
    return {"safe": not problems, "kind": kind, "problems": problems}