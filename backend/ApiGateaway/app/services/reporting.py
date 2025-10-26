from .base_client import BaseMicroserviceClient

class ReportingServiceClient(BaseMicroserviceClient):
    """Клиент для взаимодействия с Reporting Service."""
    async def trigger_on_demand_report(self):
        return await self._post("/reports/on-demand")