import asyncio
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Переменная BOT_TOKEN не задана в настройках Render!")

TZ = ZoneInfo("Europe/Kyiv")
TARGET_CHAT_ID = os.getenv("TARGET_CHAT_ID")
MORNING_HOUR = int(os.getenv("MORNING_HOUR", "8"))
MORNING_MINUTE = int(os.getenv("MORNING_MINUTE", "0"))

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


async def health_check(request: web.Request) -> web.Response:
    return web.Response(text="OK", status=200)


async def start_web_server() -> None:
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        f"☀️ Доброе утро! Бот запущен.\nТвой Chat ID: <code>{message.chat.id}</code>"
    )


@dp.message(Command("morning", "gm"))
async def cmd_morning(message: Message) -> None:
    await message.answer("☀️ Доброго ранку! Гарного та продуктивного дня!")


@dp.message(F.text.lower().contains("доброе утро"))
async def reply_ru(message: Message) -> None:
    await message.reply("☀️ Доброе утро! Отличного дня!")


@dp.message(F.text.lower().contains("доброго ранку"))
async def reply_ua(message: Message) -> None:
    await message.reply("☀️ Доброго ранку! Чудового дня!")


async def morning_scheduler() -> None:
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
                await bot.send_message(
                    int(TARGET_CHAT_ID),
                    "☀️ Доброе утро! Хорошего дня и отличного настроения!",
                )
                last_sent_date = today_str
        except Exception as e:
            print(f"[Scheduler Error] {e}", flush=True)
        await asyncio.sleep(20)


async def main() -> None:
    await start_web_server()
    asyncio.create_task(morning_scheduler())
    await bot.delete_webhook(drop_pending_updates=True)
    print("Bot started...", flush=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
