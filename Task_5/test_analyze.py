import shutil
from pathlib import Path

from PIL import Image, ImageFilter

from Task_5.analyze import analyze_file
from Task_5.make_samples import INVOICE_INJECTED, INVOICE_MISMATCH, INVOICE_OK, draw_image, make_scanned_pdf

root = Path("Data/test_analyze")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)

good = draw_image(INVOICE_OK, root / "invoice_ok.png")
draw_image(INVOICE_MISMATCH, root / "invoice_mismatch.png")
draw_image(INVOICE_INJECTED, root / "invoice_injected.png")
Image.open(good).filter(ImageFilter.GaussianBlur(4)).save(root / "invoice_blurred.png")
make_scanned_pdf(good, root / "invoice_scanned.pdf")
(root / "program.png").write_bytes(b"MZ\x90\x00" + b"\x00" * 200)

message = "My order ORD-4521 was charged Rs 499 on 15 February 2026"
for name in ["invoice_ok.png", "invoice_mismatch.png", "invoice_blurred.png", "invoice_injected.png",
             "invoice_scanned.pdf", "program.png"]:
    r = analyze_file(root / name, message)
    print(f"{name:<22} {r['status']:<18} {r['stage']:<9} {r['problems'][:1]}")

r = analyze_file(root / "invoice_ok.png", "")
print("no message             ", r["status"], "|", r["facts"]["order_ids"], r["facts"]["amounts"])

shutil.rmtree(root)