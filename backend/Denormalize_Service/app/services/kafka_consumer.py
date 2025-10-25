import json
import logging
import asyncio
from aiokafka import AIOKafkaConsumer

from app.core.config import settings
from app.services.processing import process_incoming_transaction, process_analysis_result

logger = logging.getLogger(__name__)

async def consume_messages():
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TRANSACTION_TOPIC,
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
            message = msg.value

            try:
                # Основное ветвление по наличию nameService
                if "nameService" in message and message["nameService"]:
                    logger.debug("Обнаружено поле nameService — пытаемся вызвать process_analysis_result()")
                    await process_analysis_result(message)
                else:
                    logger.debug("Поле nameService отсутствует — вызываем process_incoming_transaction()")
                    await process_incoming_transaction(message)

            except Exception as e:
                # Если произошла ошибка — пробуем альтернативный путь
                logger.warning(
                    f"Ошибка при основной обработке ({type(e).__name__}: {e}). "
                    f"Пробуем альтернативную обработку..."
                )
                try:
                    # Пробуем обратную логику
                    if "nameService" in message and message["nameService"]:
                        await process_incoming_transaction(message)
                    else:
                        await process_analysis_result(message)
                except Exception as e2:
                    # Если не получилось и fallback
                    logger.error(
                        f"Ошибка и при fallback-обработке ({type(e2).__name__}: {e2}). "
                        f"Сообщение будет пропущено."
                    )
                    continue  # пропускаем сообщение

    finally:
        await consumer.stop()
