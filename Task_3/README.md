# Task 3: Knowledge Base Update Pipeline

Brings new documents into the knowledge base safely: bad files are kept out, a new version must pass tests, and an unhealthy version is rolled back. The full project overview is in the [main README](../README.md).

## Flow

1. **Access check.** Running an update or a rollback needs the `admin` role. Every attempt is written to an audit log.
2. **Scan** `Data/incoming/` for `.txt` files. Unchanged and duplicate documents (same content hash) are skipped.
3. **Validate.** Required header fields, version, dates, access level, empty body and prompt injection. Failed files go to `Data/quarantine/` with a reason file. Emails, phone and card numbers are masked.
4. **Build a candidate version** in `Data/versions/` (active documents plus accepted files).
5. **Quality gate.** The golden questions run on the active and the candidate version. Any drop in accuracy or grounding rejects the update. A very low baseline accuracy is treated as a service problem, not a bad document.
6. **Activate** only inside the maintenance window (02:00 to 04:00). Otherwise the version stays pending.
7. **Health check** after activation. A failed or crashed check rolls back to the previous version.

The scheduler runs at 02:00 and retries a failed run after 15, 30 and 60 minutes. The monitor records latency, failures, confidence, escalations and failed updates, and raises alerts.

## Files

| File | Purpose |
|---|---|
| `config.py` | Folders, thresholds, window, schedule, roles |
| `scanner.py` | New, modified and duplicate detection, manifest |
| `validator.py`, `security.py` | Document checks, injection patterns, masking |
| `intake.py`, `quarantine.py` | Sorting incoming files, storing rejected ones |
| `versions.py` | Candidate versions, snapshots, restore |
| `quality.py`, `health.py` | Golden-question evaluation and health check |
| `activation.py` | Maintenance window, activation, rollback |
| `access.py`, `monitor.py` | Roles, audit log, metrics and alerts |
| `pipeline.py`, `scheduler.py` | One full update run, timed runs and retries |

## Run

    python -m Task_3.run_cases       # 12 cases in a sandbox
    streamlit run app_task3.py       # demo on a copy of the knowledge base

The cases use simulated quality and health checks, so they test the pipeline logic, not the LLM's answers. They cover unauthorised access, duplicates, invalid files, prompt injection, the maintenance window, a quality drop, an unhealthy update, a service outage, scheduler retries and manual rollback.

![Task 3 tests](../Docs/screenshots/task3_run_cases.jpeg)

## Known limits

- Only `.txt` documents are accepted.
- The scheduler runs inside the app timer (every minute). If the app is not running at 02:00, the update waits till it starts again.
- The update does not lock the folders, so two runs at the same time are not protected.
- The health check asks only a small sample of the golden questions.
