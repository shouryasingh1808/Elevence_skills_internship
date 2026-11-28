import shutil
from pathlib import Path

from PIL import Image

import Task_5.safety as s
from Task_5.make_samples import INVOICE_OK, draw_image

root = Path("Data/test_safety")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)

draw_image(INVOICE_OK, root / "good.png")
Image.open(root / "good.png").convert("RGB").save(root / "good.jpg")
(root / "good.pdf").write_bytes(b"%PDF-1.4\n1 0 obj << /Type /Catalog >> endobj\ntrailer << /Root 1 0 R >>\n%%EOF\n")
(root / "empty.png").write_bytes(b"")
(root / "program.png").write_bytes(b"MZ\x90\x00" + b"\x00" * 200)
(root / "notes.png").write_text("hello", encoding="utf-8")
(root / "page.html").write_text("<script>alert(1)</script>", encoding="utf-8")
(root / "disguised.pdf").write_bytes((root / "good.png").read_bytes())
(root / "active.pdf").write_bytes((root / "good.pdf").read_bytes() + b"\n/JavaScript (app.alert(1))")
(root / "huge.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * (11 * 1024 * 1024))
Image.new("L", (6000, 6000)).save(root / "bomb.png")

for path in sorted(root.iterdir()):
    r = s.check_file(path)
    print(f"{path.name:<14}", "SAFE  " if r["safe"] else "REJECT", r["kind"], "|", "; ".join(r["problems"])[:70])

shutil.rmtree(root)