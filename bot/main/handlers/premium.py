from aiogram import Router, F, types
from aiogram.filters import Command

from ..config_reader import config
from ..language.ru import premium_btn

BASE_URL = config.base_url.get_secret_value()

router = Router()


@router.message(F.text == premium_btn)
@router.message(Command("premium"))
async def cmd_help(callback: types.CallbackQuery):
    await callback.answer("Функционал не реализован")
