# app/core/config.py
from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from typing import List


def _maybe_load_dotenv() -> None:
    """
    Поддержка .env без жёсткой зависимости.
    Если python-dotenv не установлен — тихо продолжаем.
    """
    try:
        from dotenv import load_dotenv  # type: ignore
    except Exception:
        return
    load_dotenv(override=False)


def _parse_csv(value: str | None, default: List[str]) -> List[str]:
    """
    Превращает строку вида "a,b,c" в ["a","b","c"] с триммингом.
    Пустые элементы отбрасываются. Пустая строка -> default.
    """
    if value is None:
        return default
    parts = [p.strip() for p in value.split(",")]
    cleaned = [p for p in parts if p]
    return cleaned or default


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """
    Централизованный конфиг приложения.
    Значения читаются из переменных окружения и .env (если есть).
    """

    # Общее
    APP_NAME: str = field(default_factory=lambda: os.getenv("APP_NAME", "mini-crm-api"))
    ENV: str = field(default_factory=lambda: os.getenv("ENV", "development"))
    DEBUG: bool = field(default_factory=lambda: _parse_bool(os.getenv("DEBUG"), True))
    LOG_LEVEL: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))

    # API
    API_PREFIX: str = field(default_factory=lambda: os.getenv("API_PREFIX", "/api/v1"))

    # БД
    DATABASE_URL: str = field(
        default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./app.db")
    )

    # CORS
    CORS_ORIGINS: List[str] = field(
        default_factory=lambda: _parse_csv(os.getenv("CORS_ORIGINS"), ["*"])
    )
    CORS_ALLOW_CREDENTIALS: bool = field(
        default_factory=lambda: _parse_bool(os.getenv("CORS_ALLOW_CREDENTIALS"), True)
    )
    CORS_ALLOW_METHODS: List[str] = field(
        default_factory=lambda: _parse_csv(os.getenv("CORS_ALLOW_METHODS"), ["*"])
    )
    CORS_ALLOW_HEADERS: List[str] = field(
        default_factory=lambda: _parse_csv(os.getenv("CORS_ALLOW_HEADERS"), ["*"])
    )

    # HTTP-сервер (необязательные, удобно для локального запуска)
    HOST: str = field(default_factory=lambda: os.getenv("HOST", "0.0.0.0"))
    PORT: int = field(default_factory=lambda: int(os.getenv("PORT", "8000")))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Возвращает синглтон настроек. Первый вызов попытается подгрузить .env.
    """
    _maybe_load_dotenv()
    return Settings()


__all__ = ["Settings", "get_settings"]
