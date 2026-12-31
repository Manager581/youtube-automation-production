"""Key the chroma-green hand clips. Writes straight-alpha BGRA frames on a padded canvas (352 px left and right, 520 px below) whose forearms are carried on past
the frame edge along the arm, so a hand can be moved anywhere without a cut-off arm. K02 and K03 are split into left (_L) and right (_R) hands.
usage: keyhands.py CLIP [CLIP..]   ->  output/gtr_remake/cache/keyed/<NAME>/NNN.png"""
import cv2, numpy as np, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../"); PX, PY = 352, 520
DIR = dict(H01=((-.70, .71), (.43, .90)), H02=(None, (.38, .93)), H03=((-.72, .70), None), K02=((-.64, .77), (.48, .88)), K03=((-.36, .93), (.36, .93)))
def key(x):
    x = x.astype(np.float32) / 255; b, g, r = x[..., 0], x[..., 1], x[..., 2]; m = np.maximum(r, b); e = g - m; a = 1 - np.clip(e / .78, 0, 1); a = np.clip((a - .14) / .76, 0, 1); en = e / np.maximum(g, .05); a2 = 1 - np.clip((en - .12) / .42, 0, 1); w = np.clip((g - .12) / .10, 0, 1); a = np.minimum(a, a2 * w + 1 - w)
    bg = np.array([.08, .99, .08], np.float32); al = np.maximum(a, .05)[..., None]; f = np.clip((x - (1 - al) * bg) / al, 0, 1); lim = (f[..., 2] + f[..., 0]) * .5 * 1.03 + .004; f[..., 1] = np.minimum(f[..., 1], lim)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .35).astype(np.uint8)); bad = [i for i in range(1, n) if st[i, 4] < 900]
    if bad: a = a * (1 - cv2.dilate(np.isin(lab, bad).astype(np.uint8), np.ones((5, 5), np.uint8)))
    far = cv2.dilate((np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 900])).astype(np.uint8), np.ones((7, 7), np.uint8)); a = a * far; return f, a, lab, st
def maps(name, w, h):
    yy, xx = np.mgrid[0:h + PY, 0:w + 2 * PX].astype(np.float32); X, Y = xx - PX, yy; L, Rr = DIR[name]; o = []; T = []
    for d in (L, Rr):
        if d is None: o.append(None); T.append(0 * X); continue
        dx, dy = d; ty = np.maximum(0, (Y - (h - 1)) / dy); tx = np.maximum(0, -X / -dx) if dx < 0 else np.maximum(0, (X - (w - 1)) / dx); t = np.maximum(tx, ty); qx, qy = X - t * dx, Y - t * dy; both = L is not None and Rr is not None; wrong = both & (t > 0) & ((qx > w * .46) if dx < 0 else (qx < w * .54)); qx = np.where(wrong, -99, qx); o.append((qx, qy)); T.append(t)
    side = (X < w * .5) if o[0] is not None and o[1] is not None else (np.ones_like(X, bool) if o[0] is not None else np.zeros_like(X, bool)); z = lambda k: np.where(side, o[0][k] if o[0] else 0, o[1][k] if o[1] else 0).astype(np.float32); return z(0), z(1), np.where(side, T[0], T[1]).astype(np.float32)
def calm(y, t):
    """The carried-on forearm repeats the last row of pixels; soften it more the further it goes so it reads as plain skin, not streaks."""
    q = y[..., :3] * y[..., 3:]
    for sg, a, b in ((5, 4, 40), (17, 30, 150)): w = np.clip((t - a) / (b - a), 0, 1)[..., None]; z = cv2.GaussianBlur(np.dstack([q, y[..., 3]]), (0, 0), sg); y = np.dstack([y[..., :3] * (1 - w) + z[..., :3] / np.maximum(z[..., 3:], 1e-3) * w, y[..., 3]]); q = y[..., :3] * y[..., 3:]
    return y
def run(name):
    c = cv2.VideoCapture(R + f"assets/gtr_remake/clips/{name}.mp4"); i = 0; mp = None; split = name in ("K02", "K03"); tags = ["_L", "_R"] if split else [""]
    for t in tags: os.makedirs(R + f"output/gtr_remake/cache/keyed/{name}{t}", exist_ok=True)
    while True:
        ok, x = c.read()
        if not ok: return print(name, i)
        h, w = x.shape[:2]; mp = mp or maps(name, w, h); f, a, lab, st = key(x)
        for t in tags:
            al = a
            if split: keep = [k for k in range(1, len(st)) if st[k, 4] >= 900 and ((st[k, 0] + st[k, 2] / 2 < w * .5) == (t == "_L"))]; al = a * cv2.dilate(np.isin(lab, keep).astype(np.uint8), np.ones((9, 9), np.uint8))
            y = np.dstack([f * al[..., None], al]); y = cv2.remap(y, *mp[:2], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); y[..., :3] /= np.maximum(y[..., 3:], 1e-3); y = calm(y, mp[2]); cv2.imwrite(R + f"output/gtr_remake/cache/keyed/{name}{t}/{i:03d}.png", (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8), [16, 1])
        i += 1
if __name__ == "__main__": [run(n) for n in sys.argv[1:]]
