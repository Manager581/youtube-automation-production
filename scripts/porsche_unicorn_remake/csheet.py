#!/usr/bin/env python3
"""csheet.py OUT.jpg STEP HEIGHT NAME [NAME ...] - every STEP-th frame of each clip, one row per clip, frame numbers on top. For looking at clips before anything is measured."""
import subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
A = "assets/porsche_unicorn_remake/clips/"; out, st, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); w = round(h * 704 / 1248 / 2) * 2; N = sys.argv[4:]
def row(n):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{A}{n}.mp4", "-vf", f"select='not(mod(n,{st}))',scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
with ThreadPoolExecutor(4) as ex: R = list(ex.map(row, N))
k = max(len(r) for r in R); im = Image.new("RGB", (k * (w + 3), len(N) * (h + 4)), (25, 25, 25)); d = ImageDraw.Draw(im)
for j, (n, r) in enumerate(zip(N, R)):
    for i, f in enumerate(r): im.paste(Image.fromarray(f), (i * (w + 3), j * (h + 4))); d.text((i * (w + 3) + 4, j * (h + 4) + 2), f"{n} {i * st}" if i == 0 else str(i * st), fill=(255, 255, 0), font_size=16, stroke_width=2, stroke_fill=(0, 0, 0))
im.save(out, quality=90); print(im.size)
