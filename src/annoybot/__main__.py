import asyncio
import logging

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from annoybot.keyboards import ADD_TASK_BUTTON_TEXT, MY_TASKS_BUTTON_TEXT, reply_keyboard
from annoybot.tasks import TaskAction
from annoybot.user import UserStore

router = Router()

MAX_TITLE_LENGTH = 200


class AddTaskState(StatesGroup):
    waiting_for_title = State()


class Settings(BaseSettings):
    """Reads BOT_TOKEN from the environment or from `.env` in the current folder."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    bot_token: SecretStr


@router.message(CommandStart())
async def on_start(message: Message, users: UserStore, state: FSMContext) -> None:
    await state.clear()  # /start always leaves the "add task" flow
    if message.from_user is None:
        return
    name = message.from_user.full_name
    if not users.get_user(tg_id=message.from_user.id):
        users.create_user(tg_id=message.from_user.id, name=name)
    await message.answer(
        f"Hi, {name}! What can I help you today with?", reply_markup=reply_keyboard()
    )


@router.message(F.text == ADD_TASK_BUTTON_TEXT)
async def on_add_task(message: Message, state: FSMContext) -> None:
    await message.answer("What would you like to be reminded about?")
    await state.set_state(AddTaskState.waiting_for_title)  # the next message is the task title


@router.message(F.text == MY_TASKS_BUTTON_TEXT)
async def on_my_tasks(message: Message, users: UserStore, state: FSMContext) -> None:
    await state.clear()  # leaving the "add task" flow if the user was in it
    if message.from_user is None:
        return
    user = users.get_user(tg_id=message.from_user.id)
    tasks = user.open_tasks() if user else []
    answer = ""
    if tasks:
        lines = "\n".join(f"{number}. {task.title}" for number, task in enumerate(tasks, start=1))
        answer = f"Here are your tasks:\n{lines}"
    else:
        answer = "You don't have any open tasks."
    await message.answer(answer)


# Registered after the button handlers, so "Add Task" / "My Tasks" are never taken as a title.
@router.message(AddTaskState.waiting_for_title, F.text)
async def on_task_title(message: Message, users: UserStore, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return
    title = message.text.strip()
    # On a rejected title the state stays set, so the user can simply try again.
    if not title or title.startswith("/"):
        await message.answer("Please send the task as plain text, not a command.")
        return
    if len(title) > MAX_TITLE_LENGTH:
        await message.answer(f"That's too long. Keep it under {MAX_TITLE_LENGTH} characters.")
        return
    # The store is in memory, so after a restart a user may be unknown until /start.
    user = users.get_user(tg_id=message.from_user.id) or users.create_user(
        tg_id=message.from_user.id, name=message.from_user.full_name
    )
    task = user.add_task(title)
    await state.clear()
    await message.answer(f"Added: {task.title}")


# Must stay after on_task_title: it catches whatever is not text (photos, stickers, ...).
@router.message(AddTaskState.waiting_for_title)
async def on_task_title_not_text(message: Message) -> None:
    await message.answer("Please send the task as text.")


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
