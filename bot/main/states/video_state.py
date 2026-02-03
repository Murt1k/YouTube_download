from aiogram.fsm.state import StatesGroup, State


class VideoState(StatesGroup):
    video_url = State()
    quality = State()
