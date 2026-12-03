"""Day 9 - bot.py - Telegram capstone for SmartLib.
Students chat with the bot. Borrow requests pause the team and are
sent to the librarian's Telegram with Approve / Decline buttons.
Only the librarian (ADMIN_CHAT_ID) can press those buttons."""
import os
import asyncio
import logging
import uuid
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler,
                          CallbackQueryHandler, filters, ContextTypes)
from langgraph.types import Command
from team import team

load_dotenv()
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
logger = logging.getLogger("smartlib")

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ADMIN_CHAT_ID = int(os.environ.get("ADMIN_CHAT_ID", "0"))
pending = {}  # thread_id -> {"chat_id": ..., "request": ...}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello! I am the SmartLib Library Assistant. "
        "Ask me to search a book, check availability, or borrow a book.")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    state = {"message": text, "intent": "", "reply": "", "request": None,
             "pending_request": None, "done": [], "next": "", "post": ""}
    result = await asyncio.to_thread(team.invoke, state, config, {"recursion_limit": 15})
    if result.get("__interrupt__"):
        req = result.get("pending_request") or {}
        pending[thread_id] = {"chat_id": update.effective_chat.id, "request": req}
        buttons = InlineKeyboardMarkup([[
            InlineKeyboardButton("Approve", callback_data=f"approve:{thread_id}"),
            InlineKeyboardButton("Decline", callback_data=f"decline:{thread_id}"),
        ]])
        await context.bot.send_message(
            ADMIN_CHAT_ID,
            f"New borrow request\nMember: {req.get('member_name')}\n"
            f"Book: {req.get('book_title')}\nCopies: {req.get('copies')}\n"
            f"Date: {req.get('borrow_date')}",
            reply_markup=buttons)
        await update.message.reply_text("Your request is sent to the librarian for approval.")
    else:
        await update.message.reply_text(result.get("reply", "Thanks! We will get back to you."))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_CHAT_ID:
        await query.edit_message_text("You are not authorised to approve requests.")
        return
    action, thread_id = query.data.split(":", 1)
    item = pending.pop(thread_id, None)
    if item is None:
        await query.edit_message_text("This approval has expired.")
        return
    config = {"configurable": {"thread_id": thread_id}}
    result = await asyncio.to_thread(team.invoke, Command(resume="yes" if action == "approve" else "no"),
                                     config, {"recursion_limit": 15})
    reply = result.get("reply", "Done.")
    await query.edit_message_text(reply)
    await context.bot.send_message(item["chat_id"], reply)


def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.add_handler(CallbackQueryHandler(on_button))
    app.run_polling()


if __name__ == "__main__":
    main()
