from pydantic import BaseModel, Field, field_validator, AliasChoices
from typing import Optional, Dict, Any
from enum import Enum
from datetime import datetime

class SourceService(str, Enum):
    ML = "ml_service"
    RULES = "Rules_Engine"

class TransactionBase(BaseModel):
    """Transaction data model with validation."""
    
    transaction_id: str = Field(..., description="Unique transaction identifier")
    timestamp: datetime = Field(..., description="Transaction timestamp")
    sender_account: str = Field(..., description="Sender account ID")
    receiver_account: str = Field(..., description="Receiver account ID")
    amount: float = Field(..., gt=0, description="Transaction amount")
    transaction_type: str = Field(..., description="Type of transaction")
    merchant_category: Optional[str] = Field(None, description="Merchant category")
    location: str = Field(..., description="Transaction location")
    device_used: str = Field(..., description="Device used for transaction")
    # is_fraud: Optional[bool] = Field(None, description="Fraud flag (for training data)")
    # fraud_type: Optional[str] = Field(None, description="Type of fraud detected")
    time_since_last_transaction: Optional[float] = Field(..., ge=0, description="Time since last transaction in seconds")
    spending_deviation_score: float = Field(..., description="Spending deviation score")
    velocity_score: float = Field(..., description="Transaction velocity score")
    geo_anomaly_score: float = Field(..., description="Geographic anomaly score")
    payment_channel: str = Field(..., description="Payment channel used")
    ip_address: str = Field(..., description="IP address of transaction")
    device_hash: str = Field(..., description="Device hash identifier")
    
    @field_validator('timestamp', mode='before')
    @classmethod
    def parse_timestamp(cls, v):
        """Parse timestamp from various formats."""
        if isinstance(v, str):
            return datetime.fromisoformat(v.replace('Z', '+00:00'))
        return v

class EnrichedTransaction(TransactionBase):
    is_fraud: bool = False
    rules_engine_result: Optional[Dict[str, Any]] = None
    ml_service_result: Optional[Dict[str, Any]] = None

class NormalizedProcessingResult(BaseModel):
    transaction_id: str
    is_fraud: bool
    source: SourceService
    details: Dict[str, Any]

class MLServiceResult(BaseModel):
    transaction_id: str
    predicted_fraud: bool
    source: SourceService
    model_version: str
    fraud_probability: float

class RulesEngineResult(BaseModel):
    """Парсер для сообщений от Rules Engine Service."""
    transaction_id: str = Field(validation_alias=AliasChoices('id', 'transaction_id'))
    success: bool
    name_service: SourceService = Field(validation_alias='nameService')
    description: str