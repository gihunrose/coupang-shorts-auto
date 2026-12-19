import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path.cwd().resolve()
MIN_SECONDS=15
MAX_SECONDS=30
def probe(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],text=True))
def validate(item):
    for key in ("approved","rights_verified","product_verified","affiliate_verified"):
        if item.get(key) is not True: raise ValueError("Missing approval: "+key)
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",item["id"]): raise ValueError("Invalid id")
    t=float(item["seconds"])
    if not MIN_SECONDS<=t<=MAX_SECONDS: raise ValueError("Duration must be 15–30 seconds")
    p=(ROOT/item["source"]).resolve()
    if not p.is_relative_to(ROOT/"media") or not p.is_file(): raise ValueError("Source must be inside media/")
    if probe(p)<t: raise ValueError("Source is too short")
    return p,t
def render(item):
    p,t=validate(item)
    out=ROOT/"out"
    out.mkdir(exist_ok=True)
    target=out/(item["id"]+".mp4")
    if target.exists(): raise FileExistsError(target)
    with tempfile.TemporaryDirectory() as d:
        label=Path(d)/"label.txt"
        label.write_text("쿠팡 파트너스 활동으로 수수료를 제공받습니다"+(" | AI 생성" if item.get("synthetic") else ""),encoding="utf-8")
        vf="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,drawtext=font=Noto Sans CJK KR:textfile="+str(label)+":fontsize=30:fontcolor=white:box=1:boxcolor=black@0.85:boxborderw=12:x=(w-tw)/2:y=120"
        subprocess.run(["ffmpeg","-v","error","-n","-i",str(p),"-t",str(t),"-map","0:v:0","-map","0:a:0?","-vf",vf,"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(target)],check=True)
        if not MIN_SECONDS<=probe(target)<=MAX_SECONDS:
            target.unlink()
            raise ValueError("Rendered length is outside 15–30 seconds")
    print(target)
if __name__=="__main__":
    q=Path(sys.argv[1] if len(sys.argv)>1 else "queue.json")
    if not q.exists(): print("No private input queue; no production")
    else:
        for item in [i for i in json.loads(q.read_text()) if i.get("approved")][:2]: render(item)
