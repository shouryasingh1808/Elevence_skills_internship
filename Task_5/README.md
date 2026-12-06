# Task 5: Screenshot and Invoice Analysis

Reads an uploaded image or PDF, compares it with what the customer wrote and keeps it only as long as needed. The full project overview is in the [main README](../README.md).

## Flow

1. **Store** the upload under a generated name, with an expiry time.
2. **Safety check.** Only real PNG, JPEG and PDF files (checked by content, not only the extension), with size, pixel and page limits. PDFs with scripts or embedded files are rejected.
3. **Read.** Tesseract OCR for images and scanned pages; the text layer for text PDFs.
4. **Injection check.** A file containing instructions is rejected.
5. **Quality check.** A small, blurred or hard-to-read file asks for a better one.
6. **Extract facts** with regular expressions: order ID, date, amount (`Rs 499`, `499 INR`, `Total: 1,499.00`), product name, product code, error code. Missing values stay empty and are never guessed.
7. **Compare** with the customer's messages.

| Status | Meaning |
|---|---|
| `verified` | Something matches and nothing conflicts |
| `conflict` | A value differs; the customer is asked, the file is not assumed to be right |
| `unverified` | Nothing could be compared |
| `needs_better_file` | The file cannot be read reliably |
| `rejected` | Unsafe or injected; deleted at once |

A file that takes more than 30 seconds moves to a background queue and the customer is notified once. Files are deleted after 24 hours. Logs mask emails, phone and card numbers.

In the chatbot, `chatbot/files.py` replies in the customer's language and attaches the file to the ticket as evidence.

## Files

| File | Purpose |
|---|---|
| `config.py` | Limits, thresholds, retention, folders, Tesseract path |
| `safety.py`, `quality.py` | File safety and image quality |
| `ocr.py`, `pdf.py` | Text reading |
| `extract.py`, `compare.py` | Facts and comparison |
| `analyze.py` | Joins the checks into one verdict |
| `storage.py`, `evidence.py` | Uploads, retention, masked evidence log |
| `jobs.py`, `process.py` | Background queue and the full upload flow |
| `make_samples.py` | Draws sample invoices and PDFs |

## Run

    python -m Task_5.run_cases       # 15 cases in a sandbox
    streamlit run app_task5.py       # demo

The cases cover clean, mismatched, blurred, tiny and empty images, text and scanned PDFs, hidden instructions, a disguised program, missing values, masked logs, delayed processing, expiry and ticket evidence.

![Task 5 tests](../Docs/screenshots/task5_run_cases.jpeg)

## Known limits

- OCR is set to English only and can misread characters.
- Facts are found by patterns, so unusual formats are missed.
- Product names are found from a fixed list (`PRODUCT_NAMES` in `config.py`).
- Product photos are not understood. Only the text in the picture is read, there is no image recognition.
- Uploaded files are stored unencrypted until they expire.
- Expired files are deleted only when the cleanup runs (**Run timeouts**), and queued results are delivered when the app checks again.
- A file is compared with all the customer's messages in the session, so two orders in one conversation can be confused.
- The injection and active-PDF checks are basic and are not a replacement for a malware scanner.
