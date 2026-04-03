"""
config.py — Central configuration for the chatbot API.
All values come from environment variables (never hardcoded).
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Database ──────────────────────────────────────────────────────────
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://chatbot_user:chatbot_pass@localhost:5432/chatbot_db"
    )
    DB_POOL_SIZE: int       = int(os.getenv("DB_POOL_SIZE", "5"))
    DB_MAX_OVERFLOW: int    = int(os.getenv("DB_MAX_OVERFLOW", "10"))
    DB_POOL_TIMEOUT: int    = int(os.getenv("DB_POOL_TIMEOUT", "30"))
    DB_POOL_RECYCLE: int    = int(os.getenv("DB_POOL_RECYCLE", "1800"))

    # ── Ollama ────────────────────────────────────────────────────────────
    OLLAMA_BASE_URL: str    = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str       = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    OLLAMA_TEMPERATURE: float = float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))
    OLLAMA_TIMEOUT: int     = int(os.getenv("OLLAMA_TIMEOUT", "120"))

    # ── Context window ────────────────────────────────────────────────────
    MAX_HISTORY_MESSAGES: int = int(os.getenv("MAX_HISTORY_MESSAGES", "10"))

    # ── JWT Auth ──────────────────────────────────────────────────────────
    SECRET_KEY: str         = os.getenv("SECRET_KEY", "change-this-in-production")
    ALGORITHM: str          = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    # ── API ───────────────────────────────────────────────────────────────
    API_HOST: str           = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int           = int(os.getenv("API_PORT", "8000"))
    API_ENV: str            = os.getenv("API_ENV", "development")
    LOG_LEVEL: str          = os.getenv("LOG_LEVEL", "INFO")

    # ── Rate limiting ─────────────────────────────────────────────────────
    RATE_LIMIT_CHAT: str    = os.getenv("RATE_LIMIT_CHAT", "20/minute")
    RATE_LIMIT_USERS: str   = os.getenv("RATE_LIMIT_USERS", "10/minute")

    @property
    def is_production(self) -> bool:
        return self.API_ENV == "production"


config = Config()
