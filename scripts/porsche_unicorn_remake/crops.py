#!/usr/bin/env python3
"""crops.py OUT.jpg size cols NAME:x:y[:width] ... - full-size crops of stills (or of clip frames given as a path) on one sheet, for looking at details."""
import sys
from PIL import Image, ImageDraw
A = "assets/porsche_unicorn_remake/stills/"; out, w, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); C = [a.split(":") for a in sys.argv[4:]]
im = Image.new("RGB", (cols * (w + 6), -(-len(C) // cols) * (w + 6)), (20, 20, 20)); d = ImageDraw.Draw(im)
for i, c in enumerate(C):
    p = Image.open(c[0] if "/" in c[0] else f"{A}{c[0]}.png").convert("RGB"); W, H = p.size; cw = int(c[3]) if len(c) > 3 else w; l = int(min(max(0, float(c[1]) * W - cw / 2), W - cw)); t = int(min(max(0, float(c[2]) * H - cw / 2), H - cw))
    X, Y = (i % cols) * (w + 6), (i // cols) * (w + 6); im.paste(p.crop((l, t, l + cw, t + cw)).resize((w, w), Image.LANCZOS), (X, Y)); n = c[0].split("/")[-1]; d.rectangle((X, Y, X + 11 * len(n) + 10, Y + 24), fill=(0, 0, 0)); d.text((X + 4, Y + 1), n, fill=(255, 255, 0), font_size=19)
im.save(out, quality=92); print(im.size)
