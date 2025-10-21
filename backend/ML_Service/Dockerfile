# --- Builder Stage ---
# Используем образ bookworm, так как он более свежий и стабильный
FROM python:3.11-slim-bookworm as builder

# Устанавливаем C-компилятор и другие инструменты для сборки (это уже сработало у вас)
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*

# Устанавливаем uv
RUN pip install uv

WORKDIR /app

COPY pyproject.toml .

RUN uv sync --python 3.11

FROM python:3.11-slim-bookworm

RUN groupadd -r appgroup && useradd -r -g appgroup -d /app -s /sbin/nologin appuser

WORKDIR /app

COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH"

COPY --chown=appuser:appgroup ./app /app/app

RUN mkdir -p /app/models && chown -R appuser:appgroup /app/models

ENV PYTHONPATH=/app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]