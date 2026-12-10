"""Entry point. Run with:  uv run python -m annoybot"""

import asyncio
import logging

from aiogram import Bot, Dispatcher

from annoybot.bot.handlers.root import router
from annoybot.config import Settings
from annoybot.db.memory import UserStore


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = Settings()
    bot = Bot(token=settings.bot_token.get_secret_value())
    dp = Dispatcher(users=UserStore())
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
