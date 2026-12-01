"""Task 5 jobs: a file that takes longer than the time limit moves to a background queue."""

from concurrent.futures import ThreadPoolExecutor, wait
from concurrent.futures import TimeoutError as FutureTimeout

from Task_1 import config as clock
from Task_5 import config

executor = ThreadPoolExecutor(max_workers=2)
jobs = {}

NOTICE = ("Your file is taking longer than expected, so it was moved to a background queue ({job_id}). "
          "We will let you know as soon as it is ready.")


def submit(customer_id, work, limit=None):
    limit = config.JOB_TIME_LIMIT_SECONDS if limit is None else limit
    future = executor.submit(work)
    try:
        return {"queued": False, "result": future.result(timeout=limit)}
    except FutureTimeout:
        if future.done():
            try:
                return {"queued": False, "result": future.result()}
            except Exception as e:
                return {"queued": False, "error": str(e)}
        job_id = f"job-{len(jobs) + 1}"
        jobs[job_id] = {"customer": customer_id, "future": future, "created": clock.get_now(), "notified": False}
        return {"queued": True, "job_id": job_id, "notice": NOTICE.format(job_id=job_id)}
    except Exception as e:
        return {"queued": False, "error": str(e)}


def job_status(job_id):
    job = jobs.get(job_id)
    if job is None:
        return {"state": "unknown"}
    future = job["future"]
    if not future.done():
        return {"state": "running"}
    if future.exception() is not None:
        return {"state": "failed", "error": str(future.exception())}
    return {"state": "done", "result": future.result()}


def collect_finished():
    ready = []
    for job_id, job in jobs.items():
        if job["notified"]:
            continue
        status = job_status(job_id)
        if status["state"] in ("done", "failed"):
            job["notified"] = True
            ready.append({"job_id": job_id, "customer": job["customer"], **status})
    return ready


def wait_for_jobs(timeout=10):
    wait([job["future"] for job in jobs.values()], timeout=timeout)