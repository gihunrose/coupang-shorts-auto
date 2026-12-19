import datetime as dt
import tempfile
import unittest
from pathlib import Path
from pipeline import plan
class PipelineTest(unittest.TestCase):
    def test_missing_reference_and_reviews(self):
        with tempfile.TemporaryDirectory() as d:
            c=dict(id="shorts-003",product="sample",product_id="12345",category="home")
            r=plan([c],[],Path(d))[0]
            self.assertFalse(r["generation_ready"])
            self.assertIn("authorized_reference_missing",r["generation_blockers"])
            self.assertIn("episode_number_missing",r["generation_blockers"])
            self.assertNotIn("episode_number_missing",plan([dict(c,episode=20)],[],Path(d))[0]["generation_blockers"])
    def test_today_limit(self):
        from publication_guard import SEOUL
        now=dt.datetime(2026,12,10,6,tzinfo=SEOUL)
        h=[dict(published_at=f"2026-12-10T0{i}:00:00+09:00",product=f"old{i}",category="old" if i==4 else "other",status="published") for i in (1,2,3,4)]
        with tempfile.TemporaryDirectory() as d:
            r=plan([dict(id="x",product="new",product_id="12345",category="home")],h,Path(d),now)[0]
            self.assertIn("Daily publication limit reached",r["publication_blockers"])
if __name__=="__main__":unittest.main()
