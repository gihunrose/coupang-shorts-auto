"""Offline reference prioritization. No scraping or media copying.
Manual evidence ratings 0–100, null=unavailable. Missing metrics not imputed.
"""
import datetime as dt
import json
import math
from urllib.parse import urlsplit
WEIGHTS={"velocity":35,"outperformance":25,"audience_fit":20,"purchase_intent":15,"free_fit":5}
def rank(rows,now):
    if now.tzinfo is None:raise ValueError("Timezone required")
    result=[];seen=set()
    for r in rows:
        u=urlsplit(r["url"]); platform=r["platform"]
        if u.scheme!="https" or u.username or u.password or u.port or not ((platform=="youtube" and u.hostname in ("www.youtube.com","youtube.com") and u.path.startswith("/shorts/")) or (platform=="instagram" and u.hostname in ("www.instagram.com","instagram.com") and u.path.startswith("/reel/"))):raise ValueError("Invalid reference URL")
        key=(platform,u.path.rstrip("/"))
        if key in seen:continue
        seen.add(key)
        published=dt.datetime.fromisoformat(r["published_at"]); observed=dt.datetime.fromisoformat(r["observed_at"])
        if published.tzinfo is None or observed.tzinfo is None or not published<=observed<=now:raise ValueError("Invalid evidence time")
        age=(now-published).total_seconds()/86400
        if age>30:continue
        views=r.get("views");baseline=r.get("comparable_median_views")
        for n in (views,baseline):
            if n is not None and (type(n) not in (int,float) or not math.isfinite(n) or n<0):raise ValueError("Invalid view count")
        elapsed=(observed-published).total_seconds()/86400
        vpd=views/max(elapsed,1/24) if views is not None else None
        relative=views/baseline if views is not None and baseline and r.get("baseline_age_matched") is True else None
        grades=r.get("ratings",{})
        # Logarithmic editorial scale; compare within platform and similar publication age.
        scores={"velocity":min(100,20*math.log10(1+vpd)) if vpd is not None else None,"outperformance":min(100,25*math.log2(1+relative)) if relative is not None else None}
        for k in ("audience_fit","purchase_intent","free_fit"):
            v=grades.get(k)
            if v is not None and (type(v) not in (int,float) or not 0<=v<=100):raise ValueError("Invalid editorial score")
            scores[k]=v
        coverage=sum(WEIGHTS[k] for k,v in scores.items() if v is not None)
        score=sum(WEIGHTS[k]*v/100 for k,v in scores.items() if v is not None)
        result.append({**r,"age_days":round(age,2),"views_per_day_proxy":vpd,"relative_views":relative,"evidence_coverage_pct":coverage,"conservative_score":round(score,2),"observed_views_available":views is not None})
    return sorted(result,key=lambda r:(r["platform"],not r["observed_views_available"],r["age_days"]>7,-r["conservative_score"]))
if __name__=="__main__":
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument("file",type=Path);a=p.parse_args()
    print(json.dumps(rank(json.loads(a.file.read_text())["references"],dt.datetime.now(dt.timezone.utc)),ensure_ascii=False,indent=2))
