
"""
core/logic.py
--------------
High-level functions for:
- generate_summary
- generate_simplified_explanation
- generate_answer
and a helper to show "typing" status while doing heavy work.
"""
from typing import List
import asyncio
from telegram import Update
from telegram.ext import ContextTypes

from .models import load_generation_pipeline
from .rag_store import RAGStore

# Lazy-load the pipeline once
_text2text_pipe, _model = load_generation_pipeline()

async def generate_summary(text: str) -> str:
    """Summarize long text in 3-4 points per chunk and join results."""
    chunks = RAGStore.chunk_text(text, 800)
    summaries = []
    for chunk in chunks:
        prompt = f"Summarize the following text in 3-4 clear points:\n\n{chunk}"
        out = await asyncio.to_thread(
            _text2text_pipe,
            prompt,
            max_length=200,
            min_length=60,
            do_sample=True,
            temperature=0.7,
            num_beams=4,
            early_stopping=True
        )
        if out and len(out) > 0:
            summary = out[0]['generated_text'].strip()
            if summary:
                summaries.append(summary)
    final = "\n\n".join(summaries)
    return final if final.strip() else "No summary could be generated."

async def generate_simplified_explanation(text: str) -> str:
    """Explain content in simple English suitable for a high-school student."""
    chunks = RAGStore.chunk_text(text, 700)
    explanations = []
    for chunk in chunks:
        prompt = ("Explain this text in simple English for a high school student. "
                  "Use short sentences and clear language:\n\n" + chunk)
        out = await asyncio.to_thread(
            _text2text_pipe,
            prompt,
            max_length=250,
            min_length=80,
            do_sample=True,
            temperature=0.6,
            num_beams=4,
            early_stopping=True
        )
        if out and len(out) > 0:
            explanation = out[0]['generated_text'].strip()
            if explanation:
                explanations.append(explanation)
    final = "\n\n".join(explanations)
    return final if final.strip() else "No explanation could be generated."

async def generate_answer(question: str, contexts: List[str]) -> str:
    """Answer a question from given contexts (RAG-style)."""
    context_text = "\n".join(contexts[:3])
    prompt = (
        "Answer the question based on the context below. "
        "If the answer is not in the context, say 'I don't know'.\n\n"
        f"Context:\n{context_text}\n\nQuestion: {question}\nAnswer:"
    )
    out = await asyncio.to_thread(
        _text2text_pipe,
        prompt,
        max_length=300,
        do_sample=True,
        temperature=0.5,
        num_beams=3
    )
    if out and len(out) > 0:
        answer = out[0]['generated_text'].strip()
        return answer if answer else "I don't know."
    return "I don't know."

async def process_with_typing_indicator(update: Update, context: ContextTypes.DEFAULT_TYPE, task, *args):
    """Show 'typing...' while heavy work runs in a thread pool."""
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    try:
        return await task(*args)
    except Exception:
        await update.message.reply_text("❌ An error occurred during processing. Please try again.")
        return None
