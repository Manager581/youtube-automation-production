"""day.py - frames 0-484: two photos of the car, the floating editor over a dark desk, export, and the video card that swallows the screen.
Everything is our own: plates and hands from our clips, interface from ui.py. Positions are fractions of the frame, times are frame numbers."""
from fx import *
from fx import _rides
from PIL import Image, ImageDraw, ImageFont
Yn, Xn = YY / H, XX / W; KD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../output/gtr_remake/cache/keyed/"); BD = A + "ui/boards/"; SC = 1.5; SH = dict(H01=1248, H02=1248, H03=1280, K02=1280, K03=1280)
def pick(d, f): return d.get(int(f), 0.)
def wob(f, seed, amp=1.): s = seed * 1.7; return amp * (np.sin(f * .071 + s) * .6 + np.sin(f * .163 + s * 2.3) * .3 + np.sin(f * .37 + s * 3.1) * .1)
def over(x, L): return x * (1 - L[..., 3:]) + L[..., :3]
@functools.lru_cache(None)
def bd(n): im = cv2.imread(BD + n + ".png", -1).astype(np.float32) / 255; im[..., :3] *= im[..., 3:]; return im
@functools.lru_cache(None)
def P(n): return Clip(n, night=False)
# ------------------------------------------------------------------ flat boards placed in space
def times(f, shutter, n): return [f] if n <= 1 else [f + shutter * ((i + .5) / n - .5) for i in range(n)]
def rect(x0, y0, x1, y1, k=0., t=0.): return np.float32([(x0 + k, y0), (x1 - k, y0 + t), (x1, y1 + t * .4), (x0, y1)])      # k: top edge narrower, t: slope
def blit(x, L, q, alpha=1., f=None, shutter=.6, n=None, zb=0.):
    """L: premultiplied board. q: 4 corner points (tl tr br bl) or a function of time, which adds motion blur."""
    if callable(q):
        if n is None: a, b = q(f - shutter / 2), q(f + shutter / 2); n = int(clamp(np.abs((a - b) * [W, H]).max() / 3, 1, 56))
        Q = [q(g) for g in times(f, shutter, n)]
    else: Q = [np.float32(q)]
    h, w = L.shape[:2]; s = np.float32([(0, 0), (w, 0), (w, h), (0, h)]); allq = np.vstack(Q) * [W, H]; x0, y0 = np.maximum(np.floor(allq.min(0)).astype(int) - 3, 0); x1, y1 = np.minimum(np.ceil(allq.max(0)).astype(int) + 3, [W, H])
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return x
    span = np.linalg.norm((Q[0][1] - Q[0][0]) * [W, H]); r = w / max(span, 1); src = L if r < 1.25 else cv2.GaussianBlur(L, (0, 0), min(.42 * r, 6)); acc = 0
    for qq in Q: M_ = cv2.getPerspectiveTransform(s, np.float32(qq * [W, H] - [x0, y0])); acc = acc + cv2.warpPerspective(src, M_, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    acc = acc * (alpha / len(Q)); o = x.copy(); o[y0:y1, x0:x1] = over(o[y0:y1, x0:x1], acc); return o
def put(c, L, x=0., y=0., s=1., a=1.):
    if a <= 0: return c
    m = np.float32([[s, 0, x * SC], [0, s, y * SC]]); src = L if s > .8 else cv2.GaussianBlur(L, (0, 0), .42 / s); return over4(c, cv2.warpAffine(src, m, (c.shape[1], c.shape[0]), flags=cv2.INTER_LINEAR) * a)
def over4(c, L): return c * (1 - L[..., 3:]) + L
def blank(w, h): return np.zeros((int(h * SC), int(w * SC), 4), np.float32)
def flashL(L, k, tint=(.95, .94, .93)):
    """A tapped panel: goes white, its pictures turn grey, its text and icons turn dark."""
    k = clamp(k); a = L[..., 3:]; l = L[..., :3].mean(2, keepdims=True); u = l / np.maximum(a, 1e-3); d = min(1, k * 1.5); c = (L[..., :3] * (1 - d) + l * d) * (1 - k) + np.array(tint, np.float32) * a * k; t = smooth((u - .30) / .40) * min(1, k * 2.4); return np.dstack([c * (1 - .66 * t), a + (np.minimum(a * 1.10, 1) - a) * k]).astype(np.float32)
def tintL(L, k, col, b=.42, g=.95): a = L[..., 3:]; l = L[..., :3].mean(2, keepdims=True); return np.dstack([L[..., :3] * (1 - k) + np.clip(np.array(col, np.float32) * (b * a + g * l), 0, 1) * k, a]).astype(np.float32)
def hotL(L, k, inv):
    """The photo turns to glowing orange, and for two frames to its own negative."""
    a = L[..., 3:]; l = np.power(np.clip(L[..., :3].mean(2, keepdims=True), 0, 1), .8); l = l * (1 - inv) + np.clip(a - l * 1.15, 0, 1) * inv; c = np.array([.0, .17, .52], np.float32) * a + np.array([.10, .56, .95], np.float32) * l; return np.dstack([L[..., :3] * (1 - k) + np.clip(c, 0, 1) * k, a]).astype(np.float32)
@functools.lru_cache(None)
def font(sz): return ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", int(sz * SC))
@functools.lru_cache(64)
def text(s, sz, width, w, h, x, y, lh=1.22, col=(240, 240, 243), caret=False):
    im = Image.new("RGBA", (int(w * SC), int(h * SC)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ft = font(sz); ln = [""]
    for word in s.split(" "):
        t = (ln[-1] + " " + word) if ln[-1] else word
        if d.textlength(t, font=ft) > width * SC and ln[-1]: ln.append(word)
        else: ln[-1] = t
    for i, t in enumerate(ln): d.text((x * SC, (y + i * sz * lh) * SC), t, font=ft, fill=col + (255,))
    if caret: cx = x * SC + d.textlength(ln[-1], font=ft) + 4; d.rectangle([cx, (y + (len(ln) - 1) * sz * lh + 1) * SC, cx + 2.5, (y + (len(ln) - 1) * sz * lh + sz * 1.05) * SC], fill=col + (235,))
    o = np.asarray(im).astype(np.float32)[..., [2, 1, 0, 3]] / 255; o = o.copy(); o[..., :3] *= o[..., 3:]; return o
# ------------------------------------------------------------------ hands
def soft(c, a, r, k): w = cv2.GaussianBlur(a, (0, 0), r)[..., None] + 1e-3; b = cv2.GaussianBlur(c * a[..., None], (0, 0), r) / w; return b + (c - b) * k      # quieter pores and hairs, normalised so edges stay skin
def refine(c, a):
    """Smooth, slightly choked matte; the outer pixels take their colour from inside the hand. No stair steps, no pale rim."""
    d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); core = (d > 5).astype(np.float32); fill = c.copy(); done = np.zeros_like(a)
    for r in (3, 8, 20): w = cv2.GaussianBlur(core, (0, 0), r); ok = (w > .03) & (done == 0); fill[ok] = (cv2.GaussianBlur(c * core[..., None], (0, 0), r) / np.maximum(w, 1e-3)[..., None])[ok]; done[ok] = 1
    t = smooth((d - 2.5) / 4.5)[..., None]; al = smooth((cv2.GaussianBlur(a, (0, 0), 2.1) - .44) / .40); return c * t + fill * (1 - t), al
@functools.lru_cache(maxsize=22)
def key(n, i): im = cv2.imread(f"{KD}{n}/{i:03d}.png", -1); assert im is not None, (n, i); c, a = refine(im[..., :3].astype(np.float32), im[..., 3].astype(np.float32) / 255); c = soft(c, a, *((2.8, .45) if n[0] == 'H' else (2.4, .72))); return np.dstack([c * a[..., None], a * 255]).clip(0, 255).astype(np.uint8)
TIP2 = {0: (.283, .385), 12: (.285, .390), 24: (.312, .460), 36: (.306, .475), 60: (.31, .475), 72: (.395, .45), 84: (.43, .41), 96: (.50, .415), 145: (.50, .415)}
@functools.lru_cache(None)
def tip(n, i):
    """Where the leading fingertip is in the source frame (fractions)."""
    if n == "H02": k = sorted(TIP2); return tuple(np.interp(i, k, [TIP2[q][c] for q in k]) for c in (0, 1))
    if n == "H01": return .6305, .4527
    if n == "H03": return .6475, 670 / 1280
    a = key(n, i)[:SH[n[:3]], 352:352 + 704, 3] > 128; y = np.where(a.any(1))[0][0]; return (np.where(a[y:y + 7].any(0))[0].mean() / 704, (y + 3) / SH[n[:3]])
@functools.lru_cache(None)
def skin_stats(n):
    q = []
    for i in (6, 40, 90, 130): k = key(n, i)[::3, ::3]; c = k[..., :3].astype(np.float32) / 255; q.append(cv2.cvtColor(c, cv2.COLOR_BGR2LAB)[(k[..., 3] > 250) & (c[..., 2] - c[..., 0] > .10)])
    q = np.vstack(q); return q.mean(0), q.std(0)
def skin(c, n, mean, sd):
    """Move this clip's skin to the measured tone of the scene. The phone, being grey, is left alone."""
    m, s_ = skin_stats(n); c = np.clip(c, 0, 1).astype(np.float32); l = cv2.cvtColor(c, cv2.COLOR_BGR2LAB); l = (l - np.float32(m)) * np.float32([min(sd[i] / s_[i], 1.25) for i in range(3)]) + np.float32(mean); l[..., 1:] = np.maximum(l[..., 1:], np.float32(mean[1:]) * .55) if n not in ('H01', 'H03') else l[..., 1:]; w = np.clip((c[..., 2] - c[..., 0] - .03) / .07, 0, 1)[..., None] if n in ('H01', 'H03') else 1.; return c * (1 - w) + np.clip(cv2.cvtColor(np.float32(l), cv2.COLOR_LAB2BGR), 0, 1) * w
def relief(a, r, dx, dy, k): s = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), r); return cv2.resize(np.clip((b - cv2.warpAffine(b, np.float32([[1, 0, dx], [0, 1, dy]]), (270, 480))) * k + .5, 0, 1), (W, H))
def shade_skin(c, s): s = np.clip(s, .04, 1.5); return c * np.dstack([s**1.6, s**1.3, s])      # shadows on skin go warm as they go dark
def shoulder(c, k=.60, top=.90): m = np.maximum(c.max(2, keepdims=True), 1e-4); return (c * np.where(m > k, k + (1 - np.exp(-(m - k) / (top - k))) * (top - k), m) / m).astype(np.float32)      # brightness only: the hue stays
def desk_look(c, a, n):
    """Light from the screen above: soft bright knuckles, arms falling into the dark."""
    c = skin(c, n, (63, 12.4, 14.4), (11.5, 2.2, 2.2)); s = (.88 + .20 * relief(a, 4, 1, 4, 1.4)) * (.72 + .54 * relief(a, 13, 3, 13, 1.7)); s = s * lerp(1., .82, smooth((Yn - .76) / .24)) * lerp(1., .60, smooth((Xn - .76) / .24)); x = np.clip(shoulder(shade_skin(c, s)), 0, 1); l = x.mean(2, keepdims=True); hi, lo = smooth((l - .50) / .22), 1 - smooth((l - .20) / .20); return np.clip(x * (.98 + hi * np.array([-.025, .035, .045], np.float32) + .15 * lo), 0, 1)      # lit knuckles warm, not pink
def sun(a, lo, hi, r, dx, dy): return lerp(lo, hi, smooth((relief(a, r, dx, dy, 1.7) - .30) / .42))      # hard daylight: a lit side, a shaded side, a quick turn between them
def only_skin(s, c, n): return s if n not in ('H01', 'H03') else 1 + (s - 1) * cv2.GaussianBlur(np.clip((c[..., 2] - c[..., 0] - .05) / .08, 0, 1).astype(np.float32), (0, 0), 2.5)      # the phone keeps its own light
def sunlit(x, c, n): w = (only_skin(np.zeros(1, np.float32), c, n) if n in ('H01', 'H03') else 0.); w = 1 - w if np.ndim(w) else 1.; w = w[..., None] if np.ndim(w) else w; return x * (1 - w) + shoulder(x, .74, .985) * w      # sunlit skin rolls off warm, never to white
def day_look(c, a, n):
    """Sun from the right: right hand warm and bright, left hand in cool shade."""
    t = smooth((Xn - .50) / .18)[..., None]; A = skin(c, n, (49, 11.5, 9.5), (12, 2.6, 3.2)); B = skin(c, n, (75, 11.5, 24.), (12, 2.6, 3.4)); x = shade_skin(A * (1 - t) + B * t, only_skin(sun(a, .80, 1.12, 6, -3, 4), c, n)); return np.clip(sunlit(x, c, n), 0, 1)
def day_look2(c, a, n): t = smooth((Yn - .60) / .28)[..., None]; u = 3.5 if n == 'H02' else 0.; k = only_skin(sun(a, .70, 1.16 + .02 * u, 7, -4, 4), c, n); c = skin(c, n, (65 + u, 11., 19. + .6 * u), (13, 2.6, 3.4)) * (1 - t) + skin(c, n, (72 + u, 11., 23. + .4 * u), (13, 2.6, 3.4)) * t; x = shade_skin(c, k); return np.clip(sunlit(x, c, n), 0, 1)
def grade_day(x, second):
    """Phone-camera daylight: paler sky, softer greens, darker cobbles near the lens. The car keeps its blue."""
    top = 1 - smooth((Yn - (.35 if second else .38)) / .06); l = x.mean(2); sky = (top * np.maximum(smooth((x[..., 0] - x[..., 1] + .01) / .07), smooth((l - .50) / .12)))[..., None]; sky = cv2.GaussianBlur(sky, (0, 0), 1.2)[..., None]; g = l[..., None]; y = g + (x - g) * .88
    if second: k = g + (x - g) * .74; k = (.545 + (k - .5) * .74) * np.array([1.0, 1.02, .97], np.float32)
    else: k = g + (x - g) * .80; k = (1 - (1 - k) * .78) * np.array([1.0, 1.045, .97], np.float32)
    leaf = (1 - sky[..., 0]) * smooth((x[..., 1] - x[..., 0] - .01) / .06); y = y + leaf[..., None] * (np.array([.010, .050, .046], np.float32) + (y - g) * .15); x = y * (1 - sky) + k * sky
    x = x * (1 - (.16 * smooth((Yn - .70) / .2) * (1 - smooth((Yn - .95) / .1)))[..., None]) if second else x * (1 - smooth((Yn - .66) / .24)[..., None] * np.array([.42, .36, .33], np.float32)); return np.clip(x + .022 * (1 - np.clip(x, 0, 1))**5, 0, 1)
def layer(f, n, p, path, s=1., rot=0., look=desk_look, shutter=.20, L=None, anchor=None):
    """path(g) -> (x, y) of the fingertip; s, rot: numbers or functions of time (degrees, positive turns left). Returns premultiplied colour and alpha."""
    i = int(round(clamp(p, 0, 144))); L = key(n, i) if L is None else L; u, v = anchor or tip(n, i); h = SH[n[:3]]; S = s if callable(s) else (lambda g: s); R_ = rot if callable(rot) else (lambda g: rot)
    def m(g): k = S(g) * W / 704; r = np.deg2rad(R_(g)); c, z = np.cos(r) * k, np.sin(r) * k; t = path(g); px, py = u * 704 + 352, v * h; return np.float32([[c, z, t[0] * W - c * px - z * py], [-z, c, t[1] * H + z * px - c * py]])
    a, b = m(f - shutter / 2), m(f + shutter / 2); q = np.array([u * 704 + 352, v * h, 1]); q2 = np.array([.75 * 704 + 352, .8 * h, 1]); N = int(clamp(max(np.hypot(*((a - b) @ q)), np.hypot(*((a - b) @ q2))) / 8, 1, 22)); acc = np.zeros((H, W, 4), np.float32)
    for g in times(f, shutter, N): acc += cv2.warpAffine(L, m(g), (W, H), flags=cv2.INTER_LINEAR)
    acc /= 255 * N; al = acc[..., 3]; return look(acc[..., :3] / np.maximum(al, 1e-3)[..., None], al, n) * al[..., None], al
def lay(x, c, al, shade=0.):
    if np.ndim(shade) or shade: sh = cv2.resize(cv2.GaussianBlur(cv2.resize(al * shade, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)); sh = cv2.warpAffine(sh, np.float32([[1, 0, 16], [0, 1, 34]]), (W, H)); x = x * (1 - sh[..., None])
    return x * (1 - al[..., None]) + c
def hand(x, f, n, p, path, s=1., rot=0., look=desk_look, alpha=1., shutter=.20, L=None, shade=0., anchor=None): c, al = layer(f, n, p, path, s, rot, look, shutter, L, anchor); return lay(x, c * alpha, al * alpha, shade)
def path(*k): fx, fy = tuple((a, b[0]) for a, b in k), tuple((a, b[1]) for a, b in k); return lambda g: (K(g, *fx), K(g, *fy))
def lin(f, *k): return float(np.interp(f, [a for a, _ in k], [b for _, b in k]))
# ------------------------------------------------------------------ the phone screen, painted on the glass and under the thumb
GLASS = dict(H01=[(342, 571), (550, 571), (551, 1009), (340, 1009)], H03=[(369, 675), (542, 675), (543, 1059), (367, 1059)])
@functools.lru_cache(None)
def live(n): im = cv2.imread(A + f"stills/{n}.png").astype(np.float32) / 255; h, w = im.shape[:2]; ch = int(w * 538 / 400); y0 = int(clamp(.555 * h - ch / 2, 0, h - ch)); return cv2.resize(im[y0:y0 + ch], (600, 807), interpolation=cv2.INTER_AREA)
@functools.lru_cache(maxsize=12)
def screen(kind, br, fl):
    """The full front glass, 400x830 board. kind: D01 / D03 live view, or off."""
    c = np.zeros((1245, 600, 3), np.float32);
    if kind in ("D01", "D03"): c[117:117 + 807] = np.power(live(kind), 1.12) * .92; u = bd("cam"); c = c * (1 - u[..., 3:]) + u[..., :3]
    c = c * br + .012; yy, xx = np.mgrid[0:1245, 0:600].astype(np.float32); c = c + (.055 * smooth((xx + yy * .55 - 620) / 60) * (1 - smooth((xx + yy * .55 - 860) / 60)))[..., None]; return np.clip(c * (1 - fl) + fl * .86, 0, 1)
def phone(n, i, scr_, face=0., glow=0., full=0.):
    L = key(n, i).copy(); q = np.float32([(px + 352, py) for px, py in GLASS[n]]); h, w = scr_.shape[:2]; m = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q); size = (L.shape[1], L.shape[0]); r = np.zeros((h, w), np.uint8); rad = 62; cv2.rectangle(r, (rad, 0), (w - rad, h), 255, -1); cv2.rectangle(r, (0, rad), (w, h - rad), 255, -1); [cv2.circle(r, c, rad, 255, -1) for c in ((rad, rad), (w - rad, rad), (rad, h - rad), (w - rad, h - rad))]
    im = scr_
    if face > 0: b = bd("face"); y0 = int(h * .012 * (1 - full)); b = cv2.resize(b, (b.shape[1], int(lerp(b.shape[0], h, full))), interpolation=cv2.INTER_AREA) if full else b; z = im.copy(); hh = min(b.shape[0], h - y0); z[y0:y0 + hh] = over(z[y0:y0 + hh], b[:hh] * face); im = np.clip(z + glow, 0, 1)
    S = cv2.warpPerspective(cv2.GaussianBlur(im, (0, 0), 1.1), m, size, flags=cv2.INTER_LINEAR); a = cv2.warpPerspective(r, m, size, flags=cv2.INTER_LINEAR).astype(np.float32) / 255; c = L[..., :3].astype(np.float32) / 255; skin = np.clip((c[..., 2] - c[..., 0] - .055) / .08, 0, 1); skin = cv2.GaussianBlur(cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), (0, 0), .8); a = (a * (1 - skin))[..., None]; L[..., :3] = (np.clip(c * (1 - a) + S * a, 0, 1) * 255).astype(np.uint8); L[..., 3] = np.maximum(L[..., 3], (a[..., 0] * 255).astype(np.uint8)); return L
# ------------------------------------------------------------------ photo cards
@functools.lru_cache(None)
def card(n):
    im = cv2.imread(A + f"stills/{n}.png").astype(np.float32) / 255; h, w = im.shape[:2]; ch = int(w * 1.245); y0 = int(clamp(.545 * h - ch / 2, 0, h - ch)); w2, h2 = 560, 697; c = cv2.resize(im[y0:y0 + ch], (w2, h2), interpolation=cv2.INTER_AREA); c = np.clip(np.power(c, 1.15) * 1.02, 0, 1); a = np.zeros((h2, w2), np.uint8); r = 58
    cv2.rectangle(a, (r, 3), (w2 - r, h2 - 4), 255, -1); cv2.rectangle(a, (3, r), (w2 - 4, h2 - r), 255, -1); [cv2.circle(a, p, r - 3, 255, -1, cv2.LINE_AA) for p in ((r, r), (w2 - r, r), (r, h2 - r), (w2 - r, h2 - r))]; al = cv2.GaussianBlur(a.astype(np.float32) / 255, (0, 0), .8); d = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5); e = np.exp(-((d - 3) / 2.2)**2)[..., None]; c = c * (1 - e * .92) + np.array([.26, .47, .92], np.float32) * e * .92; return np.dstack([c * al[..., None], al]).astype(np.float32)
def glow(x, q, col, k, r=60, L=None): m = np.zeros((480, 270), np.float32); cv2.fillConvexPoly(m, np.int32(q * [270, 480] * 16), 1., cv2.LINE_AA, 4); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), r / 4), (W, H))[..., None]; return scr(x, m * np.array(col, np.float32) * k)
C1 = lambda g: rect(*[K(g, *z) for z in (((29, .52), (30, .47), (32, .335), (34, .285), (36, .258), (38, .245), (42, .24), (43, .20), (44, .125), (45, .08), (46, .066), (50, .056), (55, .058), (65, .070)), ((29, .43), (30, .37), (32, .278), (34, .222), (36, .192), (38, .176), (42, .180), (44, .187), (46, .190), (50, .203), (55, .222), (61, .246), (65, .256)), ((29, .73), (30, .72), (32, .645), (34, .615), (36, .592), (38, .588), (42, .585), (43, .55), (44, .49), (45, .445), (46, .43), (50, .418), (55, .420), (65, .424)), ((29, .60), (30, .55), (32, .495), (34, .452), (36, .427), (38, .412), (42, .414), (44, .424), (46, .430), (50, .443), (55, .457), (61, .480), (65, .490)))], k=-.012, t=.002)
C2 = lambda g: rect(*[K(g, *z) for z in (((42, .50), (43, .505), (44, .485), (46, .452), (48, .457), (50, .452), (55, .452), (65, .455)), ((42, .43), (43, .345), (44, .283), (46, .238), (48, .214), (50, .207), (55, .224), (61, .248), (65, .258)), ((42, .73), (43, .75), (44, .755), (46, .755), (48, .79), (50, .775), (55, .765), (65, .768)), ((42, .58), (43, .53), (44, .495), (46, .462), (48, .441), (50, .438), (55, .455), (61, .479), (65, .488)))], k=-.010, t=.004)
G1 = {68: (.070, .256, .424, .490), 69: (.069, .262, .420, .494), 71: (.060, .322, .372, .520), 73: (.045, .405, .275, .560), 75: (.020, .530, .330, .660), 76: (.01, .60, .36, .72)}; G2 = {68: (.455, .258, .768, .488), 69: (.450, .262, .762, .490), 71: (.372, .280, .655, .487), 73: (.275, .335, .520, .480), 75: (.28, .500, .58, .640), 76: (.30, .58, .62, .71)}
def grab(g, i):
    """After the pinch both cards drop towards the ground, shrinking and losing focus."""
    G = (G1, G2)[i]; return rect(*[K(g, *[(k, v[c]) for k, v in sorted(G.items())]) for c in range(4)], k=(-.012, -.010)[i], t=.003)
# ------------------------------------------------------------------ 0-101 daylight
def street(key):
    """Hand-held drift of a street shot (camera_path.json), as a function of time -> 3x3 matrix that goes in front of the shot's own."""
    d = _rides()["street"][key]; q = np.float32(d["path"]); t = np.arange(len(q)) + d["first"]; z, sx, sy = d["base"]; b = np.vstack([M(z, .5, .5, dx=sx, dy=sy), [0, 0, 1]]); return lambda g: np.vstack([M(np.interp(g, t, q[:, 3]), .5, .5, rot=-np.interp(g, t, q[:, 2]), dx=np.interp(g, t, q[:, 0]), dy=np.interp(g, t, q[:, 1])), [0, 0, 1]]) @ b
R0 = path((41, (.82, .84)), (46, (.735, .765)), (48, (.745, .745)), (50, (.785, .69)), (52, (.90, .615)), (55, (.90, .535)), (58, (.875, .475)), (61, (.83, .425)), (63, (.72, .355)), (65, (.555, .315)), (66, (.46, .325)), (67, (.415, .36)), (69, (.41, .425)), (71, (.50, .455)), (73, (.63, .53)), (75, (.775, .575)), (77, (.92, .60)), (79, (1.15, .63)))
R1 = path((85, (1.30, .56)), (86, (1.12, .565)), (87, (.96, .565)), (88, (.79, .565)), (89, (.665, .56)), (91, (.64, .535)), (92, (.67, .528)), (93, (.735, .525)), (95, (.74, .54)), (97, (.80, .56)), (99, (.92, .58)), (101, (1.10, .60)))
TOP = path((2, (.60, 1.05)), (3, (.60, .905)), (4, (.61, .81)), (6, (.612, .665)), (8, (.622, .545)), (10, (.628, .488)), (12, (.625, .466)), (14, (.620, .459)), (20, (.614, .461)), (36, (.612, .462)))
TOP2 = path((37, (.608, .486)), (40, (.606, .487)), (42, (.606, .497)), (44, (.607, .521)), (46, (.612, .566)), (48, (.625, .648)), (50, (.635, .775)), (52, (.640, .945)), (54, (.645, 1.12)))
TOP3 = path((77, (.53, 1.08)), (79, (.535, .925)), (81, (.592, .795)), (83, (.605, .695)), (85, (.620, .628)), (87, (.628, .580)), (89, (.624, .556)), (91, (.622, .534)), (93, (.612, .520)), (95, (.622, .524)), (97, (.625, .534)), (99, (.622, .560)), (102, (.615, .62)))
def scene_a(f):
    p = 6 + f * .8; st = street("a"); x = move(P("D01").big(p), lambda g: (st(g)[:2] @ np.vstack([M(1.045, .5, .5, rot=wob(g, 1, .18), dx=wob(g, 2, .0022), dy=wob(g, 3, .0016) + .004), [0, 0, 1]])).astype(np.float32), f, .5); x = grade_day(x, False)
    if f <= 3: x = wash(x, pick({0: .33, 1: .165, 2: .05, 3: .01}, f), (1., 1., .97), .82)
    if f >= 2:
        i = int(round(lin(f, (2, 2), (14, 6), (20, 12), (25, 27), (27.5, 36), (31, 40), (36, 50)))); dark = pick({30: .22, 31: .16, 32: .20, 33: .42}, f) or 1.; b = lin(f, (3, .30), (8, .62), (12, .92)) * dark; L = phone("H01", i, screen("D01", round(b, 2), pick({28: .10, 29: .34}, f)))
        if f >= 29.5: x = blit(x, card("D01"), C1, pick({30: .34, 31: .55, 32: .76, 33: .9}, f) or 1., f=f, shutter=.9 if f < 36 else .5)
        x = hand(x, f, "H01", i, TOP, .80, lambda g: K(g, (2, 7), (4, 5), (6, 3), (9, .5), (12, 0), (36, 0)) + wob(g, 5, .25), day_look, L=L)
        if f == 30: x = scr(x, (blob(.655, .425, .115, .045, 4.) * .34)[..., None] * np.ones(3, np.float32))
    return x
def blob(cx, cy, rx, ry, p=2.): return np.exp(-(np.abs((Xn - cx) / rx)**p + np.abs((Yn - cy) / ry)**p)).astype(np.float32)
def scene_b(f):
    p = 4 + (f - 37) * .8; x = P("D03").big(p); cy = lambda g: K(g, (37, -.012), (50, .000), (60, .016), (70, .030), (80, .037), (101, .040)); st = street("b"); x = move(x, lambda g: (st(g)[:2] @ np.vstack([M(1.10, .5, .5, rot=wob(g, 6, .2) + .3, dx=wob(g, 7, .003), dy=cy(g) + wob(g, 8, .0018)), [0, 0, 1]])).astype(np.float32), f, .5); x = np.power(np.clip(grade_day(x, True), 0, 1), K(f, (37, .93), (86, .92), (94, 1.)))
    if f < 77:
        hot = lin(f, (63.5, 0), (65, .40), (66, .80), (67, 1.), (68, 1.), (69, .92), (70, .72), (71, .50), (72, .22), (73, 0)); inv = pick({66: .55, 67: 1., 68: .75, 69: .25}, f); a = lin(f, (70, 1.), (72, .95), (73, .82), (74, .5), (75, .24), (76.5, 0))
        for i, (n, q, t0) in enumerate((("D01", C1, 0), ("D03", C2, 42))):
            if f < t0: continue
            L = hotL(card(n), hot, inv) if hot > 0 else card(n); qq = (lambda g, i=i: grab(g, i)) if f >= 68 else q; al = a * (pick({42: .16, 43: .30, 44: .46, 45: .66, 46: .86}, f) or 1. if i else 1.); bl = pick({71: 2, 72: 5, 73: 11, 74: 20, 75: 32, 76: 44}, f); L = cv2.GaussianBlur(cv2.copyMakeBorder(L, 60, 60, 60, 60, cv2.BORDER_CONSTANT)[60:-60, 60:-60], (0, 0), bl) if bl else L
            if hot > .3: x = glow(x, qq(f), (.16, .26, .95), .60 * hot * a, 60)
            x = blit(x, L, qq, al, f=f, shutter=.8 if f in (43, 44, 45) or f > 71 else .4)
    if f <= 53:
        fl = pick({38: .06, 39: .12, 42: .50, 43: .28, 44: .10}, f); dim = pick({39: .16, 40: .14, 41: .30, 37: .85, 38: .8}, f) or .92
        if f <= 45: i = int(round(lin(f, (37, 112), (41, 126), (45, 128)))); x = hand(x, f, "H01", i, TOP2, .78, lambda g: K(g, (37, 0), (42, 0), (45, -2)) + wob(g, 5, .25), day_look2, L=phone("H01", i, screen("D03", dim, fl)))
        else: i = 6 + f - 46; x = hand(x, f, "H03", i, TOP2, .94, lambda g: K(g, (45, -2), (48, -4), (53, -6)), day_look2, L=phone("H03", i, screen("D03", .9, 0.)))
    if 46 <= f < 79: i = lin(f, (46, 4), (62, 10), (65, 12), (66, 19), (67, 26), (68, 48), (69, 66), (70, 76), (71, 90), (73, 104), (78, 112)); x = hand(x, f, "H02", i, R0, .84, lambda g: K(g, (46, 0), (55, -8), (59, -10), (63, -12), (65, -11), (67, -9), (69, -6), (71, -4), (73, -2), (78, 4)), day_look2, alpha=pick({46: .55}, f) or 1.)
    if f >= 78:
        i = int(8 + (f - 78) * .8); w = lin(f, (87, 1), (90, .96), (91, .82), (92, .20), (93, 0)); L = phone("H03", i, screen("off" if f < 92 else "D03", 1. if f < 92 else .42, 0.), face=w if f >= 80 else 0., glow=pick({88: .20, 89: .42, 90: .34, 91: .16, 92: .10}, f), full=lin(f, (86, 0), (88, 1))); go = lin(f, (97, 1), (101.5, 0))
        x = hand(x, f, "H03", i, TOP3, .96, lambda g: K(g, (78, 9), (81, 6), (84, 1), (88, -1), (95, -2), (101, -4)) + wob(g, 9, .3), day_look2, L=L, alpha=go)
        if 88 <= f <= 92: c = TOP3(f); q = rect(c[0] - .112, c[1] - .002, c[0] + .112, c[1] + .240); a = pick({88: .40, 89: .90, 90: .80, 91: .45, 92: .15}, f); x = glow(x, q, (1., .98, .96), a, 30); x = blit(x, np.dstack([bd("A_base")[..., 3:]] * 4), q + [0, .004], a * .30)
        if f >= 86: x = hand(x, f, "H02", 8, R1, .86, lambda g: K(g, (86, -16), (89, -9), (93, -11), (101, -14)), day_look2, alpha=go)
    return x
# ------------------------------------------------------------------ the desk
HP = np.float32([(.655, .795), (.765, .785), (.872, .905), (.725, .925)])      # where the phone lies in the plate
@functools.lru_cache(None)
def desk_parts():
    k = cv2.resize(cv2.imread(A + "stills/K01.png").astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LANCZOS4); hole = np.zeros((H, W), np.uint8); pts = HP * [W, H]; c = pts.mean(0); cv2.fillConvexPoly(hole, np.int32((pts - c) * 1.22 + c), 255); hole = cv2.dilate(hole, np.ones((31, 31), np.uint8)); sm = cv2.resize(k, (270, 480), interpolation=cv2.INTER_AREA); fill = cv2.inpaint((np.clip(sm, 0, 1) * 255).astype(np.uint8), cv2.resize(hole, (270, 480), interpolation=cv2.INTER_NEAREST), 6, cv2.INPAINT_TELEA); fill = cv2.resize(cv2.GaussianBlur(fill.astype(np.float32) / 255, (0, 0), 5), (W, H)); r = np.random.default_rng(5); fill = fill + (r.normal(0, 1, (H, W, 1)) * .008).astype(np.float32); m = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 9)[..., None]; clean = k * (1 - m) + fill * m
    pm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(pm, np.int32((pts - c) * 1.05 + c), 255); pm = cv2.GaussianBlur(cv2.erode(pm, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 5); ph = np.clip(k * 1.9 + np.array([.030, .020, .016], np.float32) + .10 * blob(.745, .825, .05, .018)[..., None] * np.array([1, .85, .75], np.float32), 0, 1); return clean, np.dstack([ph * pm[..., None], pm]).astype(np.float32)
@functools.lru_cache(None)
def desk_base():
    """The room: a dark mat fading to black at its near edge, softly out of focus, blue strip light at the right. The monitor bar is painted out."""
    x, _ = desk_parts(); x = x.copy(); y0, y1 = int(.292 * H), int(.338 * H); t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]; x[y0:y1] = x[y0 - 6:y0 - 2].mean(0) * (1 - t) + x[y1 + 2:y1 + 6].mean(0) * t; x = x * (1 - .5 * blob(.5, .372, .40, .05, 4.))[..., None]
    mat = smooth((Yn - .68) / .08); x = x * (1 + 1.15 * mat[..., None]) + (mat * .012)[..., None]; keys = blob(.12, .76, .20, .07, 4.); x = x * (1 - .50 * keys)[..., None]; x = x * (1 - .85 * blob(.52, .650, .16, .030, 4.))[..., None]; x = cv2.GaussianBlur(x, (0, 0), 3.4); g = x.mean(2, keepdims=True); x = x * (1 - .8 * mat[..., None]) + g * np.array([1.06, 1., .98], np.float32) * .8 * mat[..., None]
    x = x * (lerp(1., .66, mat) * lerp(1., .06, smooth((Yn - (.845 + .02 * Xn)) / .055)))[..., None]; led = blob(.992, .485, .016, .085, 4.); halo = blob(1.0, .49, .10, .16); x = scr(x, led[..., None] * np.array([1.0, .16, .20], np.float32) * .85 + halo[..., None] * np.array([.30, .05, .07], np.float32) * .75); x = x * (1 - .55 * smooth((.24 - Yn) / .24))[..., None]
    wall = smooth((Yn - .015) / .05) * (1 - smooth((Yn - .27) / .05)) * smooth((Xn - .13) / .02) * (.75 + .25 * smooth((Xn - .55) / .4)); return x + (wall * .026)[..., None] * np.array([1.05, 1., 1.], np.float32)
MQ = rect(.196, .381, .853, .590, .008)      # plate coordinates: cam_desk lifts the room by about 4%
def bar_light(f):
    """The lamp bar on top of the real monitor: round, drooping ends; it sinks slowly behind the floating panel."""
    dy = K(f, (240, 1), (300, 10), (400, 21), (418, 23), (422, 32), (426, 34), (440, 38), (460, 43)); x, y = (Xn - .5535) * W, Yn * H - 661.6 - dy; u = np.abs(x) / 300; d = np.hypot(np.maximum(np.abs(x) - 293, 0), np.maximum(np.abs(y - 5 * np.clip((u - .84) / .16, 0, 1)**2) - 2.5, 0)) - 7.5
    return cv2.GaussianBlur(smooth(.5 - d / 5).astype(np.float32), (0, 0), 1.2) * (.93 + .07 * np.cos(9 * x / 300)) * K(f, (230, .53), (418, .53), (422, .45)) + .04 * blob(.554, .345 + dy / H, .30, .016)
def desk(f, mon=0.):
    x = desk_base()
    if mon > 0:   # the real screen behind the floating one
        c = put(put(put(blank(800, 500), bd("B_base")), bd("B_tl2")), bd("B_list")); c = cv2.GaussianBlur(c, (0, 0), 9); x = blit(x, np.dstack([c[..., :3] * .34 * mon, c[..., 3:] * .3 * mon]), MQ); e = (np.exp(-((Yn - .3815) / .0022)**2) + np.exp(-((Yn - .5905) / .0022)**2)) * (np.abs(Xn - .525) < .328); x = scr(x, cv2.GaussianBlur(e.astype(np.float32), (0, 0), 3)[..., None] * np.array([.75, .12, .38], np.float32) * mon); x = scr(x, bar_light(f)[..., None] * np.array([.98, 1., 1.], np.float32) * mon); r = np.random.default_rng(8); d = np.zeros((H, W, 3), np.float32)
        for i in range(24): cv2.circle(d, (int((.345 + i * .0185) * W), int(.5885 * H)), 7, tuple(float(q) for q in r.choice([[.9, .8, .7], [.9, .5, .2], [.4, .8, .4], [.3, .4, .9], [.8, .8, .3], [.8, .4, .8]])), -1, cv2.LINE_AA)
        x = scr(x, cv2.GaussianBlur(d, (0, 0), 4) * .55 * mon)
    return x
def cam_desk(f): return M(1.035, .5, .6, rot=wob(f, 11, .10), dx=wob(f, 12, .0016), dy=-.030 + wob(f, 13, .0012))
def fl(f, seed): return np.float32([wob(f, seed, .0014), wob(f, seed + 1, .0010)])     # the panels float a little against the room
# ------------------------------------------------------------------ panel A: the assistant
QA = np.float32([(.134, .286), (.921, .285), (.916, .640), (.137, .641)]); P1 = "Place this Skyline on a frozen lake and then build the clips of this car with push in camera movement into the timeline"
@functools.lru_cache(None)
def sheet_mask():
    m = np.zeros((int(690 * SC), int(860 * SC)), np.uint8); x0, y0, x1, y1, r = [int(v * SC) for v in (64, 2, 782, 562, 54)]; cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1); [cv2.circle(m, p, r, 255, -1, cv2.LINE_AA) for p in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r))]; return (cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.) * np.clip(bd("A_base")[..., 3] * 1.2, 0, 1))[..., None]
def panel_a(f):
    c = bd("A_base").copy(); base = lin(f, (96, 0), (98.5, .7), (101, 1)) if f < 101 else 1.; dim = lin(f, (128, 1), (131, .10), (154.5, .10), (156, 1)) if 128 < f < 156 else 1.
    if f >= 160 or f < 156:
        c = put(c, bd("A_thumbs"), a=base * dim); c = put(c, bd("A_head"), a=max(base, .85 * (f >= 95)) * dim); ip = bd("A_input"); k = lin(f, (167, 0), (169, .34), (171, .66), (172, .86), (173, .72), (175, .42), (177, .08), (178, 0)); g = 1 + .115 * lin(f, (167, 0), (169.5, .8), (172, 1), (175, .45), (178, 0)); c = put(c, flashL(ip, k), 430 * (1 - g), 418 * (1 - g), g, a=base * dim); c = put(c, bd("A_foot"), a=base * dim)
        n = int(round(lin(f, (179, 0), (213.5, len(P1))))) if f >= 179 else 0; c = put(c, bd("A_hint") if n == 0 else text(P1[:n], 21, 660, 860, 690, 84, 370, 1.14, caret=(f // 8) % 2 == 0 or n < len(P1)), a=base * dim * (1 - clamp(k * 1.6)))
    if f >= 157: y = lin(f, (184, 0), (194, -52), (199, -70)); a = lin(f, (157, .3), (161, 1), (191, 1), (199, 0)); c = put(c, bd("A_inst" if f < 169 else "A_inst2"), 0, y, a=a)
    if 105 <= f < 131:   # the chip slides in, gets pinched and opens
        x = K(f, (105, -190), (106, -120), (107, -62), (108, -34), (110, -12), (112, 0), (118, 10), (122, 22), (126, 18), (131, 4)); k = lin(f, (105, .22), (109, .16), (111, 0), (122.5, 0), (124, .42), (126, .92), (127, .80), (128, .5), (130, .2)); a = lin(f, (105, .3), (107, .75), (109, 1), (127, 1), (128, .75), (130.5, 0)); g = 1 + .06 * lin(f, (122, 0), (126, 1), (130, 1.5)); c = put(c, flashL(bd("chip"), k), x - 155 * (g - 1), 158 - 60 * (g - 1), g, a=a)
    if 127 <= f < 160:
        t = out(seg(f, 127, 134)); a = t * lin(f, (143.5, 1), (146, .75), (150, .52), (156, .45), (159, 0)); g = .55 + .45 * t if f < 144 else lin(f, (144, 1), (150, .86)); X, Y = 192 + (1 - t) * 60 + lin(f, (143, 0), (150, -92)), 78 + (1 - t) * 40; pg = put(blank(490, 416), bd("page")); pg = put(pg, bd("copy"), 326, 354, a=1.); k = pick({140: .28, 141: .56, 142: .85, 143: .84, 144: .66, 145: .47, 146: .30, 147: .13}, f); c = put(c, flashL(pg, k), X, Y, g, a=a); c = put(c, bd("pill"), lerp(330, 246, t), lerp(26, 2, t), .72 + .28 * t, a=lin(f, (128, 0), (132, 1), (157, 1), (159.5, 0)))
    if 143 <= f < 160:
        t = out(seg(f, 143, 150)); a = lin(f, (143, 0), (146, .7), (149, 1), (157, 1), (159.5, 0)); PT = "Set up the R34 Studio video editor for yourself, so we can edit videos on a professional timeline together. 1. Open the setup guide"; n = int(lin(f, (144, 0), (155, len(PT)))); pc = put(blank(430, 176), bd("pcard")); pc = put(pc, text(PT[:n], 17.5, 385, 430, 176, 22, 20, 1.20)) if n else pc; c = put(c, pc, lerp(300, 338, t), lerp(176, 160, t), .9 + .1 * t, a=a); c = put(c, bd("logo"), lerp(226, 296, t), lerp(78, 98, t), lerp(.62, .86, t), a=lin(f, (142.5, 0), (145, 1), (157, 1), (159.5, 0)))
    k = pick({155: .39, 156: .87, 157: .73, 158: .475, 159: .275, 160: .135, 161: .04}, f)
    if k: m = sheet_mask(); c = c * (1 - m) + flashL(c, k) * m
    k = pick({224: .42, 225: .73, 226: .83, 227: .80, 228: .74, 229: .6}, f); return flashL(c, k) if k else c
# ------------------------------------------------------------------ keyboard
ROWS = [("QWERTYUIOP", .137, .0895, .6655, 0), ("ASDFGHJKL", .172, .0915, .7085, 0), ("ZXCVBNM", .262, .0950, .7545, 0)]; KEYS = {}
for r_, (ks, x0_, dx_, y_, _) in enumerate(ROWS): KEYS.update({k: (x0_ + i * dx_, y_, r_) for i, k in enumerate(ks)})
PRESS = {178: "V", 182: "E", 185: "L", 188: "T", 191: "K", 196: "I", 199: "R", 202: "F", 205: "O", 209: "N", 212: "M", 314: "A", 317: "D", 320: "J", 323: "U", 327: "S", 330: "T", 333: "C", 336: "L", 339: "I", 342: "P", 347: "B", 353: "E", 355: "O"}
def keyboard(x, f):
    a = lin(f, (176, 0), (179, .9), (181, 1), (211, 1), (213, .75), (216, 0)) if f < 260 else lin(f, (312.5, 0), (315, .55), (318, 1), (353, 1), (356, .62), (359, 0)); lift = (1 - a) * .012; L = blank(1, 1); X = np.zeros((420, W, 4), np.float32); y0 = int(.620 * H)
    if a <= 0: return x
    on = {k: 1 - (f - t) / 3.2 for t, k in PRESS.items() if 0 <= f - t < 3.2}
    for k, (cx, cy, r) in KEYS.items():
        for n, al in ((f"key_{k}", 1.), (f"key_{k}_on", on.get(k, 0))):
            if al <= 0: continue
            b = bd(n); s = (.0745 + .0035 * r) * W / b.shape[1] * (1 - .05 * (al if n.endswith("_on") else 0)); sk = (cx - .5) * -.14; m = np.float32([[s, sk * s, (cx * W) - s * b.shape[1] / 2 - sk * s * b.shape[0] / 2], [0, s * 1.02, (cy + lift) * H - y0 - s * b.shape[0] / 2]]); X = over4(X, cv2.warpAffine(cv2.GaussianBlur(b, (0, 0), .8), m, (W, 420), flags=cv2.INTER_LINEAR) * al)
    o = x.copy(); o[y0:y0 + 420] = over(o[y0:y0 + 420], X * a * .92); return o
# ------------------------------------------------------------------ panel B: the editor
QB = np.float32([(.138, .311), (.859, .311), (.874, .574), (.111, .574)])
def panel_b(f):
    c = put(blank(800, 500), bd("B_base")); after = f >= 382; mid = lin(f, (380, 0), (384, 1)); lst = mid; c = put(c, bd("B_list"), a=lst); c = put(c, bd("B_tl1"), a=lin(f, (229, 0), (233, 1)) * (1 - mid)); c = put(c, bd("B_tl2"), a=mid); c = put(c, bd("B_bin1"), a=lin(f, (235, 0), (239, 1)) * (1 - mid)); c = put(c, bd("B_bin2"), a=mid)
    if f >= 281: s = K(f, (281, .10), (282, .15), (283, .20), (284, .262), (286, .272), (300, .268)); c = put(c, bd("file"), (208 if not after else 176) + (1 - s / .268) * 30, 344 - (0 if not after else 12), s, a=1.)
    blk = pick({232: .4, 233: .85, 234: 1., 235: .82, 236: .48, 237: .22, 238: .08}, f)
    if blk: z = blank(800, 500); cv2.rectangle(z, (int(4 * SC), int(302 * SC)), (int(262 * SC), int(494 * SC)), (.72 * blk, .13 * blk, .33 * blk, blk), -1); c = put(c, z * bd("B_base")[..., 3:].clip(0, 1))
    pur = pick({379: .10, 380: .45, 381: .95, 382: .85, 383: .62, 384: .38, 385: .20, 386: .08}, f)
    if pur: z = blank(800, 500); x0 = lin(f, (380, 420), (382, 300), (385, 266)); cv2.rectangle(z, (int(x0 * SC), int(268 * SC)), (int(790 * SC), int(492 * SC)), (.86 * pur, .14 * pur, .40 * pur, pur), -1); z = cv2.GaussianBlur(z, (0, 0), 14); c = put(c, z * bd("B_base")[..., 3:].clip(0, 1) * .85)
    if f < 245: t = lin(f, (228, .25), (230, .75), (232, 1), (238, 1), (240, .55), (244, 0)); s = lerp(.86, 1.0, out(seg(f, 228, 236))) + .01 * seg(f, 236, 244); c = put(c, bd("B_title"), 400 * (1 - s), 152 + 100 * (1 - s), s, a=t)
    c = np.dstack([c[..., :3] + .034 * c[..., 3:] * (1 - np.clip(c[..., :3] * 3, 0, 1)), c[..., 3]]).astype(np.float32); k = pick({278: .18, 279: .515, 280: .825, 281: .42}, f); return flashL(c, k) if k else c
P2 = "adjust clips to the beats of the song"
def bar(f):
    c = bd("bar"); n = 0 if f < 316 else int(round(lin(f, (316, 1), (358, len(P2))))); c = put(c, text(P2[:n], 35, 520, 594, 217, 30, 26, 1.02, caret=n < len(P2) and n > 0)) if n else c; k = pick({307: .24, 308: .64, 309: .93, 310: .71, 311: .46, 312: .225, 368: .39, 369: .79, 370: .85, 371: .61, 372: .385, 373: .14}, f); return flashL(c, k * .95) if k else c
def bar_q(g):
    y = K(g, (228, .558), (230, .562), (240, .565), (294, .565), (296, .545), (298, .475), (300, .428), (302, .412), (304, .406), (374, .406), (378, .416), (384, .428)); s = K(g, (300, 1.), (305, 1.), (306, 1.), (308, .955), (310, .935), (312, .97), (315, 1.), (366, 1.), (369, .955), (371, .95), (376, 1.), (384, 1.)); cx = .4895; return np.float32([(cx - .275 * s, y + .055 * (1 - s)), (cx + .275 * s, y + .055 * (1 - s)), (cx + .2765 * s, y + .0555 + .0565 * s), (cx - .2765 * s, y + .0555 + .0565 * s)])
def tile_q(g):
    """The sound file: slides in, is grabbed, dragged across in the fist, then thrown into the editor."""
    c = (K(g, (252, -.16), (254, -.075), (256, .035), (257, .085), (259, .135), (262, .155), (264, .24), (266, .455), (267, .49), (268, .47), (269, .53), (270, .595), (271, .605), (272, .655), (273, .632), (274, .582), (275, .540), (276, .518), (277, .510), (278, .505), (279, .50)), K(g, (252, .39), (256, .400), (260, .410), (262, .412), (264, .468), (266, .575), (267, .655), (268, .74), (269, .80), (270, .85), (271, .832), (272, .805), (273, .70), (274, .592), (275, .512), (276, .467), (277, .455), (278, .452), (279, .45))); s = K(g, (252, .110), (260, .108), (264, .098), (266, .092), (269, .092), (272, .104), (274, .085), (275, .075), (277, .066), (279, .050)); return np.float32([(c[0] - s, c[1] - s * W / H), (c[0] + s, c[1] - s * W / H), (c[0] + s, c[1] + s * W / H * 1.4), (c[0] - s, c[1] + s * W / H * 1.4)])
# ------------------------------------------------------------------ export, ring, video card
def export(x, f, shift):
    a = lin(f, (386, 0), (388, .30), (390, .62), (392, .9), (394, 1)); s = K(f, (386, .80), (390, .88), (394, .94), (400, 1.0), (409, 1.0), (411, .955), (413, .90), (414, .895), (416, .95), (418, 1.0), (420, .99), (422, .80), (423, .60)); a *= lin(f, (420, 1), (423, 0)); cx, cy = .4985, K(f, (386, .468), (396, .464), (418, .463), (420, .476), (423, .49)); w, h = .2135 * s, .0427 * s; k = pick({410: .15, 411: .41, 412: .66, 413: .91, 414: .73, 415: .39, 416: .05}, f); return blit(x, flashL(bd("export"), k * .85), rect(cx - w, cy - h, cx + w, cy + h) + shift, a)
@functools.lru_cache(maxsize=4)
def ring(pct):
    n = 900; im = np.zeros((n, n), np.float32); g = np.zeros((n, n), np.float32); c = (n // 2, 520); cv2.circle(g, c, 300, .44, 34, cv2.LINE_AA); cv2.ellipse(im, c, (300, 300), -90, 0, 3.6 * pct, 1., 34, cv2.LINE_AA); v = np.maximum(g, im); L = np.dstack([v * .97, v * .97, v * .97, v]); t = Image.new("L", (n, n)); d = ImageDraw.Draw(t); ft = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 150, index=7); s = f"{int(pct)}%"; d.text(((n - d.textlength(s, font=ft)) / 2, 0), s, font=ft, fill=255); t = np.asarray(t).astype(np.float32)[..., None] / 255; return over4(L, np.dstack([t * .97] * 3 + [t])).astype(np.float32)
@functools.lru_cache(None)
def vid():
    im = cv2.resize(cv2.imread(A + "stills/N01.png").astype(np.float32) / 255, (720, 1280), interpolation=cv2.INTER_AREA); a = np.zeros((1280, 720), np.uint8); r = 52; cv2.rectangle(a, (r, 2), (720 - r, 1277), 255, -1); cv2.rectangle(a, (2, r), (717, 1280 - r), 255, -1); [cv2.circle(a, p, r - 2, 255, -1, cv2.LINE_AA) for p in ((r, r), (720 - r, r), (r, 1280 - r), (720 - r, 1280 - r))]; d = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5); e = (np.exp(-(d / 7)**1.6) * .85)[..., None]; im = im * (1 - e) + np.array([.95, .30, .42], np.float32) * e; al = cv2.GaussianBlur(a.astype(np.float32) / 255, (0, 0), .8); return np.dstack([im * al[..., None], al]).astype(np.float32)
def vid_q(g): x0, y0, x1, y1 = [K(g, *z) for z in (((462.5, .47), (463, .455), (464, .365), (465, .292), (466, .272), (468, .272), (470, .300), (472, .306), (474, .302), (476, .296), (480, .286), (482, .255), (483, .215), (484, .150), (484.5, .10)), ((462.5, .38), (463, .345), (464, .260), (465, .190), (466, .166), (468, .166), (470, .196), (472, .205), (474, .200), (476, .191), (480, .184), (482, .160), (483, .130), (484, .080), (484.5, .04)), ((462.5, .53), (463, .555), (464, .645), (465, .712), (466, .742), (468, .742), (470, .712), (472, .705), (474, .710), (476, .716), (480, .730), (482, .768), (483, .812), (484, .880), (484.5, .93)), ((462.5, .43), (463, .475), (464, .548), (465, .605), (466, .632), (468, .632), (470, .600), (472, .593), (474, .598), (476, .606), (480, .620), (482, .670), (483, .730), (484, .815), (484.5, .87)))]; return np.float32([(x0 - .006, y0), (x1 - .012, y0 + .002), (x1 + .012, y1), (x0 + .010, y1 + .003)])
# ------------------------------------------------------------------ hands over the desk: fingertip tracks
RT = path((102, (0.53, 0.7)), (104, (0.575, 0.715)), (106, (0.63, 0.735)), (108, (0.685, 0.752)), (110, (0.725, 0.765)), (112, (0.745, 0.765)), (114, (0.72, 0.75)), (116, (0.68, 0.722)), (118, (0.632, 0.697)), (120, (0.602, 0.682)), (124, (0.586, 0.676)), (126, (0.578, 0.67)), (129, (0.6, 0.628)), (132, (0.655, 0.562)), (134, (0.688, 0.445)), (136, (0.632, 0.382)), (138, (0.562, 0.382)), (140, (0.572, 0.432)), (142, (0.571, 0.43)), (144, (0.54, 0.462)), (147, (0.54, 0.54)), (150, (0.547, 0.638)), (152, (0.55, 0.68)), (154, (0.556, 0.712)), (156, (0.57, 0.742)), (158, (0.576, 0.752)), (160, (0.578, 0.738)), (163, (0.59, 0.645)), (164, (0.602, 0.612)), (165, (0.62, 0.556)), (166, (0.6, 0.511)), (167, (0.542, 0.432)), (168, (0.521, 0.399)), (170, (0.52, 0.421)), (172, (0.493, 0.459)), (174, (0.505, 0.528)), (176, (0.51, 0.59)), (178, (0.53, 0.64)), (211, (0.55, 0.64)), (212.5, (0.548, 0.602)), (214, (0.555, 0.548)), (216, (0.602, 0.49)), (218, (0.655, 0.428)), (220, (0.692, 0.383)), (222, (0.68, 0.36)), (223, (0.632, 0.366)), (224, (0.584, 0.379)), (226, (0.58, 0.405)), (228, (0.56, 0.416)), (229, (0.545, 0.446)), (230, (0.527, 0.488)), (231, (0.526, 0.53)), (232, (0.53, 0.572)), (234, (0.545, 0.655)), (236, (0.545, 0.738)), (237, (0.55, 0.748)), (240, (0.57, 0.755)), (248, (0.57, 0.735)), (250, (0.54, 0.712)), (252, (0.505, 0.61)), (254, (0.415, 0.48)), (256, (0.27, 0.385)), (257, (0.2, 0.362)), (259, (0.115, 0.366)), (261, (0.095, 0.385)), (263, (0.125, 0.42)), (265, (0.205, 0.48)), (267, (0.325, 0.58)), (269, (0.5, 0.705)), (271, (0.66, 0.775)), (272.5, (0.712, 0.78)), (273, (0.695, 0.748)), (274, (0.652, 0.69)), (275, (0.615, 0.598)), (276, (0.565, 0.522)), (277, (0.562, 0.462)), (278, (0.598, 0.452)), (279, (0.592, 0.456)), (280, (0.567, 0.468)), (282, (0.54, 0.505)), (284, (0.522, 0.55)), (286, (0.512, 0.61)), (289, (0.505, 0.682)), (292, (0.52, 0.752)), (295, (0.545, 0.776)), (300, (0.56, 0.765)), (302, (0.598, 0.685)), (304, (0.635, 0.58)), (306, (0.622, 0.478)), (307.5, (0.602, 0.461)), (309, (0.6, 0.462)), (311, (0.592, 0.49)), (313, (0.59, 0.56)), (316, (0.595, 0.64)))
RT2 = path((354, (0.6, 0.64)), (356, (0.625, 0.612)), (358, (0.67, 0.555)), (360, (0.722, 0.497)), (361, (0.732, 0.477)), (362, (0.722, 0.44)), (363, (0.7, 0.41)), (364, (0.645, 0.385)), (365, (0.582, 0.376)), (366, (0.567, 0.396)), (367, (0.56, 0.421)), (369, (0.552, 0.405)), (371, (0.532, 0.403)), (373, (0.508, 0.428)), (375, (0.508, 0.471)), (377, (0.51, 0.525)), (379, (0.512, 0.575)), (381, (0.507, 0.62)), (383, (0.502, 0.65)), (386, (0.5, 0.668)), (392, (0.5, 0.66)), (396, (0.496, 0.645)), (400, (0.497, 0.588)), (403, (0.512, 0.525)), (406, (0.53, 0.49)), (409, (0.54, 0.474)), (411, (0.54, 0.47)), (415, (0.54, 0.473)), (418, (0.531, 0.486)), (421, (0.522, 0.52)), (424, (0.52, 0.547)), (428, (0.511, 0.6)), (434, (0.504, 0.665)), (440, (0.503, 0.7)), (446, (0.488, 0.7)), (452, (0.474, 0.664)), (458, (0.481, 0.59)), (462, (0.48, 0.545)), (464, (0.47, 0.512)), (466, (0.46, 0.495)), (468, (0.445, 0.474)), (470, (0.425, 0.449)), (471, (0.428, 0.441)), (473, (0.452, 0.458)), (474, (0.5, 0.474)), (476, (0.545, 0.432)), (478, (0.608, 0.368)), (480, (0.664, 0.318)), (482, (0.725, 0.3)), (483, (0.772, 0.312)), (484, (0.83, 0.345)), (485, (0.9, 0.39)))
LT = path((102, (.470, .690)), (104, (.440, .725)), (107, (.42, .765)), (110, (.43, .775)), (112, (.455, .755)), (113, (.455, .715)), (114, (.430, .655)), (116, (.325, .530)), (118, (.195, .400)), (120, (.105, .315)), (122, (.130, .338)), (124, (.200, .352)), (126, (.262, .370)), (128, (.305, .425)), (130, (.340, .490)), (132, (.362, .528)), (135, (.385, .562)), (142, (.396, .586)), (146, (.406, .630)), (150, (.436, .684)), (154, (.470, .712)), (158, (.462, .758)), (162, (.448, .785)), (168, (.440, .800)), (178, (.44, .800)), (214, (.44, .790)), (218, (.450, .802)), (250, (.452, .815)), (286, (.450, .815)), (292, (.450, .800)), (300, (.462, .765)), (311, (.470, .770)), (316, (.47, .775)), (356, (.43, .77)), (360, (.432, .778)), (372, (.440, .785)), (379, (.462, .768)), (386, (.460, .752)), (400, (.455, .748)), (440, (.462, .742)), (470, (.462, .752)), (485, (.462, .755)))
LR = lambda g: K(g, (102, -4), (112, 0), (114, 4), (116, 8), (118, 12), (120, 14), (126, 11), (130, 7), (135, 5), (142, 4), (150, 2), (156, 0), (484, 0))
Z = lambda *k: (lambda g: K(g, *k)); V = lambda *k: (lambda g: lin(g, *k))
TYPE = ((178, 212), (316, 357))
def typing(g, w=6.): return max(float(smooth((g - a) / w + .5) * (1 - smooth((g - b) / w + .5))) for a, b in TYPE)
UP = lambda g: K(g, (176, .055), (179, .020), (182, .004), (187, 0), (208, 0), (212, .006), (216, .030)) if g < 260 else K(g, (314, .055), (317, .020), (320, .004), (324, 0), (350, 0), (354, .006), (358, .030))
TP = lambda f: lin(f, (177, 12), (214, 66)) if f < 260 else lin(f, (315, 65), (356, 118))
def bob(g, h):
    """Shift (x, y) and tilt of a typing hand: the forearm moves with every stroke, not only the fingers."""
    d = _rides()["typing"][h]; t = sorted(map(int, d)); return [float(np.interp(g, t, [d[str(k)][c] for k in t], 0., 0.)) for c in range(3)]
def track(n, ox, own, f):
    """Fingertip track of one hand. Near the keyboard it eases between its own track and its place over the keys, so a change of pose never jumps."""
    u, v = tip(n, int(round(TP(f))))
    def t(g):
        k = typing(g); a = own(g)
        if k == 0: return a
        b = bob(g, n[-1]); return lerp(a[0], u + ox, k) + b[0], lerp(a[1], v + .070 + UP(g), k) + b[1]
    return t
RH = [      # right hand: from, to, clip, clip frame, size, tilt, shadow
 (90, 138, "H02", V((102, 20), (110, 18), (114, 8), (138, 2)), Z((102, .84), (126, .84), (136, .94)), Z((102, 14), (110, 4), (118, 2), (130, -10), (136, -18), (138, -14)), .5),
 (138, 149, "K02_R", V((138, 6), (149, 16)), .98, Z((138, 0), (142, 8), (149, 4)), .4),
 (149, 164, "H02", V((149, 2), (164, 12)), .84, Z((149, 2), (156, 8), (164, -6)), .5),
 (164, 178, "K02_R", V((164, 2), (178, 16)), .98, Z((164, -8), (170, 10), (178, 6)), .4),
 (178, 213, "K03_R", TP, 1.0, lambda g: -bob(g, "R")[2], .55),
 (213, 236, "K02_R", V((212, 4), (236, 16)), Z((214, 1.0), (219, 1.12), (228, 1.12), (234, 1.0), (236, .98)), Z((212, 14), (216, 9), (218, 2), (220, -3), (222, -3), (224, 1), (228, 1), (230, 8), (232, 14), (236, 20)), .4),
 (236, 279, "H02", V((236, 12), (244, 8), (252, 0), (258, 2), (259, 10), (260, 28), (261, 52), (262, 72), (263, 84), (265, 94), (272, 106), (273, 100), (274, 78), (275, 62), (276, 44), (278, 14)), Z((236, .84), (252, .90), (260, 1.02), (263, 1.02), (269, 1.10), (272, 1.12), (274, 1.05), (276, .96), (279, .92)), Z((236, 8), (250, 4), (254, 2), (258, 10), (263, 13), (267, 4), (272, -8), (274, -11), (276, -17), (279, -22)), .5),
 (279, 288, "K02_R", V((278, 16), (287, 8)), .98, Z((276, -6), (280, 6), (287, 10)), .4),
 (288, 303, "H02", V((287, 10), (292, 22), (300, 23), (303, 12)), .84, Z((287, 8), (295, 10), (303, -4)), .5),
 (303, 316, "K02_R", V((303, 4), (316, 20)), .98, Z((303, -8), (308, 8), (316, 6)), .4),
 (316, 357, "K03_R", TP, 1.0, lambda g: -bob(g, "R")[2], .55),
 (357, 478, "K02_R", V((356, 80), (376, 94), (400, 106), (412, 110), (430, 118), (470, 138)), .98, Z((356, -4), (366, 2), (380, 10), (392, 8), (411, 6), (430, 10), (446, 12), (462, 4), (471, 6), (477, 2)), .45),
 (478, 487, "H02", V((477, 6), (481, 20), (485, 34)), .86, Z((477, 2), (482, -2), (485, -6)), .3)]
LP = V((102, 84), (156, 84), (160, 96), (178, 100), (214, 96), (240, 104), (290, 112), (312, 108), (356, 100), (380, 108), (420, 114), (484, 114))
LH = [(90, 178, "K02_L", LP, 1.0, LR, .55), (178, 213, "K03_L", TP, 1.0, lambda g: -bob(g, "L")[2], .55), (213, 316, "K02_L", LP, 1.0, LR, .55), (316, 357, "K03_L", TP, 1.0, lambda g: -bob(g, "L")[2], .55), (357, 487, "K02_L", LP, 1.0, LR, .55)]
def raised(f):
    """The arm lifted in front of the panel is lit from behind and above: bright back of the hand, fingers falling into shade."""
    k, q = lin(f, (250, 0), (254, 1), (269, 1), (274, 0)), lin(f, (215, 0), (219, 1), (230, 1), (235, 0)); x0 = RT(f)[0]
    if q > 0: return lambda c, a, n: np.clip(shade_skin(desk_look(c, a, n), lerp(1., .60 + .42 * smooth((Xn - x0 + .02) / .20), q)), 0, 1)
    return desk_look if k <= 0 else (lambda c, a, n: np.clip(shade_skin(desk_look(c, a, n), lerp(1., .30 + .72 * smooth((Xn - x0 + .01) / .17), k)), 0, 1))
def mixhands(x, f, segs, path, look=desk_look):
    """A change of clip takes one frame: the new pose is already solid, the old one is a faint trail behind it. Both share the fingertip, so it reads as a quick gesture."""
    for a, b, n, p, s, r, sh in segs:
        if a <= f < b: q = 4. if f == a and a > 102 else 0.; al_ = 1.
        elif f == b and b < 486: q = 11.; al_ = .38
        else: continue
        c, al = layer(f, n, p(f), path, s, r, look)
        if q: z = cv2.GaussianBlur(np.dstack([c, al]), (0, 0), q) * al_; c, al = z[..., :3], z[..., 3]
        x = lay(x, c, al, sh)
    return x
def hands(x, f):
    x = mixhands(x, f, LH, track("K03_L", -.012, LT, f)); return mixhands(x, f, RH, track("K03_R", .012, RT if f < 330 else RT2, f), raised(f))
def desk_phone(x, f):
    """The phone in the hand until frame 110, then on the mat."""
    _, L = desk_parts(); c = HP.mean(0); t = lambda g: K(g, (101, 0), (103, .10), (106, .55), (108, .86), (110, 1.), (112, 1.)); m = lambda g: M(1 + .12 * (1 - t(g)), c[0], c[1], rot=lerp(-20, 27, t(g)), dx=lerp(.585 - c[0], -.029, t(g)), dy=lerp(.775 - c[1], -.040, t(g))); n = 8 if f < 110 else 1; acc = 0
    for g in times(f, .6, n): acc = acc + cv2.warpAffine(L, m(g).astype(np.float32), (W, H))
    return over(x, acc / n)
def scene_c(f, own=True):
    mon = lin(f, (226, 0), (232, 1)); x = desk(f, mon); x = desk_phone(x, f); x = warp(x, cam_desk(f)); s = fl(f, 20)
    if f <= 229:
        t = clamp((f - 226) / 3.); q = QA * (1 - t) + (QB + [0, .012]) * t if f > 226 else QA; a = lin(f, (94, 0), (96, .35), (99, .8), (101, 1), (226, 1), (227, .95), (228, .74), (229, .55), (230, 0)) if f > 101 else 1.; x = blit(x, panel_a(f), q + s, a)
    if 227 <= f < 424:
        d = K(f, (227, .030), (230, .016), (234, .003), (238, 0), (419, 0), (421, .006), (424, .03)); q = QB * (1 - d * 1.2) + np.float32([.4925, .455]) * d * 1.2 + [0, d * .35]; x = blit(x, panel_b(f), q + s, lin(f, (226, 0), (227, .10), (228, .30), (229, .62), (230, .9), (231, 1), (419, 1), (421, .85), (423, .12), (424, 0)))
    if 228 <= f < 386: a = lin(f, (227, 0), (230, .9), (232, 1), (379, 1), (381, .75), (383, .30), (385, 0)); L = bar(f); L = L if f < 381 else cv2.GaussianBlur(L, (0, 0), (f - 380) * 1.6); x = blit(x, L, lambda g: bar_q(g) + s, a, f=f)
    if f >= 176 and f < 217 or 312 < f < 360: x = keyboard(x, f)
    if 252 <= f < 280: x = blit(x, bd("file"), tile_q, lin(f, (252, .6), (255, 1), (277, 1), (279, .25), (280, 0)), f=f, shutter=.7)
    if 386 <= f < 424: x = export(x, f, s)
    if 421 < f < 464:
        pct = min(100, int(13 + (f - 424) * 2.38)); a = lin(f, (421.5, 0), (424, 1), (462, 1), (463.5, .35), (464, 0)); w = .165; x = blit(x, ring(max(pct, 4)), rect(.497 - w, .445 - (520 / 900) * 2 * w * W / H, .497 + w, .445 + (380 / 900) * 2 * w * W / H) + s, a)
    if f >= 463:
        L = vid(); k = pick({470: .18, 471: .72, 472: 1., 473: .90, 474: .66, 475: .34, 476: .08}, f); q = vid_q(f); pz = pick({463: .5, 464: .35, 465: .2, 482: .03, 483: .06, 484: .12}, f); x = glow(x, q, (1.0, .22, .42), .20 + .62 * k, 40 + 60 * k); L = tintL(L, k * .94, (1.0, .10, .30), .50, .22) if k else L
        if pz: h, w = L.shape[:2]; L = np.mean([cv2.warpAffine(L, np.float32([[1 + pz * u, 0, -w / 2 * pz * u], [0, 1 + pz * u, -h * .56 * pz * u]]), (w, h)) for u in np.linspace(-.5, .5, 9)], 0)
        x = blit(x, L, vid_q, pick({463: .55, 464: .92}, f) or 1., f=f, shutter=.5)
    return hands(x, f) if own else x
# ------------------------------------------------------------------ joins and finish
def split(x, k):
    """Colour split that grows towards the edges while the street turns into the desk."""
    m = lambda z: M(1 + z, .5, .5).astype(np.float32); return np.dstack([cv2.warpAffine(x[..., i], m(z), (W, H), borderMode=cv2.BORDER_REFLECT_101) for i, z in ((0, k), (1, 0.), (2, -k))])
def finish(x, f, day):
    if day: g = cv2.GaussianBlur(RNG.normal(0, 1, (H, W, 3)).astype(np.float32), (0, 0), .8) * .011; x = np.clip(sharpen(x, .35, 1.3) + g, 0, 1)
    else: x = vignette(x, .10); x = np.clip(x + RNG.normal(0, 1, (H, W, 1)).astype(np.float32) * .0065, 0, 1)
    return x
def render(f):
    if f < 37: return finish(scene_a(f), f, True)
    if f < 94: return finish(scene_b(f), f, True)
    if f < 102:
        k = pick({96: .01, 97: .05, 98: .10, 99: .16, 100: .29, 101: .70}, f); kh = pick({94: .05, 95: .16, 96: .36, 97: .62, 98: .80, 99: .92, 100: 1., 101: 1.}, f); a = split(scene_b(f), pick({94: .003, 95: .007, 96: .010, 97: .012, 98: .014, 99: .013, 100: .010, 101: .006}, f)); g = max(f, 100.9) if f >= 100 else 101; b = scene_c(g); m = cv2.GaussianBlur(smooth((np.abs(b - scene_c(g, False)).max(2) - .012) / .05).astype(np.float32), (0, 0), 1.2)[..., None]      # m: the hands at the desk, there before the room is
        k = k + (kh - k) * m; x = a * (1 - k) + b * k; pa = pick({94: .05, 95: .2, 96: .5, 97: .78, 98: .9, 99: .92, 100: .75, 101: .32}, f); e = bd("A_base"); ed = np.dstack([np.clip(e[..., :3] - e[..., 3:] * .13, 0, 1), np.clip(e[..., :3].max(2) - .13, 0, 1)]).astype(np.float32); x = blit(x, over4(ed, bd("A_head")), QA, pa); return finish(x, f, False)
    return finish(scene_c(f), f, False)
