from aiogram import Router, F, types
from aiogram.filters import Command

from ..config_reader import config
from ..language.ru import *

BASE_URL = config.base_url.get_secret_value()

router = Router()


@router.message(F.text == search_btn)
@router.message(Command("search"))
async def cmd_search(callback: types.CallbackQuery):
    await callback.answer('Функционал не реализован')


@router.callback_query(F.data == "channel_videos")
async def channel_videos(callback: types.CallbackQuery):
    pass
