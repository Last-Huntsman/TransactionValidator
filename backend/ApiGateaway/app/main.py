from typing import Annotated
from fastapi import Depends, FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware

from app.services.reporting import ReportingServiceClient
from app.dashboard.dashboard import DashboardUseCase
from app.services.ingestion import IngestionServiceClient
from app.services.ml_service import MLServiceClient
from app.services.rules_engine import RulesEngineServiceClient

from app.di import get_dashboard_uc, get_reporting_client, get_fraud_detection_client, get_ingestion_client, get_rules_engine_client
from app.models.models import Transaction, TransactionPrediction, ResponseMessage, RulesEngineResponse


app = FastAPI(title="BFF Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/dashboard")
async def get_dashboard(
    dashboard_uc: Annotated[DashboardUseCase, Depends(get_dashboard_uc)]
):
    """Получает агрегированные данные для дашборда."""
    return await dashboard_uc.get_dashboard_data()

@app.post("/reports/on-demand", status_code=202)
async def trigger_report(
    reporting_client: Annotated[ReportingServiceClient, Depends(get_reporting_client)],
    background_tasks: BackgroundTasks
):
    """Запускает формирование отчета в reporting-service."""
    background_tasks.add_task(reporting_client.trigger_on_demand_report)
    return {"message": "Report generation triggered successfully."}

@app.post("/transactions/ml_analyze", response_model=TransactionPrediction)
async def analyze_single_transaction(
    transaction: Transaction,
    fraud_detection_client: Annotated[MLServiceClient, Depends(get_fraud_detection_client)]
):
    """
    Отправляет одну транзакцию на анализ в сервис обнаружения мошенничества.
    """
    return await fraud_detection_client.analyze_transaction(transaction)

@app.post("/transactions/submit", response_model=ResponseMessage)
async def submit_transaction_for_full_cycle(
    transaction: Transaction,
    ingestion_client: Annotated[IngestionServiceClient, Depends(get_ingestion_client)]
):
    """
    Отправляет транзакцию на полный цикл обработки через Ingestion Service.
    """
    return await ingestion_client.submit_transaction(transaction)

@app.post("/transactions/evaluate-rules", response_model=RulesEngineResponse)
async def evaluate_transaction_with_rules_engine(
    transaction: Transaction,
    rules_engine_client: Annotated[RulesEngineServiceClient, Depends(get_rules_engine_client)]
):
    """
    Отправляет одну транзакцию на проверку в Rules Engine Service.
    """
    return await rules_engine_client.evaluate_transaction(transaction)