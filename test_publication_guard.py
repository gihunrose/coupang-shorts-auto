import datetime as dt
import unittest
from publication_guard import blockers, SEOUL
class PublicationTest(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2026,12,10,20,tzinfo=SEOUL)
        self.c={"product_id":"100","product":"테스트 상품","category":"주방","hook_pattern":"question"}
        self.h={"product_id":"200","product":"다른 상품","category":"계절","published_at":"2026-12-10T08:00:00+09:00","status":"published"}
    def test_daily_limit(self):
        self.assertIn("Daily publication limit reached",blockers(self.c,[self.h,dict(self.h,product_id="300")],self.now))
    def test_duplicate(self):
        self.assertIn("Same product within 30 days",blockers(self.c,[dict(self.h,product_id="100")],self.now))
    def test_category(self):
        self.assertIn("Consecutive category repetition",blockers(self.c,[dict(self.h,category="주방")],self.now))
    def test_name_fallback(self):
        self.assertIn("Same product within 30 days",blockers(self.c,[dict(self.h,product_id=None,product="테스트상품")],self.now))
    def test_old_product(self):
        self.assertEqual(blockers(self.c,[dict(self.h,product_id="100",published_at="2026-10-01T08:00:00+09:00")],self.now),[])
    def test_hook(self):
        self.assertIn("Hook repeated within last two publications",blockers(self.c,[dict(self.h,hook_pattern="question")],self.now))
    def test_empty_id(self):
        self.assertTrue(blockers(dict(self.c,product_id=None),[],self.now))
    def test_clear(self):
        self.assertEqual(blockers(self.c,[self.h],self.now),[])
if __name__=="__main__": unittest.main()
