from app.services.elasticsearch import ElasticsearchClient

class DashboardUseCase:
    """Бизнес-логика для формирования данных дашборда."""
    def __init__(self, es_client: ElasticsearchClient):
        self._es_client = es_client

    async def get_dashboard_data(self):
        recent_fraud = await self._es_client.get_recent_fraud_transactions()
        
        total_fraud_amount = sum(tx.get('amount', 0) for tx in recent_fraud)
        
        return {
            "stats": {
                "recent_fraud_count": len(recent_fraud),
                "total_fraud_amount_recent": round(total_fraud_amount, 2)
            },
            "transactions": recent_fraud
        }