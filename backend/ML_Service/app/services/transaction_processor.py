import asyncio
from typing import List
import structlog
from pydantic import ValidationError

from app.models.models import Transaction, ProcessedTransaction
from app.interfaces.interfaces import MLModelInterface
from app.services.kafka_service import KafkaProducerService
from app.metrics.metrics import metrics

logger = structlog.get_logger()


class TransactionProcessor:
    """
    Оркестратор для работы ML-модели с Kafkой
    """
    
    def __init__(
        self,
        ml_model: MLModelInterface,
        kafka_producer: KafkaProducerService
    ):
        """
        Initialize processor
        
        Args:
            ml_model: ML model interface for predictions
            kafka_producer: Kafka producer for sending results
        """
        self.ml_model = ml_model
        self.kafka_producer = kafka_producer

    async def process_batch(self, batch_data: List[dict]):
        """Обрабатывает целую транзакций"""
        valid_transactions: List[Transaction] = []
        
        for data in batch_data:
            try:
                valid_transactions.append(Transaction(**data))
            except ValidationError as e:
                logger.error("unexpected_validation_error", 
                             transaction_id=data.get('transaction_id', 'unknown'), 
                             error=str(e))
                metrics.increment_transactions_failed()
        
        if not valid_transactions:
            return
            
        metrics.transactions_received.inc(len(valid_transactions))

        try:
            predictions = await self.ml_model.predict_batch(valid_transactions)
        except Exception as e:
            logger.error("batch_prediction_error", error=str(e), count=len(valid_transactions))
            metrics.transactions_failed.inc(len(valid_transactions))
            return

        tasks = []
        transactions_map = {t.transaction_id: t for t in valid_transactions}
        
        for pred in predictions:
            original_transaction = transactions_map.get(pred.transaction_id)
            if not original_transaction:
                continue

            processed = ProcessedTransaction(
                **original_transaction.model_dump(),
                fraud_probability=pred.fraud_probability,
                predicted_fraud=pred.predicted_fraud,
                model_version=pred.model_version,
            )
            
            tasks.append(self.kafka_producer.send_processed_transaction(processed))
            
            metrics.increment_transactions_processed()
            if pred.predicted_fraud:
                metrics.increment_fraud_detected()

        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successful_sends = 0
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed_transaction_id = predictions[i].transaction_id
                logger.error("failed_to_send_processed_transaction",
                             transaction_id=failed_transaction_id,
                             error=str(result))
            else:
                successful_sends += 1

        logger.info("batch_processed", 
                    total=len(tasks), 
                    successful_sends=successful_sends)
    