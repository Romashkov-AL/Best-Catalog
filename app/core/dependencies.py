from __future__ import annotations

import secrets

import bcrypt
from fastapi import Header, HTTPException, status

from app.core.config import get_settings


settings = get_settings()


class APIKeyManager:
    """Менеджер API ключей с хешированием."""

    MIN_KEY_LEN = 16

    def __init__(self):
        self.api_keys = {
            self.hash_key(settings.API_KEY): {
                "client": "default",
                "scopes": ["read", "write"],
            }
        }

    @staticmethod
    def hash_key(key: str) -> str:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(key.encode(), salt)
        return hashed.decode()

    @staticmethod
    def verify_key(key: str, hashed_key: str) -> bool:
        try:
            return bcrypt.checkpw(key.encode(), hashed_key.encode())
        except Exception:
            return False

    @staticmethod
    def validate_api_key_format(api_key: str) -> bool:
        return len(api_key) >= APIKeyManager.MIN_KEY_LEN

    def validate_api_key(self, api_key: str) -> bool:
        for hashed_key in self.api_keys:
            if self.verify_key(api_key, hashed_key):
                return True
        return False


api_key_manager = APIKeyManager()


async def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key")):
    """Зависимость для проверки API-ключа."""
    if not api_key_manager.validate_api_key_format(x_api_key):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API Key is too short",
        )

    if not api_key_manager.validate_api_key(x_api_key):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key",
        )

    return x_api_key
