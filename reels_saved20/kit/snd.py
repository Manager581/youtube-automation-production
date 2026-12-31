"""Sound helpers shared by the reels: synth parts, sound effects from assets/sfx, and a mix-down at -14 LUFS."""
import numpy as np, subprocess, wave, re, os
from scipy.signal import butter, sosfilt
SR = 48000; SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/sfx/"); rng = np.random.default_rng(11)
def bp(x, lo=None, hi=None): return sosfilt(butter(2, [lo,hi] if lo and hi else (lo or hi), "band" if lo and hi else "high" if lo else "low", fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d*SR))/SR
def load(f): x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SFX+f,"-ac","1","-ar",str(SR),"-f","f32le","-"], capture_output=True, check=True).stdout, np.float32).copy(); return x/np.abs(x).max()
def put(buf, at, x, g=1.0): i = max(0, int(at*SR)); x = x[:max(0, len(buf)-i)]; buf[i:i+len(x)] += g*x
def peak_at(buf, at, x, g=1.0): put(buf, at-np.argmax(np.abs(x))/SR, x, g)
def gate(t, a, b, r=.03): return np.clip((t-a)/r, 0, 1)*np.clip((b-t)/r, 0, 1)
saw = lambda f, x, k=9: sum(np.sin(2*np.pi*f*i*x)/i for i in range(1, k))
def kick(): x = tt(.32); return np.sin(2*np.pi*(46*x+4.2*(1-np.exp(-x*32))))*np.exp(-x*10)
def hat(): x = tt(.08); return bp(rng.standard_normal(len(x)), lo=7500)*np.exp(-x*62)
def clap(): x = tt(.2); return bp(rng.standard_normal(len(x)), 900, 5200)*np.exp(-x*21)
def pluck(f, d=.5, hi=3000, dec=9): x = tt(d); return bp(saw(f, x)*np.exp(-x*dec), hi=hi)
def pad(fs, d, hi=1100): x = tt(d); return bp(sum(saw(f*k, x) for f in fs for k in (.997,1.004)), hi=hi)*np.minimum(x/.4,1)*np.minimum((d-x)/.4,1)
def thud(f=62, d=.5): x = tt(d); return np.sin(2*np.pi*f*x*(1+.6*np.exp(-x*40)))*np.exp(-x*12)+.5*bp(rng.standard_normal(len(x)), 200, 2200)*np.exp(-x*45)
def finish(L, R, out, fade=.6):
    n = len(L); f = np.minimum(1, (n-np.arange(n))/(fade*SR)); x = np.tanh(np.stack([L*f, R*f], 1)*1.25); x *= .9/np.abs(x).max(); raw = out[:-4]+"_raw.wav"
    with wave.open(raw, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype("<i2").tobytes())
    m = lambda p: subprocess.run(["ffmpeg","-hide_banner","-i",p,"-af","ebur128=peak=true","-f","null","-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; I = lambda s: float(re.search(r"I:\s+(-?[\d.]+)", s)[1]); g = -14-I(m(raw))
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",f"volume={g}dB,alimiter=limit=0.84:level=false","-ar",str(SR),out], check=True); s = m(out)
    if I(s) < -14.7: subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",f"volume={g-14-I(s)}dB,alimiter=limit=0.84:level=false","-ar",str(SR),out], check=True); s = m(out)
    print("mix", " ".join(re.findall(r"(?:I|LRA|Peak):\s+-?[\d.]+ \w+", s)))
