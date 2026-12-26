
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SpecPilot AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    GEMINI_API_KEY: SecretStr | None = None
    DATABASE_URL: SecretStr | None = None
    JWT_SECRET_KEY: SecretStr | None = None

    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    VECTOR_STORE_BACKEND: str = "chroma"
    EMBEDDING_BACKEND: str = "local"
    EMBEDDING_DIMENSIONS: int = 384

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
