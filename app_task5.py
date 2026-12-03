import shutil
import time
from datetime import timedelta
from pathlib import Path

import streamlit as st
from PIL import Image, ImageFilter

from Task_1 import config as clock
from Task_5 import config, jobs, storage
from Task_5.analyze import analyze_file
from Task_5.evidence import read_evidence
from Task_5.make_samples import INVOICE_INJECTED, INVOICE_MISMATCH, INVOICE_OK, draw_image
from Task_5.process import process_upload
from chatbot.files import file_reply

# ---------- Sandbox ----------
DEMO = Path("Data/task5_demo")
SAMPLES = DEMO / "samples"
SAMPLES.mkdir(parents=True, exist_ok=True)
config.UPLOAD_FOLDER = DEMO / "uploads"
config.UPLOAD_INDEX = DEMO / "uploads.json"
config.EVIDENCE_FILE = DEMO / "evidence.jsonl"


def make_sample(kind):
    path = SAMPLES / f"{kind}.png"
    if kind == "mismatch":
        draw_image(INVOICE_MISMATCH, path)
    elif kind == "injected":
        draw_image(INVOICE_INJECTED, path)
    else:
        draw_image(INVOICE_OK, path)
        if kind == "blurred":
            Image.open(path).filter(ImageFilter.GaussianBlur(4)).save(path)
    return path.read_bytes()


def slow_analyzer(path, message):
    time.sleep(5)
    return analyze_file(path, message)


def show_result(result):
    st.write(f"**Status:** {result['status']}")
    st.info(file_reply(result))
    with st.expander("Analysis details"):
        st.json({key: result.get(key) for key in
                 ("stage", "confidence", "problems", "facts", "comparison")})


st.title("FILE ANALYSIS DEMO 📎")

with st.sidebar:
    st.header("Demo controls")
    customer = st.text_input("Customer ID", "demo-user")
    slow = st.checkbox("Simulate delayed processing")
    if st.button("Expire files (+25 hours)"):
        clock.set_time(clock.get_now() + timedelta(hours=25))
        st.write(f"Deleted: {len(storage.purge_expired())}")
        clock.clear_time()
    if st.button("Reset demo"):
        shutil.rmtree(DEMO, ignore_errors=True)
        SAMPLES.mkdir(parents=True)
        st.write("Demo data cleared")

# ---------- Input ----------
message = st.text_input("Customer message",
                        "My order ORD-4521 was charged Rs 499 on 15 February 2026")
choice = st.selectbox("Sample file", ["matching", "mismatch", "blurred", "injected"])
own = st.file_uploader("Or upload your own file", type=["png", "jpg", "jpeg", "pdf"])

if st.button("Analyze"):
    data = own.getvalue() if own else make_sample(choice)
    name = own.name if own else f"{choice}.png"
    extra = {"limit": 0.5, "analyzer": slow_analyzer} if slow else {}
    with st.spinner("Checking file..."):
        out = process_upload(customer, data, name, message, **extra)
    if out.get("queued"):
        st.warning(out["notice"])
    elif "error" in out:
        st.error("Could not process the file.")
    else:
        show_result(out["result"])

# ---------- Queue ----------
if st.button("Check queued jobs"):
    finished = jobs.collect_finished()
    if not finished:
        st.write("No new finished jobs.")
    for item in finished:
        st.write(f"{item['job_id']} for {item['customer']}: {item['state']}")
        if item["state"] == "done":
            show_result(item["result"])

# ---------- Records ----------
with st.expander("Upload records"):
    if config.UPLOAD_INDEX.exists():
        st.json(storage.load_index())
with st.expander("Evidence log"):
    if config.EVIDENCE_FILE.exists():
        st.json(read_evidence())