from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from annoybot.bot.callbacks import TaskAction
from annoybot.bot.states import AddTaskState
from annoybot.bot.texts import en as texts
from annoybot.db.memory import UserStore

MAX_TITLE_LENGTH = 200

router = Router()


@router.message(F.text == texts.ADD_TASK_BUTTON)
async def on_add_task(message: Message, state: FSMContext) -> None:
    await message.answer(texts.ASK_TASK_TITLE)
    await state.set_state(AddTaskState.waiting_for_title)  # the next message is the task title


@router.message(F.text == texts.MY_TASKS_BUTTON)
async def on_my_tasks(message: Message, users: UserStore, state: FSMContext) -> None:
    await state.clear()  # leaving the "add task" flow if the user was in it
    if message.from_user is None:
        return
    user = users.get_user(tg_id=message.from_user.id)
    tasks = user.open_tasks() if user else []
    if not tasks:
        await message.answer(texts.NO_OPEN_TASKS)
        return
    lines = "\n".join(
        texts.TASK_LINE.format(number=number, title=task.title)
        for number, task in enumerate(tasks, start=1)
    )
    await message.answer(texts.TASK_LIST.format(lines=lines))


# Registered after the button handlers, so button labels are never taken as a title.
@router.message(AddTaskState.waiting_for_title, F.text)
async def on_task_title(message: Message, users: UserStore, state: FSMContext) -> None:
    if message.from_user is None or message.text is None:
        return
    title = message.text.strip()
    # On a rejected title the state stays set, so the user can simply try again.
    if not title or title.startswith("/"):
        await message.answer(texts.TITLE_IS_COMMAND)
        return
    if len(title) > MAX_TITLE_LENGTH:
        await message.answer(texts.TITLE_TOO_LONG.format(limit=MAX_TITLE_LENGTH))
        return
    # The store is in memory, so after a restart a user may be unknown until /start.
    user = users.get_user(tg_id=message.from_user.id) or users.create_user(
        tg_id=message.from_user.id, name=message.from_user.full_name
    )
    task = user.add_task(title)
    await state.clear()
    await message.answer(texts.TASK_ADDED.format(title=task.title))


# Must stay after on_task_title: it catches whatever is not text (photos, stickers, ...).
@router.message(AddTaskState.waiting_for_title)
async def on_task_title_not_text(message: Message) -> None:
    await message.answer(texts.TITLE_NOT_TEXT)


@router.callback_query(TaskAction.filter())
async def on_task_action(callback: CallbackQuery, callback_data: TaskAction) -> None:
    await callback.answer(texts.ACTION_PRESSED.format(action=callback_data.action))
    if isinstance(callback.message, Message):
        await callback.message.edit_text(
            texts.ACTION_RESULT.format(task_id=callback_data.task_id, action=callback_data.action)
        )
