💻 Local DevOps Automation Project: Complete Guide

This repository contains a full automation suite developed to simulate daily cloud maintenance tasks (RDS backup, S3 cleanup, CloudWatch log retention, and deployment validation) in a local environment.

The final solution is robust, resilient, and professionally structured, including failure notifications and externalized configuration.

🚀 Final Project Status

Automation Logic: Implemented in Bash and Python.

Realism: Uses Docker to back up a live PostgreSQL database via pg_dump.

Reliability: Uses a wrapper script (daily_runner.sh) for execution control and sendmail for immediate failure notifications.

Maintainability: Configuration (e.g., retention days) is stored externally in config.ini.

Documentation: Presented via this comprehensive guide and an Interactive Web Application (viewable via GitHub Pages).

🛠️ Project Structure

The project is executed by a single Cron job calling daily_runner.sh.

/home/hr265/local-devops-automation/
├── application-logs/      # For logs (CloudWatch simulation)
├── s3-backup-storage/    # For backups (S3 simulation)
├── ⚙️ config.ini            # External configuration for cleanup
│
├── 📜 README.md           # (This file) Project Documentation
├── 📜 index.html          # Interactive Web Application
├── 🐳 db_setup.sh         # One-time script to start Docker database
├── 🏃 daily_runner.sh      # The main control script (Scheduled via Cron)
├── 💾 1_backup_db.sh       # Backs up live PostgreSQL via Docker
└── 🧹 2_cleanup_retention.py  # Reads config.ini, cleans files


⚙️ Core Automation Code

1. The Orchestrator (daily_runner.sh)

This script handles the execution order, centralized logging (/tmp/automation.log), and sends failure reports via sendmail if any step exits with an error code.

#!/bin/bash
LOG_FILE="/tmp/automation.log"
EMAIL="santhoshkumarmg.skm@gmail.com"
SCRIPT_PATH="/home/hr265/local-devops-automation"
SENDMAIL_CMD="/usr/sbin/sendmail -t"
DATE_TIME=$(date '+%Y-%m-%d %H:%M:%S')

# ... (Error checking logic using sendmail) ...

check_status() {
    if [ $? -ne 0 ]; then
        SUBJECT="🚨 CRON FAILURE: $1 Failed on $(hostname)"
        echo -e "\n--- ERROR REPORT ---\n$1 FAILED (Exit Code: $?)." >> "$LOG_FILE"
        (
            echo "To: $EMAIL"
            echo "From: automation@$(hostname)"
            echo "Subject: $SUBJECT"
            echo "" 
            cat "$LOG_FILE"
        ) | $SENDMAIL_CMD
        exit 1
    fi
}

# 1. Real DB Backup (Docker)
"$SCRIPT_PATH/1_backup_db.sh" >> "$LOG_FILE" 2>&1
check_status "DB Backup"

# 2. Flexible Cleanup (Python)
/usr/bin/python3 "$SCRIPT_PATH/2_cleanup_retention.py" >> "$LOG_FILE" 2>&1
check_status "Cleanup/Retention"

# 3. Deployment Validation
"$SCRIPT_PATH/3_validate_deployment.sh" >> "$LOG_FILE" 2>&1
check_status "Deployment Validation"

exit 0


2. The Real Backup Script (1_backup_db.sh)

This script uses the Docker executable to run pg_dump inside the running container, capturing a real SQL snapshot.

#!/bin/bash
DB_NAME="test_app_db"
CONTAINER_NAME="automation-db"
BACKUP_DIR="./s3-backup-storage"
TIMESTAMP=$(date +%Y-%m-%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/$DB_NAME-$TIMESTAMP.sql.gz"

echo "➡️ Starting Real DB Backup (PostgreSQL via Docker)..."

# Checks if container is running before attempting backup
if ! docker ps --format '{{.Names}}' | grep -q "$CONTAINER_NAME"; then
    echo "❌ ERROR: Database container '$CONTAINER_NAME' is not running."
    exit 1
fi

# Uses environment variable for password safety (set internally in docker exec)
export PGPASSWORD=$DB_PASSWORD
docker exec $CONTAINER_NAME pg_dump -U $DB_USER $DB_NAME | gzip > "$BACKUP_FILE"
unset PGPASSWORD

if [ $? -eq 0 ]; then
    echo "✅ DB Backup successful! File saved as: $BACKUP_FILE"
else
    echo "❌ DB Backup FAILED. Check Docker logs."
fi


⚠️ Key Troubleshooting Lesson

The most critical step in creating a reliable automated system was fixing the failure notification:

Problem

Cause

Solution

mail: command not found

The system lacked the mail client required for simple email sending in Bash.

Installed the postfix Mail Transfer Agent (MTA) and modified the script to use the fully qualified command /usr/sbin/sendmail -t with necessary headers.

🔗 How to Run This Project

Clone the Repository:

git clone [https://github.com/mgsanthoshkumar/local-devops-automation.git](https://github.com/mgsanthoshkumar/local-devops-automation.git)
cd local-devops-automation


Run Docker Setup (Requires Docker installed):

chmod +x db_setup.sh
./db_setup.sh


Schedule the Automation: Set the Cron job (daily at 2:00 AM) to ensure continuous monitoring.

crontab -e
# Add this line:
0 2 * * * /home/hr265/local-devops-automation/daily_runner.sh

