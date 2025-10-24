import json
from typing import Optional
import structlog
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from tenacity import retry, stop_after_attempt, wait_exponential


from app.config.settings import settings
from app.models.models import TransactionPrediction
from app.interfaces.interfaces import MessageBrokerInterface

logger = structlog.get_logger()


class KafkaProducerService(MessageBrokerInterface):
    """Сервис для отправки в Kafkу обработанных транзакций"""
    
    def __init__(self):
        self.producer: Optional[AIOKafkaProducer] = None
        self.bootstrap_servers = settings.kafka_bootstrap_servers
    
    async def start(self) -> None:
        """Initialize and start Kafka producer."""
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                compression_type='gzip',
                acks='all'
            )
            await self.producer.start()
            logger.info("kafka_producer_started", servers=self.bootstrap_servers)
        except Exception as e:
            logger.error("kafka_producer_start_error", error=str(e))
            raise
    
    async def stop(self) -> None:
        """Stop Kafka producer."""
        if self.producer:
            await self.producer.stop()
            logger.info("kafka_producer_stopped")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    async def send_message(self, topic: str, message: dict) -> None:
        if not self.producer:
            raise RuntimeError("Producer is not started")
        
        try:
            await self.producer.send_and_wait(topic, value=message)
            logger.debug("message_sent", topic=topic, transaction_id=message.get('transaction_id'))
        except Exception as e:
            logger.error("message_send_error_attempt", topic=topic, error=str(e))
            raise
    
    async def send_processed_transaction(self, prediction: TransactionPrediction) -> None:
        """Send processed transaction to output topic."""
        message = prediction.model_dump(mode='json')
        logger.info("Json для отправки", message=message)
        await self.send_message(settings.kafka_output_topic, message)


class KafkaConsumerService:
    """Слушатель Kafkи lkz принятия транзакций"""
    
    def __init__(self):
        self.consumer: Optional[AIOKafkaConsumer] = None
        self.bootstrap_servers = settings.kafka_bootstrap_servers
        self.topic = settings.kafka_input_topic
        self.group_id = settings.kafka_consumer_group_id
    
    async def start(self) -> None:
        """Initialize and start Kafka consumer."""
        try:
            self.consumer = AIOKafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers,
                group_id=self.group_id,
                auto_offset_reset=settings.kafka_auto_offset_reset,
                enable_auto_commit=False,
                value_deserializer=lambda m: json.loads(m.decode('utf-8'))
            )
            await self.consumer.start()
            logger.info("kafka_consumer_started", 
                       topic=self.topic, 
                       group_id=self.group_id)
        except Exception as e:
            logger.error("kafka_consumer_start_error", error=str(e))
            raise
    
    async def stop(self) -> None:
        """Stop Kafka consumer."""
        if self.consumer:
            await self.consumer.stop()
            logger.info("kafka_consumer_stopped")
    
    def get_consumer(self) -> AIOKafkaConsumer:
        """Get consumer instance."""
        if not self.consumer:
            raise RuntimeError("Consumer is not started")
        return self.consumer