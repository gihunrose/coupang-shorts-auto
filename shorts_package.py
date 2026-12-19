"""Create reviewed upload-ready Shorts package; no network or publishing."""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

DISCLOSURE="이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
PROFILE="프로필 링크에서 상품 확인"
# Shorts production policy (production-policy.json, 2026-12-19): 15–30 seconds, default 22,
# 3-second hook -> 10–20 second problem-solving/comparison demo -> 3-second CTA.
MIN_SECONDS=15
MAX_SECONDS=30
HOOK_SECONDS=3
CTA_SECONDS=3

def metadata(item):
    for k in ("rights_verified","product_verified","affiliate_verified","visual_review_passed","audio_review_passed"):
        if item.get(k) is not True:
            raise ValueError("Missing review: "+k)
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",item["id"]):
        raise ValueError("Invalid id")
    if not re.fullmatch(r"[0-9]{5,20}",str(item["product_id"])):
        raise ValueError("Invalid product id")
    s=item["seconds"]
    if type(s) is not int or not MIN_SECONDS<=s<=MAX_SECONDS:
        raise ValueError("Invalid duration: 15–30 seconds required")
    episode=item.get("episode")
    if type(episode) is not int or not 1<=episode<=999:
        raise ValueError("Episode number required (1–999)")
    label=f"#{episode:02d}"
    u=urlsplit(item["affiliate_url"])
    if u.scheme!="https" or u.netloc!="link.coupang.com" or not re.fullmatch(r"/a/[A-Za-z0-9_-]+/?",u.path) or u.query or u.fragment:
        raise ValueError("Original issued affiliate link required")
    title=item["title"].strip()
    if not title.startswith("[광고] "+label+" ") or len(title)>40:
        raise ValueError("Title must start [광고] #NN (matching episode), maximum 40 characters")
    desc=item["description"].strip()
    if not desc or len(desc)>250:
        raise ValueError("Missing or invalid description")
    caption=item["caption"].strip()
    if not caption or len(caption)>24 or "\n" in caption or "\r" in caption:
        raise ValueError("Caption must be one short line")
    tags=item.get("hashtags",[])
    if not isinstance(tags,list) or len(tags)>5 or any(not re.fullmatch(r"#[가-힣A-Za-z0-9_]{1,25}",t) for t in tags):
        raise ValueError("Invalid hashtags")
    return {"title":title,"description":DISCLOSURE+"\n"+desc+"\n영상 번호: "+label+"\n제품은 채널 프로필 링크에서 확인하세요.\n제휴 링크: "+item["affiliate_url"]+"\n"+" ".join(tags),
            "comment":DISCLOSURE+"\n영상 번호: "+label+"\n제품 확인: "+item["affiliate_url"]+"\n채널 프로필에서 클릭할 수 있습니다.",
            "privacyStatus":"private","selfDeclaredMadeForKids":False,"containsSyntheticMedia":True,
            "product_id":str(item["product_id"]),"affiliate_url":item["affiliate_url"],"seconds":s,
            "episode":episode,"episode_label":label,
            "structure":{"hook_seconds":HOOK_SECONDS,"demo_seconds":s-HOOK_SECONDS-CTA_SECONDS,"cta_seconds":CTA_SECONDS},
            "publish_requires_review":True}

def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],text=True))
def check(path,seconds,final=False):
    p=probe(path); v=next((s for s in p["streams"] if s["codec_type"]=="video"),None)
    a=next((s for s in p["streams"] if s["codec_type"]=="audio"),None)
    duration=float(p["format"]["duration"])
    if not v or not a or abs(duration-seconds)>0.15: raise ValueError("Duration or audio invalid")
    if v["width"]*16!=v["height"]*9: raise ValueError("Expected 9:16 source")
    if final and (v["width"],v["height"],v["codec_name"],a["codec_name"])!=(1080,1920,"h264","aac"):
        raise ValueError("Final format invalid")

def build(item,root):
    info=metadata(item)
    source=(root/item["source"]).resolve()
    if not source.is_relative_to((root/"media").resolve()) or not source.is_file():
        raise ValueError("Expected private media/ input")
    seconds=info["seconds"]
    check(source,seconds)
    target=root/"out"/(item["id"]+"_package")
    if target.exists(): raise FileExistsError(target)
    target.parent.mkdir(exist_ok=True)
    # Use text files with expansion disabled; no interpolation of user text into filters.
    with tempfile.TemporaryDirectory(dir=target.parent,prefix="package-") as td:
        temp=Path(td)
        for name,txt in {"label":"광고 · 쿠팡 파트너스 수수료 제공받음\nAI 생성 영상","caption":item["caption"],"cta":PROFILE}.items():
            (temp/(name+".txt")).write_text(txt,encoding="utf-8")
        def draw(name,size,y,enable=""):
            return ("drawtext=font=Noto Sans CJK KR:textfile="+name+".txt:expansion=none:fontsize="+str(size)+
                    ":fontcolor=white:box=1:boxcolor=black@0.85:boxborderw=18:x=(w-tw)/2:y="+str(y)+enable)
        vf="scale=1080:1920,setsar=1,fps=30,"+draw("label",36,150)+","+draw("caption",56,1320,":enable='lt(t,"+str(seconds-CTA_SECONDS)+")'")+","+draw("cta",52,1320,":enable='gte(t,"+str(seconds-CTA_SECONDS)+")'")
        subprocess.run(["ffmpeg","-v","error","-n","-i",str(source),"-map","0:v:0","-map","0:a:0","-t",str(seconds),"-vf",vf,"-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart","video.mp4"],cwd=temp,check=True)
        check(temp/"video.mp4",seconds,True)
        (temp/"upload.json").write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding="utf-8")
        (temp/"description.txt").write_text(info["description"],encoding="utf-8")
        (temp/"comment.txt").write_text(info["comment"],encoding="utf-8")
        target.mkdir()
        for name in ("video.mp4","upload.json","description.txt","comment.txt"):
            (temp/name).replace(target/name)
    return target

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("--render",action="store_true")
    a=p.parse_args()
    item=json.loads(a.input.read_text(encoding="utf-8"))
    print(build(item,Path.cwd()) if a.render else json.dumps(metadata(item),ensure_ascii=False,indent=2))
