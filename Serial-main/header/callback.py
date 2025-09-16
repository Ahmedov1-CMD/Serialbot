from aiogram import Router, F, types, Bot
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import LinkPreviewOptions, InputMediaVideo
from sqlalchemy.sql.operators import contains

from config import BOT_USER, ADMIN
from filter.filters import MovieAccessFilter, CheckChannel, CheckJoinChannel
from functions.funktion import inline_query_all_serial, uz_text, TelegramSender, inline_query_title
from keyboard.inline import search_filter, get_all_state_inline, menu_inline_button, \
    get_serial_movies, PaginatedKeyboard, cancel, PaginatedKeyboardSerial, \
    get_all_language_inline, admin_inline, cancel_admin, PaginatedKeyboardState, PaginatedKeyboardLanguage
from state.state import SendMovie, SerialCode, SendUserMessage, AddMovie
from database.CRUD import get_movie, get_serial, update_movie_count, get_all_users, del_movie, all_information_bot

router = Router()


@router.callback_query(F.data == "info")
async def info_header(query: types.CallbackQuery):

    await query.message.edit_text(text=all_information_bot(), reply_markup=cancel_admin(), parse_mode=ParseMode.MARKDOWN)


# --------------------------- CHECK JOIN CHANNEL -------------------------------------- #

@router.callback_query(CheckChannel.filter())
async def channel_check(query: types.CallbackQuery, bot: Bot, state: FSMContext):
    if query.data == "channel:ok":
        checker = CheckJoinChannel(bot)
        subscribed = await checker.check_channel(query.from_user.id)
        if subscribed:
            context_data = await state.get_state()
            if context_data == SerialCode.code.state:
                data = await state.get_data()
                await state.clear()
                page_keyboard = PaginatedKeyboard(int(data['code']))
                serial = get_serial(int(data['code']))
                await query.message.answer(
                    text=f"#{serial.name} serialining barcha qismlari",
                    link_preview_options=LinkPreviewOptions(url=serial.album_url,
                                                            show_above_text=False),
                    reply_markup=page_keyboard.get_page_keyboard(0, "search"))
            else:
                await query.message.answer(text=uz_text(query), reply_markup=menu_inline_button())
    else:
        await query.answer(text='⛔ Siz hamma kanalga azo emassiz', show_alert=True)


# --------------------------- CANCEL -------------------------------------- #
@router.callback_query(F.data == "cancel")
async def cancel_callback(query: types.CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await query.message.edit_text(text=uz_text(query), reply_markup=menu_inline_button())
    except Exception as e:
        await query.message.answer(text=uz_text(query), reply_markup=menu_inline_button())
        await query.message.edit_reply_markup(reply_markup=None)


@router.callback_query(F.data == "cancel_admin")
async def cancel_admin_header(call: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.edit_text(text='siz adminsiz', reply_markup=admin_inline())


# --------------------------- SEND CODE -------------------------------------- #
@router.callback_query(F.data == 'send_code')
async def send_code_callback(query: types.CallbackQuery):
    await query.message.edit_text(
        '<b>Kino kodini yuboring:</b>\n\n<i>‼️Eslatma: Film kodlarini @TarjimaSerial_Uz kanalidan olishingiz mumkin!</i>',
        link_preview_options=LinkPreviewOptions(url='https://t.me/Mines_predictors_bott/23', show_above_text=False),
        reply_markup=search_filter())
    return


# --------------------------- STATES FILTER -------------------------------------- #
@router.callback_query(F.data == "states")
async def list_states(query: types.CallbackQuery):
    await query.message.edit_text(
        text="Quidagi davlarlar tomonidan ishlab chiqarilgan seriallarni korishni istasangiz \nozizga kerakli tugamani bosing",
        reply_markup=get_all_state_inline('search'))


# --------------------------- SERIAL FILTER -------------------------------------- #
@router.callback_query(F.data == "serials")
async def serials_all_name(query: types.CallbackQuery):
    keyboard = PaginatedKeyboardSerial('search')
    await query.message.edit_text(text="Botimizdagi Seriallari ro'yxati!", reply_markup=keyboard.get_page_keyboard(0))


# --------------------------- INLINE QUERY -------------------------------------- #
@router.inline_query()
async def ets(query: types.InlineQuery, bot: Bot):
    if not query.query:
        await inline_query_all_serial(query, bot)
    else:
        await inline_query_title(query, bot, query.query)


# --------------------------- SEND SERIALS MOVIE -------------------------------------- #
@router.callback_query(lambda c: c.data and len(c.data.split(":")) == 4 and c.data.split(":")[0] == "send",
                       MovieAccessFilter())
async def send_serial_movie(query: types.CallbackQuery, state: FSMContext):
    query_data = query.data.split(':')
    if query_data[3] == "search":
        current_data = await state.get_state()
        data = await state.get_data()
        movie = get_movie(int(query_data[1]))
        page_keyboard = PaginatedKeyboard(int(data['id']))
        caption = f"{movie.caption}\n\n<b>Serial kodi:</b> {data['id']}\n<b>Serillar:</b> @{BOT_USER}\n\nBarcha Serial Kodlari: @TarjimaSerial_Uz"
        update_movie_count(query.from_user.id)
        await query.message.answer_video(video=movie.file_id, caption=caption,
                                         reply_markup=page_keyboard.get_page_keyboard(int(query_data[2]), "search"))
        await query.message.edit_reply_markup(reply_markup=None)
        if not current_data == SendMovie.id.state:
            update_movie_count(query.from_user.id)
            await query.message.answer_video(video=movie.file_id, caption=caption,
                                             reply_markup=page_keyboard.get_page_keyboard(int(query_data[2]), 'search'))
    elif query_data[3] == 'delete':
        del_movie(int(query_data[1]))
        await query.message.edit_text(text="Muvofaqiyatli ochirildi", reply_markup=None)


@router.callback_query(lambda c: c.data.startswith("page-state_"))
async def state_page_callback(callback: types.CallbackQuery):
    data = callback.data.split(":")
    page = data[0].split("_")[1]
    keyboard = PaginatedKeyboardState((int(data[1])))
    await callback.message.edit_reply_markup(reply_markup=keyboard.get_page_keyboard(int(page)))



@router.callback_query(lambda c: c.data.startswith("page-language"))
async def lang_page_callback(callback: types.CallbackQuery):
    data = callback.data.split(":")
    page = data[0].split("_")[1]
    keyboard = PaginatedKeyboardLanguage((int(data[1])))
    await callback.message.edit_reply_markup(reply_markup=keyboard.get_page_keyboard(int(page)))


@router.callback_query(lambda c: c.data.startswith("page_"))
async def process_page_callback(callback: types.CallbackQuery, state: FSMContext):
    current_data = await state.get_state()
    data = await state.get_data()
    if current_data == SendMovie.id.state:
        page = int(callback.data.split("_")[1])
        page_keyboard = PaginatedKeyboard(int(data['id']))
        await callback.message.edit_reply_markup(reply_markup=page_keyboard.get_page_keyboard(page, "search"))


@router.callback_query(lambda c: c.data.startswith("page1_"))
async def process_page_callback_serial(callback: types.CallbackQuery, state: FSMContext):
    current_data = await state.get_state()
    if current_data == None:
        page = int(callback.data.split("_")[1])
        page_keyboard = PaginatedKeyboardSerial('search')
        await callback.message.edit_reply_markup(reply_markup=page_keyboard.get_page_keyboard(page))
        return
    if current_data == AddMovie.serial_id.state:
        page = int(callback.data.split("_")[1])
        keyboard = PaginatedKeyboardSerial('state')
        await callback.message.edit_reply_markup(reply_markup=keyboard.get_page_keyboard(page))


@router.callback_query(lambda c: c.data == "current_page")
async def process_current_page(callback: types.CallbackQuery):
    await callback.answer("Joriy sahifa ko'rsatkichi\n\nAdmin: @Temirov")


# ------------------------------------------------------------------------------------------------------------ #

@router.callback_query(F.data == "send_message_user")
async def send_message_header(query: types.CallbackQuery, state: FSMContext):
    await query.message.edit_text(text="Reklamani Yuboring! :)", reply_markup=cancel_admin())
    await state.set_state(SendUserMessage.message_id)


@router.message(SendUserMessage.message_id)
async def send_message_post(message: types.Message, state: FSMContext, bot: Bot):
    await state.clear()
    sender = TelegramSender(bot=bot)
    stats = await sender.broadcast(get_all_users, from_chat_id=message.chat.id, message_id=message.message_id)
    await bot.send_message(chat_id=ADMIN, text=f"Yuborildi: {stats['success']}\nYuborilmadi: {stats['failed']}")


# ------------------------------------------------------------------------------------------------------------ #

@router.callback_query(F.data == "languages")
async def send_message_header(query: types.CallbackQuery, state: FSMContext):
    await query.message.edit_text(text="Kerakli tilni tanglang:", reply_markup=get_all_language_inline('search'))
