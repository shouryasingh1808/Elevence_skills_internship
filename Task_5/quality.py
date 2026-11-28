"""Task 5 quality: decides whether an image is clear enough to trust the OCR result."""

from PIL import Image, ImageFilter, ImageStat

from Task_5.config import BLUR_MIN, MIN_HEIGHT, MIN_WIDTH, MIN_WORDS, OCR_CONFIDENCE_MIN

LAPLACIAN = ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1, offset=128)


def sharpness(path):
    with Image.open(path) as image:
        gray = image.convert("L")
    if gray.width > 1000:
        gray = gray.resize((1000, round(gray.height * 1000 / gray.width)))
    return ImageStat.Stat(gray.filter(LAPLACIAN)).var[0]


def assess_quality(path, ocr):
    with Image.open(path) as image:
        width, height = image.size

    problems = []
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        problems.append(f"image is too small ({width}x{height}, needs at least {MIN_WIDTH}x{MIN_HEIGHT})")
    sharp = sharpness(path)
    if sharp < BLUR_MIN:
        problems.append(f"image looks blurred (sharpness {sharp:.0f}, needs {BLUR_MIN})")
    if ocr["confidence"] < OCR_CONFIDENCE_MIN:
        problems.append(f"text is hard to read (OCR confidence {ocr['confidence']}, needs {OCR_CONFIDENCE_MIN})")
    if len(ocr["text"].split()) < MIN_WORDS:
        problems.append("almost no readable text found in the image")
    return {"ok": not problems, "problems": problems, "sharpness": round(sharp), "ocr_confidence": ocr["confidence"]}