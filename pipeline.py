"""Local orchestration: plan by default, render verified queue only with explicit live flag.
No public publication or paid fallback. Durable state is local, not ephemeral CI.
"""
import argparse
import datetime as dt
import json
import os
import re
from pathlib import Path
from publication_guard import blockers,SEOUL
from ugc_batch import valid,run,media_check
from shorts_package import build

def plan(candidates,history,root,now=None):
    now=now or dt.datetime.now(SEOUL)
    output=[]
    for c in candidates:
        r=[]
        for k in ("affiliate_verified","product_verified","rights_verified","approved_for_generation"):
            if c.get(k) is not True:r.append(k)
        if type(c.get("episode")) is not int or not 1<=c["episode"]<=999:r.append("episode_number_missing")
        if not c.get("reference"):r.append("authorized_reference_missing")
        else:
            try:valid({**c,"product_name":c["product"]},root)
            except (ValueError,KeyError,TypeError):r.append("invalid_generation_input")
        publish=blockers(c,history,now)
        output.append({"id":c["id"],"generation_ready":not r,"generation_blockers":r,"publication_blockers":publish})
    return output
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--queue",default="research/next-production.json")
    p.add_argument("--generate",action="store_true")
    p.add_argument("--confirmed-free-and-commercial-terms",action="store_true")
    p.add_argument("--package",type=Path)
    a=p.parse_args()
    root=Path.cwd().resolve()
    policy=json.loads((root/"production-policy.json").read_text())
    if policy.get("paid_generation") is not False or policy.get("auto_publish") is not False:
        p.error("Free-only, no unattended public posting")
    if a.package:
        item=json.loads(a.package.read_text())
        # A generated file lives in out/; move a verified copy into private media/.
        import hashlib,shutil
        ident=item["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",ident):p.error("Invalid id")
        source=root/"out"/(ident+".mp4")
        if not source.is_file():p.error("Generated file missing")
        if hashlib.sha256(source.read_bytes()).hexdigest()!=item.get("reviewed_video_sha256"):
            p.error("Exact generated video review hash required")
        dest=root/"media"/(ident+".mp4")
        dest.parent.mkdir(exist_ok=True)
        if dest.exists():p.error("Private media destination already exists; reconcile locally")
        shutil.copyfile(source,dest)
        print(build({**item,"source":str(dest.relative_to(root))},root))
        return
    candidates=json.loads((root/a.queue).read_text())["candidates"]
    history=json.loads((root/"publication-history.json").read_text())
    status=plan(candidates,history,root)
    print(json.dumps({"affiliate_api_enabled":policy.get("affiliate_api_enabled"),"daily_target":policy["daily_target"],"duration_min":policy["duration_min"],"duration_max":policy["duration_max"],"duration_default":policy["duration_default"],"episode_numbering":bool(policy.get("episode_numbering",{}).get("enabled")),"candidates":status},ensure_ascii=False,indent=2))
    if a.generate:
        if not a.confirmed_free_and_commercial_terms:p.error("Confirm current free allowance and commercial use terms")
        eligible=[{**c,"product_name":c["product"]} for c,s in zip(candidates,status) if s["generation_ready"]]
        if eligible:run(eligible[:2],root,live=True)
        else:print("No eligible product; no network request")
if __name__=="__main__":main()
