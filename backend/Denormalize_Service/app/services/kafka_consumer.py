import json
import logging
import asyncio
from aiokafka import AIOKafkaConsumer

from app.core.config import settings
from app.services.processing import process_incoming_transaction, process_analysis_result

logger = logging.getLogger(__name__)

async def consume_messages():
    consumer = AIOKafkaConsumer(
        settings.KAFKA_INITIAL_TRANSACTION_TOPIC,
        settings.KAFKA_RESULTS_TOPIC,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id=settings.KAFKA_CONSUMER_GROUP_ID,
        auto_offset_reset=settings.KAFKA_AUTO_OFFSET_RESET,
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    await consumer.start()
    logger.info("Kafka consumer запущен. Слушает топики: %s, %s", 
                settings.KAFKA_INITIAL_TRANSACTION_TOPIC, 
                settings.KAFKA_RESULTS_TOPIC)
    try:
        async for msg in consumer:
            logger.debug(f"Получено сообщение из топика {msg.topic}")
            try:
                if msg.topic == settings.KAFKA_INITIAL_TRANSACTION_TOPIC:
                    await process_incoming_transaction(msg.value)
                elif msg.topic == settings.KAFKA_RESULTS_TOPIC:
                    await process_analysis_result(msg.value)
            except Exception as e:
                logger.error(f"Критическая ошибка в цикле обработки сообщения: {e}")
    finally:
        await consumer.stop()