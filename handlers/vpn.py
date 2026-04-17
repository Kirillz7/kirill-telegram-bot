from pathlib import Path
from aiogram import Router, F, types
from aiogram.types import FSInputFile
from keyboards.inline import vpn_menu

router = Router()
BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

@router.callback_query(F.data == "project_vpn")
async def project_vpn(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "vpn.jpeg"
    caption = (
        "🛡️ *VPN-сервис*\n\n"
        "Надёжный VPN с защитой и стабильной скоростью.\n"
        "Идеально для учёбы, работы, путешествий.\n\n"
        "*Тарифы:*\n"
        "• 1 месяц — 199 ₽\n"
        "• 3 месяца — 525 ₽ (≈175 ₽/мес)\n"
        "• 6 месяцев — 920 ₽ (≈153 ₽/мес)\n"
        "• 12 месяцев — 1580 ₽ (≈132 ₽/мес)\n\n"
        "🔧 Настройка входит в стоимость.\n\n"
        "Выберите действие:"
    )
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=vpn_menu())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=vpn_menu())
    await callback.answer()