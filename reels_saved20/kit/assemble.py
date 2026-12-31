"""assemble.py REEL_DIR OUT.mp4 [--range a-b]: frames/f_%04d.png + cues.py captions + mix.wav -> 1080x1920 30fps H.264, then QA.
QA measures the finished file: frame count, size, black or frozen runs, loudness, and writes a dense contact sheet to look at."""
import sys, os, subprocess, argparse, re
from multiprocessing import Pool, parent_process
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("reel"); ap.add_argument("out"); ap.add_argument("--range"); ap.add_argument("--size", type=int, help="land on this many bytes (two-pass)"); a = ap.parse_args()
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(a.reel)]
import captions as C
from cues import CUES
[C.fit(c, quiet=parent_process() is not None) for c in CUES]   # at import time, so every worker process shrinks the same lines
try: import plate as PL
except ImportError: PL = None
def comp(f):
    im = (PL.plate(a.reel, f) if PL else Image.open(f"{a.reel}/frames/f_{f:04d}.png")).convert("RGBA")
    if im.size != (1080, 1920): im = im.resize((1080, 1920), Image.LANCZOS)
    cap = C.frame(CUES, f); bb = cap.getbbox()
    if bb: im.alpha_composite(cap.crop(bb), bb[:2])
    return im.convert("RGB").tobytes()
c_shade = lambda c: bool(c.get("shade"))
def run(*c): return subprocess.run(c, capture_output=True, text=True)
if __name__ == "__main__":
    have = list(range(PL.N)) if PL else sorted(int(x[2:6]) for x in os.listdir(f"{a.reel}/frames") if re.fullmatch(r"f_\d{4}\.png", x))
    lo, hi = map(int, a.range.split("-")) if a.range else (0, max(have)); miss = sorted(set(range(lo, hi+1))-set(have))
    if miss: sys.exit(f"missing {len(miss)} frames, first {miss[:5]}")
    cmd = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-ss",str(lo/30),"-i",f"{a.reel}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","8" if a.size else "15","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(5) as pool:
        for b in pool.imap(comp, range(lo, hi+1), chunksize=4): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0
    if a.size:   # two-pass to an exact file size
        m = a.out[:-4]+"_master.mp4"; os.replace(a.out, m); br = int(a.size*8/((hi-lo+1)/30)-262000-6000)
        for k in range(2):
            for q in (1, 2): subprocess.run(["ffmpeg","-v","error","-y","-i",m,"-c:v","libx264","-preset","medium","-b:v",str(br),"-pass",str(q),"-passlogfile",m+".log","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709"]+(["-an","-f","null","/dev/null"] if q == 1 else ["-c:a","copy","-movflags","+faststart",a.out]), check=True)
            got = os.path.getsize(a.out)
            if abs(got/a.size-1) < .01: break
            br = int(br*a.size/got)
        print(f"size    {got/1e6:.2f} MB, target {a.size/1e6:.2f} MB")
    from concurrent.futures import ThreadPoolExecutor
    n = hi-lo+1; st = max(1, n//32); ex = ThreadPoolExecutor(4)
    j1 = ex.submit(run,"ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=width,height,nb_read_packets,r_frame_rate","-of","csv=p=0",a.out)
    j2 = ex.submit(subprocess.run,["ffmpeg","-v","error","-i",a.out,"-vf","scale=54:96","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True)
    j3 = ex.submit(run,"ffmpeg","-hide_banner","-i",a.out,"-vn","-af","ebur128=peak=true","-f","null","-")
    j4 = ex.submit(run,"ffmpeg","-v","error","-y","-i",a.out,"-vf",f"select='not(mod(n,{st}))',scale=200:-1,tile=11x3:padding=3","-frames:v","1",a.out[:-4]+"_sheet.png")
    # the finished file must show the same captions as the preview: compare the caption area of real decoded frames
    def capdiff(c):
        f = min(hi, max(lo, (max(c["a"], lo)+min(c["b"], hi))//2)); b = C.frame(CUES, f).getbbox() or (0,0,W_,400); raw = subprocess.run(["ffmpeg","-v","error","-ss",f"{max(0,(f-lo)/30-.008):.3f}","-i",a.out,"-frames:v","1","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
        x = np.frombuffer(raw, np.uint8).reshape(1920,1080,3).astype(float); y = np.frombuffer(comp(f), np.uint8).reshape(1920,1080,3).astype(float); return np.abs(x-y)[b[1]:b[3], b[0]:b[2]].mean(), C.frame([c], f).getbbox()
    W_ = 1080; cd = [capdiff(c) for c in CUES]; wide = [i for i, (_, b) in enumerate(cd) if b and not c_shade(CUES[i]) and (b[0] < 12 or b[2] > 1068)]
    print(f"caption worst difference from preview {max(q[0] for q in cd):.1f}/255 over {len(cd)} captions" + (f", TOO WIDE: {wide}" if wide else ""))
    print("probe  ", j1.result().stdout.strip(), "expected", n)
    fr = np.frombuffer(j2.result().stdout, np.uint8).reshape(-1, 96, 54).astype(float); d = np.abs(np.diff(fr, axis=0)).mean((1, 2)); still = best = 0
    for v in d: still = still+1 if v < .25 else 0; best = max(best, still)
    print(f"picture darkest frame {fr.mean((1,2)).min():.0f}/255, longest frozen run {best/30:.2f}s, median motion {np.median(d):.1f}, cuts at", [float(round((i+1+lo)/30, 2)) for i in np.where(d > max(18, 5*np.median(d)))[0]])
    print("sound  ", " ".join(re.findall(r"(?:I|LRA|Peak):\s+-?[\d.]+ \w+", j3.result().stderr.split("Summary:")[-1]))); j4.result()
