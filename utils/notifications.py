from aiogram import Bot
from config.settings import ADMIN_CHAT_ID
from database import crud
from keyboards.admin import application_detail_keyboard

async def notify_admin(
    bot: Bot,
    text: str,
    project: str,
    user_id: int,
    username: str,
    full_name: str,
    message_text: str
):
    # Сохраняем заявку в БД
    app_id = crud.save_application(project, user_id, username, full_name, message_text)
    
    # Добавляем ID заявки в текст уведомления
    full_text = text + f"\n\n🆔 ID: {app_id}"
    
    # Отправляем админу с кнопкой быстрого просмотра
    await bot.send_message(
        ADMIN_CHAT_ID,
        full_text,
        parse_mode="Markdown",
        reply_markup=application_detail_keyboard(app_id, project)
    )