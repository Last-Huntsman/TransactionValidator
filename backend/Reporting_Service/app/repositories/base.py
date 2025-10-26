from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any

class TransactionRepository(ABC):
    """Абстрактный репозиторий для получения данных о транзакциях."""
    
    @abstractmethod
    async def get_fraudulent_transactions(self, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
        """Получает список мошеннических транзакций за период."""
        pass