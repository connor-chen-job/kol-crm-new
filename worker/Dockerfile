FROM python:3.11-slim

WORKDIR /code

# Install system dependencies for asyncpg and playwright
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Install playwright browsers
RUN playwright install --with-deps chromium

COPY . .

CMD ["celery", "-A", "main:celery_app", "worker", "--beat", "--loglevel=info"]
