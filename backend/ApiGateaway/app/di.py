from typing import Annotated
from fastapi import Depends

from app.services.elasticsearch import ElasticsearchClient
from app.services.reporting import ReportingServiceClient
from app.services.ml_service import MLServiceClient
from app.services.ingestion import IngestionServiceClient
from app.services.rules_engine import RulesEngineServiceClient

from app.dashboard.dashboard import DashboardUseCase
from app.config.settings import settings

def get_reporting_client() -> ReportingServiceClient:
    return ReportingServiceClient(base_url=settings.REPORTING_SERVICE_URL)

def get_es_client() -> ElasticsearchClient:
    return ElasticsearchClient(base_url=settings.ELASTICSEARCH_URL)

def get_dashboard_uc(es_client: Annotated[ElasticsearchClient, Depends(get_es_client)]) -> DashboardUseCase:
    return DashboardUseCase(es_client=es_client)

def get_fraud_detection_client() -> MLServiceClient:
    """Провайдер для клиента к Fraud Detection Service."""
    return MLServiceClient(base_url=settings.ML_SERVICE_URL)

def get_ingestion_client() -> IngestionServiceClient:
    """Провайдер для клиента к Ingestion Service."""
    return IngestionServiceClient(base_url=settings.INGESTION_SERVICE_URL)

def get_rules_engine_client() -> RulesEngineServiceClient:
    """Провайдер для клиента к Rules Engine Service."""
    return RulesEngineServiceClient(base_url=settings.RULES_ENGINE_SERVICE_URL)