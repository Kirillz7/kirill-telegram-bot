from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import crud

def admin_main_keyboard():
    buttons = [
        [InlineKeyboardButton(text="📋 Все заявки", callback_data="admin_apps_all:0")],
        [InlineKeyboardButton(text="📂 По проектам", callback_data="admin_projects")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def applications_list_keyboard(project: str = None, project_filter: bool = False, page: int = 0, total: int = 0, limit: int = 5):
    buttons = []
    if project_filter:
        projects = ["Apple", "Dev", "VPN", "Education"]
        for p in projects:
            buttons.append([InlineKeyboardButton(text=p, callback_data=f"admin_apps_project:{p}:0")])
    else:
        if project:
            apps = crud.get_applications(project=project, limit=limit, offset=page*limit)
        else:
            apps = crud.get_applications(limit=limit, offset=page*limit)
        for app in apps:
            btn_text = f"🆔 {app[0]} | {app[1]} | {app[4][:20]}"
            buttons.append([InlineKeyboardButton(text=btn_text, callback_data=f"admin_app_detail:{app[0]}")])
        nav_buttons = []
        if page > 0:
            cb = f"admin_apps_project:{project}:{page-1}" if project else f"admin_apps_all:{page-1}"
            nav_buttons.append(InlineKeyboardButton(text="◀️ Назад", callback_data=cb))
        if (page + 1) * limit < total:
            cb = f"admin_apps_project:{project}:{page+1}" if project else f"admin_apps_all:{page+1}"
            nav_buttons.append(InlineKeyboardButton(text="Вперёд ▶️", callback_data=cb))
        if nav_buttons:
            buttons.append(nav_buttons)
    buttons.append([InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def application_detail_keyboard(app_id: int, project: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Ответить", callback_data=f"reply_to:{app_id}")],
        [InlineKeyboardButton(text="🗑 Удалить", callback_data=f"admin_app_delete:{app_id}")],
        [InlineKeyboardButton(text="🔙 К списку", callback_data=f"admin_apps_project:{project}:0")],
        [InlineKeyboardButton(text="🔙 В админку", callback_data="admin_main")],
    ])

def back_to_admin():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin_main")]
    ])

def feedback_moderation_keyboard(feedback_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Опубликовать", callback_data=f"publish_fb_{feedback_id}")],
        [InlineKeyboardButton(text="🗑 Удалить", callback_data=f"delete_fb_{feedback_id}")],
    ])