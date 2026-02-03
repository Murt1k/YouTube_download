from pydantic_settings import BaseSettings
from pydantic import SecretStr


class Config(BaseSettings):
    bot_token: SecretStr
    base_url: SecretStr
    main_user_id: SecretStr
    admin_key: SecretStr
    
    class Config:
        env_file = '.env'
        env_file_encoding = 'utf-8'
        env_nested_delimiter = '__'


config = Config()
