
# StudyEasyBot – AI-Powered Student Assistant 🎓

StudyEasyBot is a Telegram bot that makes study material more **accessible and interactive**.
It can **summarize** long texts/PDFs, **explain** content in simple English, and **answer questions** using a lightweight RAG pipeline.

> **Security Note:** Do **NOT** hardcode your Telegram bot token. Use the provided `.env` approach.

---

## ✨ Features
- 📝 **Summarize** long texts and PDFs into clear bullet points
- 📖 **Explain** content in simple, student-friendly English
- ❓ **Q&A** with context retrieval (RAG-style similarity search)
- 📄 Robust **PDF text extraction** with fallbacks
- ⚡ GPU support for faster generation/embeddings (if available)

---

## 🧠 Tech Stack
- **Transformers**: `google/flan-t5-large` for text generation
- **Sentence-Transformers**: `paraphrase-multilingual-MiniLM-L12-v2` for embeddings
- **FAISS**: fast vector similarity search
- **python-telegram-bot (v20)**: Telegram interface
- **pdfplumber / PyPDF2**: PDF parsing
- **NLTK + emoji**: text cleaning

---

## 📦 Project Structure
```
StudyEasyBot/
├── app.py
├── requirements.txt
├── .env.example
└── core/
    ├── models.py
    ├── rag_store.py
    ├── text_processing.py
    ├── pdf_reader.py
    └── logic.py
```

---

## ⚙️ Setup

1) **Create & activate a virtual environment**
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

2) **Install dependencies**
```bash
pip install -r requirements.txt
```

3) **Add your Telegram token**
- Copy `.env.example` → `.env`
- Put your real token:
```
TELEGRAM_BOT_TOKEN=123456789:ABC-Your-Real-Token
```

> Create a bot via **@BotFather** on Telegram if you don't have one.

---

## ▶️ Run
```bash
python app.py
```
Open Telegram and message your bot. Send a **PDF** or **plain text**, then use the keyboard buttons:
- **Summarize Text 📝**
- **Explain Text 📖**
- **Ask Questions ❓**
- **Clear Memory 🗑️**
- **Help ℹ️**

---

## 🧩 How It Works (Short)
1. Incoming text/PDF → **cleaned** (remove emojis, punctuation noise, optional stopwords).
2. Content is **chunked** and **embedded** → stored in a **FAISS** index.
3. **Summarize/Explain** use a T5 pipeline with prompts.
4. **Q&A** retrieves top-k chunks, then prompts the generator to answer from context.

---

## 📝 Code Walkthrough (Highlights)

### `core/models.py`
- Loads the **text generation** pipeline (Flan-T5) and the **embedder** (MiniLM). Uses GPU if available.

### `core/rag_store.py`
- RAGStore handles **chunking, embedding, indexing, and search** via FAISS.

### `core/text_processing.py`
- `clean_text()` removes emojis and noise, and optionally stopwords. Returns cleaned text + emoji count.

### `core/pdf_reader.py`
- Tries `pdfplumber`, falls back to `PyPDF2` for robust extraction.

### `core/logic.py`
- Implements `generate_summary`, `generate_simplified_explanation`, and `generate_answer` with **prompting** and **async threading** to keep the bot responsive.

### `app.py`
- Telegram **handlers** for `/start`, `/help`, menu selections, PDF uploads, and text messages.
- Uses a **reply keyboard** and a simple per-user memory (`RAGStore`) kept in RAM.

---

## ✅ Tips
- If `faiss-cpu` fails on Windows, install via `conda` or precompiled wheels.
- To speed up, switch to smaller models (e.g., `google/flan-t5-base`) in `core/models.py`.
- For production: persist FAISS index to disk and add auth/limits.

---

## 🔒 License
MIT
