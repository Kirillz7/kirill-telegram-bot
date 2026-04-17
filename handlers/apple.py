import os
from pathlib import Path
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile
from keyboards.inline import apple_menu, back_to_main, main_menu
from states.forms import AppleConsult
from utils.notifications import notify_admin

router = Router()

BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

@router.callback_query(F.data == "project_apple")
async def project_apple(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "apple.jpeg"
    caption = (
        "🍏 *Техника Apple*\n\n"
        "Профессиональный подбор и продажа iPhone, Mac, iPad.\n"
        "Помогу выбрать модель, оценить состояние и избежать переплат.\n\n"
        "Что хотите сделать?"
    )
    # Удаляем сообщение главного меню
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=apple_menu())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=apple_menu())
    await callback.answer()

@router.callback_query(F.data == "apple_consult")
async def apple_consult_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📝 Опишите ваш вопрос по технике Apple (модель, бюджет, пожелания).\n"
        "Я передам Кириллу, и он свяжется с вами.",
        reply_markup=back_to_main()
    )
    await state.set_state(AppleConsult.waiting_question)
    await callback.answer()

@router.message(AppleConsult.waiting_question)
async def apple_consult_receive(message: types.Message, state: FSMContext, bot):
    user = message.from_user
    text = (
        f"🍏 *Новая консультация по Apple*\n\n"
        f"От: @{user.username or 'нет username'} (ID: {user.id})\n"
        f"Имя: {user.full_name}\n\n"
        f"Вопрос:\n{message.text}"
    )
    await notify_admin(
        bot=bot,
        text=text,
        project="Apple",
        user_id=user.id,
        username=user.username or "",
        full_name=user.full_name,
        message_text=message.text
    )
    await message.answer(
        "✅ Ваш вопрос отправлен! Кирилл свяжется с вами в ближайшее время.",
        reply_markup=main_menu()
    )
    await state.clear()