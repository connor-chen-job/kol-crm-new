FROM python:3.11-slim

WORKDIR /code

# Install system dependencies for asyncpg and playwright
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user
RUN useradd -m -u 1000 appuser

# Install playwright browsers (needs to be done before switching user)
ENV PLAYWRIGHT_BROWSERS_PATH=/home/appuser/.cache/ms-playwright
RUN playwright install --with-deps chromium && \
    chown -R appuser:appuser /home/appuser/.cache

COPY . .
RUN chown -R appuser:appuser /code

USER appuser

CMD ["celery", "-A", "main:celery_app", "worker", "--beat", "--loglevel=info"]
