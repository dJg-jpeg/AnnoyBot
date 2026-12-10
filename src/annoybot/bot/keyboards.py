from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from annoybot.bot.callbacks import Action, TaskAction
from annoybot.bot.texts import en as texts


def reply_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text=texts.ADD_TASK_BUTTON)
    kb.button(text=texts.MY_TASKS_BUTTON)
    kb.adjust(2)
    return kb.as_markup(
        resize_keyboard=True, is_persistent=True, input_field_placeholder=texts.INPUT_PLACEHOLDER
    )


def reminder_keyboard(task_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for text, action in (
        (texts.DONE_BUTTON, Action.DONE),
        (texts.SNOOZE_BUTTON, Action.SNOOZE),
        (texts.SKIP_BUTTON, Action.SKIP),
    ):
        kb.button(text=text, callback_data=TaskAction(action=action, task_id=task_id))
    kb.adjust(3)  # 3 buttons in one row
    return kb.as_markup()
