import asyncio
import logging

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from annoybot.keyboards import reply_keyboard
from annoybot.tasks import TaskAction
from annoybot.user import UserStore

router = Router()


class AddTaskState(StatesGroup):
    waiting_for_title = State()


class Settings(BaseSettings):
    """Reads BOT_TOKEN from the environment or from `.env` in the current folder."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    bot_token: SecretStr


@router.message(CommandStart())
async def on_start(message: Message, users: UserStore) -> None:
    if message.from_user is None:
        return
    name = message.from_user.full_name
    users.get_or_create(tg_id=message.from_user.id, name=name)
    await message.answer(
        f"Hi, {name}! What can I help you today with?", reply_markup=reply_keyboard()
    )


# @router.message(F.text == "Remind")
# async def on_remind(message: Message) -> None:
#     await message.answer("🔔 Time to exercise!", reply_markup=reminder_keyboard(task_id=1))


@router.message(F.text == "Add Task")
async def on_add_task(message: Message, state: FSMContext) -> None:
    await message.answer("What would you like to be reminded about?")
    await state.set_state(AddTaskState.waiting_for_title)  # the next message is the task title


@router.message(F.text == "My Tasks")
async def on_my_tasks(message: Message, users: UserStore, state: FSMContext) -> None:
    await state.clear()  # leaving the "add task" flow if the user was in it
    if message.from_user is None:
        return
    user = users.get(tg_id=message.from_user.id)
    await message.answer(f"Here are your tasks:{user.open_tasks()}")


# Registered after the button handlers, so "Add Task" / "My Tasks" are never taken as a title.
@router.message(AddTaskState.waiting_for_title, F.text)
async def on_task_title(message: Message, users: UserStore, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return
    user = users.get_or_create(tg_id=message.from_user.id, name=message.from_user.full_name)
    task = user.add_task(message.text)
    await state.clear()
    await message.answer(f"Added: {task.title}")


@router.callback_query(TaskAction.filter())
async def on_task_action(callback: CallbackQuery, callback_data: TaskAction) -> None:
    await callback.answer(f"You pressed {callback_data.action}")
    if isinstance(callback.message, Message):
        await callback.message.edit_text(f"Task {callback_data.task_id}: {callback_data.action}")


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = Settings()
    bot = Bot(token=settings.bot_token.get_secret_value())
    users = UserStore()
    dp = Dispatcher(users=users)
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
