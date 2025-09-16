from aiogram import Router, Bot, types
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import LinkPreviewOptions
from sqlalchemy.util import await_only

from config import ADMIN
from database.CRUD import update_referral_count, get_user, get_serial
from filter.filters import MovieAccessFilter, CheckJoinChannel
from functions.funktion import parse_start_data, uz_text, handle_subscription_check
from header.callback import process_page_callback
from keyboard.inline import menu_inline_button, cancel, admin_inline, PaginatedKeyboard, PaginatedKeyboardLanguage
from state.state import SerialCode, SendMovie

router = Router()


@router.message(CommandStart(), MovieAccessFilter())
async def start(message: types.Message, bot: Bot, state: FSMContext):
    user, checker = get_user(message.from_user.id), CheckJoinChannel(bot)
    subscribed = await checker.check_channel(message.from_user.id)
    start_type, code = parse_start_data(message.text)
    if start_type == "serial":
        await state.set_state(SerialCode.code)
        await state.update_data(code=code)
    elif start_type == "referral" and not user:
        update_referral_count(int(code))
        if subscribed:
            await message.answer(text=uz_text(message), reply_markup=menu_inline_button())
            return
        else:
            await handle_subscription_check(message, bot)
            return
    if not subscribed:
        await handle_subscription_check(message, bot)
        return
    if await state.get_state() == SerialCode.code.state:
        page_keyboard = PaginatedKeyboard(int(code))
        serial = get_serial(int(code))
        await state.set_state(SendMovie.id)
        await state.update_data(id=code)
        await message.answer(
            text=f"#{serial.name} serialining barcha qismlari",
            link_preview_options=LinkPreviewOptions(url=serial.album_url,
                                                    show_above_text=False),
            reply_markup=page_keyboard.get_page_keyboard(0, "search"))
        return
    await message.answer(text=uz_text(message), reply_markup=menu_inline_button())


@router.message(Command('help', prefix='/'))
async def help_command(message: types.Message):
    text = (
        "<b>📝 Botdan foydalanish qo'llanmasi</b>\n\n1️⃣ @TarjimaSerial_Uz kanaliga obuna bo'ling\n\n2️⃣ Ushbu kanaldan ko'rmoqchi "
        "bo'lgan film yoki multfilmingizning kodidan nusxa oling\n\n3️⃣ Nusxalangan kodni ushbu botga yuboring\n\n"
        "4️⃣ Kod mavjud bo'lsa, bot sizga kerakli film yoki multfilmni yuboradi"
    )
    await message.answer(text=text,
                         link_preview_options=LinkPreviewOptions(url='https://t.me/Mines_predictors_bott/23',
                                                                 show_above_text=False), reply_markup=cancel())


@router.message(Command('admin'))
async def admin_command(message: types.Message):
    if message.from_user.id == int(ADMIN):
        await message.answer('siz adminsiz', reply_markup=admin_inline())

