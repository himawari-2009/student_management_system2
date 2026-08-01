"""utils/date_util.py - date parsing/formatting helpers."""

from datetime import datetime, date
from utils.constants import DATE_FORMAT, DISPLAY_DATE_FORMAT


def parse_date(date_str):
    """Parse a 'YYYY-MM-DD' string into a date object. Returns None if blank."""
    if not date_str:
        return None
    date_str = date_str.strip()
    if not date_str:
        return None
    return datetime.strptime(date_str, DATE_FORMAT).date()


def format_date(value):
    """Format a date/datetime/str into a display-friendly string."""
    if value is None or value == "":
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, (date, datetime)):
        return value.strftime(DISPLAY_DATE_FORMAT)
    return str(value)


def today_str():
    return date.today().strftime(DATE_FORMAT)
