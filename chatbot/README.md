# Chatbot: Joining the Tasks

Connects the six tasks into one conversation. It is used by the main app (`app.py`). The full project overview is in the [main README](../README.md).

## Files

| File | Purpose |
|---|---|
| `engine.py` | `handle_message()` for one customer message, `run_timeouts()` for time-based work |
| `files.py` | Uploads: analysis, reply in the customer's language, ticket evidence, finished background jobs |
| `run_cases.py` | 18 end-to-end cases |

## One message

1. Open, continue or restore the customer's session.
2. Analyse mood, risk, intent and language, and write a support reply (Task 1).
3. Ask for clarification if the language or intent is unclear (Task 6). Escalating messages skip this.
4. Answer questions from the knowledge base (Task 4). Risky or escalating messages do not use it.
5. Create tickets once a session is escalated (Task 2).
6. Record latency, failures and escalations (Task 3).

## Time-based work

`run_timeouts()` applies the 15-minute escalation, ends idle sessions, checks SLAs, deletes expired uploads and returns finished file jobs. Nothing runs it automatically: the app's **Run timeouts** button does.

## Test

    python -m chatbot.run_cases      # needs Groq

The cases cover escalation and ticket creation, session isolation, timeouts, SLA events, knowledge base answers, restricted documents and prompt injection.
