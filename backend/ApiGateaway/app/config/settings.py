from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    REPORTING_SERVICE_URL: str
    ELASTICSEARCH_URL: str
    ML_SERVICE_URL: str
    INGESTION_SERVICE_URL: str
    RULES_ENGINE_SERVICE_URL: str
    
    class Config:
        env_file = ".env"

settings = Settings()