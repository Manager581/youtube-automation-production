#!/usr/bin/env python3
"""look_at.py OUT.jpg F [F ...] or A-B/STEP - the finished frames on one sheet, the original's frame above ours (only for looking, never kept). PU_SCALE=.5 makes it quick. REF=0 leaves the original out."""
import os, sys
os.environ.setdefault("PU_SCALE", ".5"); os.environ.setdefault("PU_THREADS", "1")
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); REF = HERE + "/../../research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"; HH = int(os.environ.get("SHEET_H", 400)); WW = round(HH * 9 / 16)
def one(f): import film; return f, cv2.resize((film.frame(f) * 255 + .5).astype(np.uint8), (WW, HH), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    F = []
    for a in sys.argv[2:]:
        if "-" in a: r, s = (a.split("/") + ["1"])[:2]; b, e = map(int, r.split("-")); F += range(b, e + 1, int(s))
        else: F.append(int(a))
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 5))) as ex: O = dict(ex.map(one, F))
    v = cv2.VideoCapture(REF); ref = os.environ.get("REF", "1") == "1"; cols = int(os.environ.get("COLS", 14)); rows = []
    for i in range(0, len(F), cols):
        g = F[i:i + cols]; top = []
        for f in g:
            if ref: v.set(1, f); top.append(cv2.resize(v.read()[1], (WW, HH), interpolation=cv2.INTER_AREA))
        pad = [np.zeros((HH, WW, 3), np.uint8)] * (cols - len(g)); bot = [O[f].copy() for f in g]
        for f, x in zip(g, top or bot): cv2.putText(x, str(f), (5, 20), 0, .6, (0, 0, 0), 4); cv2.putText(x, str(f), (5, 20), 0, .6, (0, 255, 255), 1)
        if ref: rows.append(np.hstack(top + pad))
        rows.append(np.hstack(bot + pad)); rows.append(np.full((6, WW * cols, 3), 60, np.uint8))
    cv2.imwrite(sys.argv[1], np.vstack(rows), [1, 88]); print(np.vstack(rows).shape)
