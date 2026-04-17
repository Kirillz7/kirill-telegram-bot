from aiogram import Router, F, types
from aiogram.filters import Command, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config.settings import ADMIN_CHAT_ID
from database import crud
from keyboards.admin import admin_main_keyboard

router = Router()

class NewsForm(StatesGroup):
    waiting_title = State()
    waiting_content = State()
    waiting_photo = State()
    waiting_edit_id = State()
    waiting_edit_title = State()
    waiting_edit_content = State()

@router.message(Command("addnews"), F.from_user.id == ADMIN_CHAT_ID)
async def add_news_start(message: types.Message, state: FSMContext):
    await message.answer("Введите заголовок новости:")
    await state.set_state(NewsForm.waiting_title)

@router.message(NewsForm.waiting_title)
async def news_title_received(message: types.Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("Теперь введите текст новости:")
    await state.set_state(NewsForm.waiting_content)

@router.message(NewsForm.waiting_content)
async def news_content_received(message: types.Message, state: FSMContext):
    await state.update_data(content=message.text)
    await message.answer("Прикрепите фото (или напишите 'нет'):")
    await state.set_state(NewsForm.waiting_photo)

@router.message(NewsForm.waiting_photo, F.photo | F.text.casefold() == "нет")
async def news_photo_received(message: types.Message, state: FSMContext):
    data = await state.get_data()
    photo_id = None
    if message.photo:
        photo_id = message.photo[-1].file_id
    crud.add_news(data['title'], data['content'], photo_id)
    await message.answer("✅ Новость добавлена!", reply_markup=admin_main_keyboard())
    await state.clear()

@router.message(Command("delnews"), F.from_user.id == ADMIN_CHAT_ID)
async def del_news(message: types.Message, command: CommandObject):
    if not command.args:
        return await message.answer("Укажите ID новости: /delnews 3")
    try:
        nid = int(command.args)
    except ValueError:
        return await message.answer("ID должен быть числом")
    crud.delete_news(nid)
    await message.answer(f"✅ Новость {nid} удалена")

# Команды editnews оставлены без изменений (можно доработать поддержку фото при редактировании)