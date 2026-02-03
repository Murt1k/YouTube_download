from typing import Union, Optional
from copy import copy

from aiohttp import ClientResponse
from ..language.ru import error_500, error_401
from ..config_reader import config
import aiohttp

BASE_URL = config.base_url.get_secret_value()
ADMIN_KEY = config.admin_key.get_secret_value()


class APIRepository:

    url: str = BASE_URL
    _header: dict = {
        'Content-Type': 'application/json'
    }

    class BaseError(Exception):
        pass

    class APIError(BaseError):
        pass

    @classmethod
    async def __post_request(cls, url, data, header = None):
        if not header:
            header = cls._header
        async with aiohttp.ClientSession() as session:
            async with session.post(
                    url=url,
                    headers=header,
                    json=data
            ) as response:
                await cls.__handle_response(response=response)
                response_json: Union[list, dict] = await response.json()
                return response_json

    @classmethod
    async def __handle_response(cls, response: ClientResponse):
        if response.status == 401:
            raise cls.APIError(
                error_401
            )
        if response.status == 400:
            data = await response.json()
            raise cls.APIError(
                data.get('detail') if data.get('detail') else 'Неверно указанные данные'
            )
        if response.status not in [200, 201, 204]:
            raise cls.APIError(
                error_500
            )

    @classmethod
    async def __get_request(cls, url, header=None):
        if not header:
            header = cls._header
        async with aiohttp.ClientSession() as session:
            async with session.get(
                    url=url,
                    headers=header
            ) as response:

                await cls.__handle_response(
                    response=response
                )
                response_json: Union[list, dict] = await response.json()
                return response_json

    @classmethod
    def __get_headers_with_auth(cls, telegram_id: str):
        header = copy(cls._header)
        header['Authorization'] = telegram_id
        return header

    @classmethod
    def __get_headers_with_admin_key(cls):
        header = copy(cls._header)
        header['admin-key'] = ADMIN_KEY
        return header

    @classmethod
    async def register(cls, telegram_id: str):
        data = {
            "telegram_id": telegram_id
        }

        response = await cls.__post_request(
            url=f"{cls.url}/api/v1/register", data=data
        )
        return response

    @classmethod
    async def subscribe_channel(cls, channel_url: str, telegram_id: str):
        data = {
            "url": channel_url
        }
        header = cls.__get_headers_with_auth(
            telegram_id=telegram_id
        )
        await cls.__post_request(
            url=f"{cls.url}/api/v1/subscribe_to_channel",
            data=data,
            header=header
        )

    @classmethod
    async def get_subscriptions(cls, telegram_id: str):
        header = cls.__get_headers_with_auth(
            telegram_id=telegram_id
        )
        response = await cls.__get_request(
            url=f'{cls.url}/api/v1/subscriptions',
            header=header
        )
        return response

    @classmethod
    async def create_video_in_api(
            cls,
            video_url: str,
            message_id: str,
            video_format: str
    ):
        data = {
            "url": video_url,
            "file_id": str(message_id),
            "video_format": video_format
        }
        # TODO
        header = cls.__get_headers_with_admin_key()
        response = await cls.__post_request(
            url=f"{cls.url}/api/v1/create_video",
            data=data,
            header=header
        )

    @classmethod
    async def get_analytic_info(cls):
        # TODO
        header = cls.__get_headers_with_admin_key()
        response = await cls.__get_request(
            url=f"{cls.url}/api/v1/analytic_info",
            header=header
        )
        return response

    @classmethod
    async def get_video(
            cls,
            url: str,
            telegram_id: str,
            video_format: str
    ) -> Optional[str]:
        data = {
            "url": url,
            "video_format": video_format
        }
        header = cls.__get_headers_with_auth(
            telegram_id=telegram_id
        )
        response = await cls.__post_request(
            url=f"{cls.url}/api/v1/get_file_id_by_url",
            data=data,
            header=header
        )
        file_id = response.get('file_id')
        if not file_id:
            await cls.__post_request(
                url=f"{cls.url}/api/v1/video_by_url",
                data=data,
                header=header
            )
            return
        else:
            return file_id

    @classmethod
    async def unsubscribe_to_channel(cls, channel_id: int, telegram_id: str):
        data = {
            "id": channel_id
        }
        header = cls.__get_headers_with_auth(
            telegram_id=telegram_id
        )
        await cls.__post_request(
            url=f"{cls.url}/api/v1/unsubscribe_to_channel",
            data=data,
            header=header
        )

    @classmethod
    async def get_channel_videos(cls, channel_id: int, telegram_id: str, offset: int = 0):
        data = {
            "id": channel_id
        }
        header = cls.__get_headers_with_auth(
            telegram_id=telegram_id
        )
        response = await cls.__post_request(
            url=f"{cls.url}/api/v1/get_channel_videos?offset={offset}",
            data=data,
            header=header
        )
        return response
