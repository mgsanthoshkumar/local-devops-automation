#!/bin/bash
# This script now performs a real backup of a Dockerized PostgreSQL instance.

# Configuration
DB_NAME="test_app_db"
DB_USER="user"
DB_PASSWORD="password123"
CONTAINER_NAME="automation-db"
BACKUP_DIR="./s3-backup-storage"
TIMESTAMP=$(date +%Y-%m-%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/$DB_NAME-$TIMESTAMP.sql.gz"

echo "➡️ Starting Real DB Backup (PostgreSQL via Docker)..."

# Check if the Docker container is running
if ! docker ps --format '{{.Names}}' | grep -q "$CONTAINER_NAME"; then
    echo "❌ ERROR: Database container '$CONTAINER_NAME' is not running."
    echo "Please run the db_setup.sh script first."
    exit 1
fi

# 1. Execute pg_dump inside the container to get the SQL dump
# 2. Compress the output using gzip
# 3. Write the final compressed dump file to the local backup directory

# Set password environment variable for pg_dump (best practice in scripts)
export PGPASSWORD=$DB_PASSWORD

# The core backup command
docker exec $CONTAINER_NAME pg_dump -U $DB_USER $DB_NAME | gzip > "$BACKUP_FILE"

# Unset the environment variable immediately for security
unset PGPASSWORD

if [ $? -eq 0 ]; then
    echo "✅ DB Backup successful! File saved as: $BACKUP_FILE"
else
    echo "❌ DB Backup FAILED. Check Docker logs."
fi
