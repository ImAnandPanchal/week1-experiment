"""Small invoice/billing module used for the Week 1 seeded-bug benchmark."""
import math
import re
from datetime import date


def round2(amount):
    return round(amount + 0.0, 2)


def line_total(unit_price, qty):
    if unit_price < 0:
        raise ValueError("unit_price must be >= 0")
    if qty < 0:
        raise ValueError("qty must be >= 0")
    return round2(unit_price * qty)


def apply_discount(amount, pct):
    if pct < 0 or pct > 100:
        raise ValueError("pct must be between 0 and 100")
    return round2(amount * (1 - pct / 100))


TAX_RATES = {"CA": 0.0725, "NY": 0.08, "TX": 0.0625, "DE": 0.19}


def tax_for(amount, region):
    rate = TAX_RATES.get(region, 0.0)
    return round2(amount * rate)


def invoice_total(items, discount_pct, region):
    subtotal = round2(sum(line_total(price, qty) for price, qty in items))
    discounted = apply_discount(subtotal, discount_pct)
    tax = tax_for(discounted, region)
    return {
        "subtotal": subtotal,
        "discount": round2(subtotal - discounted),
        "tax": tax,
        "total": round2(discounted + tax),
    }


def split_evenly(total, n):
    if n <= 0:
        raise ValueError("n must be > 0")
    cents = int(round(total * 100))
    base, extra = divmod(cents, n)
    parts = [base + (1 if i < extra else 0) for i in range(n)]
    return [round2(p / 100) for p in parts]


def prorate(monthly, days_used, days_in_month):
    if days_in_month <= 0:
        raise ValueError("days_in_month must be > 0")
    if days_used < 0 or days_used > days_in_month:
        raise ValueError("days_used must be within the month")
    return round2(monthly * days_used / days_in_month)


def is_valid_email(email):
    if not email or " " in email:
        return False
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email) is not None


def overdue_days(due, today):
    return max(0, (today - due).days)


def apply_late_fee(amount, days_overdue):
    if days_overdue <= 0 or amount <= 0:
        return 0.0
    weeks = math.ceil(days_overdue / 7)
    fee = amount * 0.02 * weeks
    return round2(min(fee, amount * 0.15))


def format_currency(amount):
    return f"${amount:,.2f}"


def payment_status(amount_due, amount_paid):
    if amount_paid >= amount_due:
        return "paid"
    if amount_paid <= 0:
        return "unpaid"
    return "partial"
