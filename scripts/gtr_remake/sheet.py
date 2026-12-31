#!/usr/bin/env python3
"""sheet.py - renders frames and lays them out numbered, so a section can be judged at a glance.  sheet.py A B COLS WIDTH OUT [--save DIR] [--jobs N]"""
import sys, os, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import get_context
def one(a):
    f, w, d = a; import importlib, traceback
    try: mod = importlib.import_module('night' if f >= 485 else 'day'); x = mod.render(f)
    except Exception: traceback.print_exc(); x = np.zeros((1920, 1080, 3), np.float32); x[..., 2] = .5
    u = (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
    if d: cv2.imwrite(f"{d}/{f:04d}.png", u, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    t = cv2.resize(u, (w, w * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(t, str(f), (3, 15), 0, .48, (0, 0, 0), 3); cv2.putText(t, str(f), (3, 15), 0, .48, (0, 255, 255), 1); return f, cv2.copyMakeBorder(t, 1, 1, 1, 1, cv2.BORDER_CONSTANT)
if __name__ == "__main__":
    a = [z for z in sys.argv[1:] if not z.startswith('--')]; A, B, cols, w, out = int(a[0]), int(a[1]), int(a[2]), int(a[3]), a[4]; opt = dict(z[2:].split('=') for z in sys.argv[1:] if z.startswith('--')); J = int(opt.get('jobs', 5)); d = opt.get('save'); st = int(opt.get('step', 1))
    if d: os.makedirs(d, exist_ok=True)
    F = list(range(A, B + 1, st)); n = max(1, len(F) // (J * 3))
    with get_context("spawn").Pool(J) as p: T = [t for _, t in sorted(p.map(one, [(f, w, d) for f in F], chunksize=n), key=lambda z: z[0])]
    while len(T) % cols: T.append(np.zeros_like(T[0]))
    cv2.imwrite(out, np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]), [1, 88]); print(len(F), "frames")
