from aiogram.fsm.state import State, StatesGroup


class AddTaskState(StatesGroup):
    waiting_for_title = State()
