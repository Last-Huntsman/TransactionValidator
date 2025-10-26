import json
import logging
from typing import Dict, Any

from aiokafka import AIOKafkaConsumer

from app.core.config import settings
from app.services.processing import process_incoming_transaction, process_analysis_result

logger = logging.getLogger(__name__)


class KafkaConsumerService:
    """
    Класс-обертка для консьюмера Kafka.
    Управляет жизненным циклом консьюмера и обрабатывает входящие сообщения.
    """

    def __init__(self):
        """Инициализирует консьюмер с настройками из конфигурации."""
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_TRANSACTION_TOPIC,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id=settings.KAFKA_CONSUMER_GROUP_ID,
            auto_offset_reset=settings.KAFKA_AUTO_OFFSET_RESET,
            value_deserializer=self._deserialize_message,
        )

    @staticmethod
    def _deserialize_message(msg_bytes: bytes) -> Dict[str, Any]:
        """Безопасно десериализует JSON из байтовой строки."""
        try:
            return json.loads(msg_bytes.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            logger.error(f"Ошибка десериализации сообщения: {e}", extra={"raw_message": msg_bytes})
            return {}

    async def _dispatch_message(self, message: Dict[str, Any]):
        """
        Определяет тип сообщения и вызывает соответствующий обработчик.
        """
        transaction_id = message.get("transaction_id") or message.get("id", "N/A")

        if "nameService" in message or "source" in message:
            logger.debug(f"Сообщение-результат (ID: {transaction_id})")
            await process_analysis_result(message)
        else:
            logger.debug(f"Входящая транзакция (ID: {transaction_id})")
            await process_incoming_transaction(message)


    async def consume(self):
        """Основной цикл прослушивания и обработки сообщений."""
        await self.consumer.start()
        logger.info("Kafka consumer запущен. Слушает топик: %s", settings.KAFKA_TRANSACTION_TOPIC)
        try:
            async for msg in self.consumer:
                message = msg.value
                if not message:
                    continue

                logger.debug(f"Получено сообщение из топика {msg.topic}: {message}")

                try:
                    await self._dispatch_message(message)
                except Exception as e:
                    transaction_id = message.get("transaction_id") or message.get("id", "N/A")
                    logger.error(
                        f"Не удалось обработать сообщение (ID: {transaction_id}). Ошибка: {type(e).__name__}: {e}",
                        exc_info=True
                    )

        finally:
            await self.consumer.stop()