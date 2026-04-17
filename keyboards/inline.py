from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    buttons = [
        [
            InlineKeyboardButton(text="🍏 Apple", callback_data="project_apple"),
            InlineKeyboardButton(text="💻 Разработка", callback_data="project_dev")
        ],
        [
            InlineKeyboardButton(text="🛡️ VPN", callback_data="project_vpn"),
            InlineKeyboardButton(text="📚 Образование", callback_data="project_edu")
        ],
        [
            InlineKeyboardButton(text="✨ Блог", callback_data="project_blog"),
            InlineKeyboardButton(text="🌐 Сайты", callback_data="websites")
        ],
        [
            InlineKeyboardButton(text="🤖 Режим", callback_data="mode_select"),
            InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def back_to_main():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад в меню", callback_data="back_to_main")]
    ])

def websites_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Kirill Store (Apple-техника)", url="https://kirillz7.github.io/kirill-store/")],
        [InlineKeyboardButton(text="📱 Кирилл | Tech & Edu (Портфолио)", url="https://kirillz7.github.io/kirill-portfolio/")],
        [InlineKeyboardButton(text="🎓 90+ Академия (Подготовка к ЕГЭ/ОГЭ)", url="https://kirillz7.github.io/90plus-academy/")],
        [InlineKeyboardButton(text="🛡️ VPN Защита", url="https://kirillz7.github.io/vpn-zashchita/")],
        [InlineKeyboardButton(text="💻 Kirill Dev (Разработка)", url="https://kirillz7.github.io/kirill-dev-portfolio/")],
        [InlineKeyboardButton(text="◀️ Назад в меню", callback_data="back_to_main")],
    ])

# Apple
def apple_menu():
    buttons = [
        [InlineKeyboardButton(text="💬 Задать вопрос по технике", callback_data="apple_consult")],
        [InlineKeyboardButton(text="🔗 Перейти в канал", url="https://t.me/apple_logic_k")],
        [InlineKeyboardButton(text="📞 Связаться напрямую", callback_data="contacts")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Dev
def dev_menu():
    buttons = [
        [InlineKeyboardButton(text="📋 Оставить заявку на проект", callback_data="dev_order")],
        [InlineKeyboardButton(text="🔗 Канал с кейсами", url="https://t.me/dev_ot_kirilla")],
        [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# VPN
def vpn_menu():
    buttons = [
        [InlineKeyboardButton(text="🌐 Перейти на сайт VPN", url="https://kirillz7.github.io/vpn-zashchita/")],
        [InlineKeyboardButton(text="💬 Написать в Telegram", url="https://t.me/zerukirill")],
        [InlineKeyboardButton(text="🔗 Канал с акциями", url="https://t.me/vpn_kirill")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Education
def edu_menu():
    buttons = [
        [InlineKeyboardButton(text="🎓 Записаться на диагностику", callback_data="edu_order")],
        [InlineKeyboardButton(text="🔗 Канал с разборами", url="https://t.me/zadachi_na_90")],
        [InlineKeyboardButton(text="📞 Контакты", callback_data="contacts")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Blog
def blog_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔗 Перейти в блог", url="https://t.me/+iMr2P2Gqw3YyODUy")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ])

# Contacts
def contacts_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Написать в Telegram", url="https://t.me/zerukirill")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")],
    ])