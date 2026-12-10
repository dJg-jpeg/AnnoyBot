from aiogram import Router

from annoybot.bot.handlers import start, tasks

router = Router()
# Order matters: /start must be checked before the "waiting for a title" handlers.
router.include_routers(start.router, tasks.router)
