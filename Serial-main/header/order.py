from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.types import LinkPreviewOptions

from config import BOT_USER
from database.CRUD import get_serial
from keyboard.inline import get_serial_movies, search_filter, PaginatedKeyboard
from state.state import SendMovie

router = Router()


@router.message()
async def serial_code(message: types.Message, state: FSMContext):
    if not message.text:
        return await message.answer(
            text=f"<b>‼ Faqat raqamlardan iborat bo'lishi mumkin kino kodlari!</b>\n\n<i>🍿 Filmlar olami: @TarjimaSerial_Uz \n🤖 Eng Yaxshi Filmlar: @{BOT_USER}</i>",
            reply_markup=search_filter(),
            link_preview_options=LinkPreviewOptions(url='https://t.me/Mines_predictors_bott/23',
                                                    show_above_text=False))
    # Kino kodi raqamlardan iboratligini tekshirish
    if not message.text.isdigit():
        await message.answer(
            text=f"<b>‼ Faqat raqamlardan iborat bo'lishi mumkin kino kodlari!</b>\n\n<i>🍿 Filmlar olami: @TarjimaSerial_Uz \n🤖 Eng Yaxshi Filmlar: @{BOT_USER}</i>",
            reply_markup=search_filter(),
            link_preview_options=LinkPreviewOptions(url='https://t.me/Mines_predictors_bott/23',
                                                    show_above_text=False))
        return await state.set_state(SendMovie.id)
    # Kino kodiga mos serialni olish
    serial = get_serial(int(message.text))
    if not serial:
        await message.reply(
            text=f"<b>‼ Bunday kod ostida kino topilmadi!</b>\n\n<i>🍿 Filmlar olami: @TarjimaSerial_Uz \n🤖 Eng Yaxshi Filmlar: @{BOT_USER}</i>",
            reply_markup=search_filter(),
            link_preview_options=LinkPreviewOptions(url='https://t.me/Mines_predictors_bott/23',
                                                    show_above_text=False))
        return await state.set_state(SendMovie.id)
    # Topilgan serial uchun javob
    page_keyboard = PaginatedKeyboard(int(message.text))
    await state.update_data(id=message.text)
    await message.answer(
        text=f"#{serial.name} serialining barcha qismlari",
        link_preview_options=LinkPreviewOptions(url=serial.album_url,
                                                show_above_text=False), reply_markup=page_keyboard.get_page_keyboard(0, "search"))
    await state.set_state(SendMovie.id)
