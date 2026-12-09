import unittest,datetime as dt
from reference_rank import rank
class ReferenceTest(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime.fromisoformat("2026-12-10T09:00:00+09:00")
        self.r=dict(url="https://www.youtube.com/shorts/abcdefghijk",platform="youtube",published_at="2026-12-09T09:00:00+09:00",observed_at="2026-12-10T09:00:00+09:00",views=30000,comparable_median_views=3000,baseline_age_matched=True,ratings={"audience_fit":90,"purchase_intent":80,"free_fit":80})
    def test_relative(self):
        x=rank([self.r],self.now)[0];self.assertEqual(x["relative_views"],10);self.assertEqual(x["views_per_day_proxy"],30000)
    def test_missing(self):
        x=rank([dict(self.r,views=None)],self.now)[0];self.assertIsNone(x["views_per_day_proxy"]);self.assertEqual(x["evidence_coverage_pct"],40)
    def test_dedupe(self):
        self.assertEqual(len(rank([self.r,self.r],self.now)),1)
    def test_bad_url(self):
        with self.assertRaises(ValueError):rank([dict(self.r,url="https://youtube.com.evil.test/shorts/x")],self.now)
if __name__=="__main__":unittest.main()
