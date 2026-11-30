import os
import time
import threading
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import Flask
import telebot

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Переменная окружения BOT_TOKEN не задана в настройках Render!")

# Часовой пояс (Киев / Кривой Рог)
TZ = ZoneInfo("Europe/Kyiv")

# ID чата или канала для авто-рассылки (если нужна — укажи в Render переменную TARGET_CHAT_ID)
TARGET_CHAT_ID = os.getenv("TARGET_CHAT_ID")
MORNING_HOUR = int(os.getenv("MORNING_HOUR", "8"))
MORNING_MINUTE = int(os.getenv("MORNING_MINUTE", "0"))

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
app = Flask(__name__)


@app.route("/")
@app.route("/health")
def health():
    return "OK", 200


def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


@bot.message_handler(commands=["start"])
def cmd_start(message):
    bot.reply_to(
        message,
        f"Доброе утро! Бот работает.\nТвой Chat ID: <code>{message.chat.id}</code>",
    )


@bot.message_handler(commands=["morning", "gm"])
def cmd_morning(message):
    bot.send_message(message.chat.id, "☀️ Доброго ранку! Гарного та продуктивного дня!")


@bot.message_handler(func=lambda m: m.text and "доброе утро" in m.text.lower())
def reply_morning_ru(message):
    bot.reply_to(message, "☀️ Доброе утро! Отличного дня!")


@bot.message_handler(func=lambda m: m.text and "доброго ранку" in m.text.lower())
def reply_morning_ua(message):
    bot.reply_to(message, "☀️ Доброго ранку! Чудового дня!")


def morning_scheduler():
    last_sent_date = None
    while True:
        try:
            now = datetime.now(TZ)
            today_str = now.strftime("%Y-%m-%d")
            if (
                TARGET_CHAT_ID
                and now.hour == MORNING_HOUR
                and now.minute == MORNING_MINUTE
                and last_sent_date != today_str
            ):
                bot.send_message(
                    int(TARGET_CHAT_ID),
                    "☀️ Доброе утро! Хорошего дня и отличного настроения!",
                )
                last_sent_date = today_str
        except Exception as e:
            print(f"[Scheduler Error] {e}", flush=True)
        time.sleep(20)


if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    threading.Thread(target=morning_scheduler, daemon=True).start()
    print("Bot started...", flush=True)

    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=20, skip_pending=True)
        except Exception as e:
            print(f"[Polling Error] {e}", flush=True)
            time.sleep(5)
