import io
from telegram import Bot

from app.config.settings import settings
from .base import Notifier

class TelegramNotifier(Notifier):
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)

    async def send_report(self, report_file: io.StringIO, filename: str):
        caption = f"Fraud transaction report for {filename.replace('.csv', '')}"
        
        report_file.seek(0)
        file_bytes = io.BytesIO(report_file.read().encode('utf-8'))
        
        await self.bot.send_document(
            chat_id=settings.TELEGRAM_CHAT_ID,
            document=file_bytes,
            filename=filename,
            caption=caption
        )
        print("Telegram report sent successfully.")