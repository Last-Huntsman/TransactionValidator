import logging
from datetime import datetime, timedelta
from typing import List

from app.repositories.base import TransactionRepository
from app.services.notification.base import Notifier
from app.services.csv_generator import generate_csv_from_data

logger = logging.getLogger(__name__)

class CreateAndSendReportUseCase:
    """
    Use Case для создания и отправки отчета.
    Оркестрирует процесс, не зная о деталях реализации.
    """
    def __init__(self, repo: TransactionRepository, notifiers: List[Notifier]):
        self._repo = repo
        self._notifiers = notifiers

    async def execute(self):
        """Выполняет основную бизнес-логику."""
        logger.info("Executing CreateAndSendReportUseCase...")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=1)
        
        transactions = await self._repo.get_fraudulent_transactions(start_time, end_time)
        
        if not transactions:
            logger.info("No fraudulent transactions found. Skipping report.")
            return

        logger.info(f"Found {len(transactions)} transactions. Generating CSV...")
        
        report_file = generate_csv_from_data(transactions)
        filename = f"fraud_report_{start_time.strftime('%Y-%m-%d')}.csv"
        
        for notifier in self._notifiers:
            try:
                report_file.seek(0)
                await notifier.send_report(report_file, filename)
                logger.info(f"Report successfully sent via {notifier.__class__.__name__}.")
            except Exception as e:
                logger.error(f"Failed to send report via {notifier.__class__.__name__}: {e}", exc_info=True)
                
        logger.info("UseCase execution finished.")