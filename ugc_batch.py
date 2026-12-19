"""Generate up to 2 reviewed first-frame UGC concepts per Seoul calendar day.
No publication, paid fallback, remote image scraping, or automatic retry.
Run from the repository root on Linux/macOS with a private media folder.
"""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from free_video import hf, MIN_SECONDS, MAX_SECONDS, DEFAULT_SECONDS

SEOUL = ZoneInfo("Asia/Seoul")

def valid(item, root):
    for field in ("rights_verified", "product_verified", "affiliate_verified", "approved_for_generation"):
        if item.get(field) is not True:
            raise ValueError("Approval missing: " + field)
    ident = item.get("id", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", ident):
        raise ValueError("Invalid id")
    seconds = item.get("seconds", DEFAULT_SECONDS)
    if type(seconds) is not int or not MIN_SECONDS <= seconds <= MAX_SECONDS:
        raise ValueError("Duration must be 15–30 seconds")
    ref = (root / item["reference"]).resolve()
    if not ref.is_relative_to((root / "media").resolve()) or not ref.is_file() or ref.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
        raise ValueError("Reference must be an approved local image in media/")
    if ref.stat().st_size > 10*1024*1024:
        raise ValueError("Reference too large")
    link = urlsplit(item["affiliate_url"])
    if link.scheme != "https" or link.hostname != "link.coupang.com" or not link.path.strip("/") or link.username or link.password or link.port:
        raise ValueError("Expected a genuine issued Coupang short affiliate link; manually verify attribution")
    name = item["product_name"].strip()
    line = item["spoken_line"].strip()
    if not name or not line or len(name)>100 or len(line)>55:
        raise ValueError("Product name or spoken line invalid")
    prompt = (
        "Animate the supplied first frame into a realistic Korean smartphone UGC clip. "
        "Preserve the exact presenter, product shape, size, colors and components. "
        "Never invent parts or change the product. One continuous natural shot; subtle hand gesture, "
        "product held in frame, no fast camera motion, no cropping of the product. "
        "No fabricated testimonial, price, new text or logo. Korean speech, short and natural: "
        + line + " Product: " + name
    )
    return ident, seconds, ref, prompt

def media_check(path, expected):
    info = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],text=True))
    duration = float(info["format"]["duration"])
    video = next((s for s in info["streams"] if s["codec_type"]=="video"), None)
    audio = next((s for s in info["streams"] if s["codec_type"]=="audio"), None)
    if not MIN_SECONDS<=duration<=MAX_SECONDS or abs(duration-expected)>0.15 or not video or not audio or video["width"]*16!=video["height"]*9:
        raise ValueError("Media check failed: duration/aspect/audio")
    return {"duration":duration,"width":video["width"],"height":video["height"],"audio":audio["codec_name"]}

def run(queue, root, live=False):
    items = [valid(i,root) for i in queue]
    if len(items)>2 or len({i[0] for i in items}) != len(items):
        raise ValueError("At most two unique jobs per batch")
    if not live:
        print(json.dumps([{"id":i[0],"seconds":i[1],"reference_sha256":hashlib.sha256(i[2].read_bytes()).hexdigest()} for i in items]))
        return
    if not os.environ.get("HF_TOKEN"):
        raise RuntimeError("Missing HF_TOKEN")
    state = root/"private_state"
    out = root/"out"
    state.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    with (state/"batch.lock").open("a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ledger=state/"attempts.jsonl"
        records=[json.loads(x) for x in ledger.read_text().splitlines() if x.strip()] if ledger.exists() else []
        today=dt.datetime.now(SEOUL).date().isoformat()
        attempted={r["id"] for r in records if r["status"]=="attempted"}
        count=sum(r["status"]=="attempted" and r["date"]==today for r in records)
        def append(record):
            with ledger.open("a") as f:
                f.write(json.dumps(record,ensure_ascii=False)+"\n")
                f.flush()
                os.fsync(f.fileno())
        for ident, seconds, ref, prompt in items:
            if count>=2:
                print("Daily attempt limit reached")
                break
            target=out/(ident+".mp4")
            if ident in attempted or target.exists():
                print("Skipped existing/attempted id:",ident)
                continue
            # Reserve the attempt before network access; uncertain failures are not retried.
            append({"id":ident,"date":today,"status":"attempted"})
            count+=1
            attempted.add(ident)
            try:
                hf(seconds,prompt,target,reference=ref)
                meta=media_check(target,seconds)
                append({"id":ident,"date":today,"status":"review_required",**meta})
                print("Generated; verify actual product, Korean audio, and disclosure before publishing:",target)
            except Exception:
                target.unlink(missing_ok=True)
                append({"id":ident,"date":today,"status":"failed"})
                raise RuntimeError("Generation stopped; inspect failure privately; no retry") from None

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--queue",default="ugc_queue.json")
    p.add_argument("--live",action="store_true")
    p.add_argument("--confirm-free-account",action="store_true")
    a=p.parse_args()
    if a.live and not a.confirm_free_account:
        p.error("Check zero-price allowance, disable paid billing/overage, verify hosted-use terms")
    root=Path.cwd()
    run(json.loads(Path(a.queue).read_text(encoding="utf-8")),root,live=a.live)
