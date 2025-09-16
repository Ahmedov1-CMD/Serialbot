import asyncio
import re
import logging
import random
from typing import Optional, Dict, Callable, Awaitable, List, Dict
from aiogram import types, Bot
from aiogram.types import InlineQueryResultArticle, InputTextMessageContent, LinkPreviewOptions

from config import BOT_USER
from database.CRUD import get_all_serial, get_all_users, get_serial_title
from keyboard.inline import chanel_button, referal_button


# ----------------------------------------------------------------------------------------------------- #
def uz_text(message):
    return (
        f'<b>👋Assalomu alaykum <a href="tg://user?id={message.from_user.id}">{message.from_user.full_name}</a> botimizga hush kelibsiz!</b>\n\n'
        f'<i>🎥 Bot orqali siz sevimli filmlar, seriallar va multfilmlarni sifatli formatda ko\'rishingiz mumkin</i>\n\n'
        f'<b>Quyidagi menudan kerakli bo\'limni tanlang👇</b>')


# ----------------------------------------------------------------------------------------------------- #
async def handle_subscription_check(message: types.Message, bot: Bot):
    button = await chanel_button(bot)
    await message.answer(
        text="<i>‼ Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling🙂\n\nKeyin <b>✅Tasdiqlashisngiz</b> kerak</i>",
        reply_markup=button)


# ----------------------------------------------------------------------------------------------------- #
def parse_start_data(text):
    if len(text) > 6:
        data = text.split(' ')[1]
        text1 = data.split('_')
        if len(text1) > 1:
            return data.split('_')
        else:
            return data, None
    return None, None


# ----------------------------------------------------------------------------------------------------- #

async def inline_query_all_serial(query: types.InlineQuery, bot: Bot):
    offset = int(query.offset or 0)
    limit = 50
    all_movie = get_all_serial()[offset:offset + limit]
    results = []
    if query.chat_type == 'sender':
        for movie in all_movie:
            result = InlineQueryResultArticle(
                type='article',
                id=f"{movie.id}_{random.randint(1000, 9999)}",
                title=movie.name,
                thumbnail_url=movie.album_url,
                input_message_content=InputTextMessageContent(
                    message_text=f"{movie.id}",
                    parse_mode='HTML',
                ),
            )
            results.append(result)
    else:
        for movie in all_movie:
            result = InlineQueryResultArticle(
                type='article',
                id=f"{movie.id}_{random.randint(1000, 9999)}",
                title=movie.name,
                thumbnail_url=movie.album_url,
                input_message_content=InputTextMessageContent(
                    message_text=referral_text(movie),
                    link_preview_options=LinkPreviewOptions(url=movie.album_url),
                    parse_mode='HTML',
                ),
                reply_markup=referal_button(movie)

            )
            results.append(result)

    next_offset = str(offset + limit) if len(all_movie) == limit else ""
    try:
        await bot.answer_inline_query(query.id, next_offset=next_offset,
                                      switch_pm_text=f"🔎 Barcha filmlar", switch_pm_parameter='switch_pm',
                                      results=results, is_personal=True, cache_time=0, )
    except Exception as e:
        pass


# ------------------------------------------------------------------------------------------------------------- #
async def inline_query_title(query: types.InlineQuery, bot: Bot, text):
    offset = int(query.offset or 0)
    limit = 50
    cleaned = re.sub(r'^\w\s]', '', text, flags=re.UNICODE)
    movies = get_serial_title(cleaned)[offset:offset + limit]
    results = []
    if query.chat_type == 'sender':
        for movie in movies:
            result = InlineQueryResultArticle(
                type='article',
                id=f"{movie.id}_{random.randint(1000, 9999)}",
                title=movie.name,
                thumbnail_url=movie.album_url,
                input_message_content=InputTextMessageContent(
                    message_text=f"{movie.id}",
                    parse_mode='HTML',
                ),
            )
            results.append(result)
    else:
        for movie in movies:
            result = InlineQueryResultArticle(
                type='article',
                id=f"{movie.id}_{random.randint(1000, 9999)}",
                title=movie.name,
                thumbnail_url=movie.album_url,
                input_message_content=InputTextMessageContent(
                    message_text=referral_text(movie),

                    link_preview_options=LinkPreviewOptions(url=movie.album_url),
                    parse_mode='HTML',
                ),
                reply_markup=referal_button(movie)

            )
            results.append(result)
    next_offset = str(offset + limit) if len(movies) == limit else ""
    try:
        await bot.answer_inline_query(query.id, switch_pm_text=f"🔎 Qidiruv Natijasi | {len(results)}",
                                      switch_pm_parameter='start_searching', next_offset=next_offset,
                                      results=results, cache_time=0)
    except Exception as e:
        print(f"123 {e}")


def referral_text(serial):
    return f"🎬 Serial Nomi: {serial.name}\n\nSerial Kodi:{serial.id}\n<a href='https://t.me/{BOT_USER}?start=serial_{serial.id}'>👇👇👇👇👇👇👇👇\nSERIALNI KO'RISH UCHUN BOSING\n👆👆👆👆👆👆👆👆</a>\n\n<i>🍿 Filmlar olami: @HD_TarjimaKino \n🤖 Eng Yaxshi Filmlar: @{BOT_USER}</i>"


class TelegramSender:
    def __init__(self, bot: Bot):
        self.bot = bot
        self.batch_size = 25
        self.delay = 0.05  # 50ms delay between messages (20 msgs/sec)
        self.stats = {"success": 0, "failed": 0}

    async def forward_message(self, user_id: int, from_chat_id: int, message_id: int) -> bool:
        try:
            await self.bot.forward_message(user_id, from_chat_id, message_id)
            await asyncio.sleep(self.delay)
            self.stats["success"] += 1
            return True
        except Exception as e:
            self.stats["failed"] += 1
            return False

    async def broadcast(self, get_users: Callable[[int, int], Awaitable[List[int]]], from_chat_id: int,
                        message_id: int) -> Dict[str, int]:
        offset = 0
        while True:
            # Get next batch of users
            users = get_users(offset, self.batch_size)
            if not users:
                break
            tasks = [self.forward_message(user_id, from_chat_id, message_id) for user_id in users]
            await asyncio.gather(*tasks)
            offset += self.batch_size
        return self.stats
