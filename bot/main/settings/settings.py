
class Settings:
    redis_host: str = 'redis_db'
    redis_port: str = '6379'
    redis_db: int = 1
    sleep_time: int = 5


def get_settings() -> Settings:
    return Settings()


settings_instance: Settings = get_settings()
