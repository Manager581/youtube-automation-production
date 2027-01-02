"""camera.py : how the picture moves inside every shot of the original (Instagram DhLokgRRUFO), measured against that shot's calmest frame.
Writes only numbers: assets/porsche_unicorn_remake/measured/camera.json -> {shot: {frame: [zoom, turn_deg, centre_x, centre_y, matched_points]}}
zoom 1.0 = the calm frame; centre = where the calm frame's middle has moved to, in frame widths / heights. Frames too smeared to match are filled from both neighbours and marked 0 points."""
import cv2, json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../"); REF = R + "research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"; OUT = R + "assets/porsche_unicorn_remake/measured/"; W, H = 540, 960
# shot: first, last, calm frame
T = {"S01": (0, 137, 90), "S02": (141, 176, 160), "S03": (178, 211, 195), "S04": (214, 229, 222), "S05": (231, 247, 240), "S06": (249, 265, 256), "S07": (267, 281, 273), "S08a": (284, 318, 303), "S08b": (319, 352, 334),
     "S09a": (354, 369, 362), "S09b": (370, 388, 378), "S10": (390, 423, 405), "S11": (425, 459, 441), "S12": (461, 492, 474), "S13a": (494, 511, 503), "S13b": (512, 529, 520), "S14": (531, 546, 538), "S15a": (553, 565, 561), "S15b": (566, 598, 581), "S16": (600, 634, 615), "S17": (636, 668, 654)}
def work(k):
    a, b, c = T[k]; v = cv2.VideoCapture(REF); v.set(1, a); G = {}
    for f in range(a, b + 1):
        ok, x = v.read()
        if ok: G[f] = cv2.cvtColor(cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(2200, contrastThreshold=.012); D = {f: sift.detectAndCompute(cv2.createCLAHE(3, (8, 8)).apply(g), None) for f, g in G.items()}; bf = cv2.FlannBasedMatcher(dict(algorithm=1, trees=4), dict(checks=40))
    def fit(p, q):
        if D[p][1] is None or D[q][1] is None or len(D[q][0]) < 12 or len(D[p][0]) < 12: return None, 0
        m = [x for x, y in (z for z in bf.knnMatch(D[p][1], D[q][1], k=2) if len(z) == 2) if x.distance < .78 * y.distance]
        if len(m) < 10: return None, 0
        M, ok = cv2.estimateAffinePartial2D(np.float32([D[p][0][x.queryIdx].pt for x in m]), np.float32([D[q][0][x.trainIdx].pt for x in m]), method=cv2.RANSAC, ransacReprojThreshold=5)
        return (np.vstack([M, [0, 0, 1]]), int(ok.sum())) if M is not None and ok.sum() >= 9 else (None, 0)
    A = {c: (np.eye(3), 9999)}
    for step in (1, -1):
        last = c; f = c + step
        while a <= f <= b and f in G:
            M, n = fit(c, f)
            if n < 25:                                  # too far from the calm frame: go through the last frame that worked
                M2, n2 = fit(last, f)
                if n2 > n: M, n = M2 @ A[last][0], n2
            if n: A[f] = (M, n); last = f
            f += step
    out = {}
    for f, (M, n) in sorted(A.items()):
        p = M @ [W / 2, H / 2, 1]; out[f] = [round(float(np.hypot(M[0, 0], M[1, 0])), 4), round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 2), round(float(p[0] / W), 4), round(float(p[1] / H), 4), n]
    F = sorted(out)
    for f in range(a, b + 1):
        if f not in out and f in G: out[f] = [round(float(np.interp(f, F, [out[g][i] for g in F])), 4) for i in range(4)] + [0]
    return k, {str(f): out[f] for f in sorted(out)}
if __name__ == "__main__":
    with ProcessPoolExecutor(7) as ex: res = dict(ex.map(work, T))
    json.dump(res, open(OUT + "camera.json", "w"))
    for k, d in res.items(): print(k, "zoom", " ".join(f"{x[0]:.2f}{'' if x[4] else '?'}" for x in list(d.values())[::3]), "| turn", " ".join(f"{x[1]:.0f}" for x in list(d.values())[::3]))
