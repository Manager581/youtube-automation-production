"""ride.py FILM [SHARE] : how much longer our exposure has to be, frame by frame, so that the light rides up and down like the original's. FILM must be our cut rendered with PU_EV=0.
Goes SHARE (0.7) of the way in calm frames, most of the way in the bursts of light; never pumps across a cut. Writes numbers only: assets/porsche_unicorn_remake/measured/light.json (ev = stops per frame)."""
import json, os, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import gaussian_filter1d
H_ = os.path.dirname(os.path.abspath(__file__)); R = H_ + "/../../../"; sys.path.insert(0, H_ + "/.."); import look911
REF = R + "research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"; share = float(sys.argv[2]) if len(sys.argv) > 2 else .7; STARTS = [0, 141, 178, 213, 231, 248, 266, 284, 353, 370, 389, 424, 460, 493, 530, 566, 600, 636, 669]      # first frames of the shots
BURST = [(0, 0), (136, 0), (141, 1), (146, 1), (154, 0), (281, 0), (284, 1), (296, 1), (308, 0), (563, 0), (566, 1), (590, 1), (602, .3), (634, .3), (636, 1), (644, 1), (654, 0), (668, 0)]
def dec(p): b = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-i", p, "-vf", "scale=90:160:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, 160, 90, 3).astype(np.float32) / 255
with ThreadPoolExecutor(2) as ex: A, B = ex.map(dec, (REF, sys.argv[1]))
a, b = A.mean((1, 2, 3)), B.mean((1, 2, 3)); ev = np.zeros(669)
for s, e in zip(STARTS, STARTS[1:]):      # the frame on a cut carries its own veil of light: take its neighbour's value
    for v in (a, b): v[s] = v[s + 1]; v[e - 1] = v[e - 2]
w = share + (.95 - share) * np.interp(np.arange(669), *zip(*BURST)); want = b + w * (a - b)
def solve(f):
    lo, hi = -.3, 2.4
    for _ in range(11): m = (lo + hi) / 2; lo, hi = (m, hi) if look911.expose(B[f], m).mean() < want[f] else (lo, m)
    return (lo + hi) / 2
with ThreadPoolExecutor(6) as ex: ev = np.array(list(ex.map(solve, range(669))))
for s, e in zip(STARTS, STARTS[1:]): ev[s:e] = gaussian_filter1d(ev[s:e], 2.2, mode="nearest")
ev = np.clip(ev, -.15, 1.9); json.dump(dict(about="exposure in stops for every film frame, from measure/ride.py: the original's light against our cut", share=share, ev=[round(float(v), 3) for v in ev]), open(R + "assets/porsche_unicorn_remake/measured/light.json", "w")); print("stops every 20 frames:", [round(float(v), 2) for v in ev[::20]], "max %.2f at %d" % (ev.max(), ev.argmax()))
