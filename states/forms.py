from aiogram.fsm.state import State, StatesGroup

class AppleConsult(StatesGroup):
    waiting_question = State()

class DevOrder(StatesGroup):
    waiting_description = State()

class EducationOrder(StatesGroup):
    waiting_info = State()