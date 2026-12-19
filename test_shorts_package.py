import json
import unittest
from pathlib import Path
from shorts_package import metadata,DISCLOSURE,MIN_SECONDS,MAX_SECONDS,HOOK_SECONDS,CTA_SECONDS
import free_video, ugc, ugc_batch
class PackageTest(unittest.TestCase):
    def setUp(self):
        self.i=dict(id="demo",episode=20,product_id="123456789",seconds=22,title="[광고] #20 겨울옷 관리 #쇼츠",description="상품 소개",caption="겨울옷 보풀 정리",hashtags=["#쇼츠"],affiliate_url="https://link.coupang.com/a/example",rights_verified=True,product_verified=True,affiliate_verified=True,visual_review_passed=True,audio_review_passed=True)
    def test_default_private(self):
        m=metadata(self.i);self.assertEqual(m["privacyStatus"],"private");self.assertTrue(m["containsSyntheticMedia"]);self.assertFalse(m["selfDeclaredMadeForKids"])
    def test_disclosure(self):
        m=metadata(self.i);self.assertTrue(m["description"].startswith(DISCLOSURE));self.assertTrue(m["comment"].startswith(DISCLOSURE));self.assertIn("프로필",m["description"])
    def test_episode_and_structure(self):
        m=metadata(self.i);self.assertEqual(m["episode"],20);self.assertEqual(m["episode_label"],"#20")
        self.assertEqual(m["structure"],{"hook_seconds":3,"demo_seconds":16,"cta_seconds":3})
        self.assertIn("영상 번호: #20",m["description"]);self.assertIn("영상 번호: #20",m["comment"])
    def test_review(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,visual_review_passed=False))
    def test_title(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,title="광고 표시 없는 제목"))
        with self.assertRaises(ValueError):metadata(dict(self.i,title="[광고] 겨울옷 관리"))
        with self.assertRaises(ValueError):metadata(dict(self.i,title="[광고] #19 겨울옷 관리"))
        with self.assertRaises(ValueError):metadata(dict(self.i,title="[광고] #20 "+"가"*40))
    def test_episode_required(self):
        item=dict(self.i);item.pop("episode")
        with self.assertRaises(ValueError):metadata(item)
        for bad in (0,1000,"20",True):
            with self.assertRaises(ValueError):metadata(dict(self.i,episode=bad))
    def test_link(self):
        with self.assertRaises(ValueError):metadata(dict(self.i,affiliate_url="https://link.coupang.com.evil.test/a/x"))
    def test_duration(self):
        for bad in (10,14,31):
            with self.assertRaises(ValueError):metadata(dict(self.i,seconds=bad))
        self.assertEqual(metadata(dict(self.i,seconds=15))["seconds"],15)
        self.assertEqual(metadata(dict(self.i,seconds=30))["seconds"],30)
    def test_policy_consistency(self):
        p=json.loads(Path("production-policy.json").read_text(encoding="utf-8"))
        self.assertEqual((p["duration_min"],p["duration_max"],p["duration_default"]),(15,30,22))
        self.assertEqual((MIN_SECONDS,MAX_SECONDS),(p["duration_min"],p["duration_max"]))
        self.assertEqual((free_video.MIN_SECONDS,free_video.MAX_SECONDS,free_video.DEFAULT_SECONDS),(15,30,22))
        self.assertEqual((ugc.MIN_SECONDS,ugc.MAX_SECONDS),(15,30))
        self.assertEqual((ugc_batch.MIN_SECONDS,ugc_batch.MAX_SECONDS,ugc_batch.DEFAULT_SECONDS),(15,30,22))
        self.assertEqual((p["video_structure"]["hook_seconds"],p["video_structure"]["demo_seconds"],p["video_structure"]["cta_seconds"]),(HOOK_SECONDS,[10,20],CTA_SECONDS))
        self.assertEqual(p["preferred_price_krw"],[30000,150000])
        self.assertEqual(p["approval_phase_price_preference_krw"],[30000,150000])
        self.assertTrue(p["episode_numbering"]["enabled"]);self.assertEqual(p["episode_numbering"]["format"],"#NN")
        self.assertEqual(p["youtube_channel"]["url"],"https://www.youtube.com/@harumoodpick_kr")
if __name__=="__main__":unittest.main()
