import unittest
from unittest.mock import patch,MagicMock
import json
from coupang_deeplink import generate
A="https://www.coupang.com/vp/products/8461715969"
B="https://www.coupang.com/vp/products/4947594003"
class DeeplinkTest(unittest.TestCase):
    def test_dry(self):
        with patch("coupang_deeplink.build_opener") as net:
            self.assertTrue(generate([A,B])["dry_run"])
            net.assert_not_called()
    def test_unapproved(self):
        with patch("coupang_deeplink.build_opener") as net:
            with self.assertRaises(PermissionError):generate([A],True)
            net.assert_not_called()
    def test_bad_host(self):
        with self.assertRaises(ValueError):generate(["https://coupang.com.example/vp/products/123"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):generate([A,A])
    def test_match(self):
        with patch.dict("os.environ",{"COUPANG_ACCESS_KEY":"test","COUPANG_SECRET_KEY":"test"}),patch("coupang_deeplink.build_opener") as net:
            net.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps({"rCode":"0","data":[{"originalUrl":A,"shortenUrl":"https://link.coupang.com/a/test"}]}).encode()
            self.assertEqual(generate([A],True,True)[0]["affiliate_url"],"https://link.coupang.com/a/test")
    def test_mismatch(self):
        with patch.dict("os.environ",{"COUPANG_ACCESS_KEY":"test","COUPANG_SECRET_KEY":"test"}),patch("coupang_deeplink.build_opener") as net:
            net.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps({"rCode":"0","data":[{"originalUrl":B,"shortenUrl":"https://link.coupang.com/a/test"}]}).encode()
            with self.assertRaises(ValueError):generate([A],True,True)
if __name__=="__main__":unittest.main()
