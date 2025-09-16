from aiogram import Bot
from aiogram.filters import BaseFilter
from aiogram.filters.callback_data import CallbackData
from aiogram.types import Message, CallbackQuery

from config import ADMIN
from database.CRUD import get_all_channels, get_movie_count, get_referral_count, movie_count_zero, referral_count_zero


# ----------------------------------------------------------------------------------------------------- #
class CheckChannel(CallbackData, prefix='channel'):
    action: str


# ----------------------------------------------------------------------------------------------------- #
class MovieAccessFilter(BaseFilter):
    required_referrals = 1
    required_movies = 15

    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user_id = event.from_user.id

        # Tekshiruvlar
        movie_count = get_movie_count(user_id)
        referral_count = get_referral_count(user_id)

        if movie_count < self.required_movies:
            return True  # Foydalanuvchi kinolarni ko'rishda davom etishi mumkin
        if referral_count >= self.required_referrals:
            movie_count_zero(user_id)
            referral_count_zero(user_id)
            return True  # Referral vazifasi bajarilgan, davom etishi mumkin

        # Foydalanuvchi shartlarni bajarmagan
        from keyboard.inline import send_referral_text
        if isinstance(event, Message):

            await event.answer(
                text="‼ Siz botdan foydalanishda davom etish uchun 1 ta do'stingizni taklif qilishingiz kerak.",
                reply_markup=send_referral_text(user_id)
            )
        elif isinstance(event, CallbackQuery):
            await event.message.edit_text(
                "‼ Siz botdan foydalanishda davom etish uchun 1 ta do'stingizni taklif qilishingiz kerak.",
                reply_markup=send_referral_text(user_id)
            )
        return False


# ----------------------------------------------------------------------------------------------------- #
class CheckJoinChannel:
    def __init__(self, bot: Bot):
        self.bot = bot
        self.channels = get_all_channels()

    async def check_channel(self, user_id: int) -> bool:
        for channel in self.channels:
            try:
                member = await self.bot.get_chat_member(chat_id=channel.channel_id, user_id=user_id)
                if member.status not in ['member', 'administrator', 'creator']:
                    return False
            except Exception as e:
                await self.bot.send_message(chat_id=int(ADMIN), text=f"{e} - xatolik check channel filer file")
                return False
        return True

class CheckAdmin:
    def __init__(self, bot: Bot):
        self.bot = bot

    async def is_bot_admin(self, chat_id: int) -> bool:
        try:
            bot_member = await self.bot.get_chat_member(chat_id=chat_id, user_id=self.bot.id)
            if bot_member.status in ['administrator', 'creator']:
                return True
            return False
        except Exception as e:
            await self.bot.send_message(chat_id=int(ADMIN),
                                        text=f"Xatolik {e} botni guruhda admin ekanligini tekshirishda xatolik yuz berdi")
            return False

    async def bot_exists_in_chat(self, chat_id: int) -> bool:
        try:
            bot_member = await self.bot.get_chat_member(chat_id, self.bot.id)
            return bot_member is not None
        except Exception as e:
            await self.bot.send_message(chat_id=int(ADMIN),
                                        text=f"Xatolik {e} botni guruhda borligini tekshirishda xatolik yuz berdi")
            return False
