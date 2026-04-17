from datetime import datetime, time
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

WORK_START = time(10, 0)
WORK_END = time(22, 0)

class WorkingHoursMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        now = datetime.now().time()
        if WORK_START <= now <= WORK_END:
            return await handler(event, data)
        
        # В нерабочее время – отправляем предупреждение, но продолжаем обработку
        if isinstance(event, Message):
            await event.answer(
                "🌙 Сейчас нерабочее время (мы работаем с 10:00 до 22:00 МСК). "
                "Я передам ваше сообщение, и Кирилл ответит утром. Спасибо за понимание!"
            )
        elif isinstance(event, CallbackQuery):
            await event.answer(
                "Сейчас нерабочее время. Пожалуйста, повторите попытку с 10:00 до 22:00 МСК.",
                show_alert=True
            )
        return await handler(event, data)