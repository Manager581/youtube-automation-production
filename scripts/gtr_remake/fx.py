"""fx.py - picture tools for the GT-R remake: clip decode + slow-motion interpolation, camera moves with true motion blur, flashes, flares, snow, cutouts.
All images are float32 BGR 0..1 at 1080x1920 unless noted. Nothing here reads the reference video."""
import numpy as np, cv2, subprocess, os, functools
from look import grade
W, H = 1080, 1920; FPS = 30; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/gtr_remake/")
cv2.setNumThreads(int(os.environ.get("GTR_THREADS", 2))); RNG = np.random.default_rng(34)
def lerp(a, b, t): return a + (b - a) * t
def clamp(t, a=0., b=1.): return max(a, min(b, t))
def ease(t, k=2.0): t = clamp(t); return t**k / (t**k + (1 - t)**k)          # smooth in-out
def out(t, k=3.0): return 1 - (1 - clamp(t))**k                              # fast start, soft landing
def inn(t, k=3.0): return clamp(t)**k                                        # soft start, fast exit
def seg(f, a, b): return clamp((f - a) / max(1e-6, b - a))
def sharpen(x, amt=.55, r=1.6): return np.clip(x + amt * (x - cv2.GaussianBlur(x, (0, 0), r)), 0, 1)
def clarity(x, amt=.18, r=38): s = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(s, (0, 0), r / 4), (x.shape[1], x.shape[0])); return np.clip(x + amt * (x - b), 0, 1)
class Clip:
    """A generated clip. at(p) returns source frame p (fractional) blended along optical flow, upscaled to full size and graded."""
    def __init__(s, name, night=True, path=None, **g):
        s.path = path or f"{A}clips/{name}.mp4"; s.night = night; s.g = g; s.cache = {}
        i = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames", "-of", "csv=p=0", s.path], capture_output=True, text=True).stdout.strip().split("\n")[0].split(",")
        s.w, s.h, s.n = int(i[0]), int(i[1]), int(i[2])
    def raw(s, i):
        i = int(clamp(i, 0, s.n - 1))
        if i not in s.cache:
            a = max(0, i - 2); b = min(s.n - 1, i + 22)
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", s.path, "-vf", f"select='between(n,{a},{b})'", "-fps_mode", "passthrough", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout
            for k, f in enumerate(np.frombuffer(r, np.uint8).reshape(-1, s.h, s.w, 3)): s.cache.setdefault(a + k, f)
            if len(s.cache) > 90: s.cache = {k: v for k, v in s.cache.items() if abs(k - i) < 40}
        return s.cache[i]
    @functools.lru_cache(maxsize=6)
    def flow(s, i):
        g = [cv2.cvtColor(cv2.resize(s.raw(j), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for j in (i, i + 1)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        up = lambda f: cv2.resize(f, (s.w, s.h)) * 2; return up(d.calc(g[0], g[1], None)), up(d.calc(g[1], g[0], None))
    def mix(s, p):
        p = clamp(p, 0, s.n - 1.001); i = int(p); t = p - i; a = s.raw(i).astype(np.float32) / 255
        if t < .04: return a
        b = s.raw(i + 1).astype(np.float32) / 255
        if t > .96: return b
        f, g = s.flow(i); X, Y = np.meshgrid(np.arange(s.w, dtype=np.float32), np.arange(s.h, dtype=np.float32))
        wa = cv2.remap(a, X - f[..., 0] * t, Y - f[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); wb = cv2.remap(b, X - g[..., 0] * (1 - t), Y - g[..., 1] * (1 - t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return wa * (1 - t) + wb * t
    def at(s, p, sharp=.7, dp=0.):
        """dp: source frames covered while the shutter is open. Above 1.2 the sped-up action is averaged like a real camera would."""
        x = s.big(p, dp); x = grade(x, **s.g) if s.night else np.clip(x, 0, 1); return clarity(sharpen(x, sharp))
    def big(s, p, dp=0.):
        if dp > 1.2: q = [clamp(p + dp * u, 0, s.n - 1) for u in np.linspace(-.42, .42, int(clamp(round(dp) + 1, 3, 7)))]; y = np.mean([s.raw(round(v)).astype(np.float32) for v in q], 0) / 255
        else: y = s.mix(p)
        return cv2.resize(y, (W, H), interpolation=cv2.INTER_LANCZOS4)
def still(name, night=True, **g):
    x = cv2.resize(cv2.imread(f"{A}stills/{name}.png").astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LANCZOS4); return clarity(sharpen(np.clip(grade(x, **g) if night else x, 0, 1), .5))
def M(z=1., cx=.5, cy=.5, rot=0., dx=0., dy=0., sx=1., sy=1., w=W, h=H):
    """Zoom z about the point (cx,cy) of the frame, rotate (degrees), then shift by a fraction of the frame. 2x3 forward matrix."""
    px, py = cx * w, cy * h; r = np.deg2rad(rot); c, s_ = np.cos(r) * z, np.sin(r) * z; m = np.array([[c * sx, s_ * sy, 0], [-s_ * sx, c * sy, 0]], np.float32)
    m[:, 2] = [px - m[0, 0] * px - m[0, 1] * py + dx * w, py - m[1, 0] * px - m[1, 1] * py + dy * h]; return m
def warp(x, m, border=cv2.BORDER_REFLECT_101, val=0): return cv2.warpAffine(x, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=border, borderValue=val)
def move(x, fn, f, shutter=.9, n=None, border=cv2.BORDER_REFLECT_101):
    """fn(frame)->matrix. Averages the move over the open shutter so fast moves smear like a real shutter; n samples adapt to the speed."""
    a, b = fn(f - shutter / 2), fn(f + shutter / 2); c = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], np.float32).T; d = np.abs(a @ c - b @ c).max()
    n = n or int(clamp(d / 5, 1, 44))
    if n <= 1: return warp(x, fn(f), border)
    u = x.astype(np.float32); acc = np.zeros((H, W) + x.shape[2:], np.float32)
    for i in range(n): acc += warp(u, fn(f - shutter / 2 + shutter * (i + .5) / n), border)
    return acc / n
def smear(x, ang=90., k=60):
    """Directional blur. ang 90 = vertical."""
    k = int(k)
    if k < 3: return x
    K = np.zeros((k, k), np.float32); c = (k - 1) / 2; dx, dy = np.cos(np.deg2rad(ang)) * c, np.sin(np.deg2rad(ang)) * c; cv2.line(K, (round(c - dx), round(c - dy)), (round(c + dx), round(c + dy)), 1, 1); return cv2.filter2D(x, -1, K / K.sum(), borderType=cv2.BORDER_REFLECT_101)
def wash(x, k, tint=(1.0, .93, .84), lift=.75):
    """White-blue bleach, k 0..1: overexposes, washes out, tints cold (BGR)."""
    if k <= .003: return x
    t = np.array(tint, np.float32); return np.clip(1 - (1 - np.clip(x * (1 + 1.6 * k), 0, 1)) * (1 - k * lift * t), 0, 1)
def bloom(x, th=.72, amt=.5, r=26): s = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(np.clip(s - th, 0, 1) / (1 - th), (0, 0), r / 4); return 1 - (1 - x) * (1 - np.clip(amt * cv2.resize(b, (W, H)), 0, 1))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def streak(x, cx, cy, amt=.5, half=2.2, reach=.9, col=(1., .78, .45)):
    """Thin horizontal anamorphic flare through (cx,cy) in 0..1."""
    d = np.abs(YY[:, 0] - cy * H); v = np.exp(-(d / half)**1.3) + .28 * np.exp(-(d / (half * 7))**1.2); u = np.exp(-(np.abs(XX[0] - cx * W) / (reach * W))**2); return 1 - (1 - x) * (1 - np.clip(amt * v[:, None, None] * u[None, :, None] * np.array(col, np.float32), 0, 1))
VIG = np.clip(1 - .42 * (((XX / W - .5) / .75)**2 + ((YY / H - .5) / .78)**2)**1.25, 0, 1)[..., None]
def vignette(x, k=1.): return x * (1 - k * (1 - VIG))
def grain(x, k=.016, seed=0): r = np.random.default_rng(seed); n = cv2.resize(r.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H)) + .6 * r.standard_normal((H, W)).astype(np.float32); return np.clip(x + k * n[..., None] * (.35 + .65 * np.sqrt(np.clip(1 - x.mean(2, keepdims=True), 0, 1))), 0, 1)
def chroma(x, k=2.0):
    """Red and blue channels scaled apart from the centre, k = pixels at the edge."""
    o = x.copy(); o[..., 2] = warp(x[..., 2], M(1 + k / W)); o[..., 0] = warp(x[..., 0], M(1 - k / W + 2 * k / W * 0)); return o
class Snow:
    """Snow close to the lens: big soft flakes that streak along a wind direction. Deterministic."""
    def __init__(s, n=90, seed=3, wind=(-.9, 1.2), size=(1.2, 9)):
        r = np.random.default_rng(seed); s.p = r.random((n, 2)); z = r.random(n)**2.2; s.z = z; s.r = lerp(size[0], size[1], z); s.v = np.outer(.004 + .02 * z, wind) * (1 + .3 * r.standard_normal((n, 1))); s.a = lerp(.35, .16, z) * (.6 + .8 * r.random(n))
    def add(s, x, f, amt=1., speed=1., shut=.8):
        L = np.zeros((H // 2, W // 2), np.float32); v = s.v * speed; q = (s.p + v * f) % 1.1 - .05
        for (px, py), (vx, vy), r, a in zip(q, v, s.r, s.a):
            p0 = (int(px * W / 2 * 8), int(py * H / 2 * 8)); p1 = (int((px + vx * shut) * W / 2 * 8), int((py + vy * shut) * H / 2 * 8)); cv2.line(L, p0, p1, float(a), max(1, int(r)), cv2.LINE_AA, 3)
        L = cv2.GaussianBlur(L, (0, 0), 1.6); return 1 - (1 - x) * (1 - np.clip(cv2.resize(L, (W, H))[..., None] * amt * np.array([1, .95, .88], np.float32), 0, 1))
def over(bg, fg, al): al = al[..., None] if al.ndim == 2 else al; return bg * (1 - al) + fg * al

from scipy.interpolate import PchipInterpolator
import glob, os
@functools.lru_cache(None)
def _pc(pts): a = np.array(pts, float); return PchipInterpolator(a[:, 0], a[:, 1], extrapolate=True)
def K(f, *pts):
    """Smooth keyframes that never overshoot. Runs on half a frame past each end so motion blur is right on the first frame after a cut."""
    return float(_pc(tuple(pts))(clamp(f, pts[0][0] - .5, pts[-1][0] + .5)))
def cam(z=1., at=(.5, .5), to=None, rot=0., sx=1., sy=1.): to = to or at; return M(z, at[0], at[1], rot, to[0] - at[0], to[1] - at[1], sx, sy)
def zblur(x, amt, cx=.5, cy=.5, n=14):
    """Radial zoom blur."""
    if amt < .004: return x
    s = np.zeros_like(x, np.float32)
    for i in range(n): s += warp(x, M(1 + amt * (i + .5) / n, cx, cy))
    return s / n
def scr(a, b): return 1 - (1 - a) * (1 - np.clip(b, 0, 1))
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def tone(x, g=.86, lift=.012, tint=(1.03, 1.0, .985)):
    """The reference's night is hazier than ours: open the shadows a little, keep the highlights."""
    y = np.clip(x, 0, 1) ** g; return np.clip((lift + (1 - lift) * y) * np.array(tint, np.float32), 0, 1)
@functools.lru_cache(None)
def mask(name, grow=0, soft=1.5):
    m = cv2.resize(cv2.imread(f"{A}mask/{name}_raw.png", 0), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255; m = np.clip((m - .35) / .4, 0, 1)
    if grow: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1,) * 2))
    return cv2.GaussianBlur(m, (0, 0), soft)
# ---- the ride: the reference's camera never rests. Every shot runs out of one cut, settles, and runs into the next.
@functools.lru_cache(None)
def _rides():
    import json; return json.load(open(A + "camera_path.json"))
def _grid(st=8):
    """Every 8th pixel, one cell wider than the frame, so that enlarging the map is exact up to the edge."""
    return (st * (np.arange(W // st + 2) - .5) - .5) / W, (st * (np.arange(H // st + 2) - .5) - .5) / H
class Ride:
    """How far car and scenery stand from their place in the calmest frame of the shot, at any moment of it (camera_path.json: numbers only, from tracked points).
    Car and scenery move apart, as in front of a real camera: the ice opens up under a climbing lens while the car stays a car."""
    def __init__(s, key):
        d = _rides(); s.kn = np.array(d["knots"]); d = d["shots"][str(key)]; s.a, s.b, s.c = d["first"], d["last"], d["calm"]; s.span = np.array(d["span"]) - .5; s.p = {}; s.ys = np.linspace(-.8, 1.8, 521)
        for k in ("car", "env"):
            if d[k]: z = np.array(d[k]); z = np.concatenate([[2 * z[0] - z[1]], z, [2 * z[-1] - z[-2]]]); s.p[k] = PchipInterpolator(np.arange(s.a - 1, s.b + 2), z, axis=0)      # one step past each end keeps the blur right next to a cut
    def at(s, k, g): return s.p[k](clamp(g, s.a - .5, s.b + .5))
    def car(s, g, ends=None, least=0.):
        """Screen position -> where that bit of the car was in the calm frame. The curve holds over the car's own height and runs on straight above and below it, so nothing folds back into the picture."""
        z = s.at("car", g).copy(); add = max(0., least - 1 - z[1, 0]); z[1, 0] += add; z[2, 1] += add; X, Y = np.meshgrid(*_grid()); X, Y = X - .5, Y - .5; m = np.linalg.inv(np.eye(2) + z[1:3].T); x, y = (m[i, 0] * (X - z[0, 0]) + m[i, 1] * (Y - z[0, 1]) for i in (0, 1)); lo, hi = s.span
        for e in (lo, hi):
            if 1 + z[2, 1] + 2 * z[3, 1] * e < .35 and abs(e) > .02: z[3, 1] = (.35 - 1 - z[2, 1]) / (2 * e)
        for e, side in zip(ends or (), (-1, 1)):      # left and right end of our picture, in the calm frame: past them the car is mirrored
            e, y = e - .5, Y[:, 0].copy()
            for _ in range(8): q = np.clip(y, lo, hi); y = y - np.clip((y + z[0, 1] + z[1, 1] * e + z[2, 1] * y + z[3, 1] * q * (2 * y - q) + z[4, 1] * e * y - Y[:, 0]) / np.maximum(1 + z[2, 1] + 2 * z[3, 1] * q + z[4, 1] * e, .3), -.3, .3)
            q = np.clip(y, lo, hi); u = (e + z[0, 0] + z[1, 0] * e + z[2, 0] * y + z[3, 0] * q * (2 * y - q) + z[4, 0] * e * y)[:, None]; X = np.where(side * (X - u) > 0, 2 * u - X, X)
        x, y = (m[i, 0] * (X - z[0, 0]) + m[i, 1] * (Y - z[0, 1]) for i in (0, 1))
        for _ in range(9):
            q = np.clip(y, lo, hi); Q = q * (2 * y - q); ex, ey = (z[0, i] + z[1, i] * x + z[2, i] * y + z[3, i] * Q + z[4, i] * x * y + (x, y)[i] - (X, Y)[i] for i in (0, 1)); a, c = 1 + z[1, 0] + z[4, 0] * y, z[1, 1] + z[4, 1] * y; b, d = z[2, 0] + 2 * z[3, 0] * q + z[4, 0] * x, 1 + z[2, 1] + 2 * z[3, 1] * q + z[4, 1] * x; t = a * d - b * c; t = np.where(np.abs(t) < .05, .05, t); x, y = x - np.clip((d * ex - b * ey) / t, -.3, .3), y - np.clip((a * ey - c * ex) / t, -.3, .3)
        return x + .5, y + .5
    def env(s, g):
        """The same for sky, mist and ice."""
        z = s.at("env", g); n = len(s.kn); q = np.clip(s.ys, s.kn[0], s.kn[-1]); T = PchipInterpolator(s.kn, np.hstack([z[:n], z[n:]]))(q); e = (T[-1:] - T[np.searchsorted(s.ys, s.kn[-1]) - 24:][:1]) / (24 * (s.ys[1] - s.ys[0])); T = T + np.maximum(s.ys - s.kn[-1], 0)[:, None] * np.clip(e, -.5, 1.5); X, Y = _grid(); o = np.zeros((2, len(Y), len(X))); dy = s.ys[1] - s.ys[0]; mid = len(s.ys) // 2
        for j, u in enumerate(X):
            x = np.full(len(Y), u)
            for _ in range(3):
                F = s.ys + T[:, 1] + T[:, 3] * (np.mean(x) - .5); d = np.maximum(np.diff(F), .15 * dy); F = np.r_[0, np.cumsum(d)] + F[mid] - d[:mid].sum(); y = np.interp(Y, F, s.ys); x0, x1 = (np.interp(y, s.ys, T[:, i]) for i in (0, 2)); x = (u - .5 - x0) / np.maximum(1 + x1, .25) + .5
            o[0, :, j], o[1, :, j] = x, y
        return o[0], o[1]
@functools.lru_cache(None)
def the_ride(key): return Ride(key)
@functools.lru_cache(None)
def _dither(): v = 52.9829189 * ((.06711056 * XX + .00583715 * YY) % 1); return (v % 1 - .5).astype(np.float32)
def _look(im, xy, base, border, to=None):
    """The picture through a coarse map. to: where the map is one blur step later; every pixel looks at its own moment in between, so that a long blur has no steps in it."""
    m = cv2.invertAffineTransform(np.float32(base)); up = lambda v: cv2.resize(v.astype(np.float32), (W + 16, H + 16), interpolation=cv2.INTER_LINEAR)[8:-8, 8:-8]; q = []
    for i in (0, 1): f = lambda p: m[i, 0] * p[0] * W + m[i, 1] * p[1] * H + m[i, 2]; a = f(xy); q.append(up(a) if to is None else up((a + f(to)) / 2) + up(f(to) - a) * _dither())
    return cv2.remap(im, q[0], q[1], cv2.INTER_LINEAR, borderMode=border)
def fill(x, m, hz=.47, core=None):
    """What stands behind the car: the picture around it, grown softly into the hole. Mist, sky and ice are carried in from both sides at their own height; below the horizon (hz) the ice in front of the car lends its cracks."""
    s = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32); w = np.clip((1 - cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)) * 1.02 - .02, 0, 1); C, V = [s * w[..., None]], [w]
    while min(C[-1].shape[:2]) > 4: C.append(cv2.pyrDown(C[-1])); V.append(cv2.pyrDown(V[-1]))
    y = C[-1] / np.maximum(V[-1], 1e-4)[..., None]
    for c, v in zip(C[-2::-1], V[-2::-1]): u = cv2.pyrUp(y, dstsize=(c.shape[1], c.shape[0])); k = np.clip(v * 1.5, 0, 1)[..., None]; y = c / np.maximum(v, 1e-3)[..., None] * k + u * (1 - k)
    for q in (90, 34, 13): c, v = (cv2.GaussianBlur(z, (0, 0), q, sigmaY=max(2., q / 9), borderType=cv2.BORDER_REPLICATE) for z in (C[0], w)); k = smooth(v / .10)[..., None]; y = y * (1 - k) + c / np.maximum(v, 1e-3)[..., None] * k
    y = cv2.resize(y, (W, H), interpolation=cv2.INTER_CUBIC); rows = np.where((m > .5).sum(1) > W * .08)[0]
    if len(rows) and rows[-1] < H * .90 and rows[-1] > H * (hz + .03):
        bot = rows[-1] + 30; r = np.arange(H, dtype=np.float32); k = min(1., (H - 6 - bot) / max(1, bot - hz * H)); src = np.where(r < bot, bot + (bot - r) * k, r); d = cv2.remap(x, XX, np.broadcast_to(src[:, None], (H, W)).astype(np.float32).copy(), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); l = d.mean(2); b = cv2.GaussianBlur(cv2.resize(l, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7); q = l / np.maximum(cv2.resize(b, (W, H)), .03); on = smooth((r / H - hz) / .05) * smooth((bot + 20 - r) / 60); y = y * (1 + (np.clip(q, .5, 2.2) - 1) * on[:, None] * (1 if core is None else core))[..., None]
    return np.clip(y, 0, 1)
def empty(x, m, hz=.47, reach=46, detail=1.):
    """The picture with its car taken out. detail: how much of the ice in front of the car is mirrored under it (little where cracks are laid over it anyway; bright mist times bright ice would show as a white block)."""
    k = np.ones((3, 3), np.uint8); hole = cv2.GaussianBlur(cv2.resize(cv2.dilate(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), k, iterations=max(1, reach // 8)), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 14); hole = np.clip(np.maximum(hole * 1.15, m), 0, 1); return x * (1 - hole[..., None]) + fill(x, hole, hz, detail * smooth((cv2.GaussianBlur(m, (0, 0), 5) - .80) / .2)) * hole[..., None]
def ride(x, key, f, base, m=None, shutter=.55, cut=False, reach=46, hz=.47, bg=None, least=0., left=None, ice=None, open_right=False):
    """x: our picture. base: the 2x3 camera that frames it in the calm frame. m: the car's mask in x; without it the whole picture rides with the car.
    cut: the car runs out of the picture (past its end it is mirrored, as in the reference); otherwise it is drawn once, on scenery that has no car in it. bg: other scenery (already empty) and its own camera. least: never let the car shrink below this, where our picture has nothing more to show. left: a version of x whose mirror image carries the car on past the left edge. ice: (light of extra cracks, shade between them); they lie on the ice and run on under the car. open_right: past the right edge there is scenery, no mirrored car."""
    R = the_ride(key); a, b = f - shutter / 2, f + shutter / 2; u = x.astype(np.float32); REF = cv2.BORDER_REFLECT_101; ends = (base[0, 2] / W, (base[0, 0] * W + base[0, 2]) / W) if cut else None; way = lambda k: max(np.abs((p - q) * L).max() for p, q, L in zip(getattr(R, k)(a), getattr(R, k)(b), (W, H)))
    if m is None: n = int(clamp(way("car") / 6, 1, 26)); return sum(_look(u, R.car(f + shutter * ((i + .5) / n - .5), ends, least), base, REF) for i in range(n)) / n
    hs = cv2.invertAffineTransform(np.float32(base)) @ np.array([W / 2, hz * H, 1]); own = empty(u, m, hs[1] / H, reach, 1. if ice is None else .25); back, bb = (own, base) if bg is None else bg
    if ice is not None: c, d = ice; v = (1 - m)[..., None]; low = smooth((YY / H - hs[1] / H - .02) / .05)[..., None]; u, own, back = (ice_tone(q, low * z) for q, z in ((scr(u * (1 - (1 - d) * v), c * v), v), (scr(own * d, c), 1.), (scr(back * d, c), 1.)))
    lay = lambda v: np.dstack([v * m[..., None] + (v - own) * (1 - m[..., None]), m]).astype(np.float32); car = lay(u)
    if left is not None: E = 380; car, back = (np.hstack([q[:, E:0:-1], r]) for q, r in ((lay(left.astype(np.float32)), car), (back, back))); shift = np.float32([[1, 0, -E], [0, 1, 0]]); base = bb = (np.vstack([base, [0, 0, 1]]) @ np.vstack([shift, [0, 0, 1]]))[:2]; ends = (-9., ends[1])
    if open_right: E = 380; car, back = (np.hstack([q, z]) for q, z in ((car, np.zeros((H, E, 4), np.float32)), (back, back[:, -2:-E - 2:-1]))); ends = (ends[0], 9.)
    n = int(clamp(max(way("car"), way("env")) / 6, 1, 26)); o = 0.      # at rest the two layers add up to the picture itself; light around the car travels with it
    T = [f + shutter * (i / n - .5) for i in range(n + 1)] if n > 1 else [f]; pc, pe = [R.car(g, ends, least) for g in T], [R.env(g) for g in T]
    for i in range(n): j = i + 1 if n > 1 else None; c = _look(car, pc[i], base, REF if cut else cv2.BORDER_CONSTANT, j and pc[j]); o = o + _look(back, pe[i], bb, REF, j and pe[j]) * (1 - c[..., 3:]) + c[..., :3]
    return np.clip(o / n, 0, 1)
LEVELS = (1, 5, 15, 30, 50, 70, 85, 95, 99)
def crisp(l): d = l.std() + 1 / 255; return np.abs(np.diff(l, axis=1)).mean() / d, np.abs(np.diff(l, axis=0)).mean() / d      # how much fine detail there is across and down, for the contrast there is
def follow(x, f):
    """The light and the softness of the reference, as numbers (camera_path.json). Flash frames: nine levels per colour. Every frame of a ride: how bright each eighth of the picture is and how much fine detail is left, compared with the calm frame of the shot."""
    d = _rides(); fl, li, so = (d.get(k, {}).get(str(int(f))) for k in ("flash", "light", "soft"))
    if so is not None:
        g = cv2.cvtColor(np.clip(cv2.resize(x, (540, 960), interpolation=cv2.INTER_AREA), 0, 1), cv2.COLOR_BGR2GRAY); q = [0., 0.]
        for _ in range(2):
            for i in (0, 1):
                a, b = 0., so[2] / 2; h = cv2.GaussianBlur(g, (0, 0), sigmaX=max(q[0], .01), sigmaY=max(q[1], .01)) if max(q) else g
                if crisp(h)[i] <= so[i] * 1.06 and q[i] == 0: continue
                for _ in range(6): c = (a + b) / 2; z = [q[0], q[1]]; z[i] = c; r = crisp(cv2.GaussianBlur(g, (0, 0), sigmaX=max(z[0], .01), sigmaY=max(z[1], .01)))[i]; a, b = (c, b) if r > so[i] else (a, c)
                q[i] = (a + b) / 2
        if max(q) > .3: x = cv2.GaussianBlur(x, (0, 0), sigmaX=max(2 * q[0], .01), sigmaY=max(2 * q[1], .01))
    if fl is not None:      # brightness first, then the colour the reference has at that brightness; paint and lamps keep some of their own
        s = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA).mean(2); a = np.maximum.accumulate(np.percentile(s, LEVELS) + np.arange(9) * 2e-3); t = np.maximum(np.float32(fl[0]), 1) / 255; b = np.maximum.accumulate(t.mean(0) + np.arange(9) * 1e-4); l = x.mean(2); m = np.interp(l, np.r_[0, a, max(1.001, a[-1] + .01)], np.r_[max(0., b[0] - a[0] * .8), b, 1]).astype(np.float32)
        c = np.dstack([m * np.interp(m, b, t[i] / b).astype(np.float32) for i in range(3)]); own = x * (m / np.maximum(l, .02))[..., None]; hi = x.max(2); w = smooth(((hi - x.min(2)) / np.maximum(hi, .03) - .48) / .25)[..., None] * .78; x = lerp(x, np.minimum(c * (1 - w) + own * w, 1), fl[1])
    if li is not None: h = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA).mean(2).reshape(8, 60, 270).mean((1, 2)); lo, hi = (.70, 1.35) if fl is not None else (.50, 1.60); x = bands(x, np.clip(np.float32(li) / 255 / np.maximum(h, .01), lo, hi))
    return np.clip(x, 0, 1)
def bands(x, g): g = np.interp(np.arange(H) / H, (np.arange(8) + .5) / 8, g).astype(np.float32); g = g[:, None]; hot = smooth((x.min(2, keepdims=True) - .70) / .20); return x * (g[..., None] + np.maximum(1 - g[..., None], 0) * hot)      # lamps keep their full brightness
class Ice:
    """Ice chunks in 3D, thrown from a point towards the lens. Sprites are cut from our own burst clips."""
    S = {}
    @staticmethod
    def prep(i): ys, xs = np.where(i[..., 3] > .05); return i[max(0, ys.min() - 3):ys.max() + 4, max(0, xs.min() - 3):xs.max() + 4]
    def __init__(s, n=120, seed=1, src=(.5, .5), f0=0, speed=1., spread=1., z0=(1.2, 5.), size=.05, up=.0, focus=None, kind="crystal", core=.07):
        s.focus = focus
        if kind not in Ice.S: Ice.S[kind] = [Ice.prep(cv2.imread(p, -1).astype(np.float32) / 255) for p in sorted(glob.glob(A + f"ui/{kind}/*.png"))]
        s.S = Ice.S[kind]
        r = np.random.default_rng(seed); th = r.random(n) * 2 * np.pi; rad = np.sqrt(core + (1 - core) * r.random(n)) * spread; s.v = np.c_[np.cos(th) * rad * .34, np.sin(th) * rad * .34 * W / H * 1.35 - up, -(.10 + .16 * r.random(n))] * speed; s.z = r.uniform(*z0, n); s.i = r.integers(0, len(s.S), n); s.a = r.random(n) * 360; s.w = r.normal(0, 16, n); s.sz = size * (.45 + 1.1 * r.random(n)**1.6); s.src = src; s.f0 = f0
    def add(s, x, f, amt=1., g=.004, near=.32, gain=1., sh=.8, hot=0.):
        t = f - s.f0
        if t < 0 or amt <= 0: return x
        def pos(k, u): z = s.z[k] + s.v[k, 2] * u; q = 1 / max(z, .05); return s.src[0] + s.v[k, 0] * u * q, s.src[1] + (s.v[k, 1] * u + g * u * u * .5) * q, z
        out_ = x.copy()
        for k in np.argsort(-(s.z + s.v[:, 2] * t)):
            px, py, z = pos(k, t)
            if z < near or not (-.3 < px < 1.3 and -.2 < py < 1.2): continue
            bx, by, _ = pos(k, t - sh); sp = s.S[s.i[k]]; w = s.sz[k] / z * W; sc = w / max(sp.shape[:2]); L = np.hypot((px - bx) * W, (py - by) * H); d = int(max(sp.shape[:2]) * sc * 1.5 + L + 10)
            if d < 4 or d > 1500: continue
            m = cv2.getRotationMatrix2D((sp.shape[1] / 2, sp.shape[0] / 2), s.a[k] + s.w[k] * t, sc); m[:, 2] += d / 2 - np.array([sp.shape[1] / 2, sp.shape[0] / 2]); im = sp.copy(); im[..., :3] *= im[..., 3:]; im = cv2.warpAffine(im, m, (d, d), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
            if L > 3: im = smear(im, np.rad2deg(np.arctan2((py - by) * H, (px - bx) * W)), min(L, 150))
            df = clamp((.62 - z) * 12, 0, 9) if s.focus is None else clamp(abs(1 / z - 1 / s.focus) * 17 - .7, 0, 9)
            if df > 1: im = cv2.GaussianBlur(im, (0, 0), df)
            X, Y = int(px * W - d / 2), int(py * H - d / 2); x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + d), min(H, Y + d)
            if x1 <= x0 or y1 <= y0: continue
            p = im[y0 - Y:y1 - Y, x0 - X:x1 - X]; p = np.dstack([p[..., :3] * (1 + hot * smooth((p[..., :3].mean(2, keepdims=True) / np.maximum(p[..., 3:], .05) - .5) / .3)), p[..., 3]]) if hot else p; al = p[..., 3:] * .93 * amt * clamp((z - near) * 6); out_[y0:y1, x0:x1] = out_[y0:y1, x0:x1] * (1 - al) + np.clip(p[..., :3] * gain, 0, 1) * .93 * amt * clamp((z - near) * 6)
        return out_

class Shatter:
    """Breaks a picture of an ice body into chunky bevelled plates and throws them at the lens.
    img: BGR float picture, m: 0..1 body mask, src: burst centre (fractions). Plates are small near the top of the body and large towards the camera."""
    def __init__(s, img, m, src, n=120, seed=1, near=2.2, f0=0., v=.13, acc=.05, spin=7., gap=2.2, gain=1.15, tilt=.10, up=0., tex=.35, bright=.56, fine=.060, jit=.010, grow=.85, even=.16):
        from scipy.spatial import cKDTree
        r = np.random.default_rng(seed); h, w = H // 2, W // 2; ms = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA); ys, xs = np.where(ms > .5); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); P = []
        while len(P) < n:
            i = r.integers(0, len(ys)); t = (ys[i] - y0) / (y1 - y0); d = np.hypot(xs[i] - src[0] * w, ys[i] - src[1] * h); need = (fine + .055 * near * t**1.6 + .035 * min(d / w, 1) * (fine > .05)) * w * (.75 if len(P) < n * .7 else .55)
            if all(np.hypot(xs[i] - a, ys[i] - b) > need for a, b in P) or r.random() < .004: P.append((xs[i], ys[i]))
        P = np.array(P, float); jx = cv2.resize(r.normal(0, 1, (30, 17)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 3.; X = np.c_[(np.mgrid[0:h, 0:w][1] + jx).ravel(), (np.mgrid[0:h, 0:w][0] - jx).ravel()]; lab = cKDTree(P).query(X)[1].reshape(h, w); s.q = []
        soft = np.clip(cv2.GaussianBlur(img, (0, 0), 1.6) * gain, 0, 1); grain_ = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0, 0), 9); grain_ = (grain_ - grain_.mean()) / grain_.std()
        for k in range(len(P)):
            b = ((lab == k) & (ms > .5)).astype(np.uint8); area = int(b.sum())
            if area < 90: continue
            yy, xx = np.where(b); a0, a1, b0, b1 = max(0, yy.min() - 8), min(h, yy.max() + 9), max(0, xx.min() - 8), min(w, xx.max() + 9); c = cv2.resize(b[a0:a1, b0:b1].astype(np.float32), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); c = np.pad(c, 12); sz = np.sqrt(area * 4)
            rd = cv2.GaussianBlur(c, (0, 0), max(3., sz * .055)); c = (rd > .52).astype(np.uint8); d = cv2.distanceTransform(c, cv2.DIST_L2, 5); al = np.clip((d - gap) / 1.6, 0, 1); bw = clamp(sz * .17, 7, 30); hg = cv2.GaussianBlur(smooth(np.clip((d - gap) / bw, 0, 1)).astype(np.float32), (0, 0), 1.2); gx, gy = cv2.Sobel(hg, cv2.CV_32F, 1, 0, ksize=3) / 8 * bw, cv2.Sobel(hg, cv2.CV_32F, 0, 1, ksize=3) / 8 * bw
            oy, ox = a0 * 2 - 12, b0 * 2 - 12; hh, ww = c.shape; T = np.zeros((hh, ww, 3), np.float32); G = np.zeros((hh, ww), np.float32); u0, v0 = max(0, oy), max(0, ox); u1, v1 = min(H, oy + hh), min(W, ox + ww); T[u0 - oy:u1 - oy, v0 - ox:v1 - ox] = soft[u0:u1, v0:v1]; G[u0 - oy:u1 - oy, v0 - ox:v1 - ox] = grain_[u0:u1, v0:v1]
            lum = T.mean(2); det = np.clip((lum - cv2.GaussianBlur(lum, (0, 0), 10)) * 1.5, -.16, .22); low, top, side = np.clip(-gy, 0, 1), np.clip(gy, 0, 1), np.abs(gx); core = cv2.warpAffine(low, np.float32([[1, 0, 0], [0, 1, -bw * .75]]), (ww, hh))
            I = bright * (1 + .16 * r.normal()) + det + .045 * G * tex - .06 * hg - .16 * core + low * (.50 + .20 * r.random()) + top * .10 + side * .05      # the reference's plates: pale blue glass, thick bright lower edge with a darker line above it
            T = np.clip(np.minimum(I, .97)[..., None] * np.array([1.21, 1.0, .885], np.float32), 0, 1); cx, cy = (np.where(c)[1].mean() + ox, np.where(c)[0].mean() + oy); dv = np.array([cx / W - src[0], cy / H - src[1]])
            s.q.append(dict(p=np.dstack([T * al[..., None], al]).astype(np.float32), c=(cx, cy), o=(ox, oy), v=dv, k=(1 + r.normal(0, even)) * (1 + 3 * even * r.random() * (1 - (cy - y0 * 2) / (y1 * 2 - y0 * 2 + 1))), j=r.normal(0, jit, 2), w=r.normal(0, spin), t=r.normal(0, tilt, 2), tp=r.random(2) * 6.28))
        s.q.sort(key=lambda z: z['c'][1]); s.src, s.f0, s.vv, s.acc, s.up, s.grow = src, f0, v, acc, up, grow
    def layer(s, f, z=1., at=(.5, .5), to=(.5, .5), sy=1.):
        """Premultiplied plates and coverage at time f, seen through a camera of zoom z."""
        t = max(0., f - s.f0); P = np.zeros((H, W, 4), np.float32); g = s.vv * t + s.acc * t * t
        for q in s.q:
            e = 1 + g * q['k'] * 1.9; x = s.src[0] + q['v'][0] * e + q['j'][0] * t; y = s.src[1] + q['v'][1] * e + (q['j'][1] - s.up) * t; sc = 1 + g * q['k'] * s.grow; X, Y = (to[0] + (x - at[0]) * z) * W, (to[1] + (y - at[1]) * z * sy) * H; a = np.deg2rad(q['w'] * t); tx, ty = 1 - abs(np.sin(q['t'][0] * t)) * .6, 1 - abs(np.sin(q['t'][1] * t)) * .6; A = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ np.diag([tx, ty]) * sc * z; A = np.diag([1, sy]) @ A; hh, ww = q['p'].shape[:2]; cc = np.array([q['c'][0] - q['o'][0], q['c'][1] - q['o'][1]]); cor = (A @ (np.array([[0, 0], [ww, 0], [0, hh], [ww, hh]], float) - cc).T).T + [X, Y]; x0, y0 = np.floor(cor.min(0)).astype(int); x1, y1 = np.ceil(cor.max(0)).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            m = np.c_[A, np.array([X, Y]) - A @ cc - [x0, y0]]; im = cv2.warpAffine(q['p'], m, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); P[y0:y1, x0:x1] = P[y0:y1, x0:x1] * (1 - im[..., 3:]) + im
        return P
    def draw(s, x, f, fn=None, shutter=.5, n=None, amt=1., op=.97):
        """fn(g) gives dict(z, at, to, sy) for the camera at time g. Samples follow the speed, so fast plates smear instead of strobing."""
        c = lambda g: fn(g) if fn else {}
        if n is None:
            def tip(g): t = max(0., g - s.f0); q = c(g); return (s.vv * t + s.acc * t * t) * 1.9, q.get('z', 1.)
            (e0, z0), (e1, z1) = tip(f - shutter / 2), tip(f + shutter / 2); n = int(clamp(abs((1 + e1 * 1.3) * z1 - (1 + e0 * 1.3) * z0) * .5 * H / 7, 5, 36))
        A = np.zeros((H, W, 4), np.float32); 
        for g in f + shutter * ((np.arange(n) + .5) / n - .5): A += s.layer(g, **c(g))
        A *= op * amt / n; return x * (1 - A[..., 3:]) + A[..., :3]

def flash(x, k, defocus=1.):
    """The flash is an exposure punch, not a white fade: the frame defocuses, light parts blow out blue-white, blacks stay black."""
    if k <= .01: return x
    y = lerp(x, cv2.GaussianBlur(x, (0, 0), 2 + 11 * k * defocus), min(1., 1.25 * k)); y = np.clip(y - .05 * k, 0, None) * (1 + 1.55 * k); l = y.mean(2, keepdims=True); tint = np.array([1.12, 1.0, .93], np.float32)
    y = lerp(y, l * tint, np.clip((l - .30) / .45, 0, 1) * .85 * min(1, k * 1.6)); g = cv2.GaussianBlur(np.clip(l[..., 0] - .42, 0, 1.1), (0, 0), 52)[..., None] * tint * 1.0 * k; y = y + g; return np.where(y < .75, y, .75 + .25 * (1 - np.exp(-(y - .75) / .25))).astype(np.float32)
# ---- grade: fitted to the reference's tones on sky and ice. The car keeps a lighter curve so the paint stays deep.
_KG = (np.array([.785, .71, .66], np.float32), np.array([.56, .555, .51], np.float32))
_LX = np.array([0, 3.8, 7, 11.8, 16.9, 24.4, 45.4, 75.6, 119.7, 191.6, 252, 255]) / 255; _LY = np.array([2, 11, 21, 30, 38, 48, 70, 93, 121, 162, 226, 236]) / 255
_TY = np.array([0, 24, 40, 71, 118, 153, 217, 255]) / 255; _TB = np.array([1.77, 1.68, 1.50, 1.345, 1.276, 1.203, 1.112, 1.04]); _TG = np.array([.925, .940, .968, .980, .985, .978, .985, 1.0]); _TR = np.array([.70, .74, .81, .861, .884, .915, .955, .985])
@functools.lru_cache(None)
def _luts():
    from scipy.interpolate import PchipInterpolator as Q
    g = np.linspace(0, 1, 4096); return Q(_LX, _LY)(g).astype(np.float32), np.stack([Q(_TY, t)(g) for t in (_TB, _TG, _TR)], 1).astype(np.float32)
def env_curve(x, keep=.16):
    """Tone curve and one steel-blue split tone for everything that is not the car. Red lamp light on the ice keeps its colour; warm white does not (the reference's headlights fall blue-white on the ice)."""
    x = np.clip(x, 0, 1); L, T = _luts(); Y = x @ np.array([.11, .59, .30], np.float32); y = L[(Y * 4095).astype(np.int32)]; t = y[..., None] * T[(y * 4095).astype(np.int32)]; o = x * (y / np.maximum(Y, .004))[..., None]; w = np.clip((x[..., 2] - np.maximum(x[..., 0], x[..., 1]) * 1.38) / (.22 * x[..., 2] + .02), 0, 1)[..., None]; w = np.maximum(w, keep * (1 - smooth((YY / H - .55) / .06))[..., None] if x.shape[:2] == (H, W) else keep); return np.clip(t * (1 - w) + np.minimum(o, 1) * w, 0, 1)
def ice_tone(x, k=1.):
    """The steel-blue tone the ice has at each brightness, laid over x (k 0..1). Red lamp light is left alone."""
    x = np.clip(x, 0, 1).astype(np.float32); _, T = _luts(); Y = x @ np.array([.11, .59, .30], np.float32); r = np.clip((x[..., 2] - np.maximum(x[..., 0], x[..., 1]) * 1.38) / (.22 * x[..., 2] + .02), 0, 1)[..., None]; return x + (np.clip(Y[..., None] * T[(np.minimum(Y, 1) * 4095).astype(np.int32)], 0, 1) - x) * (1 - r) * k
def car_curve(x): x = np.clip(x, 0, 1); return np.clip(np.power(np.maximum(x, 1e-4), .86) * .985 + np.array([.010, .006, .005], np.float32), 0, 1)
ZOOMS = dict(N12=((0, 1), (10, 1.008), (20, 1.02), (40, 1.051), (60, 1.087), (90, 1.15)), N13=((0, 1), (20, 1.026), (40, 1.073), (56, 1.128), (70, 1.186), (80, 1.236), (90, 1.286), (100, 1.342)), N23=((0, 1), (20, 1.035), (40, 1.091)), N06=((0, 1), (20, 1.049), (40, 1.126), (60, 1.22)))
POLY = dict(N07=[[(0, 0), (1, 0), (1, 1), (0, 1)]], N19=[[(.055, .615), (.06, .47), (.085, .39), (.19, .352), (.46, .318), (.80, .296), (1.0, .222), (1.0, .60), (.82, .592), (.74, .635), (.60, .650), (.47, .632), (.40, .585), (.35, .575), (.34, .618)]],
    N11=[[(.34, .045), (.33, .13), (.42, .195), (.56, .185), (.77, .17), (.73, .28), (.62, .31), (.42, .315), (.28, .345), (.24, .41), (.19, .47), (.165, .58), (.155, .68), (.08, .70), (.06, .78), (.065, 1), (1, 1), (1, 0), (.6, .04)]],
    N17=[[(.38, .62), (.385, .45), (.41, .42), (.46, .395), (.40, .39), (.405, .365), (.47, .365), (.50, .38), (.53, .36), (.60, .305), (.72, .297), (1, .30), (1, .63), (.6, .63)]], N18=[[(0, .275), (.1, .24), (.3, .205), (.5, .185), (.7, .165), (.9, .15), (1, .12), (1, .70), (0, .70)]])
FOG = dict(N12=(.43, .15, .95), N13=(.40, .17, 1.12), N06=(.36, .15, .76), N22=(.44, .08, .46), N24=(.40, .13, .92), N09=(.36, .15, .70), N19=(.37, .15, .72), N23=(.33, .13, .62), N10=(.35, .17, 1.0), N08=(.34, .20, .85), N16=(.36, .12, .59), N04=(.46, .14, .72), N04B=(.46, .14, .72), N05=(.50, .11, .44))   # centre, spread, strength of the backlit mist
SKY = dict(N12=.030, N13=.115, N06=.050, N24=.022, N09=.10, N19=.085, N23=.045, N10=.075, N08=.22, N16=.05, N21=.20)      # how far low cloud lifts the sky
GROUND = dict(N06=.66, N23=.56, N12=.92)                                                     # ice in front of the car: these stills were lit brighter than the rest
SAME = dict(N16="N06")
@functools.lru_cache(None)
def car_mask(name):
    name = SAME.get(name, name)
    if name in POLY: m = np.zeros((H, W), np.uint8); [cv2.fillPoly(m, [np.int32([(x * W, y * H) for x, y in q])], 255) for q in POLY[name]]; return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 5)
    return cv2.GaussianBlur(mask(name, 3, 2.), (0, 0), 5) if os.path.exists(f"{A}mask/{name}_raw.png") else None
@functools.lru_cache(None)
def _fogtile():
    r = np.random.default_rng(77); o = np.zeros((512, 512), np.float32)
    for k, a in ((6, 1.), (12, .55), (28, .30), (60, .16)): g = r.random((k, k)).astype(np.float32); g = np.pad(g, 2, mode='wrap'); z = 512 / k; X, Y = np.meshgrid(np.arange(512) / z + 2, np.arange(512) / z + 2); o += a * cv2.remap(g, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC)
    return (o - o.min()) / np.ptp(o)
def mist(p, y0, sg, k):
    """Drifting backlit fog bank: soft above the horizon, short below it."""
    h, w = H // 4, W // 4; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u, v = X / w, Y / h; t = _fogtile(); f = lambda a, b, dx, dy: cv2.remap(t, ((u * a + dx) % 1 * 511).astype(np.float32), ((v * b + dy) % 1 * 511).astype(np.float32), cv2.INTER_LINEAR); n = .62 * f(.55, .95, p * .0022, .1 + p * .0006) + .38 * f(1.1, 1.7, -p * .003 + .4, .6); n = np.clip((n - .28) / .42, 0, 1); d = v - y0; e = np.exp(-(d / np.where(d < 0, sg, sg * .62))**2); return cv2.resize(k * e * (.42 + .58 * n), (W, H), interpolation=cv2.INTER_CUBIC)
def cloud(p, k, name):
    """Low cloud over the sky; round the car, and thin above it, in the shot from above."""
    h, w = H // 4, W // 4; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u, v = X / w, Y / h; t = _fogtile(); f = lambda a, b, dx, dy: cv2.remap(t, ((u * a + dx) % 1 * 511).astype(np.float32), ((v * b + dy) % 1 * 511).astype(np.float32), cv2.INTER_LINEAR); n = np.clip((.6 * f(.6, 1.1, p * .0018 + .3, .5) + .4 * f(1.3, 2.3, -p * .0026, .2) - .25) / .45, 0, 1); e = smooth((np.hypot((u - .5) / .62, (v - .47) / .46) - .52) / .5) * 1.5 if name == "N21" else 1 - smooth((v - .26) / .14); return cv2.resize(k * e * (.45 + .95 * n), (W, H), interpolation=cv2.INTER_CUBIC)
def grade2(y, name, p=0., env=1., flat=.5):
    """y: ungraded picture. Surroundings get the fitted hazy curve and the mist, the car keeps deep, true Bayside Blue."""
    m = car_mask(name); g = grade(y); car = car_curve(grade(y, violet=.22, sat=.97)); l = g.mean(2, keepdims=True); g = lerp(g, cv2.GaussianBlur(g, (0, 0), 1.6), smooth((.10 - l) / .09) * .8); sk = (1 - smooth((YY / H - .28) / .10))[..., None] * (.35 if name == 'N24' else .75); g = lerp(g, cv2.GaussianBlur(g, (0, 0), 5), sk) if name in SKY and name != 'N21' else g; e = env_curve(g)
    if name in GROUND: e = e * lerp(1., GROUND[name], smooth((YY / H - .60) / .10))[..., None]
    if name in SKY: e = 1 - (1 - e) * (1 - cloud(p, SKY[name], name)[..., None] * np.array([1.0, .75, .64], np.float32))
    if name in FOG: k = mist(p, *FOG[name]); e = 1 - (1 - e) * (1 - k[..., None] * np.array([.90, .79, .73], np.float32))
    if m is None: return lerp(car, e, flat * env)
    z = float(np.interp(p, *zip(*ZOOMS[name]))) if name in ZOOMS else 1.
    if z != 1.: m = cv2.warpAffine(m, M(z, .5, .45)[:2].astype(np.float32), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if name == "N16": m = m * (1 - smooth((p - 22) / 50))
    return lerp(car, e, (env * (1 - m))[..., None])
