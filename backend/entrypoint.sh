#!/bin/bash
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Running seed script..."
python seed.py

echo "Starting application..."
exec "$@"
