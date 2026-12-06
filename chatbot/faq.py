"""Chatbot FAQ: turns the training chatbot's dataset (Base_chatbot/dataset.csv) into documents the knowledge assistant can search."""

import csv
from datetime import date
from pathlib import Path

FAQ_FILE = Path(__file__).resolve().parent.parent / "Base_chatbot" / "dataset.csv"


def load_faqs(path=FAQ_FILE):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [{"doc_id": f"faq_{n}", "title": row["prompt"], "version": 1, "product": "all",
             "region": "global", "access": "public", "effective": date.min, "expires": None,
             "file": f"dataset.csv row {n}", "text": f"{row['prompt']} {row['response']}"}
            for n, row in enumerate(rows, start=1)]
