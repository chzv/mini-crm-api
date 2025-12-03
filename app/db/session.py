# app/db/session.py
from __future__ import annotations

from typing import AsyncGenerator, Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


def _make_async_url(url_str: str) -> str:
    """
    Строит async-URL на базе sync-URL:
    - sqlite  -> sqlite+aiosqlite
    - postgres -> postgresql+asyncpg
    - mysql   -> mysql+aiomysql
    Иначе — возвращает как есть (провайдер сам разберётся или будет sync).
    """
    url = make_url(url_str)
    backend = url.get_backend_name()

    if backend == "sqlite":
        return url.set(drivername="sqlite+aiosqlite").render_as_string(hide_password=False)
    if backend in ("postgresql", "postgres"):
        return url.set(drivername="postgresql+asyncpg").render_as_string(hide_password=False)
    if backend == "mysql":
        return url.set(drivername="mysql+aiomysql").render_as_string(hide_password=False)

    # Фолбэк — оставляем исходный (может быть уже async-драйвер)
    return url_str


def _sqlite_connect_args(url_str: str) -> dict:
    """
    Для *sync* SQLite нужен check_same_thread=False.
    Для async-варианта это не применяется.
    """
    try:
        url = make_url(url_str)
        if url.get_backend_name() == "sqlite" and "+aiosqlite" not in url.drivername:
            return {"check_same_thread": False}
    except Exception:
        pass
    return {}


# --- Конфигурация из окружения ---
_settings = get_settings()
_SYNC_DATABASE_URL: str = _settings.DATABASE_URL
_ASYNC_DATABASE_URL: str = _make_async_url(_SYNC_DATABASE_URL)

# --- Sync engine & sessionmaker ---
engine = create_engine(
    _SYNC_DATABASE_URL,
    pool_pre_ping=True,
    connect_args=_sqlite_connect_args(_SYNC_DATABASE_URL),
)
SessionLocal: sessionmaker[Session] = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
)

# --- Async engine & sessionmaker ---
async_engine = create_async_engine(
    _ASYNC_DATABASE_URL,
    pool_pre_ping=True,
)
AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=async_engine, autoflush=False, autocommit=False, expire_on_commit=False, class_=AsyncSession
)


# --- Зависимости для FastAPI ---

def get_db() -> Generator[Session, None, None]:
    """
    Sync-зависимость: выдаёт Session и корректно её закрывает.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Async-зависимость: выдаёт AsyncSession и корректно её закрывает.
    """
    async with AsyncSessionLocal() as session:
        yield session


__all__ = [
    "engine",
    "async_engine",
    "SessionLocal",
    "AsyncSessionLocal",
    "get_db",
    "get_async_db",
]
