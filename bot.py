
import os
import sqlite3
from datetime import date
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

db = sqlite3.connect("cloud.db", check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0,
    daily TEXT
)
""")
db.commit()

def add_user(uid):
    db.execute("INSERT OR IGNORE INTO users (id) VALUES (?)", (uid,))
    db.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    add_user(update.effective_user.id)
    await update.message.reply_text(
        "☁️ Добро пожаловать в Облако!\n"
        "Твоя игровая валюта — ☁️ Облако.\n\n"
        "Команды:\n"
        "/balance — баланс\n"
        "/daily — получить ежедневную награду"
    )

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    add_user(uid)
    amount = db.execute(
        "SELECT balance FROM users WHERE id=?", (uid,)
    ).fetchone()[0]
    await update.message.reply_text(f"☁️ Твой баланс: {amount} Облаков")

async def daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    add_user(uid)
    today = date.today().isoformat()

    last = db.execute(
        "SELECT daily FROM users WHERE id=?", (uid,)
    ).fetchone()[0]

    if last == today:
        await update.message.reply_text("☁️ Ты уже получил награду сегодня!")
        return

    db.execute(
        "UPDATE users SET balance=balance+100, daily=? WHERE id=?",
        (today, uid)
    )
    db.commit()
    await update.message.reply_text("🎁 Ты получил 100 Облаков!")

if not TOKEN:
    raise RuntimeError("Добавь BOT_TOKEN в переменные окружения")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("balance", balance))
app.add_handler(CommandHandler("daily", daily))

app.run_polling()
