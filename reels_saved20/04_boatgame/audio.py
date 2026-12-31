"""Reel 04 sound: chiptune for the blocky version, then each visual layer adds one part of the track."""
import numpy as np, subprocess, wave
from scipy.signal import butter, sosfilt
SR = 48000; T = 30.0; n = int(SR*T); t = np.arange(n)/SR; rng = np.random.default_rng(9); B = .5
def bp(x, lo=None, hi=None): return sosfilt(butter(2, [lo,hi] if lo and hi else (lo or hi), "band" if lo and hi else "high" if lo else "low", fs=SR, output="sos"), x)
def on(a, b, r=.03): return np.clip((t-a)/r, 0, 1)*np.clip((b-t)/r, 0, 1)
def load(f): x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","/Users/jefflawrence/Documents/youtube-automation-production/assets/sfx/"+f,"-ac","1","-ar",str(SR),"-f","f32le","-"], capture_output=True, check=True).stdout, np.float32).copy(); return x/np.abs(x).max()
def put(buf, at, x, g): i = int(at*SR); x = x[:max(0,n-i)]; buf[i:i+len(x)] += g*x
Z = lambda: np.zeros(n)
root = [73.42, 58.27, 87.31, 65.41]; chip, kick, bass, hats, chord, arp = Z(), Z(), Z(), Z(), Z(), Z()
tk = np.arange(int(.32*SR))/SR; K = np.sin(2*np.pi*(46*tk+4.2*(1-np.exp(-tk*32))))*np.exp(-tk*10); th = np.arange(int(.08*SR))/SR; H = bp(rng.standard_normal(len(th)), lo=7500)*np.exp(-th*62); tc = np.arange(int(.2*SR))/SR; C = bp(rng.standard_normal(len(tc)), 900, 5200)*np.exp(-tc*21)
tn = np.arange(int(.12*SR))/SR; tl = np.arange(int(.25*SR))/SR; tp = np.arange(int(2*SR))/SR
saw = lambda f, x: sum(np.sin(2*np.pi*f*k*x)/k for k in range(1, 9)); sq = lambda f, x: np.sign(np.sin(2*np.pi*f*x))
for b in range(int(T/B)):
    s = b*B; r = root[(b//4) % 4]
    for j, m in enumerate((8, 12, 9.52, 16)): put(chip, s+j*B/4, sq(r*m*.5, tn)*np.exp(-tn*16), .5)
    put(kick, s, K, 1); put(hats, s+.25, H, 1); put(hats, s+.375, H, .4)
    if b % 2: put(hats, s, C, .9)
    for j in (0, 1, 3): put(bass, s+j*B/4, bp(saw(r, tl)*np.exp(-tl*11), hi=650), 1)
    for j, m in enumerate((4, 6, 4.76, 8)): put(arp, s+j*B/4, bp(saw(r*m, tn)*np.exp(-tn*20), hi=3600), 1)
    if b % 4 == 0: put(chord, s, sum(bp(saw(r*m*d, tp), hi=1500) for m in (2, 2.38, 3) for d in (.997, 1.004))*np.minimum(tp/.05, 1)*np.exp(-tp*.9), .3)
full = on(0, 2.5)+on(20.5, 30); split = 1-.55*on(24, 25.5)
duck = 1-.5*np.interp(t % B, [0,.02,.22,.5], [1,1,0,0])
mus = chip*.09*(on(2.5,5.5)+.55*on(24,25.5)) + kick*.52*(on(5.5,20.5)+full)*split + duck*split*(bass*.2*(on(8,20.5)+full) + hats*.16*(on(10.5,20.5)+full) + chord*.13*(on(13,20.5)+full) + arp*.075*(on(18,20.5)+full))
ph = lambda f: 2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*.8*t)+.02*np.sin(2*np.pi*.37*t)))/SR
eng = sum(a*np.sin(k*ph(f)+k*k*.7)/k**.85*(1.25 if k % 2 == 0 else .8) for f, a in ((92,1),(95.5,.8)) for k in range(1, 15)); eng = bp(np.tanh(eng*.45), 70, 3000)
g = .25*on(5.5,13)+.45*on(13,15.5)+.75*on(15.5,20.5)+full; eng *= .085*g*split; putt = sq(55, t)*(np.sin(2*np.pi*9*t) > 0)*.035*(on(2.5,5.5)+.5*on(24,25.5))
water = bp(rng.standard_normal(n), 450, 6500)*(1+.5*np.sin(2*np.pi*.8*t)**2)*.075*(.35*on(13,15.5)+.9*on(15.5,20.5)+full)*split
sfx = Z(); wh = [load(f"whoosh_0{i}.mp3") for i in (1,2,5)]; imp = load("impact_01.mp3"); sh = load("shimmer_01.mp3")
for i, c in enumerate((2.5, 5.6, 8.1, 10.6, 13.1, 15.6, 18.1, 20.6, 24, 27)): w = wh[i % 3]; at = c-np.argmax(np.abs(w))/SR; put(sfx, max(at, 0), w, .32)
put(sfx, 20.6, imp, .5); put(sfx, 25.5, imp, .35); put(sfx, 10.6, sh, .18)
fade = np.interp(t, [0, 29.3, 30], [1, 1, 0]); L = (mus+eng+putt+water+sfx)*fade; W = (np.roll(water, 500)-water)*.6*fade; x = np.tanh(np.stack([L, L+W], 1)*1.3); x *= .9/np.abs(x).max()
with wave.open("/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/04_boatgame/mix_raw.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype("<i2").tobytes())
