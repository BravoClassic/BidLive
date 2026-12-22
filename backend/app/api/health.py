"""Application health API"""

from fastapi import APIRouter

api = APIRouter(prefix="/api")


@api.get("/health", status_code=200)
async def health():
    """Application health API"""
    return {"status": "ok"}
