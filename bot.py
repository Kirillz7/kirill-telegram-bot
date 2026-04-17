import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config.settings import BOT_TOKEN, ADMIN_CHAT_ID
from database.models import init_db
from utils.scheduler import check_unprocessed

from handlers import (
    common, apple, dev, vpn, edu, contacts,
    admin, admin_news, admin_reply, feedback, news, mode
)

logging.basicConfig(level=logging.INFO)

init_db()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

dp.include_router(common.router)
dp.include_router(apple.router)
dp.include_router(dev.router)
dp.include_router(vpn.router)
dp.include_router(edu.router)
dp.include_router(contacts.router)
dp.include_router(feedback.router)
dp.include_router(news.router)
dp.include_router(admin.router)
dp.include_router(admin_news.router)
dp.include_router(admin_reply.router)
dp.include_router(mode.router)

scheduler = AsyncIOScheduler()

async def on_startup():
    scheduler.add_job(
        check_unprocessed,
        'interval',
        hours=24,
        kwargs={'bot': bot, 'admin_id': ADMIN_CHAT_ID}
    )
    scheduler.start()

async def main():
    await on_startup()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())