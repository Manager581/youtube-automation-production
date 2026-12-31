"""sound.py OUT_DIR : the sound of the reel. Writes hits.wav, bass.wav, chords.wav, voice.wav, deep.wav and mix.wav (48 kHz, 28.9333 s).

What goes in
  studio recordings    loops, drum hits, brass, orchestra, an 808 and vinyl noise from GarageBand's sound library on this Mac (free to use inside your own
                       soundtrack, not to pass on as single files: they are read from /Library and never copied into the project)
  the clips' own sound engine, ice, desk and keyboard, generated together with the picture (assets/gtr_remake/clips/*.mp4, local only). Not a recording of a real R34
  a chopped deep voice our own takes from the local voice engine (voice_takes.py -> assets/gtr_remake/voice/*.wav, local only), cut into wordless syllables
What steers it, numbers and names only
  assets/gtr_remake/sound_recipe.json    which sound is used where, the level of every layer, loudness and brightness of the original's layers over time
  assets/gtr_remake/sound_targets.json   loudness per half second, tone per part and per 100 ms of the finished original
No sound of the original is in the result, and its melody is not copied: the notes are our own loops' (same key, same speed).
Needs rubberband, afconvert and ffmpeg. Decoded and tuned loops are kept in OUT_DIR/cache. Check a result with measure/sound_check.py, then let the owner listen:
the first version (tones made in numpy) passed every gate and was rejected by ear (2026-12-31)."""
import sys, os, re, json, glob, subprocess, warnings, numpy as np, soundfile as sf, librosa; warnings.filterwarnings("ignore")
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import fftconvolve, butter, sosfiltfilt, stft, istft
from scipy.ndimage import median_filter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = R + "assets/gtr_remake/"
from sound_targets import SEC, BC, FINE, rms, tone, fine
LOOPS, UB, AL = "/Library/Audio/Apple Loops/Apple/", "/Library/Application Support/Logic/Ultrabeat Samples/", "/Library/Application Support/Logic/Alchemy Samples/"; HORN = "/Library/Application Support/GarageBand/Instrument Library/Sampler/Sampler Files/"
SR = 48000; T = 868 / 30; N = int(round(T * SR)); G = .3435; D0 = 19.54; BAR = 8 * G; B0 = D0 - 7 * BAR; BRK, LAKE = 13.36, 16.17      # G = one beat of the grid; B0 first bar line, BRK break, LAKE ice, D0 drop
RC = json.load(open(A + "sound_recipe.json")); CACHE = None; _c = {}
lin = lambda d: 10**(d / 20)
# ---------------------------------------------------------------- small tools
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfiltfilt(butter(o, lo, "hp", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfiltfilt(butter(o, hi, "lp", fs=SR, output="sos"), x, axis=0)
    return x
def fade(x, a=.002, b=.012): x = x.copy(); i, j = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(b * SR))); x[:i] *= np.linspace(0, 1, i)[:, None]; x[-j:] *= np.linspace(1, 0, j)[:, None]; return x
def sides(p): return np.array([min(1, 1 - p), min(1, 1 + p)])
def add(B, t, x, g=0., pan=0.): i = int(round(t * SR)); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; B[i:i + len(x)] += x * lin(g) * sides(pan)
def peak(x): return x / (np.abs(x).max() + 1e-9)
def drive(x, k): return np.tanh(k * peak(x)) / np.tanh(k)
def bend(x, a, b=None):
    """tape style: pitch and speed together, from a to b semitones"""
    ph = np.cumsum(2**(np.linspace(a, a if b is None else b, len(x) * 4) / 12)); ph = ph[ph < len(x) - 1]; return np.stack([np.interp(ph, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def room(x, d=1., lo=250, hi=6500, k=.2):
    q = np.random.default_rng(7); t = np.arange(int(d * SR)) / SR; w = []
    for c in (0, 1): ir = flt((q.standard_normal(len(t)) * np.exp(-t * 5.5 / d))[:, None], lo, hi)[:, 0]; w.append(fftconvolve(x[:, c], ir / np.sqrt((ir**2).sum()))[:len(x)])
    return x + k * np.stack(w, 1)
def dering(x, times=3):
    """takes steady whistles out of a noisy recording: narrow peaks of its average spectrum above 3.5 kHz are brought down to their surroundings"""
    for _ in range(times):
        f, t, Z = stft(np.asarray(x, np.float64).T, SR, nperseg=8192, noverlap=6144); a = np.sqrt((np.abs(Z)**2).mean((0, 2)) + 1e-14); g = np.where(f > 3500, np.minimum(1, median_filter(a, 81) / a), 1.); g = np.minimum(g, np.minimum(np.r_[1, g[:-1]], np.r_[g[1:], 1]))
        y = istft(Z * g[None, :, None], SR, nperseg=8192, noverlap=6144)[1].T; x = y[:len(x)] if len(y) >= len(x) else np.pad(y, ((0, len(x) - len(y)), (0, 0)))
    return x
def rd(p, clean=False):
    if p not in _c: y, s = sf.read(p, always_2d=True, dtype="float32"); y = np.repeat(y, 2, 1) if y.shape[1] == 1 else y[:, :2]; y = y if s == SR else librosa.resample(y.T, orig_sr=s, target_sr=SR).T; _c[p] = dering(y).astype(np.float32) if clean else y
    return _c[p]
# ---------------------------------------------------------------- where the recordings come from
slug = lambda n: re.sub(r"[^A-Za-z0-9]+", "_", n)
def made(name, *cmds):
    """a file in the cache, made once by the given commands"""
    p = CACHE + name
    if not os.path.exists(p):
        for c in cmds: subprocess.run([x.replace("{out}", p) for x in c], check=True, capture_output=True)
    return p
def loop(n): return made(f"loop_{slug(n)}.wav", ["afconvert", "-f", "WAVE", "-d", "LEI16@44100", glob.glob(LOOPS + f"*/{n}.caf")[0], "{out}"])
TUNED = {"Longing Strings 01": (3, 82), "Longing Bass": (3, 82), "Crossroads Sub Bass": (0, 89), "Crossroads Bells": (0, 89), "Crossroads Synth 01": (0, 89), "Crossroads Synth 02": (0, 89), "Noisy Vox": (0, 100), "Stone Cold Orchestra Hits": (2, 96), "City Nights Violin Lead": (-4, 97), "Funk Era Brass": (3, 94)}      # semitones to our key (E-flat minor), own speed
def part(n): s, bpm = TUNED[n]; return rd(made(f"part_{slug(n)}.wav", ["rubberband", "-q", "-3", "-t", f"{bpm / (60 / (2 * G)):.6f}", "-p", str(s), loop(n), "{out}.t.wav"], ["ffmpeg", "-v", "error", "-y", "-i", "{out}.t.wav", "-af", "aresample=48000:resampler=soxr", "-ac", "2", "-c:a", "pcm_f32le", "{out}"], ["rm", "{out}.t.wav"]))
def clipfile(n): return made(f"clip_{n}.wav", ["ffmpeg", "-v", "error", "-y", "-i", A + f"clips/{n}.mp4", "-vn", "-ac", "2", "{out}"])
def clip(n, t, d): y = rd(clipfile(n), n[0] == "N"); return fade(peak(y[int(t * SR):int((t + d) * SR)].astype(np.float64)), .001, .03)
def one(n): return peak(rd(UB + n + ".aif", "Silverlake" in n).astype(np.float64))
def source(s): k, n = s.split(":", 1); return rd(loop(n), n.startswith("Dirty Conga")) if k == "loop" else rd(UB + n) if k == "hit" else rd(clipfile(n), n[0] == "N")
def take(k, depth): return rd(made(f"voice_{k}_{depth}.wav", ["rubberband", "-q", "-3", "-p", str(depth), A + f"voice/{k}.wav", "{out}"]))
def lay(B, n, t0, t1, at, lo=None, hi=None, pan=0., rest=None):
    """studio part n, its first bar line at film time `at`, repeated to fill t0..t1; silent between the two beats of `rest` in every 32"""
    x = part(n); x = flt(x, lo, hi) if lo or hi else x; i0, i1 = int(t0 * SR), int(min(t1, T) * SR); y = fade(x[(np.arange(i0, i1) - int(round(at * SR))) % len(x)], .004, .012) * sides(pan)
    if rest: k = ((np.arange(i0, i1) / SR - at) / G) % 32; y = y * np.interp(k, [rest[0] - .06, rest[0], rest[1] - .06, rest[1]], [1, 0, 0, 1])[:, None]
    B[i0:i1] += y
# ---------------------------------------------------------------- single hits: each at its measured moment and measured strength
_MB = librosa.filters.mel(sr=44100, n_fft=2048, n_mels=48, fmin=35, fmax=17000)
def strength(x):
    """loudest tone patch of the first third of a second, in dB: the same yardstick the original's hits were measured with"""
    y = librosa.resample(x.mean(1), orig_sr=SR, target_sr=44100).astype(np.float32); y = np.concatenate([np.zeros(512, np.float32), y[:441 * 32 + 2048]]); y = np.pad(y, (0, max(0, 441 * 32 + 2560 - len(y)))); i = np.arange(2048)[None] + 441 * np.arange(32)[:, None]
    return 10 * np.log10(((np.abs(np.fft.rfft(y[i] * np.hanning(2048), axis=1))**2) @ _MB.T).max() + 1e-9)
def sounds(layers, longest=.7):
    o = []
    for l in layers: y = source(l["src"]); a = int(l["t"] * SR); x = fade(y[a:a + int(min(l["d"], longest) * SR)].astype(np.float64), .001, .015); o.append((x, l["rel"] - strength(x)))
    return o
def strike(B, pick):
    """the recording chosen for each group of hits, the runner-up quietly under it"""
    for h in RC["hits"]:
        if pick(h):
            for (x, v), r in zip(sounds([dict(l, rel=0) for l in h["layers"]]), (0, -7)):
                for t, g in h["hits"]: add(B, t, x, v + g + r)
def beat(B, name):
    b = next(b for b in RC["beat"] if b["name"] == name); off, step = dict(kick=(0, 2), snare=(1, 2), hat=(.667, 1))[name]
    for i, t in enumerate([t for t in (.335 + (off + step * n) * G for n in range(60)) if t < 13.2]):
        for x, v in _beat.setdefault(name, sounds(b["layers"], 9)): add(B, t, x, v + b["level"] - (3 if name == "hat" and i % 2 == 0 else 0))
_beat = {}
# ---------------------------------------------------------------- voice, brass, orchestra
def talk(B, a, b):
    """wordless syllables of our own takes, tuned down and roughened, inside a small room"""
    for o in RC["voice"]:
        if a <= o["t"] < b: d = min(o["len"], o["d"] + .05); x = peak(take(o["take"], o["depth"])[int(o["at"] * SR):int((o["at"] + d) * SR)].astype(np.float64)); x = drive(x, o["rough"]) if o["rough"] else x; add(B, o["t"], fade(x / (np.sqrt((x**2).mean()) + 1e-9) * .1, .005, .025), o["lv"] + 28)
    B[:] = flt(room(B, .55, 300, 4500, .45), 220, 4800)
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
def bank(d):
    o = {}
    for f in sorted(glob.glob(HORN + d + "/**/*.wav", recursive=True)):
        q = re.search(r"[ _]([A-G]#?)(-?\d)\.wav$", f)
        if q: o.setdefault(NOTE[q[1]] + 12 * (int(q[2]) + 1), []).append(f)
    return o
def note(b, m, rr=0): k = min(b, key=lambda z: (abs(z - m), z)); y = rd(b[k][rr % len(b[k])]).astype(np.float64); return bend(y, m - k) if m != k else y
CHORD = dict(Eb=(51, 54, 58, 63, 66, 70), Bb=(46, 53, 58, 65, 70, 74), B=(47, 54, 59, 63, 66, 71), Ab=(44, 51, 56, 59, 63, 68)); LOW = dict(Eb=39, Bb=34, B=35, Ab=32); HIT = dict(Eb=.040, Bb=1.010, B=1.960, Ab=1.960)      # HIT: where each chord sits in the orchestra loop
def chord(k): return next(c for e, c in ((5, "Eb"), (8, "Bb"), (13, "Eb"), (16, "Bb"), (21, "B"), (24, "Bb"), (27, "B"), (99, "Ab")) if k < e)
STAB = [(0, .95), (1, .45), (1.5, 1.3), (3, .85), (4.1, .75), (5, .9), (6.1, .7), (6.85, .65), (7.5, .45), (8, .95), (9, .5), (9.5, 1.3), (11, .95), (12, .9), (13, .95), (14, 1.35), (15.45, .5), (16, .95), (17, .5), (17.5, 1.3), (19, .95), (20.1, .85), (21, .95), (22, .8), (22.8, .65), (23.5, .45), (24, .9), (25, .45), (25.4, 1.3), (26.75, .6)]      # start and length in beats after the drop: when the original's chord layer opens
def brass(H, c, d, rr):
    n = int((d + .35) * SR); o = np.zeros((n, 2)); q = CHORD[c]
    for m, b, g, p in ((LOW[c], "tuba", -2, 0), (q[0], "bone", 0, -.35), (q[1], "bone", -1, .3), (q[2], "bone", -1, -.15), (q[2], "horn", -3, .45), (q[3], "horn", -3, -.45), (q[3], "trumpet", -5, .25), (q[4], "trumpet", -5, -.25), (q[5], "trumpet", -7, 0)): x = note(H[b], m, rr)[:n]; o[:len(x)] += peak(x) * lin(g) * sides(p)
    return fade(peak(o[:int(d * SR)]), .001, .05)
def orchestra(c, d): a = int(HIT[c] * SR); return fade(peak(part("Stone Cold Orchestra Hits")[a:a + int(min(d, .80) * SR)].astype(np.float64)), .001, .05)
# ---------------------------------------------------------------- every layer on its own: name -> (bus, film part, sound); the first digit of the name is the part
def elements():
    X = {}; dm = "Drum Machine Designer/"; slam = one(dm + "Trap Door GB/Slam_TrapDoor_GB"); boom = one(dm + "Pile Driver GB/Boom_PileDriver_GB"); wash = one(dm + "Silverlake GB/Crash_Silverlake_GB"); glass = one("Major Crush/SS_Kit03_Crash"); crack = one("Gritty Funk/SS_Kit05_Snare_1"); s = lambda d: int(d * SR)
    H = dict(tuba=bank("Tuba Solo/Tuba_stac_ff1"), bone=bank("Trombones/Trombones_stac_ff1"), horn=bank("French Horns/French Horns_stac_f1"), trumpet=bank("Trumpets/Trumpets_stac_f1")); swell = bank("French Horns/French Horns_cre2_2s_mf-f"); vin = peak(rd(AL + "Sound Effects/Technology/Vinyl Noise 7 Long.wav").astype(np.float64))
    def el(n, bus, f):
        if n in RC["levels"]: B = np.zeros((N, 2)); f(B); X[n] = (bus, int(n[0]), B.astype(np.float32))
    def each(ts, x, g=0.): return lambda B: [add(B, t, x, g) for t in ts]
    def vinyl(a, b): return lambda B: B.__setitem__(slice(s(a), s(b)), fade(vin[(np.arange(s(a), s(b)) + SR) % len(vin)], .05, .05))
    # 0: photo, desk, laptop, stitching. The drop's song, muffled, on a worn record; horns, violin, a rough voice
    for q in ("kick", "snare", "hat"): el("0 " + q, "hits", lambda B: beat(B, q))
    el("0 effects", "hits", lambda B: strike(B, lambda h: h["group"] == "fx"))
    def desk(B):
        for t in (.915, 1.30): add(B, t, one("Steely Beats/WA_gpark_perc4")[:s(.3)], -9)      # shutter
        for t, c, g in ((.915, ("H01", 1.82, .20), -10), (1.30, ("H01", 1.82, .20), -10), (1.98, ("H02", .88, .34), -8), (2.30, ("H02", 4.0, .45), -14), (2.72, ("K02", 1.02, .2), -12), (2.90, ("H02", 4.0, .45), -13), (3.43, ("K02", 1.02, .25), -9), (4.0, ("K03", 2.52, .16), -11), (4.27, ("H02", 4.05, .3), -16), (4.80, ("K03", 4.42, .16), -11), (5.45, ("K03", 5.15, .16), -11), (5.60, ("K03", 3.44, .16), -12), (7.43, ("K03", 2.52, .16), -10), (7.50, ("H02", .88, .34), -13), (8.36, ("H02", 4.0, .46), -10), (8.86, ("H02", 4.0, .40), -13), (9.02, ("H02", .88, .34), -11), (9.20, ("K02", 1.02, .2), -10), (10.19, ("K03", 4.42, .16), -10), (12.22, ("K03", 2.52, .16), -10), (12.60, ("H02", .88, .34), -13)): add(B, t, clip(*c), g)
        key = (1.17, 1.82, 2.02, 2.54, 3.45, 4.15, 4.43, 5.0, 5.16, 5.5, 5.65)
        for i, t in enumerate((5.93, 6.06, 6.16, 6.26, 6.36, 6.53, 6.63, 6.73, 6.83, 6.96, 7.06, 7.19, 10.46, 10.56, 10.66, 10.76, 10.90, 11.0, 11.1, 11.2, 11.3, 11.4, 11.56, 11.76, 11.86)): add(B, t, clip("K03", key[(i * 4) % 11] - .01, .10), -17, (-.3, .3)[i % 2])
    el("0 desk clips", "hits", desk); el("0 sub", "bass", lambda B: lay(B, "Crossroads Sub Bass", 0, BRK, B0, rest=(21, 24))); el("0 vinyl", "chords", vinyl(0, BRK)); el("0 shouts", "voice", lambda B: talk(B, 0, 13.4))
    for n, p in (("0 muffled 01", "Crossroads Synth 01"), ("0 muffled 02", "Crossroads Synth 02"), ("0 muffled bells", "Crossroads Bells")): el(n, "chords", lambda B: lay(B, p, 0, BRK, B0, 170, 3200))
    el("0 funk brass", "chords", lambda B: lay(B, "Funk Era Brass", 0, BRK, B0, 120, 3200)); el("0 violin", "chords", lambda B: lay(B, "City Nights Violin Lead", B0 + 2 * BAR - .05, BRK, B0 + 2 * BAR, 250))
    # 1: the break, four big hits, then an engine starting
    four = (13.385, 14.075, 14.765, 15.455); el("1 vinyl", "chords", vinyl(BRK, LAKE)); el("1 hits", "hits", lambda B: strike(B, lambda h: h["group"] == "break" and len(h["hits"]) == 4)); el("1 effects", "hits", lambda B: strike(B, lambda h: h["group"] == "break" and len(h["hits"]) != 4)); el("1 booms", "hits", each(four, fade(bend(boom[:s(1.2)], -4)[:s(.62)], .001, .2))); el("1 slams", "hits", each(four, fade(slam[:s(.17)], .001, .10))); el("1 body", "hits", each(four, fade(bend(one("Indie Disco/SS_Kit04_Bass"), -3)[:s(.40)], .001, .15)))
    el("1 rise", "hits", each([LAKE - .62], fade(wash[:s(.62)][::-1] * np.linspace(0, 1, s(.62))[:, None]**1.5, .02, .004))); el("1 desk clips", "hits", lambda B: (add(B, 13.80, clip("K03", 2.52, .16)), add(B, 15.28, clip("K03", 4.42, .16), -3), add(B, 15.56, flt(clip("K03", 5.15, .16), 900), -6)))
    el("1 engine start", "hits", lambda B: (add(B, 15.68, fade(clip("K03", .66, .50), .22, .02)), add(B, 15.80, fade(bend(clip("N07", 0., .32), -6, -3), .20, .02), -1))); el("1 tail", "chords", lambda B: lay(B, "Longing Strings 01", BRK, LAKE, B0, 150)); el("1 bass", "bass", each((13.44, 14.13, 14.82, 15.51), fade(part("Longing Bass")[s(5.5):][:s(.62)].astype(np.float64), .004, .2)))
    # 2: the ice. The drift clips' own engine as the wall, breaking glass, spray, the deep voice, then the big crack
    el("2 Noisy Vox", "chords", each([LAKE], fade(part("Noisy Vox")[:s(3.4)].astype(np.float64), .01, .02)))
    for n, t, p, k, bus in (("N08", 1.6, -4, 0, "chords"), ("N19", 2.4, -4, 2.5, "chords"), ("N07", 0., -4, 0, "hits"), ("N10", .8, 0, 0, "hits")): x = bend(clip(n, t, 2.72 * 2**(p / 12)), p); el("2 roar " + n, bus, each([LAKE], fade((drive(x, k) if k else x)[:s(2.70)], .012, .03)))
    def spray(B):
        w = dering(flt(wash[s(.10):], 4500)); w = w / (np.sqrt(np.convolve((w**2).mean(1), np.ones(4800) / 4800, "same"))[:, None] + 1e-4); n = s(.23); h = np.hanning(2 * n)[:, None]; q = np.random.default_rng(34)
        for k in range(int(2.75 * SR / n) + 1): i = int(q.integers(0, max(1, min(len(w), s(2.4)) - 2 * n))); z = w[i:i + 2 * n]; add(B, LAKE - .10 + k * n / SR, (z[::-1] if q.random() < .5 else z)[:, ::1 if q.random() < .5 else -1] * h * .05 * min(1, .3 + k * .2))
    el("2 spray", "hits", spray); el("2 horns", "chords", lambda B: [add(B, 18.84 - 2.0, fade(peak(note(swell, m)[s(.25):])[:s(2.02)], .2, .02), 0, p) for m, p in ((51, -.4), (54, .4), (58, -.2), (63, .2))]); el("2 synth", "chords", lambda B: lay(B, "Crossroads Synth 02", LAKE, D0, LAKE - 16 * G, 110)); el("2 voice", "voice", lambda B: talk(B, 16, 18.88))
    el("2 bass", "bass", lambda B: (lay(B, "Crossroads Sub Bass", LAKE, LAKE + 4.9 * G, LAKE), lay(B, "Crossroads Sub Bass", LAKE + 4.9 * G - .01, D0 - .02, LAKE - 3.1 * G)))
    el("2 ice", "hits", lambda B: [add(B, t, fade(bend(x, -3), .001, .08), g) for t, x, g in ((16.17, glass[:s(.45)], -7), (17.13, glass[:s(.60)], 0), (17.13, crack, -2), (17.64, glass[s(.04):s(.32)], -7), (17.98, glass[:s(.50)], -2), (18.00, crack, -6), (18.30, glass[s(.02):s(.26)], -7), (18.86, glass[:s(.22)], -1), (17.15, clip("N10", .55, .6), -3), (18.0, clip("D03", 4.52, .4), -6))])
    el("2 slam", "hits", lambda B: (add(B, 16.17, slam, -6), add(B, 18.845, slam))); el("2 burst", "hits", lambda B: (strike(B, lambda h: h["group"] == "burst"), add(B, 18.85, fade(clip("N04", 1.05, .62), .001, .15), 24))); el("2 boom", "hits", each([18.845], fade(bend(boom[:s(3)], -6)[:s(.66)], .001, .10))); el("2 suck", "hits", each([19.22], fade(wash[:s(.30)][::-1], .12, .004))); el("2 room", "hits", each([LAKE], fade(flt(clip("N19", 2.5, 2.67), None, 4000), .02, .03)))
    # 3: the drop. The song opens up: gated chords with real brass and orchestra under them
    gun = (21.595, 24.345, 27.09); el("3 main hits", "hits", lambda B: strike(B, lambda h: h["group"] in ("main", "light"))); el("3 toms", "hits", lambda B: strike(B, lambda h: h["group"] == "drop" and len(h["hits"]) >= 4)); el("3 singles", "hits", lambda B: strike(B, lambda h: h["group"] == "drop" and len(h["hits"]) < 4))
    el("3 gunshots", "hits", lambda B: strike(B, lambda h: h["group"] == "gunshot")); el("3 gunshot tails", "hits", each(gun, fade(clip("N04", 1.05, .55), .001, .2))); el("3 slams", "hits", each(gun, slam)); el("3 claps", "hits", each(gun, crack)); el("3 booms", "hits", each((19.54, 25.03), fade(bend(boom[:s(3)], -6)[:s(.6)], .001, .25)))
    el("3 swish", "hits", lambda B: ([add(B, t, one("Epic Electro/WA_electrik_clap3")[:s(.3)]) for t in (19.27, 22.03, 27.57)], [add(B, t, peak(fade(flt(wash[s(.15):s(.42)], 3500, 9000), .06, .17)), g) for t, g in ((24.77, -9), (28.02, -6))])); el("3 bass", "bass", lambda B: lay(B, "Crossroads Sub Bass", D0 - .012, T, D0, rest=(21, 24))); el("3 voice", "voice", lambda B: talk(B, 18.88, 29))
    for n in ("Synth 02", "Synth 01"): el("3 " + n, "chords", lambda B: lay(B, "Crossroads " + n, D0 - .012, T, D0, 110))
    def stabs(f): return lambda B: [add(B, D0 + k * G, f(chord(k), min(d * G, T - D0 - k * G), i)) for i, (k, d) in enumerate(STAB) if D0 + k * G < T - .05]
    el("3 brass", "chords", stabs(lambda c, d, i: brass(H, c, d, i))); el("3 orchestra", "chords", stabs(lambda c, d, i: orchestra(c, d))); miss = set(RC["levels"]) - set(X); assert not miss, f"levels without a layer: {miss}"; return X
beat_of = lambda t: ((t - (D0 if t > LAKE else B0)) / G) % 32      # place inside the four bars that our loops repeat
def root(k): return next(m for e, m in ((10.4, 27), (16, 34), (21, 30), (24, 34), (27, 35), (32, 27)) if k < e)      # E-flat, B-flat, G-flat, B-flat, C-flat, E-flat
def deep():
    """one drum owns the lowest octave: a real 808 at the original's moments and lengths, on the notes of our own bass loop, driven until its overtones carry on small speakers"""
    B = np.zeros((N, 2)); drum = one("Boutique 808/GB_Tasty808_BD4")      # sounds half a semitone above G1
    for t, d in RC["deep"]["hits"]: x = bend(drum, (27 if BRK < t < LAKE else root(beat_of(t + .05))) - 31.5)[:int((d + .03) * SR)]; add(B, t - .005, fade(np.tanh(2.2 * x + .12) - np.tanh(.12), .003, .03))
    return flt(B, 24)
# ---------------------------------------------------------------- balance: every bus follows the loudness, tone and width of the same layer of the original
PARTS = [0, BRK, LAKE, 18.84, 19.50, T]; WIDE = [0, BRK, LAKE, 19.50, T]; FB = np.geomspace(45, 14000, 22); LIM = dict(hits=5, bass=6, chords=6, voice=6)
def level(x, p): a, b = [(0, BRK), (BRK, LAKE), (LAKE, D0), (D0, T)][p]; m = (x[int(a * SR):int(b * SR)]**2).mean(1); m = m[:len(m) // 2400 * 2400].reshape(-1, 2400).mean(1); return 10 * np.log10(np.sort(m)[-max(1, len(m) // 3):].mean() + 1e-12)      # of the loudest third
def loudness(y, sr, h, w): p = np.r_[0, np.cumsum((y**2).mean(1))]; c = np.arange(int(T / h) + 1) * h * sr; a, b = np.clip(c - w / 2 * sr, 0, len(y)).astype(int), np.clip(c + w / 2 * sr, 0, len(y)).astype(int); return 10 * np.log10((p[b] - p[a]) / np.maximum(b - a, 1) + 1e-9)
def bands(y, sr, a, b): x = y[int(a * sr):int(b * sr)].mean(1); F = np.abs(np.fft.rfft(x))**2; f = np.fft.rfftfreq(len(x), 1 / sr); r = (FB[1] / FB[0])**.5; return np.array([10 * np.log10(F[(f >= c / r) & (f < c * r)].sum() / len(x)**2 + 1e-14) for c in FB])
def width(y, sr): return [float((x[:, 0] - x[:, 1]).std() / ((x[:, 0] + x[:, 1]).std() + 1e-9)) for x in (y[int(a * sr):int(b * sr)] for a, b in zip(WIDE, WIDE[1:]))]
def shaped(x, gains, at, freq):
    """time-varying equaliser: gains[i] (dB at freq) holds at film time at[i]"""
    f, t, Z = stft(x.T, SR, nperseg=4096, noverlap=3072); K = np.array([np.interp(np.log2(np.maximum(f, 20)), np.log2(freq), g) for g in gains]); W = np.array([np.interp(t, at, K[:, j]) for j in range(len(f))]); y = istft(Z * 10**(W[None] / 20), SR, nperseg=4096, noverlap=3072)[1].T; return y[:N] if len(y) >= N else np.pad(y, ((0, N - len(y)), (0, 0)))
def toned(x, want, lim):
    C, at = [], []
    for w, a, b in zip(want, PARTS, PARTS[1:]): w = np.array(w); h = bands(x, SR, a, b); g = w - h; ok = (w > w.max() - 50) & (h > h.max() - 70); g = np.where(ok, np.clip(g - np.average(g, weights=10**(w / 20)), -lim, lim), -lim * .5); g = np.convolve(np.pad(g, 1, mode="edge"), [.2, .6, .2], "valid"); C += [g, g]; at += [a + .02, b - .02]
    return shaped(x, C, at, FB)
def widen(x, want):
    """too wide -> narrower; too narrow -> a short, bass-free echo of the middle added to the sides (it vanishes in mono)"""
    m, s = x.mean(1), (x[:, 0] - x[:, 1]) / 2; e = np.zeros(N); d = int(.0113 * SR); e[d:] = m[:-d]; e = flt(e[:, None], 260)[:, 0]; ks, ke, at = [], [], []
    for (a, b), w, h in zip(zip(WIDE, WIDE[1:]), want, width(x, SR)): i, j = int(a * SR), int(b * SR); q = np.sqrt(max(0, min(w, .8)**2 - h**2) * ((m[i:j]**2).mean() + 1e-12) / ((e[i:j]**2).mean() + 1e-12)) if w > h else 0.; ks += [min(1., w / max(h, 1e-6))] * 2; ke += [min(q, 1.2)] * 2; at += [a + .02, b - .02]
    t = np.arange(N) / SR; s = s * np.interp(t, at, ks) + e * np.interp(t, at, ke); return np.stack([m + s, m - s], 1)
def balance(buses):
    o = {}
    for k, x in buses.items():
        L = RC["layers"][k]; h, w, want = L["step"], L["window"], np.array(L["loudness"]); x = toned(x, L["tone"], LIM[k])
        for it in range(2):
            have = loudness(x, SR, h, w); g = want - have
            if k in ("chords", "bass"): g = np.where(have < -75, 0, np.clip(g, -40, (10, 4)[it]))      # opens and closes with the original's chords, 10 ms fine
            elif k == "hits":      # one level per part, then a gentle ride
                if it == 0: c = np.digitize(np.arange(len(g)) * h, [BRK, LAKE, 18.84, D0 - .05]); g = np.array([10 * np.log10(np.mean(10**(want[c == i] / 10)) / np.mean(10**(have[c == i] / 10))) for i in range(5)])[c]
                else: g = np.clip(g, -3, 3)
            else: g = np.where(want < -52, -20, np.clip(g, -24, 30)) * (1 if it == 0 else .6)
            x = x * lin(np.interp(np.arange(N) / SR, np.arange(len(g)) * h, g))[:, None]
        o[k] = x if k == "bass" else widen(x, L["width"])
    if "voice" in o: o["voice"] = o["voice"] * lin(-2.4)      # measured against the rest of the mix, the voice stood out more than the original's
    lake = np.interp(np.arange(N) / SR, [LAKE - .06, LAKE, D0 - .05, D0], [0, 1, 1, 0])[:, None]      # over the ice the engines keep their own rumble
    for k in o: o[k] = o[k] * lake + flt(o[k], 72) * (1 - lake)
    L = RC["deep"]; x = deep(); want = np.array(L["loudness"])
    for lim in (30, 6): have = loudness(flt(x, 28, 75), SR, L["step"], L["window"]); g = np.where(have < -60, 0, np.clip(want - have, -40, lim)); x = x * lin(np.interp(np.arange(N) / SR, np.arange(len(g)) * L["step"], g))[:, None]
    o["deep"] = x * (1 - lake); return o
# ---------------------------------------------------------------- finish
def match(x, tg):
    """tone per part and loudness per half second of the finished original, in three gentle passes (at most 3 dB each)"""
    at = [v for a, b in zip(SEC, SEC[1:]) for v in (a + .05, b - .05)]
    for _ in range(3):
        g = [np.clip((np.array(w) - tone(x, SR, a, b)) * .7, -3, 3) for (a, b), w in zip(zip(SEC, SEC[1:]), tg["tone"])]; x = shaped(x, [v for v in g for _ in (0, 1)], at, BC); have = rms(x, SR); d = np.array(tg["rms"][:len(have)]) - np.array(have); d = np.clip(d - np.median(d), -3, 3); x = x * lin(np.interp(np.arange(N) / SR, np.arange(len(d)) * .5 + .25, np.convolve(np.pad(d, 1, mode="edge"), [.2, .6, .2], "valid")))[:, None]
    want, have = np.array(tg["fine"]), fine(x, SR); n = min(want.shape[1], have.shape[1]); want = want[:, :n]; d = have[:, :n] - want; loud = want > want.max(1)[:, None] - 32; d = d - np.median(d[loud])      # last: nothing sticks out of the original by more than 4 dB in any of five pitch ranges, small holes are eased
    g = np.where(d > 4, -(d - 4) * .9, np.where((d < -5) & loud, -(d + 5) * .6, 0)); g = np.clip(g, -12, 4); g = np.stack([np.convolve(np.pad(r, 1, mode="edge"), [.2, .6, .2], "valid") for r in g]); return shaped(x, list(g.T), (np.arange(g.shape[1]) + .5) * .1, [(a * b)**.5 for a, b in FINE])
def limiter(x, ceil=.79):
    pk = np.abs(x).max(1); L = int(.002 * SR); g = np.minimum(1, ceil / np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(pk, (L, L)), 2 * L + 1).max(1), 1e-6)); r = np.exp(-1 / (.05 * SR)); o = np.empty(N); v = 1.
    for i in range(N): v = min(g[i], 1 - (1 - v) * r); o[i] = v
    k = np.hanning(2 * L + 1); return x * np.convolve(np.pad(o, L, mode="edge"), k / k.sum(), "valid")[:, None]
def lufs(p): s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; return {k: float(re.search(k + r":\s+(-?[\d.]+)", s)[1]) for k in ("I", "LRA", "Peak")}
if __name__ == "__main__":
    out = sys.argv[1].rstrip("/") + "/"; CACHE = out + "cache/"; os.makedirs(CACHE, exist_ok=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(part, TUNED)); list(ex.map(lambda q: take(*q), sorted({(o["take"], o["depth"]) for o in RC["voice"]})))
    X = elements(); buses = {k: np.zeros((N, 2)) for k in ("hits", "bass", "chords", "voice")}
    for n, (bus, p, x) in X.items(): buses[bus] += x * np.float32(lin(RC["levels"][n] - level(x, p)))
    buses = balance(buses); [sf.write(out + k + ".wav", np.clip(x, -1, 1), SR) for k, x in buses.items()]; tg = json.load(open(A + "sound_targets.json"))
    x = match(sum(buses.values()), tg); fd = np.minimum(1, np.minimum(np.arange(N) / (.004 * SR), (N - 1 - np.arange(N)) / (.030 * SR)))[:, None]; g = 1.2
    for _ in range(5): y = limiter(np.tanh(x * g * .9) / .9) * fd; sf.write(out + "mix.wav", y, SR, subtype="PCM_24"); m = lufs(out + "mix.wav"); g *= lin((-14.1 - m["I"]) * .9)
    print(len(X), "layers | mix", m, "| wanted I -14.1, LRA 8.3, Peak -2.0 | length", round(len(y) / SR, 4)); print("loudness gap, dB per half second", [round(a - b, 1) for a, b in zip(rms(y, SR), tg["rms"])]); print("tone gap, dB per part", [[round(a - b, 1) for a, b in zip(tone(y, SR, s, e), w)] for (s, e), w in zip(zip(SEC, SEC[1:]), tg["tone"])])
