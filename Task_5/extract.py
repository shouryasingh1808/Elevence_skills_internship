"""Task 5 extract: finds order IDs, dates, amounts, product codes and error codes in text (never guesses)."""

import re

from Task_4.query import MONTHS, make_date
from Task_5.config import PRODUCT_NAMES

ORDER_ID = re.compile(r"\b(?:ORD|0RD)[-\s]?(\d{3,})\b", re.I)
INVOICE = re.compile(r"\bINV-\d{4}-\d{3,}\b", re.I)
PRODUCT_CODE = re.compile(r"\b(?!ORD|INV|ERR)[A-Z]{2,5}-\d{3,}\b")
PRODUCT_LINE = re.compile(r"^\s*Product\s*:\s*(.+)$", re.I | re.M)
NUMBER = r"(\d[\d,]*(?:\.\d{1,2})?)"
AMOUNT = re.compile(r"(?:Rs\.?|INR|₹|\$)\s?" + NUMBER, re.I)
AMOUNT_AFTER = re.compile(NUMBER + r"\s?(?:rupees?|rs\b|inr\b)", re.I)
AMOUNT_LABEL = re.compile(r"\b(?:total|amount|amount paid|paid|charged)\s*:\s*" + NUMBER, re.I)
ERROR_CODE = re.compile(r"\berror(?:\s+code)?\s*[:#-]?\s*(0x[0-9A-F]{3,8}|[A-Z]{1,3}-?\d{2,5}|\d{3,5})\b", re.I)
ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
NUMERIC_DATE = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
DAY_FIRST = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s+(\d{4})\b")
MONTH_FIRST = re.compile(r"\b([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b")

NAMES = "|".join(sorted(PRODUCT_NAMES, key=len, reverse=True))
PRODUCT_NAME = re.compile(rf"\b({NAMES})s?\b", re.I)

FIELDS = ["order_ids", "dates", "amounts", "product_codes", "error_codes", "product_names"]

def find_dates(text):
    found = set()
    for year, month, day in ISO_DATE.findall(text):
        found.add(make_date(year, month, day))
    for day, month, year in NUMERIC_DATE.findall(text):
        found.add(make_date(year, month, day))
    for day, name, year in DAY_FIRST.findall(text):
        if name[:3].lower() in MONTHS:
            found.add(make_date(year, MONTHS[name[:3].lower()], day))
    for name, day, year in MONTH_FIRST.findall(text):
        if name[:3].lower() in MONTHS:
            found.add(make_date(year, MONTHS[name[:3].lower()], day))
    return sorted(d.isoformat() for d in found if d is not None)


def clean_error_code(code):
    code = code.upper()
    return "0x" + code[2:] if code.startswith("0X") else code


def extract_facts(text):
    facts = {
        "order_ids": sorted({f"ORD-{digits}" for digits in ORDER_ID.findall(text)}),
        "invoice_numbers": sorted({m.upper() for m in INVOICE.findall(text)}),
        "dates": find_dates(text),
        "amounts": sorted({float(a.replace(",", "")) for pattern in (AMOUNT, AMOUNT_AFTER, AMOUNT_LABEL)
                           for a in pattern.findall(text)}),
        "products": [p.strip() for p in PRODUCT_LINE.findall(text)],
        "product_codes": sorted(set(PRODUCT_CODE.findall(text))),
        "product_names": sorted({name.lower() for name in PRODUCT_NAME.findall(text)}),
        "error_codes": sorted({clean_error_code(c) for c in ERROR_CODE.findall(text)}),
    }
    facts["missing"] = [field for field in FIELDS if not facts[field]]
    return facts