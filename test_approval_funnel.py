import unittest
from approval_funnel import report,scenarios
class FunnelTests(unittest.TestCase):
    def test_unknown(self):
        self.assertIsNone(report([])["remaining_krw"])
    def test_threshold(self):
        r=report([dict(date="2026-12-10",eligible_sales_krw="150000",orders="6",affiliate_clicks="120",views="12000",commission_krw="4500")])
        self.assertTrue(r["threshold_reached"]);self.assertEqual(r["remaining_krw"],0);self.assertEqual(r["orders_per_affiliate_click"],.05)
        self.assertEqual(r["approval_status"],"not inferred from sales")
    def test_missing(self):
        r=report([dict(date="2026-12-10",eligible_sales_krw="10000"),dict(date="2026-12-11")])
        self.assertIsNone(r["remaining_krw"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):report([dict(date="2026-12-10")]*2)
    def test_scenario(self):
        self.assertEqual(scenarios(150000)[4]["needed_affiliate_clicks"],120)
if __name__=="__main__":unittest.main()
