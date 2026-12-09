import datetime as dt
import unittest
from unittest.mock import patch
from coupang_catalog import authorization, search, SEARCH

class CatalogTests(unittest.TestCase):
    def test_sign(self):
        t=dt.datetime(2026,12,10,tzinfo=dt.timezone.utc)
        s=authorization("example","secret","GET",SEARCH,"keyword=test",t)
        import hashlib,hmac
        expected=hmac.new(b"secret",("261210T000000ZGET"+SEARCH+"keyword=test").encode(),hashlib.sha256).hexdigest()
        self.assertTrue(s.endswith("signature="+expected))
    def test_dry_run(self):
        with patch("coupang_catalog.build_opener") as net:
            self.assertTrue(search("수납함",2)["dry_run"])
            net.assert_not_called()
    def test_limit(self):
        with self.assertRaises(ValueError): search("test",6)
    def test_missing_key(self):
        with patch.dict("os.environ",{},clear=True):
            with self.assertRaises(RuntimeError): search("test",2,True)
if __name__=="__main__": unittest.main()
