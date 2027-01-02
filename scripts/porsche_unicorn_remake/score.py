"""score.py OUT_DIR : the sound of the 911 + unicorn reel. Writes hits.wav, bass.wav, chords.wav, voice.wav, deep.wav and mix.wav (48 kHz, 11.15 s).

Our own music, built to the picture's cuts: one bar of build-up (a boom, a choir, a deep note that swells, and an engine that starts and revs into the cut), then four bars of beat.
Recordings only, no tones made in code: loops, drum hits, an 808, its cowbell and an orchestra's brass from GarageBand's sound library on this Mac (free to use inside your own soundtrack,
not to pass on as single files: they are read from /Library and never copied into the project), and the engine from our own clip S07 (generated together with the picture, not a recording of a real 911).
The original gives numbers only (sound_targets.json): speed, where the accents fall, how loud and bright each layer is over time. Its melody, chords and voice are not used or copied.
Tools, balance and finish come from the GT-R remake (scripts/gtr_remake/sound.py), whose sound the owner approved. Then: build.py --mux, measure/hear.py (our sound against the original, numbers only), and a listen by the owner."""
import json, os, sys, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE + "/../../"; sys.path[:0] = [HERE, ROOT + "scripts/gtr_remake"]
import sound as g
A = ROOT + "assets/porsche_unicorn_remake/"; SR = g.SR; S16 = .14742; BEAT, BAR = 4 * S16, 16 * S16; DROP = 2.380      # 101.75 beats a minute; DROP = first beat after the build-up
g.T = 669 / 60; g.N = N = int(round(g.T * SR)); g.G = BEAT / 2; g.SEC = [0, 2.36, 11.15]; g.PARTS = [0, 2.36, g.T]; g.WIDE = [0, 2.36, g.T]; g.BRK, g.LAKE, g.D0 = 2.36, 15., 99.
g.TUNED = {"Stone Cold Orchestra Hits": (0, 96), "Stone Cold Synth Bass": (0, 96), "Cali Swag Choir": (-3, 89), "Flashback Choir": (5, 81)}      # semitones to our key (C sharp minor), own speed
DM = "Drum Machine Designer/"; s = lambda d: int(d * SR); at = lambda bar, k: DROP + (16 * bar + k) * S16; BARS = range(4)
# the plan of two bars: step -> chord. Ours, over the loops' own harmony: C sharp minor, G sharp, A / A, F sharp minor, A, G sharp
PLAN = [[(0, "Cs", 2.6), (3, "Cs", 2.4), (6, "Gs", .9), (7, "Gs", 2.4), (10, "Gs", 3.2), (14, "A", 1.8)], [(0, "A", 2.6), (3, "A", 2.4), (6, "Fs", .9), (7, "Fs", 2.4), (10, "A", 3.2), (14, "Gs", 1.8)]]
g.CHORD = dict(Cs=(49, 56, 61, 64, 68, 73), Gs=(44, 51, 56, 60, 63, 68), A=(45, 52, 57, 61, 64, 69), Fs=(42, 49, 54, 57, 61, 66)); g.LOW = dict(Cs=37, Gs=32, A=33, Fs=30)
HIT = dict(Cs=.1, Gs=5.9, A=11.9, Fs=21.9)      # step at which each chord is struck in the orchestra loop
LOWS = [[(0, 37, 2.8), (3, 37, 2.8), (6, 32, 3.8), (10, 32, 3.8), (14, 33, 1.9)], [(0, 33, 2.8), (3, 33, 2.8), (6, 30, 3.8), (10, 33, 3.8), (14, 32, 1.9)]]      # the 808: step, note, length in steps
BELL = [[(0, 73), (3, 76), (6, 68), (7, 68), (10, 68), (14, 69)], [(0, 69), (3, 73), (6, 78), (7, 73), (10, 69), (12, 73), (14, 68)]]      # the lead, an 808 cowbell: step, lower tone. It always rings a fifth above as well, so only notes whose fifth stays in the key
LEVELS = dict(kick=0, kicktop=-9, one=-7, slam=-9, clap=-3, clapsoft=-13, open=-10, hat=-22, noise=-13, shaker=-21, dive=-12, boom=3, rise=-11, suck=-15, engine=2, exhaust=-6, orchestra=0, brass=-3, bell=-8, growl=0, choir=0, chop=-4)
def one(n): return g.one(n)
REV, OUT0, OUT1, DIP = json.loads(os.environ.get("PU_REV", "[1.56, 1.45, 1.8, 0.4]"))      # the engine starts at REV; between OUT0 and OUT1 the choir falls back to DIP of its strength: together they sounded like a train horn
INTRO = json.loads(os.environ.get("PU_INTRO", "[2, 37, 33]"))      # build-up: beat of the choir loop it starts on, note of the first boom, note of the swell into the drop
LEVELS.update(json.loads(os.environ.get("PU_LEVELS", "{}")))      # to try another balance without editing
def level(x, db): m = (x ** 2).mean(1); m = m[:len(m) // 1200 * 1200].reshape(-1, 1200).mean(1); m = np.sort(m)[-max(1, len(m) // 8):].mean(); return x * g.lin(db - 10 * np.log10(m + 1e-12))      # of its loudest eighth
def dense(x, up=10., win=.012):
    """lifts the quiet tails between the hits (upward compression): the room and the noise stay audible until the next hit"""
    p = np.r_[0, np.cumsum((x ** 2).mean(1))]; i = np.arange(0, N, 120); w = s(win); a, b = np.clip(i - w, 0, N), np.clip(i + w, 0, N); m = 10 * np.log10((p[b] - p[a]) / np.maximum(b - a, 1) + 1e-10)
    top = np.percentile(m[m > m.max() - 40], 75); k = np.clip((top - 4 - m) * .6, 0, up); k = np.where(m < top - 45, 0, k); k = np.convolve(np.pad(k, 4, mode="edge"), np.hanning(11)[1:-1] / np.hanning(11).sum(), "valid"); return x * g.lin(np.interp(np.arange(N), i, k))[:, None]
def elements():
    X = {}; z = lambda: np.zeros((N, 2))
    def put(n, bus, B): X[n] = (bus, B)
    def every(x, steps, bars=BARS, gain=None):
        B = z()
        for b in bars:
            for i, k in enumerate(steps): g.add(B, at(b, k), x, 0 if gain is None else gain[i])
        return B
    kick, thump, boom, slam, crash = one("Electro Bump/SS_Kit01_Kick_2"), one(DM + "Neon GB/Thump_Neon_GB"), one(DM + "Pile Driver GB/Boom_PileDriver_GB"), one(DM + "Trap Door GB/Slam_TrapDoor_GB"), one(DM + "Silverlake GB/Crash_Silverlake_GB")
    k = g.fade(g.drive(kick[:s(.30)], 2.2), .0005, .06); put("kick", "hits", every(k, (0, 4, 8, 12)) + every(g.fade(thump[:s(.28)], .0005, .08) * .7, (0, 4, 8, 12)))
    put("kicktop", "hits", every(g.fade(g.flt(g.drive(one(DM + "Pile Driver GB/Kick_1_PileDriver_GB")[:s(.12)], 3), 400), .0005, .04), (0, 4, 8, 12)))
    nz = g.fade(g.flt(g.drive(one(DM + "Trap Door GB/Noise_TrapDoor_GB")[:s(.34)], 2), 350), .002, .22); put("noise", "hits", every(nz, (0, 4, 8, 12)))      # what hangs in the air after a kick
    sh = [g.fade(one(DM + "Pile Driver GB/Shaker_%d_PileDriver_GB" % i)[:s(.11)], .001, .04) for i in (1, 2)]; put("shaker", "hits", every(sh[0], range(0, 16, 2), gain=[0, -3] * 4) + every(sh[1], range(1, 16, 2), gain=[-4] * 8))
    put("one", "hits", every(g.fade(g.bend(boom[:s(1.2)], -3)[:s(.55)], .001, .25), (0,)) + every(g.fade(one("Gritty Funk/SS_Kit05_Snare_2")[:s(.3)], .001, .1) * .8, (0,)) + every(g.fade(crash[:s(.55)], .001, .35) * .35, (0,)))
    put("slam", "hits", every(g.fade(slam[:s(.4)], .001, .2), (0,)))
    clap = g.room(g.peak(one(DM + "Pile Driver GB/Clap_2_PileDriver_GB")[:s(.22)]) @ np.eye(2), .35, 500, 9000, .25); sn = one(DM + "Pile Driver GB/Snare_1_PileDriver_GB")[:s(.20)]; c = np.zeros((s(.24), 2)); c[:len(clap)] += clap[:len(c)]; c[:len(sn)] += .7 * sn[:len(c)]; c = g.fade(g.drive(c, 1.6), .0005, .07)
    put("clap", "hits", every(c, (3, 6, 10), gain=(0, -1, 0))); put("clapsoft", "hits", every(c, (14, 0)))
    put("open", "hits", every(g.fade(one(DM + "Big Room GB/Hi-Hat_Open_BigRoom_GB")[:s(.16)], .001, .06), (7, 14), gain=(0, -3)))
    h = g.fade(one(DM + "Trap Door GB/Hi-Hat_1_TrapDoor_GB")[:s(.05)], .0005, .02); B = every(h, range(0, 16, 2), gain=[0, -4] * 4)
    for b in (1, 3): [g.add(B, at(b, 12 + j * .5), h, -6 + j * .8, (-.3, .3)[j % 2]) for j in range(8)]      # a roll into the next bar
    put("hat", "hits", B)
    B = z(); dv = g.fade(one(DM + "Pile Driver GB/Dive_PileDriver_GB")[:s(.35)], .01, .1); [g.add(B, at(b, 0) - .15, g.bend(dv[:s(.3)], -5, 3)[:s(.15)] * np.linspace(.2, 1, s(.15))[:len(g.bend(dv[:s(.3)], -5, 3)[:s(.15)]), None]) for b in (1, 2, 3)]; put("dive", "hits", B)
    B = z(); g.add(B, .006, g.fade(g.bend(boom, -4)[:s(2.2)], .001, 1.5)); g.add(B, .006, g.fade(one(DM + "Trap Door GB/Stomp_TrapDoor_GB")[:s(.5)], .001, .3), -3); g.add(B, .006, g.fade(g.flt(slam[:s(.5)], 1200), .0005, .30), -6); g.add(B, .006, g.fade(g.flt(crash[:s(.9)], 4000), .0005, .7), -15); put("boom", "hits", g.room(B, 1.6, 200, 9000, .12))
    dn = one(DM + "Pile Driver GB/Downlifter_PileDriver_GB"); back = lambda d: g.fade(g.flt(dn[:s(d)], 400)[::-1] * np.linspace(0, 1, min(len(dn), s(d)))[:, None] ** 1.6, .05, .004); w = back(1.7); B = z(); g.add(B, DROP - .004 - len(w) / SR, w); put("rise", "hits", B)
    B = z(); q = back(.42); [g.add(B, at(b, 0) - .004 - len(q) / SR, q) for b in (1, 2, 3)]; put("suck", "hits", B)
    g_ = g.rd(engine()).astype(np.float64); e = g_[s(1.69):s(3.1)]; e = g.fade(g.flt(e, 45) * np.interp(np.arange(len(e)) / SR, [0, .5, .84, 1.1, 1.41], [1, 1, 1, .5, 0])[:, None], .004, .2); B = z(); g.add(B, REV, g.room(e, .5, 200, 5000, .15)); put("engine", "hits", B); e = g.fade(g.flt(g_[s(1.90):s(2.62)], 60), .03, .25); B = z(); g.add(B, 600 / 60 - .06, e); put("exhaust", "hits", B)
    # chords: an orchestra's hit and real brass on every accent, the cowbell on top, horns swelling through the build-up
    L = g.part("Stone Cold Orchestra Hits").astype(np.float64); B = z(); C = z(); H = dict(tuba=g.bank("Tuba Solo/Tuba_stac_ff1"), bone=g.bank("Trombones/Trombones_stac_ff1"), horn=g.bank("French Horns/French Horns_stac_f1"), trumpet=g.bank("Trumpets/Trumpets_stac_f1")); n = 0
    for b in BARS:
        for k, c, d in PLAN[b % 2]:
            a = s(HIT[c] * S16 - .004); x = L[a:a + s(min(d * S16, .62))]; g.add(B, at(b, k), g.fade(g.peak(x), .001, .05), 0 if k in (0, 7, 10) else -2); g.add(C, at(b, k), g.brass(H, c, min(d * S16, .5), n), 0 if k in (0, 7, 10) else -2.5); n += 1
    put("orchestra", "chords", B); put("brass", "chords", C); cow = one("Boutique 808/GB_Tasty808_Cow"); B = z()
    for b in BARS:
        for k, m in BELL[b % 2]: g.add(B, at(b, k), g.fade(g.drive(g.bend(cow[:s(.5)], m - 73.47)[:s(.32)], 2.5), .0005, .1), 0 if b >= 1 else -4, .12)
    put("bell", "chords", g.room(B, .6, 400, 7000, .35))
    # middle of the bass: the loops' own growl; the lowest octave belongs to the 808 alone (deep)
    B = z(); g.lay(B, "Stone Cold Synth Bass", DROP, g.T, DROP); put("growl", "bass", B)
    # voices: the choir sings once through the build-up, later single syllables of it answer the beat
    B = z(); g.lay(B, "Flashback Choir", DROP - BAR, DROP - .004, DROP - BAR - INTRO[0] * BEAT); put("choir", "voice", g.room(B, 1.2, 250, 6000, .5)); ch = g.part("Cali Swag Choir").astype(np.float64); B = z()
    for b, k, a, up, d in ((0, 8.4, 10.4, 2, 1.5), (0, 13.2, 10.4, 2, .8), (1, 8.1, 10.4, 0, 1.8), (2, .6, 4.2, 0, 4), (2, 8.1, 10.4, 2, 1.7), (3, 1, 4.2, 0, 3.5), (3, 8, 10.4, 0, 1.9), (3, 12.6, 4.2, 0, 1)): x = g.bend(ch[s(a * S16):s((a + d * 1.13) * S16)], up)[:s(d * S16)]; g.add(B, at(b, k), g.fade(g.peak(x), .01, .05))      # step, syllable, semitones up: G sharp, F sharp or E, whatever the chord holds
    put("chop", "voice", g.room(B, .6, 300, 6000, .4)); return X
def engine(): return g.made("clip_S07.wav", ["ffmpeg", "-v", "error", "-y", "-i", A + "clips/S07.mp4", "-vn", "-ac", "2", "{out}"])
P808 = [(0, 32.05), (.05, 32.05), (.1, 31.78), (.2, 31.47), (.3, 31.22), (.4, 31.0), (.5, 30.85), (.6, 30.76), (.7, 30.73), (3, 30.72)]      # the drum's pitch while it rings, measured: it sags by more than a semitone
def low(drum, m, d, to=None):
    """the 808 held on its note for its whole length (only the knock at the start keeps its fall); to = glide to another note"""
    u = np.arange(0, len(drum) / SR - .01, .001); r = 2 ** ((m - np.interp(u, *zip(*P808))) / 12)
    if to is not None: r = r * 2 ** (np.interp(u, [.15, 1.2], [0, to - m]) / 12)
    c = np.r_[0, np.cumsum(.001 / r)][:len(u)]; q = np.interp(np.arange(s(min(d, c[-1]))) / SR, c, u) * SR; return np.stack([np.interp(q, np.arange(len(drum)), drum[:, k]) for k in (0, 1)], 1)
def deep():
    """one 808 owns the lowest octave: our own notes, driven until the overtones carry on a phone; it makes room for every kick"""
    B = np.zeros((N, 2)); drum = one("Boutique 808/GB_Tasty808_BD4"); hit = lambda t, m, d, to=None: g.add(B, t, g.fade((lambda x: np.tanh(2.4 * x + .12) - np.tanh(.12))(low(drum, m, d, to)), .003, .04))
    hit(.006, INTRO[1], 2.0); w = g.fade(np.tanh(2.0 * low(drum, INTRO[2], 1.0)), .003, .3)[::-1]; g.add(B, DROP - .004 - len(w) / SR, g.fade(w * np.linspace(.1, 1, len(w))[:, None] ** 1.5, .2, .004))      # the same drum backwards: it rises into the drop
    for b in BARS:
        for k, m, d in LOWS[b % 2]: hit(at(b, k), m, d * S16)
    return g.flt(B, 24)
if __name__ == "__main__":
    out = sys.argv[1].rstrip("/") + "/"; g.CACHE = out + "cache/"; os.makedirs(g.CACHE, exist_ok=True); T = json.load(open(A + "sound_targets.json")); g.RC = dict(layers=T["layers"], deep=T["deep"]); g.deep = deep
    X = elements(); assert set(X) == set(LEVELS), set(X) ^ set(LEVELS); buses = {k: np.zeros((N, 2)) for k in ("hits", "bass", "chords", "voice")}
    for n, (bus, x) in X.items(): buses[bus] += level(x, LEVELS[n] - 20)
    i = s(DROP - .03); h = buses["hits"]; buses["hits"] = np.r_[h[:i], dense(g.room(h, .7, 500, 11000, .22))[i:]]; buses = g.balance(buses); buses["voice"] *= np.interp(np.arange(N) / SR, [OUT0, OUT1, DROP - .02, DROP], [1, DIP, DIP, 1])[:, None]; [sf.write(out + k + ".wav", np.clip(x, -1, 1), SR) for k, x in buses.items()]; x = g.match(sum(buses.values()), T); t = np.arange(N) / SR
    ends = np.minimum(1, np.minimum(t / .003, (N - 1 - np.arange(N)) / (.012 * SR)))[:, None]; gain = 1.2
    for _ in range(5): y = g.limiter(np.tanh(x * gain * .9) / .9) * ends; sf.write(out + "mix.wav", y, SR, subtype="PCM_24"); m = g.lufs(out + "mix.wav"); gain *= g.lin((-13.8 - m["I"]) * .9)
    print(len(X), "layers | mix", m, "| original", T["loud"], "| length", round(len(y) / SR, 4)); print("loudness gap, dB per half second", [round(a - b, 1) for a, b in zip(g.rms(y, SR), T["rms"])]); print("tone gap, dB per part", [[round(a - b, 1) for a, b in zip(g.tone(y, SR, p, q), w)] for (p, q), w in zip(zip(g.SEC, g.SEC[1:]), T["tone"])])
