#!/usr/bin/env python3
"""cut_ice.py - lifts single ice chunks out of our own burst clips (static-camera tails) as RGBA sprites for the shard effects."""
import cv2, numpy as np, os, glob
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/gtr_remake/"); O = A + "ui/ice/"; os.makedirs(O, exist_ok=True)
for p in glob.glob(O + "*.png"): os.remove(p)                     # only this script's own output lives here
def frames(k):
    c = cv2.VideoCapture(f"{A}clips/{k}.mp4"); r = []
    while True:
        ok, x = c.read()
        if not ok: return r
        r.append(x)
n = 0
for k, a, b, ymax in (("N02", 131, 144, .80), ("N16", 112, 126, .42)):
    F = frames(k); plate = np.median(np.stack(F[a:b + 1]), 0).astype(np.float32)
    for i in range(a, b + 1, 6):
        x = F[i].astype(np.float32); d = cv2.GaussianBlur(np.clip(x - plate, 0, None).mean(2), (0, 0), 1.0); m = (d > 16).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        cn, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); H, W = m.shape
        for c in cn:
            X, Y, w, h = cv2.boundingRect(c); ar = cv2.contourArea(c)
            if ar < 420 or X < 4 or Y < 4 or X + w > W - 4 or Y + h > H * ymax: continue
            hull = cv2.convexHull(c); sol = ar / max(1, cv2.contourArea(hull))
            if sol < .915: continue                                     # skip clumps, keep single convex chunks
            al = np.zeros((H, W), np.uint8); cv2.drawContours(al, [c], -1, 255, -1); al = cv2.GaussianBlur(cv2.erode(al, np.ones((4, 4), np.uint8)), (0, 0), 1.2); p = 6
            s = np.dstack([F[i], al])[max(0, Y - p):Y + h + p, max(0, X - p):X + w + p]; cv2.imwrite(f"{O}{n:03d}_{k}_{int(ar)}.png", s); n += 1
print(n, "chunks")
