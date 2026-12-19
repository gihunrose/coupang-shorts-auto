"""Import a reviewed public-video receipt; no uploading or network access.
Run in a clean git checkout and commit BOTH JSON files together.
The receipt records human confirmation, not an API proof of publication.
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from publication_guard import blockers, SEOUL

# Fields that identify a recorded publication; display-only fields (e.g. short_title) are not compared.
CORE=("product_id","video_id","published_at","title","product","category","description","hook_pattern","affiliate_url","image_type","image_rights_verified","image_url","status","episode")
DISCLOSURE="이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
def checked(receipt,root):
    for k in ("public_video_verified","affiliate_verified","product_verified","disclosure_verified","ai_label_verified","profile_cta_verified"):
        if receipt.get(k) is not True:
            raise ValueError("Missing review: "+k)
    for k,limit in (("title",80),("product",140),("category",40),("description",300),("hook_pattern",80)):
        if not isinstance(receipt.get(k),str) or not 0<len(receipt[k].strip())<=limit:
            raise ValueError("Missing/invalid "+k)
    pid=str(receipt.get("product_id",""))
    vid=receipt.get("video_id","")
    if not re.fullmatch(r"[0-9]{5,20}",pid) or not re.fullmatch(r"[A-Za-z0-9_-]{11}",vid):
        raise ValueError("Invalid product or video id")
    u=urlsplit(receipt["affiliate_url"])
    if u.scheme!="https" or u.netloc!="link.coupang.com" or not re.fullmatch(r"/a/[A-Za-z0-9_-]+/?",u.path) or u.query or u.fragment:
        raise ValueError("Expected original issued affiliate link")
    t=dt.datetime.fromisoformat(receipt["published_at"])
    if t.tzinfo is None or t>dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=2):
        raise ValueError("Expected confirmed publication timestamp")
    short_title=receipt.get("short_title")
    if short_title is not None and (not isinstance(short_title,str) or not 0<len(short_title.strip())<=40 or "\n" in short_title):
        raise ValueError("Invalid short_title")
    # Unique episode number (#01, #19, ...): must be stated on the receipt and appear in the title.
    episode=receipt.get("episode")
    if not isinstance(episode,int) or isinstance(episode,bool) or not 1<=episode<=999:
        raise ValueError("Episode number required (1–999)")
    label=f"#{episode:02d}"
    if label not in receipt["title"]:
        raise ValueError("Title must include the episode number "+label)
    image=receipt.get("image_url")
    if image:
        if receipt.get("image_rights_verified") is not True or not re.fullmatch(r"images/[A-Za-z0-9_-]+\.(jpg|jpeg|png|webp)",image):
            raise ValueError("Authorized local photo required")
        p=(root/"shop"/image).resolve()
        if not p.is_relative_to((root/"shop/images").resolve()) or not p.is_file():
            raise ValueError("Missing authorized photo")
    price=receipt.get("price")
    if price is not None and (not isinstance(price,int) or isinstance(price,bool) or not 0<price<=10000000):
        raise ValueError("Invalid price")
    row=dict(product_id=pid,video_id=vid,published_at=t.astimezone(SEOUL).isoformat(),title=receipt["title"],product=receipt["product"],category=receipt["category"],description=receipt["description"],hook_pattern=receipt["hook_pattern"],affiliate_url=receipt["affiliate_url"],image_type="authorized_product_photo" if image else "video_preview",image_rights_verified=bool(image),image_url=image or "https://i.ytimg.com/vi/"+vid+"/hqdefault.jpg",status="published",episode=episode)
    if price is not None:
        row["price"]=price
    # Optional display-only short title for the 2-3 column grid card; the frontend derives one when absent.
    if isinstance(short_title,str) and short_title.strip():
        row["short_title"]=short_title.strip()
    return row
ACK_FILE="guard-exceptions.json"
def prepare(receipt,catalog,history,root,ack_category_repeat=None):
    row=checked(receipt,root)
    existing=[x for x in catalog if x["video_id"]==row["video_id"]]
    h=[x for x in history if x["video_id"]==row["video_id"]]
    if existing or h:
        if len(existing)==len(h)==1 and all(existing[0].get(k)==row.get(k) for k in CORE) and all(h[0].get(k)==row[k] for k in ("video_id","product_id","published_at","product","category","hook_pattern","status","episode")):
            return catalog,history,False,[]
        raise ValueError("Existing video conflicts or incomplete history; reconcile manually")
    for x in [*catalog,*history]:
        if x.get("episode") is not None and str(x.get("episode"))==str(row["episode"]) and x.get("video_id")!=row["video_id"]:
            raise ValueError("Episode number already used")
    stamp=dt.datetime.fromisoformat(row["published_at"])
    # Reject backdated receipt if a later publication is already recorded.
    if any(dt.datetime.fromisoformat(r["published_at"])>stamp for r in history):
        raise ValueError("Out-of-order receipt; reconcile chronological history")
    issues=blockers(row,history,stamp)
    acked=[]
    if ack_category_repeat:
        # Explicit, recorded exception for one named blocker only; every other blocker still applies.
        if "Consecutive category repetition" not in issues:
            raise ValueError("--ack-category-repeat given but that blocker is not present")
        issues=[i for i in issues if i!="Consecutive category repetition"]
        acked=[{"video_id":row["video_id"],"product_id":row["product_id"],"category":row["category"],"published_at":row["published_at"],"blocker":"Consecutive category repetition","reason":ack_category_repeat}]
    if issues: raise ValueError("; ".join(issues))
    hrow={k:row[k] for k in ("video_id","product_id","published_at","product","category","hook_pattern","status","episode")}
    return sorted([*catalog,row],key=lambda r:dt.datetime.fromisoformat(r["published_at"]),reverse=True),[*history,hrow],True,acked

def main():
    p=argparse.ArgumentParser()
    p.add_argument("receipt",type=Path)
    p.add_argument("--apply",action="store_true")
    p.add_argument("--ack-category-repeat",default=None,metavar="REASON",help="Record an explicit exception for the consecutive-category blocker, with the reason")
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    cp=root/"shop/products.json"; hp=root/"publication-history.json"
    c,h,changed,acked=prepare(json.loads(a.receipt.read_text(encoding="utf-8")),json.loads(cp.read_text(encoding="utf-8")),json.loads(hp.read_text(encoding="utf-8")),root,a.ack_category_repeat)
    if a.apply and changed:
        if acked:
            ap=root/ACK_FILE
            prev=json.loads(ap.read_text(encoding="utf-8")) if ap.exists() else []
            ap.write_text(json.dumps([*prev,*acked],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        # Atomicity at Git commit level: both files must be committed together.
        cp.write_text(json.dumps(c,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        hp.write_text(json.dumps(h,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"valid":True,"changed":changed,"applied":a.apply and changed,"catalog_count":len(c),"visible_max":10,"acked":acked},ensure_ascii=False))
if __name__=="__main__":main()
