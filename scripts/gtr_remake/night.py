"""night.py - frames 485..867 of the GT-R remake: day-to-ice, the geyser, the drop and every ramp, whip and flash after it.
Shot order, cut frames and move sizes were read off the reference by eye; every pixel here comes from our own stills and clips."""
from fx import *
from fx import _fogtile as _fog
FLAT = dict(N04=1., N04B=1., N05=.85, N16=.62, N17=.55, N18=.50, N11=.42, N07=.12, N02=.9)                    # share of the hazy curve where a shot has no car mask
class Shot(Clip):
    def __init__(s, name, night=True): super().__init__(name, night); s.night = night
    def at(s, p, sharp=.6, dp=0.): x = s.big(p, dp); x = grade2(x, s.key, p, flat=FLAT.get(s.key, .5)) if s.night else np.clip(x, 0, 1); return clarity(sharpen(x, sharp), .14)
@functools.lru_cache(None)
def C(n, night=True): k = Shot(n, night); k.key = n; return k
@functools.lru_cache(None)
def ST(n, night=True): x = cv2.resize(cv2.imread(f"{A}stills/{n}.png").astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LANCZOS4); x = grade2(x, n, 0., flat=FLAT.get(n, .5)) if night else np.clip(x, 0, 1); return clarity(sharpen(x, .5), .14)
Yn, Xn = YY / H, XX / W
def noise(seed, cell): r = np.random.default_rng(seed); return cv2.resize(r.random((max(2, H // cell), max(2, W // cell))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
def blob(cx, cy, rx, ry, p=2.): return np.exp(-(np.abs((Xn - cx) / rx)**p + np.abs((Yn - cy) / ry)**p)).astype(np.float32)
def box(x0, y0, x1, y1, s=.012): return (smooth((Xn - x0) / s + .5) * smooth((x1 - Xn) / s + .5) * smooth((Yn - y0) / s + .5) * smooth((y1 - Yn) / s + .5)).astype(np.float32)
def haze(x, k, col=(.50, .47, .455), m=None): k = k if m is None else (k * m)[..., None]; return x * (1 - k) + np.array(col, np.float32) * k
def pick(d, f): return d.get(int(f), 0.)
def light(x, f, T):
    """Brightness of eight horizontal bands, keyed over frames: puts the light where the reference has it."""
    k = sorted(T); g = [np.interp(f, k, [T[q][b] for q in k]) for b in range(8)]; g = np.interp(np.arange(H) / H, (np.arange(8) + .5) / 8, g).astype(np.float32)[:, None, None]; hot = smooth((x.min(2, keepdims=True) - .70) / .20); return x * (g + np.maximum(1 - g, 0) * hot)      # lamps keep their full brightness
def place(name, s, at, to, sy=1., sx=1., rot=0., src=None, grow=0, blur=0., bang=90, fade_left=0.):
    """A cutout car, premultiplied, drawn at scale s with point `at` on screen point `to`."""
    a = mask(name, grow); 
    if fade_left: a = a * smooth(Xn / fade_left)
    m = cam(s, at, to, rot, sx, sy); p = warp((src if src is not None else ST(name)) * a[..., None], m, cv2.BORDER_CONSTANT); q = warp(a, m, cv2.BORDER_CONSTANT)
    if blur > 2: p, q = smear(p, bang, blur), smear(q, bang, blur)
    return p, q[..., None]
def _3(m): return np.vstack([m, [0, 0, 1]]).astype(np.float32)
def zoom_of(name, p): return float(np.interp(p, *zip(*ZOOMS[name]))) if name in ZOOMS else 1.
def seat(name, p, pc, c, grow=2, soft=2.5, x=None):
    """A clip frame, its car mask, and the camera that frames it as in the calm frame of the shot. pc: source frame shown there; the clip's own drift is taken out, so only the ride moves the picture."""
    z = zoom_of(name, p); m = mask(name, grow, soft); m = warp(m, M(z, .5, .45), cv2.BORDER_REPLICATE) if z != 1 else m; return C(name).at(p) if x is None else x, m, (_3(c) @ _3(M(zoom_of(name, pc) / z, .5, .45)))[:2]
def put(x, pq, k=1.): p, q = pq; return x * (1 - q * k) + p * k
@functools.lru_cache(None)
def _cracks(): l = cv2.resize(cv2.imread(f"{A}stills/N04.png").astype(np.float32).mean(2) / 255, (W, H), interpolation=cv2.INTER_LANCZOS4); return np.clip(l - cv2.GaussianBlur(l, (0, 0), 16) - .03, 0, 1)
@functools.lru_cache(None)
def crackle(flip, hz, zoom=1., lean=0., gain=1.5, dim=0., y0=.05):
    """The cracks of our empty lake, laid on the ice of another shot: turned about its horizon (hz), zoomed, leaning sideways as if seen from further left or right. Close to the lens they go wide and soft. dim: how much darker the ice between them gets. -> light, shade"""
    c = _cracks()[:, ::-1] if flip else _cracks(); m = np.float32([[zoom, lean, (1 - zoom) * W / 2 - lean * .509 * H], [0, zoom, (hz - .509 * zoom) * H]]); c = cv2.warpAffine(np.ascontiguousarray(c), m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); t = smooth((Yn - hz - .26) / .22); wide = cv2.GaussianBlur(cv2.dilate(c, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), (0, 0), 6)
    c = ((c * (1 - .7 * t) + wide * t * .85) * gain + cv2.GaussianBlur(c, (0, 0), 7) * gain * .55) * smooth((Yn - hz - y0) / .07); return np.clip(c, 0, 1)[..., None] * np.array([1.0, .85, .75], np.float32), (1 - dim * smooth((Yn - hz - .03) / .12))[..., None]
def settle(x, m, b, hz=.487):
    """Our picture as the calm frame shows it. Where the camera sees past the still, the mirrored sky and ice lose their detail, so no mirror line shows."""
    y = warp(x, b); X0, Y0 = b[0, 2] / W, b[1, 2] / H; X1, Y1 = X0 + b[0, 0], Y0 + b[1, 1]; low = smooth((Yn - hz) / .04); k = smooth((Yn - Y0) / .05) * smooth((Y1 - Yn) / .03) * (1 - low * (1 - smooth((Xn - X0) / .03) * smooth((X1 - Xn) / .03))); s = cv2.resize(cv2.GaussianBlur(cv2.resize(y, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 11), (W, H), interpolation=cv2.INTER_CUBIC); return lerp(s, y, k[..., None]), warp(m, b, cv2.BORDER_CONSTANT), M()[:2].astype(np.float32)
def cracks(seed, n, x0, y0, x1, y1, width=2.0):
    r = np.random.default_rng(seed); h, w = H // 2, W // 2; pts = np.c_[r.uniform(x0, x1, n) * w, r.uniform(y0, y1, n) * h]; from scipy.spatial import cKDTree
    yy, xx = np.mgrid[0:h, 0:w]; wob = 5 * (cv2.resize(r.random((60, 34)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - .5) * 4; d, _ = cKDTree(pts).query(np.c_[(xx + wob).ravel(), (yy - wob).ravel()], k=2); g = (d[:, 1] - d[:, 0]).reshape(h, w); return cv2.resize(np.exp(-(g / width)**1.4).astype(np.float32), (W, H))
CR = functools.lru_cache(None)(lambda: cracks(4, 90, .2, .47, .82, .68))
# ------------------------------------------------------------------ 485-506 daylight freezes over
@functools.lru_cache(None)
def day_parts():
    a, b = ST('N01', False), ST('N02'); m = np.maximum(mask('N01', 2), mask('N02', 2)); blue = car_curve(np.clip(a * np.array([.52, .40, .34], np.float32), 0, 1))
    u = np.clip((Xn - .22) / .58, 0, 1) * .70 + np.clip((.665 - Yn) / .17, 0, 1) * .34 + (noise(8, 60) - .5) * .13 + (noise(9, 9) - .5) * .12 + (noise(10, 3) - .5) * .10; return a, b, m[..., None], blue, u[..., None]
PUSH = ((485, .945), (486, .975), (487.5, .995), (489, 1.0), (493, 1.02), (497, 1.10), (501, 1.28), (504, 1.48), (506, 1.68), (507, 1.80), (509, 1.92), (512, 2.10)); PSY = ((485, 1.0), (500, 1.0), (504, 1.07), (507, 1.24), (512, 1.40))
def day_cam(g): return dict(z=K(g, *PUSH), at=(.5, .578), to=(K(g, (489, .5), (500, .49), (507, .475), (512, .47)), K(g, (489, .578), (505, .59), (512, .60))), sy=K(g, *PSY))
def s_day(f):
    a, b, m, blue, u = day_parts(); n = lerp(smooth((f - 493.6) / 6.2), smooth((f - 495.4) / 6.6), smooth((Yn - .47) / .06))[..., None]
    t = K(f, (496.4, -.12), (498, .16), (499.5, .46), (501.5, .86), (504, 1.30)); fr = smooth((t - u) / .24 + .5); env = a * (1 - n) + b * n; car = a * (1 - n) + blue * n; car = car * (1 - fr) + b * 1.06 * fr; car = scr(car, .42 * (4 * fr * (1 - fr))**1.5 * (.4 + 1.2 * noise(11, 4)[..., None]) * np.array([1, .95, .9], np.float32)); x = env * (1 - m) + car * m
    lit = K(f, (488, 0), (491, .8), (496, 1.0)); x = scr(x, lit * (.65 * (blob(.292, .589, .030, .011) + blob(.466, .588, .030, .011)) + .16 * (blob(.292, .589, .12, .035) + blob(.466, .588, .12, .035)))[..., None] * np.array([1, .97, .9], np.float32))
    if f >= 503.5: x = scr(x, (CR() * m[..., 0] * smooth((K(f, (503.5, 0), (508, 1.25)) - np.hypot((Xn - .52) / .34, (Yn - .56) / .12) * .8) / .25))[..., None] * np.array([1, .97, .93], np.float32) * .8)
    t = K(f, (485, 1), (491, 1), (496, .5), (501, 0)); sky, gr = 1 - smooth((Yn - .40) / .06), smooth((Yn - .52) / .10) * (1 - m[..., 0]); x = 1 - (1 - x) * (1 - (sky * t)[..., None] * np.array([.50, .28, .20], np.float32)); x = x * (1 - (gr * t)[..., None] * np.array([.20, .33, .38], np.float32))
    x = smear(move(x, lambda g: cam(**day_cam(g)), f), 90, pick({487: 14, 488: 11, 489: 6}, f)); k = pick({485: .5, 486: .26, 487: .13, 488: .05, 505: .02, 506: .035}, f); x = zblur(x, k, .5, .56) if k else x; k = pick({485: .86, 486: .52, 487: .27, 488: .10, 489: .03}, f)
    x = x * lerp(np.ones(3, np.float32), LAV, smooth((f - 496) / 6))
    if not k: return x
    t = smooth((Yn - .42) / .16)[..., None]; return wash(x, k, (1., .97, .86), .34) * (1 - t) + wash(np.clip(x, 0, 1)**(1 + .45 * k), k * .75, (1., .97, .90), .34) * t      # sky burns out, car and cobbles keep their detail
# ------------------------------------------------------------------ 507-517 the frozen car bursts
@functools.lru_cache(None)
def burst_parts():
    """The frozen car as plates, and the same promenade with no car (from the end of our burst clip)."""
    b = ST('N02'); m = mask('N02', 5); e = C('N02').at(140); mm = cv2.GaussianBlur(mask('N02', 34), (0, 0), 14)[..., None]; ring = (cv2.GaussianBlur(mask('N02', 34), (0, 0), 60) > .08) & (mm[..., 0] < .04) & (Yn > .5); ms = [(q[ring].mean(0), q[ring].std(0) + .01) for q in (b, e)]; e = np.clip((e - ms[1][0]) * np.clip(ms[0][1] / ms[1][1], .5, 1.) + ms[0][0], 0, 1); bg = b * (1 - mm) + e * mm      # the quay behind the car, in the light of the still
    return Shatter(np.clip(b * 1.04, 0, 1), m, (.53, .555), n=88, seed=6, near=2.9, f0=506.3, v=.045, acc=.031, spin=2.2, gap=1.2, gain=1.0, tilt=.04, up=.003, bright=.60, fine=.034, jit=.0022, grow=1.40, even=.07), bg
SH1 = functools.lru_cache(None)(lambda: Ice(380, 5, (.5, .49), 505.2, .60, 1.05, (1.5, 5.0), .118, .010)); SH1b = functools.lru_cache(None)(lambda: Ice(150, 61, (.5, .49), 505.0, .54, 1.0, (1.5, 4.4), .170, .010)); SH1c = functools.lru_cache(None)(lambda: Ice(12, 19, (.53, .50), 508.0, .42, 1.0, (1.1, 1.9), .20, .004, focus=3.6))
def flying(x, f, k=1.):
    """Loose chunks: small far ones, middle ones, a few big ones near the lens. Grey-blue glass with hard glints, short smears."""
    x = SH1().add(x, f, k * .90, gain=.98, sh=.30, hot=.25); x = SH1b().add(x, f, k * .86, gain=.90, sh=.34, hot=.30); return SH1c().add(x, f, k * .62, gain=.86, sh=.42, hot=.15)
def lake(f): return C('N04').at(K(f, (511, 1), (517, 5), (523, 30), (560, 36)))
LAV = np.array([1.015, .974, 1.0], np.float32)
def s_burst(f): return burst_(f) * LAV
def burst_(f):
    sh, bg = burst_parts(); x = move(bg, lambda g: cam(**day_cam(g)), f)
    if f < 513: x = sh.draw(x, f, day_cam, shutter=.30)
    x = zblur(x, pick({508: .006, 509: .008, 510: .012, 511: .020, 512: .035, 513: .10, 514: .12, 515: .12}, f), .5, .52)
    if f >= 512: k = pick({512: .16, 513: .50, 514: .66, 515: .80, 516: .92, 517: 1.}, f); x = lerp(x, zblur(lake(f), .03), k)
    if f >= 511: x = haze(x, pick({511: .10, 512: .34, 513: .82, 514: .82, 515: .78, 516: .70, 517: .60}, f), (.625, .592, .582), m=1 - .42 * smooth((Yn - .52) / .30))
    if 513 <= f <= 515: x = sh.draw(x, f, day_cam, shutter=.30, amt=pick({513: .62, 514: .40, 515: .20}, f))
    return flying(x, f, smooth((f - 510.6) / 2.4)) if f > 510 else x
# ------------------------------------------------------------------ 518-563 the lake, the geyser, the ice car
@functools.lru_cache(None)
def plume():
    """The blast on its own: difference between the same lake with and without it."""
    r = lambda n: cv2.resize(cv2.imread(f"{A}stills/{n}.png").astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LANCZOS4); al = np.array([[1.0009, .0002, -.58], [-.0007, 1.0032, -2.98]], np.float32); inv = cv2.invertAffineTransform(al); fit = lambda z: cv2.warpAffine(z, inv, (W, H), borderMode=cv2.BORDER_REPLICATE); d = np.clip((fit(r('N04B')) - r('N04')).mean(2), 0, 1); reg = np.where(Yn < .535, smooth((.50 - np.abs(Xn - .5) * (1 + 1.9 * smooth((.34 - Yn) / .3))) / .10), smooth((.46 - np.abs(Xn - .5)) / .12) * smooth((.86 - Yn) / .1)); a = smooth((cv2.GaussianBlur(d, (0, 0), 1.0) - .03) / .20) * reg; g = fit(ST('N04B')); hot = np.clip(car_curve(grade(fit(r('N04B')), sat=.55)) * np.array([1.02, 1.0, 1.0], np.float32) * 1.12, 0, 1); lo = np.where(Yn < .532, 1., .55); a = a * lo; return lerp(g, hot, .62) * a[..., None], a
HZ = (.5, .5315); GH = ((523.5, .0), (524, .085), (525, .30), (526, .45), (527, .57), (528, .67), (529, .755), (530, .83), (531, .89), (532, .94), (534, 1.0)); GW = ((523.5, .36), (524, .44), (525, .52), (526, .61), (527, .69), (528, .765), (529, .82), (530, .87), (532, .945), (534, 1.0))
def geyser(f):
    if f < 523.6: return lake(f)
    if f < 534: P, a = plume(); fn = lambda g: cam(1., HZ, HZ, sx=max(.05, K(g, *GW)), sy=max(.004, K(g, *GH))); x = lake(f); p = move(P, fn, f, .9, border=cv2.BORDER_CONSTANT); q = move(a, fn, f, .9, border=cv2.BORDER_CONSTANT)[..., None]; return x * (1 - q) + p
    P, al = plume(); a = C('N04B').at(K(f, (534, 0), (540, 11), (546, 15))); a = lerp(a, P / np.maximum(al[..., None], .05), al[..., None] * .75 * clamp((543 - f) / 4))
    if f < 540.5: return a
    return lerp(a, C('N04B').at(K(f, (541, 60), (546, 76), (552, 102), (559, 136))), smooth((f - 540) / 5.5))
def icecar(f, s, to, blur=0.): return place('N05', s, (.5, .36), to, src=C('N05').at(K(f, (541, 0), (560, 13))), blur=blur)
def s_lake(f):
    b = geyser(f); x = b
    if f >= 541:
        s = K(f, (541, .60), (544, .66), (548, .72), (556, .77), (559, .82)); cy = K(f, (541, .40), (544, .372), (548, .345), (556, .325), (559, .33)); pq = icecar(f, s, (.5, cy)); k = K(f, (540.5, 0), (542, .30), (544, .66), (547, 1.0)); lum = np.clip((b.mean(2, keepdims=True) - .40) / .40, 0, 1); veil = lum * K(f, (541, .85), (546, .45), (552, .16), (557, .03)) * smooth((Yn - cy + .02) / .10)[..., None]
        glow = np.clip(pq[0] * 1.30 + pq[1] * .10, 0, 1); x = lerp(x, scr(x * (1 - .60 * pq[1]), glow), k); x = x * (1 - veil) + b * veil
    x = haze(x, K(f, (517, .56), (518, .47), (520, .36), (523, .19), (527, .06), (531, .0)), (.625, .592, .582), m=1 - .62 * smooth((Yn - .5) / .3)); z0 = lambda g: K(g, (517, 1.10), (520, 1.03), (524, 1.0), (540, 1.05), (556, 1.10), (559, 1.14))
    x = move(x, lambda g: cam(z0(g), (.5, .52), (.5, K(g, (517, .55), (540, .55), (559, .565)))), f) * K(f, (552, 1.), (559, .86)); return flying(x, f, clamp((524 - f) / 6)) if f < 524 else x
N12C = lambda f: C('N12').at(K(f, (558, 2), (568, 6), (648, 0), (667, 16), (730, 20), (756, 40), (853, 40), (867, 52)))
def front(f, fn): return move(N12C(f), fn, f)
HOME = (.5, .475)                                                     # the front view sits a touch lower, as in the reference
@functools.lru_cache(None)
def shell():
    c = cam(1.03, (.5, .36), HOME); return Shatter(np.clip(warp(ST('N05'), c, cv2.BORDER_CONSTANT) * 1.12, 0, 1), warp(mask('N05', 3), c, cv2.BORDER_CONSTANT), (.5, .47), n=210, seed=9, near=.35, f0=560.1, v=.11, acc=.28, spin=9, gap=1.2, gain=1.1, tilt=.16, up=.028, bright=.70)
def s_drop(f):
    N = lambda g: cam(.97 * K(g, (560, .93), (561, .975), (563, 1.0), (564, 1.03)), (.5, .44), HOME); x = front(f, N)
    if f == 560: y = smear(s_lake(559), 90, 90); x = lerp(y, smear(x, 90, 40), smooth((Yn - .50) / .12)[..., None] * .85 + .10); pq = icecar(f, .97, (.5, .44), 62); x = x * (1 - .80 * pq[1]) + np.clip(pq[0] * 1.25 + pq[1] * .10, 0, 1) * .92; return zblur(np.clip(x, 0, 1), .03, .5, .5)
    if f < 563: x = haze(x, pick({561: .80, 562: .20}, f), (.74, .67, .62), np.clip(blob(.14, .47, .20, .12) + blob(.86, .47, .20, .12) + .55 * blob(.5, .45, .30, .13), 0, 1) * (.35 + .65 * np.clip(billow() * .9 + .5, 0, 1)))      # the shell goes to powder first
    x = shell().draw(x, f, None, shutter=.17) * LAV; return SH2().add(x, f, pick({561: 1., 562: .9, 563: .45}, f), gain=1.06)
SH2 = functools.lru_cache(None)(lambda: Ice(130, 21, (.5, .46), 559.9, 1.2, 1.0, (1.6, 4.4), .075, .05))
# ------------------------------------------------------------------ 564-587 front close
def s_n06(f):
    p = lambda g: K(g, (564, 4), (580, 28), (587, 36)); x, m, b = seat('N06', p(f), p(575), cam(1.18, (.5, .43), (.5, .42)))
    if f >= 584: x = lerp(x, undrop(x), min(1, (f - 583) / 2))
    x = ice_tone(x, (smooth((Yn - .60) / .05) * (1 - m))[..., None]); x = streak(x, .16, .45, .22, 2.2, .5); x = streak(x, .84, .45, .22, 2.2, .5); k = pick({564: .85, 565: .7, 566: .45, 567: .2}, f); u = lerp(x, cv2.GaussianBlur(x, (0, 0), 60), ((1 - smooth((Yn - .33) / .1)) * (1 - m) * min(1, k * 1.6))[..., None]) if k else x; e = None if not k else (scr(torn(u, m, b, .22 * k)[0] * (1 - .42 * min(1, k * 1.5) * (1 - smooth((Yn - .30) / .10)))[..., None], (blob(.5, .50, .75, .085, 2.6) * min(1, 1.2 * k) * (.66 + .34 * billow()))[..., None] * np.array([.78, .71, .65], np.float32)), b); x = smear(ride(x, 564, f, b, m, bg=e), -52, pick({564: 84, 565: 62, 566: 20}, f)); x = haze(x, pick({566: .20, 567: .28, 568: .17, 569: .08}, f), (.60, .54, .50), blob(.5, .62, .5, .12))
    return x
# ------------------------------------------------------------------ 588-607 rear, into the plate and back
def undrop(x, k=9): return cv2.medianBlur((np.clip(x, 0, 1) * 255).astype(np.uint8), k).astype(np.float32) / 255      # water drops would turn into hard streaks in a fast zoom
@functools.lru_cache(None)
def boot():
    a = (np.clip(ST('N13'), 0, 1) * 255).astype(np.uint8); m = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in ((.474, .413, .528, .442), (.600, .412, .660, .449), (.36, .452, .66, .463)): m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 255
    a = cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA).astype(np.float32) / 255; keep = box(.40, .495, .60, .55, .01)[..., None]; return undrop(a, 7) * (1 - keep) * .70 + a * keep * .92
def s_plate(f):
    w = lambda g: K(g, (588, .40), (589, .53), (590, .64), (591, .76), (592, .86), (594, 1.0), (597, 1.07), (600, 1.0), (601, .94), (602, .85), (603, .75), (604, .63), (605, .50), (606, .36), (607, .235), (607.5, .17)); cy = lambda g: K(g, (588, .46), (592, .445), (597, .43), (602, .44), (607, .46)); dx = lambda g: 0.
    a = move(boot(), lambda g: cam(w(g) / .18, (.50, .525), (.5 + dx(g), cy(g))), f, .7); k = smooth((w(f) - .50) / .16); x = a
    if k > 0: b = C('N07').at(K(f, (588, 0), (607, 16))); fn = lambda g: cam(w(g) / .925, (.50, .53), (.5 + dx(g), cy(g))); e = move(box(.012, .02, .988, .98, .03), fn, f, 1.0, border=cv2.BORDER_CONSTANT)[..., None]; y = move(b if 591.5 < f < 603.5 else undrop(b, 7), fn, f, .7); x = a * (1 - k * e) + y * k * e
    x = zblur(x, pick({588: .05, 589: .03, 590: .02, 605: .02, 606: .05, 607: .06}, f), .5, .46); return smear(x, 0, pick({606: 10, 607: 34}, f))
# ------------------------------------------------------------------ 608-636 badge, wheel, exhaust
def s_badge(f): x, m, b = seat('N08', K(f, (608, 0), (616, 14)), 0, cam(1.04, (.5, .5), (.493, .5))); return smear(ride(x, 608, f, b, m, cut=True, open_right=True), 0, pick({608: 80, 609: 34, 610: 8}, f))
def s_wheel(f): x, m, b = seat('N09', K(f, (617, 0), (626, 17)), 0, cam(1.05, (.5, .5), (.49, .5))); return smear(ride(x, 617, f, b, m, cut=True, hz=.56, ice=crackle(0, .53, 1.35, .35, 1.2, .48)), 0, pick({617: 110, 618: 44, 619: 10}, f))
@functools.lru_cache(None)
def billow():
    """Torn cloud, mean 0, about -1..1: gives the mist something to show when the camera shoots past it."""
    t = _fog(); q = lambda a, b, dx, dy: cv2.remap(t, ((Xn * a + dx) % 1 * 511).astype(np.float32), ((Yn * b + dy) % 1 * 511).astype(np.float32), cv2.INTER_LINEAR); v = .62 * q(.9, 2.2, .1, .3) + .38 * q(2.1, 4.6, .5, .1); v = cv2.warpAffine(v, np.float32([[1, .25, -.12 * W], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT_101); return np.clip((v - v.mean()) / (1.9 * v.std()), -1, 1)
def torn(x, m, b, k, hz=.47):
    """Scenery without its car, with cloud torn into the mist above the horizon (k 0..1)."""
    e = empty(x, m, hz, detail=.25); return e if k <= 0 else np.clip(e * (1 + k * billow() * (1 - smooth((Yn - hz + .02) / .06)))[..., None], 0, 1), b
def calmed(eb, k):
    """The brightest mist held back (k 0..1): when it climbs above the roof it must not turn into a white patch."""
    e, b = eb; return (e if k <= 0 else e * (1 - (k * (1 - smooth((Yn - .51) / .05)) * smooth((cv2.GaussianBlur(e.max(2), (0, 0), 9) - .42) / .45))[..., None] * np.array([.97, 1., 1.03], np.float32))), b
def lamps_down(x, y0): return smooth((x[..., 2] - np.maximum(x[..., 0], x[..., 1])) / (.22 * x[..., 2] + .03) - .3) * smooth((Yn - y0) / .02)      # red light on the ice: it hangs under the lamps, not on the ice
def s_rear(f):
    if f > 628: b = lerp(C('N10').at(8), C('N10').at(K(f, (627, 20), (636, 44))), .36); x, m, c = seat('N10', 0, 0, cam(1.065, (.40, .47), (.40, .47)), x=b); return ride(x, 627, f, c, np.maximum(m, lamps_down(x, .60)), cut=True, hz=.56, ice=crackle(1, .53, 1.35, -.25, 1.5, .40))
    x, m, c = seat('N13', 0, 0, cam(1.78, (.5, .60), (.80, .635)), x=ST('N13')); return ride(x, 627, f, c, np.maximum(m, lamps_down(x, .60)), hz=.56)      # further back the whole tail is in the picture
# ------------------------------------------------------------------ 637-647 taillight macro, the car drops in
def s_tail(f):
    x, _, b = seat('N11', K(f, (637, 0), (647, 13)), 0, cam(1.14, (.5, .5), (.5, .5))); x = ride(x, 637, f, b, car_mask('N11'), cut=True, hz=.25, least=.87)
    if f < 639: return x
    s = K(f, (639, .32), (641, .385), (644, .39), (645, .44), (646, .46), (647, .54)); sy = K(f, (639, 2.6), (640, 2.1), (641, 1.70), (644, 1.70), (647, 1.95)); cy = K(f, (639, .10), (640, .43), (641, .475), (644, .475), (647, .47)); cx = K(f, (639, .60), (640, .50), (641, .46), (644, .46), (647, .52)); bl = pick({639: 420, 640: 150, 641: 26, 645: 18, 646: 22, 647: 40}, f); sh = warp(mask('N12', 14, 26), cam(s, (.5, .44), (cx + .012, cy + .012), sy=sy), cv2.BORDER_CONSTANT)[..., None]; x = x * (1 - .55 * sh * clamp((f - 639.5)))
    return put(x, place('N12', s, (.5, .44), (cx, cy), sy=sy, blur=bl), .8 if f == 639 else 1.)
# ------------------------------------------------------------------ 648-667 front hero, one
def stretch(g, *k): return K(g, *k)
def s_front1(f):
    x, m, b = settle(*seat('N12', *(K(g, (648, 0), (667, 16)) for g in (f, 658)), cam(.957, (.5, .585), (.5, .615))), .52); return smear(ride(x, 648, f, b, m, ice=crackle(1, .52, 1., 0., 1.7, .05), bg=calmed(torn(x, m, b, K(f, (648, .75), (650, .5), (653, .34), (664, .34), (667, .25))), K(f, (663, 0), (666, .30), (667, .36)))), -56 if f < 650 else 90, pick({648: 90, 649: 44, 650: 12}, f))
# ------------------------------------------------------------------ 668-693 rear hold, then down the exhaust
@functools.lru_cache(None)
def ferns(seed=2):
    """Frost feathers: branching ice crystals growing in from the edges."""
    r = np.random.default_rng(seed); L = np.zeros((H, W), np.float32)
    def grow(x, y, a, l, w, d):
        n = int(l / 9)
        for i in range(n):
            x2, y2 = x + 9 * np.cos(a), y + 9 * np.sin(a); cv2.line(L, (int(x * 8), int(y * 8)), (int(x2 * 8), int(y2 * 8)), float(.35 + .65 * r.random()), max(1, int(w * (1 - i / n) + .6)), cv2.LINE_AA, 3); x, y = x2, y2; a += r.normal(0, .02)
            if d and i % 2 == 0 and i > 1:
                for s in (-1, 1): grow(x, y, a + s * (.95 + r.normal(0, .06)), l * .42 * (1 - i / n) * (.7 + .5 * r.random()), w * .5, d - 1)
    for i in range(15): t = i / 14; grow(W * (.02 + .96 * t), -20, np.pi / 2 + (t - .5) * .7 + r.normal(0, .12), r.uniform(420, 760), 6, 2)
    for i in range(7): grow(W + 20, H * (.05 + .10 * i), np.pi + r.normal(0, .25), r.uniform(260, 480), 5, 2)
    return cv2.GaussianBlur(L, (0, 0), .9) * .9 + cv2.GaussianBlur(L, (0, 0), 7) * .55
def polar(f, col, r0, soft, seed=3, tw=0.):
    r = np.random.default_rng(seed); X, Y = (Xn - .5) * W, (Yn - .5) * H; R = np.hypot(X, Y) / W; T = (np.arctan2(Y, X) / (2 * np.pi) + .5 + tw * R) % 1; tex = cv2.GaussianBlur(np.tile(r.random((64, 720)).astype(np.float32), (1, 3)), (0, 0), 1.6)[:, 720:1440]; tex = (tex - tex.min()) / np.ptp(tex); return R, T, cv2.remap(tex, (T * 719).astype(np.float32), np.clip(R * 40, 0, 63).astype(np.float32), cv2.INTER_LINEAR)
def s_rear2(f):
    if f >= 693:
        R, T, t = polar(f, None, 0, 0); ring = smooth((R - .25 - .05 * t) / .12) * (1 - smooth((R - .50 - .10 * t) / .17)); x = (ring * (.30 + .74 * t))[..., None] * np.array([.90, .78, .70], np.float32) + .03; return steel(zblur(np.clip(x, 0, 1), .16), .65, False)
    p = lambda g: K(g, (668, 1), (690, 28)); x, m, b = seat('N13', p(f), p(678), cam(.90, (.5, .47), (.5, .485)))
    if f < 690: x, m, b = settle(x, m, b, .50); return ride(x, 668, f, b, m, bg=torn(x, m, b, .30), ice=crackle(0, .50, 1.18, -.30, 1.6, .45))
    if f == 690: return smear(.78 * move(x, lambda g: cam(K(g, (689.5, 1.02), (690, 1.26), (690.5, 1.55)), (.303, .572), (K(g, (689.5, .33), (690, .39), (690.5, .44)), .56)), f, .8), 90, 10)
    e = ST('N10'); z = {691: 2.5, 692: 5.4}[int(f)]; at, to = ((.497, .567), (.44, .56)) if f == 691 else ((.535, .567), (.42, .53)); x = move(e, lambda g: cam(z * (1.22 if f == 692 else 1.5) ** (g - f), at, to), f, .8); x = sharpen(clarity(x, .4), .8, 3); fe = warp(ferns(), cam(1.0 if f == 691 else 1.25, (.5, .2), (.5, .16)))[..., None]
    if f == 691: fe = fe * smooth((.62 - Yn) / .25)[..., None] * smooth((Xn - .02) / .1)[..., None] * .85; x = scr(x * 1.1, fe * np.array([.95, .86, .78], np.float32)); return zblur(x * .70, .05, .44, .56)
    d = np.hypot((Xn - .42), (Yn - .53) * H / W); rim = np.exp(-((d - .185) / .020)**2); hole = 1 - smooth((d - .165) / .02); R2 = np.exp(-((np.hypot((Xn - .02), (Yn - .53) * H / W) - .185) / .020)**2); t = noise(31, 7); x = x * 1.3 + .05; x = scr(x, fe * (1 - hole[..., None]) * smooth((.72 - Yn) / .3)[..., None] * np.array([.95, .86, .78], np.float32)); x = scr(x, ((rim + R2) * (.35 + .75 * t))[..., None] * np.array([.92, .84, .78], np.float32)); return zblur(x * (1 - .5 * hole[..., None]) * .70, .02, .42, .53)
# ------------------------------------------------------------------ 694-726 inside the engine
def tunnel(f, R0, eng, ez, bright=1.):
    R, T, t = polar(f, None, 0, 0, 6, .15); t = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 34); t = np.clip((t - t.mean()) / (2.2 * t.std()), -1, 1); a = np.arctan2(Yn - .5, (Xn - .5) * W / H); g = np.exp(-(np.maximum(R - R0, 0) / (.13 + R0 * .85))**2) * (R > R0 * .9); lum = np.clip(g * (.50 + .19 * np.cos(2 * a) + .18 * t + .022 * np.sin(R * 62)), 0, 1); lum = lum + .5 * np.exp(-((Xn - .5) / .035)**2) * (Yn > .5) * np.exp(-((Yn - .5) / .32)**2); x = np.dstack([lum**2.2 * .32, lum**1.45 * .55, lum**1.05 * 1.0]) * bright
    m = (1 - smooth((R - R0) / .03 + .5))[..., None]; e = warp(eng, cam(ez, (.5, .47), (.5, .5)), cv2.BORDER_REPLICATE); rim = np.exp(-((R - R0) / .016)**2)[..., None] * np.array([.30, .55, .95], np.float32) * .34; return np.clip(scr(x * (1 - m) + e * m, rim), 0, 1)
def eng(f): p = K(f, (694, 14), (697, 24), (700, 33), (704, 40), (706, 42), (715, 47)) if f < 716 else K(f, (716, 123.5), (717, 126), (718, 128), (719, 130), (720, 133), (721, 136), (722, 139), (723, 142), (727, 144)); return np.clip(C('N15', night=False).at(p, dp=2. if f < 700 else 1.5 if f < 716 else 2.) * (1.12 if f < 716 else 1.0), 0, 1)
ENG = ([0, 6, 12, 27, 41, 88, 136, 171, 192, 230, 255], [0, 6, 9, 20, 46, 124, 168, 198, 208, 233, 255]), ([0, 14, 26, 58, 74, 112, 144, 172, 205, 230, 255], [0, 5, 10, 46, 61, 114, 157, 184, 213, 231, 255]), ([0, 28, 54, 89, 130, 145, 200, 219, 243, 255], [0, 9, 23, 62, 118, 142, 209, 236, 252, 255])      # measured B, G, R curves
def metal(x): x = np.clip(x, 0, 1); return np.dstack([np.interp(x[..., c], np.float32(a) / 255, np.float32(b) / 255).astype(np.float32) for c, (a, b) in enumerate(ENG)])
FL = np.float32([0, 16, 48, 80, 112, 144, 176, 208, 240, 255]) / 255      # flame: brightness, then the colour that goes with it
FC = {716: ((8, 7, 17), (35, 37, 64), (63, 68, 104), (91, 100, 142), (120, 132, 179), (148, 164, 212), (180, 202, 239), (228, 243, 251)), 718: ((6, 8, 28), (22, 35, 80), (45, 65, 125), (70, 97, 165), (98, 131, 200), (130, 170, 231), (168, 210, 246), (220, 244, 252)), 721: ((5, 8, 31), (19, 35, 86), (40, 64, 133), (61, 97, 177), (88, 131, 211), (123, 171, 236), (164, 210, 247), (216, 242, 251)), 723: ((10, 11, 24), (38, 39, 66), (63, 66, 108), (89, 97, 152), (115, 126, 187), (138, 155, 215), (173, 199, 243), (201, 234, 252)), 724: ((6, 7, 18), (32, 38, 73), (51, 66, 119), (73, 96, 163), (98, 130, 202), (128, 166, 232), (159, 201, 247), (221, 245, 251)), 725: ((5, 12, 42), (15, 34, 88), (30, 63, 141), (53, 95, 183), (84, 129, 212), (120, 169, 236), (159, 208, 246), (231, 247, 252))}
FT = {716: ((5, 19, 51, 106, 171, 214), (1, 10, 40, 107, 185, 244)), 717: ((11, 36, 72, 130, 185, 223), (2, 14, 49, 129, 205, 249)), 718: ((16, 47, 95, 156, 209, 243), (5, 23, 72, 172, 220, 250)), 719: ((23, 68, 123, 186, 221, 246), (8, 34, 107, 204, 230, 248)), 720: ((29, 77, 138, 199, 228, 243), (7, 41, 132, 209, 224, 246)), 721: ((20, 76, 146, 200, 223, 239), (8, 57, 142, 200, 216, 243)), 722: ((30, 87, 154, 187, 206, 220), (17, 72, 131, 169, 187, 209)), 723: ((33, 90, 141, 169, 188, 208), (9, 47, 93, 132, 156, 178)), 724: ((10, 58, 118, 158, 186, 211), (1, 14, 56, 124, 178, 213)), 725: ((14, 38, 89, 131, 157, 211), (13, 26, 50, 88, 138, 216))}
def fire(x, f, k=.78):
    """Flame grade: brightness curve per frame, then colour by brightness (orange to cream; mauve while the haze passes)."""
    if f < 716: return x
    x = np.clip(x, 0, 1); a, b = FT[int(f)]; l = x.mean(2); m = np.interp(l, np.float32([0, *a, 255]) / 255, np.float32([0, *b, 255]) / 255).astype(np.float32); q = sorted(FC); c = [np.float32([np.interp(f, q, [FC[z][r][ch] for z in q]) for r in range(8)]) / 255 for ch in range(3)]; g = np.dstack([np.interp(m, FL, [0, *c[ch], 1]).astype(np.float32) for ch in range(3)]); g = np.clip(m[..., None] + (g - m[..., None]) * 1.22, 0, 1); return np.clip(lerp(x * (m / np.maximum(l, .004))[..., None], g, k), 0, 1)
def s_engine(f):
    if f <= 696: R0, ez = {694: (.095, .22), 695: (.215, .42), 696: (.43, .74)}[int(f)]; return zblur(tunnel(f, R0, eng(f), ez, {694: 1.15, 695: .9, 696: 1.}[int(f)]), {694: .14, 695: .08, 696: .05}[int(f)])
    if f == 725: return np.clip(fire(zblur(tunnel(f, .34, np.clip(eng(f) * 1.1, 0, 1), .95, 1.7), .05), f) * 1.32, 0, 1)
    if f == 726: x = tunnel(f, .25, eng(f), .55, .35); d = box(.24, .40, .76, .60, .06)[..., None]; return np.clip(zblur(x * d * 1.0 + .010, .04), 0, 1)
    x = eng(f); fn = lambda g: cam(K(g, (696.5, .79), (697, .83), (698, .935), (699, 1.0), (700, 1.06), (701, 1.115), (702, 1.155), (704, 1.23), (706, 1.28), (707, 1.28), (709, 1.32), (711, 1.345), (715, 1.36), (721, 1.33), (722, 1.29), (723, 1.23), (724, .98), (724.5, .80)), (.5, .44), (.5, .46)); x = move(x, fn, f, .8 if f < 723 else .25); x = zblur(x, pick({697: .045, 698: .035, 699: .022, 700: .012, 723: .03, 724: .02}, f), .5, .46)
    if f >= 716: k = pick({716: .30, 717: .36, 718: .48, 719: .70, 720: .80, 721: .85, 722: .62, 723: .40, 724: .35}, f); g = blob(.5, .47, .46, .16) * .8 + (blob(.2, .30, .22, .07) + blob(.8, .30, .22, .07)) * .7; x = scr(x, (g * k)[..., None] * np.array([.42, .72, 1.0], np.float32)); x = bloom(x, .7, .45)
    if f in (722, 723): x = haze(x, .30 if f == 722 else .46, (.42, .50, .72), blob(.5, .45, .7, .42))
    return fire(metal(x), f)
# ------------------------------------------------------------------ 727-756 back out through the grille, front hero two, ice shell
def hero2(f, shutter=.55): p = lambda g: K(g, (730, 20), (756, 40)); x, m, b = settle(*seat('N12', p(f), p(739), cam(.955, (.5, .44), (.5, .475))), .52); return smear(ride(x, 730, f, b, m, shutter, bg=torn(x, m, b, .34), ice=crackle(1, .52, 1., 0., 1.5, .22)), 90, pick({730: 24, 731: 14, 732: 6}, f))
def s_out(f):
    if f <= 729:
        glow = pick({727: 1.0, 728: .80, 729: .34}, f); x = C('N06').at(6); fire = np.clip(C('N15', night=False).at(136).mean(2) * 1.25, 0, 1); fire = warp(cv2.GaussianBlur(fire, (0, 0), 9), cam(.50, (.5, .30), (.5, .455))); fire = fire * (.55 + .9 * noise(27, 26)); m = (box(.292, .440, .708, .474, .012) + box(.31, .528, .69, .585, .014) * .50) * (1 - .92 * box(.468, .443, .540, .478, .008)) * (1 - box(.375, .515, .625, .562, .006))
        mesh = np.clip(.62 + .55 * np.sin(Xn * 2 * np.pi * 62) * np.sin(Yn * 2 * np.pi * 150), 0, 1); core = np.clip(fire * m * mesh * glow, 0, 1); amb = core[..., None] * np.array([.06, .40, 1.0], np.float32) * 1.25 + (np.clip(core - .55, 0, 1) * 1.6)[..., None] * np.array([.30, .62, .4], np.float32); halo = cv2.GaussianBlur(core, (0, 0), 26)[..., None] * np.array([.03, .24, .70], np.float32) * .55; x = x * (.55 if f == 727 else .9); x = scr(scr(x, np.clip(amb, 0, 1)), halo)
        fn = lambda g: cam(K(g, (726.5, 1.50), (727.5, 1.42), (728, 1.20), (729, 1.03), (730, .92)), (.5, .46), (.5, K(g, (727, .455), (728, .49), (729, .47)))); x = move(x, fn, f, .35 if f == 727 else 1.)
    else: x = hero2(f)
    x = smear(x, -56, pick({728: 34, 729: 26}, f)); x = zblur(x, pick({728: .06, 729: .04}, f), .5, .47)
    if f in (728, 729, 730, 731): x = haze(x, pick({728: .14, 729: .58, 730: .66, 731: .20}, f), (.68, .61, .56), blob(.5, .565, .52, .15))
    return x
PB1 = functools.lru_cache(None)(lambda: Ice(300, 35, (.5, .47), 747.2, .80, 1.25, (2.0, 5.2), .27, .0, kind="pebble", core=.004)); PB2 = functools.lru_cache(None)(lambda: Ice(46, 38, (.5, .50), 747.4, .72, 1.15, (1.75, 2.9), .30, .0, kind="pebble", core=.05)); PB3 = functools.lru_cache(None)(lambda: Ice(520, 41, (.5, .46), 747.0, .9, 1.3, (2.6, 6.0), .055, .0, kind="pebble", core=.004))
@functools.lru_cache(None)
def front_detail():
    """The number plate and the badge cut from the plate close-up, and the matrices that seat them on the front picture: they stay sharp when the lens is right on the grille."""
    s = ST('N07'); dx, dy = np.abs(Xn - .50275) - .46275 + .022, (np.abs(Yn - .528) - .0985) * H / W + .022; q = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - .022; a = smooth(.5 - q / .004)
    k = cv2.GaussianBlur(s, (0, 0), 1.0); b = smooth((k[..., 2] / (k[..., 0] + .03) - .62) / .30) * box(.392, .196, .612, .292, .006); f = lambda x0, y0, x1, y1, u0, v0, u1, v1: np.array([[(u1 - u0) / (x1 - x0), 0, (u0 - x0 * (u1 - u0) / (x1 - x0)) * W], [0, (v1 - v0) / (y1 - y0), (v0 - y0 * (v1 - v0) / (y1 - y0)) * H], [0, 0, 1]], np.float32)
    P = lambda a: np.dstack([s * a[..., None], a]).astype(np.float32); return (P(a), f(.040, .4295, .9655, .6265, .3724, .5153, .6284, .5665)), (P(b), f(.400, .202, .605, .2865, .4776, .4498, .5304, .473))
@functools.lru_cache(None)
def streaks():
    """Soft frost brushed outwards from the middle of the picture, mean 0, about -1..1."""
    X, Y = (Xn - .5) * W, (Yn - .46) * H; t = cv2.GaussianBlur(np.random.default_rng(21).random((26, 420)).astype(np.float32), (0, 0), 1.3); r = np.log(np.hypot(X, Y) + 60); r = (r - r.min()) / (r.max() - r.min()); v = cv2.remap(t, ((np.arctan2(Y, X) / (2 * np.pi) + .5) * 419).astype(np.float32), (r * 25).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); return np.clip((v - v.mean()) / (2 * v.std()), -1, 1)
@functools.lru_cache(None)
def rays(seed=9, n=17):
    """Fine pale scratches running out from the middle: 0..1."""
    r = np.random.default_rng(seed); im = np.zeros((H, W), np.uint8)
    for k in range(n):
        p = np.array([.5 * W, .43 * H]); a = 2 * np.pi * (k + r.uniform(-.34, .34)) / n; w = r.uniform(5, 11); m = r.integers(9, 22)
        for q in range(m): t = p + 44 * np.array([np.cos(a), np.sin(a)]); cv2.line(im, tuple(int(v * 8) for v in p), tuple(int(v * 8) for v in t), 255, max(2, int(w * (1 - .75 * q / m))), cv2.LINE_AA, 3); p = t; a += r.normal(0, .06)
    return cv2.GaussianBlur(im.astype(np.float32) / 255, (0, 0), 3)
@functools.lru_cache(None)
def plates(seed=4):
    """The ice skin splitting into long plates around the middle: (gap 0..1, per-plate tone, lit edge)."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); h, w = H // 2, W // 2; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); wob = lambda k, a: cv2.resize(r.normal(0, 1, (k, k * 9 // 16)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a
    X, Y = xx - .5 * w + wob(28, 5), (yy - .43 * h) * .86 + wob(28, 5); R = np.hypot(X, Y); th, v = np.arctan2(Y, X), np.log(R / 22 + 1) * .55; P = []
    for q, m in ((.85, 10), (1.52, 15)): P += [((k + r.uniform(-.36, .36)) * 2 * np.pi / m - np.pi, q + r.uniform(-.20, .20)) for k in range(m)]
    P = np.array(P); n = len(P); d, i = cKDTree(np.r_[P, P + [2 * np.pi, 0], P - [2 * np.pi, 0]]).query(np.c_[th.ravel(), v.ravel()], k=2); e = ((d[:, 1] - d[:, 0]) * .5).reshape(h, w) * np.minimum(R, 260); wd = 6.2 + 1.8 * np.clip(wob(7, 1.), -1, 1.4)
    up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); g = np.clip(up(1 - smooth((e - wd * .35) / (wd * .8))), 0, 1); i = (i[:, 0] % n).reshape(h, w); tn = up(cv2.GaussianBlur(r.normal(0, 1, n)[i].astype(np.float32), (0, 0), 1.5)); return g, tn, np.clip(np.roll(g, (9, 5), (0, 1)) - g, 0, 1)
def s_ice(f):
    z = lambda g: .95 * K(g, (734, 1.0), (743, 1.02), (744, 1.04), (745, 1.07), (746, 1.13), (747, 1.24), (748, 1.46), (749, 1.91), (750, 2.65), (751, 4.0), (752, 4.5), (753, 4.72), (754, 4.85), (756, 5.1)); to = lambda g: (.5, K(g, (734, .475), (748, .475), (751, .47), (756, .475)))
    kw = lambda g: dict(z=.764 * z(g), at=(.497, .455), to=to(g), sy=K(g, (749, 1.0), (751, 1.06), (753, 1.0), (756, 1.0))); fn = lambda g: cam(**kw(g))
    if f < 748.5:
        x = hero2(f)
        if f < 746.5: return light(x, f, ROWS)
    zz = kw(f)['z']; tint = np.array([1.19, 1.0, .90], np.float32); hood = lambda s, k=0.: smooth((Yn + (noise(56, 70) - .5) * k - (.47 - .105 * zz)) / s)
    def inserts(x, fr):      # fr: how frosted the plate and badge are
        for D, m in front_detail(): q = move(D, lambda g, m=m: fn(g) @ m, f, .5, border=cv2.BORDER_CONSTANT); a = q[..., 3:]; c = q[..., :3] * (1 - fr) + a * tint * (.56 + .16 * (noise(52, 60) - .5))[..., None] * fr; x = x * (1 - a) + c
        return x
    if f >= 748.5: x = move(C('N06').at(12) * .92, fn, f, .22 if f == 749 else .5); x = lerp(x, x.mean(2, keepdims=True) * tint, .30)
    if f < 753.5:      # frost runs in from both sides until only the dark grille is left, then covers it and cracks
        i = cv2.GaussianBlur(move(C('N16').at(84), fn, f, .5), (0, 0), 5); v = np.interp(i.mean(2), [0, .12, .30, .55, .85], [.07, .20, .42, .60, .72]).astype(np.float32)[..., None]; n = move(streaks(), lambda g: cam(1 + .10 * (g - 749), (.5, .46)), f, .5)[..., None]; cloud = (noise(54, 120) * .6 + noise(55, 46) * .4 - .5)[..., None]; y = lerp(i, v * tint, .82) * (1 + .13 * n + .34 * cloud)
        dx, dy = np.abs(Xn - .5), np.abs(Yn - .46); d = (dx if f < 750.5 else np.hypot(dx, dy * .62)) + (noise(51, 110) - .5) * .16 + (noise(53, 40) - .5) * .07; t = smooth((d - pick({747: .50, 748: .425, 749: .355, 750: .27, 751: .115, 752: -.4, 753: -.4}, f)) / .10) * hood(.05, .10 if f >= 753 else .02) * (1 if f >= 751 else move(mask('N06', 6), fn, f, .5)); t = zblur(t.astype(np.float32), pick({747: .05, 748: .05, 749: .025, 750: .08, 751: .07}, f), .5, .46)[..., None]; x = x * (1 - t) + y * t
        if f < 748.5: return zblur(light(x, f, ROWS), .008 if f == 748 else 0., .5, .46)
        x = inserts(x, pick({749: .08, 750: .14, 751: .30, 752: .42, 753: .46}, f))
        if f == 752: x = scr(x, (rays(9, 17) * .22)[..., None] * tint)
        if f == 753: k = (hood(.05, .10) * (1 - smooth((Yn - .655) / .03)) * (1 - .8 * smooth((np.hypot(Xn - .5, (Yn - .43) * 1.3) - .36) / .22)))[..., None]; g, tn, ed = (a[..., None] for a in plates()); g = cv2.GaussianBlur(g[..., 0], (0, 0), 2.2)[..., None]; x = scr(x * (1 + .13 * tn * k) * (1 - .62 * g * k), ed * .20 * tint * k); x = scr(x, blob(.5, .43, .055, .030)[..., None] * .35 * tint)
        if f >= 752: x = haze(x, .85, (.27, .205, .17) if f == 752 else (.42, .335, .29), 1 - hood(.05, .10))
        return steel(zblur(light(x, f, ROWS), pick({749: .003, 750: .022, 751: .030, 752: .016, 753: .006}, f), .5, .46), .9)
    x = inserts(x, .58); x = haze(x, pick({754: .74, 755: .78, 756: .72}, f), (.80, .70, .64), np.interp(Yn, [0, .04, .12, .24, .36, .44, .58, .68, .84, 1], [.30, .55, 1, 1, .40, .12, .14, .50, .52, .38]).astype(np.float32)); x = zblur(light(x, f, ROWS), pick({754: .010, 755: .018, 756: .026}, f), .5, .46)
    sh = pick({754: .16, 755: .28, 756: .30}, f); x = PB3().add(x, f, .9, gain=1.0, sh=sh, hot=.2); x = PB1().add(x, f, .97, gain=.93, sh=sh, hot=.14); return steel(PB2().add(x, f, .93, gain=.88, sh=sh, hot=.10), .9)
def steel(x, k=1., paint=True):
    """Brings greys onto the reference's steel blue (bluer in the shadows, paler in the lights); paint and badge keep their own colour."""
    l = x.mean(2); q = np.float32([0, 40, 85, 140, 200, 255]) / 255; c = np.dstack([l * np.interp(l, q, v).astype(np.float32) for v in ((1.40, 1.39, 1.29, 1.20, 1.12, 1.06), (.93, .93, .955, .97, .985, 1.), (.67, .68, .76, .83, .895, .94))]); a = x.max(2); w = k * (1 - paint * np.maximum(smooth(((a - x.min(2)) / np.maximum(a, .02) - .46) / .22), smooth((x[..., 2] / np.maximum(x[..., 0], .02) - 1.12) / .25))); return lerp(x, c, np.broadcast_to(w, l.shape)[..., None].astype(np.float32))
ROWS = {734: (1.02, .97, .94, .99, 1.20, 1.30, 1.28, 1.22), 745: (1.02, .96, .94, .98, 1.16, 1.30, 1.28, 1.26), 746: (1., .88, .92, .93, 1.02, 1.15, 1.20, 1.36), 747: (.96, .80, .86, .80, .84, 1., 1.18, 1.), 748: (.74, .64, .78, .76, .80, .74, 1.04, 1.02), 749: (.60, .60, 1.15, 1.12, .84, .84, .88, 1.), 750: (.45, 1.3, 1.08, .72, .78, .60, .62, .88), 751: (1.8, .72, 1.20, .68, .92, .84, .52, .50), 752: (1., .82, .95, .74, .70, .98, .84, .46), 753: (1., 1.18, 1.14, 1.22, 1.10, 1.16, .84, .54), 754: (1.3, 1.12, 1.05, 1., 1., .96, .82, .86), 755: (1.2, 1.17, 1.16, 1.06, 1., .90, .72, .78), 756: (1., 1.18, 1.42, 1.12, 1.10, .80, .62, .78)}      # light falls where it falls in the reference
# ------------------------------------------------------------------ 757-782 ice builds the wheel
SH4 = functools.lru_cache(None)(lambda: Ice(300, 44, (.5, .46), 727, .085, 1.9, (1.35, 5.2), .135, .0, focus=2.3)); SH5 = functools.lru_cache(None)(lambda: Ice(26, 45, (.55, .44), 735, .13, 1.5, (1.5, 4.), .12, .01, focus=2.3))
@functools.lru_cache(None)
def rim_parts():
    """The same picture with no ring (built from the clip over time, see ui/N17_plate.png) and the order in which the two arcs grow."""
    y = cv2.resize(cv2.imread(A + "ui/N17_plate.png").astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LANCZOS4); clean = clarity(sharpen(grade2(y, 'N17', 0., flat=FLAT.get('N17', .5)), .5), .14); X, Y = (Xn - .47) * W, (Yn - .475) * H; th = np.arctan2(Y, X) / np.pi; o = np.where(Y < 0, (th + 1.0) / .80, 1 - th / .97); e = np.hypot((Xn - .47) / .424, (Yn - .475) / .308); return clean, o + .10 * (noise(41, 22) - .5), smooth((e - .50) / .10)
@functools.lru_cache(None)
def rim_far():
    """What stands behind the ring: the car from the still (sharper than the clip), everything else from the plate with the ring painted out."""
    clean = rim_parts()[0]; s = ST('N17'); m = (box(.43, .27, 1.4, .600, .05) * (1 - blob(.88, .625, .10, .045)))[..., None]; x = clean * (1 - m) + s * m; return clarity(sharpen(x, .7, 2.6), .10)
TURN = functools.lru_cache(None)(lambda: cv2.resize(np.random.default_rng(6).random((H // 15, 4)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .6 + noise(80, 26) * .4)
def barrel(R, dx, x0, ax, ay, solid, y0=.50):
    """R: the ring, premultiplied, 4 channels. Pulled out sideways into a short barrel with a waist: far lip, turned and lit wall, near lip.
    x0, ax, ay: centre and half axes of the near lip on screen; dx: length; solid: how much of the wall has closed."""
    q = cv2.resize(R, (W // 2, H // 2), interpolation=cv2.INTER_AREA); acc = np.zeros_like(q); n = 26; X, Y = x0 * W / 2, y0 * H / 2; waist = lambda t: 1 - .115 * np.maximum(np.sin(np.pi * t), 0)**.7
    for k in range(1, n): t = k / n; z = waist(t); acc += cv2.warpAffine(q, np.float32([[z, 0, X * (1 - z) + dx * W / 2 * t], [0, z, Y * (1 - z)]]), (W // 2, H // 2)) * (.72 + .56 * ((k * 7) % 5) / 4)
    wall = cv2.resize(np.clip(acc / (n - 1) * 1.9, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR); wall[..., :3] = np.minimum(wall[..., :3] * .95, wall[..., 3:]); wall *= .62
    if solid > 0:
        u = np.clip((Xn - x0) / dx, 0, 1); z = waist(u); v = (Yn - y0) / (ay * z); e = np.hypot((Xn - x0 - dx * u) / (ax * z), v); near = np.hypot((Xn - x0) / ax, (Yn - y0) / ay); body = smooth((1 - e) / .03 + .5); hole = smooth((1 - near) / .04 + .5)
        lit = .56 + .40 * np.exp(-((v + .42) / .20)**2) + .20 * np.exp(-((v - .30) / .10)**2) - .20 * smooth((v - .35) / .5) + .55 * smooth((np.abs(v) - .90) / .07) + .55 * (TURN() - .5); inner = .42 + .30 * np.exp(-((v - .55) / .25)**2) + .5 * (TURN() - .5)
        l = np.clip(lit * (1 - hole) + inner * hole, .06, 1.1)[..., None]; al = (body * (.60 * (1 - hole) + .30 * hole) * solid)[..., None]; c = np.clip(l * np.array([1.10, .95, .85], np.float32), 0, 1) * al; wall = np.dstack([c, al]) * (1 - wall[..., 3:] * .6) + wall
    back = cv2.warpAffine(R, np.float32([[1, 0, dx * W], [0, 1, 0]]), (W, H)) * .88; o = back * (1 - wall[..., 3:] * .45) + wall; o = o / np.maximum(o[..., 3:], 1); return o * (1 - R[..., 3:]) + R
def s_rim(f):
    p = K(f, (757, 0), (761, 8), (763, 40), (765, 66), (767, 86), (769, 104), (770, 110)); clean, o, _ = rim_parts(); y = C('N17').at(p, dp=K(f, (757, 0), (761, 4), (763, 13), (770, 9)) * .5)
    # the car: close on the left at first, sliding out to the right as the camera comes round
    far = move(rim_far(), lambda g: cam(K(g, (756.5, 2.06), (757, 2.0), (758, 1.88), (759, 1.76), (760, 1.62), (761, 1.48), (762, 1.38), (763, 1.30), (764, 1.23), (765, 1.18), (767, 1.10), (770, 1.04)), (.53, .458), (K(g, (756.5, .14), (758, .17), (760, .215), (762, .285), (764, .355), (766, .46), (767, .58), (768, .80), (769, 1.02), (770, 1.18), (770.5, 1.24)), .475)), f, .55)
    far = smear(far, 0, pick({767: 24, 768: 54, 769: 80}, f))
    if f >= 769: ice = smear(move(C('N04').at(36), lambda g: cam(1.5, (.5, .53), (.5 + .10 * (g - 770), .60)), f, .5), 0, 46); far = lerp(far, ice, .55 if f < 770 else 1.)
    far = np.clip(far * 1.10, 0, 1); far = haze(far, K(f, (757, .40), (761, .27), (764, .22), (768, .19), (770, .38)), (.66, .58, .53), 1 - .6 * smooth((Yn - .25) / .5)); far = far * (1 - (K(f, (761, 0), (766, .30), (770, .22)) * (1 - smooth((Yn - .20) / .28)))[..., None])
    lx = K(f, (757, .20), (758, .33), (760, .60), (762, .80), (764, .97), (767, 1.15), (770, 1.30)); far = scr(far, (blob(lx, .09, .34, .17) * .50 + blob(lx, .10, .11, .060) * .85)[..., None] * np.array([1, .93, .87], np.float32))
    hx = K(f, (757, .15), (760, .215), (764, .355), (766, .46), (768, .80), (770, 1.3)); far = scr(far, (blob(hx - .10, .90, .075, .17) * (.22 + .5 * noise(78, 14)) * K(f, (757, .3), (760, .8), (766, .7), (769, 0)))[..., None] * np.array([1, .93, .87], np.float32))
    # the ring on its own
    px, ax = K(p, (0, .47), (40, .47), (60, .50), (124, .505)), K(p, (0, .424), (40, .424), (60, .372), (80, .30), (100, .305), (115, .362), (124, .406)); e = np.hypot((Xn - px) / ax, (Yn - .475) / .308); d = cv2.GaussianBlur(np.abs(y - clean).max(2), (0, 0), 1.3); a = smooth((d - .035) / .11) * smooth((1.12 - e) / .07) * smooth((e - lerp(.55, -.2, clamp((p - 45) / 35))) / .10)
    if f < 762: a = a * smooth((K(f, (757, -.10), (758.5, .22), (760, .66), (761.8, 1.18)) - o) / .10 + .5)
    fr = K(f, (757, 0), (768, 1)); fill = cv2.GaussianBlur(a, (0, 0), 9) * (.24 + .16 * fr) * (.75 + .5 * noise(77, 9)); al = np.clip(np.maximum(a, fill), 0, 1)[..., None]; c = lerp(y, np.array([.88, .82, .77], np.float32), .20 + .08 * fr) * (1.16 - .06 * fr); R = np.dstack([np.clip(c, 0, 1) * al, al]).astype(np.float32)
    sx = lambda g: K(g, (757, .62), (764, .575), (767, .62), (768, .66), (769, .52), (770, .40)); sz = lambda g: K(g, (756.5, 1.02), (757, .97), (758, .90), (760, .82), (763, .775), (768, .765), (770, .775)); cx = lambda g: K(g, (757, .47), (763, .465), (766, .445), (768, .42), (769, .36), (770, .32))
    R = move(R, lambda g: cam(sz(g), (.47, .475), (cx(g), .50), sx=sx(g) / .775), f, .5, border=cv2.BORDER_CONSTANT); kx = sz(f) * sx(f) / .775; R = barrel(R, K(f, (757, .20), (764, .215), (768, .27), (770, .30)), cx(f) + (px - .47) * kx, ax * kx, .308 * sz(f), smooth((f - 762.5) / 5)); R = smear(R, 0, pick({769: 8, 770: 22}, f))
    x = far * (1 - R[..., 3:]) + R[..., :3]; x = SH4().add(x, f, clamp((772 - f) / 4), g=.00004, gain=1.30, hot=.5); return SH5().add(x, f, clamp((770 - f) / 5), g=.00006, gain=1.24, hot=.4)
@functools.lru_cache(None)
def ice_wheel():
    """The frozen wheel on its own: first frame of our wheel clip, cut by its geometry (rim ring, six spokes, hub), milky inside with clear edges."""
    w = C('N18', night=False).at(0); X, Y = (Xn - .5) * W, (Yn - .4985) * H; d = np.hypot(X, Y) / W; an = np.arctan2(Y, X); sp = np.zeros((H, W), np.float32)
    for k in range(6): a = np.pi / 2 + k * np.pi / 3; al_, pe = (X * np.cos(a) + Y * np.sin(a)) / W, np.abs(-X * np.sin(a) + Y * np.cos(a)) / W; hw = .0285 + .075 * np.exp(-np.maximum(al_ - .055, 0) / .030) + .030 * smooth((al_ - .255) / .04); sp = np.maximum(sp, smooth((hw - pe) / .006 + .5) * (al_ > 0) * smooth((.300 - al_) / .02))
    rim = smooth((d - .284) / .008) * smooth((.353 - d) / .006); hub = smooth((.084 - d) / .006); solid = np.maximum(np.maximum(rim, sp), hub); l = w.mean(2); det = l - cv2.GaussianBlur(l, (0, 0), 12); fr = noise(31, 46) * .55 + noise(32, 11) * .45; groove = .10 * np.sin(d * W / 3.4) * rim
    body = .50 + .22 * (fr - .5) + 1.25 * det + .25 * l + groove; lines = sum(np.exp(-((d - r) / .0032)**2) for r in (.287, .306, .331, .350)); body = np.clip(body + .34 * lines * rim, .22, 1); c = np.clip(body[..., None] * np.array([1.17, 1.0, .915], np.float32), 0, 1); bd = smooth((.046 - d) / .006)[..., None]; c = c * (1 - bd) + np.clip(w * 1.1, 0, 1) * bd; return c, np.clip(solid * (.84 + .10 * lines), 0, 1) + (1 - solid) * smooth((.35 - d) / .01) * .07, d
def s_wheel2(f):
    if f <= 775:
        c, al, d = ice_wheel(); bg = C('N18').at(138); bg = bg * (1 - .86 * (1 - smooth((d - .33) / .05)))[..., None]
        bg = move(bg, lambda g: cam(K(g, (771, 1.24), (773, 1.14), (775, 1.095)), (.5, .5), (.5 + K(g, (770.5, -.36), (771, -.24), (772, -.085), (773, -.015), (775, 0)), .5 + K(g, (770.5, .50), (771, .41), (772, .255), (773, .155), (774, .085), (775, .028)))), f, .6)
        to = (K(f, (771, .535), (772, .527), (774, .512), (775, .50)), K(f, (771, .488), (772, .492), (775, .4965))); m = cam(1.095 * K(f, (771, 1.10), (772, 1.055), (773, 1.015), (774, 1.0)), (.5, .4985), to, rot=K(f, (771, 14), (772, 5), (773, 2), (775, 0)), sx=K(f, (771, .88), (772, .985), (773, 1.)), sy=1.02); bl = pick({771: 40, 772: 10, 773: 4}, f); g_ = c.mean(2, keepdims=True); ice = np.clip((lerp(g_ * np.array([1.19, 1.0, .905], np.float32), c, blob(.5, .4985, .075, .042)[..., None]) - .10) * K(f, (771, 1.60), (772, 1.55), (773, 1.36), (774, 1.16), (775, .98)) + .10, 0, 1)
        q = smear(warp(al, m, cv2.BORDER_CONSTANT), 0, bl)[..., None]; pr = smear(warp(ice * al[..., None], m, cv2.BORDER_CONSTANT), 0, bl); sh = warp(cv2.GaussianBlur(np.clip(al, 0, 1), (0, 0), 20), cam(1.128, (.5, .4985), (to[0] + .016, to[1] + .022)), cv2.BORDER_CONSTANT)[..., None]; return light(bg * (1 - .45 * sh) * (1 - q) + pr, f, WL)
    p = K(f, (775, 62), (776, 78), (777, 90), (778, 102), (779, 112), (780, 121), (781, 129), (782, 138)); x = C('N18').at(p, dp=5); x = ride(x, 776, f, cam(.99, (.5, .495)), car_mask('N18'), cut=True); dm = (1 - smooth((np.hypot(Xn - .5, (Yn - .495) * H / W) - .405) / .02))[..., None] * K(f, (776, .95), (777, .90), (779, .55), (782, .0)); g_ = x.mean(2, keepdims=True); ice = np.clip((lerp(x, g_ * np.array([1.13, 1.0, .92], np.float32), .88) - .46) * 1.55 + .30, 0, 1) * K(f, (776, .66), (777, .56), (778, .46), (780, .42)); return light(x, f, WL) * (1 - dm) + ice * dm
WL = {771: (.87, 1.10, 1.27, 1.27, 1.27, 1.38, 1.72, 1.84), 772: (1.3, 1.42, 1.25, 1.25, 1.25, 1.45, 1.5, 1.4), 773: (1.5, 1.6, 1.07, 1.07, 1.07, 1.23, 1.18, .71), 775: (1.4, 1.02, .92, .86, .90, .92, .56, .46), 776: (1.4, .90, .66, .58, .62, .68, .50, .38), 779: (1.3, .72, .60, .58, .66, .76, .46, .52), 782: (1.4, .72, .72, .74, .95, 1.25, .54, .60)}
# ------------------------------------------------------------------ 783-832 wheel wide, top, profile, front quarter
def s_side(f): x, m, b = seat('N19', K(f, (783, 0), (791, 12)), 0, cam(1, (.56, .50), (.56, .49))); x = ride(x, 783, f, b, m, 1.1 if f == 783 else .6, cut=True, hz=.52, ice=crackle(0, .52, 1.55, .22, 1.6, .28, .10)); return zblur(smear(x, 90, pick({783: 40, 784: 10}, f)), pick({783: .10, 784: .03, 785: .01, 791: .03}, f), .56, .5)
def s_top(f): return light(top_(f), f, {792: (1., 1.15, 1.05, 1.08, 1., .68, .68, .62), 796: (1.04, 1.12, 1.05, 1.15, .95, .78, .65, .58), 800: (1.04, 1.12, 1.05, 1.15, .95, .78, .65, .58)})
def top_(f):
    x = C('N21').at(K(f, (792, 0), (800, 12))); m = mask('N21', 2, 2.5); car = cv2.GaussianBlur(mask('N21', 5), (0, 0), 4)[..., None]; l = x.mean(2); ic = np.interp(l, np.float32([0, 42, 56, 66, 79, 96, 144, 255]) / 255, np.float32([0, 18, 39, 58, 84, 118, 180, 255]) / 255).astype(np.float32); x = x * car + steel(x * (ic / np.maximum(l, .01))[..., None], 1. if f < 794 else 0., False) * (1 - car)      # dark ice, bright veins
    return zblur(ride(x, 792, f, cam(1, (.5, .48)), m, hz=0.), pick({792: .02, 793: .04, 794: .01, 800: .01}, f), .5, .48)
@functools.lru_cache(None)
def night_car():
    """The daylight three-quarter car relit for the lake: dark, cool, lamps on."""
    a = ST('N01', False); l = a.mean(2, keepdims=True); x = np.clip(a * np.array([.50, .36, .30], np.float32) - .02, 0, 1) + np.clip(l - .78, 0, 1) * 1.6; m = smooth((a[..., 0] - np.maximum(a[..., 1], a[..., 2])) / (.35 * a[..., 0] + .02)); b, g, r = cv2.split(x.astype(np.float32)); x = np.dstack([b, g * (1 - .8 * m) + .41 * b * .8 * m, r * (1 - .9 * m) + .08 * b * .9 * m]); x = scr(x, (.9 * (blob(.292, .589, .022, .008) + blob(.466, .588, .024, .008)) + .30 * (blob(.292, .589, .09, .02) + blob(.466, .588, .09, .02)))[..., None] * np.array([1, .95, .88], np.float32)); return x
def s_prof(f):
    x, m, b = seat('N22', K(f, (801, 0), (812, 14)), 0, cam(1, (.51, .46))); x = smear(ride(x, 801, f, b, m, hz=.48, ice=crackle(0, .49, 1.75, -.62, 1.5, .38)), 90, pick({801: 40, 802: 12}, f)); x = light(x, f, {801: (.70, .92, .74, 1.05, 1.60, .90, .45, .20), 802: (.60, .95, .84, .94, 1.42, 1.10, .90, 1.08), 803: (.74, .90, .92, .88, 1.30, 1.12, 1.15, 1.36), 806: (.85, .88, .98, .88, 1.28, 1.32, 1.40, 1.12)})
    if f >= 806: s = K(f, (806, .09), (807, .186), (808, .288), (809, .384), (810, .594), (811, .80), (812, 1.43)); at, to = (.505, .579), (K(f, (809, .502), (810, .495), (811, .476), (812, .470)), K(f, (806, .4975), (808, .497), (810, .494), (811, .499), (812, .500))); sh = warp(mask('N01', 14, 26), cam(s, at, (to[0] + .005, to[1] + .012)), cv2.BORDER_CONSTANT)[..., None]; x = x * (1 - .6 * sh); q, a = place('N01', s, at, to, src=night_car(), blur=pick({809: 4, 810: 8, 811: 18, 812: 38}, f), bang=10); e = smooth((cv2.GaussianBlur(a[..., 0], (0, 0), pick({806: 2, 807: 3, 808: 5, 809: 8, 810: 12, 811: 18, 812: 30}, f)) - .42) / .50)[..., None]; x = put(x, (q * e, a * e))      # its edges melt into the car behind
    return x
def no_plate(x):
    """Front quarter without number plate and badge: grille and slats drawn across. Only its mirror image is used, past the left edge."""
    y = x.copy(); g = lambda a, b, c, d: (int(a * H), int(b * H), int(c * W), int(d * W))
    for (r0, r1, c0, c1), (s0, s1) in ((g(.535, .640, 0, .292), (.300, .368)), (g(.462, .515, .085, .185), (.190, .250))):
        w = c1 - c0; X = np.tile(np.interp(np.arange(w), [0, w - 1], [s1 * W, s0 * W] if c0 == 0 else [s0 * W, s1 * W]).astype(np.float32), (r1 - r0, 1)); Y = np.tile(np.arange(r0, r1, dtype=np.float32)[:, None], (1, w)); t = cv2.remap(x, X, Y, cv2.INTER_LINEAR); a = np.minimum(1, np.minimum(np.arange(w)[::-1], np.arange(w) + (99 if c0 == 0 else 0)) / 12).astype(np.float32)[None, :, None] * np.minimum(1, np.minimum(np.arange(r1 - r0), np.arange(r1 - r0)[::-1]) / 10).astype(np.float32)[:, None, None]; y[r0:r1, c0:c1] = y[r0:r1, c0:c1] * (1 - a) + t * a
    return y
def s_quarter(f):
    p = lambda g: K(g, (813, 0), (832, 18)); x, m, b = seat('N23', p(f), p(823), cam(1.19, (.135, .487), (.17, .487))); x = lerp(x, np.minimum(x, cv2.GaussianBlur(x, (0, 0), 40) * 1.12), ((1 - smooth((Yn - .30) / .06)) * (1 - m) * smooth((820 - f) / 4))[..., None]); x = streak(x, .615, .46, .30, 2.4, .8); x = smear(ride(x, 813, f, b, m, cut=True, left=no_plate(x)), 90, pick({813: 20, 814: 13, 815: 7}, f))
    if f >= 826: s = K(f, (826, .035), (828, .15), (830, .28), (831, .39), (832, .57)); c = (K(f, (826, .425), (830, .435), (832, .455)), K(f, (826, .495), (832, .515))); x = put(x, place('N24', s, (.5, .47), c, blur=pick({829: 5, 830: 8, 831: 18, 832: 44}, f)), clamp((f - 825) / 2))
    return x
# ------------------------------------------------------------------ 833-867 rear quarter, last drop, end hold
def s_rq(f):
    x, m, b = seat('N24', K(f, (833, 0), (852, 18)), 0, cam(1.025, (.5, .47))); x = smear(ride(x, 833, f, b, m, hz=.50, ice=crackle(1, .50, 1.3, -.55, 1.3, .45)), 90, pick({833: 56, 834: 26, 835: 10, 851: 6, 852: 26}, f))
    if f >= 845.5: yb = K(f, (846, .035), (847, .062), (848, .10), (849, .158), (850, .245), (851, .35), (852, .52)); s, sy = K(f, (846, .74), (852, .80)), K(f, (846, 1.5), (850, 1.55), (852, 1.8)); x = put(x, place('N12', s, (.5, .593), (.52, yb), sy=sy, blur=pick({846: 26, 847: 40, 848: 52, 849: 70, 850: 110, 851: 150, 852: 230}, f)))
    return x
def s_end(f):
    p = lambda g: K(g, (853, 40), (867, 52)); x, m, b = settle(*seat('N12', p(f), p(867), cam(.97, (.5, .59), (.5, .62))), .52); e = torn(x, m, b, K(f, (853, .35), (856, .42), (862, .34), (867, .34)))[0]; n = int(K(f, (853, 420), (855, 330), (857, 220), (860, 90), (864, 14), (867, 0)))
    if n > 8: q = cv2.resize(e, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.resize(cv2.GaussianBlur(smear(q, 90, n // 4), (0, 0), sigmaX=max(.3, n / 26), sigmaY=.3), (W, H), interpolation=cv2.INTER_CUBIC); k = (1 - smooth((Yn - .43) / .05))[..., None] * min(1, n / 60); e = e * (1 - k) + q * k      # the sky rushes past
    return smear(ride(x, 853, f, b, m, bg=(e, b), ice=crackle(1, .52, 1.12, .10, 1.6, .30)), 90, pick({853: 90, 854: 44, 855: 26, 856: 16, 857: 8}, f))
SHOTS = [(485, 506, s_day), (507, 517, s_burst), (518, 559, s_lake), (560, 563, s_drop), (564, 587, s_n06), (588, 607, s_plate), (608, 616, s_badge), (617, 626, s_wheel), (627, 636, s_rear), (637, 647, s_tail), (648, 667, s_front1), (668, 693, s_rear2), (694, 726, s_engine), (727, 733, s_out), (734, 756, s_ice), (757, 770, s_rim), (771, 782, s_wheel2), (783, 791, s_side), (792, 800, s_top), (801, 812, s_prof), (813, 832, s_quarter), (833, 852, s_rq), (853, 867, s_end)]
FLAKES = functools.lru_cache(None)(lambda: Snow(80, 3, (-.9, 1.1), (1.1, 6)))
FOLLOW = not os.environ.get('GTR_PLAIN')      # GTR_PLAIN=1 shows the picture before the light is matched
def finish(x, f):
    warm = 694 <= f <= 726; day = K(f, (485, 1), (494, 1), (501, 0)) if f < 502 else 0.
    x = lerp(tone(x, .95, .004, (1, 1, 1)), np.clip(x, 0, 1), day) if warm else np.clip(x, 0, 1)
    if not warm and f > 517: x = FLAKES().add(x, f, .75)
    x = chroma(x, 2.2); x = vignette(x, .55 * (1 - day)); return grain(follow(x, f) if FOLLOW else x, .013, int(f))
HOLD = {536: 537, 596: 597, 598: 597, 657: 658, 659: 658, 677: 678, 679: 678, 706: 707, 740: 739, 843: 844}      # where a move comes to rest the reference holds one picture for two or three frames
def render(f):
    f = HOLD.get(int(f), f)
    for a, b, fn in SHOTS:
        if a <= f <= b: return finish(np.clip(fn(f), 0, 1).astype(np.float32), f)
