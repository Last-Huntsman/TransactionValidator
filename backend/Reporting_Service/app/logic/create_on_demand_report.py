import logging
from datetime import datetime, timezone, time
from typing import List

from app.repositories.base import TransactionRepository
from app.services.notification.base import Notifier
from app.services.csv_generator import generate_csv_from_data
from app.state_manager import ReportStateManager

logger = logging.getLogger(__name__)

class CreateOnDemandReportUseCase:
    """созданиe и отправкd отчета по ручному запросу"""
    
    def __init__(self, repo: TransactionRepository, notifiers: List[Notifier], state_manager: ReportStateManager):
        self._repo = repo
        self._notifiers = notifiers
        self._state_manager = state_manager

    async def execute(self):
        """Выполняет логику on-demand отчета."""
        logger.info("Executing CreateOnDemandReportUseCase...")
        
        current_time = datetime.now(timezone.utc)
        
        last_timestamp = await self._state_manager.get_last_manual_report_timestamp()
        
        if last_timestamp:
            start_time = last_timestamp
            logger.info(f"Found last report timestamp: {start_time}. Fetching transactions since then.")
        else:
            start_time = datetime.combine(current_time.date(), time.min, tzinfo=timezone.utc)
            logger.info(f"No last report timestamp found. Fetching transactions for today (since {start_time}).")

        transactions = await self._repo.get_fraudulent_transactions(start_time, current_time)
        
        if not transactions:
            logger.info("No new fraudulent transactions found since last report. Skipping.")
            return

        report_file = generate_csv_from_data(transactions)
        filename = f"on_demand_fraud_report_{current_time.strftime('%Y-%m-%d_%H-%M-%S')}.csv"
        
        for notifier in self._notifiers:
            try:
                report_file.seek(0)
                await notifier.send_report(report_file, filename)
            except Exception as e:
                logger.error(f"Failed to send on-demand report via {notifier.__class__.__name__}: {e}", exc_info=True)
        
        await self._state_manager.update_last_manual_report_timestamp(current_time)
        logger.info(f"Successfully sent on-demand report and updated timestamp to {current_time}.")