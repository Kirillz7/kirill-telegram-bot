import csv
import io
import asyncio
from aiogram import Router, F, types, Bot
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config.settings import ADMIN_CHAT_ID
from keyboards.admin import (
    admin_main_keyboard, applications_list_keyboard,
    application_detail_keyboard, back_to_admin, feedback_moderation_keyboard
)
from database import crud

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_CHAT_ID

# ==================== АДМИН-ПАНЕЛЬ ГЛАВНАЯ ====================
@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("⛔ У вас нет доступа к админ-панели.")
    await message.answer("👑 *Админ-панель*\n\nВыберите раздел:", parse_mode="Markdown", reply_markup=admin_main_keyboard())

@router.callback_query(F.data == "admin_main")
async def admin_main_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    await callback.message.edit_text("👑 *Админ-панель*\n\nВыберите раздел:", parse_mode="Markdown", reply_markup=admin_main_keyboard())
    await callback.answer()

# ==================== ПРОСМОТР ЗАЯВОК ====================
@router.callback_query(F.data.startswith("admin_projects"))
async def admin_projects_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    await callback.message.edit_text("📂 *Заявки по проектам*\n\nВыберите проект:", parse_mode="Markdown", reply_markup=applications_list_keyboard(project_filter=True))
    await callback.answer()

@router.callback_query(F.data.startswith("admin_apps_all"))
async def admin_apps_all(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    page = int(callback.data.split(":")[1]) if ":" in callback.data else 0
    limit = 5
    offset = page * limit
    apps = crud.get_applications(limit=limit, offset=offset)
    total = crud.get_applications_count()
    if not apps:
        await callback.message.edit_text("📭 Заявок пока нет.", reply_markup=back_to_admin())
        return await callback.answer()
    text = f"📋 *Все заявки* ({total} всего)\n\n"
    for app in apps:
        text += f"🆔 {app[0]} | {app[1]} | {app[4][:20]}...\n"
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=applications_list_keyboard(page=page, total=total, limit=limit))
    await callback.answer()

@router.callback_query(F.data.startswith("admin_apps_project:"))
async def admin_apps_by_project(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    parts = callback.data.split(":")
    project = parts[1]
    page = int(parts[2]) if len(parts) > 2 else 0
    limit = 5
    offset = page * limit
    apps = crud.get_applications(project=project, limit=limit, offset=offset)
    total = crud.get_applications_count(project)
    if not apps:
        await callback.message.edit_text(f"📭 Заявок по проекту '{project}' нет.", reply_markup=back_to_admin())
        return await callback.answer()
    text = f"📋 *{project}* ({total} заявок)\n\n"
    for app in apps:
        text += f"🆔 {app[0]} | {app[4][:30]}...\n"
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=applications_list_keyboard(project=project, page=page, total=total, limit=limit))
    await callback.answer()

@router.callback_query(F.data.startswith("admin_app_detail:"))
async def admin_app_detail(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    app_id = int(callback.data.split(":")[1])
    app = crud.get_application_by_id(app_id)
    if not app:
        return await callback.answer("Заявка не найдена", show_alert=True)
    text = (
        f"🆔 *Заявка #{app[0]}*\n"
        f"📂 Проект: {app[1]}\n"
        f"👤 Пользователь: {app[4]} (@{app[3] or 'нет'})\n"
        f"🆔 Telegram ID: {app[2]}\n"
        f"📅 Дата: {app[6]}\n\n"
        f"📝 *Текст:*\n{app[5]}"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=application_detail_keyboard(app_id, project=app[1]))
    await callback.answer()

@router.callback_query(F.data.startswith("admin_app_delete:"))
async def admin_app_delete(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    app_id = int(callback.data.split(":")[1])
    crud.delete_application(app_id)
    await callback.answer("Заявка удалена", show_alert=True)
    await admin_main_callback(callback)

# ==================== СТАТИСТИКА ====================
@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    total = crud.get_applications_count()
    apple = crud.get_applications_count("Apple")
    dev = crud.get_applications_count("Dev")
    vpn = crud.get_applications_count("VPN")
    edu = crud.get_applications_count("Education")
    text = (
        "📊 *Статистика заявок*\n\n"
        f"🍏 Apple: {apple}\n"
        f"💻 Разработка: {dev}\n"
        f"🛡️ VPN: {vpn}\n"
        f"📚 Образование: {edu}\n"
        f"📌 *Всего:* {total}"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=back_to_admin())
    await callback.answer()

# ==================== ЭКСПОРТ ЗАЯВОК ====================
@router.message(Command("export"))
async def export_csv(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("⛔ Нет доступа")
    apps = crud.get_all_applications()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Проект", "User ID", "Username", "ФИО", "Текст", "Дата", "Обработано"])
    for a in apps:
        writer.writerow(a)
    output.seek(0)
    await message.answer_document(BufferedInputFile(output.getvalue().encode(), filename="applications.csv"))

# ==================== ЭКСПОРТ ОТЗЫВОВ ====================
@router.message(Command("export_feedback"), F.from_user.id == ADMIN_CHAT_ID)
async def export_feedback_csv(message: Message):
    feedbacks = crud.get_feedback(only_published=False, limit=1000)
    if not feedbacks:
        return await message.answer("📭 Отзывов пока нет.")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "User ID", "Username", "ФИО", "Оценка", "Текст", "Дата", "Опубликован"])
    for f in feedbacks:
        writer.writerow([f[0], f[1], f[2], f[3], f[4], f[5], f[6], "Да" if f[7] else "Нет"])
    output.seek(0)
    await message.answer_document(
        BufferedInputFile(output.getvalue().encode(), filename="feedbacks.csv"),
        caption=f"📊 Отзывы ({len(feedbacks)} шт.)"
    )

# ==================== ОТВЕТ ПОЛЬЗОВАТЕЛЮ ====================
class ReplyState(StatesGroup):
    waiting_reply_text = State()

@router.callback_query(F.data.startswith("reply_to:"))
async def reply_to_user_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    app_id = int(callback.data.split(":")[1])
    app = crud.get_application_by_id(app_id)
    if not app:
        return await callback.answer("Заявка не найдена")
    await state.update_data(reply_user_id=app[2])
    await callback.message.answer(f"Введите ответ для пользователя (ID {app[2]}):")
    await state.set_state(ReplyState.waiting_reply_text)
    await callback.answer()

@router.message(ReplyState.waiting_reply_text)
async def process_reply_text(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    data = await state.get_data()
    user_id = data['reply_user_id']
    try:
        await bot.send_message(user_id, f"📩 *Сообщение от Кирилла:*\n\n{message.text}", parse_mode="Markdown")
        await message.answer("✅ Ответ отправлен.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")
    await state.clear()

# ==================== РАССЫЛКА ====================
class BroadcastState(StatesGroup):
    waiting_message = State()

@router.message(Command("broadcast"), F.from_user.id == ADMIN_CHAT_ID)
async def broadcast_start(message: Message, state: FSMContext):
    await message.answer(
        "📢 *Рассылка сообщений*\n\n"
        "Введите текст сообщения, которое хотите отправить всем пользователям бота.\n"
        "Поддерживается Markdown.\n\n"
        "Для отмены нажмите /cancel",
        parse_mode="Markdown"
    )
    await state.set_state(BroadcastState.waiting_message)

@router.message(BroadcastState.waiting_message)
async def broadcast_process(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        await state.clear()
        return
    users = crud.get_all_users()
    total = len(users)
    success = 0
    failed = 0
    progress_msg = await message.answer(f"📤 Отправка сообщения {total} пользователям...")
    for user in users:
        user_id = user[0]
        try:
            await bot.send_message(user_id, message.text, parse_mode="Markdown")
            success += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)
    await progress_msg.edit_text(
        f"✅ Рассылка завершена!\n\n"
        f"✅ Успешно: {success}\n"
        f"❌ Ошибок: {failed}"
    )
    await state.clear()

# ==================== КАССА ====================
@router.message(Command("addpayment"), F.from_user.id == ADMIN_CHAT_ID)
async def add_payment_cmd(message: Message, command: CommandObject, bot: Bot):
    if not command.args:
        return await message.answer("Использование: /addpayment <user_id> <сумма> <описание>")
    parts = command.args.split(maxsplit=2)
    if len(parts) < 3:
        return await message.answer("Недостаточно аргументов")
    try:
        user_id = int(parts[0])
        amount = float(parts[1])
    except ValueError:
        return await message.answer("Неверный формат ID или суммы")
    description = parts[2]
    username = f"id{user_id}"
    try:
        user = await bot.get_chat(user_id)
        username = f"@{user.username}" if user.username else user.full_name
    except:
        pass
    crud.add_payment(user_id, username, amount, description)
    total = crud.get_total_revenue()
    await message.answer(f"✅ Платёж {amount} ₽ от {username} добавлен.\n💰 Общая выручка: {total} ₽")

@router.message(Command("revenue"), F.from_user.id == ADMIN_CHAT_ID)
async def revenue_cmd(message: Message):
    total = crud.get_total_revenue()
    payments = crud.get_payments(10)
    text = f"💰 *Общая выручка: {total} ₽*\n\n*Последние платежи:*\n"
    for p in payments:
        text += f"• {p[5][:10]} — {p[4]} — {p[3]} ₽ ({p[2]})\n"
    await message.answer(text, parse_mode="Markdown")

# ==================== МОДЕРАЦИЯ ОТЗЫВОВ ====================
@router.callback_query(F.data.startswith("publish_fb_"))
async def publish_feedback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    fb_id = int(callback.data.split("_")[2])
    crud.publish_feedback(fb_id)
    await callback.message.edit_text(callback.message.text + "\n\n✅ Опубликовано")
    await callback.answer()

@router.callback_query(F.data.startswith("delete_fb_"))
async def delete_feedback_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Нет доступа", show_alert=True)
    fb_id = int(callback.data.split("_")[2])
    crud.delete_feedback(fb_id)
    await callback.message.edit_text(callback.message.text + "\n\n🗑 Удалено")
    await callback.answer()