from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import LinkPreviewOptions

from filter.filters import CheckAdmin
from keyboard.inline import (get_all_state_inline, get_state_serial_inline, get_serial_movies,
                             channel_del_button, admin_inline, PaginatedKeyboard, PaginatedKeyboardSerial,
                             get_all_language_inline, cancel_admin, PaginatedKeyboardLanguage, PaginatedKeyboardState,
                             dell_buttons_admins, )
from state.state import StateAdd, SerialAdd, AdminAdd, SendMovie, AddMovie, AddChannel, AddLang, ChanelAdd
from database.CRUD import create_serial, create_admin, get_state, get_serial, create_movie, create_admin, create_serial, \
    create_language, del_lang, del_state, del_serial, create_channel, del_channel, del_admin

router = Router()


# ------------------------------------------ VIDEOS OF THE SERIALS ------------------------------------------------- #

@router.callback_query(F.data.in_(["add-movie", "del-movie", "update-movie"]))
async def movie_add_or_delete_and_update(query: types.CallbackQuery, state: FSMContext):
    if query.data == "add-movie":
        keyboard = PaginatedKeyboardSerial('state')
        await state.set_state(AddMovie.serial_id)
        await query.message.edit_text(text='Serialni tanlang', reply_markup=keyboard.get_page_keyboard(0))
    elif query.data == "del-movie":
        keyboard = PaginatedKeyboardSerial('delete-movie')
        await query.message.edit_text(text="Seriallari ro'yxati!",
                                      reply_markup=keyboard.get_page_keyboard(0))
    elif query.data == "update-movie":
        pass


@router.message(AddMovie.file_id)
async def add_serial_movie(message: types.Message, state: FSMContext, bot: Bot):
    if not message.text == '❌ Bekor qilish' and message.video:
        data = await state.get_data()
        post = await bot.copy_message(chat_id=-1002443649025, from_chat_id=message.chat.id,
                                      message_id=message.message_id)
        create_movie(serial_id=int(data['serial_id']), caption=message.caption, file_id=message.video.file_id,
                     post_id=post.message_id)
        await message.answer(text="Muvofaqiyatli qoshildi")
        await state.set_state(AddMovie.serial_id)
        keyboard = PaginatedKeyboardSerial('state')
        await message.answer(text='Serialni tanlang', reply_markup=keyboard.get_page_keyboard(0))


# ---------------------------------------------- ADMIN ADD DELETE ------------------------------------------------- #

@router.callback_query(F.data.in_(['add-admin', 'del-admin']))
async def admin_add_or_delete(query: types.CallbackQuery, state: FSMContext, bot: Bot):
    if query.data == 'add-admin':
        await state.set_state(AdminAdd.id)
        await query.message.edit_text('Admin ID raqamini yuboring!', reply_markup=cancel_admin())
    elif query.data == 'del-admin':
        key = await dell_buttons_admins(bot)
        await query.message.edit_text('Kerakli adminni tanlang', reply_markup=key)


@router.message(AdminAdd.id)
async def admin_save(message: types.Message, state: FSMContext):
    await state.clear()
    create_admin(int(message.text))
    await message.answer(text='Admin muvofaqiyatli saqlandi!')
    await state.set_state(AdminAdd.id)
    await message.answer('Admin ID sini yuboring!', reply_markup=cancel_admin())


@router.callback_query(F.data.split(":")[0] == 'del_admin')
async def delete_admin_header(call: types.CallbackQuery):
    del_admin(int(call.data.split(":")[1]))
    await call.message.edit_text(text="Ochirildi", reply_markup=cancel_admin())


# ---------------------------------------------- SERIAL ADD DELETE -------------------------------------------------#

@router.callback_query(F.data.in_(['add-serial', 'del-serial']))
async def genre_add_or_delete(query: types.CallbackQuery, state: FSMContext):
    if query.data == 'add-serial':
        await state.set_state(SerialAdd.lang_id)
        await query.message.answer(text='Serial tilini tanlang!', reply_markup=get_all_language_inline('state'))
    elif query.data == 'del-serial':
        keyboard = PaginatedKeyboardSerial('del')
        await query.message.answer('Serialni tanlang!', reply_markup=keyboard.get_page_keyboard(0))


@router.callback_query(lambda c: c.data and len(c.data.split(":")) == 4 and c.data.split(":")[1] == "serial")
async def state_callback_filter(query: types.CallbackQuery, state: FSMContext):
    data = query.data.split(':')
    if data[0] == 'search':
        serial = get_serial(int(data[2]))
        await state.set_state(SendMovie.id)
        await state.update_data(id=data[2])
        page_keyboard = PaginatedKeyboard(int(data[2]))
        await query.message.edit_text(text=f"#{serial.name} serialining barcha qismlari",
                                      reply_markup=page_keyboard.get_page_keyboard(0, "search"),
                                      link_preview_options=LinkPreviewOptions(url=serial.album_url,
                                                                              show_above_text=False))
    elif data[0] == 'state':
        await state.update_data(serial_id=data[2])
        await state.set_state(AddMovie.file_id)
        await query.message.edit_text(text="Videni yuboring!")
    elif data[0] == 'del':
        del_serial(int(data[2]))
        await query.message.edit_text("Ochirildi", reply_markup=cancel_admin())
    elif data[0] == 'delete-movie':
        serial = get_serial(int(data[2]))
        page_keyboard = PaginatedKeyboard(int(data[2]))
        await query.message.edit_text(text=f"#{serial.name} serialining barcha qismlari",
                                      reply_markup=page_keyboard.get_page_keyboard(0, "delete"),
                                      link_preview_options=LinkPreviewOptions(url=serial.album_url,
                                                                              show_above_text=False))


@router.callback_query(lambda c: c.data and len(c.data.split(":")) == 4 and c.data.split(":")[0] == "serials")
async def state_callback_filter(query: types.CallbackQuery, state: FSMContext):
    data = query.data.split(':')
    print(data)
    serial = get_serial(int(data[1]))
    print(serial.__dict__)
    await state.set_state(SendMovie.id)
    await state.update_data(id=data[1])
    page_keyboard = PaginatedKeyboard(int(data[1]))
    await query.message.edit_text(text=f"#{serial.name} serialining barcha qismlari",
                                  reply_markup=page_keyboard.get_page_keyboard(0, "search"),
                                  link_preview_options=LinkPreviewOptions(url=serial.album_url,
                                                                          show_above_text=False))


@router.message(SerialAdd.album_url)
async def serial_add_album_url(message: types.Message, state: FSMContext):
    await state.update_data(album_url=message.text)
    await state.set_state(SerialAdd.name)
    await message.answer(text="Serial nomini yuboring!", reply_markup=cancel_admin())
    return


@router.message(SerialAdd.name)
async def serial_add_name(message: types.Message, state: FSMContext):
    data = await state.get_data()
    create_serial(int(data['state_id']), message.text, data['album_url'], int(data['lang_id']))
    await message.answer(text="Serial muvofaqiyatli qoshildi!")
    await state.set_state(SerialAdd.lang_id)
    return await message.answer(text='Kerakli Tilni tanlang!', reply_markup=get_all_language_inline('state'))


# ---------------------------------------------- LANG ADD DELETE -------------------------------------------------#


@router.callback_query(F.data.in_(['add-lang', 'del-lang']))
async def language_add_or_delete(query: types.CallbackQuery, state: FSMContext):
    if query.data == 'add-lang':
        await state.set_state(AddLang.lang)
        await query.message.answer(text='Tilini kiriting', reply_markup=cancel_admin())
    elif query.data == 'del-lang':
        await query.message.edit_text('Tilni tanlang!', reply_markup=get_all_language_inline('del'))


@router.callback_query(lambda c: c.data and len(c.data.split(":")) == 3 and c.data.split(":")[1] == "lang")
async def lang_callback_filter(query: types.CallbackQuery, state: FSMContext):
    data = query.data.split(':')
    if data[0] == 'state':
        await state.update_data(lang_id=int(data[2]))
        await state.set_state(SerialAdd.state_id)
        await query.message.answer(text='Davlatini tanlang!', reply_markup=get_all_state_inline('state'))
    elif data[0] == 'search':
        keyboard = PaginatedKeyboardLanguage(int(data[2]))
        await query.message.edit_text("Siz tanlagan til bo'yicha seriallar royxati:",
                                      reply_markup=keyboard.get_page_keyboard(0))
    elif data[0] == 'del':
        del_lang(int(data[2]))
        await query.message.edit_text(text="Til muvofaqiyatli ochirildi.")


@router.message(AddLang.lang)
async def lang_add_name_header(message: types.Message, state: FSMContext):
    print('test')
    create_language(message.text)
    await state.clear()
    await state.set_state(AddLang.lang)
    await message.answer(text="✅ Muvofaqiyatli qoshildi.")
    await message.answer(text="Tilni kiriting", reply_markup=cancel_admin())


# ---------------------------------------------- STATE ADD DELETE -------------------------------------------------#

@router.callback_query(F.data.in_(['add-states', 'del-states']))
async def states_add_or_delete(query: types.CallbackQuery, state: FSMContext):
    if query.data == 'add-states':
        await state.set_state(StateAdd.name)
        await query.message.answer('Serial Uchun Davlat nomini yuboring!', reply_markup=cancel_admin())
    elif query.data == 'del-states':
        await query.message.edit_text("ochirish kerak bolgan tilni ustiga bosing!",
                                      reply_markup=get_all_state_inline('dell'))


@router.callback_query(lambda c: c.data and len(c.data.split(":")) == 3 and c.data.split(":")[1] == "state")
async def state_callback_filter(query: types.CallbackQuery, state: FSMContext):
    data = query.data.split(':')
    if data[0] == 'search':
        states = get_state(int(data[2]))
        await state.set_state(SendMovie.id)
        await state.update_data(id=data[2])
        keyboard = PaginatedKeyboardState(int(data[2]))
        await query.message.edit_text(text=f"#{states.name} davlati tomondan ishlangan seriallar royxati",
                                      reply_markup=keyboard.get_page_keyboard(0))
    elif data[0] == 'state':
        await state.update_data(state_id=data[2])
        await state.set_state(SerialAdd.album_url)
        await query.message.answer('Serialni Album urlni yuboring', reply_markup=cancel_admin())
    elif data[0] == 'dell':
        del_state(int(data[2]))
        await query.message.edit_text(text="ochirildi", reply_markup=cancel_admin())


# ---------------------------------------------- CHANNEL ADD DELETE -------------------------------------------------#

@router.callback_query(F.data.in_(['add-chanel', 'del-chanel']))
async def chanel_add_or_delete(query: types.CallbackQuery, state: FSMContext, bot: Bot):
    if query.data == 'add-chanel':
        await state.set_state(AddChannel.id)
        await query.message.edit_text('Majburiy azolik uchun kanal ID yuboring!\nNamuna: -100123131313..',
                                      reply_markup=cancel_admin())
    elif query.data == 'del-chanel':
        button = await channel_del_button(bot)
        await query.message.edit_text("o'chirish kerak bo'lgan kanal ustiga bosing!", reply_markup=button)


@router.message(AddChannel.id)
async def add_channel_header(message: types.Message, state: FSMContext, bot: Bot):
    check_bot = CheckAdmin(bot)
    bot_admin = await check_bot.is_bot_admin(int(message.text))
    bot_in_chat = await check_bot.bot_exists_in_chat(int(message.text))
    if not bot_in_chat:
        await state.clear()
        return await message.answer(text="Bot bu Kanalda azosi emas!", reply_markup=cancel_admin())
    if bot_admin:
        await state.clear()
        create_channel(int(message.text))
        await message.answer('Kanal muvofaqiyatli saqlandi!', reply_markup=cancel_admin())
        await state.set_state(ChanelAdd.id)
        await message.answer('Kanal ID sini yuboring!')
    else:
        await state.clear()
        await message.answer(
            text="Bot bu kanalda admin emas! Iltimos botni kanalga admin qilib keyin urunib koring!")


@router.callback_query(F.data.split(':')[0] == "dell_channel")
async def delete_channel_header(call: types.CallbackQuery):
    data = call.data.split(':')
    del_channel(int(data[1]))
    await call.message.edit_text('ochirildi', reply_markup=cancel_admin())
