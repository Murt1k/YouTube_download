import json
from typing import List

from bot import bot
from ..repositories.APIRepository import APIRepository
from ..tasks.redis_config import RedisConfig


class VideoHandler:

    redis_config: RedisConfig = RedisConfig()
    api_repository: APIRepository = APIRepository

    class BaseError(Exception):
        pass

    @classmethod
    async def save_video(cls, message_id: int, url: str, video_format: str):
        """Сохранить видео в АПИ"""
        await cls.api_repository.create_video_in_api(
            video_url=url,
            message_id=str(message_id),
            video_format=video_format
        )

    @classmethod
    async def report_error(cls):
        error_info = await cls.redis_config.get_value('errors')
        if error_info:
            error_info_list: List[dict] = json.loads(error_info)
            await cls.redis_config.delete_value('errors')
            for error in error_info_list:
                telegram_ids = error.get('telegram_ids')
                for telegram_id in telegram_ids:
                    await bot.send_message(
                        chat_id=telegram_id,
                        text=error.get('desc') + ' 😢'
                    )

    @classmethod
    async def send_info_about_new_videos(cls):
        videos_info = await cls.redis_config.get_videos_info()
        if videos_info:
            videos_info = json.loads(videos_info)
            await cls.redis_config.remove_videos_info()
            for video_info in videos_info:
                users: List[dict] = video_info.get('users')
                video: dict = video_info.get('video')
                channel_name: str = video_info.get('channel_name')

                # video_id: str = video.get('video_id')
                published_time: str = video.get('published_time')
                length_time: str = video.get('length_time')
                view_count: str = video.get('view_count')
                title: str = video.get('title')
                url: str = video.get('url')
                # image_url: str = video.get('image_url')
                for user in users:
                    user: dict
                    telegram_id: str = user.get('telegram_id')
                    await bot.send_message(
                        chat_id=telegram_id,
                        text=f"Новое видео на канале {channel_name}.\n"
                             f"\t\tНазвание: {title} \n"
                             f"\t\tСсылка на видео: {url}. \n"
                             f"\t\tДлительность: {length_time}.\n"
                             f"\t\tОпубликовано: {view_count}.\n"
                             f"\t\tПросмотров: {published_time}\n"
                    )

    @classmethod
    async def forward_video(
            cls,
            user_id: int,
            from_chat_id: int,
            message_id: int
    ):
        """Переслать видео пользователю, которое уже есть в чате"""
        await bot.copy_message(
            user_id, from_chat_id, message_id,
            disable_notification=False
        )

    @classmethod
    async def forward_new_video(
        cls,
        from_chat_id: int,
        message_id: int,
        url: str,
        video_format: str,
        caption: str
    ):
        """Переслать видео, которое еще не было в чате (метод вызывается, когда бот отправляет новое видео)"""
        ids_byte = await cls.redis_config.get_value(
            name=caption
        )
        if ids_byte:
            await cls.save_video(
                message_id=message_id,
                url=url,
                video_format=video_format,
            )
            ids: List[int] = json.loads(ids_byte)
            for user_id in ids:
                await bot.copy_message(
                    int(user_id), from_chat_id, message_id,
                    disable_notification=False
                )
