from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Конфиг сервиса payment"""

    postgres_database_name: str
    postgres_host: str
    postgres_port: int
    postgres_username: str
    postgres_password: str

    api_key: str

    rabbitmq_url: str
    webhook_timeout_seconds: float
    webhook_max_attempts: int
    consumer_max_attempts: int

    outbox_batch_size: int
    outbox_poll_interval_seconds: float

    @property
    def get_db_string(self) -> str:
        return (
            "postgresql+asyncpg://"
            f"{self.postgres_username}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}"
            f"/{self.postgres_database_name}"
        )

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
