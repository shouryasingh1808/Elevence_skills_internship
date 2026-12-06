"""Chatbot files: handles uploaded images and PDFs (Task 5) inside a conversation."""

from Task_1.pipeline import get_state
from Task_2.tickets import tickets
from Task_5 import jobs, storage
from Task_5.process import process_upload
from Task_6.config import BASE_LANGUAGE, SUMMARY_MARKER
from Task_6.summary import begin_session
from Task_6.translate import translate_answer, translate_question

session_language = {}
session_files = {}
job_context = {}

FIELD_NAMES = {"order_ids": "order ID", "dates": "date", "amounts": "amount",
               "product_codes": "product code", "error_codes": "error code",
               "product_names": "product"}
FRIENDLY = [("blurred", "the image is blurred"), ("too small", "the image is too small"),
            ("hard to read", "the text is hard to read"),
            ("almost no readable text", "there is almost no readable text")]


def remember_language(session_id, language):
    session_language[session_id] = language


def claim_text(session_id):
    history = get_state(session_id).history
    return "\n".join(m["content"] for m in history
                     if m["role"] == "customer" or m["content"].startswith(SUMMARY_MARKER))


def english_claim(session_id):
    text = claim_text(session_id)
    language = session_language.get(session_id, BASE_LANGUAGE)
    if language == BASE_LANGUAGE or not text:
        return text
    translated = translate_question(text, language)
    return translated["text"] if translated["ok"] else text


def localize(text, language):
    if language == BASE_LANGUAGE:
        return text
    translated = translate_answer(text, language)
    return translated["text"] if translated["ok"] else text


def join_names(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def fmt(value):
    return str(int(value)) if isinstance(value, float) and value.is_integer() else str(value)


def friendly(problem):
    lowered = problem.lower()
    for key, text in FRIENDLY:
        if key in lowered:
            return text
    return problem


def file_reply(analysis):
    status = analysis["status"]
    if status == "verified":
        names = join_names([FIELD_NAMES[f] for f in analysis["comparison"]["matches"]])
        return (f"Thank you, I checked your file. The {names} in it match what you wrote. "
                "I added the file as evidence to your case.")
    if status == "unverified":
        wanted = analysis["comparison"]["unverified"]
        if wanted:
            names = join_names([FIELD_NAMES[f] for f in wanted])
            return (f"I received your file, but I could not find the {names} you mentioned in it, "
                    "so I cannot verify it. A support agent will check the file.")
        return "I received your file and added it as evidence to your case. A support agent will review it."
    if status == "conflict":
        lines = "; ".join(
            f"{FIELD_NAMES[c['field']]}: you wrote {', '.join(fmt(v) for v in c['message'])}, "
            f"the file shows {', '.join(fmt(v) for v in c['file'])}"
            for c in analysis["comparison"]["conflicts"])
        return (f"The file does not match what you wrote: {lines}. "
                "Please check the details and send the correct file, or tell me the correct value.")
    if status == "needs_better_file":
        reasons = "; ".join(friendly(p) for p in analysis["problems"])
        return f"I could not read your file well enough: {reasons}. Please send a clearer photo or another file."
    if analysis["stage"] == "injection":
        return ("I cannot accept this file because it contains instructions that I do not follow. "
                "Please send a normal photo or document.")
    reasons = "; ".join(analysis["problems"])
    return f"I cannot accept this file: {reasons}. Please send a normal PNG, JPEG or PDF file."


def sync_evidence(session_id):
    labels = session_files.get(session_id, [])
    for ticket in tickets.values():
        if ticket.session_id == session_id:
            for label in labels:
                if label not in ticket.evidence:
                    ticket.evidence.append(label)


def note_evidence(session_id, upload, analysis):
    if analysis["status"] in ("verified", "unverified", "conflict"):
        label = f"file {upload['file']} ({analysis['status']})"
        labels = session_files.setdefault(session_id, [])
        if label not in labels:
            labels.append(label)
    sync_evidence(session_id)


def handle_upload(customer_id, data, original_name, limit=None, analyzer=None):
    session = begin_session(customer_id)
    session_id = session["session_id"]
    language = session_language.get(session_id, BASE_LANGUAGE)
    extra = {} if analyzer is None else {"analyzer": analyzer}
    outcome = process_upload(customer_id, data, original_name, english_claim(session_id), limit=limit, **extra)

    out = {"session": session, "upload": outcome["upload"], "queued": outcome.get("queued", False), "analysis": None}
    if outcome.get("queued"):
        job_context[outcome["job_id"]] = {"session_id": session_id, "language": language, "upload": outcome["upload"]}
        out.update(job_id=outcome["job_id"], reply=localize(outcome["notice"], language))
    elif "error" in outcome:
        out["reply"] = localize("Sorry, I could not process your file right now. "
                                "Please try again in a few minutes or send another file.", language)
    else:
        out["analysis"] = outcome["result"]
        note_evidence(session_id, outcome["upload"], outcome["result"])
        out["reply"] = localize(file_reply(outcome["result"]), language)
    return out


def deliver_finished():
    messages = []
    for item in jobs.collect_finished():
        ctx = job_context.pop(item["job_id"], {"session_id": None, "language": BASE_LANGUAGE, "upload": None})
        if item["state"] == "done":
            if ctx["session_id"] and ctx["upload"]:
                note_evidence(ctx["session_id"], ctx["upload"], item["result"])
            reply = localize(file_reply(item["result"]), ctx["language"])
        else:
            reply = localize("Sorry, I could not process your file. Please send it again or send another file.", ctx["language"])
        messages.append({"customer": item["customer"], "job_id": item["job_id"], "reply": reply})
    return messages


def housekeeping():
    return {"files_deleted": storage.purge_expired(), "file_notifications": deliver_finished()}