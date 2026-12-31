"""Sound for reel 01: engine + water follow the camera distance and the world clock; original 120 bpm beat, every cut on a beat."""
import numpy as np, subprocess, wave
from scipy.signal import butter, sosfilt
SR = 48000; T = 26.0; n = int(SR*T); t = np.arange(n)/SR; rng = np.random.default_rng(4); SFX = "/Users/jefflawrence/Documents/youtube-automation-production/assets/sfx/"
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x)
def curve(pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def load(f):
    raw = subprocess.run(["ffmpeg","-v","error","-i",SFX+f,"-ac","1","-ar",str(SR),"-f","f32le","-"], capture_output=True, check=True).stdout; x = np.frombuffer(raw, np.float32).copy(); return x/max(1e-6, np.abs(x).max())
CUTS = [3, 5.5, 8.5, 11.5, 14.5, 17.5, 20.5, 23.5]
rate = curve([(0,1),(20.45,1),(20.6,.42),(22.1,.42),(22.2,1.55),(22.95,1.55),(23.1,1),(26,1)])
near = curve([(0,1),(2.98,.95),(3,.5),(5.48,.5),(5.5,.8),(8.48,.8),(8.5,.95),(11.45,.28),(11.5,1),(14.48,1),(14.5,.8),(17.48,.8),(17.5,.35),(18.5,.4),(18.75,1),(20.45,1),(20.5,.7),(23.48,.8),(23.5,.55),(26,.25)])
# engine: two slightly detuned outboards
eng = np.zeros(n)
for f0, a in ((92,1),(95.5,.8)):
    ph = 2*np.pi*np.cumsum(f0*rate*(1+.012*np.sin(2*np.pi*.81*t)+.02*np.sin(2*np.pi*.37*t)))/SR
    for k in range(1, 15): eng += a*np.sin(k*ph+k*k*.7)/k**.85*(1.25 if k % 2 == 0 else .8)
eng = np.tanh(eng*.45)*(1+.18*bp(rng.standard_normal(n), hi=30)*6); far = bp(eng, hi=420); eng = near*bp(eng, 70, 3200)+(1-near)*far; eng *= .15*(.35+.65*near)
water = bp(rng.standard_normal(n), 500, 6500)*(1+.5*np.sin(2*np.pi*.82*t)**2)*.085*(.25+.75*near)*np.clip(rate, .4, 1.3)
sfx = np.zeros(n)
def add(x, at, g):
    i = max(0, int(at*SR)); x = x[:n-i]; sfx[i:i+len(x)] += g*x
wh = [load(f"whoosh_0{i}.mp3") for i in (1,2,5)]; imp = load("impact_01.mp3")
for i, c in enumerate(CUTS): w = wh[i % 3]; add(w, c-np.argmax(np.abs(w))/SR, .3)
add(imp, 18.58, .42); add(imp, 22.17, .5); w = wh[0]; add(w, 22.17-np.argmax(np.abs(w))/SR, .4)
# music, 120 bpm
B = .5; mus = np.zeros(n); kick = np.zeros(n)
def note(buf, at, x, g): i = int(at*SR); x = x[:max(0, n-i)]; buf[i:i+len(x)] += g*x
tk = np.arange(int(.32*SR))/SR; K = np.sin(2*np.pi*(48*tk+22*(1-np.exp(-tk*32))/32*6))*np.exp(-tk*11); th = np.arange(int(.09*SR))/SR; hat = bp(rng.standard_normal(len(th)), lo=7500)*np.exp(-th*60)
tc = np.arange(int(.22*SR))/SR; clap = bp(rng.standard_normal(len(tc)), 900, 5000)*np.exp(-tc*20); tb = np.arange(int(.24*SR))/SR
def saw(f, tt): return sum(np.sin(2*np.pi*f*k*tt)/k for k in range(1, 9))
roots = [55.0, 43.65, 65.41, 49.0]
for b in range(int(T/B)):
    s = b*B; slow = 20.5 <= s < 22; root = roots[(b//4) % 4]
    if not slow:
        note(kick, s, K, .5); note(mus, s+.25, hat, .16)
        if b % 2: note(mus, s, clap, .16)
        for j in range(4): note(mus, s+j*B/4, bp(saw(root*(2 if j == 3 else 1), tb)*np.exp(-tb*13), hi=700), .13)
        for j, m in enumerate((4, 6, 8, 6)): note(mus, s+j*B/4, bp(saw(root*m*(1.498 if j == 1 else 1), tb)*np.exp(-tb*18), hi=3200), .028)
duck = 1-.45*np.interp((t % B), [0,.02,.22,.5], [1,1,0,0])*((t < 20.5) | (t > 22)); mus = mus*duck+kick
rise = curve([(0,0),(20.6,0),(22.1,1),(22.17,0),(26,0)]); mus += bp(rng.standard_normal(n), 1200, 9000)*rise**2*.12
fade = curve([(0,1),(25.3,1),(26,0)]); L = (eng+water+sfx*.9+mus*.95)*fade; d = int(.011*SR); wd = np.roll(water, d)-water; Rr = L+wd*fade*.6
x = np.stack([L, Rr], 1); x = np.tanh(x*1.35)/1.12; x *= .9/np.abs(x).max()
with wave.open("/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/01_speedboat/mix_raw.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype("<i2").tobytes())
