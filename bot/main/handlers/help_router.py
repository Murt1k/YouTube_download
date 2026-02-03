from aiogram import Router, F, types
from aiogram.filters import Command

from ..config_reader import config
from ..language.ru import help_btn, help_text

BASE_URL = config.base_url.get_secret_value()

router = Router()


# @router.callback_query(Command("help"))
@router.message(F.text == help_btn)
@router.message(Command("help"))
async def cmd_help(callback: types.CallbackQuery):
    await callback.answer(help_text)

