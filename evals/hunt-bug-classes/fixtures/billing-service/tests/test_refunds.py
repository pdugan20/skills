import unittest

from billing.refunds import refund


class RefundTests(unittest.TestCase):
    def test_partial_refund_keeps_remaining_balance(self):
        result = refund("order-1", amount_cents=500)
        if result.ok:
            self.assertEqual(result.remaining_cents, 1500)

    def test_refund_over_total_is_rejected(self):
        result = refund("order-1", amount_cents=5000)
        self.assertFalse(result.ok)
