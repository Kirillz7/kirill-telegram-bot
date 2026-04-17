from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from keyboards.inline import main_menu, websites_menu
from handlers.mode import get_user_mode
from utils.ai_helper import ask_ai
from database.crud import upsert_user
from pathlib import Path
from aiogram.types import FSInputFile

router = Router()
BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

@router.message(Command("start"))
async def cmd_start(message: Message):
    upsert_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    
    # Первое сообщение: приветствие и меню
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Я — бот Кирилла. Помогу с выбором техники Apple, разработкой, VPN и подготовкой к экзаменам.\n\n"
        "⚠️ *Внимание:* бот находится в стадии бета-тестирования.\n\n"
        "Выбери интересующее направление:",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )
    
    # Второе сообщение: фото с анонсом запуска
    BASE_DIR = Path(__file__).resolve().parent.parent
    photo_path = BASE_DIR / "media" / "launch.jpeg"
    caption = (
        "🚀 *Мы открылись!*\n\n"
        "Бот официально запущен и готов принимать заявки 24/7. "
        "Все разделы активны: Apple, разработка, VPN, образование.\n\n"
        "Спасибо, что вы с нами с первого дня!"
    )
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await message.answer_photo(photo, caption=caption, parse_mode="Markdown")
    else:
        await message.answer(caption, parse_mode="Markdown")

@router.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        "🤖 *Помощь по боту*\n\n"
        "Я помогаю по 4 направлениям:\n"
        "🍏 *Техника Apple* — консультация\n"
        "💻 *Разработка* — заказ сайтов\n"
        "🛡️ *VPN* — подключение\n"
        "📚 *Образование* — подготовка к ЕГЭ/ОГЭ\n\n"
        "📌 *Команды:*\n"
        "/start — главное меню\n"
        "/help — это сообщение\n"
        "/sites — перейти на сайты проектов\n"
        "/news — последние новости\n"
        "/feedback — оставить отзыв\n"
        "/reviews — прочитать отзывы"
    )
    await message.answer(text, parse_mode="Markdown", reply_markup=main_menu())

@router.message(Command("sites"))
async def cmd_sites(message: Message):
    photo_path = MEDIA_DIR / "sites.jpg"
    caption = (
        "🌐 *Наши сайты*\n\n"
        "Выберите проект, чтобы перейти на сайт:\n\n"
        "🛒 *Kirill Store* — Apple-техника\n"
        "📱 *Tech & Edu* — портфолио\n"
        "🎓 *90+ Академия* — подготовка\n"
        "🛡️ *VPN Защита* — VPN\n"
        "💻 *Kirill Dev* — разработка"
    )
    if photo_path.exists():
        photo = FSInputFile(photo_path)
        await message.answer_photo(photo, caption=caption, parse_mode="Markdown", reply_markup=websites_menu())
    else:
        await message.answer(caption, parse_mode="Markdown", reply_markup=websites_menu())

@router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery):
    # Удаляем текущее сообщение (если оно ещё существует)
    try:
        await callback.message.delete()
    except Exception:
        pass
    # Отправляем новое сообщение с главным меню
    await callback.message.answer("Выбери интересующее направление:", reply_markup=main_menu())
    await callback.answer()

# Хендлер для всех текстовых сообщений, кроме команд
@router.message(F.text, ~F.text.startswith('/'))
async def handle_free_text(message: Message):
    user_id = message.from_user.id
    upsert_user(user_id, message.from_user.username, message.from_user.full_name)
    mode = get_user_mode(user_id)
    if mode == "ai":
        await message.answer("🤖 Думаю...")
        answer = await ask_ai(message.text)
        await message.answer(answer)
    else:
        await message.answer(
            "📩 Чтобы оставить заявку, выберите нужный раздел в меню.\n"
            "Или переключитесь на ИИ-режим для быстрых ответов.",
            reply_markup=main_menu()
        )