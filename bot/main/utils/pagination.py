from typing import List
import json

from aiogram.exceptions import TelegramBadRequest
from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


class Pagination(CallbackData, prefix="pag", sep=';'):
    page: int
    url: str


async def get_pagination_text(videos: List[dict], page: int = 0) -> str:
    result = f'Список видео: \n'
    index = (page * 10) + 1
    for video in videos:
        result += (f"{index}. {video.get('title')}.\n"
                   f"\t\tДлительность: {video.get('length_time')}.\n"
                   f"\t\tОпубликовано: {video.get('published_time')}.\n"
                   f"\t\tПросмотров: {video.get('view_count')}\n\n"
                   )
        index += 1
    return result


async def get_paginated_kb(videos: List[dict], url: str, page: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    index = (page * 10) + 1
    for video in videos:
        builder.add(InlineKeyboardButton(text=str(index), callback_data=f"v_{video.get('url')}"))
        index += 1

    buttons_row = []
    if page > 0:
        buttons_row.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=Pagination(page=page - 1, url=url).pack(),
            )
        )
    buttons_row.append(
        InlineKeyboardButton(
            text="➡️",
            callback_data=Pagination(page=page + 1, url=url).pack(),
        )
    )
    builder.row(*buttons_row)

    return builder.as_markup()

