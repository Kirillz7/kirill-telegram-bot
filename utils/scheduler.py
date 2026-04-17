from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from config.settings import ADMIN_CHAT_ID
from database import crud

async def check_unprocessed(bot: Bot, admin_id: int):
    count = crud.get_unprocessed_count()
    if count > 0:
        await bot.send_message(admin_id, f"⚠️ Внимание! Необработанных заявок: {count}")

def setup_scheduler(bot: Bot):
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_unprocessed, 'interval', hours=24, args=(bot, ADMIN_CHAT_ID))
    scheduler.start()
    return scheduler