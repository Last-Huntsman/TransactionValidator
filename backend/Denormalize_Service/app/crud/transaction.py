import logging
from typing import List
from elasticsearch import AsyncElasticsearch
from elasticsearch.helpers import async_bulk

from app.core.config import settings
from app.models.models import EnrichedTransaction

logger = logging.getLogger(__name__)

es_client = AsyncElasticsearch(
    hosts=[{"host": settings.ELASTICSEARCH_HOST, "port": settings.ELASTICSEARCH_PORT, "scheme": "http"}]
)

async def save_transactions_bulk(transactions: List[EnrichedTransaction]):
    """Сохраняет пачку транзакций в Elasticsearch."""
    actions = [
        {
            "_index": "processed_transactions",
            "_id": tx.transaction_id,
            "_source": tx.model_dump(mode='json')
        }
        for tx in transactions
    ]
    if not actions:
        return
        
    try:
        success, failed = await async_bulk(es_client, actions, raise_on_error=False)
        logger.info(f"ES Bulk: Успешно={success}, Ошибки={len(failed)}")
        if failed:
            logger.error(f"ES Bulk ошибки: {failed}")
    except Exception as e:
        logger.error(f"Ошибка при пакетной записи в Elasticsearch: {e}")