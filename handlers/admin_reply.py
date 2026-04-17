from aiogram import Router, F, types
from aiogram.filters import Command, CommandObject
from config.settings import ADMIN_CHAT_ID

router = Router()

@router.message(Command("reply"), F.from_user.id == ADMIN_CHAT_ID)
async def cmd_reply(message: types.Message, command: CommandObject, bot):
    if not command.args:
        return await message.answer("Использование: /reply <user_id> <текст>")
    
    parts = command.args.split(maxsplit=1)
    if len(parts) < 2:
        return await message.answer("Укажите ID пользователя и сообщение")
    
    try:
        user_id = int(parts[0])
    except ValueError:
        return await message.answer("Некорректный user_id")
    
    text = parts[1]
    try:
        await bot.send_message(user_id, f"📩 *Сообщение от Кирилла:*\n\n{text}", parse_mode="Markdown")
        await message.answer(f"✅ Сообщение отправлено пользователю {user_id}")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")