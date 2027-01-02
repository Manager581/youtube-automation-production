"""compare.py FILM [SHEET.png] : the finished film held against the original, numbers only (after scripts/gtr_remake/measure/compare.py): length, frozen and black frames, where the picture jumps, how alike the rhythm of movement, light and colour are, loudness.
Writes a picture with both curves if a second path is given."""
import cv2, json, os, re, subprocess, sys, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); R = H_ + "/../../../"; REF = R + "research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"; F = sys.argv[1]
def dec(p, w=180, h=320): b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-i", p, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)
def runs(d, t=.12):
    o, n = [], 0
    for i, v in enumerate(list(d) + [9]):
        if v < t: n += 1
        else: o += [(i - n, n)] if n >= 4 else []; n = 0
    return o
def cuts(d, k=3.2): m = np.array([np.median(np.r_[d[max(0, i - 6):i], d[i + 1:i + 7]]) for i in range(len(d))]); return [i + 1 for i in range(len(d)) if d[i] > 7 and d[i] > k * (m[i] + 1)]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex: a, b = ex.map(dec, (REF, F))
j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", F], capture_output=True, text=True).stdout)
for s in j["streams"]: print({k: s.get(k) for k in ("codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "nb_frames", "duration", "sample_rate", "channels", "bit_rate", "color_space")})
print("size MB", round(int(j["format"]["size"]) / 1e6, 1), "| frames original", len(a), "ours", len(b)); n = min(len(a), len(b)); g = lambda v: v[:n].astype(np.float32).mean(3); A, B = g(a), g(b); da, db = [np.abs(np.diff(x, axis=0)).mean((1, 2)) for x in (A, B)]
print("black frames: original", int((A.mean((1, 2)) < 3).sum()), "ours", int((B.mean((1, 2)) < 3).sum()), "| frozen runs of 4+: original", runs(da), "ours", runs(db)); print("jumps original", cuts(da)); print("jumps ours    ", cuts(db))
c = lambda x, y: round(float(np.corrcoef(x, y)[0, 1]), 2); print("movement curve alike: whole", c(np.log1p(da), np.log1p(db)), "intro", c(np.log1p(da[:138]), np.log1p(db[:138])), "after the drop", c(np.log1p(da[140:]), np.log1p(db[140:])), "| mean change per frame: original %.1f ours %.1f" % (da.mean(), db.mean())); print("light curve alike", c(A.mean((1, 2)), B.mean((1, 2))), "| mean light: original %.0f ours %.0f" % (A.mean(), B.mean()))
if any(s["codec_type"] == "audio" for s in j["streams"]):
    for p in (REF, F): t = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; print("loudness", "original" if p == REF else "ours", re.findall(r"(?:I|LRA|Peak):\s+\S+ \w+", t))
if len(sys.argv) > 2:
    W = 2000; im = np.full((620, W, 3), 255, np.uint8)
    for y0, h, x, y, n_ in ((300, 280, da, db, "change from frame to frame"), (610, 280, A.mean((1, 2)), B.mean((1, 2)), "light")):
        m = max(x.max(), y.max())
        for v, col in ((x, (0, 0, 220)), (y, (200, 90, 0))): cv2.polylines(im, [np.stack([np.arange(len(v)) * W / len(v), y0 - v / m * h], 1).astype(np.int32)], False, col, 2, cv2.LINE_AA)
        cv2.putText(im, n_ + "   red original, blue ours", (900, y0 - h + 22), 0, .6, (0, 0, 0), 1, cv2.LINE_AA)
        for f in range(0, 669, 20): cv2.putText(im, str(f), (int(f * W / 669), y0 + 8), 0, .33, (90, 90, 90), 1, cv2.LINE_AA)
    cv2.imwrite(sys.argv[2], im)
