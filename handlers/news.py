from aiogram import Router, types
from aiogram.filters import Command
from keyboards.inline import main_menu
from database import crud

router = Router()

@router.message(Command("news"))
async def cmd_news(message: types.Message):
    news_list = crud.get_news(limit=3)
    if not news_list:
        return await message.answer("Пока новостей нет.", reply_markup=main_menu())

    for n in news_list:
        caption = f"*{n[1]}*\n\n{n[2]}"
        if n[3]:  # есть photo_id
            await message.answer_photo(n[3], caption=caption, parse_mode="Markdown")
        else:
            await message.answer(caption, parse_mode="Markdown")
    await message.answer("Выберите действие:", reply_markup=main_menu())