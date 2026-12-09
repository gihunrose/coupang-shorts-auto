"""One official Partners API search, no scraping or automatic retries.
Results are candidates, not approved generation inputs. Keep output local.
"""
import argparse
import datetime as dt
import hashlib
import hmac
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError

HOST = "https://api-gateway.coupang.com"
SEARCH = "/v2/providers/affiliate_open_api/apis/openapi/products/search"

def authorization(access, secret, method, path, query, now=None):
    stamp = (now or dt.datetime.now(dt.timezone.utc)).strftime("%y%m%dT%H%M%SZ")
    message = stamp + method + path + query
    signature = hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()
    return f"CEA algorithm=HmacSHA256, access-key={access}, signed-date={stamp}, signature={signature}"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def search(keyword, limit, live=False):
    keyword = keyword.strip()
    if not keyword or len(keyword)>50 or not 1<=limit<=5:
        raise ValueError("Expected keyword and limit 1–5")
    query=urlencode({"keyword":keyword,"limit":limit})
    if not live:
        return {"dry_run":True,"method":"GET","path":SEARCH,"query":query}
    access=os.environ.get("COUPANG_ACCESS_KEY")
    secret=os.environ.get("COUPANG_SECRET_KEY")
    if not access or not secret:
        raise RuntimeError("Both Partners API keys required")
    req=Request(HOST+SEARCH+"?"+query,headers={"Authorization":authorization(access,secret,"GET",SEARCH,query),"Accept":"application/json"},method="GET")
    try:
        with build_opener(NoRedirect()).open(req,timeout=25) as response:
            raw=response.read(2*1024*1024+1)
    except HTTPError as e:
        raise RuntimeError(f"Partners API HTTP {e.code}; stopped, no retries") from None
    if len(raw)>2*1024*1024:
        raise RuntimeError("Response too large")
    body=json.loads(raw)
    if str(body.get("rCode"))!="0":
        raise RuntimeError("Partners API rejected request; stopped")
    data=body.get("data",{}).get("productData",[])
    if not isinstance(data,list):
        raise RuntimeError("Unexpected result schema")
    return [{"product_id":p.get("productId"),"product_name":p.get("productName"),
             "price_snapshot_krw":p.get("productPrice"),"product_image_url":p.get("productImage"),
             "affiliate_url":p.get("productUrl"),"retrieved_at":dt.datetime.now(dt.timezone.utc).isoformat(),
             "rights_verified":False,"product_verified":False,"affiliate_verified":False,
             "approved_for_generation":False} for p in data[:limit] if isinstance(p,dict)]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("keyword")
    p.add_argument("--limit",type=int,default=3)
    p.add_argument("--live",action="store_true")
    a=p.parse_args()
    if a.live and json.loads(Path(__file__).with_name("production-policy.json").read_text()).get("affiliate_api_enabled") is not True:
        p.error("API disabled until credentials and official access are verified")
    data=search(a.keyword,a.limit,a.live)
    if not a.live:
        print(json.dumps(data,ensure_ascii=False))
        return
    directory=Path("private_state")
    directory.mkdir(exist_ok=True)
    path=directory/("candidates_"+dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    with path.open("x",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    print("Candidate count:",len(data),"; private file:",path)
if __name__=="__main__":
    main()
