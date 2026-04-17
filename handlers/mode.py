from pathlib import Path
from aiogram import Router, F, types
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from keyboards.inline import main_menu

router = Router()
user_mode = {}
BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

def get_user_mode(user_id: int) -> str:
    return user_mode.get(user_id, "human")

@router.callback_query(F.data == "mode_select")
async def mode_select(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "mode.jpeg"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Человек (Кирилл)", callback_data="mode_human")],
        [InlineKeyboardButton(text="🤖 ИИ-помощник", callback_data="mode_ai")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ])
    caption = "🤖 *Режим общения*\n\nВыберите, с кем хотите общаться:"
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=keyboard)
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(F.data.startswith("mode_"))
async def mode_set(callback: types.CallbackQuery):
    mode = callback.data.split("_")[1]
    user_mode[callback.from_user.id] = mode
    text = "✅ Теперь вы общаетесь с ИИ-помощником." if mode == "ai" else "✅ Вы переключились на общение с Кириллом."
    await callback.message.delete()
    await callback.message.answer(text, reply_markup=main_menu())
    await callback.answer()