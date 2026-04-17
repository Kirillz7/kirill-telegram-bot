from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from keyboards.feedback import rating_keyboard
from keyboards.inline import main_menu
from database import crud
from config.settings import ADMIN_CHAT_ID
from keyboards.admin import feedback_moderation_keyboard

router = Router()

class FeedbackForm(StatesGroup):
    waiting_rating = State()
    waiting_text = State()

@router.message(Command("feedback"))
async def cmd_feedback(message: types.Message, state: FSMContext):
    await message.answer("Оцените работу Кирилла от 1 до 5:", reply_markup=rating_keyboard())
    await state.set_state(FeedbackForm.waiting_rating)

@router.callback_query(F.data.startswith("rate_"), FeedbackForm.waiting_rating)
async def rating_chosen(callback: types.CallbackQuery, state: FSMContext):
    rating = int(callback.data.split("_")[1])
    await state.update_data(rating=rating)
    await callback.message.edit_text(f"Спасибо за оценку {rating}⭐! Напишите ваш отзыв (текст):")
    await state.set_state(FeedbackForm.waiting_text)
    await callback.answer()

@router.message(FeedbackForm.waiting_text)
async def feedback_text(message: types.Message, state: FSMContext, bot):
    data = await state.get_data()
    rating = data['rating']
    user = message.from_user
    fid = crud.save_feedback(user.id, user.username or "", user.full_name, rating, message.text)
    await bot.send_message(
        ADMIN_CHAT_ID,
        f"⭐ Новый отзыв #{fid}\nОт: {user.full_name} (@{user.username})\nОценка: {rating}\n\n{message.text}",
        reply_markup=feedback_moderation_keyboard(fid)
    )
    await message.answer("✅ Спасибо за отзыв! Он появится после проверки.", reply_markup=main_menu())
    await state.clear()

@router.message(Command("reviews"))
async def show_reviews(message: types.Message):
    reviews = crud.get_feedback(only_published=True, limit=5)
    if not reviews:
        return await message.answer("Пока нет опубликованных отзывов.", reply_markup=main_menu())
    text = "⭐ *Отзывы учеников и клиентов*\n\n"
    for r in reviews:
        text += f"*{r[3]}* (оценка {r[4]}): {r[5]}\n\n"
    await message.answer(text, parse_mode="Markdown", reply_markup=main_menu())