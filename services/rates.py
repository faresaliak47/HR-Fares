"""
Shared pay-rate calculations.

Single source of truth for the hourly-rate formula used across the
Overtime page, Bulk Overtime page, and any future module that needs it.
Previously this logic was copy-pasted in multiple files — a change to the
business rule (e.g. workdays-per-month) had to be remembered in every copy,
which silently drifts. Now there is exactly one place to change it.
"""
from database.models import Employee


def calc_hourly_rate(emp: Employee) -> float:
    """
    Compute an employee's (or equipment's, since it's stored as an Employee
    record) hourly overtime rate.

    Rules:
    1. Use emp.daily_rate directly if it's set and > 0.
    2. Otherwise derive it from the monthly salary ÷ 26 working days.
    3. Hourly rate = daily rate ÷ 8 working hours.
    """
    if emp.daily_rate and emp.daily_rate > 0:
        daily = emp.daily_rate
    elif emp.salary and emp.salary > 0:
        daily = emp.salary / 26.0
    else:
        daily = 0.0
    return round(daily / 8.0, 4)
