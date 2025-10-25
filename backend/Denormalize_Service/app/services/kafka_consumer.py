import json
import logging
import asyncio
from aiokafka import AIOKafkaConsumer

from app.core.config import settings
from app.services.processing import process_incoming_transaction, process_analysis_result

logger = logging.getLogger(__name__)

async def consume_messages():
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TRANSACTION_TOPIC,  # теперь слушаем только один топик
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id=settings.KAFKA_CONSUMER_GROUP_ID,
        auto_offset_reset=settings.KAFKA_AUTO_OFFSET_RESET,
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )

    await consumer.start()
    logger.info("Kafka consumer запущен. Слушает топик: %s", settings.KAFKA_TRANSACTION_TOPIC)

    try:
        async for msg in consumer:
            logger.debug(f"Получено сообщение из топика {msg.topic}: {msg.value}")
            try:
                message = msg.value

                # Проверяем наличие поля nameService
                if "nameService" in message and message["nameService"]:
                    logger.debug("Обнаружено поле nameService — вызываем process_analysis_result()")
                    await process_analysis_result(message)
                else:
                    logger.debug("Поле nameService отсутствует — вызываем process_incoming_transaction()")
                    await process_incoming_transaction(message)

            except Exception as e:
                logger.error(f"Критическая ошибка при обработке сообщения: {e}", exc_info=True)

    finally:
        await consumer.stop()
