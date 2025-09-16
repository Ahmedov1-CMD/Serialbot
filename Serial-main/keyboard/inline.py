from aiogram import Bot
from aiogram.filters.callback_data import CallbackData
from aiogram.types import CopyTextButton, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import BOT_USER
from database.CRUD import get_all_channels, get_all_state, get_all_serial, get_state_all_serial, get_all_serial_movies, \
    get_all_serial_dec, get_all_language, get_serials_by_language, get_all_admins
from filter.filters import CheckChannel


# ----------------------------------------------------------------------------------------------------- #

def menu_inline_button():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(
        InlineKeyboardButton(text='🔍 Serial qidirish', callback_data='send_code'),
        InlineKeyboardButton(text='🌐 Davlatlar ', callback_data='states'),
        InlineKeyboardButton(text='🎞 Seriallar', callback_data='serials'),
        InlineKeyboardButton(text='🌍 Tarjima tillar', callback_data='languages'),
        InlineKeyboardButton(text='🔰 Nomi bilan qidirish', switch_inline_query_current_chat=''),
        InlineKeyboardButton(text='🎬 Barcha Filimlar', url='TarjimaSerial_Uz.t.me')
    )
    keyboard.adjust(1, 2, 1)
    return keyboard.as_markup(reseize_keyborad=True)


# ----------------------------------------------------------------------------------------------------- #

def admin_inline():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(
        InlineKeyboardButton(text="🎬 Kino qo'shish", callback_data='add-movie'),
        InlineKeyboardButton(text="🎬 Kino o'chirish", callback_data='del-movie'),
        InlineKeyboardButton(text="🎬 Kino malumotlarini o'zgartirish", callback_data='update-movie'),
        InlineKeyboardButton(text="👨🏻‍💻 Admin qo'shish", callback_data='add-admin'),
        InlineKeyboardButton(text="👨🏻‍💻 Admin o'chirish", callback_data='del-admin'),
        InlineKeyboardButton(text="🔘 Serial qo'shish", callback_data='add-serial'),
        InlineKeyboardButton(text="🔘 Serialni o'chirish", callback_data='del-serial'),
        InlineKeyboardButton(text="🌐 Davlat qo'shish", callback_data='add-states'),
        InlineKeyboardButton(text="🌐 Davlatni o'chirish", callback_data='del-states'),
        InlineKeyboardButton(text="🌐 Til qo'shish", callback_data='add-lang'),
        InlineKeyboardButton(text="🌐 Tilni o'chirish", callback_data='del-lang'),
        InlineKeyboardButton(text="📢 Kanal qo'shish", callback_data='add-chanel'),
        InlineKeyboardButton(text="📢 Kanal o'chirish", callback_data='del-chanel'),
        InlineKeyboardButton(text="ℹ Malumotlar", callback_data='info'),
        InlineKeyboardButton(text="📨 Xabar yuborish", callback_data='send_message_user'),
    )
    keyboard.adjust(2, 1, 2)
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #
def cancel():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel'))
    return keyboard.as_markup(resize_keyboard=True)


def cancel_admin():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text='❌ Bekor qilish', callback_data='cancel_admin'))
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

async def chanel_button(bot: Bot):
    builder = InlineKeyboardBuilder()
    channels = get_all_channels()
    for chanel in channels:
        ans = await bot.get_chat(chat_id=chanel.channel_id)
        builder.add(
            InlineKeyboardButton(text=ans.title, url=ans.invite_link)
        )
    builder.add(*[InlineKeyboardButton(text="✅ ✅", callback_data=CheckChannel(action='ok').pack())])
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

def search_filter():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(
        InlineKeyboardButton(text='🔍 Filmlar ro\'yxati.', switch_inline_query_current_chat=''),
        InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel')
    )
    keyboard.adjust(1)
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

def get_all_state_inline(work):
    keyboard = InlineKeyboardBuilder()
    states = get_all_state()
    if states:
        for state in states:
            keyboard.add(InlineKeyboardButton(text=state.name, callback_data=f"{work}:state:{state.id}"))
    keyboard.adjust(2)
    keyboard.row(InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel'))
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

def get_all_language_inline(work):
    keyboard = InlineKeyboardBuilder()
    states = get_all_language()
    if states:
        for state in states:
            keyboard.add(InlineKeyboardButton(text=state.lang, callback_data=f"{work}:lang:{state.id}"))
    keyboard.adjust(2)
    keyboard.row(InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel'))
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #


def get_all_serial_inline(work):
    keyboard = InlineKeyboardBuilder()
    serials = get_all_serial()
    if serials:
        for serial in serials:
            keyboard.add(InlineKeyboardButton(text=serial.name, callback_data=f"{work}:serial:{serial.id}"))
    keyboard.adjust(2)
    keyboard.row(InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel'))
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

def get_state_serial_inline(work, hall_id):
    keyboard = InlineKeyboardBuilder()
    serials = get_state_all_serial(hall_id)
    if serials:
        for serial in serials:
            keyboard.add(InlineKeyboardButton(text=serial.name, callback_data=f"{work}:serial:{serial.id}"))
    keyboard.adjust(2)
    keyboard.row(InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel'))
    return keyboard.as_markup(resize_keyboard=True)


def get_serial_movies(serial_id):
    keyboard = InlineKeyboardBuilder()
    movies = get_all_serial_movies(serial_id)
    if movies:
        for index, movie in enumerate(movies, start=1):
            keyboard.add(InlineKeyboardButton(text=str(index), callback_data=f"send:{movie.id}"))
    keyboard.adjust(5)
    keyboard.row(InlineKeyboardButton(text='🔙 Ortga', callback_data='cancel'))
    return keyboard.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

async def dell_buttons_admins(bot: Bot):
    builder = InlineKeyboardBuilder()
    admin = get_all_admins()
    for i in admin:
        ans = await bot.get_chat(chat_id=i.admin_id)
        builder.add(InlineKeyboardButton(text=f"{ans.full_name}", callback_data=f'del_admin:{i.id}'))
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text='❌ Bekor qilish', callback_data='cancel_admin'))
    return builder.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #


async def channel_del_button(bot: Bot):
    builder = InlineKeyboardBuilder()
    channels = get_all_channels()
    for chanel in channels:
        ans = await bot.get_chat(chat_id=chanel.channel_id)
        builder.add(
            InlineKeyboardButton(text=ans.title, callback_data=f"dell_channel:{chanel.id}")
        )
    builder.adjust(3)
    return builder.as_markup(resize_keyboard=True)


# ----------------------------------------------------------------------------------------------------- #

def send_referral_text(user_id):
    url = f"https://t.me/share/url/?text=🎥%20**Kino%20olamiga%20qadam%20qo'ying!**%0A__Bizning%20botimizda%20eng%20yaxshi%20tarjima%20kinolarni%20tomosha%20qilish%20imkoniyati%20bor!__%0A💥%20**1000dan%20ortiq%20filmlar%20va%20kino%20ishqibozlariga%20qo'shiling!**%0A🏆%20**Bepul,%20qulay%20va%20har%20doim%20yangi!**%0A🌟%20**Havolaga%20bosing%20va%20kinolarni%20kashf%20eting!**%0A👆🏻👆🏻%20__Havola yuqorida__%0A&url=https://t.me/{BOT_USER}?start=referral_{user_id}%0A"
    keyboard = InlineKeyboardBuilder()
    keyboard.add(
        InlineKeyboardButton(text="👥 Taklif havolasi", url=url))
    return keyboard.as_markup(resize_keyboard=True)


class PaginatedKeyboard:
    def __init__(self, serial_id):
        self.serial_id = serial_id
        self.items = get_all_serial_movies(self.serial_id)
        self.items_per_page = 10
        self.max_pages = (len(self.items) + self.items_per_page - 1) // self.items_per_page

    def get_page_keyboard(self, current_page, work):
        keyboard = InlineKeyboardBuilder()

        start_idx = current_page * self.items_per_page
        end_idx = min(start_idx + self.items_per_page, len(self.items))
        for index, item in enumerate(self.items[start_idx:end_idx], start=start_idx + 1):
            keyboard.add(InlineKeyboardButton(text=str(index), callback_data=f"send:{item.id}:{current_page}:{work}"))

        navigation_buttons = []
        if current_page > 0:
            navigation_buttons.append(
                InlineKeyboardButton(text="◀️ Oldingi", callback_data=f"page_{current_page - 1}"))
        navigation_buttons.append(
            InlineKeyboardButton(text=f"📄 {current_page + 1}/{self.max_pages}", callback_data="current_page"))

        if current_page < self.max_pages - 1:
            navigation_buttons.append(InlineKeyboardButton(text="Keyingi ▶️", callback_data=f"page_{current_page + 1}"))

        keyboard.adjust(5)
        keyboard.row(*navigation_buttons)
        keyboard.row(InlineKeyboardButton(text='❌ Bekor qilish', callback_data='cancel'))
        return keyboard.as_markup(resize_keyboard=True)


class PaginatedKeyboardSerial:
    def __init__(self, work):
        self.work = work
        self.items = get_all_serial_dec()
        self.items_per_page = 10
        self.max_pages = (len(self.items) + self.items_per_page - 1) // self.items_per_page

    def get_page_keyboard(self, current_page):
        keyboard = InlineKeyboardBuilder()

        start_idx = current_page * self.items_per_page
        end_idx = min(start_idx + self.items_per_page, len(self.items))
        for index, item in enumerate(self.items[start_idx:end_idx], start=start_idx):
            keyboard.add(
                InlineKeyboardButton(text=item.name, callback_data=f"{self.work}:serial:{item.id}:{current_page}"))

        navigation_buttons = []
        if current_page > 0:
            navigation_buttons.append(
                InlineKeyboardButton(text="◀️ Oldingi", callback_data=f"page1_{current_page - 1}"))

        if current_page < self.max_pages - 1:
            navigation_buttons.append(
                InlineKeyboardButton(text="Keyingi ▶️", callback_data=f"page1_{current_page + 1}"))

        keyboard.adjust(2)
        keyboard.row(*navigation_buttons)
        keyboard.row(InlineKeyboardButton(text='❌ Bekor qilish', callback_data='cancel'))
        return keyboard.as_markup(resize_keyboard=True)


class PaginatedKeyboardLanguage:
    def __init__(self, lang_id):
        self.lang_id = lang_id
        self.items = get_serials_by_language(self.lang_id)
        self.items_per_page = 10
        self.max_pages = (len(self.items) + self.items_per_page - 1) // self.items_per_page

    def get_page_keyboard(self, current_page):
        keyboard = InlineKeyboardBuilder()

        start_idx = current_page * self.items_per_page
        end_idx = min(start_idx + self.items_per_page, len(self.items))
        for item in self.items[start_idx:end_idx]:
            keyboard.add(
                InlineKeyboardButton(text=f"{item.name}",
                                     callback_data=f"serials:{item.id}:{current_page}:{self.lang_id}"))
        navigation_buttons = []
        if current_page > 0:
            navigation_buttons.append(
                InlineKeyboardButton(text="◀️ Oldingi",
                                     callback_data=f"page-language_{current_page - 1}:{self.lang_id}"))
        if current_page < self.max_pages - 1:
            navigation_buttons.append(
                InlineKeyboardButton(text="Keyingi ▶️",
                                     callback_data=f"page-language_{current_page + 1}:{self.lang_id}"))

        keyboard.adjust(2)
        keyboard.row(*navigation_buttons)
        keyboard.row(InlineKeyboardButton(text='❌ Bekor qilish', callback_data='cancel'))
        return keyboard.as_markup(resize_keyboard=True)


class PaginatedKeyboardState:
    def __init__(self, state_id):
        self.state_id = state_id
        self.items = get_state_all_serial(self.state_id)
        self.items_per_page = 10
        self.max_pages = (len(self.items) + self.items_per_page - 1) // self.items_per_page

    def get_page_keyboard(self, current_page):
        keyboard = InlineKeyboardBuilder()
        start_idx = current_page * self.items_per_page
        end_idx = min(start_idx + self.items_per_page, len(self.items))
        for item in self.items[start_idx:end_idx]:
            keyboard.add(
                InlineKeyboardButton(text=f"{item.name}",
                                     callback_data=f"serials:{item.id}:{current_page}:{self.state_id}"))
        navigation_buttons = []
        if current_page > 0:
            navigation_buttons.append(
                InlineKeyboardButton(text="◀️ Oldingi", callback_data=f"page-state_{current_page - 1}:{self.state_id}"))
        if current_page < self.max_pages - 1:
            navigation_buttons.append(
                InlineKeyboardButton(text="Keyingi ▶️", callback_data=f"page-state_{current_page + 1}:{self.state_id}"))

        keyboard.adjust(2)
        keyboard.row(*navigation_buttons)
        keyboard.row(InlineKeyboardButton(text='❌ Bekor qilish', callback_data='cancel'))
        return keyboard.as_markup(resize_keyboard=True)



def referal_button(movie):
    keyboard = InlineKeyboardBuilder()
    keyboard.add(
        InlineKeyboardButton(text='🎬 Filmni Ko\'rish', url=f"https://t.me/{BOT_USER}?start=serial_{movie.id}"),
        InlineKeyboardButton(text="↪ Ulashish", switch_inline_query=movie.clean_title),
        InlineKeyboardButton(text="🖥 Barcha kinolar", url='https://t.me/TarjimaSerial_Uz'),
        InlineKeyboardButton(text='🔍 Search', switch_inline_query_current_chat='')
    )
    keyboard.adjust(1, 2, 1)
    return keyboard.as_markup(resize_keyboard=True)
