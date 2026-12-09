import unittest
from shorts_package import metadata,DISCLOSURE
class PackageTest(unittest.TestCase):
    def setUp(self):
        self.i=dict(id="demo",product_id="123456789",seconds=7,title="[광고] 겨울옷 관리 #쇼츠",description="상품 소개",caption="겨울옷 보풀 정리",hashtags=["#쇼츠"],affiliate_url="https://link.coupang.com/a/example",rights_verified=True,product_verified=True,affiliate_verified=True,visual_review_passed=True,audio_review_passed=True)
    def test_default_private(self):
        m=metadata(self.i);self.assertEqual(m["privacyStatus"],"private");self.assertTrue(m["containsSyntheticMedia"]);self.assertFalse(m["selfDeclaredMadeForKids"])
    def test_disclosure(self):
        m=metadata(self.i);self.assertTrue(m["description"].startswith(DISCLOSURE));self.assertTrue(m["comment"].startswith(DISCLOSURE));self.assertIn("프로필",m["description"])
    def test_review(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,visual_review_passed=False))
    def test_title(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,title="광고 표시 없는 제목"))
    def test_link(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,affiliate_url="https://link.coupang.com.evil.test/a/x"))
    def test_duration(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,seconds=10))
if __name__=="__main__":unittest.main()
