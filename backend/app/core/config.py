"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the AnnSetu modular monolith."""

    DATABASE_URL: str = "postgresql+psycopg2://annsetu_user:annsetu_dev_password@localhost:5432/annsetu"
    REDIS_URL: str = "redis://localhost:6379/0"

    SECRET_KEY: str = "dev-insecure-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""

    FIREBASE_CREDENTIALS_PATH: str = "./firebase-credentials.json"
    OPENAI_API_KEY: str = ""

    AWS_ACCESS_KEY: str = ""
    AWS_SECRET_KEY: str = ""
    S3_BUCKET: str = ""

    SENTRY_DSN: str = ""
    ML_ARTIFACTS_DIR: str = "./ml_artifacts"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
