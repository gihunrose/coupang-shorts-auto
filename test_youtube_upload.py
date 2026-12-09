import tempfile
import unittest
from pathlib import Path
from shorts_package import DISCLOSURE
from youtube_private_upload import request_body
from youtube_authorize import save_private
class UploadTests(unittest.TestCase):
    def setUp(self):
        self.meta=dict(title="[광고] 테스트",description=DISCLOSURE,privacyStatus="private",containsSyntheticMedia=True,selfDeclaredMadeForKids=False,publish_requires_review=True)
    def test_private(self):
        self.assertEqual(request_body(self.meta)["status"]["privacyStatus"],"private")
    def test_public_rejected(self):
        with self.assertRaises(ValueError):request_body(dict(self.meta,privacyStatus="public"))
    def test_ai_rejected(self):
        with self.assertRaises(ValueError):request_body(dict(self.meta,containsSyntheticMedia=False))
    def test_ad_rejected(self):
        with self.assertRaises(ValueError):request_body(dict(self.meta,description="no disclosure"))
    def test_credentials_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"private"/"token.json"
            save_private(p,"fixture")
            self.assertEqual(p.stat().st_mode&0o777,0o600)
            with self.assertRaises(FileExistsError):save_private(p,"different")
if __name__=="__main__":unittest.main()
