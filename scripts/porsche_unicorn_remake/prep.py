#!/usr/bin/env python3
"""prep.py [CLIP ...] - makes the pictures the film is cut from: every clip frame of edl.py at twice its size (vtfx sr), with real in-between frames where a clip runs slower than one frame per film frame (vtfx frc).
One process at a time and a few frames per run: two side by side crash the system's processor, and a long run is the first thing macOS kills when memory is short.
Kept as JPEG q97 4:4:4 in $PU_WORK/sr/<clip>/<clip frame x 10>.jpg (a working folder, not in the repo). Running it again continues where it stopped; the last line says whether anything is missing."""
import os, subprocess, sys, time, numpy as np, cv2
import edl
H_ = os.path.dirname(os.path.abspath(__file__)); C = H_ + "/../../assets/porsche_unicorn_remake/clips/"; VT = H_ + "/vt/vtfx"; WORK = os.environ["PU_WORK"]; W, H = 704, 1248; N = 5
def sh(cmd, data=None):
    for k in range(3):
        r = subprocess.run(cmd, input=data, capture_output=True)
        if r.returncode != -9: break
        time.sleep(1.5)
    assert r.returncode == 0, f"{cmd[0].split('/')[-1]} {cmd[1]} stopped with {r.returncode}: {r.stderr.decode()[-300:]}"; return r.stdout
def path(clip, p): return f"{WORK}/sr/{clip}/{round(p * 10):05d}.jpg"
def missing(clip, P): return [p for p in P if not os.path.exists(path(clip, p))]
def part(clip, P):
    a, b = int(min(P)), int(-(-max(P) // 1)); sel = f"select='between(n,{a},{b})'"; raw = ["-fps_mode", "passthrough", "-f", "rawvideo"]
    if any(p % 1 for p in P):
        x = sh(["ffmpeg", "-v", "error", "-i", f"{C}{clip}.mp4", "-vf", f"{sel},scale=in_color_matrix=bt709:out_range=pc,format=bgra", *raw, "-"]); x = sh([VT, "frc", str(W), str(H), str(N)], x)
        x = np.frombuffer(x, np.uint8).reshape(-1, H * W * 4); x = np.stack([x[round((p - a) * N)] for p in P]).tobytes()
        x = sh(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=nv12", "-f", "rawvideo", "-"], x)
    else:
        x = sh(["ffmpeg", "-v", "error", "-i", f"{C}{clip}.mp4", "-vf", f"{sel},scale=out_color_matrix=bt709:out_range=tv,format=nv12", *raw, "-"]); k = W * H * 3 // 2; x = b"".join(x[(int(p) - a) * k:(int(p) - a + 1) * k] for p in P)
    x = sh([VT, "sr", str(W), str(H)], x)
    x = sh(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "nv12", "-s", f"{2 * W}x{2 * H}", "-color_range", "tv", "-colorspace", "bt709", "-i", "-", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24", "-f", "rawvideo", "-"], x)
    x = np.frombuffer(x, np.uint8).reshape(-1, 2 * H, 2 * W, 3); assert len(x) == len(P), (len(x), len(P))
    for p, y in zip(P, x): cv2.imwrite(path(clip, p), y, [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__ == "__main__":
    n = edl.needed(); end = time.time() + float(os.environ.get("PU_SECONDS", 50)); k = 8
    for c in sys.argv[1:] or list(n):
        P = missing(c, n[c]); os.makedirs(f"{WORK}/sr/{c}", exist_ok=True); t = time.time(); m = len(P)
        while P and time.time() < end: part(c, P[:k]); P = P[k:]
        if m: print(f"{c}: {m - len(P)} of {m} made, {time.time() - t:.0f} s", flush=True)
    left = {c: len(missing(c, P)) for c, P in n.items() if missing(c, P)}; print("still missing:", left or "nothing", "of", sum(map(len, n.values()))); sys.exit(1 if left else 0)
