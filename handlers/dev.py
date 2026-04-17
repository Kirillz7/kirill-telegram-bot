from pathlib import Path
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile
from keyboards.inline import dev_menu, back_to_main, main_menu
from states.forms import DevOrder
from utils.notifications import notify_admin

router = Router()
BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

@router.callback_query(F.data == "project_dev")
async def project_dev(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "dev.jpeg"
    caption = (
        "💻 *Разработка сайтов и приложений*\n\n"
        "Создаю под ключ: лендинги, интернет-магазины, веб-приложения.\n"
        "Опыт тестировщика в Альфа-Банке — делаю надёжно.\n\n"
        "Что дальше?"
    )
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=dev_menu())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=dev_menu())
    await callback.answer()

@router.callback_query(F.data == "dev_order")
async def dev_order_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📋 Опишите ваш проект: что нужно сделать, цели, сроки, бюджет (если есть).\n"
        "Кирилл изучит и свяжется для обсуждения.",
        reply_markup=back_to_main()
    )
    await state.set_state(DevOrder.waiting_description)
    await callback.answer()

@router.message(DevOrder.waiting_description)
async def dev_order_receive(message: types.Message, state: FSMContext, bot):
    user = message.from_user
    text = (
        f"💻 *Новая заявка на разработку*\n\n"
        f"От: @{user.username or 'нет username'} (ID: {user.id})\n"
        f"Имя: {user.full_name}\n\n"
        f"Описание:\n{message.text}"
    )
    await notify_admin(
        bot=bot,
        text=text,
        project="Dev",
        user_id=user.id,
        username=user.username or "",
        full_name=user.full_name,
        message_text=message.text
    )
    await message.answer(
        "✅ Заявка отправлена! Кирилл свяжется с вами для обсуждения.",
        reply_markup=main_menu()
    )
    await state.clear()