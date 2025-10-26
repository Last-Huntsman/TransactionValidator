import io
import logging
import asyncio
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

from app.config.settings import settings
from .base import Notifier

logger = logging.getLogger(__name__)

class EmailNotifier(Notifier):
    """
    Отправляет отчеты по email, используя SMTP (адаптировано для Gmail).
    Реализует интерфейс Notifier и безопасно работает в асинхронной среде.
    """
    
    async def send_report(self, report_file: io.StringIO, filename: str):
        """
        Основной метод, который формирует и отправляет письмо с CSV-вложением.
        """
        try:
            msg = MIMEMultipart()
            msg['Subject'] = f"Отчет по мошенническим транзакциям - {filename.replace('.csv', '')}"
            msg['From'] = settings.EMAIL_SENDER
            msg['To'] = settings.EMAIL_RECIPIENTS

            body_text = "Здравствуйте,\n\nВо вложении находится отчет по мошенническим транзакциям.\n\nС уважением,\nСистема мониторинга."
            msg.attach(MIMEText(body_text, 'plain', 'utf-8'))
            
            report_file.seek(0)
            part = MIMEApplication(report_file.read().encode('utf-8'), Name=filename)
            part['Content-Disposition'] = f'attachment; filename="{filename}"'
            msg.attach(part)

            logger.info(f"Подготовка к отправке email отчета на {settings.EMAIL_RECIPIENTS}...")
            await asyncio.to_thread(self._send_email_sync, msg)
            logger.info("Email отчет успешно отправлен.")

        except Exception:
            logger.error("Критическая ошибка при отправке email отчета", exc_info=True)

    def _send_email_sync(self, msg: MIMEMultipart):
        """
        Синхронная функция-обертка для работы с smtplib.
        Эта функция будет выполняться в отдельном потоке, не блокируя основной цикл.
        """
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as server:
                server.set_debuglevel(0)
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
        except smtplib.SMTPAuthenticationError:
            logger.error(
                "Ошибка аутентификации SMTP. Проверьте правильность SMTP_USER и SMTP_PASSWORD в .env файле."
            )
            raise
        except (ConnectionRefusedError, smtplib.SMTPConnectError, TimeoutError):
            logger.error(
                f"Ошибка соединения с SMTP сервером {settings.SMTP_HOST}:{settings.SMTP_PORT}. "
                "Проверьте доступность сервера и настройки сети/файрвола."
            )
            raise
        except Exception as e:
            logger.error(f"Неизвестная ошибка при работе с SMTP: {e}")
            raise