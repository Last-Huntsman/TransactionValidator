from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class Transaction(BaseModel):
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
    is_fraud: Optional[bool] = Field(None, description="Fraud flag (for training data)")
    fraud_type: Optional[str] = Field(None, description="Type of fraud detected")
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


class TransactionPrediction(BaseModel):
    """Model prediction result."""
    
    transaction_id: str
    fraud_probability: float = Field(..., ge=0, le=1)
    predicted_fraud: bool
    model_version: str
    processing_timestamp: datetime = Field(default_factory=datetime.utcnow)
    source: str = Field("ml_service", description="Source of the processing result")


class ProcessedTransaction(Transaction):
    """Transaction with ML model predictions."""
    
    fraud_probability: float = Field(..., ge=0, le=1, description="Fraud probability from ML model")
    predicted_fraud: bool = Field(..., description="Binary fraud prediction")
    model_version: str = Field(..., description="ML model version used")
    processing_timestamp: datetime = Field(default_factory=datetime.utcnow, description="Processing timestamp")
    source: str = Field("ml_service", description="Source of the processing result")