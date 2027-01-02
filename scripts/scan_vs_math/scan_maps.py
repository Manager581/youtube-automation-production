"""Turns the four scan files into the raw maps the renderer loads (six sizes of the tile). Usage: scan_maps.py SCAN_DIR OUT_DIR"""
import sys, cv2, numpy as np, os
S, O = sys.argv[1:3]; A = S + "/cobblestone_floor_08_"; os.makedirs(O, exist_ok=True)
h = cv2.imread(A + "disp_4k.png", -1)[..., 0].astype(np.float32) / 65535 * 48.1 - 17.7
c = (cv2.imread(A + "diff_4k.jpg")[..., ::-1].astype(np.float32) / 255) ** 2.2; r = cv2.imread(A + "rough_4k.jpg", 0).astype(np.float32) / 255; n = cv2.imread(A + "nor_gl_4k.jpg")[..., ::-1].astype(np.float32) / 127.5 - 1
for m in range(6):
    k = 4096 >> m; f = (lambda a: a) if m == 0 else (lambda a: cv2.resize(a, (k, k), interpolation=cv2.INTER_AREA))
    f(h).astype("<f4").tofile(f"{O}/h{m}.bin"); np.dstack([np.sqrt(f(c)), f(r)]).clip(0, 1).__mul__(255).round().astype(np.uint8).tofile(f"{O}/c{m}.bin"); (f(n)[..., :2] * .5 + .5).clip(0, 1).__mul__(255).round().astype(np.uint8).tofile(f"{O}/n{m}.bin")
print("scan maps written", O)
