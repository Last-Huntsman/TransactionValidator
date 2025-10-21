from abc import ABC, abstractmethod
from typing import Dict

from app.models.models import Transaction, TransactionPrediction


class MessageBrokerInterface(ABC):
    """Абстрактный интерфейс для брокера сообщений"""
    
    @abstractmethod
    async def start(self) -> None:
        """Start the message broker connection."""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """Stop the message broker connection."""
        pass
    
    @abstractmethod
    async def send_message(self, topic: str, message: Dict) -> None:
        """Send message to a topic."""
        pass


class MLModelInterface(ABC):
    """Абстрактный интерфейс для ML модели"""
    
    @abstractmethod
    async def predict(self, transaction: Transaction) -> TransactionPrediction:
        """Predict fraud probability for a transaction."""
        pass
    
    @abstractmethod
    def get_model_version(self) -> str:
        """Get current model version."""
        pass