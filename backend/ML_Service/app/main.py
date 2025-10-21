import asyncio
from contextlib import asynccontextmanager
import structlog
from fastapi import FastAPI

from app.config.settings import settings
from app.config.logger import setup_logging
from app.services.ml_service import FraudDetectionModel
from app.services.kafka_service import KafkaConsumerService, KafkaProducerService
from app.services.transaction_processor import TransactionProcessor
from app.metrics.metrics import metrics
from app.api.v1 import routes as api_v1_routes

setup_logging()
logger = structlog.get_logger()


async def consume_transactions(consumer_service: KafkaConsumerService, processor: TransactionProcessor):
    consumer = consumer_service.get_consumer()
    logger.info("starting_transaction_consumer_in_batch_mode")
    
    while True:
        try:
            result = await consumer.getmany(timeout_ms=1000, max_records=100)
            
            if not result:
                continue

            for tp, messages in result.items():
                if not messages:
                    continue
                
                # logger.info("processing_batch", topic=tp.topic, count=len(messages))
                
                # tasks = [
                #     processor.process_transaction(msg.value) for msg in messages
                # ]
                
                # await asyncio.gather(*tasks, return_exceptions=True)
                transaction_data_list = [msg.value for msg in messages]
                await processor.process_batch(transaction_data_list)
                await consumer.commit()
                
        except asyncio.CancelledError:
            logger.info("consumer_task_cancelled")
            break
        except Exception as e:
            logger.error("consumer_fatal_error", error=str(e))
            await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle (startup and shutdown)."""
    logger.info("application_starting", service=settings.service_name)
    
    kafka_producer = None
    kafka_consumer = None
    consumer_task = None
    
    try:
        ml_model = FraudDetectionModel(model_path=settings.model_path)
        metrics.set_model_version(ml_model.get_model_version())
        
        kafka_producer = KafkaProducerService()
        await kafka_producer.start()
        
        kafka_consumer = KafkaConsumerService()
        await kafka_consumer.start()
        
        transaction_processor = TransactionProcessor(
            ml_model=ml_model,
            kafka_producer=kafka_producer
        )
        
        app.state.ml_model = ml_model
        
        consumer_task = asyncio.create_task(
            consume_transactions(kafka_consumer, transaction_processor)
        )
        
        logger.info("application_started", service=settings.service_name)
        
        yield

    finally:
        logger.info("application_shutting_down")
        if consumer_task:
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass
        
        if kafka_consumer:
            await kafka_consumer.stop()
        if kafka_producer:
            await kafka_producer.stop()
        logger.info("application_stopped")


app = FastAPI(
    title="Fraud Detection Service",
    description="Microservice for detecting fraudulent transactions using ML",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(api_v1_routes.router)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        log_config=None
    )