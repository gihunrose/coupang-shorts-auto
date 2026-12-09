"""One-time installed-app OAuth, on a trusted local computer with browser.
Do not run in hosted CI; no tokens are printed or sent to GitHub.
"""
import argparse
import os
import json
from pathlib import Path
from youtube_private_upload import CHANNEL,SCOPES

def save_private(path,content):
    path.parent.mkdir(mode=0o700,exist_ok=True)
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f:
        f.write(content)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--client",default="private_state/youtube-client-secret.json")
    a=p.parse_args()
    root=Path.cwd().resolve()
    client=(root/a.client).resolve()
    if not client.is_relative_to(root/"private_state") or not client.is_file():
        p.error("Put installed app OAuth client JSON in private_state/")
    if "installed" not in json.loads(client.read_text(encoding="utf-8")):
        p.error("Desktop OAuth client required")
    target=root/"private_state/youtube-token.json"
    if target.exists():p.error("Existing credentials; do not overwrite")
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    flow=InstalledAppFlow.from_client_secrets_file(str(client),SCOPES)
    creds=flow.run_local_server(host="127.0.0.1",port=0,open_browser=True,access_type="offline",prompt="consent")
    if not creds.refresh_token or not creds.has_scopes(SCOPES):
        raise RuntimeError("Required permissions missing")
    api=build("youtube","v3",credentials=creds,cache_discovery=False)
    ids=[c["id"] for c in api.channels().list(part="id",mine=True).execute(num_retries=0)["items"]]
    if ids!=[CHANNEL]:raise RuntimeError("Incorrect or ambiguous channel; no credentials saved")
    save_private(target,creds.to_json())
    print("Authorized intended channel; credentials stored locally, no upload performed.")
if __name__=="__main__":main()
