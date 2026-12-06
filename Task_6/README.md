# Task 6: Multilingual Support and Sessions

Lets customers write in their own language and continue a conversation after a break. The full project overview is in the [main README](../README.md).

## Languages

English, Hindi (Devanagari), Hinglish (Roman letters), Spanish and French.

- A question is translated to English, answered from the knowledge base and translated back.
- Order IDs, codes, numbers, citation markers and file names must survive translation. A translation that loses one is retried, and is not used if it still fails.
- Fixed messages (refusal, failure) are written by hand for each language.
- If an English knowledge base search finds nothing, spelling is corrected and the search is tried once more.

## Clarification

The bot asks instead of guessing when the language is unclear or unsupported, or the intent confidence is below 0.6. Risky and escalating messages are never delayed by this. A short follow-up (up to 4 words) is joined to the earlier question.

## Sessions

- One session per customer; it ends after 30 minutes without activity.
- An ended session is summarised, with personal data masked.
- A return within 24 hours restores the summary; later, the session starts fresh.
- Customers' conversations are kept separate.

## Files

| File | Purpose |
|---|---|
| `config.py` | Languages, confidence limits, session timings |
| `translate.py`, `entities.py` | Translation and the preserved-values check |
| `clarify.py` | When and what to ask |
| `sessions.py`, `summary.py` | Session lifetime, summary and restore |
| `run_cases.py` | 18 cases |

## Run

    python -m Task_6.run_cases       # needs Groq
    streamlit run app_task6.py       # demo

The cases cover each language, switching language, a complaint with a question, spelling mistakes, follow-ups, unsupported languages, the 30-minute and 24-hour boundaries, customer isolation and a corrected order ID.

![Task 6 tests](../Docs/screenshots/task6_run_cases.jpeg)

## Known limits

- Sessions are held in memory and are lost on restart.
- Translation quality depends on the LLM; the value check does not verify meaning.
- Only the listed languages are supported.
