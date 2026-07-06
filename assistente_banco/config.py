from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str
    openai_api_key: str
    openai_model: str
    max_rows: int
    db_connect_timeout: int


def _load_settings() -> Settings:
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://app_user:app_password@localhost:5432/ai_database_assistant",
        ),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        max_rows=int(os.getenv("MAX_ROWS", "500")),
        db_connect_timeout=int(os.getenv("DB_CONNECT_TIMEOUT", "3")),
    )


settings = _load_settings()
