"""The whole reel on one timeline: camera path, trace job, and the finished 1080x1920 picture.

  film.py trace  OUT.mkv  [--scale 1] [--spp 96] [--maps 4096] [--frames a:b]   window footage (frames 0-439)
  film.py comp   WIN.mkv OUT.mp4 [--audio A.wav]                                text, slider, scale bar, captions, end card
  film.py still  WIN.mkv OUT.png f1,f2,...                                      finished frames side by side
  film.py curves VIDEO                                                          rhythm and light next to the reference profile
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from look import BASE, X, pitch_for
FPS, N, CARD = 30, 518, 440                                    # length and end card of the reference
WX, WY, WW, WH = 60, 500, 960, 940                             # the window on the 1080x1920 page
KB = os.path.getsize(HERE + "/street.metal") / 1000            # kilobytes of the file that draws the street
SCAN_MB = 56.183582                                            # four Poly Haven 4K files: colour, normal, roughness, height
HEAD = (f"{SCAN_MB:.0f} MB photo scan vs {KB:.0f} KB of code.", "Only one survives the zoom."); CREDIT = "SCAN: POLY HAVEN (CC0) · CODE: CLAUDE"; CHIPS = ("Photo scan, 4K", f"Code, {KB:.0f} KB"); START = 3200.      # words on the page; first frame 3.2 m wide (eye/reel.py sets its own)
RULER = ((10000, "10 M"), (5000, "5 M"), (2000, "2 M"), (1000, "1 M"), (500, "50 CM"), (200, "20 CM"), (100, "10 CM"), (50, "5 CM"), (20, "2 CM"), (10, "1 CM"), (5, "5 MM"), (2, "2 MM"), (1, "1 MM"))
ORANGE, MINT, INK, PAPER, GREY = (255, 122, 26), (92, 242, 178), (9, 9, 11), (244, 243, 240), (150, 150, 156)
# ---------- the move ----------
# zoom pulses: start frame, end frame, octaves (minus = closer); each one jumps off fast and eases out
# every kick of the camera starts on a beat: 120 beats a minute = 15 frames, beats at frames 5, 20, 35 ..., bar lines at 20, 80, 140 ... 440
PULSE = [(1, 14, -.22), (20, 40, -1.0), (50, 68, -.95), (80, 98, -1.10), (110, 128, -1.05), (230, 246, -1.28), (260, 288, -1.63), (335, 384, 8.05)]
DRIFT = [(0, -.0035), (124, -.0030), (229, -.0030), (288, -.0006), (335, 0), (384, .0024), (440, .0024)]
def ease(u, a=.9, b=2.0):
    x = np.linspace(0, 1, 513); w = x ** a * (1 - x) ** b; c = np.cumsum(w); return np.interp(np.clip(u, 0, 1), x, (c - c[0]) / (c[-1] - c[0]))
def keys(f, K):                                                # smooth curve through (frame, value) points, no overshoot
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator([k[0] for k in K], [k[1] for k in K])(np.clip(f, K[0][0], K[-1][0]))
def zoom(f):
    f = np.asarray(f, float); z = np.full_like(f, math.log2(START)); g = np.arange(0, CARD + 2, .25); d = np.cumsum(np.interp(g, [k[0] for k in DRIFT], [k[1] for k in DRIFT])) * .25
    for a, b, o in PULSE: z = z + o * (ease((f - a) / (b - a)) if o < 0 else ease((f - a) / (b - a), 1.1, 1.7))
    return z + np.interp(f, g, d)
def near(f): return zoom(f)                                     # the dive as the sound follows it, on the scale of the first reel
def cam(f):
    z = float(zoom(f)); w = 2 ** z; out = float(keys(f, [(335, 0), (384, 1), (440, 1)]))      # the way out swings round to another view
    yaw = float(keys(f, [(0, -6), (70, -2.5), (130, -3.5), (229, 5), (290, 1.0), (332, -3.5), (341, -3), (386, 27), (440, 33)]))
    return [z, math.radians(yaw), math.radians(pitch_for(w) * (1 - out) + 22 * out), -4.5]
def slider(f):                                                 # 0..1 across the window
    return float(keys(f, [(0, .47), (140, .47), (168, .62), (200, .33), (228, .47), (290, .47), (305, .60), (324, .30), (336, .30), (364, -.06), (440, -.06)]))
LIGHT = [(0, 1.0), (229, 1.0), (244, .96), (286, .84), (334, .82), (350, 1.0), (440, 1.0)]     # the exposure eases down in the close-up, as in the reference
def job(scale, spp, maps, a, b, raw):
    W, H = round(WW * scale) // 2 * 2, round(WH * scale) // 2 * 2; fr = []
    for f in range(a, b): fr.append(dict(a=cam(max(0, f - .22)), b=cam(f + .22), pan=[2.0, .8, 2.0, .8], slider=[slider(f) * W] * 2, mode=0, expo=BASE["expo"] * float(keys(f, LIGHT))))
    return dict(BASE, W=W, H=H, spp=spp, size=maps, raw=raw, frames=fr)
def trace(a):
    lo, hi = (int(x) for x in a.frames.split(":")); j = job(a.scale, a.spp, a.maps, lo, hi, "-"); p = f"{X}/mt/film_{os.getpid()}.json"; json.dump(j, open(p, "w"))
    r = subprocess.Popen([X + "/mt/render", p], stdout=subprocess.PIPE)
    e = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{j['W']}x{j['H']}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "6", "-pix_fmt", "yuv444p10le", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", a.out], stdin=r.stdout)
    r.wait(); os.remove(p); sys.exit(r.returncode or e.returncode)
# ---------- the page ----------
def F(kind, s):
    if kind == "head": return ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", s, index=1)
    return ImageFont.truetype(f"{X}/mt/PlexMono-{'Bold' if kind == 'monob' else 'Regular'}.ttf", s)
def text_w(s, f, sp): return sum(f.getlength(c) + sp for c in s) - sp
def put(d, x, y, s, f, col, sp=0., anchor="l"):                # letterspaced text on its baseline
    if anchor == "m": x -= text_w(s, f, sp) / 2
    if anchor == "r": x -= text_w(s, f, sp)
    if not sp: d.text((x, y), s, font=f, fill=col, anchor="ls"); return
    for c in s: d.text((x, y), c, font=f, fill=col, anchor="ls"); x += f.getlength(c) + sp
SS = 3                                                         # shapes and text are drawn 3x and shrunk
def layer(w, h, draw):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); draw(ImageDraw.Draw(im)); a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:]
    a = a.reshape(h, SS, w, SS, 4).mean(axis=(1, 3)); return a                                                      # premultiplied
def over(dst, lay, x, y, k=1.):                                # dst float32 0..1, lay premultiplied
    h, w = lay.shape[:2]; x, y = int(x), int(y); x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or k <= 0: return
    l = lay[y0 - y:y1 - y, x0 - x:x1 - x]; d = dst[y0:y1, x0:x1]; d *= 1 - l[..., 3:] * k; d += l[..., :3] * k
CAPS = [(0, 125, ORANGE, "LEFT: PHOTO SCAN", "RIGHT: CODE"), (125, 215, ORANGE, "SIZE", f"{SCAN_MB:.1f} MB OF FILES VS {KB:.1f} KB"),
        (215, 290, MINT, "RIGHT HALF", "NO IMAGE FILES. EVERY GRAIN IS MATH"), (290, 350, MINT, "12 MM WIDE", "THE SCAN IS DOWN TO 25 PIXELS"), (350, CARD, ORANGE, "NOW ALL CODE", f"ONE FILE, {KB:.1f} KB")]
def backdrop():
    y, x = np.mgrid[0:1920, 0:1080].astype(np.float32); g = np.exp(-(((x - 540) / 720) ** 2 + ((y - 960) / 900) ** 2) * 1.6)[..., None]
    rng = np.random.default_rng(3); n = rng.normal(0, .0016, (1920, 1080, 1)).astype(np.float32); return np.clip(np.array(INK, np.float32) / 255 + g * np.array([.020, .019, .024], np.float32) + n, 0, 1)
def page():
    im = backdrop(); S = SS
    def d(c):
        c.rectangle([WX * S, 242 * S, (WX + 16) * S, 258 * S], fill=ORANGE); put(c, (WX + 32) * S, 259 * S, "JEFFS BUILDS · DEMO", F("monob", 25 * S), PAPER, 4.2 * S)
        f = F("head", 57 * S); put(c, WX * S, 336 * S, HEAD[0], f, PAPER, -.6 * S); put(c, WX * S, 402 * S, HEAD[1], f, PAPER, -.6 * S)
        c.rectangle([WX * S, 447 * S, (WX + 34) * S, 451 * S], fill=ORANGE); put(c, (WX + 50) * S, 457 * S, CREDIT, F("mono", 23 * S), GREY, 1.6 * S)
    over(im, layer(1080, 1920, d), 0, 0); return im
def chip(s, accent):
    f = F("mono", 23 * SS); w = int(text_w(s, f, 0) / SS) + 48
    def d(c): c.rounded_rectangle([0, 0, w * SS - 1, 42 * SS - 1], 8 * SS, fill=(10, 10, 12, 205)); c.ellipse([14 * SS, 16 * SS, 24 * SS, 26 * SS], fill=accent); put(c, 33 * SS, 29 * SS, s, f, PAPER)
    return layer(w, 42, d)
def bar(f):
    z = float(zoom(f)); ppm = WW / 2 ** z
    for L, s in RULER:
        if L * ppm <= 230: break
    w = L * ppm; f2 = F("monob", 22 * SS); tw = text_w(s, f2, 0) / SS; W = int(w + tw) + 44
    def d(c):
        c.rounded_rectangle([0, 0, W * SS - 1, 42 * SS - 1], 8 * SS, fill=(10, 10, 12, 205)); c.rectangle([14 * SS, 20 * SS, (14 + w) * SS, 23 * SS], fill=PAPER)
        for x in (14, 14 + w - 3): c.rectangle([x * SS, 13 * SS, (x + 3) * SS, 30 * SS], fill=PAPER)
        put(c, (w + 28) * SS, 29 * SS, s, f2, PAPER)
    return layer(W, 42, d)
def caption(c):
    f = F("mono", 25 * SS); sp = 2.0 * SS; a, b = c[3], c[4]; wa, wb, g = text_w(a, f, sp), text_w(b, f, sp), 46 * SS; tot = wa + g + wb
    def d(k): x = 540 * SS - tot / 2; put(k, x, 34 * SS, a, f, c[2], sp); k.ellipse([x + wa + g / 2 - 3.5 * SS, 22 * SS, x + wa + g / 2 + 3.5 * SS, 29 * SS], fill=GREY); put(k, x + wa + g, 34 * SS, b, f, PAPER, sp)
    return layer(1080, 48, d)
def knob():
    def d(c): c.ellipse([2 * SS, 2 * SS, 50 * SS, 50 * SS], fill=(0, 0, 0, 90)); c.ellipse([5 * SS, 4 * SS, 47 * SS, 46 * SS], fill=(252, 252, 250)); [c.polygon([((26 + s * 13) * SS, 25 * SS), ((26 + s * 6) * SS, 18 * SS), ((26 + s * 6) * SS, 32 * SS)], fill=(20, 20, 22)) for s in (-1, 1)]
    return layer(52, 52, d)
GAIN = [(0, 1.), (78, 1.), (112, 1.14), (130, 1.33), (228, 1.42), (240, 1.08), (262, .94), (286, 1.), (338, 1.), (350, 1.05), (376, 1.), (440, 1.)]
def lift(w, f): k = float(keys(f, GAIN)); return w * k / (1 + (k - 1) * w)
def outq(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
class Page:
    def __init__(s):
        s.base = page(); s.caps = [caption(c) for c in CAPS]; s.knob = knob(); s.ca, s.cb = chip(CHIPS[0], (190, 190, 196)), chip(CHIPS[1], ORANGE); s.card = backdrop()
        y, x = np.mgrid[0:WH, 0:WW]; r = 16; q = np.hypot(np.maximum(0, np.maximum(r - .5 - x, x - (WW - r - .5))), np.maximum(0, np.maximum(r - .5 - y, y - (WH - r - .5)))); s.mask = np.clip(r + .5 - q, 0, 1)[..., None].astype(np.float32)
        s.sq = np.ones((100, 100, 4), np.float32) * np.append(np.array(ORANGE, np.float32) / 255, 1); f = F("head", 104 * SS); s.ww = int(text_w("JEFFS BUILDS", f, -1.5 * SS) / SS) + 8; s.word = layer(s.ww, 130, lambda c: put(c, 2 * SS, 100 * SS, "JEFFS BUILDS", f, PAPER, -1.5 * SS))
        s.l1 = layer(1080, 50, lambda c: put(c, 540 * SS, 36 * SS, "@JEFFS_BUILDS_", F("mono", 30 * SS), PAPER, 4 * SS, "m")); s.l2 = layer(1080, 50, lambda c: put(c, 540 * SS, 36 * SS, "IDEA: MAPSYNTH BY @ANDREASXIRTUS", F("mono", 23 * SS), GREY, 2 * SS, "m"))
    def draw(s, f, win):
        if f >= CARD: return s.end(f)
        c = f - (CARD - 3); k = (1., .45, .12, 0.)[max(0, c + 1)]; im = s.card * (1 - k) + s.base * k; w = lift(win, f); sx = slider(f) * WW      # in its last three frames the page folds into the logo
        lx = np.arange(WW, dtype=np.float32); ln = np.clip(2.0 - np.abs(lx + .5 - sx), 0, 1)[None, :, None]; sh = (np.exp(-((lx - sx) / 9) ** 2) * .28)[None, :, None]; w *= 1 - sh; w = w * (1 - ln) + ln * .985
        if sx > 0: over(w, s.ca, min(18, sx - s.ca.shape[1] - 14), 18, min(1, max(0, (sx - 190) / 60)))
        over(w, s.cb, WW - s.cb.shape[1] - 18, 18); over(w, s.knob, round(sx) - 26, WH // 2 - 26); over(w, bar(f), 18, WH - 66)
        p = WW * (f + 1) / CARD; col = np.array(ORANGE if f < 215 or f >= 350 else MINT, np.float32) / 255; w[WH - 5:, :] *= .45; w[WH - 5:, :int(p)] = col
        if c < 0: r = im[WY:WY + WH, WX:WX + WW]; r *= 1 - s.mask; r += w * s.mask
        else: s.fold(im, w, c)
        for c, l in zip(CAPS, s.caps):
            if c[0] <= f < c[1]: over(im, l, 0, 1478, k * (1 if f < 125 else min(1, max(0, (f - c[0] - 1) / 4))))
        return im
    def fold(s, im, w, c):
        acc = np.zeros(im.shape[:2] + (4,), np.float32); n = 20
        for i in range(n):
            u = (c + 1 + ((i + .5) / n - .5) * .8) / 3.3; q = 1 - .9 * u ** 1.3; a, b = max(8, round(WW * q)), max(8, round(WH * q)); m = min(.95, max(0., (u - .25) * 1.3)); col = w * (1 - m) + np.array(ORANGE, np.float32) / 255 * m
            p = np.asarray(Image.fromarray((np.dstack([col * s.mask, s.mask]) * 255).clip(0, 255).astype(np.uint8), "RGBA").resize((a, b), Image.BOX), np.float32) / 255; x, y = 540 - a // 2, round((WY + WH / 2) * (1 - u) + 918 * u) - b // 2; acc[y:y + b, x:x + a] += p / n
        im *= 1 - acc[..., 3:]; im += acc[..., :3]
    def end(s, f):
        g = f - CARD; im = s.card.copy(); k = 1 - min(1, max(0, (f - 505) / 11)); m = int(round(64 + 34 * (1 - outq((g + 1) / 7)))); x0 = (1080 - s.ww) // 2; y0 = 880
        sl = outq((g - 10) / 10); sqx = int(540 - 32 + (x0 - 44 - 32 - (540 - 32)) * sl) if g > 10 else 540 - 32; sqx = max(sqx, x0 - 44 - 32)
        if m > 2: q = s.sq[:m, :m]; over(im, q, sqx + 32 - m // 2, y0 + 38 - m // 2, k)
        if g > 10: ww = s.word.copy(); ww[:, int(s.ww * sl):] = 0; over(im, ww, sqx + 98, y0 - 29, k * min(1, (g - 10) / 4))
        if g > 17: L = layer(1080, 8, lambda c: c.rectangle([(540 - 250 * outq((g - 17) / 9)) * SS, 2 * SS, (540 + 250 * outq((g - 17) / 9)) * SS, 5 * SS], fill=ORANGE)); over(im, L, 0, y0 + 124, k)
        over(im, s.l1, 0, y0 + 148, k * min(1, max(0, (g - 20) / 6))); over(im, s.l2, 0, y0 + 214, k * min(1, max(0, (g - 24) / 6))); return im
def reader(path):                                              # "fix.mkv@370+head.mkv@0+take.mkv": re-rendered frames laid over the full take, from the frame after the @
    if "+" in path:
        *laid, take = path.split("+"); new = {}
        for s in laid:
            q, at = s.split("@")
            for i, w in enumerate(reader(q)): new.setdefault(int(at) + i, w)
        for i, w in enumerate(reader(take)): yield new.get(i, w)
        return
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(","); w, h = int(p[0]), int(p[1])
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={WW}:{WH}:flags=lanczos:in_color_matrix=bt709:in_range=tv,format=gbrpf32le", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); n = WW * WH * 12
    while True:
        b = q.stdout.read(n)
        if len(b) < n: return
        a = np.frombuffer(b, np.float32).reshape(3, WH, WW); yield np.clip(np.stack([a[2], a[0], a[1]], -1), 0, 1)
def comp(a):
    P = Page(); out = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-"] + (["-i", a.audio] if a.audio else [])
    out += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow" if a.crf < 20 else "veryfast", "-crf", str(a.crf), "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"] + (["-c:a", "aac", "-b:a", "256k", "-ar", "48000"] if a.audio else []) + ["-frames:v", str(N), "-movflags", "+faststart", a.out]
    e = subprocess.Popen(out, stdin=subprocess.PIPE); rng = np.random.default_rng(1); src = reader(a.win); w = None
    for f in range(N):
        if f < CARD: w = next(src, w)
        im = P.draw(f, w); e.stdin.write((im * 255 + rng.random((1920, 1080, 1), dtype=np.float32)).clip(0, 255).astype(np.uint8).tobytes())
    e.stdin.close(); sys.exit(e.wait())
def still(a):
    P = Page(); want = [int(x) for x in a.list.split(",")]; got = {}
    for f, w in enumerate(reader(a.win)):
        if f in want: got[f] = P.draw(f, w)
    for f in want:
        if f >= CARD: got[f] = P.draw(f, None)
    im = Image.fromarray((np.hstack([got[f] for f in want if f in got]) * 255).astype(np.uint8)); im.save(a.out)
def curves(a):
    sys.path.insert(0, ROOT + "/scripts"); import watch_gate as g; T = json.load(open(ROOT + "/assets/scan_vs_math/gates/style_profile.json"))["twin"]; c, l = g.curves(a.video, 30); print("change r", g.alike(c, T["change"]), "need", T["min_change_r"], "| light r", g.alike(l, T["light"]), "need", T["min_light_r"])
    for i in range(0, 440, 20): print(i, "ours", " ".join(f"{x:.1f}" for x in c[i:i + 20]))
    print("light", " ".join(f"{x:.0f}" for x in l[::12])); print("ref  ", " ".join(f"{x:.0f}" for x in T["light"][::12]))
def main():
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="c", required=True)
    q = s.add_parser("trace"); q.add_argument("out"); q.add_argument("--scale", type=float, default=1); q.add_argument("--spp", type=int, default=96); q.add_argument("--maps", type=int, default=4096); q.add_argument("--frames", default=f"0:{CARD}"); q.set_defaults(f=trace)
    q = s.add_parser("comp"); q.add_argument("win"); q.add_argument("out"); q.add_argument("--audio"); q.add_argument("--crf", type=int, default=15); q.set_defaults(f=comp)
    q = s.add_parser("still"); q.add_argument("win"); q.add_argument("out"); q.add_argument("list"); q.set_defaults(f=still)
    q = s.add_parser("curves"); q.add_argument("video"); q.set_defaults(f=curves)
    a = p.parse_args(); a.f(a)
if __name__ == "__main__": main()
