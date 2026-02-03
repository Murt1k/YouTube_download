from aiogram import Router, F, types

from ..config_reader import config
from ..language.ru import info_btn
from ..repositories.APIRepository import APIRepository

BASE_URL = config.base_url.get_secret_value()
MAIN_USER_ID: str = config.main_user_id.get_secret_value()

router = Router()


@router.message(F.text == info_btn)
async def get_analytic_info(
    message: types.Message
):
    if str(message.from_user.id) == str(MAIN_USER_ID):
        response = await APIRepository.get_analytic_info()
        answer_str = f"""Количество пользователей: {response.get('users_count')}
        Количество видео: {response.get('videos_count')}
        Количество подписок: {response.get('channel_subscriptions_count')}
        Количество видео за этот месяц: {response.get('videos_count_in_this_month')}
        Количество видео за эту неделю: {response.get('videos_count_in_this_week')}
        Количество видео за этот день: {response.get('videos_count_in_this_day')}
        
        """
        await message.answer(answer_str)
