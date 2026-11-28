"""Task 5 OCR: reads text from an image with Tesseract."""

import pytesseract
from PIL import Image

from Task_5.config import OCR_LANGUAGE, TESSERACT_CMD

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def read_pil(image):
    data = pytesseract.image_to_data(image.convert("RGB"), lang=OCR_LANGUAGE,
                                     output_type=pytesseract.Output.DICT)
    lines, confidences = {}, []
    for i, word in enumerate(data["text"]):
        if not word.strip():
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        lines.setdefault(key, []).append(word)
        if float(data["conf"][i]) >= 0:
            confidences.append(float(data["conf"][i]))
    text = "\n".join(" ".join(words) for words in lines.values())
    confidence = sum(confidences) / len(confidences) if confidences else 0.0
    return {"text": text, "confidence": round(confidence, 1)}


def read_image(path):
    with Image.open(path) as image:
        return read_pil(image)