from aiogram import types
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from ..language.ru import *
from typing import Optional
from aiogram.filters.callback_data import CallbackData


class NumbersCallbackFactory(CallbackData, prefix="unsubcribe"):
    action: str
    url: Optional[str] = None


class NumbersCallbackFactory(CallbackData, prefix="channel_videos"):
    action: str
    url: Optional[str] = None


def make_inline_kb(text: str, callback_data: str) -> InlineKeyboardMarkup:
	"""
	Функиця возвращает инлайн-кнопку с callback data

	:param text: str. Текст кнопки

	:param callback_data: str. callback_data from InlineKeyboard

	:return: InlineKeyboardMarkup
	"""
	builder = InlineKeyboardBuilder()

	builder.add(
		types.InlineKeyboardButton(
			text=text,
			callback_data=callback_data
		)
	)

	return builder.as_markup()

def make_column_keyboard(items: list[str]) -> ReplyKeyboardMarkup:
	"""
	Создаёт реплай-клавиатуру с кнопками в один столбец
	:param items: список текстов для кнопок
	:return: объект реплай-клавиатуры
	"""
	keyboard = [[KeyboardButton(text=item)] for item in items]
	return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def quality_selection() -> InlineKeyboardMarkup:
	buttons = [
		[
			# types.InlineKeyboardButton(text="mp3", callback_data="mp3"),
			types.InlineKeyboardButton(text="144p", callback_data="quality_144p"),
			types.InlineKeyboardButton(text="360p", callback_data="quality_360p")
		],
		[
			types.InlineKeyboardButton(text="480p", callback_data="quality_480p"),
			types.InlineKeyboardButton(text="720p", callback_data="quality_720p"),
			types.InlineKeyboardButton(text="1080p", callback_data="quality_1080p")
		],
	]
	keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
	return keyboard


def main_keyboard() -> ReplyKeyboardMarkup:
	"""
	Функция создаёт реплай-клавиатуру с кнопками в строку.
	Поиск, подписки премиум

	:return: ReplyKeyboardMarkup
	"""

	kb = [
		[
			KeyboardButton(text=search_btn),
			KeyboardButton(text=subscribe_btn),
		],
		[
			KeyboardButton(text=premium_btn),
			KeyboardButton(text=help_btn)
		]
	]

	keyboard = ReplyKeyboardMarkup(
		keyboard=kb,
		resize_keyboard=True
	)

	return keyboard


def video_keyboard(link) -> InlineKeyboardMarkup:
	buttons = [
		[
			types.InlineKeyboardButton(text="Скачать", callback_data=f"video_{link}"),
		],
	]
	keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
	return keyboard


def subcribe_keyboard(link) -> InlineKeyboardMarkup:
	buttons = [
		[
			types.InlineKeyboardButton(text="Отписаться", callback_data=f"unsubcribe_{link}"),
			types.InlineKeyboardButton(text="Видео", callback_data=f"channel_videos_{link}"),
		],
	]
	keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
	return keyboard
