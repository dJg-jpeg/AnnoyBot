from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from annoybot.bot.keyboards import reply_keyboard
from annoybot.bot.texts import en as texts
from annoybot.db.memory import UserStore

router = Router()


@router.message(CommandStart())
async def on_start(message: Message, users: UserStore, state: FSMContext) -> None:
    await state.clear()  # /start always leaves the "add task" flow
    if message.from_user is None:
        return
    name = message.from_user.full_name
    if not users.get_user(tg_id=message.from_user.id):
        users.create_user(tg_id=message.from_user.id, name=name)
    await message.answer(texts.GREETING.format(name=name), reply_markup=reply_keyboard())
