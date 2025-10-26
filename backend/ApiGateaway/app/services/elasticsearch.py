from .base_client import BaseMicroserviceClient

class ElasticsearchClient(BaseMicroserviceClient):
    """Клиент для выполнения запросов к Elasticsearch."""
    async def get_recent_fraud_transactions(self, limit: int = 10):
        query = {
            "size": limit,
            "query": {"match": {"is_fraud": True}},
            "sort": [{"timestamp": {"order": "desc"}}]
        }
        path = "/processed_transactions/_search"
        response = await self._post(path, json=query)
        return [hit['_source'] for hit in response['hits']['hits']]