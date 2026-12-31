"""final.py: measure every finished reel straight from its mp4, four at a time"""
import os, re, subprocess, json; from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def one(r):
    p = f"{B}/{r}/{r}.mp4"; j = json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name,width,height,duration,pix_fmt","-of","json",p],capture_output=True,text=True).stdout)["streams"]; v = next(s for s in j if s["codec_type"] == "video"); a = next((s for s in j if s["codec_type"] == "audio"), None)
    e = subprocess.run(["ffmpeg","-hide_banner","-i",p,"-vf","scale=270:-1,blackdetect=d=0.1:pix_th=0.03:pic_th=0.995","-af","ebur128=peak=true,silencedetect=n=-55dB:d=0.7","-f","null","-"],capture_output=True,text=True).stderr; S = e.split("Summary:")[-1]
    ok = (v["width"],v["height"],v["codec_name"],v["pix_fmt"]) == (1080,1920,"h264","yuv420p") and a and abs(float(v["duration"])-float(a["duration"])) < .1; I = float(re.search(r"I:\s+(-?[\d.]+)",S)[1]); P = float(re.search(r"Peak:\s+(-?[\d.]+)",S)[1]); bl = e.count("black_start"); si = re.findall(r"silence_start: (\S+)", e); err = len(re.findall(r"error|corrupt", e, re.I))
    good = ok and -15 < I < -13 and P < 0 and not bl and not err; return f"{'PASS' if good else 'CHECK'}  {r:20s} {float(v['duration']):5.1f}s {os.path.getsize(p)/1e6:5.1f} MB  {I} LUFS peak {P}  black {bl}  silent gaps {si or 0}"
R = sorted(d for d in os.listdir(B) if d[:2].isdigit())
with ThreadPoolExecutor(4) as x: out = list(x.map(one, R)); print("\n".join(out)); print(sum(o.startswith("PASS") for o in out), "of", len(R), "pass")
