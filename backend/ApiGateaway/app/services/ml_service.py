from .base_client import BaseMicroserviceClient
from app.models.models import Transaction, TransactionPrediction


class MLServiceClient(BaseMicroserviceClient):
    """Клиент для взаимодействия с ML Service."""
    async def analyze_transaction(self, transaction: Transaction) -> TransactionPrediction:
        """Отправляет транзакцию на анализ и возвращает результат."""
        
        path = "/predict" 
        
        response_data = await self._post(path, json=transaction.model_dump(mode='json'))
        
        return TransactionPrediction(**response_data)