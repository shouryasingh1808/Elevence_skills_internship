import shutil
from pathlib import Path

from PIL import Image

from Task_5.make_samples import INVOICE_OK, draw_image, make_scanned_pdf, make_text_pdf
from Task_5.pdf import read_pdf
from Task_5.safety import check_file

root = Path("Data/test_pdf")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)

png = draw_image(INVOICE_OK, root / "invoice.png")
make_text_pdf(INVOICE_OK, root / "text.pdf")
make_scanned_pdf(png, root / "scanned.pdf")
pages = [Image.open(png).convert("RGB") for _ in range(7)]
pages[0].save(root / "long.pdf", "PDF", save_all=True, append_images=pages[1:])
(root / "broken.pdf").write_bytes(b"%PDF-1.4\nthis is not a real pdf")

for name in ["text.pdf", "scanned.pdf", "long.pdf", "broken.pdf"]:
    safe = check_file(root / name)["safe"]
    r = read_pdf(root / name)
    print(f"{name:<12} safe: {safe} | pages: {r['pages']} | sources: {r['sources']} | conf: {r['confidence']} | {r['problems']}")
    print("             ORD-4521 found:", "ORD-4521" in r["text"])

shutil.rmtree(root)