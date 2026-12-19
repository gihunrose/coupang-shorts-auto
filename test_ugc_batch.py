import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from ugc_batch import run, valid

class BatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/"media").mkdir()
        (self.root/"media/ref.png").write_bytes(b"test fixture")
        self.item=dict(id="sku_test", seconds=22, product_name="Test", spoken_line="확인해 보세요.",
          reference="media/ref.png", affiliate_url="https://link.coupang.com/example",
          rights_verified=True,product_verified=True,affiliate_verified=True,approved_for_generation=True)
    def test_valid(self):
        self.assertEqual(valid(self.item,self.root)[1],22)
        default=dict(self.item);default.pop("seconds")
        self.assertEqual(valid(default,self.root)[1],22)
        self.assertEqual(valid(dict(self.item,seconds=15),self.root)[1],15)
        self.assertEqual(valid(dict(self.item,seconds=30),self.root)[1],30)
    def test_missing_approval(self):
        with self.assertRaises(ValueError): valid(dict(self.item,rights_verified=False),self.root)
    def test_invalid_duration(self):
        for bad in (9,14,31):
            with self.assertRaises(ValueError): valid(dict(self.item,seconds=bad),self.root)
    def test_link_host(self):
        with self.assertRaises(ValueError): valid(dict(self.item,affiliate_url="https://link.coupang.com.fake.test/a"),self.root)
    def test_path_traversal(self):
        with self.assertRaises(ValueError): valid(dict(self.item,reference="../ref.png"),self.root)
    def test_daily_batch_limit(self):
        with self.assertRaises(ValueError): run([dict(self.item,id=str(i)) for i in range(3)],self.root)
    def test_no_live_on_dry_run(self):
        with patch("ugc_batch.hf") as gen:
            run([self.item],self.root)
            gen.assert_not_called()
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError): run([self.item,self.item],self.root)
if __name__=="__main__": unittest.main()
