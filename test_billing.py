import unittest
from datetime import date

import billing


class TestBilling(unittest.TestCase):
    # line_total
    def test_line_total_basic(self):
        self.assertEqual(billing.line_total(10.0, 3), 30.0)

    def test_line_total_zero_qty(self):
        self.assertEqual(billing.line_total(10.0, 0), 0.0)

    def test_line_total_negative_qty_raises(self):
        with self.assertRaises(ValueError):
            billing.line_total(10.0, -1)

    def test_line_total_negative_price_raises(self):
        with self.assertRaises(ValueError):
            billing.line_total(-5.0, 1)

    def test_line_total_rounds(self):
        self.assertEqual(billing.line_total(3.333, 3), 10.0)

    # apply_discount
    def test_apply_discount_basic(self):
        self.assertEqual(billing.apply_discount(100.0, 10), 90.0)

    def test_apply_discount_zero(self):
        self.assertEqual(billing.apply_discount(100.0, 0), 100.0)

    def test_apply_discount_full(self):
        self.assertEqual(billing.apply_discount(100.0, 100), 0.0)

    def test_apply_discount_over_100_raises(self):
        with self.assertRaises(ValueError):
            billing.apply_discount(100.0, 101)

    def test_apply_discount_negative_raises(self):
        with self.assertRaises(ValueError):
            billing.apply_discount(100.0, -1)

    # tax_for
    def test_tax_ca(self):
        self.assertEqual(billing.tax_for(200.0, "CA"), 14.5)

    def test_tax_ny(self):
        self.assertEqual(billing.tax_for(200.0, "NY"), 16.0)

    def test_tax_unknown_region_zero(self):
        self.assertEqual(billing.tax_for(200.0, "ZZ"), 0.0)

    def test_tax_de(self):
        self.assertEqual(billing.tax_for(100.0, "DE"), 19.0)

    # invoice_total
    def test_invoice_total_breakdown(self):
        result = billing.invoice_total([(10.0, 2), (5.0, 4)], 10, "NY")
        self.assertEqual(result["subtotal"], 40.0)
        self.assertEqual(result["discount"], 4.0)
        self.assertEqual(result["tax"], 2.88)
        self.assertEqual(result["total"], 38.88)

    def test_invoice_total_no_tax_region(self):
        result = billing.invoice_total([(50.0, 1)], 0, "ZZ")
        self.assertEqual(result["total"], 50.0)

    # split_evenly
    def test_split_evenly_exact(self):
        self.assertEqual(billing.split_evenly(30.0, 3), [10.0, 10.0, 10.0])

    def test_split_evenly_remainder(self):
        parts = billing.split_evenly(10.0, 3)
        self.assertEqual(parts, [3.34, 3.33, 3.33])
        self.assertAlmostEqual(sum(parts), 10.0)

    def test_split_evenly_zero_n_raises(self):
        with self.assertRaises(ValueError):
            billing.split_evenly(10.0, 0)

    # prorate
    def test_prorate_half_month(self):
        self.assertEqual(billing.prorate(100.0, 15, 30), 50.0)

    def test_prorate_full_month(self):
        self.assertEqual(billing.prorate(100.0, 30, 30), 100.0)

    def test_prorate_over_month_raises(self):
        with self.assertRaises(ValueError):
            billing.prorate(100.0, 31, 30)

    def test_prorate_zero_days_in_month_raises(self):
        with self.assertRaises(ValueError):
            billing.prorate(100.0, 1, 0)

    # is_valid_email
    def test_email_valid(self):
        self.assertTrue(billing.is_valid_email("a.b@example.com"))

    def test_email_missing_at(self):
        self.assertFalse(billing.is_valid_email("abc.example.com"))

    def test_email_missing_domain_dot(self):
        self.assertFalse(billing.is_valid_email("abc@example"))

    def test_email_with_space_invalid(self):
        self.assertFalse(billing.is_valid_email("a b@example.com"))

    def test_email_empty_invalid(self):
        self.assertFalse(billing.is_valid_email(""))

    # overdue_days
    def test_overdue_days_late(self):
        self.assertEqual(billing.overdue_days(date(2026, 1, 1), date(2026, 1, 11)), 10)

    def test_overdue_days_not_yet_due(self):
        self.assertEqual(billing.overdue_days(date(2026, 1, 11), date(2026, 1, 1)), 0)

    def test_overdue_days_due_today(self):
        self.assertEqual(billing.overdue_days(date(2026, 1, 1), date(2026, 1, 1)), 0)

    # apply_late_fee
    def test_late_fee_one_week(self):
        self.assertEqual(billing.apply_late_fee(100.0, 7), 2.0)

    def test_late_fee_second_week_started(self):
        self.assertEqual(billing.apply_late_fee(100.0, 8), 4.0)

    def test_late_fee_capped(self):
        self.assertEqual(billing.apply_late_fee(100.0, 365), 15.0)

    def test_late_fee_not_overdue(self):
        self.assertEqual(billing.apply_late_fee(100.0, 0), 0.0)

    # format_currency
    def test_format_currency_thousands(self):
        self.assertEqual(billing.format_currency(1234.5), "$1,234.50")

    def test_format_currency_zero(self):
        self.assertEqual(billing.format_currency(0), "$0.00")

    # payment_status
    def test_payment_status_paid(self):
        self.assertEqual(billing.payment_status(100.0, 100.0), "paid")

    def test_payment_status_overpaid(self):
        self.assertEqual(billing.payment_status(100.0, 150.0), "paid")

    def test_payment_status_unpaid(self):
        self.assertEqual(billing.payment_status(100.0, 0), "unpaid")

    def test_payment_status_partial(self):
        self.assertEqual(billing.payment_status(100.0, 40.0), "partial")


if __name__ == "__main__":
    unittest.main()
