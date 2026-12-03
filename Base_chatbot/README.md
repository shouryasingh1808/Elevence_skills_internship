# Base Chatbot

The FAQ chatbot from the training course, kept as the starting point of this internship. It is separate from the main app. The full project overview is in the [main README](../README.md).

## How it works

`dataset.csv` is turned into embeddings (`hkunlp/instructor-large`) and stored in a FAISS index. A question retrieves the closest rows, and a Groq model (`llama-3.3-70b-versatile`) answers only from them.

## Files

| File | Purpose |
|---|---|
| `main.py` | Streamlit screen |
| `langchain_helper.py` | Index building and the question-answer chain |
| `dataset.csv` | FAQ data |

## Run

Its libraries (LangChain, FAISS, embedding packages) are **not** in the main `requirements.txt`, so install them separately. Run from inside this folder, with `GROQ_API_KEY` in `.env`:

    cd Base_chatbot
    streamlit run main.py

Press **Create Knowledgebase** once before asking questions.

## Credits

Adapted from the training course repository `aslin72/GEN---AI-course`.
