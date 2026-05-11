#!/bin/bash

set -e

export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
export LANGUAGE=en_US.UTF-8

export PGDATA=/var/lib/postgresql/data
export POSTGRES_USER=postgres
export POSTGRES_PASSWORD=postgres
export POSTGRES_DB=offboarding
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/offboarding

mkdir -p "$PGDATA"
chown postgres:postgres "$PGDATA"

if [ ! -f "$PGDATA/postgresql.conf" ]; then
    echo "Initializing PostgreSQL database..."
    su - postgres -c "LANG=en_US.UTF-8 /usr/lib/postgresql/15/bin/initdb -D $PGDATA"
fi

echo "Starting PostgreSQL..."
su - postgres -c "LANG=en_US.UTF-8 /usr/lib/postgresql/15/bin/postgres -D $PGDATA" &

echo "Waiting for PostgreSQL to start..."
for i in {1..30}; do
    if su - postgres -c "psql -c 'SELECT 1'" > /dev/null 2>&1; then
        echo "PostgreSQL is up!"
        break
    fi
    echo "Waiting for PostgreSQL... ($i/30)"
    sleep 1
done

echo "Creating database..."
su - postgres -c "psql -c \"SELECT 1 FROM pg_database WHERE datname='offboarding'\" | grep -q 1 || psql -c \"CREATE DATABASE offboarding\""

echo "Running Alembic migrations..."
PYTHONIOENCODING=utf-8 alembic upgrade head

echo "Seeding database..."
PYTHONIOENCODING=utf-8 python scripts/seed.py

echo "Starting FastAPI server..."
PYTHONIOENCODING=utf-8 uvicorn app.main:app --host 0.0.0.0 --port 8000