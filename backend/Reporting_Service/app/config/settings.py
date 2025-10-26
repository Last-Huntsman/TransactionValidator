from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SCHEDULE_CRON: str = "0 8 * * *"
    
    ELASTICSEARCH_HOST: str = "http://elasticsearch:9200"
    ELASTICSEARCH_INDEX: str = "transactions"
    
    SMTP_HOST: str
    SMTP_PORT: int = 587
    SMTP_USER: str
    SMTP_PASSWORD: str
    EMAIL_SENDER: str
    EMAIL_RECIPIENTS: str

    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379

    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHAT_ID: str
    
    class Config:
        env_file = ".env"

settings = Settings()