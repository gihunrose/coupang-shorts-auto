"""Register a confirmed public Reel; no network or posting.
Receipt is a reviewed record of a successful provider response, not API authentication.
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

SEOUL=ZoneInfo("Asia/Seoul")
CATEGORIES={"beauty","interior","parenting","everyday_life"}
def check(r, root, now=None):
    for key in ("public_reel_verified","affiliate_verified","product_verified","disclosure_verified","ai_label_verified","profile_cta_verified"):
        if r.get(key) is not True:
            raise ValueError("Missing review: "+key)
    if r.get("account_username")!="haru.moodpick" or r.get("publication_status")!="PUBLISHED":
        raise ValueError("Expected confirmed publication for haru.moodpick")
    pid=str(r.get("product_id",""))
    if not re.fullmatch(r"[0-9]{5,20}",pid) or r.get("category") not in CATEGORIES:
        raise ValueError("Invalid product ID or category")
    for key,limit in (("title",80),("product",140),("description",300)):
        if not isinstance(r.get(key),str) or not 0<len(r[key].strip())<=limit:
            raise ValueError("Invalid "+key)
    u=urlsplit(r["affiliate_url"])
    if u.scheme!="https" or u.netloc!="link.coupang.com" or not re.fullmatch(r"/a/[A-Za-z0-9_-]+/?",u.path) or u.query or u.fragment:
        raise ValueError("Original issued affiliate URL required")
    u=urlsplit(r["reel_url"])
    m=re.fullmatch(r"/reel/([A-Za-z0-9_-]{5,40})/?",u.path)
    if u.scheme!="https" or u.netloc!="www.instagram.com" or not m or u.query or u.fragment:
        raise ValueError("Canonical Instagram Reel permalink required")
    stamp=dt.datetime.fromisoformat(r["published_at"])
    now=now or dt.datetime.now(dt.timezone.utc)
    if stamp.tzinfo is None or stamp>now+dt.timedelta(minutes=2):
        raise ValueError("Confirmed publication timestamp required")
    row={k:r[k] for k in ("title","product","description","category","affiliate_url")}
    row.update(platform="instagram_reels",status="published",product_id=pid,reel_url="https://www.instagram.com/reel/"+m[1]+"/",published_at=stamp.astimezone(SEOUL).isoformat())
    image=r.get("image_url")
    if image:
        if r.get("image_rights_verified") is not True or r.get("image_type") not in ("authorized_product_photo","own_reel_preview") or not re.fullmatch(r"/reels/images/[A-Za-z0-9_-]+\.(jpg|jpeg|png|webp)",image):
            raise ValueError("Authorized local image required")
        base=(root/"shop/reels/images").resolve()
        p=(root/"shop"/image.lstrip("/")).resolve()
        if not p.is_relative_to(base) or not p.is_file():
            raise ValueError("Missing authorized image")
        row.update(image_url=image,image_type=r["image_type"],image_rights_verified=True)
    return row

def prepare(receipt,rows,root,now=None):
    row=check(receipt,root,now)
    matches=[x for x in rows if x["reel_url"]==row["reel_url"]]
    if matches:
        if len(matches)==1 and matches[0]==row:
            return rows,False
        raise ValueError("Conflicting receipt; reconcile manually")
    stamp=dt.datetime.fromisoformat(row["published_at"])
    if any(dt.datetime.fromisoformat(x["published_at"])>stamp for x in rows):
        raise ValueError("Out-of-order receipt; reconcile manually")
    return sorted([*rows,row],key=lambda x:dt.datetime.fromisoformat(x["published_at"]),reverse=True),True

def main():
    p=argparse.ArgumentParser()
    p.add_argument("receipt",type=Path)
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    catalog=root/"shop/reels/products.json"
    rows,changed=prepare(json.loads(a.receipt.read_text(encoding="utf-8")),json.loads(catalog.read_text(encoding="utf-8")),root)
    if a.apply and changed:
        catalog.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"valid":True,"changed":changed,"applied":a.apply and changed,"catalog_count":len(rows),"visible_max":10}))
if __name__=="__main__":
    main()
