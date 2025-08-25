# main.py
import asyncio
import logging
from bot import dp, bot
from db import create_table
from handlers import start, quiz

logging.basicConfig(level=logging.INFO)


async def main():
    await create_table()
    dp.include_router(start.router)
    dp.include_router(quiz.router)
    await dp.start_polling(bot, skip_updates=True, delete_webhook=True)


if __name__ == "__main__":
    asyncio.run(main())