FROM python:3.11-slim as builder
RUN pip install uv
WORKDIR /app
COPY pyproject.toml .
RUN uv sync --python 3.11

FROM python:3.11-slim
RUN groupadd -r appgroup && useradd -r -g appgroup -d /app -s /sbin/nologin appuser
WORKDIR /app
COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"
COPY --chown=appuser:appgroup ./app /app/app
ENV PYTHONPATH=/app
USER appuser
EXPOSE 8086
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8086"]