from aiogram import Router, F, types
from aiogram.filters import Command

from main.keyboards.kb import make_inline_kb
from main.language.ru import start_text, approval

router = Router()


# Хэндлер на команду /start
@router.message(Command("start"))
async def cmd_start(message: types.Message):
    # TODO проверка, принимал ли пользователь пользовательское соглашение
    # если да, то выводить другое сообщение
    await message.reply(
        start_text,
        reply_markup=make_inline_kb(approval, "approval")
    )
