from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from annoybot.tasks import Action, TaskAction


def reply_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text="Add Task")
    kb.button(text="My Tasks")  # add_task() adds a new row if the previous row is full
    kb.adjust(2)
    return kb.as_markup(
        resize_keyboard=True, is_persistent=True, input_field_placeholder="Pick an action"
    )


def reminder_keyboard(task_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Done", callback_data=TaskAction(action=Action.DONE, task_id=task_id))
    kb.button(text="⏰ Snooze", callback_data=TaskAction(action=Action.SNOOZE, task_id=task_id))
    kb.button(text="⏭ Skip", callback_data=TaskAction(action=Action.SKIP, task_id=task_id))
    kb.adjust(3)  # 3 buttons in one row
    return kb.as_markup()
