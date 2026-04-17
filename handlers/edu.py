import asyncio
from pathlib import Path
from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile
from keyboards.inline import edu_menu, back_to_main, main_menu
from states.forms import EducationOrder
from utils.notifications import notify_admin

router = Router()
BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

async def send_reminder(bot: Bot, user_id: int):
    await asyncio.sleep(86400)
    try:
        await bot.send_message(
            user_id,
            "⏰ *Напоминание*\n\n"
            "Вы недавно интересовались подготовкой к ЕГЭ/ОГЭ. "
            "Не забудьте записаться на бесплатную диагностику! 🎓\n\n"
            "Напишите /start и выберите раздел «Образование».",
            parse_mode="Markdown"
        )
    except Exception:
        pass

@router.callback_query(F.data == "project_edu")
async def project_edu(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "edu.jpeg"
    caption = (
        "📚 *Подготовка к экзаменам*\n\n"
        "Математика, физика, информатика — ЕГЭ, ОГЭ, олимпиады.\n\n"
        "*Мои результаты ЕГЭ-2025:*\n"
        "• Русский — 98\n"
        "• Математика — 92\n"
        "• Информатика — 96\n\n"
        "Работаю в Умскул — учу тому, что реально нужно.\n\n"
    )
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=edu_menu())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=edu_menu())
    await callback.answer()

@router.callback_query(F.data == "edu_order")
async def edu_order_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📝 Напишите: класс, предмет(ы), текущий уровень и цель (ЕГЭ/ОГЭ/олимпиада).\n"
        "Кирилл свяжется для назначения бесплатной диагностики.",
        reply_markup=back_to_main()
    )
    await state.set_state(EducationOrder.waiting_info)
    await callback.answer()

@router.message(EducationOrder.waiting_info)
async def edu_order_receive(message: types.Message, state: FSMContext, bot: Bot):
    user = message.from_user
    text = (
        f"📚 *Новая заявка на обучение*\n\n"
        f"От: @{user.username or 'нет username'} (ID: {user.id})\n"
        f"Имя: {user.full_name}\n\n"
        f"Информация:\n{message.text}"
    )
    await notify_admin(
        bot=bot,
        text=text,
        project="Education",
        user_id=user.id,
        username=user.username or "",
        full_name=user.full_name,
        message_text=message.text
    )
    await message.answer(
        "✅ Заявка отправлена! Кирилл свяжется с вами для бесплатной диагностики.",
        reply_markup=main_menu()
    )
    await state.clear()
    asyncio.create_task(send_reminder(bot, user.id))