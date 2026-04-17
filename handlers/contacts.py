from pathlib import Path
from aiogram import Router, F, types
from aiogram.types import FSInputFile
from keyboards.inline import blog_keyboard, contacts_keyboard, websites_menu

router = Router()
BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

@router.callback_query(F.data == "project_blog")
async def project_blog(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "blog.jpeg"
    caption = (
        "✨ *Личный блог Кирилла*\n\n"
        "Мысли, находки и лайфхаки из всех сфер.\n\n"
        "👉 [Подписаться](https://t.me/+iMr2P2Gqw3YyODUy)"
    )
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=blog_keyboard())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=blog_keyboard(), disable_web_page_preview=True)
    await callback.answer()

@router.callback_query(F.data == "websites")
async def show_websites(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "sites.jpeg"
    caption = (
        "🌐 *Наши сайты*\n\n"
        "Выберите проект, чтобы перейти на сайт:\n\n"
        "🛒 *Kirill Store* — премиальная Apple-техника\n"
        "📱 *Tech & Edu* — главное портфолио\n"
        "🎓 *90+ Академия* — подготовка к ЕГЭ/ОГЭ\n"
        "🛡️ *VPN Защита* — быстрый и безопасный VPN\n"
        "💻 *Kirill Dev* — разработка сайтов и приложений"
    )
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=websites_menu())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=websites_menu())
    await callback.answer()

@router.callback_query(F.data == "contacts")
async def contacts(callback: types.CallbackQuery):
    photo_path = MEDIA_DIR / "contacts.jpeg"
    caption = (
        "📞 *Способы связи*\n\n"
        "• Telegram: @zerukirill\n"
        "• WhatsApp: +7 (999) 963-22-00\n"
        "• ВКонтакте: vk.ru/zerukirill\n\n"
        "Предпочтительный способ — Telegram."
    )
    await callback.message.delete()
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await callback.message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=contacts_keyboard())
    else:
        await callback.message.answer(caption, parse_mode="Markdown", reply_markup=contacts_keyboard())
    await callback.answer()