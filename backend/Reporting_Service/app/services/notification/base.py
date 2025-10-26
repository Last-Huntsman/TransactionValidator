from abc import ABC, abstractmethod
import io

class Notifier(ABC):
    """Абстрактный базовый класс для всех отправителей уведомлений."""
    
    @abstractmethod
    async def send_report(self, report_file: io.StringIO, filename: str):
        """Отправляет сгенерированный отчет."""
        pass