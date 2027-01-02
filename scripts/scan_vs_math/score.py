"""score.py OUT_DIR : the sound of the reel. Writes music.wav, hits.wav, air.wav and mix.wav (48 kHz, 17.2667 s).

Recordings only, no tones made in code: one matched set of loops ("Honor", C sharp minor), drum hits, a crash, the sea and a caxixi (seeds in a basket) from
GarageBand's sound library on this Mac. Free to use inside your own soundtrack, not to pass on as single files, so they are read from /Library and never
copied into the project. Nothing of the original reel is in it.
It follows the picture, not a guess: film.py's own zoom curve closes the filter as the camera dives and opens it on the way out, every camera kick has its
air and its thump on the same frame, sand is heard while sand flies past. Tools come from scripts/gtr_remake/sound.py."""
import os, sys, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, ROOT + "/scripts/gtr_remake"]
import film, sound as g
SR = g.SR; N = g.N = int(round(film.N / 30 * SR)); g.T = film.N / 30; g.G = .25      # 120 beats a minute
g.TUNED = {n: (0, 122) for n in ("Honor Synth Arp", "Honor Synth", "Honor Piano", "Honor Sub Bass", "Honor Beat")}; g.TUNED["Remix Shaker 02"] = (0, 120)
T = lambda f: f / 30; DM = "Drum Machine Designer/"; BAR1, STOP, CARD = T(20), T(437), T(film.CARD); rng = np.random.default_rng(12)
tt = np.arange(N) / SR * 30                                    # the frame number at every sample
def curve(K): return np.interp(tt, [k[0] for k in K], [k[1] for k in K])[:, None]
def at_level(x, db, a=None, b=None): q = x if a is None else x[int(T(a) * SR):int(T(b) * SR)]; m = (q ** 2).mean(1); m = m[:len(m) // 2400 * 2400].reshape(-1, 2400).mean(1); m = np.sort(m)[-max(1, len(m) // 2):].mean(); return x * g.lin(db - 10 * np.log10(m + 1e-12))      # loudness of its louder half
def sweep(x, cut, kind="lp", width=1.3):
    """a filter that moves: cut = corner in Hz for every sample; mixes neighbouring fixed filters"""
    C = np.geomspace(250, 16000, 13); pos = np.interp(np.log2(np.clip(cut, C[0], C[-1])), np.log2(C), np.arange(len(C))); y = np.zeros_like(x)
    for i, c in enumerate(C):
        w = np.clip(1 - np.abs(pos - i), 0, 1)
        if w.max() > 0: y += w[:, None] * (g.flt(x, None, c) if kind == "lp" else g.flt(x, c / width, min(c * width, 20000)))
    return y
def loop(n, a, b, lo=None, hi=None): B = np.zeros((N, 2)); g.lay(B, n, T(a), T(b), BAR1, lo, hi); return B
z = film.near(np.minimum(tt, film.CARD)); speed = np.abs(np.gradient(film.near(np.arange(0, film.N, .25)), .25)); speed = np.interp(tt, np.arange(0, film.N, .25), speed) * (tt < film.CARD)      # octaves per frame
depth = 2 ** (10.6 + .40 * (z - 3.58))                          # filter corner: about 1.5 kHz at 12 mm, 14 kHz at 3 m
depth = np.where(tt < 335, depth, np.maximum(depth, np.interp(tt, [335, 384], [1500, 16000])))
def music():
    o = {}                                                     # the arp's two sides are recorded against each other and lose 5 dB on a phone's single speaker; one side turned over, they add up
    o["arp"] = at_level(sweep(loop("Honor Synth Arp", 0, 437) * [1, -1], depth), -16.5, 20, 230) * curve([(0, 1.1), (110, 1.1), (140, 1.0), (260, 1), (300, 1.3), (335, 1.3), (372, 1.0), (440, 1.0)])
    o["synth"] = at_level(sweep(loop("Honor Synth", 80, 437), depth * .8), -27, 140, 230) * curve([(80, 0), (140, 1), (290, 1.25), (340, 1.1), (440, 1.15)])
    o["piano"] = at_level(loop("Honor Piano", 20, 437), -22, 20, 230); o["sub"] = at_level(loop("Honor Sub Bass", 20, 437), -24, 20, 230) * curve([(20, .95), (140, .8), (260, .95), (440, .85)])
    b = loop("Honor Beat", 140, 259) + loop("Honor Beat", 380, 437); o["beat"] = at_level(b, -23, 140, 259)
    sh = g.flt(loop("Remix Shaker 02", 80, 259) + loop("Remix Shaker 02", 380, 437), 1500, 9000); k = 4 * np.sqrt((sh ** 2).mean()); o["shaker"] = at_level(np.tanh(sh / k) * k, -33, 140, 259) * curve([(80, 0), (95, .8), (440, 1)]); return o
def one(p): return g.one(DM + p)
def hits():
    B = np.zeros((N, 2)); boom, slam, crash, impact, kick = one("Pile Driver GB/Boom_PileDriver_GB"), one("Trap Door GB/Slam_TrapDoor_GB"), one("Silverlake GB/Crash_Silverlake_GB"), one("Deep Tech GB/Impact_DeepTech_GB"), one("Beat Machine GB/Sub_BeatMachine_GB"); s = lambda d: int(d * SR)
    for i, (a, b, o) in enumerate(film.PULSE[1:]):             # each camera kick: a thump, a little lower every time
        add = lambda x, v: g.add(B, T(a), x, v); big = a in (20, 260, 335)
        add(g.fade(g.bend(boom[:s(2)], -1 - i)[:s(.75 if big else .45)], .001, .3), -11 if big else -14); add(g.fade(impact[:s(.35)], .001, .1), -16 if big else -19)
        if big: add(g.fade(slam[:s(.6)], .001, .3), -20)
    for f, v in ((125, -23), (215, -23), (290, -22), (350, -23)): g.add(B, T(f), one("Beat Machine GB/Click_BeatMachine_GB"), v)      # a new caption
    for f, v in ((140, -24), (228, -25), (305, -25), (324, -25)): g.add(B, T(f), one("Deep Tech GB/Click_DeepTech_GB"), v)            # the slider is taken and let go
    g.add(B, T(350), g.fade(g.flt(crash[:s(1.0)], 500)[::-1] * np.linspace(0, 1, s(1.0))[:, None] ** 1.3, .05, .004), -15)           # the way out rises into the landing
    for x, v in ((g.fade(impact, .001, .1), -11), (g.fade(g.bend(boom[:s(2)], -3)[:s(1.0)], .001, .5), -11), (g.fade(crash[:s(1.6)], .001, 1.0), -21)): g.add(B, T(380), x, v)
    B[int(STOP * SR):] = 0; g.add(B, CARD - .245, one("Silverlake GB/Noise_Sweep_Silverlake_GB"), -17); e = np.zeros((N, 2)); add = lambda x, v: g.add(e, CARD, x, v)                                             # a breath, then the card
    add(g.fade(g.bend(boom, -4)[:s(2.55)], .001, 1.6), -5); add(g.fade(g.bend(one("Crate Digger GB/Sub_CrateDigger_GB"), -2)[:s(1.8)], .004, .9), -11); add(g.fade(slam, .001, .5), -10); add(g.fade(g.bend(crash, -3)[:s(2.55)], .001, 1.4), -14); add(g.fade(g.peak(g.part("Honor Piano")[:s(2.55)].astype(np.float64)), .001, 1.2), -8)
    hold = np.zeros((N, 2)); pad = g.part("Honor Synth").astype(np.float64); low = g.part("Honor Sub Bass").astype(np.float64)
    for x, v in ((g.flt(pad[:s(2.6)], None, 2600), -24), (low[:s(2.6)], -25)): x = at_level(np.pad(x, ((0, max(0, N - len(x))), (0, 0))), v, 0, 60)[:len(x)]; g.add(hold, CARD, g.fade(x, .02, .1))
    e = g.room(e + hold * np.interp(tt, [440, 452, 510], [.35, 1, 1])[:, None], 1.8, 200, 7000, .25); return B + e
def air():
    even = lambda w: w / (np.sqrt(np.convolve((w ** 2).mean(1), np.ones(4800) / 4800, "same"))[:, None] + 1e-3)
    B = np.zeros((N, 2)); sea = g.rd(g.AL + "Sound Effects/Ambience Nature/Crystal Clear Waves.wav").astype(np.float64)[:N + SR]
    f, _, Z = g.stft(sea.T, SR, nperseg=8192, noverlap=6144); w = g.istft(np.abs(Z) * np.exp(2j * np.pi * rng.random(Z.shape)), SR, nperseg=8192, noverlap=6144)[1].T[:N]; w = even(g.flt(w, 120))      # the sea without its bubbles: same colour of sound, loose phases, so only the rush of air is left
    w = w * .1; v = np.clip((speed - .006) / .16, 0, 1.25)
    cut = np.where(tt < 335, 380 + 700 * np.clip((z - 3.5) / 8, 0, 1) + 1300 * v, 340 * 2 ** np.interp(tt, [335, 372], [0, 3.3])); B += sweep(w, cut, "bp", 2.0) * (v ** 1.35)[:, None] * 2.1      # every rush of the camera
    B += grain(); B[int(STOP * SR):] *= 0; return B
def grain():                                                    # what the picture is made of; the eye version has water here
    cax = g.rd(g.loop("African Rain Caxixi 01")).astype(np.float64); import librosa
    grains = [g.peak(g.fade(x[max(0, k - 200):k + int(d * SR)], .001, d * .6)) for x, d in ((g.flt(cax, None, 7500), .07),) for k in librosa.onset.onset_detect(y=x.mean(1).astype(np.float32), sr=SR, units="samples", backtrack=False) if k + 9600 < len(x)]
    G = np.zeros((N, 2)); w_mm = 2 ** z
    for i in range(0, N, int(.006 * SR)):                       # sand: many small seeds and sticks while sand flies past, a few while the camera rests in it
        f = tt[i]; near = np.clip(1.4 - abs(np.log2(w_mm[i] / 45)) / 2.6, 0, 1) if f < film.CARD - 4 else 0; p = near * (min(1, speed[i] / .12) * .45 + (.045 if 286 < f < 335 else 0))
        if rng.random() < p: x = grains[rng.integers(len(grains))]; x = g.bend(x, float(rng.uniform(-10, -1))); g.add(G, i / SR + float(rng.uniform(0, .02)), x, float(rng.uniform(-36, -25)), float(rng.uniform(-.7, .7)))      # loose timing: an even grid of 6 ms would buzz
    return G
def main(out):
    out = out.rstrip("/") + "/"; g.CACHE = out + "cache/"; os.makedirs(g.CACHE, exist_ok=True); M = music(); m = sum(M.values())
    duck = 1 - .32 * np.exp(-np.maximum(0, tt[:, None] - np.array([p[0] for p in film.PULSE[1:]] + [380.])) / 5.) * (tt[:, None] >= np.array([p[0] for p in film.PULSE[1:]] + [380.])); m = m * duck.min(1)[:, None]      # the music leans back for every kick
    def ride(x):
        """a slow hand on the fader: the music and the air stay within about a decibel until the stop"""
        w = g.flt(x, 90); e = np.convolve((w ** 2).mean(1), np.ones(int(1.1 * SR)) / int(1.1 * SR), "same")[::480]; L = 10 * np.log10(e + 1e-9); j = np.arange(len(L)) * 480 / SR * 30; body = (j > 12) & (j < 425); d = np.clip(np.median(L[body]) - L, -5, 5); d = np.interp(j, j[body], d[body]); return g.lin(np.interp(tt, j, np.convolve(np.pad(d, 30, mode="edge"), np.ones(61) / 61, "valid")) * .85)[:, None]
    k = int(STOP * SR); m[k - int(.03 * SR):k] *= np.linspace(1, 0, int(.03 * SR))[:, None]; m[k:] = 0; h, a = hits(), air(); r = ride(m + h + a) * (tt[:, None] < film.CARD) + (tt[:, None] >= film.CARD); m, h, a = m * r, h * r, a * r
    for n, x in (("music", m), ("hits", h), ("air", a)): sf.write(out + n + ".wav", np.clip(x, -1, 1), SR)
    x = m + h + a; ends = np.minimum(1, np.minimum(np.arange(N) / (.004 * SR), np.interp(tt, [508, 517.5], [1, 0])))[:, None]; gain = 2.; tail = np.ones(N)[:, None]
    for _ in range(6): 
        y = g.limiter(np.tanh(x * gain * .9) / .9) * tail; L = 10 * np.log10(np.convolve((y ** 2).mean(1), np.ones(9600) / 9600, "same") + 1e-9); want = np.interp(tt, [455, 466, 480, 495, 517], [-15, -19, -24.5, -29.5, -32])      # the last hit dies away at the pace of the original's
        d = np.clip(want - L, -9, 9) * np.interp(tt, [452, 462], [0, 1]); tail = tail * g.lin(np.convolve(np.pad(d[::480], 8, mode="edge"), np.ones(17) / 17, "valid").repeat(480)[:N])[:, None]
        y = y * ends; sf.write(out + "mix.wav", y, SR, subtype="PCM_24"); q = g.lufs(out + "mix.wav"); gain *= g.lin((-14.0 - q["I"]) * .9)
    print("mix", q, "| length", round(len(y) / SR, 4)); print("level of each part, dB:", {n: round(float(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)), 1) for n, v in {**M, "hits": h, "air": a}.items()})
    r = np.sqrt((y[:len(y) // 12000 * 12000].reshape(-1, 12000, 2) ** 2).mean((1, 2))); print("dB per quarter second:", " ".join(f"{20 * np.log10(v + 1e-6):.0f}" for v in r))
if __name__ == "__main__": main(sys.argv[1])
