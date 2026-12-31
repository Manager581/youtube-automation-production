"""Clear ice chips: broken outline, flat facets, dark refraction inside, bright edges and a few hard glints.
Writes 48 RGBA sprites (240 px) to assets/gtr_remake/ui/crystal/, and 40 rounded, frosted lumps to ui/pebble/."""
import os, cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/gtr_remake/ui/crystal/"); os.makedirs(OUT, exist_ok=True); N = 240; n = 480
yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X, Y = xx / n - .5, yy / n - .5; cub = lambda r, k: cv2.resize(r.random((k, k)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); gb = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); sm = lambda t: np.clip(t, 0, 1)**2 * (3 - 2 * np.clip(t, 0, 1))
def chip(seed):
    r = np.random.default_rng(seed); m = np.zeros((n, n), np.uint8); asp = r.uniform(.45, 1.0); rot = r.uniform(0, np.pi)
    for j in range(1 if r.random() < .7 else 2):
        k = r.integers(6, 11); t = np.sort(r.random(k)) * 2 * np.pi; rad = r.uniform(.24, .42, k) * (1 if j == 0 else .62); o = (0, 0) if j == 0 else r.uniform(-.13, .13, 2); x, y = np.cos(t) * rad + o[0], np.sin(t) * rad * asp + o[1]; c, s = np.cos(rot), np.sin(rot); cv2.fillPoly(m, [cv2.convexHull(np.int32(np.c_[(x * c - y * s + .5) * n, (x * s + y * c + .5) * n]))], 255)
    f = gb(m.astype(np.float32) / 255, 9) + (cub(r, 22) - .5) * .08; a = sm((f - .46) / .10); d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5) / n; big = cub(r, 4) - .5; mid = cub(r, 11) - .5; fine = cub(r, 50) - .5
    fac = np.zeros((n, n), np.float32); ridge = np.zeros((n, n), np.float32)      # facets: every cut plane changes the tone, and its edge catches light
    for _ in range(r.integers(4, 7)): th = r.uniform(0, 2 * np.pi); q = (X * np.cos(th) + Y * np.sin(th)) - r.uniform(-.16, .20) + mid * .02; fac += sm(q / .010 + .5) * r.normal(0, .14); ridge += np.exp(-(q / .006)**2) * r.uniform(0, .5)
    side = r.uniform(0, 2 * np.pi); lit = sm((np.cos(np.arctan2(Y, X) - side) + .10 + mid) / .8); rim = np.exp(-(d / .016)**1.6); inner = np.exp(-((d - .040) / .022)**2)
    v = .52 + .26 * big + .14 * mid + .06 * fine + fac + ridge * .5 + rim * (.12 + .62 * lit) - inner * .20 * (1 - lit * .6) + .10 * lit
    for _ in range(r.integers(2, 5)): px, py = r.uniform(-.2, .2, 2); th = r.uniform(0, np.pi); u, w = (X - px) * np.cos(th) + (Y - py) * np.sin(th), -(X - px) * np.sin(th) + (Y - py) * np.cos(th); v += .85 * np.exp(-((u / .034)**2 + (w / .010)**2))
    v = np.clip(gb(v, 1.2), .26, 1.10)[..., None]; hot = np.clip((v - .62) / .4, 0, 1); rgb = np.clip(v * (np.array([1.22, 1.02, .90]) * (1 - hot * .75) + np.array([1.05, 1.0, .965]) * hot * .75), 0, 1); al = a * np.clip(.62 + .34 * rim + .60 * (v[..., 0] - .45), .46, 1); o = np.dstack([rgb, al]).astype(np.float32); o[..., :3] *= o[..., 3:]; o = cv2.resize(o, (N, N), interpolation=cv2.INTER_AREA); o[..., :3] /= np.maximum(o[..., 3:], 1e-3); return (np.clip(o, 0, 1) * 255).astype(np.uint8)
def pebble(seed):
    """A lump of frosted ice: rounded outline, pale cloudy body, darker pits, a soft lit side."""
    r = np.random.default_rng(seed); k = r.integers(7, 12); t = np.sort(r.random(k)) * 2 * np.pi; rad = r.uniform(.27, .42, k); asp = r.uniform(.55, 1.0); rot = r.uniform(0, np.pi); x, y = np.cos(t) * rad, np.sin(t) * rad * asp; c, s = np.cos(rot), np.sin(rot); m = np.zeros((n, n), np.uint8); cv2.fillPoly(m, [cv2.convexHull(np.int32(np.c_[(x * c - y * s + .5) * n, (x * s + y * c + .5) * n]))], 255)
    big, mid, fine, pit = cub(r, 4) - .5, cub(r, 10) - .5, cub(r, 44) - .5, cub(r, 26); a = sm((gb(m.astype(np.float32) / 255, 24) + (cub(r, 16) - .5) * .16 + fine * .05 - .44) / .09); d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5) / n; fac = np.zeros((n, n), np.float32)
    for _ in range(3): th = r.uniform(0, 2 * np.pi); q = X * np.cos(th) + Y * np.sin(th) - r.uniform(-.12, .16) + mid * .05; fac += sm(q / .10 + .5) * r.normal(0, .10)
    lit = sm((np.cos(np.arctan2(Y, X) - r.uniform(0, 2 * np.pi)) + .25 + mid) / 1.1); v = .66 + .18 * big + .12 * mid + .05 * fine + fac + .26 * lit * np.exp(-(d / .035)**2) - .22 * np.exp(-((d - .02) / .022)**2) * (1 - lit) - .09 * sm((pit - .80) / .10) + .13 * sm((.10 - pit) / .06)
    v = np.clip(gb(v, 1.6), .22, .98)[..., None]; o = np.dstack([np.clip(v * np.array([1.18, 1.0, .905]), 0, 1), a * np.clip(.80 + .5 * (v[..., 0] - .5), .66, .97)]).astype(np.float32); o[..., :3] *= o[..., 3:]; o = cv2.resize(o, (N, N), interpolation=cv2.INTER_AREA); o[..., :3] /= np.maximum(o[..., 3:], 1e-3); return (np.clip(o, 0, 1) * 255).astype(np.uint8)
if __name__ == "__main__":
    os.makedirs(OUT + "../pebble", exist_ok=True)
    for i in range(40): cv2.imwrite(OUT + f"../pebble/{i:02d}.png", pebble(700 + i))
    for i in range(48): cv2.imwrite(OUT + f"{i:02d}.png", chip(300 + i))
    print("48 chips, 40 lumps")
