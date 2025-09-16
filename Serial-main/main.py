import logging
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import ADMIN, TOKEN
from header import router
from middleware.middleware import CheckChannelMiddleware


async def startup(bot: Bot):
    await bot.send_message(chat_id=ADMIN, text="<b>Bot ishga tushdi✅</b>")


async def shutdown(bot: Bot):
    await bot.send_message(chat_id=ADMIN, text="<b>Bot ishdan toxtadi🛑</b>")


async def main():
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.update.middleware(CheckChannelMiddleware(bot))
    dp.startup.register(startup)
    dp.shutdown.register(shutdown)
    dp.include_router(router=router)
    await dp.start_polling(bot)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
