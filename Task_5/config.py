"""Task 5 config: folders and OCR settings."""

import shutil
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "Data"
SAMPLE_FOLDER = DATA / "task5_samples"
UPLOAD_FOLDER = DATA / "uploads"

OCR_LANGUAGE = "eng"
TESSERACT_CMD = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"

MAX_FILE_MB = 10
MAX_PIXELS = 25_000_000      
MAX_PDF_PAGES = 5

MIN_WIDTH = 300
MIN_HEIGHT = 200
BLUR_MIN = 100               
OCR_CONFIDENCE_MIN = 60      
MIN_WORDS = 5                

MIN_TEXT_CHARS = 20           
PDF_RENDER_SCALE = 2        
EVIDENCE_FILE = DATA / "task5_evidence.jsonl"
UPLOAD_INDEX = DATA / "task5_uploads.json"
RETENTION_HOURS = 24           
JOB_TIME_LIMIT_SECONDS = 30   
PRODUCT_NAMES = ["laptop bag", "phone case", "smartphone", "headphones", "charger", "laptop"]