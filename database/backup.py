"""
database/backup.py
Simple database backup utility using the `mysqldump` command-line tool.

Requires `mysqldump` to be installed and available on PATH (it ships
with any standard MySQL installation).
"""

import os
import sys
import subprocess
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DB_CONFIG
from utils.helper import get_logger

logger = get_logger(__name__)

BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports", "backups")


def create_backup() -> str:
    """Create a .sql dump of the database. Returns the output file path."""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = os.path.join(BACKUP_DIR, f"backup_{timestamp}.sql")

    cmd = [
        "mysqldump",
        f"-h{DB_CONFIG['host']}",
        f"-P{str(DB_CONFIG['port'])}",
        f"-u{DB_CONFIG['user']}",
        f"-p{DB_CONFIG['password']}",
        DB_CONFIG["database"],
    ]

    try:
        with open(out_file, "w", encoding="utf-8") as f:
            subprocess.run(cmd, stdout=f, check=True)
        logger.info("Backup created at %s", out_file)
        return out_file
    except FileNotFoundError:
        logger.error("mysqldump not found on PATH. Install MySQL client tools.")
        raise
    except subprocess.CalledProcessError as e:
        logger.error("mysqldump failed: %s", e)
        raise


if __name__ == "__main__":
    path = create_backup()
    print(f"Backup written to: {path}")
