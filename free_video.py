"""Manual free-tier smoke test; no publishing, automatic retries or paid fallback."""
import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

MODEL = "agnes-video-2.5-flash"
ROOT = "https://apihub.agnes-ai.com"
SPACE = "Lightricks/LTX-2-3"
# Shorts production policy (production-policy.json, 2026-12-19): 15–30 seconds, default 22.
# The Instagram Reels workflow calls hf() directly with its own 5–8 s reels-policy.json duration.
MIN_SECONDS = 15
MAX_SECONDS = 30
DEFAULT_SECONDS = 22
PROMPT = ("Photorealistic vertical smartphone UGC concept, fictional Korean woman in her "
          "late 50s in an apartment, holding a generic unbranded LED magnifier nail clipper. "
          "She points to the lens and looks at the camera. Natural Korean speech: "
          "'손톱이 잘 안 보이면 돋보기와 조명 기능을 확인해 보세요.' "
          "No invented testimonial, price, logo or claims. Natural hands and skin.")
def payload(seconds, prompt):
    if type(seconds) is not int or not MIN_SECONDS <= seconds <= MAX_SECONDS:
        raise ValueError("Video length must be 15–30 seconds")
    return {"model": MODEL, "prompt": prompt, "seconds": str(seconds),
            "mode": "text", "size": "720P", "aspect_ratio": "9:16", "n": 1}

def agnes(seconds, prompt, target):
    import requests
    key = os.environ.get("AGNES_API_KEY")
    if not key:
        raise RuntimeError("AGNES_API_KEY missing")
    headers = {"Authorization": "Bearer " + key}
    r = requests.post(ROOT+"/v1/videos", headers=headers, json=payload(seconds,prompt),
                      timeout=30, allow_redirects=False)
    if r.status_code not in (200, 201, 202):
        raise RuntimeError("Agnes creation stopped, HTTP "+str(r.status_code))
    video_id = r.json()["video_id"]
    for _ in range(100):
        time.sleep(5)
        r = requests.get(ROOT+"/agnesapi", headers=headers, params={
            "video_id": video_id, "model_name": MODEL}, timeout=20, allow_redirects=False)
        if r.status_code != 200:
            raise RuntimeError("Polling stopped, HTTP "+str(r.status_code))
        info = r.json()
        if info["status"] == "failed":
            raise RuntimeError("Generation failed; do not resubmit automatically")
        if info["status"] == "completed":
            url = info["url"]
            if not url.startswith("https://"):
                raise RuntimeError("Expected HTTPS video URL")
            with requests.get(url, stream=True, timeout=60) as response:
                response.raise_for_status()
                with target.open("xb") as f:
                    total = 0
                    for chunk in response.iter_content(65536):
                        total += len(chunk)
                        if total > 100*1024*1024:
                            raise RuntimeError("File too large")
                        f.write(chunk)
            return
    raise RuntimeError("Task timed out; do not resubmit automatically")

def hf(seconds, prompt, target, reference=None):
    from huggingface_hub import HfApi
    from gradio_client import Client, handle_file
    key = os.environ.get("HF_TOKEN")
    if not key:
        raise RuntimeError("HF_TOKEN missing")
    quota = HfApi(token=key).get_zero_gpu_quota()
    if quota.remaining < 150 or quota.overquota_used not in (0, None):
        raise RuntimeError("Insufficient free quota or overquota usage; stop")
    import inspect
    auth_arg = "token" if "token" in inspect.signature(Client).parameters else "hf_token"
    c = Client(SPACE, **{auth_arg: key}, verbose=False)
    print("Gradio authentication argument:", auth_arg)
    schema = c.view_api(return_format="dict", print_info=False)
    endpoints = schema.get("named_endpoints", {})
    if "/generate_video" not in endpoints:
        raise RuntimeError("Expected API endpoint unavailable; inspect schema")
    params = endpoints["/generate_video"]["parameters"]
    names = [p["parameter_name"] for p in params]
    expected = ["input_image","prompt","duration","enhance_prompt","seed",
                "randomize_seed","height","width"]
    if names != expected:
        raise RuntimeError("Space API changed; no generation performed")
    # Use the official low-resolution portrait preset (512 x 768).
    image = handle_file(str(reference)) if reference is not None else None
    result = c.predict(image,prompt,float(seconds),False,42,True,768,512,
                       api_name="/generate_video")
    video = result[0] if isinstance(result,(tuple,list)) else result
    if isinstance(video,dict):
        video = video.get("video")
    if not video or not Path(video).is_file():
        raise RuntimeError("No generated video file")
    # The official portrait preset is 2:3. Center-crop to exact 9:16.
    subprocess.run(["ffmpeg","-v","error","-n","-i",str(video),"-map","0:v:0","-map","0:a:0?",
        "-vf","crop=432:768,setsar=1","-t",str(seconds),"-c:v","libx264","-pix_fmt","yuv420p",
        "-c:a","aac","-movflags","+faststart",str(target)],check=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--provider", choices=["agnes","hf"], required=True)
    p.add_argument("--seconds", type=int, default=DEFAULT_SECONDS)
    p.add_argument("--live", action="store_true")
    p.add_argument("--confirm-free-account", action="store_true",
                   help="Confirm current zero price, no paid billing/overage, permitted use")
    args=p.parse_args()
    plan=payload(args.seconds,PROMPT)
    if not args.live:
        print(json.dumps({"provider":args.provider,"dry_run":True,"request":plan},ensure_ascii=False))
        return
    if not args.confirm_free_account:
        p.error("Check free eligibility and disable billing/overage before enabling live")
    target=Path("media")/("test_"+args.provider+".mp4")
    target.parent.mkdir(exist_ok=True)
    if target.exists(): raise FileExistsError(target)
    try:
        (agnes if args.provider=="agnes" else hf)(args.seconds,PROMPT,target)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries",
            "format=duration","-of","default=nw=1:nk=1",str(target)],text=True))
        if not MIN_SECONDS <= duration <= MAX_SECONDS:
            raise RuntimeError("Generated duration outside 15–30 seconds")
        print("Concept only; human quality/product/rights review required:",target)
    except Exception:
        target.unlink(missing_ok=True)
        raise

if __name__=="__main__":
    main()
