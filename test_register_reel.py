import datetime as dt
import tempfile
import unittest
from pathlib import Path
from register_reel import prepare

class ReelReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.now=dt.datetime(2026,12,10,12,tzinfo=dt.timezone.utc)
        self.r=dict(account_username="haru.moodpick",publication_status="PUBLISHED",product_id="123456",category="beauty",title="Test",product="Test item",description="Test only",affiliate_url="https://link.coupang.com/a/Example",reel_url="https://www.instagram.com/reel/Test_123/",published_at="2026-12-10T12:00:00+09:00")
        for k in ("public_reel_verified","affiliate_verified","product_verified","disclosure_verified","ai_label_verified","profile_cta_verified"):
            self.r[k]=True
    def tearDown(self):
        self.tmp.cleanup()
    def run_receipt(self, r=None, rows=None):
        return prepare(self.r if r is None else r,[] if rows is None else rows,self.root,self.now)
    def test_register_and_idempotence(self):
        rows,changed=self.run_receipt()
        self.assertTrue(changed)
        self.assertEqual(rows[0]["platform"],"instagram_reels")
        self.assertFalse(self.run_receipt(rows=rows)[1])
    def test_missing_review(self):
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"disclosure_verified":False})
    def test_not_published(self):
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"publication_status":"IN_PROGRESS"})
    def test_other_account(self):
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"account_username":"wrong"})
    def test_bad_link(self):
        for key,val in (("affiliate_url","https://fake.example/a/x"),("reel_url","https://www.instagram.com/p/Test_123/")):
            with self.assertRaises(ValueError):self.run_receipt({**self.r,key:val})
    def test_future(self):
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"published_at":"2027-12-10T12:00:00+09:00"})
    def test_conflict(self):
        rows,_=self.run_receipt()
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"title":"different"},rows)
    def test_image_requires_rights_and_file(self):
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"image_url":"/reels/images/test.jpg"})
        with self.assertRaises(ValueError):self.run_receipt({**self.r,"image_url":"/reels/images/test.jpg","image_rights_verified":True,"image_type":"own_reel_preview"})
if __name__=="__main__":unittest.main()
