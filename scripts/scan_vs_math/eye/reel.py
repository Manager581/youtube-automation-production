"""The eye version of the reel. Timeline, page, slider, captions and end card come from ../film.py; only what is different is here.

  reel.py plan  PLAN.json [--draft]                 every picture Blender has to make (then: Blender -b --factory-startup -P shoot.py -- film PLAN.json DIR)
  reel.py win   PLAN.json DIR PHOTO.jpg OUT.mkv     window footage: the photo on the left, the code on the right, motion blur
  reel.py comp  WIN.mkv OUT.mp4 [--audio A.wav]     the finished page      | reel.py still WIN.mkv OUT.png f1,f2,...   | reel.py curves VIDEO
  reel.py score OUT_DIR                             the sound (../score.py with water instead of sand)

The dive is a ladder of pictures, each a little closer than the last; a film frame lies between two rungs and is blended from both, so the zoom can be
re-timed without rendering again. The way out turns round the eye, so there every film frame is its own picture."""
import argparse, json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
os.environ.setdefault("SVM_TMP", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "output/scan_vs_math/work"))
import film as P
KB = sum(os.path.getsize(f"{HERE}/{f}") for f in ("eye.py", "shoot.py")) / 1000          # everything that draws the eye: shapes, colours, camera, light
MB, DPMM, PX, PY = 12.475901, 75.5, 2412., 1305.                # the photo: size, pixels per mm on the iris, pixel of the iris centre
W0, C0, BEND, OVER = 22.5, (0., -.7), .09, 1.03                 # first frame 22.5 mm wide; pictures are made 3% wider than needed
K = 6.72 / 8.10                                                 # the first reel dives 8.1 octaves, this one 6.7, to 0.21 mm
P.START = W0; P.PULSE = [(a, b, (8.05 if o > 0 else o) * K) for a, b, o in P.PULSE]; P.DRIFT = [(f, v * K) for f, v in P.DRIFT]
P.KB = KB; P.HEAD = (f"{MB:.0f} MB eye photo vs {KB:.0f} KB of code.", "Only one survives the zoom."); P.CREDIT = "PHOTO: JORDAN WHITFIELD (CC0) · CODE: CLAUDE"; P.CHIPS = ("Real photo", f"Code, {KB:.0f} KB")
P.RULER = [(v, f"{v:g} MM") for v in (10, 5, 2, 1, .5, .2, .1, .05, .02)]
def deep(): return 2 ** float(P.zoom(312))
def texts():
    w = deep(); O, M = P.ORANGE, P.MINT
    return [(0, 125, O, "LEFT: REAL PHOTO", "RIGHT: CODE"), (125, 215, O, "SIZE", f"{MB:.1f} MB PHOTO VS {KB:.1f} KB"), (215, 290, M, "RIGHT HALF", "NO IMAGE FILES. EVERY FIBER IS MATH"),
            (290, 350, M, f"{w:.1f} MM WIDE", f"THE PHOTO IS DOWN TO {w * DPMM:.0f} PIXELS"), (350, P.CARD, O, "NOW ALL CODE", "A 3D EYE, NO PHOTO IN IT")]
P.GAIN = [(0, 1.), (P.CARD, 1.)]; P.LIGHT = [(0, .86), (14, .92), (24, 1.01), (34, 1.42), (45, 1.48), (58, 1.72), (70, 1.70), (84, 1.52), (98, 1.15), (115, 1.08), (160, .95), (190, 1.05), (228, 1.03), (246, .97), (262, .90), (286, .67), (310, .65), (332, .68), (343, 1.14), (352, 1.28), (362, 1.38), (370, 1.16), (378, .82), (386, .84), (410, .78), (440, .77)]      # one exposure for both halves, as a camera would set it: up in the dark iris, down at the bottom of the dive
P.CAPS = texts(); SHUT = .22; OUT = 335                                     # from this frame on the camera is on its way out; each of those pictures is as wide as the widest moment of its exposure (SHUT, frames either side)
YAW, PITCH = [(OUT, 0), (350, 0), (386, 24), (440, 31)], [(OUT, 0), (350, 0), (386, 5), (440, 8)]
PUPIL = [(OUT, 1.34), (345, 1.34), (376, 1.95), (396, 1.95), (411, 1.02), (426, 1.14), (440, 1.12)]                               # it tightens when the light comes back
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dry(w): return sm(-math.log(7), -math.log(1.7), -np.log(w))                          # same as in shoot.py
def centre(w, end, code): k = min(1, w / W0) ** 1.12; return [C0[i] * k + end[i] * (1 + BEND * (1 - dry(w) * code)) * (1 - k) for i in (0, 1)]
def plan(a):
    f = np.arange(0, OUT, .25); z = P.zoom(f); v = np.abs(np.gradient(z, .25)); s = np.array([P.slider(x) for x in f]); q, rungs = z.max() + .004, []
    while True:
        rungs.append(q)
        if q < z.min(): break
        q -= float(np.clip(v[np.abs(z - q) < .05].min() * 1.0, .022, .06)) * (2.5 if a.draft else 1)
    shots = []
    for i, q in enumerate(rungs): near = np.abs(z - q) < .09 * (2 if a.draft else 1); shots.append(dict(name=f"in{i:03d}", w=2 ** q, x0=max(0, float(s[near].min()) - .05)))
    for g in range(OUT, P.CARD, 4 if a.draft else 1): shots.append(dict(name=f"out{g}", f=g, w=2 ** float(P.zoom(g + SHUT)) * 1.006, yaw=float(P.keys(g, YAW)), pitch=float(P.keys(g, PITCH)), pupil=round(float(P.keys(g, PUPIL)), 3), x0=max(0, P.slider(g) - .05)))
    c = .4 if a.draft else 1; json.dump(dict(over=OVER, W=round(P.WW * OVER * c), H=round(P.WH * OVER * c), spp=14 if a.draft else 44, shots=shots), open(a.plan, "w"), indent=0)
    print(len(rungs), "pictures for the dive,", len(shots) - len(rungs), f"for the way out; {2 ** z.max():.2f} mm to {2 ** z.min():.3f} mm; code {KB:.1f} KB")
# ---------- window footage ----------
class Win:
    def __init__(s, plan, d, photo):
        import cv2; s.cv = cv2; s.p = json.load(open(plan)); s.d = d; s.end = json.load(open(d + "/end.json")); s.mem = {}; q = cv2.imread(photo)[..., ::-1].astype(np.float32) / 255; s.photo = np.where(q < .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4).astype(np.float32)
        s.ins = [q for q in s.p["shots"] if "f" not in q]; s.outs = [q for q in s.p["shots"] if "f" in q]; s.z = np.array([-math.log2(q["w"]) for q in s.ins])
    def pic(s, q):
        import develop
        if q["name"] not in s.mem:
            while len(s.mem) > 12: s.mem.pop(next(iter(s.mem)))
            s.mem[q["name"]] = develop.load(f"{s.d}/{q['name']}.png").astype(np.float32)
        return s.mem[q["name"]]
    def warp(s, img, w, c, wi, ci):                            # the view w mm wide round c, cut from a picture wi mm wide round ci
        H, W = img.shape[:2]; n = W / wi; k = w * n / P.WW; A = np.array([[k, 0, (c[0] - ci[0]) * n + W / 2 - (P.WW / 2 - .5) * k - .5], [0, k, -(c[1] - ci[1]) * n + H / 2 - (P.WH / 2 - .5) * k - .5]])
        return s.cv.warpAffine(img, A, (P.WW, P.WH), flags=s.cv.INTER_CUBIC | s.cv.WARP_INVERSE_MAP, borderMode=s.cv.BORDER_REPLICATE)
    def code(s, t, f):
        w = 2 ** float(P.zoom(t)); c = centre(w, s.end, 1)
        if f < OUT:
            i = int(np.clip(np.searchsorted(s.z, -math.log2(w)) - 1, 0, len(s.z) - 2)); k = float(np.clip((-math.log2(w) - s.z[i]) / (s.z[i + 1] - s.z[i]), 0, 1)); two = [(s.ins[i], 1 - k), (s.ins[i + 1], k)]
        else: two = [(min(s.outs, key=lambda q: abs(q["f"] - f)), 1.)]
        v = sum(s.warp(s.pic(q), w, c, q["w"] * s.p["over"], centre(q["w"], s.end, 1)) * m for q, m in two if m > .002); mid = .10 * min(1, 5 * min(two[0][1], 1 - two[0][1])); return v + mid * (v - s.cv.GaussianBlur(v, (0, 0), 1.)) if mid > 0 else v      # a blend of two rungs is a touch softer than a rung: give that back
    def real(s, t):
        w = 2 ** float(P.zoom(t)); c = centre(w, s.end, 0); k = w * DPMM / P.WW / 2; A = np.array([[k, 0, PX + c[0] * DPMM - (P.WW - .5) * k], [0, k, PY - c[1] * DPMM - (P.WH - .5) * k]]); g = lambda m: s.cv.resize(s.cv.warpAffine(s.photo, A, (P.WW * 2, P.WH * 2), flags=m | s.cv.WARP_INVERSE_MAP, borderMode=s.cv.BORDER_REPLICATE), (P.WW, P.WH), interpolation=s.cv.INTER_AREA)
        q = float(sm(5, 11, .5 / k)); return sum(g(m) * v for m, v in ((s.cv.INTER_CUBIC, 1 - q), (s.cv.INTER_NEAREST, q)) if v > 0)      # once a photo pixel covers 5 to 11 screen pixels it is shown as the square it is
    def frame(s, f):
        import develop; a, b = max(0, f - SHUT), f + SHUT; move = abs(float(P.zoom(b) - P.zoom(a))) * math.log(2) * P.WW / 2; n = int(np.clip(math.ceil(move / 1.0), 1, 28)); T = [f] if n == 1 else a + (b - a) * (np.arange(n) + .5) / n; x = P.slider(f) * P.WW
        e = float(P.keys(f, P.LIGHT)); c = develop.develop(np.maximum(0, sum(s.code(t, f) for t in T) / n) * e); k = np.clip(np.arange(P.WW) + .5 - x + .5, 0, 1)[None, :, None].astype(np.float32)
        if x <= 0: return c
        q = np.minimum(1, np.maximum(0, sum(s.real(t) for t in T) / n) * e); q = np.where(q < .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055); return q * (1 - k) + c * k
def win(a):
    s = Win(a.plan, a.dir, a.photo); lo, hi = (int(v) for v in a.frames.split(":"))
    e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{P.WW}x{P.WH}", "-r", str(P.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "6", "-pix_fmt", "yuv444p10le", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", a.out], stdin=subprocess.PIPE)
    for f in range(lo, hi): e.stdin.write((np.clip(s.frame(f), 0, 1) * 65535 + .5).astype(np.uint16).tobytes())
    e.stdin.close(); sys.exit(e.wait())
def score(a):
    lo = float(P.zoom(np.arange(0, P.CARD)).min()); P.near = lambda f: 3.58 + (P.zoom(f) - lo) / K; import score as S; g = S.g; rd = lambda n: g.peak(g.rd(g.AL + n).astype(np.float64))
    def water():                                                # the camera goes through the cornea into the water behind it: a plunge, bubbles, a few drops while it rests, and the same on the way out
        B = np.zeros((S.N, 2)); add = lambda f, x, v, pan=0.: g.add(B, S.T(f), x, v, pan); bowl = lambda n: rd(f"Drums/Unusual Drums/Water Bowl/Water Bowl {n}.wav"); bub = rd("Soundscapes/Single Samples/Rising Bubbles C2.wav"); drop = rd("Sound Effects/Natural/Water Drop/Droplets 02.wav")
        add(229, g.fade(g.flt(g.bend(bowl("09A"), -9), None, 2600), .002, .5), -5); add(231, g.fade(g.flt(g.bend(bowl("01A"), -14), None, 1500), .004, .7), -8); add(232, g.fade(g.flt(bub[:int(3.4 * S.SR)], 150, 2600), .25, 1.2), -7)
        for f, n, v, pan in ((262, -7, -12, -.4), (297, -4, -11, .4), (311, -9, -12, -.3), (326, -6, -11, .2)): add(f, g.fade(g.flt(g.bend(drop, n), None, 4200), .001, .3), v, pan)
        add(336, g.fade(g.flt(g.bend(bowl("03A"), -5), 120, 5000), .03, .6), -8); add(395, g.fade(g.flt(g.bend(bowl("07B"), -12), None, 2400), .02, .4), -8); return B      # the last one: the pupil tightens
    S.grain = water; S.main(a.out)
def main():
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="c", required=True)
    q = s.add_parser("plan"); q.add_argument("plan"); q.add_argument("--draft", action="store_true"); q.set_defaults(f=plan)
    q = s.add_parser("win"); [q.add_argument(n) for n in ("plan", "dir", "photo", "out")]; q.add_argument("--frames", default=f"0:{P.CARD}"); q.set_defaults(f=win)
    q = s.add_parser("comp"); q.add_argument("win"); q.add_argument("out"); q.add_argument("--audio"); q.add_argument("--crf", type=int, default=15); q.set_defaults(f=P.comp)
    q = s.add_parser("still"); q.add_argument("win"); q.add_argument("out"); q.add_argument("list"); q.set_defaults(f=P.still)
    q = s.add_parser("score"); q.add_argument("out"); q.set_defaults(f=score)
    q = s.add_parser("curves"); q.add_argument("video"); q.set_defaults(f=P.curves)
    a = p.parse_args(); a.f(a)
if __name__ == "__main__": main()
