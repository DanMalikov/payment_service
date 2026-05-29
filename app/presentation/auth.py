from hmac import compare_digest
from typing import Annotated

from fastapi import Header, HTTPException, status

from app.config import settings


async def verify_api_key(
    x_api_key: Annotated[str, Header(alias="X-API-Key")],
) -> None:
    """Забирает заголовок X-API-Key с валидирует с конфигом"""
    if not compare_digest(x_api_key, settings.api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
