

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DbConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix='DATABASE_',
        env_file='.env',
        env_file_encoding='utf-8',
        extra="ignore",
        case_sensitive=False
    )
    
    url: str = Field(..., description = 'Строка подключения к БД')
    
db_config = DbConfig()
    
