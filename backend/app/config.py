from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+psycopg://stock:stock_dev_password@db:5432/stock_db"
    secret_key: str = "change_me_in_production"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    app_timezone: str = "Africa/Casablanca"
    app_currency: str = "MAD"
    app_locale: str = "fr-MA"

    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_max_tokens: int = 1024


settings = Settings()
