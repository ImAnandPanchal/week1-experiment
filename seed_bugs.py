"""Applies the 20 seeded bugs B01-B20 to billing.py (one string replacement each).
Ground-truth manifest for grading only; the fix phase works from billing.py + failing tests.
"""
import pathlib

MUTATIONS = [
    ("B01", "    if qty < 0:", "    if qty < -999:"),
    ("B02", "    return round2(unit_price * qty)", "    return round(unit_price * qty, 1)"),
    ("B03", "    if pct < 0 or pct > 100:", "    if pct < 0 or pct > 1000:"),
    ("B04", "    return round2(amount * (1 - pct / 100))", "    return round2(amount * (1 - pct / 10))"),
    ("B05", '"CA": 0.0725', '"CA": 0.065'),
    ("B06", "    rate = TAX_RATES.get(region, 0.0)", "    rate = TAX_RATES.get(region, 0.05)"),
    ("B07", "    tax = tax_for(discounted, region)", "    tax = tax_for(subtotal, region)"),
    ("B08", '        "discount": round2(subtotal - discounted),', '        "discount": round2(discounted),'),
    ("B09", "    base, extra = divmod(cents, n)", "    base, extra = divmod(n, cents)"),
    ("B10", "    parts = [base + (1 if i < extra else 0) for i in range(n)]",
              "    parts = [base + (1 if i >= n - extra else 0) for i in range(n)]"),
    ("B11", "    if n <= 0:", "    if n < 0:"),
    ("B12", "    return round2(monthly * days_used / days_in_month)",
              "    return round2(monthly * days_in_month / days_used)"),
    ("B13", "    if days_used < 0 or days_used > days_in_month:",
              "    if days_used < 0 or days_used > 9999:"),
    ("B14", "[^@\\s]+\\.[^@\\s]+$", "[^@\\s]+$"),
    ("B15", '    if not email or " " in email:', '    if not email or " " not in email:'),
    ("B16", "    return max(0, (today - due).days)", "    return (today - due).days"),
    ("B17", "    weeks = math.ceil(days_overdue / 7)", "    weeks = math.floor(days_overdue / 7)"),
    ("B18", "    return round2(min(fee, amount * 0.15))", "    return round2(min(fee, amount * 0.50))"),
    ("B19", '    return f"${amount:,.2f}"', '    return f"${amount:.2f}"'),
    ("B20", "    if amount_paid >= amount_due:", "    if amount_paid > amount_due:"),
]

p = pathlib.Path(__file__).with_name("billing.py")
src = p.read_text()
for bug_id, old, new in MUTATIONS:
    assert src.count(old) == 1, f"{bug_id}: pattern not found exactly once: {old!r} (count={src.count(old)})"
    src = src.replace(old, new)
p.write_text(src)
print(f"Applied {len(MUTATIONS)} seeded bugs (B01-B20) to billing.py")
