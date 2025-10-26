import asyncio
from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging

# 1. Изменяем импорт: импортируем КЛАСС, а не функцию
from app.services.kafka_consumer import KafkaConsumerService
from app.services.processing import flush_buffer_to_es
from app.core.config import settings

logging.basicConfig(level=settings.LOG_LEVEL.upper(), format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def periodic_flush():
    """Периодически запускает сброс буфера в Elasticsearch."""
    while True:
        await asyncio.sleep(settings.ELASTICSEARCH_FLUSH_INTERVAL)
        await flush_buffer_to_es()

@asynccontextmanager
async def lifespan(app: FastAPI):
    consumer_service = KafkaConsumerService()
    
    kafka_task = asyncio.create_task(consumer_service.consume())
    
    flush_task = asyncio.create_task(periodic_flush())
    yield
    await flush_buffer_to_es()
    kafka_task.cancel()
    flush_task.cancel()

app = FastAPI(
    title="Fraud Detection Aggregator Service",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", tags=["Monitoring"])
def health_check():
    """Проверка работоспособности сервиса."""
    return {"status": "ok"}