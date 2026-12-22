"""Modules providing the ASGI web server"""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI

from .api import health
from .core import config

app = FastAPI()

app.include_router(health.api)


@lru_cache
def get_settings():
    """Callable Settings class"""
    return config.Settings()


@app.get("/")
async def root(settings: Annotated[config.Settings, Depends(get_settings)]):
    """Main app entry point"""
    return {
        "message": "main application",
        "app_name": settings.app_name,
        "app_version": settings.app_version,
    }
