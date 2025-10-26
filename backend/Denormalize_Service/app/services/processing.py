import json
import logging
from typing import List, Dict
from pydantic import ValidationError

from app.core.config import settings
from app.models.models import (
    TransactionBase, EnrichedTransaction, NormalizedProcessingResult,
    RulesEngineResult, MLServiceResult
)
from app.services.state_manager import state_manager
from app.crud.transaction import save_transactions_bulk

logger = logging.getLogger(__name__)
transaction_buffer: List[EnrichedTransaction] = []

def normalize_result(result_data: dict) -> NormalizedProcessingResult:
    """Парсит разные форматы сообщений и приводит их к единому внутреннему формату."""
    if "nameService" in result_data and result_data["nameService"] == "Rules_Engine":
        parsed = RulesEngineResult(**result_data)
        return NormalizedProcessingResult(
            transaction_id=parsed.transaction_id,
            is_fraud=not parsed.success,  # Инвертируем логику
            source=parsed.name_service,
            details={"description": parsed.description}
        )
    
    if "model_version" in result_data or ("source" in result_data and result_data["source"] == "ml_service"):
        parsed = MLServiceResult(**result_data)
        return NormalizedProcessingResult(
            transaction_id=parsed.transaction_id,
            is_fraud=parsed.predicted_fraud,
            source=parsed.source,
            details={
                "model_version": parsed.model_version,
                "fraud_probability": parsed.fraud_probability
            }
        )
    raise ValueError("Неизвестный формат сообщения в топике результатов")

async def process_incoming_transaction(transaction_data: dict):
    """Обрабатывает новую транзакцию из `transactions-input`."""
    try:
        transaction = TransactionBase(**transaction_data)
        await state_manager.initialize_transaction(transaction)
        logger.info(f"Транзакция {transaction.transaction_id} инициализирована.")
    except (ValidationError, Exception) as e:
        log_data = json.dumps(transaction_data, indent=2, default=str)
        logger.error(f"Ошибка при инициализации транзакции: {e}. Данные: {log_data}")

async def process_analysis_result(result_data: dict):
    """Обрабатывает результат анализа из `transactions-output`."""
    try:
        normalized_result = normalize_result(result_data)
        full_data = await state_manager.add_result(normalized_result)
        if full_data:
            await finalize_transaction(full_data)
    except (ValidationError, ValueError) as e:
        log_data = json.dumps(result_data, indent=2, default=str)
        logger.warning(f"Не удалось обработать сообщение: {e}. Данные: {log_data}")
    except Exception as e:
        log_data = json.dumps(result_data, indent=2, default=str)
        logger.error(f"Непредвиденная ошибка при обработке результата: {e}. Данные: {log_data}")

async def finalize_transaction(full_data: Dict[str, str]):
    """Формирует итоговый документ и добавляет его в буфер для записи."""
    try:
        base_data = json.loads(full_data['base'])
        rules_result_data = json.loads(full_data['rules_result'])
        ml_result_data = json.loads(full_data['ml_result'])
        
        is_fraud = rules_result_data.get('is_fraud', False) or ml_result_data.get('is_fraud', False)

        enriched_transaction = EnrichedTransaction(
            **base_data,
            is_fraud=is_fraud,
            rules_engine_result=rules_result_data['details'],
            ml_service_result=ml_result_data['details']
        )
        
        transaction_buffer.append(enriched_transaction)
        logger.info(f"Транзакция {enriched_transaction.transaction_id} финализирована и добавлена в буфер.")

        if len(transaction_buffer) >= settings.ELASTICSEARCH_BULK_SIZE:
            await flush_buffer_to_es()
    except Exception as e:
        log_data = json.dumps(full_data, indent=2, default=str)
        logger.error(f"Ошибка при финализации транзакции: {e}. Данные: {log_data}")


async def flush_buffer_to_es():
    """Сбрасывает буфер в Elasticsearch, если он не пуст."""
    if transaction_buffer:
        to_flush = list(transaction_buffer)
        transaction_buffer.clear()
        await save_transactions_bulk(to_flush)