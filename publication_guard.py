"""Read-only publication gate. History must be reconciled with current channel first."""
import datetime as dt
import json
import unicodedata
from pathlib import Path
from zoneinfo import ZoneInfo
SEOUL=ZoneInfo("Asia/Seoul")
DEFAULT_DAILY_LIMIT=2
# User instruction 2026-12-10: register the 08:41 short and still run the 19:30 slot (4 uploads that day).
DAILY_LIMIT_OVERRIDES={dt.date(2026,12,10):4}
def daily_limit(day):
    return DAILY_LIMIT_OVERRIDES.get(day,DEFAULT_DAILY_LIMIT)
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKC",str(s)).casefold() if c.isalnum())
def blockers(candidate, history, now=None):
    now=(now or dt.datetime.now(SEOUL)).astimezone(SEOUL)
    if not candidate.get("product_id") or not candidate.get("product") or not candidate.get("category"):
        return ["missing product id, name or category"]
    valid=[]
    for row in history:
        if row.get("status") not in ("published","reported_public_in_handover"):
            continue
        t=dt.datetime.fromisoformat(row["published_at"]).astimezone(SEOUL)
        if t<=now:
            valid.append((t,row))
    valid.sort(key=lambda p:p[0],reverse=True)
    reasons=[]
    if sum(t.date()==now.date() for t,r in valid)>=daily_limit(now.date()):
        reasons.append("Daily publication limit reached")
    for t,r in valid:
        if now-t<dt.timedelta(days=30) and ((r.get("product_id") and str(r["product_id"])==str(candidate["product_id"])) or norm(r.get("product",""))==norm(candidate["product"])):
            reasons.append("Same product within 30 days")
            break
    if valid and norm(valid[0][1].get("category",""))==norm(candidate["category"]):
        reasons.append("Consecutive category repetition")
    if candidate.get("hook_pattern") and sum(r.get("hook_pattern")==candidate["hook_pattern"] for _,r in valid[:2])>0:
        reasons.append("Hook repeated within last two publications")
    if candidate.get("episode") is not None and any(r.get("episode") is not None and str(r["episode"])==str(candidate["episode"]) for _,r in valid):
        reasons.append("Episode number already used")
    return reasons
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("candidate")
    p.add_argument("--history",default="publication-history.json")
    a=p.parse_args()
    reasons=blockers(json.loads(Path(a.candidate).read_text()),json.loads(Path(a.history).read_text()))
    print(json.dumps({"eligible_for_review":not reasons,"blockers":reasons},ensure_ascii=False))
    raise SystemExit(bool(reasons))
