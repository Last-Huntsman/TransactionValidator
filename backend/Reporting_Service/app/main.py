import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from elasticsearch import AsyncElasticsearch

from app.config.settings import settings
from app.logic.create_report import CreateAndSendReportUseCase
from app.logic.create_on_demand_report import CreateOnDemandReportUseCase
from app.repositories.elasticsearch import ElasticsearchTransactionRepository
from app.services.notification.email_notifier import EmailNotifier
from app.services.notification.telegram_notifier import TelegramNotifier
from app.state_manager import ReportStateManager

logging.basicConfig(level="INFO", format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class AppContainer:
    def __init__(self):
        self.es_client = AsyncElasticsearch(hosts=[settings.ELASTICSEARCH_HOST])
        self.repo = ElasticsearchTransactionRepository(client=self.es_client)
        self.notifiers = [EmailNotifier(), TelegramNotifier()]
        self.state_manager = ReportStateManager()

        self.scheduled_report_uc = CreateAndSendReportUseCase(repo=self.repo, notifiers=self.notifiers)
        self.on_demand_report_uc = CreateOnDemandReportUseCase(
            repo=self.repo, 
            notifiers=self.notifiers, 
            state_manager=self.state_manager
        )

container = AppContainer()


scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(
        container.scheduled_report_uc.execute,
        trigger=CronTrigger.from_crontab(settings.SCHEDULE_CRON)
    )
    scheduler.start()
    yield
    scheduler.shutdown()
    await container.es_client.close()

app = FastAPI(title="Reporting Service", lifespan=lifespan)


@app.get("/health")
def health_check(): return {"status": "ok"}

@app.post("/reports/on-demand", status_code=202)
async def trigger_on_demand_report(background_tasks: BackgroundTasks):
    """
    Запускает немедленное формирование и отправку отчета.
    Отчет будет содержать транзакции с момента последнего ручного запроса.
    """
    background_tasks.add_task(container.on_demand_report_uc.execute)
    return {"message": "On-demand report generation has been triggered."}