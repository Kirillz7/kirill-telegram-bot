from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def rating_keyboard():
    buttons = []
    row = []
    for i in range(1, 6):
        row.append(InlineKeyboardButton(text=f"{i}⭐", callback_data=f"rate_{i}"))
    buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)