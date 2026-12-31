"""sound.py - rebuilt sound design for the R34 cut: every effect synthesised here or taken from the local library, over an original E-flat minor beat on the same grid.
Nothing is sampled from the reference: only its event times, loudness curve and tone balance (numbers in assets/gtr_remake/sound_targets.json) are used.
usage: sound.py OUT_DIR   ->  fx.wav, music.wav, mix.wav (48 kHz stereo, 28.9333 s)"""
import sys, os, json, re, subprocess, numpy as np, soundfile as sf
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../"); sys.path.insert(0, R + "reels_saved20/kit")
from scipy.signal import fftconvolve, stft, istft
from snd import SR, bp, tt, load, thud, hat, clap
from beat import whoosh, boom, ding
from sound_targets import SEC, BC, rms, tone
T = 868 / 30; N = int(round(T * SR)); G = .3435; D0 = 19.54; rng = np.random.default_rng(34); FX, MU = np.zeros((N, 2)), np.zeros((N, 2)); LIB = "../"
def add(B, t, x, g=1., pan=0., wide=0.):
    """pan -1..1, wide = short decorrelating delay between the ears (ms)."""
    x = np.asarray(x, float); i = int(round(t * SR)); x = x[max(0, -i):]; i = max(i, 0); d = int(wide * SR / 1000)
    for c, gg, o in ((0, np.cos((pan + 1) * np.pi / 4), 0), (1, np.sin((pan + 1) * np.pi / 4), d)): j = i + o; y = x[:max(0, N - j)]; B[j:j + len(y), c] += g * gg * 1.414 * y
nz = lambda d: rng.standard_normal(int(d * SR)); env = lambda x, a, dec: np.minimum(x / max(a, 1e-4), 1) * np.exp(-x * dec); norm = lambda x: x / (np.abs(x).max() + 1e-9)
def sweep(f0, f1, d, curve=1.): x = tt(d); f = f0 * (f1 / f0)**((x / d)**curve); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def air(d, f0, f1, peak=.55, w=.22, q=.7):
    """Moving-band noise: a hand or a panel passing the ear."""
    x = tt(d); n = nz(d); o = np.zeros(len(x)); K = 14
    for k in range(K): a = k / (K - 1); f = f0 * (f1 / f0)**a; o += bp(n, f * (1 - .5 * q), min(f * (1 + .8 * q), 21000)) * np.exp(-((x / d - a) / .11)**2)
    return norm(o * np.exp(-((x / d - peak) / w)**2))
def tap(f=2600, d=.05): x = tt(d); return norm(bp(nz(d), 1200, 9000) * np.exp(-x * 190) + .7 * np.sin(2 * np.pi * f * x) * np.exp(-x * 120) + .5 * np.sin(2 * np.pi * 210 * x) * np.exp(-x * 90))
def shutter():
    """Phone camera: blade clack, short gap, second clack, tiny spring ring."""
    o = np.zeros(int(.24 * SR))
    for t, f, g in ((0, 2300, 1.), (.052, 3100, .75), (.083, 1700, .55)): x = tt(.09); c = bp(nz(.09), f * .55, f * 2.6) * np.exp(-x * 95) + .5 * np.sin(2 * np.pi * f * .5 * x) * np.exp(-x * 120); i = int(t * SR); o[i:i + len(c)] += g * norm(c)
    x = tt(.24); return norm(o + .10 * np.sin(2 * np.pi * 5200 * x) * np.exp(-x * 40))
def pip(f=1900): x = tt(.055); return np.sin(2 * np.pi * f * x) * env(x, .002, 75) + .35 * bp(nz(.055), 2500, 9000) * np.exp(-x * 260)
def tick(f=10500): x = tt(.03); return bp(nz(.03), f * .75, min(f * 1.5, 21000)) * np.exp(-x * 210)
def growl(d, r0, r1, seed=0):
    """Straight six on the throttle: firing order at three pulses a turn, half-order rasp, intake roar, all through one resonant pipe."""
    x = tt(d); q = np.random.default_rng(seed); rpm = r0 + (r1 - r0) * (x / d)**.8; f = rpm / 60 * 3; f = f * (1 + .006 * np.interp(x, np.linspace(0, d, 40), q.standard_normal(40))); ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(ph * k + k * .7) / k**.75 for k in range(1, 16)) + .55 * np.sin(ph * .5) + .35 * np.sin(ph * 1.5 + 1); s = np.tanh(1.7 * norm(s) * (1 + .25 * np.sin(ph / 3))); s = .5 * bp(s, 180, 700) + .9 * bp(s, 480, 1300) + .30 * bp(s, 1500, 4200) + .10 * bp(nz(d), 700, 5000) * (1 + np.sin(ph)); e = np.minimum(x / .03, 1) * np.minimum((d - x) / .05, 1); return norm(s * e)
def crack(d=.5, seed=0):
    """Ice giving way: a hard snap, splinters, a glassy ring."""
    x = tt(d); q = np.random.default_rng(seed); o = 1.1 * bp(q.standard_normal(len(x)), 900, 7000) * np.exp(-x * 70)
    for _ in range(34): t = q.random()**1.7 * d * .8; f = q.uniform(2200, 9500); y = tt(.07); s = np.sin(2 * np.pi * f * y) * np.exp(-y * q.uniform(70, 190)) * q.uniform(.08, .5); i = int(t * SR); m = min(len(s), len(o) - i); o[i:i + m] += s[:m]
    return norm(o)
def impact(d=1.2, f=46): x = tt(d); return norm(np.sin(2 * np.pi * (f * x + 3.6 * (1 - np.exp(-x * 26)))) * np.exp(-x * 4.2) + .55 * bp(nz(d), 50, 420) * np.exp(-x * 7) + .30 * bp(nz(d), 700, 6500) * np.exp(-x * 24))
def room(x, d=1.1, lo=250, hi=6500, k=.25): t = tt(d); ir = [bp(nz(d), lo, hi) * np.exp(-t * 5.2 / d) for _ in range(2)]; w = np.stack([fftconvolve(x[:, c], ir[c] / np.sqrt((ir[c]**2).sum()))[:len(x)] for c in (0, 1)], 1); return x + k * w
# ------------------------------------------------------------------ effects, in the order they happen
def effects():
    L = {k: load(LIB + p) for k, p in dict(pop="techjoint_cookies/sfx/pop.mp3", crackle="techjoint_cookies/sfx/dry_crackle.mp3", glass="sfx/glass_shatter_01.mp3", shim="sfx/shimmer_01.mp3", w1="sfx/whoosh_01.mp3", w3="sfx/whoosh_03.mp3").items() if os.path.exists(R + "assets/" + p)}; pop = L.get("pop", tap()); A = lambda *a, **k: add(FX, *a, **k)
    A(0, impact(.7, 52), .20); A(.08, air(.30, 1500, 4600, .5), .34, wide=9)                                                          # hands and phone come up
    A(.915, shutter(), .62, .12); A(1.30, shutter(), .66, .08); A(1.05, air(.22, 900, 2600), .16, .2)
    A(1.62, air(.34, 700, 6500, .62), .34, -.2, 8); A(1.705, pop, .42, -.25); A(1.86, tick(8200), .16)                                # first photo slides across, second appears
    A(2.02, norm(bp(nz(.46), 45, 190) * np.exp(-((tt(.46) / .46 - .5) / .24)**2)), .40); A(2.14, norm(sweep(170, 520, .20)) * np.exp(-((tt(.20) / .2 - .7) / .3)**2), .16); A(2.30, air(.38, 5200, 900, .42), .44, .3, 7)   # cards grabbed, fist pulls away
    A(2.60, air(.26, 600, 2400), .15, .1); A(2.735, pop, .50, .1); A(2.90, air(.24, 1800, 6800, .5), .34, .2, 6); A(2.94, ding(1865, .5), .06); A(3.06, air(.32, 4200, 900, .4), .28, wide=9)   # phone back up, card lifts off, street turns into the desk
    A(3.43, thud(88, .35), .52, .3); A(3.445, tap(1500), .20, .3); A(3.52, air(.3, 500, 1800), .14, -.4)                               # phone set down
    x = tt(.25); A(3.69, sweep(480, 2700, .25, 1.15) * np.minimum(x / .06, 1) * np.minimum((.25 - x) / .02, 1), .15, -.35, 5); A(4.0, tap(2700), .46, -.3); A(4.08, pip(2700), .22, -.3); A(4.27, air(.26, 700, 3600), .28, wide=8)
    A(4.735, tap(1900), .42, .2); A(4.83, ding(1244.5, .7), .15); A(5.13, impact(.8, 58), .34); A(5.14, air(.32, 5200, 1100, .25), .30, wide=9); A(5.45, tap(2300), .30); A(5.70, tick(10500), .34, .1); A(5.75, tick(14500), .28, .1)
    A(5.60, tap(1700), .40);
    for i, t in enumerate((5.93, 6.06, 6.16, 6.26, 6.36, 6.53, 6.63, 6.73, 6.83, 6.96, 7.06, 7.19)): A(t, pip(1980 if i % 3 else 1780), .20, (-.35, .35)[i % 2]); A(t, tap(1300 + 90 * (i % 5)), .13, (-.35, .35)[i % 2])
    A(7.43, tap(2100), .44, .3); A(7.50, impact(.8, 55), .30); A(7.52, air(.36, 900, 5200, .5), .32, wide=9); A(7.68, ding(932.3, .9), .17); A(7.70, ding(1864.7, .8), .07, .2)   # send, white panel, editor opens
    A(8.36, air(.55, 500, 3800, .6), .40, -.55, 7); A(8.70, thud(120, .2), .24, -.5); A(8.86, air(.30, 1000, 2600), .20, .1); A(9.02, air(.24, 5200, 1000, .5), .44, .2, 6); A(9.20, pop, .34, 0.); A(9.27, impact(.5, 70), .22); A(9.33, tick(10500), .32); A(9.38, tick(14000), .26); A(9.50, ding(1396.9, .5), .07, -.4)   # sound file dragged, thrown in, lands
    A(9.86, air(.30, 600, 2600), .20); A(10.19, tap(2200), .44); A(10.25, tick(12000), .26)
    for i, t in enumerate((10.46, 10.56, 10.66, 10.76, 10.90, 11.0, 11.1, 11.2, 11.3, 11.4, 11.56, 11.76, 11.86)): A(t, pip(1980 if i % 4 else 1780), .20, (.35, -.35)[i % 2]); A(t, tap(1300 + 90 * (i % 5)), .13, (.35, -.35)[i % 2])
    A(12.22, tap(2300), .42, .25); A(12.25, tick(12000), .24); A(12.60, air(.34, 700, 4800, .55), .30, wide=9); A(12.72, norm(sweep(311, 933, .22)) * np.exp(-((tt(.22) / .22 - .6) / .3)**2), .12); A(12.87, tick(11500), .30); A(12.90, ding(1244.5, .5), .07)
    for t in (13.40, 14.09, 14.78, 15.47): A(t, impact(1.0, 45), .80); A(t, air(.22, 5000, 900, .15), .18, wide=8)
    A(13.80, tap(1900), .52); A(13.89, tick(10500), .34); A(13.93, air(.24, 3400, 700, .3), .24)                                      # export pressed, panel shuts
    q = np.random.default_rng(2)
    for t in np.arange(14.2, 15.42, .0286): A(t + q.uniform(-.004, .004), tick(q.uniform(10500, 14500)), .10 + .08 * (t - 14.2), q.uniform(-.6, .6))
    A(15.28, tap(2600), .36); A(15.33, tick(12000), .30); A(15.40, air(.24, 800, 6000, .5), .36, wide=8); A(15.55, pip(2093), .22); A(15.60, pip(2637), .22); A(15.68, tap(1700), .34); A(15.78, ding(1864.7, .6), .13)
    for i in range(9): A(15.80 + i * .042, tick(7000 + 700 * i), .10 + .02 * i, (-1)**i * .5)
    x = tt(.44); A(15.75, norm(bp(nz(.44), 600, 9000) * (x / .44)**2.4), .52, wide=11); A(15.75, sweep(220, 1500, .44, 1.4) * (x / .44)**2, .10); A(16.165, impact(1.1, 48), .85); A(16.17, air(.5, 6500, 700, .12, .3), .42, wide=12)
    # the lake: wind, engine, ice
    d = 3.45; x = tt(d); w = bp(nz(d), 220, 1500) * (.55 + .45 * np.interp(x, np.linspace(0, d, 16), rng.random(16))); w2 = bp(nz(d), 2500, 9000) * (.4 + .6 * np.interp(x, np.linspace(0, d, 22), rng.random(22))); e = np.minimum(x / .12, 1) * np.minimum((d - x) / .1, 1); A(16.17, norm(w * e), .22, -.3, 13); A(16.17, norm(w2 * e), .10, .3, 11)
    for i, (a, b, r0, r1) in enumerate(((16.43, 16.75, 2300, 4300), (16.80, 17.0, 3900, 3300), (17.12, 17.40, 3000, 5200), (17.45, 17.65, 4900, 4000), (17.80, 17.97, 3700, 5200), (18.15, 18.27, 5000, 6900), (18.50, 18.68, 5600, 7600))): A(a, growl(b - a, r0, r1, i), .44, (-.15, .15)[i % 2], 4)
    for t, g, s in ((16.90, .50, 1), (17.16, .42, 2), (17.83, .55, 3), (18.18, .38, 4)): A(t, crack(.55, s), g, wide=5); A(t, impact(.6, 52), .30)
    if "glass" in L: A(16.92, L["glass"][:int(1.0 * SR)] * np.exp(-tt(1.0)[:len(L["glass"][:int(1.0 * SR)])] * 3.2), .30, .1, 6)
    A(18.86, impact(1.4, 40), .95); A(18.87, crack(.7, 9), .40, wide=6); x = tt(.62); A(18.92, norm(bp(nz(.62), 900, 12000) * (x / .62)**3), .34, wide=12)
    for t in (18.30, 19.30, 22.08, 24.85, 27.57, 28.05): x = tt(.24); A(t, norm(sweep(3500, 2000, .24)) * np.exp(-((x / .24 - .45) / .24)**2), .12, .1, 6); A(t - .02, air(.28, 6500, 1700, .5), .34, wide=9)
    for i, t in enumerate((20.915, 22.27, 23.31, 24.34, 25.72, 27.10, 28.479)): A(t, crack(.42, 20 + i), .20, (-.3, .3)[i % 2], 6)
    A(23.62, growl(.46, 3200, 6800, 40), .26, 0, 5); A(27.42, growl(.34, 4200, 7300, 41), .24, 0, 5)
# ------------------------------------------------------------------ the beat: original, E-flat minor, 174.7 to the minute, kick on every second grid beat
mid = lambda m: 440 * 2**((m - 69) / 12)
def kick8(): x = tt(.42); return np.tanh(2.1 * (np.sin(2 * np.pi * (48.8 * x + 5.2 * (1 - np.exp(-x * 34)))) * np.exp(-x * 7.2))) + .22 * bp(nz(.42), 1500, 7000) * np.exp(-x * 160)
def sub(m, d, glide=None): x = tt(d); f = mid(m) * (1 + (0 if glide is None else (2**(glide / 12) - 1)) * np.clip((x - d * .45) / (d * .35), 0, 1)); s = np.sin(2 * np.pi * np.cumsum(f) / SR); return (np.tanh(2.4 * s) * .8 + .18 * bp(np.tanh(6 * s), 180, 900)) * np.minimum(x / .006, 1) * np.minimum((d - x) / .03, 1) * np.exp(-x * .9)
def bell(m, d=.42): x = tt(d); f = mid(m); sq = lambda g: np.sign(np.sin(2 * np.pi * g * x)); return np.tanh(1.8 * bp(sq(f) + .8 * sq(f * 1.4983), f * .8, min(f * 7, 9000)) * env(x, .001, 8.5)) * .6
def stab(ms, d): x = tt(d); s = sum(((mid(m) * k * x) % 1 - .5) for m in ms for k in (.996, 1.004)); return bp(s, 160, 1900) * np.minimum(x / .008, 1) * np.exp(-x * 5.5)
def wall(ms, d, hi=5200, drive=2.2):
    """Wide wall of detuned saws, driven: returns left and right."""
    x = tt(d); o = []
    for side in (0, 1): q = np.random.default_rng(100 + side); s = sum(((mid(m) * 2**(c / 1200) * x + q.random()) % 1 - .5) for m in ms for c in (-13, -5, 4, 12)); o.append(bp(np.tanh(drive * norm(s)), 170, hi))
    e = np.minimum(x / .012, 1) * np.minimum((d - x) / .05, 1); return np.stack(o, 1) * e[:, None]
def voice(m, d, v0=(620, 1080, 2500), v1=(380, 860, 2350), seed=0):
    """A sung-sounding pad note with no words: buzzing source through three sliding formants."""
    x = tt(d); q = np.random.default_rng(seed); f = mid(m) * (1 + .007 * np.sin(2 * np.pi * 5.3 * x + seed) * np.clip(x / .25, 0, 1)) * 2**(-.6 * np.exp(-x * 26) / 12); s = 2 * ((np.cumsum(f) / SR + q.random()) % 1) - 1; a = np.clip(x / d, 0, 1); o = 0
    for (c0, c1, g) in zip(v0, v1, (1., .7, .35)): o = o + g * (bp(s, c0 * .86, c0 * 1.16) * (1 - a) + bp(s, c1 * .86, c1 * 1.16) * a)
    return norm(o + .10 * bp(q.standard_normal(len(x)), 1800, 6500)) * np.minimum(x / .05, 1) * np.minimum((d - x) / .12, 1)
def cymbal(d=2.2): x = tt(d); return norm(bp(nz(d), 3200, 15000) * np.exp(-x * 2.0) + .5 * bp(nz(d), 6000, 12000) * np.exp(-x * 9))
def both(B, t, xy, g=1.): i = int(round(t * SR)); y = xy[:max(0, N - i)]; B[i:i + len(y)] += g * y
CH = [(51, 54, 58, 63), (47, 54, 59, 63), (49, 56, 61, 65), (46, 53, 58, 61)]      # Ebm, B, Db, Bbm: our own order
def beat():
    A = lambda *a, **k: add(MU, *a, **k); duck = np.ones(N)
    def kick(t, g=1.): A(t, kick8(), .62 * g); i = int(t * SR); n = int(.24 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], np.linspace(.12, 1, n)[:len(duck[i:i + n])]**.8)
    bed = np.zeros((N, 2)); root = [39 - 12 + 0, 42 - 12, 37 - 12, 34 - 12]      # Eb1, Gb1, Db1, Bb0 under the first half
    for i in range(int(16.17 / (4 * G)) + 1):
        t = i * 4 * G; m = root[(i // 2) % 4] + 12 * (root[(i // 2) % 4] < 24)
        if t < 13.3 and not 2.0 < t < 2.5: add(bed, t, sub(m, min(3.6 * G, 13.36 - t)), .20)
        if t < 13.3: add(bed, t, stab([m + 24, m + 31, m + 36], 1.2), .035, -.2, 9); add(bed, t + 2.5 * G, bell(m + 48, .5), .020, .4, 11)
    for i in range(int(13.3 / (G / 2))): add(bed, i * G / 2, tick(9000), .020 * (1 + (i % 4 == 2)), (-.3, .3)[i % 2])
    # first half: soft steady kick on the same grid as the drop, warm chords breathing around it, wordless voice, a layer of air
    ph = D0 - 28 * 2 * G + .024; pump = np.ones(N); soft = bp(kick8(), 30, 1400)
    for k in range(24):
        t = ph + k * 2 * G
        if t < 16.2 and not (13.3 < t < 15.9): add(bed, t, soft, .30); i = int(t * SR); n = int(.30 * SR); pump[i:i + n] = np.linspace(.30, 1, n)[:len(pump[i:i + n])]
        if t < 13.2 and k % 2: add(bed, t, bp(clap(), 900, 6000), .045, wide=9)
    pads = np.zeros((N, 2))
    for i in range(10):
        t = ph - 2 * G + i * 4 * G; d = min(4 * G + .06, 13.36 - max(t, 0))
        if d < .3: continue
        c = CH[(i // 2) % 4]; both(pads, max(t, 0), wall(c, d, 1500 + 160 * i, 1.4), .16); add(pads, max(t, 0) + .02, voice(c[1 + i % 3] + 12, d * .86, seed=i), .085, (-.3, .3)[i % 2], 13)
        for h, st in enumerate((0, 2, 1, 3, 2, 1, 3, 2)): add(pads, max(t, 0) + h * G / 2, bell(c[st] + 12, .32), .024, (-.45, .45)[h % 2], 9)
    v = bp(nz(13.4), 900, 9000); v *= .7 + .3 * np.interp(tt(13.4)[:len(v)], np.linspace(0, 13.4, 60), rng.random(60)); add(pads, 0, v, .012, 0, 14); add(pads, 13.4, bp(nz(2.8), 700, 5000), .006, 0, 14); bed += pads * pump[:, None]
    for t, m in ((13.40, 27), (14.09, 27), (14.78, 30), (15.47, 25)): add(bed, t + .02, sub(m, .60), .26)
    for i, (t, m) in enumerate(((16.17, 27), (16.86, 27), (17.54, 30), (18.23, 32), (18.86, 27))): add(bed, t, sub(m, .58, 2 if i == 3 else None), .30); add(bed, t, stab([m + 12, m + 19, m + 24], .7), .10, wide=9)
    MU[:] += bed; B = np.zeros((N, 2)); n = int((T - D0) / G) + 1
    for k in range(-1, n):       # k = grid beat after the drop
        t = D0 + k * G
        if k >= 0 and k % 2 == 0 and k != 12: kick(t)
        if k >= 0 and k % 4 == 2: A(t, norm(clap()) * 1., .20, wide=7); A(t, norm(bp(nz(.18), 180, 900) * np.exp(-tt(.18) * 28)), .16)
        if k >= 0 and k not in (7, 11, 23): [A(t + h * G / 2, hat(), (.060, .10)[h], (.25, -.25)[h]) for h in (0, 1)]
    for t, g in ((19.54, 1), (23.31 - .001, .8), (25.03, 1)): A(t, impact(1.2, 42), .34 * g)
    line = [(0, 27, .9), (1, 27, .45), (1.5, 30, .45), (3, 34, .9), (4, 34, .9), (6, 27, .9), (7, 25, .5), (8, 32, .9), (9, 32, .45), (9.5, 30, .4), (10, 27, .9), (11, 34, .9), (12, 30, 1.2), (13.3, 29, .6), (14, 27, .9), (15, 25, .7)]
    lead = [(0, 63), (1.5, 66), (2, 65), (3, 61), (4, 63), (5.5, 58), (6, 61), (7, 63), (8, 68), (9.5, 66), (10, 65), (11, 61), (12.5, 59), (13.3, 61), (14, 58), (15, 61), (15.5, 62)]
    for i, (t, d) in enumerate(((16.17, 1.36), (17.54, 1.32))): both(MU, t, wall(CH[i], d, 2600 + 900 * i, 2.0), .16); add(MU, t + .05, voice(CH[i][2] + 12, d * .9, (420, 900, 2300), (720, 1150, 2600), 50 + i), .15, 0, 12)
    for t, g in ((D0, 1), (D0 + 8 * G, .7), (D0 + 16 * G, 1), (D0 + 24 * G, .7)): add(MU, t, cymbal(), .17 * g, 0, 9)
    for b in range(0, 28, 4):    # the wall: one chord every four grid beats, ducked by the kick
        t = D0 + b * G; d = min(4 * G + .02, T - t)
        if d > .1:
            c = CH[(b // 4 + (b >= 16)) % 4]; both(B, t, wall(c, d, 6200, 2.6), .30); add(B, t, voice(c[2] + 12, d * .9, seed=60 + b), .12, 0, 13)
            for h in range(8): q = t + h * G / 2; add(B, q, bell(c[(h * 3) % 4] + 12, .26), .055, (-.55, .55)[h % 2], 9) if q < T - .05 else None
    for h in range(int((T - D0) / (G / 4))): add(B, D0 + h * G / 4, tick(8200), .026 * (1 + (h % 4 == 2)), (-.4, .4)[h % 2])
    v = bp(nz(T - D0), 1200, 11000); add(B, D0, v, .020, 0, 14)
    for p in range(2):
        for b, m, l in line:
            t = D0 + (p * 16 + b) * G
            if t < T - .05: add(B, t, sub(m, min(l * G * 1.05, T - t), 5 if (b, p) in ((12, 0), (7, 1)) else None), .50)
        for b, m in lead:
            t = D0 + (p * 16 + b) * G
            if t < T - .05: add(B, t, bell(m + 12 * p * (b % 4 == 0), .5), .115, (-.25, .25)[int(b * 2) % 2], 8)
        for b, c in ((0, (51, 54, 58)), (4, (49, 54, 58)), (8, (51, 56, 59)), (12, (53, 56, 61))):
            t = D0 + (p * 16 + b) * G
            if t < T - .05: add(B, t, stab(c, min(3.6 * G, T - t)), .13, wide=12)
    MU[:] += B * duck[:, None]
# ------------------------------------------------------------------ level and tone, by the numbers
def match(x, tg):
    """Three gentle passes: tone balance per section (max 7 dB a band), then loudness every half second (max 7 dB)."""
    for it in range(3):
        f, t, Z = stft(x.T, SR, nperseg=4096, noverlap=3072); gs = []
        for (a, b), want in zip(zip(SEC, SEC[1:]), tg["tone"]): have = tone(x, SR, a, b); gs.append(np.clip((np.array(want) - have) * .75, -7, 7))
        cen = np.array([(a + b) / 2 for a, b in zip(SEC, SEC[1:])]); tt_ = np.concatenate([[s + .05, e - .05] for s, e in zip(SEC, SEC[1:])]); gg = np.repeat(np.array(gs), 2, 0); curve = np.array([np.interp(np.log2(np.maximum(f, 20)), np.log2(BC), g) for g in gg]); g = np.array([np.interp(t, tt_, curve[:, k]) for k in range(len(f))]); x = istft(Z * 10**(g[None] / 20), SR, nperseg=4096, noverlap=3072)[1].T[:N]; x = np.vstack([x, np.zeros((N - len(x), 2))]) if len(x) < N else x
        d = np.clip(np.array(tg["rms"][:len(rms(x, SR))]) - rms(x, SR), -7, 7); k = np.interp(np.arange(N) / SR, np.arange(len(d)) * .5 + .25, np.convolve(np.pad(d, 1, mode="edge"), [.2, .6, .2], "valid")); x = x * 10**(k[:, None] / 20)
    return x
def limiter(x, ceil=.80):
    pk = np.abs(x).max(1); L = int(.0025 * SR); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(pk, (L, L)), 2 * L + 1).max(1); g = np.minimum(1, ceil / np.maximum(from_, 1e-6)); r = np.exp(-1 / (.055 * SR)); o = np.empty(N); v = 1.
    for i in range(N): v = min(g[i], 1 - (1 - v) * r); o[i] = v
    k = np.hanning(2 * L + 1); return x * np.convolve(np.pad(o, L, mode="edge"), k / k.sum(), "valid")[:, None]
def lufs(p): s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; return {k: float(re.search(k + r":\s+(-?[\d.]+)", s)[1]) for k in ("I", "LRA", "Peak")}
if __name__ == "__main__":
    out = sys.argv[1].rstrip("/") + "/"; os.makedirs(out, exist_ok=True); effects(); beat(); fx, mu = room(FX, 1.0, k=.16), room(MU, 1.5, 300, 6500, .13); sf.write(out + "fx.wav", norm(fx) * .9, SR); sf.write(out + "music.wav", norm(mu) * .9, SR); tg = json.load(open(R + "assets/gtr_remake/sound_targets.json"))
    x = np.tanh(match(fx * 1.0 + mu * .9, tg) * 1.0); fade = np.minimum(1, np.minimum(np.arange(N) / (.004 * SR), (N - 1 - np.arange(N)) / (.030 * SR)))[:, None]; g = 1.
    for _ in range(4): y = limiter(x * g) * fade; sf.write(out + "mix.wav", y, SR, subtype="PCM_24"); m = lufs(out + "mix.wav"); g *= 10**((-14.1 - m["I"]) / 20);
    print("mix", m, "want I -14.1 LRA 8.3 Peak -2.0", "length", round(len(y) / SR, 4)); print("rms diff dB per 0.5 s", [round(a - b, 1) for a, b in zip(rms(y, SR), tg["rms"])]); print("tone diff dB", [[round(a - b, 1) for a, b in zip(tone(y, SR, s, e), w)] for (s, e), w in zip(zip(SEC, SEC[1:]), tg["tone"])])
