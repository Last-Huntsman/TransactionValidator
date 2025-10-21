# improved_load_generator.py
import asyncio
import json
import random
import time
import uuid
from datetime import datetime
from aiokafka import AIOKafkaProducer

KAFKA_BOOTSTRAP_SERVERS = 'localhost:29092'
KAFKA_TOPIC = 'transactions-input'


TARGET_RPS = 150
TEST_DURATION_SECONDS = 360


def generate_transaction() -> dict:
    """Генерирует одну случайную, но валидную транзакцию, соответствующую ожиданиям модели."""
    return {
        "transaction_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "sender_account": f"acc_{random.randint(1000, 2000)}",
        "receiver_account": f"acc_{random.randint(2001, 3000)}",
        "amount": round(random.uniform(1.0, 20000.0), 2),
        "transaction_type": random.choice(["payment", "transfer", "deposit", "withdrawal"]),
        "merchant_category": random.choice([
            "entertainment", "grocery", "online", "other", 
            "restaurant", "retail", "travel", "utilities"
        ]),
        "location": random.choice([
            "Berlin", "Dubai", "London", "New York", 
            "Singapore", "Sydney", "Tokyo", "Toronto"
        ]),
        "device_used": random.choice(["atm", "mobile", "pos", "web"]),
        "payment_channel": random.choice(["ACH", "UPI", "card", "wire_transfer"]),
        "time_since_last_transaction": random.uniform(10.0, 86400.0),
        "spending_deviation_score": random.random(),
        "velocity_score": random.random(),
        "geo_anomaly_score": random.random(),
        "ip_address": f"192.168.1.{random.randint(1, 254)}",
        "device_hash": f"device_hash_{uuid.uuid4().hex}",
    }


def generate_suspicious_transaction() -> dict:
    base = generate_transaction()
    base.update({
        "amount": 19999.99,
        "time_since_last_transaction": 1.0,
        "spending_deviation_score": 0.99,
        "velocity_score": 0.99,
        "geo_anomaly_score": 0.99
    })
    return base


async def send_load():
    """Основная функция для генерации и отправки ПОСТОЯННОЙ нагрузки в Kafka."""
    print(f"Подключение к Kafka: {KAFKA_BOOTSTRAP_SERVERS}...")
    producer = AIOKafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        acks=1,
        max_batch_size=16384 * 5, 
        linger_ms=20,
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    await producer.start()
    print("Продюсер успешно подключился.")

    total_sent = 0
    
    try:
        print(f"Начинаю отправку с целевой скоростью {TARGET_RPS} RPS на {TEST_DURATION_SECONDS} секунд...")
        start_time = time.time()
        
        while (time.time() - start_time) < TEST_DURATION_SECONDS:
            loop_start_time = time.time()
            
            for _ in range(TARGET_RPS):
                if total_sent % 10 == 0:
                    transaction = generate_suspicious_transaction()
                else:
                    transaction = generate_transaction()
                await producer.send(KAFKA_TOPIC, transaction)
                total_sent += 1
            
            loop_duration = time.time() - loop_start_time
            sleep_time = 1.0 - loop_duration
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)

            print(f"  > Отправлено сообщений: {total_sent}", end="\r")

    finally:
        duration = time.time() - start_time
        rps = total_sent / duration if duration > 0 else float('inf')

        print("\nЗавершение работы и отправка оставшихся сообщений...")
        await producer.flush()
        await producer.stop()
        print("Продюсер остановлен.")

        print("\n--- Отчет об отправке ---")
        print(f"Успешно отправлено: {total_sent} сообщений.")
        print(f"Затраченное время: {duration:.2f} секунд.")
        print(f"Средняя скорость отправки (RPS): {rps:.2f} сообщений/сек.")
        print("--------------------------")


if __name__ == "__main__":
    asyncio.run(send_load())