#!/bin/bash
echo "➡️ Starting Deployment Validation (Health Check)..."

# 1. Check if a simulated application file exists
APP_STATUS_FILE="./app_server_status.txt"

if [ -f "$APP_STATUS_FILE" ]; then
    echo "✅ Validation successful: App server status file found."
else
    echo "❌ Validation failed: App server is down (status file missing)."
    exit 1 # Exit with error code to halt further deployment steps
fi
