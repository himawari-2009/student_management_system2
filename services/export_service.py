"""services/export_service.py - export table data to CSV files under reports/."""

import os
import csv
from datetime import datetime

from config import REPORTS_DIR


class ExportService:

    @staticmethod
    def export_to_csv(rows: list, headers: list, filename_prefix: str) -> str:
        """
        rows: list of tuples/lists matching `headers` order.
        Returns the path of the written CSV file.
        """
        os.makedirs(REPORTS_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(REPORTS_DIR, f"{filename_prefix}_{timestamp}.csv")

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

        return filepath
