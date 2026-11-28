import shutil
from pathlib import Path

from PIL import Image, ImageFilter

from Task_5.make_samples import INVOICE_OK, draw_image
from Task_5.ocr import read_image
from Task_5.quality import assess_quality

root = Path("Data/test_quality5")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)

good = draw_image(INVOICE_OK, root / "good.png")
Image.open(good).filter(ImageFilter.GaussianBlur(1.5)).save(root / "slightly_blurred.png")
Image.open(good).filter(ImageFilter.GaussianBlur(4)).save(root / "blurred.png")
Image.open(good).resize((240, 140)).save(root / "tiny.png")
draw_image(["ok"], root / "almost_empty.png")

for path in sorted(root.glob("*.png")):
    r = assess_quality(path, read_image(path))
    print(f"{path.name:<20} sharp {r['sharpness']:>5} | ocr {r['ocr_confidence']:>5} | {'OK    ' if r['ok'] else 'REJECT'} {r['problems']}")

shutil.rmtree(root)