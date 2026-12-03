# Elevence Support Chatbot

A customer-support chatbot that understands how the customer feels, answers from a controlled knowledge base, checks uploaded files, works in several languages and turns unresolved problems into prioritised support tickets.

Built with Python, Streamlit, the Groq LLM API (`openai/gpt-oss-120b`), scikit-learn and Tesseract OCR.

## Tasks

| Task | What it adds | Details |
|---|---|---|
| 1. Sentiment and escalation | Mood and risk detection, tone-based replies, escalation, time-based queues | [Task_1](Task_1/README.md) |
| 2. Ticketing | Ticket extraction, priority, SLA, agent routing, duplicates, handoff note | [Task_2](Task_2/README.md) |
| 3. Knowledge base updates | Validation, quarantine, quality gate, versions, rollback, scheduler, monitoring | [Task_3](Task_3/README.md) |
| 4. Knowledge assistant | Cited answers with access, date, region and product rules | [Task_4](Task_4/README.md) |
| 5. File analysis | Safe upload, OCR, comparison with the customer's claim, retention | [Task_5](Task_5/README.md) |
| 6. Multilingual and sessions | English, Hindi, Hinglish, Spanish, French; session summaries | [Task_6](Task_6/README.md) |

## Design idea

The LLM **understands and writes** text (mood, intent, extracted details, answers, translations). Rules in Python **decide** (escalation, queue, priority, deadline, document access, file verdict, activation and rollback). Decisions are therefore predictable and testable, and a simulated clock (`set_time`) makes time-based cases reproducible.

## How a message flows

`chatbot/engine.py`: open or restore the session (6), analyse the message (1), pick the language (6), ask for clarification if unsure (6), answer from the knowledge base for questions (4), create tickets if escalated (2), record monitoring data (3). Uploaded files go through `chatbot/files.py` (5).

## Project structure

| Folder / file | Purpose |
|---|---|
| `Task_1/` to `Task_6/` | One package per task, each with its own README |
| [`chatbot/`](chatbot/README.md) | Joins the tasks: `engine.py` (messages), `files.py` (uploads) |
| `app.py` | Main Streamlit app |
| `app_task1.py` to `app_task6.py` | Separate demo per task |
| `Data/` | Knowledge base, test cases and runtime data |
| [`Base_chatbot/`](Base_chatbot/README.md) | Chatbot from the training course (separate from the main app) |
| `Docs/screenshots/` | Test run screenshots |

## Setup

1. Python 3.12 or newer (required by the pinned NumPy version).
2. Install Tesseract OCR (macOS: `brew install tesseract`, Ubuntu: `sudo apt install tesseract-ocr`, Windows: the Tesseract installer). Set `TESSERACT_CMD` in `Task_5/config.py` to its path, or `None` if it is on the PATH.
3. Create a virtual environment and install the packages:

        python -m venv .venv
        source .venv/bin/activate        # Windows: .venv\Scripts\activate
        pip install -r requirements.txt
        pip install pytesseract pypdfium2 scikit-learn

4. Create a `.env` file in the project root:

        GROQ_API_KEY=your_key_here

5. Start the app:

        streamlit run app.py

## Using the app

The sidebar selects the customer ID, user level, region and an optional fake time. **Run timeouts** applies the 15-minute escalation, ends idle sessions, checks SLAs, deletes expired files and delivers finished file jobs.

## Tests

| Command | Cases | Needs |
|---|---|---|
| `python -m Task_1.run_cases` | 14 | Groq |
| `python -m Task_2.run_cases` | 15 | Groq |
| `python -m Task_3.run_cases` | 12 | simulated quality and health checks |
| `python -m Task_4.run_cases` | 14 | Groq |
| `python -m Task_5.run_cases` | 15 | Tesseract |
| `python -m Task_6.run_cases` | 18 | Groq |
| `python -m chatbot.run_cases` | 18 | Groq |

Runners that call the LLM can occasionally differ between runs.

## Known limits

- Tickets, sessions and the background file queue are held in memory and are lost on restart.
- The user level, region and customer ID are chosen in the demo. A real system would take them from a login.
- Prompt-injection detection is a list of English patterns and cannot catch every wording.

## Credits

The base chatbot comes from the training course repository (`aslin72/GEN---AI-course`) and was adapted for this internship.
