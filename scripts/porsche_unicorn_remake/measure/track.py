"""track.py [LAYER ...] : where the thing the camera holds on to (wheel hub, crest, a face) stands in every clip frame the film uses. Our own clips only.
Writes assets/porsche_unicorn_remake/measured/track.json -> {layer: {"p": [clip frames], "s": [size], "r": [turn, degrees], "x": [...], "y": [...], "n": [matched points]}}; x, y in frame widths / heights, size and turn against the layer's first clip frame."""
import cv2, json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import savgol_filter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_ + "/.."); import edl
A = H_ + "/../../../assets/porsche_unicorn_remake/"; W, H = 704, 1248; RAD = dict(wide_in=.17, wide_out=.17, wheel=.34, front=.42, right=.36, left=.36, side=.27, door=.6, tail=.42, rear=.2, wheel2=.36, nose=.4, crest=.3, macro=.3, tail2=.42, jeff=.3, unicorn=.36, nose2=.25, whole=.4, haunch=.26, doors=.3, pipes=.4, friends=.4)      # radius of the patch that is followed, in frame widths
SPOTS = dict(left=((.437, .412, .075), (.888, .465, .040), (.740, .583, .070)))      # lamp, crest, plate at the base frame (x, y, half size in frame widths): followed one by one where trees mirrored in the paint slide past and fool the patch
def by_spots(G, base, lo, hi, spots):
    """size, turn and shift from a few small pictures looked for in every frame (least squares over their centres)"""
    c0 = np.array([(x * W, y * H) for x, y, _ in spots]).round().astype(int); h = [int(r * W) for *_, r in spots]; t0 = [G[base][y - q:y + q + 1, x - q:x + q + 1] for (x, y), q in zip(c0, h)]; T = {base: (np.eye(3), 9999)}
    for step in (1, -1):
        c = c0.astype(float); i = base + step
        while lo <= i <= hi:
            score = []
            for n, (q, pic) in enumerate(zip(h, t0)):
                u, v = np.maximum(c[n].round().astype(int) - q - 12, 0); R_ = cv2.matchTemplate(G[i][v:v + 2 * q + 25, u:u + 2 * q + 25], pic, cv2.TM_CCOEFF_NORMED); _, m, _, (a, b) = cv2.minMaxLoc(R_); g = lambda l, o, r: 0. if l + r - 2 * o == 0 else .5 * (l - r) / (l + r - 2 * o)
                fx = g(R_[b, a - 1], R_[b, a], R_[b, a + 1]) if 0 < a < R_.shape[1] - 1 else 0.; fy = g(R_[b - 1, a], R_[b, a], R_[b + 1, a]) if 0 < b < R_.shape[0] - 1 else 0.; c[n] = u + q + a + fx, v + q + b + fy; score.append(m)
            z0, z1 = c0 @ [1, 1j], c @ [1, 1j]; k = (np.conj(z0 - z0.mean()) * (z1 - z1.mean())).sum() / (np.abs(z0 - z0.mean()) ** 2).sum(); s = z1.mean() - k * z0.mean(); T[i] = (np.array([[k.real, -k.imag, s.real], [k.imag, k.real, s.imag], [0, 0, 1]]), int(100 * min(score))); i += step
    return T
def work(k):
    d = edl.L[k]; ps = sorted({edl.src(k, f) for f in range(d["f"][0], d["f"][1] + 1)}); a, b = int(ps[0]), int(-(-ps[-1] // 1)); base = int(d["base"]); v = cv2.VideoCapture(A + f"clips/{d['clip']}.mp4"); G = {}; lo, hi = min(a, base), max(b, base)
    for i in range(hi + 1):
        ok, x = v.read()
        if ok and i >= lo: G[i] = cv2.createCLAHE(2.5, (8, 8)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY))
    sift = cv2.SIFT_create(2600, contrastThreshold=.008); bf = cv2.FlannBasedMatcher(dict(algorithm=1, trees=4), dict(checks=64)); L = np.array([d["lock"][0] * W, d["lock"][1] * H]); R = RAD[k] * W; D = {}
    def feat(i, c, r):
        m = np.zeros((H, W), np.uint8); cv2.circle(m, tuple(int(q) for q in c), int(r), 255, -1); return sift.detectAndCompute(G[i], m)
    def fit(A_, B_, th=1.6):
        if A_[1] is None or B_[1] is None or len(A_[0]) < 8 or len(B_[0]) < 8: return None, 0
        m = [x for x, y in (z for z in bf.knnMatch(A_[1], B_[1], k=2) if len(z) == 2) if x.distance < .76 * y.distance]
        if len(m) < 8: return None, 0
        M, ok = cv2.estimateAffinePartial2D(np.float32([A_[0][x.queryIdx].pt for x in m]), np.float32([B_[0][x.trainIdx].pt for x in m]), method=cv2.RANSAC, ransacReprojThreshold=th, maxIters=6000, confidence=.999)
        return (np.vstack([M, [0, 0, 1]]), int(ok.sum())) if M is not None else (None, 0)
    T = by_spots(G, base, lo, hi, SPOTS[k]) if k in SPOTS else {base: (np.eye(3), 9999)}; key = (base, feat(base, L, R))
    for step in (1, -1) if k not in SPOTS else ():
        K0, KM = key, np.eye(3); last = np.eye(3); i = base + step
        while lo <= i <= hi:
            c = (last @ [L[0], L[1], 1])[:2]; s = np.hypot(last[0, 0], last[1, 0]); F = feat(i, c, R * s * 1.1); M, n = fit(K0[1], F)
            if n < 40:      # the view has changed too much since the key picture: take the last good frame as the new one
                K1 = (i - step, feat(i - step, c, R * s)); M1, n1 = fit(K1[1], F)
                if n1 > n: K0, KM = K1, T[i - step][0]; M, n = M1, n1
            T[i] = (M @ KM, n) if M is not None else (last, 0); last = T[i][0]; i += step
    I = sorted(T); p = np.array([(T[i][0] @ [L[0], L[1], 1])[:2] for i in I]); s = np.array([np.hypot(T[i][0][0, 0], T[i][0][1, 0]) for i in I]); r = np.array([np.degrees(np.arctan2(T[i][0][1, 0], T[i][0][0, 0])) for i in I]); raw = p.copy()
    q = np.column_stack([p, s * R * .5, np.radians(r) * R * .5]); ok = np.ones(len(I), bool)      # single wrong fits (they stand out from their neighbours by more than 1.5 px) are replaced by the line between the good ones
    for _ in range(3):
        for i in range(len(I)):
            u = [j for j in range(max(0, i - 4), min(len(I), i + 5)) if j != i and ok[j]]
            if len(u) >= 4: ok[i] = np.abs(q[i] - np.array([np.polyval(np.polyfit(np.array(u) - i, q[u, c], 2 if len(u) > 5 else 1), 0) for c in range(4)])).max() < 2.
    g = np.arange(len(I))[ok]; p = np.stack([np.interp(range(len(I)), g, p[ok, j]) for j in (0, 1)], 1); s, r = np.interp(range(len(I)), g, s[ok]), np.interp(range(len(I)), g, r[ok]); bad = [I[i] for i in range(len(I)) if not ok[i]]; raw = p.copy()
    w = min(9, len(I) // 2 * 2 - 1)
    if w >= 5: p = np.stack([savgol_filter(p[:, j], w, 2) for j in (0, 1)], 1); s, r = savgol_filter(s, w, 2), savgol_filter(r, w, 2)
    if os.environ.get('SHOW'): print(k, ' '.join(f'{i}:{q[0]:.1f},{q[1]:.1f},{z:.3f},{t:.1f}/{T[i][1]}' for i, q, z, t in zip(I, np.array([(T[i][0] @ [L[0], L[1], 1])[:2] for i in I]), [np.hypot(T[i][0][0, 0], T[i][0][1, 0]) for i in I], [np.degrees(np.arctan2(T[i][0][1, 0], T[i][0][0, 0])) for i in I])), flush=True)
    e = np.abs(raw - p).max(); o = dict(p=ps, s=np.interp(ps, I, s).round(5).tolist(), r=np.interp(ps, I, r).round(3).tolist(), x=(np.interp(ps, I, p[:, 0]) / W).round(5).tolist(), y=(np.interp(ps, I, p[:, 1]) / H).round(5).tolist(), n=[T[int(q)][1] for q in ps]); return k, o, e, bad
if __name__ == "__main__":
    J = A + "measured/track.json"; todo = sys.argv[1:] or list(edl.L); out = json.load(open(J)) if os.path.exists(J) else {}
    with ProcessPoolExecutor(6) as ex:
        for k, o, e, bad in ex.map(work, todo): out[k] = o; print(f"{k:9s} size {o['s'][0]:.2f}->{o['s'][-1]:.2f} turn {o['r'][0]:+.1f}->{o['r'][-1]:+.1f} x {o['x'][0]:.3f}->{o['x'][-1]:.3f} y {o['y'][0]:.3f}->{o['y'][-1]:.3f} fewest points {min(o['n'])} largest smoothing {e:.2f} px, replaced {bad}", flush=True)
    json.dump(out, open(J, "w"))
