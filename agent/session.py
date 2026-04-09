import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

TTL_SECONDS = 60 * 60 * 24  # 24 hours
MAX_TURNS   = 20             # sliding window — prevents unbounded context


class SessionManager:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self._url = redis_url
        self._client = None
        self._memory: dict[str, str] = {}   # in-memory fallback

    async def connect(self):
        try:
            import redis.asyncio as redis
            self._client = await redis.from_url(self._url, decode_responses=True)
            await self._client.ping()
            logger.info("Session manager connected to Redis.")
        except Exception:
            logger.warning("Redis unavailable — using in-memory session store.")
            self._client = None

    async def disconnect(self):
        if self._client:
            await self._client.aclose()

    async def load(self, session_id: str) -> list[dict[str, Any]]:
        raw = await self._get(f"session:{session_id}")
        return json.loads(raw) if raw else []

    async def save(self, session_id: str, history: list) -> None:
        trimmed = history[-(MAX_TURNS * 2):]
        await self._set(
            f"session:{session_id}",
            json.dumps(trimmed, default=str),
        )

    async def clear(self, session_id: str) -> None:
        await self._delete(f"session:{session_id}")

    # ------------------------------------------------------------------
    # Internal — route to Redis or in-memory fallback
    # ------------------------------------------------------------------

    async def _get(self, key: str) -> str | None:
        if self._client:
            return await self._client.get(key)
        return self._memory.get(key)

    async def _set(self, key: str, value: str) -> None:
        if self._client:
            await self._client.set(key, value, ex=TTL_SECONDS)
        else:
            self._memory[key] = value

    async def _delete(self, key: str) -> None:
        if self._client:
            await self._client.delete(key)
        else:
            self._memory.pop(key, None)
