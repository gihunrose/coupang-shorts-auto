import unittest,datetime as dt,tempfile
from pathlib import Path
from register_product import prepare
class ReceiptTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.r=dict(title="샘플",product="샘플 상품",product_id="123456789",category="주방",description="테스트",hook_pattern="demo",video_id="abcdefghijk",published_at="2026-12-10T05:00:00+09:00",affiliate_url="https://link.coupang.com/a/example",public_video_verified=True,affiliate_verified=True,product_verified=True,disclosure_verified=True,ai_label_verified=True,profile_cta_verified=True)
    def test_add(self):
        c,h,ch=prepare(self.r,[],[],self.root);self.assertTrue(ch);self.assertEqual(len(c),1);self.assertEqual(h[0]["video_id"],c[0]["video_id"])
    def test_idempotent(self):
        c,h,_=prepare(self.r,[],[],self.root);self.assertFalse(prepare(self.r,c,h,self.root)[2])
    def test_pending(self):
        with self.assertRaises(ValueError):prepare(dict(self.r,public_video_verified=False),[],[],self.root)
    def test_bad_link(self):
        with self.assertRaises(ValueError):prepare(dict(self.r,affiliate_url="https://www.coupang.com/vp/products/123456789"),[],[],self.root)
    def test_photo(self):
        with self.assertRaises(ValueError):prepare(dict(self.r,image_url="images/test.jpg",image_rights_verified=True),[],[],self.root)
    def test_daily(self):
        h=[dict(video_id=f"1234567890{c}",product_id=str(11111+i),product=f"P{i}",category="정리",status="published",published_at=f"2026-12-10T04:0{i}:00+09:00") for i,c in enumerate("abcd",start=1)]
        with self.assertRaisesRegex(ValueError,"Daily publication limit"):prepare(self.r,[],h,self.root)
    def test_short_title(self):
        r=dict(self.r,short_title="충전식 손난로");c,h,ch=prepare(r,[],[],self.root);self.assertTrue(ch);self.assertEqual(c[0]["short_title"],"충전식 손난로")
        self.assertFalse(prepare(r,c,h,self.root)[2])
        # A catalog row carrying only a display short_title is still the same publication.
        c2=[dict(c[0])];c2[0].pop("short_title")
        self.assertFalse(prepare(self.r,c2,h,self.root)[2])
        with self.assertRaises(ValueError):prepare(dict(self.r,short_title="가"*41),[],[],self.root)
        with self.assertRaises(ValueError):prepare(dict(self.r,short_title="   "),[],[],self.root)
    def test_conflict(self):
        c,h,_=prepare(self.r,[],[],self.root)
        with self.assertRaises(ValueError):prepare(dict(self.r,title="다른 제목"),c,h,self.root)
if __name__=="__main__":unittest.main()
