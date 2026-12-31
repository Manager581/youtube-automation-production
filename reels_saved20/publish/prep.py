"""prep.py: upload copies. Files up to 27 MB go as they are; heavier ones get a two-pass 8.4 Mbps copy. Then cut into 9 MB pieces for the in-page loader."""
import json, os, subprocess, hashlib, glob; from concurrent.futures import ThreadPoolExecutor
P = os.path.dirname(os.path.abspath(__file__)); plan = json.load(open(f"{P}/plan.json")); os.makedirs(f"{P}/up", exist_ok=True); os.makedirs(f"{P}/parts", exist_ok=True); C = 10_200_000
def one(o):
    src, n = o["file"], o["n"]; dst = f"{P}/up/{n:02d}.mp4"
    if os.path.getsize(src) <= 27_000_000:
        if not os.path.exists(dst): os.link(src, dst)
        s = "original"
    else:
        v = ["-c:v","libx264","-preset","slow","-b:v","8.4M","-maxrate","14M","-bufsize","20M","-pix_fmt","yuv420p","-threads","4"]; log = f"{P}/up/{n:02d}.log"
        subprocess.run(["nice","-n","5","ffmpeg","-v","error","-y","-i",src,*v,"-pass","1","-passlogfile",log,"-an","-f","null","-"],check=True)
        subprocess.run(["nice","-n","5","ffmpeg","-v","error","-y","-i",src,*v,"-pass","2","-passlogfile",log,"-c:a","copy","-movflags","+faststart",dst],check=True)
        r = subprocess.run(["ffmpeg","-hide_banner","-i",dst,"-i",src,"-lavfi","[0:v][1:v]ssim","-an","-f","null","-"],capture_output=True,text=True).stderr; s = "copy, SSIM " + r.split("All:")[-1].split()[0]
    b = open(dst,"rb").read()
    for f in glob.glob(f"{P}/parts/{n:02d}_*"): os.remove(f)
    k = [b[i:i+C] for i in range(0,len(b),C)]
    for i, x in enumerate(k): open(f"{P}/parts/{n:02d}_{i}.bin","wb").write(x)
    return dict(n=n, bytes=len(b), parts=len(k), sha=hashlib.sha256(b).hexdigest(), how=s)
with ThreadPoolExecutor(3) as x: out = list(x.map(one, plan))
for f in glob.glob(f"{P}/up/*.log*"): os.remove(f)
json.dump(out, open(f"{P}/parts.json","w"), indent=1); print(*(f"{o['n']:2d} {o['bytes']/1e6:5.1f} MB {o['parts']} parts  {o['how']}" for o in out), sep="\n"); print(sum(o["parts"] for o in out), "parts")
