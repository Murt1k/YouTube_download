from aiogram import Router, F, types
from aiogram.fsm.state import StatesGroup, State
from aiogram.filters import Command

from ..repositories.APIRepository import APIRepository
from ..keyboards.kb import subcribe_keyboard
from ..config_reader import config
from ..language.ru import *
from ..utils.pagination import get_paginated_kb, Pagination, get_pagination_text

BASE_URL = config.base_url.get_secret_value()

router = Router()


class ChannelWorker(StatesGroup):
    url = State()
    station = State()


@router.message(F.text == subscribe_btn)
@router.message(Command("subscribe"))
async def cmd_subscribe(callback: types.CallbackQuery):
    """
    Router for command /subscribe and click button "subscribe"

    :return None:
    """
    try:
        channel_list = await APIRepository.get_subscriptions(
            telegram_id=str(callback.from_user.id)
        )
    except APIRepository.APIError as e:
        await callback.answer(str(e))
    else:
        if len(channel_list) == 0:
            await callback.answer(no_subscriptions)
        else:
            await callback.answer("Список ваших подписок: ")
            for i in channel_list:
                await callback.answer(
                    f"👤 {i['name']} - {i['url']}",
                    reply_markup=subcribe_keyboard(i['id'])
                )


@router.callback_query(F.data.startswith("unsubcribe_"))
async def cmd_unsubscribe(callback: types.CallbackQuery):
    channel_id = str(callback.data.replace('unsubcribe_', ''))
    try:
        await APIRepository.unsubscribe_to_channel(
            channel_id=int(channel_id),
            telegram_id=str(callback.from_user.id)
        )
    except APIRepository.APIError as e:
        await callback.message.answer(str(e))
    else:
        await callback.message.answer(unsubscribe)


@router.callback_query(F.data.startswith("channel_videos_"))
async def cmd_unsubscribe(callback: types.CallbackQuery):
    channel_id = str(callback.data.replace('channel_videos_', ''))
    try:
        response = await APIRepository.get_channel_videos(
            channel_id=int(channel_id),
            telegram_id=str(callback.from_user.id)
        )
    except APIRepository.APIError as e:
        await callback.message.answer(str(e))
    else:
        await callback.message.answer(
            await get_pagination_text(
                videos=response
            ),
            reply_markup=await get_paginated_kb(
                videos=response,
                url=channel_id
            )

        )


@router.callback_query(Pagination.filter())
async def channel_videos_pagination_callback(callback: types.CallbackQuery, callback_data: Pagination):
    try:
        response = await APIRepository.get_channel_videos(
            channel_id=int(callback_data.url),
            telegram_id=str(callback.from_user.id),
            offset=callback_data.page * 10
        )
    except APIRepository.APIError as e:
        await callback.message.answer(str(e))
    else:
        await callback.message.edit_text(
            text=await get_pagination_text(
                videos=response,
                page=callback_data.page
            ),
            reply_markup=await get_paginated_kb(
                videos=response,
                url=callback_data.url,
                page=callback_data.page
            )
        )
