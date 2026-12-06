# Chatbot (joins all tasks)

This folder connects the six tasks into one chatbot. The main app (`app.py`) uses it. See the [main README](../README.md) for the whole project.

## Files

| File | What it does |
|---|---|
| `engine.py` | `handle_message()` for each message, `run_timeouts()` and the background timer |
| `files.py` | Uploaded files: analysis, reply in the customer's language, evidence in the ticket |
| `faq.py` | Reads the FAQs of the training chatbot (`Base_chatbot/dataset.csv`) |
| `run_cases.py` | 18 test cases for the whole chatbot |

## One message

1. Open or restore the session.
2. Check mood, risk, intent and language and write the support reply (Task 1).
3. Ask a question if language or intent is not clear (Task 6). Escalated messages skip this.
4. Answer questions from the knowledge base. If it has nothing, try the training FAQs (Task 4).
5. Make tickets when the case is escalated. A new problem later in the same chat gets a new ticket (Task 2).
6. Save the real reply in the history, and save latency and failures for monitoring (Task 3).

## Background timer

`start_timer()` runs `background_tick()` every minute: the 15 minute escalation, idle sessions, SLA checks, expired files, the knowledge base update schedule and the health check. The **Run timeouts** button in the app does the same thing by hand and also shows the file notifications.

## Test

    python -m chatbot.run_cases      # needs Groq

![Chatbot tests](../Docs/screenshots/chatbot_run_cases.png)
