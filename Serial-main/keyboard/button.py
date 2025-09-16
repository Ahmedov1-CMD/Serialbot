from aiogram.types import KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def cancel_button():
    keyboard = ReplyKeyboardBuilder()
    keyboard.add(KeyboardButton(text='❌ Bekor qilish'))
    return keyboard.as_markup(resize_keyboard=True)
