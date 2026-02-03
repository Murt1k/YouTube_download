from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
import re

from ..repositories.APIRepository import APIRepository
from ..keyboards.kb import main_keyboard, quality_selection
from ..config_reader import config
from ..language.ru import *
from ..services.video_handler import VideoHandler
from ..states.video_state import VideoState

BASE_URL = config.base_url.get_secret_value()
MAIN_USER_ID: str = config.main_user_id.get_secret_value()

router = Router()


# Вызывается после согласия пользователя
@router.callback_query(F.data == "approval")
async def cmd_login(callback: types.CallbackQuery):
    #/api/v1/register
    try:
        await APIRepository.register(
            telegram_id=str(callback.from_user.id)
        )
    except APIRepository.APIError as e:
        await callback.answer(str(e))
    else:
        await callback.message.answer(
            welcome_text,
            reply_markup=main_keyboard()
        )

    await callback.answer()


@router.message(F.video, F.caption)
async def take_video(message: types.Message):
    video_pattern = r'[0-9]+p - '
    found_str = re.findall(
        video_pattern,
        str(message.caption)
    )[0]
    url = str(message.caption).replace(found_str, '')
    video_format = found_str.replace('-', '')
    if str(message.from_user.id) == str(MAIN_USER_ID):
        await VideoHandler.forward_new_video(
            from_chat_id=message.from_user.id,
            message_id=message.message_id,
            url=url.replace(' ', ''),
            video_format=video_format.replace(' ', ''),
            caption=str(message.caption)
        )
    else:
        await message.answer('Зачем мне это?')


@router.message(F.text == 'new_videos')
async def check_new_videos(message: types.Message):
    if str(message.from_user.id) == str(MAIN_USER_ID):
        await VideoHandler.send_info_about_new_videos()


@router.message(F.text == 'error')
async def report_error(message: types.Message):
    if str(message.from_user.id) == str(MAIN_USER_ID):
        await VideoHandler.report_error()


@router.callback_query(F.data.startswith("v_"))
async def cmd_video_link(callback: types.CallbackQuery, state: FSMContext):
    link = str(callback.data.replace('v_', ''))
    await callback.message.answer(
        text='Выберите качество: ',
        reply_markup=quality_selection()
    )
    await state.update_data(video_url=link)
    await state.set_state(VideoState.quality)


@router.message(F.text.regexp(r'^(https?://|www\.)[^\s/$.?#].[^\s]*').as_("any_link"))
async def cmd_link(callback: types.CallbackQuery, state: FSMContext):
    """
    Router. If user send youtube url

    :return : None
    """
    from re import match

    url = str(callback.text)
    video_pattern = r'(?:https?://)?(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)([a-zA-Z0-9_-]{11})'
    channel_pattern = r'(?:https?://)?(?:www\.)?youtube\.com/(?:channel/|user/|c/|@)([a-zA-Z0-9_-]+)'
    playlist_pattern = r'(?:https?://)?(?:www\.)?youtube\.com/playlist\?list=([a-zA-Z0-9_-]+)'

    if match(video_pattern, url):
        await callback.answer(
            text='Выберите качество: ',
            reply_markup=quality_selection()
        )
        await state.update_data(video_url=url)
        await state.set_state(VideoState.quality)
    elif match(channel_pattern, url):
        try:
            await APIRepository.subscribe_channel(
                channel_url=str(url),
                telegram_id=str(callback.from_user.id)
            )
        except APIRepository.APIError as e:
            await callback.answer(str(e))
        else:
            await callback.answer(subscription_completed)
    elif match(playlist_pattern, url):
        await callback.answer("Это ссылка на плейлист.")
    else:
        await callback.answer(
            error_400,
            reply_markup=main_keyboard()
        )


@router.callback_query(F.data.startswith('quality_'))
async def capture_age(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    video_url = data.get('video_url')
    if video_url:
        quality = str(callback.data.replace('quality_', ''))
        file_id = await APIRepository.get_video(
            url=str(video_url),
            telegram_id=str(callback.from_user.id),
            video_format=quality
        )
        if file_id:
            await VideoHandler.forward_video(
                user_id=int(callback.from_user.id),
                from_chat_id=int(MAIN_USER_ID),
                message_id=int(file_id)
            )
        else:
            await callback.message.answer(info_send_late)
    else:
        await callback.message.answer(no_video_url)
    await state.clear()

