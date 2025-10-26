from .base_client import BaseMicroserviceClient
from app.models.models import Transaction, RulesEngineResponse

class RulesEngineServiceClient(BaseMicroserviceClient):
    """Клиент для взаимодействия с Rules Engine Service (Java)."""
    
    async def evaluate_transaction(self, transaction: Transaction) -> RulesEngineResponse:
        """Отправляет транзакцию на проверку по правилам."""
        path = "/api/rules-engine-service/evaluate"
        
        response_data = await self._post(path, json=transaction.model_dump(mode='json'))
        
        return RulesEngineResponse(**response_data)