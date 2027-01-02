"""Look-development stills: look.py OUT.png [--w 15000,1500,150,12] [--mode 0] [--spp 32] [--size 700x730] [--yaw D] [--pitch a,b,c] [--tz Z] [--pan x,y] [--set k=v]"""
import argparse, json, math, os, subprocess, sys
from PIL import Image
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.environ.get("SVM_TMP") or os.path.dirname(os.path.dirname(HERE)) + "/output/scan_vs_math/work"      # built by build.sh
BASE = dict(code=HERE, scan=X + "/maps", fov=math.radians(34), lens=0.0, expo=.80, haze=3.5e-6, sun=[-.66, .60, .46, .014], sunC=[3.9, 3.0, 2.0], sky0=[.24, .36, .64], sky1=[.60, .60, .62])
def pitch_for(w): return 52 - 21 * min(1, max(0, (math.log2(w) - 7) / 6.5))           # steep up close, flatter from far away
def main():
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--w", default="15000,1500,150,12"); a.add_argument("--mode", type=int, default=0); a.add_argument("--spp", type=int, default=32); a.add_argument("--size", default="700x730"); a.add_argument("--yaw", type=float, default=0); a.add_argument("--pitch"); a.add_argument("--tz", type=float, default=2.0); a.add_argument("--pan", default="0,0"); a.add_argument("--slider", type=float, default=.47); a.add_argument("--maps", type=int, default=4096); a.add_argument("--set", action="append", default=[]); a = a.parse_args()
    W, H = map(int, a.size.split("x")); ws = [float(x) for x in a.w.split(",")]; ps = [float(x) for x in a.pitch.split(",")] if a.pitch else [pitch_for(w) for w in ws]; pan = [float(x) for x in a.pan.split(",")]; fr = []; tmp = []
    for i, w in enumerate(ws):
        c = [math.log2(w), math.radians(a.yaw), math.radians(ps[i % len(ps)]), a.tz]; p = f"{X}/mt/_look{os.getpid()}_{i}.png"; tmp.append(p); fr.append(dict(a=c, b=c, pan=pan + pan, slider=[a.slider * W] * 2, mode=a.mode, png=p))
    j = dict(BASE, W=W, H=H, spp=a.spp, frames=fr, size=a.maps)
    for s in a.set: k, v = s.split("="); j[k] = json.loads(v)
    jp = f"{X}/mt/_job{os.getpid()}.json"; json.dump(j, open(jp, "w")); r = subprocess.run([X + "/mt/render", jp], capture_output=True, text=True); print(r.stderr.strip()[-1500:])
    if r.returncode: sys.exit(1)
    ims = [np.asarray(Image.open(p).convert("RGB")) for p in tmp]; n = 2 if len(ims) == 4 else min(3, len(ims)); rows = [np.hstack(ims[i:i + n] + [np.zeros_like(ims[0])] * (n - len(ims[i:i + n]))) for i in range(0, len(ims), n)]; Image.fromarray(np.vstack(rows)).save(a.out); [os.remove(p) for p in tmp + [jp]]
if __name__ == "__main__": main()
