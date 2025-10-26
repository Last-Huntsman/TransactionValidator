import httpx
from fastapi import status, HTTPException

class BaseMicroserviceClient:
    """Базовый клиент для взаимодействия с другими микросервисами."""
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.AsyncClient()

    async def _request(self, method: str, path: str, **kwargs):
        try:
            response = await self.client.request(method, f"{self.base_url}{path}", **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=e.response.json())
        except httpx.RequestError:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Service at {self.base_url} is unavailable.")

    async def _get(self, path: str, **kwargs):
        return await self._request("GET", path, **kwargs)

    async def _post(self, path: str, **kwargs):
        return await self._request("POST", path, **kwargs)