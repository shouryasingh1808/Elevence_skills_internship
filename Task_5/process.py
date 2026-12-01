"""Task 5 process: stores an upload, analyses it (in the background if slow), records evidence and deletes unsafe files."""

from Task_5 import storage
from Task_5.analyze import analyze_file
from Task_5.evidence import build_evidence, log_evidence
from Task_5.jobs import submit


def analyze_and_record(customer_id, record, message, analyzer):
    path = storage.upload_path(record)
    analysis = analyzer(path, message)
    log_evidence(build_evidence(customer_id, path, analysis, message))
    if analysis["status"] == "rejected":
        storage.delete_upload(record, "rejected: " + "; ".join(analysis["problems"]))
    return analysis


def process_upload(customer_id, data, original_name, message="", limit=None, analyzer=analyze_file):
    record = storage.save_upload(customer_id, data, original_name)
    outcome = submit(customer_id, lambda: analyze_and_record(customer_id, record, message, analyzer), limit)
    return {"upload": record, **outcome}