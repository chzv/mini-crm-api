# app/main.py
from __future__ import annotations

from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRouter

from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # --- CORS ---
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )

    # --- Роутеры ---
    # Пытаемся подключить «боевой» реестр роутеров.
    # Если его нет (проект ещё не собран) — ставим безопасную заглушку,
    # чтобы приложение было полностью рабочим.
    api_router: APIRouter
    try:
        from app.api.router import api_router as real_router  # type: ignore
        api_router = real_router
    except Exception as exc:
        import traceback, sys
        print("[router import failed]", file=sys.stderr)
        traceback.print_exc()
        api_router = APIRouter()

        @api_router.get("/_bootstrap-ok", tags=["bootstrap"])
        def bootstrap_ok() -> Dict[str, str]:
            """
            Служебная проверка, что приложение поднялось даже без боевых роутов.
            Удалите после подключения app.api.router.
            """
            return {"status": "ok", "message": "fallback-router active"}

    app.include_router(api_router, prefix=settings.API_PREFIX)

    # --- Базовые служебные эндпоинты ---
    @app.get("/", tags=["meta"])
    def root() -> Dict[str, Any]:
        """
        Короткая мета-информация и подсказка по API.
        """
        return {
            "app": settings.APP_NAME,
            "env": settings.ENV,
            "api": settings.API_PREFIX,
            "docs": "/docs",
            "health": "/health",
        }

    @app.get("/health", tags=["meta"])
    def health() -> Dict[str, str]:
        return {"status": "ok"}

    # --- Обработчики ошибок ---
    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
        payload = {
            "error": {
                "type": "http_error",
                "status_code": exc.status_code,
                "detail": exc.detail,
            }
        }
        return JSONResponse(status_code=exc.status_code, content=payload)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        payload = {
            "error": {
                "type": "validation_error",
                "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY,
                "detail": exc.errors(),
            }
        }
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=payload
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        # В production можно скрывать детали, логировать трассировки и т.д.
        settings = get_settings()
        detail: str | Dict[str, str] = (
            {"message": str(exc)} if settings.DEBUG else "Internal Server Error"
        )
        payload = {
            "error": {
                "type": "internal_error",
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "detail": detail,
            }
        }
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=payload
        )

    return app


# Экспорт приложения для uvicorn: `uvicorn app.main:app --reload`
app = create_app()

# Опциональный локальный запуск: `python -m app.main`
if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
