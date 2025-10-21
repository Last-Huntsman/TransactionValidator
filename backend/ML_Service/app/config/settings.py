from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    service_name: str = "fraud-detection-service"
    log_level: str = "INFO"
    
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_input_topic: str = "transactions-input"
    kafka_output_topic: str = "transactions-output"
    kafka_consumer_group_id: str = "fraud-detection-consumer"
    kafka_auto_offset_reset: str = "earliest"
    
    model_path: str = "models/fraud_detector.pkl"
    
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    metrics_enabled: bool = True


settings = Settings()