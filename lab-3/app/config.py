"""
Конфігурація додатку
Використовує pydantic-settings для завантаження налаштувань з .env файлу
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Налаштування додатку"""
    database_url: str

    class Config:
        env_file = ".env"
        case_sensitive = False


# Глобальний екземпляр налаштувань
settings = Settings()
