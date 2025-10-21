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
    Гарантирует, что данные попадают в модель в правильном формате и порядке.
    """
    
    def __init__(self, model_path: str):
        self.model_path = Path(model_path)
        self.model: Any = None
        self.model_version = "1.0.1-fixed-order" 
        self.expected_features = list(mean.index)
        self._load_model()
    
    def _load_model(self) -> None:
        try:
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info("ml_model_loaded", path=str(self.model_path), version=self.model_version)
            else:
                logger.warning("ml_model_not_found", path=str(self.model_path))
                self.model = None
        except Exception as e:
            logger.error("ml_model_load_error", error=str(e))
            self.model = None

    def _process_and_predict_sync(self, transactions_df: pd.DataFrame) -> np.ndarray:

        print(f"ДАТА ФРЕЙМ - {transactions_df}")
        
        if 'fraud_type' not in transactions_df.columns:
            transactions_df['fraud_type'] = None

        processed_df = cook_inference(
            raw=transactions_df.copy(), 
            replace_nan=replace_nan,
            categorial_conversion_stat=categorial_conversion_stat,
            mean=mean,
            std=std
        )

        pd.set_option('display.max_columns', None) 

        print(f"ДАТА ФРЕЙМ после обработки - {processed_df}")
        
        # expected_feature_order = list(mean.index)
        # processed_df = processed_df.reindex(columns=expected_feature_order, fill_value=0.0)
        
        # if processed_df.isnull().values.any():
        #      logger.warning("nans_detected_before_predict", message="Filling remaining NaNs with 0.0")
        #      processed_df.fillna(0.0, inplace=True)

        
        # expected_dim = len(self.expected_features)
        # if processed_df.shape[1] != expected_dim:
        #      logger.error("feature_dimension_mismatch", expected=expected_dim, got=processed_df.shape[1])
        #      raise RuntimeError(f"Model expects {expected_dim} features, but got {processed_df.shape[1]}")

        probabilities = self.model.predict_proba(processed_df)
        
        return probabilities

    async def predict(self, transaction: Transaction) -> TransactionPrediction:
        predictions = await self.predict_batch([transaction])
        return predictions[0]
    
    async def predict_batch(self, transactions: List[Transaction]) -> List[TransactionPrediction]:
        if not transactions:
            return []

        if self.model is None:
            raise RuntimeError("Model is not loaded.")
        
        dict_list = [t.model_dump(exclude={'is_fraud', 'fraud_type'}) for t in transactions]
        transactions_df = pd.DataFrame(dict_list)
        
        probabilities = await asyncio.to_thread(
            self._process_and_predict_sync, 
            transactions_df
        )
        
        fraud_probabilities = probabilities[:, 1]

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
        return self.model_version