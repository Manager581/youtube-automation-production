#!/usr/bin/env python3
"""unpack.py PACK.bin DIR [suffix] - splits one browser download that carries several files: a JSON line [[name,size,type,dims],...] and then the bytes."""
import json, os, sys
p, d = sys.argv[1:3]; suf = sys.argv[3] if len(sys.argv) > 3 else ""; b = open(p, "rb").read(); i = b.index(b"\n"); head = json.loads(b[:i]); o = i + 1; os.makedirs(d, exist_ok=True)
assert len(b) - o == sum(h[1] for h in head), "the package is not complete"
for name, size, typ, dims in head:
    ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "video/mp4": "mp4"}[typ]; f = f"{d}/{name}{suf}.{ext}"
    if os.path.exists(f): sys.exit(f"{f} exists already")
    open(f, "wb").write(b[o:o + size]); o += size; print(f, size, dims)
