import os
import time
from datetime import datetime, timedelta
from configparser import ConfigParser # NEW: Import for config file parsing

# --- Configuration ---

# Read settings from config.ini
config = ConfigParser()
try:
    # Attempt to read the configuration file
    config.read('config.ini')
    # Read the retention days from the [Automation] section (defaulting to 7 if missing)
    RETENTION_DAYS = config.getint('Automation', 'retention_days', fallback=7)
except Exception as e:
    # Handle case where config file is missing or corrupted
    print(f"Error reading config.ini: {e}. Falling back to 7 days.")
    RETENTION_DAYS = 7


CUTOFF_TIME = datetime.now() - timedelta(days=RETENTION_DAYS)

# Directories to clean (These paths remain relative to the script location)
DIRECTORIES = [
    './s3-backup-storage',
    './application-logs'
]
# --- End Configuration ---

def cleanup_files(directory):
    """Deletes files in the given directory older than the cutoff time."""
    print(f"\nScanning directory: {directory}")
    deleted_count = 0

    # Check if directory exists
    if not os.path.isdir(directory):
        print(f"Directory not found: {directory}. Skipping.")
        return 0

    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)

        # Skip if it's a directory
        if os.path.isdir(filepath):
            continue

        # Get the file modification time
        file_mod_time = datetime.fromtimestamp(os.path.getmtime(filepath))

        if file_mod_time < CUTOFF_TIME:
            os.remove(filepath)
            print(f"  🗑️ Deleted old file: {filename} (Modified: {file_mod_time.strftime('%Y-%m-%d')})")
            deleted_count += 1

    return deleted_count

# Main execution loop
print(f"--- Starting Cleanup/Retention Script (Retention: {RETENTION_DAYS} days) ---")
total_deleted = 0
for d in DIRECTORIES:
    total_deleted += cleanup_files(d)

print("\n--- Cleanup Finished ---")
print(f"Total files deleted: {total_deleted}")
