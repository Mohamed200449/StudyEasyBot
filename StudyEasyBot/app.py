
"""
app.py
------
Telegram bot entrypoint for StudyEasyBot.
- Loads token from environment (.env supported)
- Provides menu: Summarize, Explain, Ask, Clear, Help
- Accepts PDFs and raw text
"""

import os
import nest_asyncio
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters
)

from core.rag_store import RAGStore
from core.text_processing import clean_text
from core.pdf_reader import read_pdf_content
from core.logic import (
    generate_summary, generate_simplified_explanation,
    generate_answer, process_with_typing_indicator
)

# Enable nested asyncio (useful in notebooks / some environments)
nest_asyncio.apply()

# Load .env for TELEGRAM_BOT_TOKEN
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN or TOKEN.strip() == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
    raise RuntimeError(
        "No TELEGRAM_BOT_TOKEN found. Create a .env file from .env.example and set TELEGRAM_BOT_TOKEN."
    )

# UI Keyboard
MENU_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["Summarize Text 📝", "Explain Text 📖"],
        ["Ask Questions ❓", "Clear Memory 🗑️"],
        ["Help ℹ️"]
    ],
    resize_keyboard=True,
    one_time_keyboard=False
)

# In-memory user states
user_data = {}

# ---------------- Handlers ----------------

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    user_data[user_id] = {"rag": RAGStore(), "mode": None}
    await update.message.reply_text(
        "👋 Welcome to StudyEasyBot!\n\n"
        "I can help you with:\n"
        "• 📝 Summarizing texts and PDFs\n"
        "• 📖 Explaining content in simple English\n"
        "• ❓ Answering questions about your material\n\n"
        "Send me a text or PDF to get started!",
        reply_markup=MENU_KEYBOARD
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🆘 Help:\n\n"
        "• Send a PDF or text\n"
        "• Use the menu to Summarize, Explain, or Ask\n"
        "• Type 'exit' to leave question mode",
        reply_markup=MENU_KEYBOARD
    )

async def handle_menu_selection(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if user_id not in user_data:
        await start_command(update, context)
        return

    choice = update.message.text
    rag_store = user_data[user_id]["rag"]

    if "Summarize" in choice:
        if not rag_store.chunks:
            await update.message.reply_text("⚠️ No content loaded yet. Please send a PDF or text first.")
            return
        await update.message.reply_text("⏳ Generating summary...")
        summary = await process_with_typing_indicator(update, context, generate_summary, " ".join(rag_store.chunks))
        if summary:
            await update.message.reply_text(f"📝 Summary:\n\n{summary}\n\nChoose another option 👇", reply_markup=MENU_KEYBOARD)

    elif "Explain" in choice:
        if not rag_store.chunks:
            await update.message.reply_text("⚠️ No content loaded yet. Please send a PDF or text first.")
            return
        await update.message.reply_text("⏳ Generating explanation...")
        explanation = await process_with_typing_indicator(update, context, generate_simplified_explanation, " ".join(rag_store.chunks))
        if explanation:
            await update.message.reply_text(f"📖 Explanation:\n\n{explanation}\n\nChoose another option 👇", reply_markup=MENU_KEYBOARD)

    elif "Ask" in choice:
        user_data[user_id]["mode"] = "qa"
        await update.message.reply_text(
            "💬 Ask any question about the content.\nType 'exit' to return.",
            reply_markup=ReplyKeyboardMarkup([["exit"]], resize_keyboard=True)
        )

    elif "Clear" in choice:
        user_data[user_id] = {"rag": RAGStore(), "mode": None}
        await update.message.reply_text("🧹 Memory cleared. Send a new document.", reply_markup=MENU_KEYBOARD)

    elif "Help" in choice:
        await help_command(update, context)

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if user_id not in user_data:
        user_data[user_id] = {"rag": RAGStore(), "mode": None}

    await update.message.reply_text("⏳ Processing your PDF...")
    try:
        file = await update.message.document.get_file()
        file_bytes = await file.download_as_bytearray()
        text = read_pdf_content(file_bytes)

        if not text.strip():
            await update.message.reply_text("⚠️ Could not read text from PDF.")
            return

        clean_text_content, _ = clean_text(text)
        user_data[user_id]["rag"].add_text(clean_text_content, source="document")

        await update.message.reply_text(
            "✅ PDF processed!\nNow choose: Summarize, Explain, or Ask Questions",
            reply_markup=MENU_KEYBOARD
        )
    except Exception as e:
        await update.message.reply_text("❌ Failed to process PDF.")

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if user_id not in user_data:
        await start_command(update, context)
        return

    text = update.message.text.strip()

    if text.lower() in ["exit", "quit"]:
        user_data[user_id]["mode"] = None
        await update.message.reply_text("Back to main menu.", reply_markup=MENU_KEYBOARD)
        return

    if user_data[user_id].get("mode") == "qa":
        rag_store = user_data[user_id]["rag"]
        if not rag_store.chunks:
            await update.message.reply_text("⚠️ No content to answer questions.")
            return
        await update.message.reply_text("🔍 Finding answer...")
        results = rag_store.search(text, top_k=3)
        contexts = [res[0] for res in results]
        answer = await process_with_typing_indicator(update, context, generate_answer, text, contexts)
        await update.message.reply_text(f"❓ {text}\n\n💡 {answer}\n\nAsk more or type 'exit'.")
    else:
        from core.text_processing import clean_text
        clean_text_content, _ = clean_text(text)
        user_data[user_id]["rag"].add_text(clean_text_content, source="text")
        await update.message.reply_text(
            "✅ Text saved!\nNow choose: Summarize, Explain, or Ask Questions",
            reply_markup=MENU_KEYBOARD
        )

def setup_application() -> ApplicationBuilder:
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.Regex("^(Summarize|Explain|Ask|Clear|Help)"), handle_menu_selection))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    app.add_handler(MessageHandler(filters.Document.PDF, handle_document))
    return app

async def run_bot():
    app = setup_application()
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_bot())
