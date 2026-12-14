from datetime import datetime
from zoneinfo import ZoneInfo

NY, LON = ZoneInfo('America/New_York'), ZoneInfo('Europe/London')


def et_to_uk(date, minute_of_day):
    """New York minute of day on a date, shown as UK (London) HH:MM."""
    d = datetime(date.year, date.month, date.day, minute_of_day // 60, minute_of_day % 60, tzinfo=NY)
    return d.astimezone(LON).strftime('%H:%M')
