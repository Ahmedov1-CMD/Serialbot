from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware, Bot
from aiogram.types import Update, CallbackQuery, Message, InlineQuery

from database.CRUD import get_all_channels
from filter.filters import CheckJoinChannel
from keyboard.inline import chanel_button


class CheckChannelMiddleware(BaseMiddleware):
    def __init__(self, bot: Bot):
        super().__init__()
        self.bot = bot
        self.checker = CheckJoinChannel(bot)

    async def __call__(self, handler: Callable[[Update, Dict[str, Any]], Awaitable[Any]], event: Update,
                       data: Dict[str, Any]):
        user_id = None

        if isinstance(event.message, Message) and event.message.text:
            if event.message.text.lower().startswith('/start'):
                return await handler(event, data)  # start komandasida xabar yuborilmaydi

        if isinstance(event.message, Message):
            user_id = event.message.from_user.id
        elif isinstance(event.callback_query, CallbackQuery):
            user_id = event.callback_query.from_user.id
        elif isinstance(event.inline_query, InlineQuery):
            user_id = event.inline_query.from_user.id

        if user_id:
            is_subscribed = await self.checker.check_channel(user_id)

            if not is_subscribed:
                # CallbackQuery uchun javob berish
                if isinstance(event.callback_query, CallbackQuery):
                    if event.callback_query.data == 'channel:ok':
                        await event.callback_query.answer(
                            "‼ Botdan foydalanish uchun avval kanallarga obuna bo'ling!",
                            show_alert=True
                        )
                        return
                    else:
                        button = await chanel_button(self.bot)
                        await event.callback_query.message.answer(
                            text="<i>‼ Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling🙂\n\nKeyin <b>✅Tasdiqlashisngiz</b> kerak</i>",
                            reply_markup=button,
                        )
                        return

                # Oddiy xabarlar uchun javob
                elif isinstance(event.message, Message):
                    button = await chanel_button(self.bot)
                    await event.message.answer(
                        text="<i>‼ Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling🙂\n\nKeyin <b>✅Tasdiqlashisngiz</b> kerak</i>",
                        reply_markup=button,
                    )
                    return

        # Agar foydalanuvchi obuna bo'lsa yoki boshqa holatda, keyingi handler'ga o'tkazamiz
        return await handler(event, data)
