import redis.asyncio as redis
from typing import Optional, Dict

from app.core.config import settings
from app.models.models import TransactionBase, NormalizedProcessingResult, SourceService

class StateManager:
    def __init__(self):
        self.redis_pool = redis.ConnectionPool.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0",
            decode_responses=True
        )

    def get_redis_connection(self):
        return redis.Redis(connection_pool=self.redis_pool)

    async def initialize_transaction(self, transaction: TransactionBase):
        """Сохраняет исходную транзакцию в Redis и устанавливает TTL."""
        key = f"txn:{transaction.transaction_id}"
        async with self.get_redis_connection() as r:
            await r.hset(key, "base", transaction.model_dump_json())
            await r.expire(key, settings.TRANSACTION_TIMEOUT_SECONDS)

    async def add_result(self, result: NormalizedProcessingResult) -> Optional[Dict[str, str]]:
        """Добавляет результат от сервиса и возвращает полную транзакцию, если все части собраны."""
        key = f"txn:{result.transaction_id}"
        field = "rules_result" if result.source == SourceService.RULES else "ml_result"
        
        async with self.get_redis_connection() as r:
            if not await r.exists(key):
                return None

            await r.hset(key, field, result.model_dump_json())
            
            all_data = await r.hgetall(key)
            
            if "base" in all_data and "rules_result" in all_data and "ml_result" in all_data:
                await r.delete(key)
                return all_data
        
        return None

state_manager = StateManager()