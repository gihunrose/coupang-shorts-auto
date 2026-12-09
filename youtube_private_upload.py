"""Upload a reviewed package as PRIVATE using official YouTube Data API.
No public posting, scheduling, comments or automatic retry. Local OAuth only.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from shorts_package import DISCLOSURE,check
CHANNEL="UCBwscVfGn7qpMWpFdFmLXaQ"
SCOPES=["https://www.googleapis.com/auth/youtube.upload","https://www.googleapis.com/auth/youtube.readonly"]
def request_body(meta):
    if meta.get("privacyStatus")!="private" or meta.get("containsSyntheticMedia") is not True or meta.get("selfDeclaredMadeForKids") is not False or meta.get("publish_requires_review") is not True:
        raise ValueError("Private, synthetic-media disclosure and review required")
    if not meta["title"].startswith("[광고] ") or not meta["description"].startswith(DISCLOSURE):
        raise ValueError("Missing disclosure")
    return {"snippet":{"title":meta["title"],"description":meta["description"],"categoryId":"26","defaultLanguage":"ko"},
            "status":{"privacyStatus":"private","selfDeclaredMadeForKids":False,"containsSyntheticMedia":True}}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("package",type=Path)
    p.add_argument("--live",action="store_true")
    p.add_argument("--approve-sha256",default="")
    a=p.parse_args()
    pkg=a.package.resolve();root=Path.cwd().resolve()
    if not pkg.is_relative_to(root/"out"):p.error("Use a local package in out/")
    video=pkg/"video.mp4"
    meta=json.loads((pkg/"upload.json").read_text(encoding="utf-8"))
    body=request_body(meta);check(video,meta["seconds"],True)
    digest=hashlib.sha256(video.read_bytes()).hexdigest()
    package_digest=hashlib.sha256((digest+json.dumps(body,sort_keys=True,ensure_ascii=False)).encode()).hexdigest()
    if not a.live:
        print(json.dumps({"channel":CHANNEL,"package_sha256":package_digest,"request":body,"dry_run":True},ensure_ascii=False,indent=2));return
    if a.approve_sha256!=package_digest:p.error("Review exact video and metadata, then provide package approval hash")
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    token=root/"private_state"/"youtube-token.json"
    creds=Credentials.from_authorized_user_file(str(token),SCOPES)
    if creds.expired and creds.refresh_token:creds.refresh(Request())
    if not creds.valid or not creds.has_scopes(SCOPES):raise RuntimeError("Authorize required scopes first")
    api=build("youtube","v3",credentials=creds,cache_discovery=False)
    channels=api.channels().list(part="id",mine=True).execute(num_retries=0)["items"]
    if [c["id"] for c in channels]!=[CHANNEL]:raise RuntimeError("Wrong or ambiguous channel; stopped")
    import fcntl
    state=root/"private_state";state.mkdir(exist_ok=True)
    with (state/"youtube-upload.lock").open("a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        receipt=state/("youtube-upload-"+digest+".json")
        if receipt.exists():raise RuntimeError("Prior attempt exists; reconcile manually, no retry")
        with receipt.open("x") as f:
            json.dump({"state":"attempted","channel":CHANNEL,"package_sha256":package_digest},f);f.flush();os.fsync(f.fileno())
        req=api.videos().insert(part="snippet,status",body=body,media_body=MediaFileUpload(str(video),mimetype="video/mp4",resumable=True,chunksize=8*1024*1024))
        result=None
        while result is None:
            _,result=req.next_chunk(num_retries=0)
        record={"state":"uploaded_private","video_id":result["id"],"channel":CHANNEL,"package_sha256":package_digest}
        receipt.write_text(json.dumps(record))
        print(json.dumps(record))
if __name__=="__main__":main()
