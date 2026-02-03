import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from main.config_reader import config
from main.handlers import (questions, different_types, subscribe,
                           help_router, search, premium, info)

# Объект бота
bot = Bot(
    token=config.bot_token.get_secret_value(),
    # session=session,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
    )
)

BASE_URL = config.base_url.get_secret_value()


async def _init_bot():
    # Логгирование
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )

    # Диспетчер
    dp = Dispatcher(storage=MemoryStorage())

    # Регистрация роутеров
    dp.include_routers(
        questions.router,
        different_types.router,
        subscribe.router,
        help_router.router,
        search.router,
        premium.router,
        info.router
    )

    await dp.start_polling(bot)


# Запуск процесса поллинга новых апдейтов
async def main():
    await _init_bot()


if __name__ == "__main__":
    asyncio.run(main())
