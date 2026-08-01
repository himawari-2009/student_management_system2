"""controllers/dashboard_controller.py"""

from services.report_service import ReportService


class DashboardController:
    def __init__(self):
        self.report_service = ReportService()

    def summary(self):
        return self.report_service.dashboard_summary()

    def get_summary(self):
        """Alias used by views/dashboard.py."""
        return self.summary()
