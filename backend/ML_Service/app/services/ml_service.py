import asyncio
import pickle
from pathlib import Path
from typing import Any, List
import structlog
import numpy as np
import pandas as pd

from app.models.models import Transaction, TransactionPrediction
from app.interfaces.interfaces import MLModelInterface
from .analyzer import (
    cook_inference, 
    replace_nan, 
    categorial_conversion_stat, 
    mean, 
    std
)

logger = structlog.get_logger()

class FraudDetectionModel(MLModelInterface):
    """
    Сервис-обертка для ML модели.
    Использует внешнюю логику предобработки из analyzer.py.
    """
    
    def __init__(self, model_path: str):
        self.model_path = Path(model_path)
        self.model: Any = None
        # Задаем версию модели здесь
        self.model_version = "1.0.0-analyzer-logic" 
        self._load_model()
    
    def _load_model(self) -> None:
        """Загружает ТОЛЬКО объект модели из pickle-файла."""
        try:
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info("ml_model_loaded", path=str(self.model_path), version=self.model_version)
            else:
                logger.warning("ml_model_not_found", path=str(self.model_path), 
                               message="Model not loaded. Service will fail on predict.")
                self.model = None # Явно указываем, что модели нет
        except Exception as e:
            logger.error("ml_model_load_error", error=str(e))
            self.model = None

    def _process_and_predict_sync(self, transactions_df: pd.DataFrame) -> np.ndarray:
        logger.info("PRE-PROCESSING: DataFrame received", shape=transactions_df.shape)
        # --- ОТЛАДКА: Выведем первые несколько строк, чтобы увидеть входящие данные ---
        print("--- RAW DATAFRAME (first 2 rows) ---")
        print(transactions_df.head(2).to_string())
        
        # 1. Вызываем вашу функцию предобработки
        processed_df = cook_inference(
            raw=transactions_df.copy(), # Используем .copy(), чтобы избежать SettingWithCopyWarning
            replace_nan=replace_nan,
            categorial_conversion_stat=categorial_conversion_stat,
            mean=mean,
            std=std
        )

        logger.info("POST-PROCESSING: DataFrame after cook_inference", shape=processed_df.shape)

        # --- ОТЛАДКА: Проверим, есть ли NaN ДО нашего исправления ---
        nan_count_before_fillna = processed_df.isnull().sum().sum()
        if nan_count_before_fillna > 0:
            logger.warning("NAN_DETECTED: Found NaNs after cook_inference", count=nan_count_before_fillna)
            # Выведем колонки с NaN
            print("--- COLUMNS WITH NaNs BEFORE FILLNA ---")
            print(processed_df.isnull().sum()[processed_df.isnull().sum() > 0])

        # 2. Исправляем NaN
        processed_df.fillna(0.0, inplace=True)
        
        # 3. Предсказываем вероятности
        features_array = processed_df.to_numpy(dtype=np.float32)
        probabilities = self.model.predict_proba(features_array)

        # --- ОТЛАДКА: Выведем первые несколько предсказаний ---
        logger.info("PREDICTION: Probabilities generated", shape=probabilities.shape)
        print("--- PREDICTED PROBABILITIES (first 5) ---")
        print(probabilities[:5, 1]) # Выводим именно второй столбец!
        
        return probabilities

    async def predict(self, transaction: Transaction) -> TransactionPrediction:
        """Предсказывает одну транзакцию (для API). Использует пакетную обработку "под капотом"."""
        predictions = await self.predict_batch([transaction])
        return predictions[0]
    
    async def predict_batch(self, transactions: List[Transaction]) -> List[TransactionPrediction]:
        if not transactions:
            return []

        if self.model is None:
            raise RuntimeError("Model is not loaded, cannot make predictions.")
        
        # 1. Конвертируем Pydantic-модели в pandas.DataFrame.
        #    Исключаем поле is_fraud, если оно вдруг придет, чтобы не влиять на cook_inference
        dict_list = [t.model_dump(exclude={'is_fraud'}) for t in transactions]
        transactions_df = pd.DataFrame(dict_list)
        
        # 2. Всю тяжелую работу выносим в отдельный поток
        probabilities = await asyncio.to_thread(
            self._process_and_predict_sync, 
            transactions_df
        )
        
        # Вероятность мошенничества (класс "1")
        fraud_probabilities = probabilities[:, 1]

        # 3. Собираем результаты
        results = []
        for i, t in enumerate(transactions):
            prob = fraud_probabilities[i]
            results.append(TransactionPrediction(
                transaction_id=t.transaction_id,
                fraud_probability=float(prob),
                predicted_fraud=bool(prob > 0.5),
                model_version=self.model_version
            ))
            
        return results
    
    def get_model_version(self) -> str:
        """Возвращает версию модели."""
        return self.model_version