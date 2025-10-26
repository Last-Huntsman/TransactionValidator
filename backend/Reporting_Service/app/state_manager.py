from datetime import datetime, timezone
from typing import Optional
import redis.asyncio as redis

from app.config.settings import settings

class ReportStateManager:
    """Управляет состоянием времени последней ручной выгрузки отчета."""
    
    _REDIS_KEY = "last_manual_report_timestamp"

    def __init__(self):
        self._redis_pool = redis.ConnectionPool.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/1",
            decode_responses=True
        )

    def _get_redis_connection(self):
        return redis.Redis(connection_pool=self._redis_pool)

    async def get_last_manual_report_timestamp(self) -> Optional[datetime]:
        """Получает время последней выгрузки из Redis."""
        async with self._get_redis_connection() as r:
            timestamp_str = await r.get(self._REDIS_KEY)
        
        if timestamp_str:
            return datetime.fromisoformat(timestamp_str)
        return None

    async def update_last_manual_report_timestamp(self, timestamp: datetime):
        """Обновляет время последней выгрузки в Redis."""
        async with self._get_redis_connection() as r:
            # Сохраняем в ISO формате с указанием таймзоны UTC
            await r.set(self._REDIS_KEY, timestamp.isoformat())