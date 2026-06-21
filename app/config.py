from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://sr_user:sr_pass@localhost:5432/spaced_repetition"
    telegram_bot_token: str = ""
    telegram_proxy: str = ""
    cloud_ru_api_key: str = ""
    cloud_ru_base_url: str = "https://foundation-models.api.cloud.ru/v1"
    cloud_ru_model: str = "openai/gpt-oss-120b"
    tz: str = "Europe/Moscow"
    review_cron_hour: int = 9
    review_cron_minute: int = 0


settings = Settings()
