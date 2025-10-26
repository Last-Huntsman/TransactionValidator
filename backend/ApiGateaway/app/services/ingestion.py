from fastapi import status, HTTPException
import httpx

from .base_client import BaseMicroserviceClient
from app.models.models import Transaction

class IngestionServiceClient(BaseMicroserviceClient):
    """Клиент для взаимодействия с Ingestion Service"""
    
    async def submit_transaction(self, transaction: Transaction) -> dict:
        """
        Отправляет транзакцию на полный цикл обработки в ingestion-service.
        """
        path = "/api/ingestion-service"
        
        try:
            response = await self.client.post(
                f"{self.base_url}{path}",
                json=transaction.model_dump(mode='json'),
                timeout=10.0
            )
            response.raise_for_status()
            
            return {"message": response.text}
            
        except httpx.HTTPStatusError as e:
            detail = e.response.text or "Unknown error from Ingestion Service"
            raise HTTPException(status_code=e.response.status_code, detail=detail)
        except httpx.RequestError:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Ingestion Service is unavailable.")