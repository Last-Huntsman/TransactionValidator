# TransactionValidator

Микросервисная платформа для обработки финансовых транзакций: генерация трафика, приём, правила (Rules Engine), ML-анализ, денормализация в Elasticsearch, отчётность, BFF-слой и фронтенд-дэшборд. Поддерживает Kafka, Postgres, Redis, Prometheus и Grafana.

## Архитектура

- **Frontend** (`frontend`): React + Vite, Nginx. Потребляет BFF API.
- **BFF / API Gateway** (`backend/ApiGateaway`): FastAPI. Консолидация эндпоинтов для фронтенда; проксирование в backend-сервисы.
- **JsonGeneratorService** (`backend/JsonGeneratorService`): Spring Boot. Генерация тестовых транзакций и отправка их в Ingestion.
- **Ingestion Service** (`backend/Ingestion_Service`): Spring Boot. Приём транзакций по HTTP и публикация в Kafka входной топик.
- **Rules Engine Service** (`backend/Rules_Engine_Service`): Spring Boot. Потребляет транзакции из Kafka, применяет правила и публикует результат.
- **ML Service** (`backend/ML_Service`): FastAPI. Анализ транзакций с помощью ML-модели; поддерживает batch-обработку из Kafka.
- **Denormalize Service** (`backend/Denormalize_Service`): FastAPI. Потребляет события, агрегирует и индексирует данные в Elasticsearch.
- **Reporting Service** (`backend/Reporting_Service`): FastAPI. Генерация отчётов по данным из Elasticsearch (по расписанию и по требованию).
- **Saving DB Service** (`backend/Saving_DB_Service`): Spring Boot. Потребляет `transactions-output` и пишет в PostgreSQL `Transaction`.
- **Инфраструктура**:
  - Kafka + Zookeeper
  - PostgreSQL (две БД: `Rule` и `Transaction`)
  - Elasticsearch
  - Redis
  - Prometheus + Grafana
  - Docker Compose для локального запуска

Основной поток данных:
1) JsonGenerator → Ingestion (HTTP)
2) Ingestion → Kafka (`transactions-input`)
3) Rules Engine → Kafka (`transactions-output`)
4) Saving DB Service потребляет `transactions-output` и сохраняет в Postgres (источник фактов)
5) Denormalize Service читает и индексирует транзакции в Elasticsearch (для аналитики/отчётности)
6) Reporting Service формирует и отправляет отчёты (email/telegram)
7) BFF агрегирует данные и предоставляет удобные эндпоинты для фронтенда
8) Frontend визуализирует метрики и отчёты

## Быстрый старт

Требования: Docker, Docker Compose.

1. Перейдите в директорию `backend`:
   ```bash
   cd backend
   ```
2. Поднимите сервисы:
   ```bash
   docker compose up -d --build
   ```
3. Проверьте основные URL:
   - Frontend: `http://localhost` (Nginx проброшен на 80)
   - BFF: `http://localhost:8086`
   - Ingestion Service: `http://localhost:8080`
   - JsonGeneratorService: `http://localhost:8081`
   - ML Service: `http://localhost:8082`
   - Rules Engine Service: `http://localhost:8083`
   - Saving DB Service: `http://localhost:8084`
   - Denormalize Service: `http://localhost:8085`
   - Reporting Service: `http://localhost:8001`
   - Prometheus: `http://localhost:9090`
   - Grafana: `http://localhost:3000`
   - Elasticsearch: `http://localhost:9200`

Примечание:
- Топики Kafka создаются автоматически: `transactions-input:2:1`, `transactions-output:2:1`.
- Переменные окружения фронтенда (`VITE_API_BASE_URL`, `VITE_GRAFANA_URL`) задаются в `docker-compose` и внутри сети Docker обращаются к сервисам по DNS-именам.

## Сервисы и конфигурация

### Frontend (`frontend`)
- React, Tailwind, Vite, Nginx.
- Ожидает BFF по `VITE_API_BASE_URL`. В контейнере обращается к `bff-service`.
- Локально доступен на `http://localhost`.

### BFF / API Gateway (`backend/ApiGateaway`)
- FastAPI, порт 8086 (см. Dockerfile).
- CORS разрешён для `*`.
- Основные эндпоинты:
  - `GET /dashboard` — агрегированные данные для дэшборда.
  - `POST /reports/on-demand` — запуск формирования отчёта (асинхронно).
  - `POST /transactions/ml_analyze` — анализ одной транзакции ML-сервисом.
  - `POST /transactions/submit` — отправка транзакции в полный цикл (через Ingestion).
  - `POST /transactions/evaluate-rules` — проверка транзакции в Rules Engine.

Примеры запросов:
```bash
# Полный цикл через Ingestion
curl -X POST http://localhost:8086/transactions/submit \
  -H "Content-Type: application/json" \
  -d '{"transactionId":"123","amount":100.0,"currency":"USD","userId":"u-1","timestamp":"2024-01-01T00:00:00Z"}'

# Анализ одной транзакции ML-сервисом
curl -X POST http://localhost:8086/transactions/ml_analyze \
  -H "Content-Type: application/json" \
  -d '{"transactionId":"123","amount":100.0,"currency":"USD","userId":"u-1","timestamp":"2024-01-01T00:00:00Z"}'
```

### JsonGeneratorService (`backend/JsonGeneratorService`)
- Spring Boot, порт 8081.
- Генерирует транзакции и отправляет в Ingestion. См. `sender` и `sheluder` пакеты.

### Ingestion Service (`backend/Ingestion_Service`)
- Spring Boot, порт 8080.
- Kafka Producer настроен на:
  - bootstrap servers: `kafka:9092`
  - топики: `transactions-input`, `transactions-output`
- Эндпоинт:
  - `POST /api/ingestion-service` — приём транзакции и публикация в Kafka.
```bash
curl -X POST http://localhost:8080/api/ingestion-service \
  -H "Content-Type: application/json" \
  -d '{"transactionId":"123","amount":100.0,"currency":"USD","userId":"u-1","timestamp":"2024-01-01T00:00:00Z"}'
```

### Rules Engine Service (`backend/Rules_Engine_Service`)
- Spring Boot, порт 8083.
- Читает из Kafka `transactions-input`, пишет в `transactions-output`.
- Хранит правила в PostgreSQL `Rule`.
- Эндпоинты (`/api/rules-engine-service`):
  - `GET /` — все правила
  - `GET /{id}` — правило по ID
  - `POST /` — создать правило
  - `PUT /{id}` — обновить правило
  - `DELETE /{id}` — удалить правило
  - `POST /evaluate` — оценить транзакцию и вернуть результат
```bash
# Пример оценки транзакции
curl -X POST http://localhost:8083/api/rules-engine-service/evaluate \
  -H "Content-Type: application/json" \
  -d '{"transactionId":"123","amount":100.0,"currency":"USD","userId":"u-1","timestamp":"2024-01-01T00:00:00Z"}'
```

### Saving DB Service (`backend/Saving_DB_Service`)
- Spring Boot, порт 8084.
- Потребляет Kafka `transactions-output`, сохраняет нормализованные записи в PostgreSQL `Transaction`.
- Actuator/Prometheus включены.

### ML Service (`backend/ML_Service`)
- FastAPI, порт 8082.
- Загружает модель из `app/models` (том пробрасывается в контейнер).
- Потребляет сообщения из Kafka пакетами, публикует результаты downstream (см. `KafkaProducerService`/`KafkaConsumerService`).
- Эндпоинты API v1 подключены через `app/api/v1/routes.py`.

### Denormalize Service (`backend/Denormalize_Service`)
- FastAPI, порт 8085.
- Потребляет события, агрегирует и индексирует в Elasticsearch.
- Эндпоинты:
  - `GET /health` — проверка состояния.

### Reporting Service (`backend/Reporting_Service`)
- FastAPI, порт 8001.
- Планировщик (APS) запускает отчёты по cron (`SCHEDULE_CRON` из настроек).
- Эндпоинт:
  - `POST /reports/on-demand` — запуск немедленного формирования отчёта (асинхронно).

## Инфраструктура и порты

- Kafka: 9092 (внутр.), 29092 (хост)
- Zookeeper: 2181
- PostgreSQL (Rules): 5432 (хост)
- PostgreSQL (Transactions): 5433 (хост → контейнер 5432)
- Elasticsearch: 9200
- Redis: 6379
- Prometheus: 9090
- Grafana: 3000

Промышленный мониторинг:
- Prometheus конфиг: `backend/prometheus.yml`
- Grafana включена с анонимным доступом (Viewer) и настройками для встраивания.
- Приложения экспортируют метрики (Micrometer/Actuator и кастомные метрики).

## Переменные окружения

- Frontend:
  - `VITE_API_BASE_URL` — базовый URL BFF (в контейнерной сети указывает на `bff-service`)
  - `VITE_GRAFANA_URL` — URL Grafana (в контейнерной сети `http://grafana:3000`)
- BFF:
  - Файл `.env` (см. `backend/ApiGateaway/.env`) — настройки внутренних клиентов.
- ML Service:
  - Файл `.env` (см. `backend/ML_Service/.env`) — путь к модели, Kafka и т.д.
- Reporting Service:
  - Файл `.env` (см. `backend/Reporting_Service/.env`) — `ELASTICSEARCH_HOST`, расписание, секреты нотификаторов.
- Denormalize Service:
  - `KAFKA_BOOTSTRAP_SERVERS`, `REDIS_HOST`, `ELASTICSEARCH_HOST` (передаются через docker-compose).

## Разработка

- Java-сервисы: Maven Wrapper (`mvnw`/`mvnw.cmd`), Spring Boot 3.
- Python-сервисы: FastAPI + uvicorn, зависимости управляются через `uv`/`pyproject.toml`.
- Фронтенд:
  ```bash
  cd frontend
  npm i
  npm run dev
  ```
  По умолчанию в Docker используется Nginx (`http://localhost`).

## Наблюдаемость

- Метрики: Micrometer (контроллеры, Kafka listenerы), кастомные счётчики/таймеры.
- Эндпоинты:
  - Spring Boot: `actuator/health`, `actuator/prometheus` (где включено)
  - FastAPI: `/health`, метрики Prometheus (если подключены в сервисе)
- Grafana: преднастроено для подхвата Prometheus (`http://localhost:3000`).

## Тестирование

- Юнит/интеграционные тесты Java: см. `src/test/java` в сервисах.
- Для e2e можно:
  - Отправить транзакцию через BFF или напрямую в Ingestion
  - Проверить попадание в Postgres/Elasticsearch
  - Убедиться в доступности отчётов из Reporting Service
  - Проверить дэшборд (Frontend)

## Лицензия

MIT (или укажите актуальную).


