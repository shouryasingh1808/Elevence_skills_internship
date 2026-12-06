# Base Chatbot (training)

This is the FAQ chatbot I made in the training. I did not change it. See the [main README](../README.md) for the whole project.

## How it works

`dataset.csv` is turned into embeddings and saved in a FAISS index. For a question the closest rows are found and a Groq model answers only from them.

## Files

| File | What it does |
|---|---|
| `main.py` | Streamlit screen |
| `langchain_helper.py` | Builds the index and the question answer chain |
| `dataset.csv` | The FAQ data (76 questions) |

## Use in the main chatbot

The main chatbot reads `dataset.csv` through `chatbot/faq.py`. When the policy documents have no answer for a question, it searches these FAQs with the same search and source check as Task 4.

## Run it alone

Its packages (LangChain, FAISS, embeddings) are not in the main `requirements.txt`. Install them in a separate environment, put `GROQ_API_KEY` in `.env` and run:

    cd Base_chatbot
    streamlit run main.py

Click **Create Knowledgebase** once before asking questions.

## Credits

From the training course repo `aslin72/GEN---AI-course`.
