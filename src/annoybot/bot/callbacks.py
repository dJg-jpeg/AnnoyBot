from enum import StrEnum

from aiogram.filters.callback_data import CallbackData


class Action(StrEnum):
    DONE = "done"
    SNOOZE = "snooze"
    SKIP = "skip"


class TaskAction(CallbackData, prefix="task"):
    """Packed into the button as e.g. "task:done:42" and unpacked again on press."""

    action: Action
    task_id: int
