#!/bin/bash
set -e

echo "=== SmartEval Startup ==="
echo "Python: $(python --version 2>&1)"
echo "Working dir: $(pwd)"
echo "WEBSITE_INSTANCE_ID: ${WEBSITE_INSTANCE_ID:-not set}"

# Migrations
echo "Running migrations..."
python manage.py migrate --noinput
echo "Migrations done."

# Collectstatic
echo "Collecting static files..."
python manage.py collectstatic --noinput
echo "Collectstatic done."

# Seed demo data (first run only)
echo "Seeding demo data..."
python manage.py seed_demo 2>&1 | head -10 || true
echo "Seed done."

echo "Starting gunicorn..."
exec python -m gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 2 \
    --timeout 120 \
    --access-logfile '-' \
    --error-logfile '-'
