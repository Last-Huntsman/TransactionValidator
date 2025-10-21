from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST


class MetricsCollector:
    """Сборщик логов для Prometheus"""
    
    def __init__(self):
        self.transactions_received = Counter(
            'transactions_received_total',
            'Total number of transactions received from Kafka'
        )
        
        self.transactions_processed = Counter(
            'transactions_processed_total',
            'Total number of transactions successfully processed'
        )
        
        self.transactions_failed = Counter(
            'transactions_failed_total',
            'Total number of transactions that failed processing'
        )
        
        self.fraud_detected = Counter(
            'fraud_detected_total',
            'Total number of fraudulent transactions detected'
        )
        
        self.processing_time = Histogram(
            'transaction_processing_seconds',
            'Time spent processing transactions',
            buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)
        )
        
        self.kafka_lag = Gauge(
            'kafka_consumer_lag',
            'Current Kafka consumer lag'
        )
        
        self.model_version = Gauge(
            'ml_model_version_info',
            'ML model version information',
            ['version']
        )
    
    def increment_transactions_received(self):
        """Increment received transactions counter."""
        self.transactions_received.inc()
    
    def increment_transactions_processed(self):
        """Increment processed transactions counter."""
        self.transactions_processed.inc()
    
    def increment_transactions_failed(self):
        """Increment failed transactions counter."""
        self.transactions_failed.inc()
    
    def increment_fraud_detected(self):
        """Increment fraud detected counter."""
        self.fraud_detected.inc()
    
    def observe_processing_time(self, duration: float):
        """Record processing time."""
        self.processing_time.observe(duration)
    
    def set_kafka_lag(self, lag: int):
        """Set current Kafka consumer lag."""
        self.kafka_lag.set(lag)
    
    def set_model_version(self, version: str):
        """Set ML model version."""
        self.model_version.labels(version=version).set(1)
    
    @staticmethod
    def generate_metrics():
        """Generate metrics in Prometheus format."""
        return generate_latest()
    
    @staticmethod
    def get_content_type():
        """Get Prometheus content type."""
        return CONTENT_TYPE_LATEST


metrics = MetricsCollector()