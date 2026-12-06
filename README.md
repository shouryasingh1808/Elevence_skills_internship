# Elevence Support Chatbot

This is my internship project for Elevence Skills. It is a customer support chatbot. It reads how the customer feels, answers questions from a knowledge base, checks files that the customer uploads, talks in a few languages and makes support tickets when a problem is not solved.

I used Python, Streamlit, the Groq API (`openai/gpt-oss-120b`), scikit-learn and Tesseract OCR.

## The 6 tasks

| Task | What I built | Folder |
|---|---|---|
| 1 | Mood and risk detection, escalation, queues | [Task_1](Task_1/README.md) |
| 2 | Support tickets, priority, SLA, agents | [Task_2](Task_2/README.md) |
| 3 | Knowledge base update pipeline | [Task_3](Task_3/README.md) |
| 4 | Knowledge assistant with sources | [Task_4](Task_4/README.md) |
| 5 | Screenshots, invoices and PDFs | [Task_5](Task_5/README.md) |
| 6 | Languages and sessions | [Task_6](Task_6/README.md) |

All tasks are joined in one chatbot ([chatbot](chatbot/README.md)). The chatbot I made in the training is in [Base_chatbot](Base_chatbot/README.md), and its FAQ data is also used as a fallback answer source.

## Main idea

The LLM only reads and writes text (mood, intent, answers, translations). The decisions are made by normal Python rules: when to escalate, which queue, which priority, who can see a document, if a file is okay. This way the result is the same every time and it is easy to test. For time based cases I use a fake clock (`set_time`).

## How one message goes

1. Session is opened or restored (Task 6).
2. Mood, risk, intent and language are checked (Task 1, 6).
3. If the language or intent is not clear, the bot asks a question (Task 6).
4. Questions are answered from the knowledge base, and if nothing is found, from the training FAQs (Task 4).
5. If the case is escalated, tickets are made (Task 2).
6. Latency and failures are saved for monitoring (Task 3).

A timer in the background runs every minute for the things that must happen without a message: the 15 minute timeout, idle sessions, SLA checks, expired files, and the knowledge base update schedule.

## Folders

| Folder / file | What is inside |
|---|---|
| `Task_1` to `Task_6` | Code of each task, with its own README and test runner |
| `chatbot/` | Joins everything (`engine.py`, `files.py`, `faq.py`) |
| `app.py` | Main app |
| `app_task1.py` to `app_task6.py` | One demo app for each task |
| `Data/` | Knowledge base documents and test cases |
| `Base_chatbot/` | Chatbot from the training |
| `Docs/screenshots/` | Screenshots of test runs |

## How to run

1. Python 3.12 or newer.
2. Install Tesseract OCR (Windows: installer, Mac: `brew install tesseract`, Linux: `sudo apt install tesseract-ocr`). The path is found automatically if it is in PATH.
3. Make a virtual environment and install the packages:

        python -m venv .venv
        source .venv/bin/activate        # Windows: .venv\Scripts\activate
        pip install -r requirements.txt

4. Make a `.env` file with your key:

        GROQ_API_KEY=your_key_here

5. Start the app:

        streamlit run app.py

In the sidebar there is a fake time option and a **Run timeouts** button. The same work is also done by the background timer.

## Tests

| Command | Cases |
|---|---|
| `python -m Task_1.run_cases` | 14 |
| `python -m Task_2.run_cases` | 15 |
| `python -m Task_3.run_cases` | 12 |
| `python -m Task_4.run_cases` | 14 |
| `python -m Task_5.run_cases` | 15 |
| `python -m Task_6.run_cases` | 18 |
| `python -m chatbot.run_cases` | 18 |

Task 1, 2, 4, 6 and chatbot call the Groq API, so one result can sometimes change between runs. Task 3 uses a fake quality check and Task 5 only needs Tesseract.

## Limits

- Tickets, sessions and the file queue are kept in memory. They are lost when the app restarts.
- User level, region and customer ID are chosen in the demo. A real system would use a login.
- Injection detection looks for English phrases only.
- The background timer runs only while the app is running.

## Credits

The base chatbot is from the training course repo `aslin72/GEN---AI-course`.
