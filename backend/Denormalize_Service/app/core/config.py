from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SERVICE_NAME: str = "aggregator-service"
    LOG_LEVEL: str = "INFO"

    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:29092"
    KAFKA_INITIAL_TRANSACTION_TOPIC: str = "transactions-input"
    KAFKA_RESULTS_TOPIC: str = "transactions-output"
    KAFKA_CONSUMER_GROUP_ID: str = "aggregator-consumer-group"
    KAFKA_AUTO_OFFSET_RESET: str = "earliest"

    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379

    ELASTICSEARCH_HOST: str = "elasticsearch"
    ELASTICSEARCH_PORT: int = 9200
    
    TRANSACTION_TIMEOUT_SECONDS: int = 60
    ELASTICSEARCH_BULK_SIZE: int = 100
    ELASTICSEARCH_FLUSH_INTERVAL: int = 5

settings = Settings()