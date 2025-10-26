from datetime import datetime
from typing import List, Dict, Any
from elasticsearch import AsyncElasticsearch

from app.config.settings import settings
from .base import TransactionRepository

class ElasticsearchTransactionRepository(TransactionRepository):
    """Реализация репозитория транзакций для Elasticsearch."""

    def __init__(self, client: AsyncElasticsearch):
        self._client = client

    async def get_fraudulent_transactions(self, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
        query = {
            "bool": {
                "must": [{"match": {"is_fraud": True}}],
                "filter": [{
                    "range": {
                        "timestamp": {
                            "gte": start_time.isoformat(),
                            "lt": end_time.isoformat()
                        }
                    }
                }]
            }
        }
        
        response = await self._client.search(
            index=settings.ELASTICSEARCH_INDEX,
            query=query,
            size=1000
        )
        
        return [hit['_source'] for hit in response['hits']['hits']]