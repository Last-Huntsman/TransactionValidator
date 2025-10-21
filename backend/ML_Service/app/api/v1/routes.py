import structlog
from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from app.config.settings import settings
from app.metrics.metrics import metrics
from app.models.models import Transaction, TransactionPrediction

logger = structlog.get_logger()
router = APIRouter()


@router.get("/health")
async def health_check(request: Request):
    """Healthcheck"""
    ml_model = request.app.state.ml_model
    return JSONResponse(
        content={
            "status": "healthy",
            "service": settings.service_name,
            "model_version": ml_model.get_model_version() if ml_model else "unknown"
        }
    )


@router.get("/metrics")
async def get_metrics():
    """Prometheus metrics"""
    if not settings.metrics_enabled:
        return JSONResponse(
            content={"error": "Metrics are disabled"},
            status_code=404
        )
    
    return Response(
        content=metrics.generate_metrics(),
        media_type=metrics.get_content_type()
    )


@router.post("/predict", response_model=TransactionPrediction)
async def predict_transaction(transaction: Transaction, request: Request):
    """
    Accepts a transaction via POST request and returns the fraud prediction.
    """
    logger.info("predict_endpoint_called", transaction_id=transaction.transaction_id)
    ml_model = request.app.state.ml_model
    
    prediction = await ml_model.predict(transaction)
    
    
    return prediction


@router.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": settings.service_name,
        "status": "running",
        "endpoints": {
            "health": "/health",
            "metrics": "/metrics",
            "predict": "/predict [POST]"
        }
    }