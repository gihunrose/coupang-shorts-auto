"""Official Partners deeplink API only. Dry-run by default; requires approved API access.
Never visits affiliate URLs, accesses login sessions, or retries denied requests.
"""
import argparse
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener
from urllib.error import HTTPError
from coupang_catalog import HOST, authorization, NoRedirect

DEEPLINK = "/v2/providers/affiliate_open_api/apis/openapi/v1/deeplink"

def product_url(url):
    u=urlsplit(url)
    if u.scheme!="https" or u.netloc not in ("www.coupang.com","coupang.com") or u.fragment or not re.fullmatch(r"/vp/products/[0-9]+",u.path):
        raise ValueError("Expected canonical HTTPS Coupang product URL")
    return url

def affiliate_url(url):
    u=urlsplit(url)
    if u.scheme!="https" or u.netloc!="link.coupang.com" or u.query or u.fragment or not re.fullmatch(r"/a/[A-Za-z0-9_-]+/?",u.path):
        raise ValueError("Unexpected affiliate URL format; review response")
    return url

def generate(urls, live=False, approved=False):
    urls=[product_url(u) for u in urls]
    if not 1<=len(urls)<=2 or len(set(urls))!=len(urls):
        raise ValueError("Use one or two distinct product URLs")
    body={"coupangUrls":urls}
    if not live:
        return {"dry_run":True,"path":DEEPLINK,"body":body}
    if not approved:
        raise PermissionError("Confirmed official API permission required")
    access=os.environ.get("COUPANG_ACCESS_KEY")
    secret=os.environ.get("COUPANG_SECRET_KEY")
    if not access or not secret:
        raise RuntimeError("Approved Partners API credentials missing")
    req=Request(HOST+DEEPLINK,data=json.dumps(body).encode(),headers={"Authorization":authorization(access,secret,"POST",DEEPLINK,""),"Content-Type":"application/json","Accept":"application/json"},method="POST")
    try:
        with build_opener(NoRedirect()).open(req,timeout=25) as response:
            raw=response.read(1024*1024+1)
    except HTTPError as e:
        raise RuntimeError(f"Partners API HTTP {e.code}; stopped") from None
    if len(raw)>1024*1024: raise RuntimeError("Response too large")
    payload=json.loads(raw)
    if str(payload.get("rCode"))!="0": raise RuntimeError("Partners rejected request; no retry")
    data=payload.get("data")
    if not isinstance(data,list) or len(data)!=len(urls): raise ValueError("Unexpected response count")
    result={}
    for r in data:
        original=r.get("originalUrl")
        if original not in urls or original in result: raise ValueError("Response URL mismatch")
        result[original]=affiliate_url(r["shortenUrl"])
    return [{"product_url":u,"affiliate_url":result[u]} for u in urls]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("urls",nargs="+")
    p.add_argument("--live",action="store_true")
    p.add_argument("--confirmed-api-approval",action="store_true")
    a=p.parse_args()
    policy=json.loads(Path(__file__).with_name("production-policy.json").read_text())
    if a.live and policy.get("affiliate_api_enabled") is not True:
        p.error("API disabled in production policy; obtain official approval first")
    print(json.dumps(generate(a.urls,a.live,a.confirmed_api_approval),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
