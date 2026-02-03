# from redis import StrictRedis, Redis
from typing import List, Set
from json import dumps, loads
from redis.asyncio import StrictRedis
from ..settings.settings import settings_instance as settings


def _init_connect() -> StrictRedis:
    return StrictRedis(
        host=settings.redis_host,
        port=int(settings.redis_port),
        db=settings.redis_db,
    )


class RedisConfig:

    class BaseError(Exception):
        pass

    class NotRedisConnectionError(Exception):
        pass

    def __init__(self):
        self.redis_instance: StrictRedis = _init_connect()

    def check_connect(self) -> None:
        try:
            response = self.redis_instance.ping()
            if not response:
                raise self.NotRedisConnectionError(
                    'Нет связи с redis'
                )
        except Exception as e:
            raise self.NotRedisConnectionError(
                str(e)
            )

    async def set_video_ids(self, video_ids: Set[str]) -> None:
        cache_video_ids = await self.redis_instance.get(
            name='video_ids'
        )
        if not cache_video_ids:
            await self.redis_instance.set(
                name='video_ids',
                value=dumps(video_ids)
            )
        else:
            await self.redis_instance.set(
                name='video_ids',
                value=dumps([
                    *list(video_ids),
                    loads(cache_video_ids)
                ])
            )

    async def get_value(self, name: str) -> str | bytes:
        return await self.redis_instance.get(
            name=name
        )

    async def set_value(self, name, value) -> None:
        await self.redis_instance.set(
            name=name,
            value=dumps(value)
        )

    async def delete_value(self, name: str) -> None:
        await self.redis_instance.delete(name)

    async def get_videos_info(self) -> str:
        return await self.redis_instance.get(
            name='videos_info'
        )

    async def remove_videos_info(self) -> None:
        await self.redis_instance.delete(
            'videos_info'
        )

    async def get_ready_videos(self) -> str:
        return await self.redis_instance.get(
            name='ready_videos'
        )

    async def remove_ready_videos(self) -> None:
        await self.redis_instance.delete(
            'ready_videos'
        )

