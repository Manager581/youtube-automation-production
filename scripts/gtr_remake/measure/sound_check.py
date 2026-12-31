"""sound_check.py FILE [--pic OUT.png T0 T1] : holds a sound (wav, m4a or mp4) against the original's. About 20 s.
Prints loudness, spots that stick out, the deep end, the punch of every kind of hit, grit (hiss against steady tone) and whistles.
--pic draws the original above ours for the stretch T0..T1. LOOK at all 29 seconds: the pictures found what the numbers missed.
These numbers say "alike", never "good". The version the owner rejected (2026-12-31) had the right loudness, passed every delivery check,
and scored as high as its successor on two likeness measures. Only a listen decides."""
import json, os, re, subprocess, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from scipy.ndimage import median_filter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); R = os.path.join(H, "../../../")
from sound_targets import FINE, fine
REF = R + "output/gtr_remake/reference/ref.mp4"; SR = 48000; T = 868 / 30; G = .3435; PARTS = dict(first=(0, 13.36), brk=(13.36, 16.17), ice=(16.17, 19.5), drop=(19.54, 28.9))
def load(p): r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64); n = int(T * SR); return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
def lufs(p): s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; return [float(re.search(k + r":\s+(-?[\d.]+)", s)[1]) for k in ("I", "LRA", "Peak")]
def spectrum(y, n, h): i = np.arange(n)[None] + h * np.arange((len(y) - n) // h)[:, None]; return (np.abs(np.fft.rfft(y[i] * np.hanning(n), axis=1))**2).T, np.fft.rfftfreq(n, 1 / SR), (np.arange(i.shape[0]) * h + n / 2) / SR
def deep(y):
    from scipy.signal import butter, sosfiltfilt
    b = sosfiltfilt(butter(3, (28, 75), "bp", fs=SR, output="sos"), y); c = np.r_[0, np.cumsum(b**2)]; k = (np.arange(int(T * 100)) * SR // 100); w = int(.03 * SR); a, e = np.clip(k - w, 0, len(y)), np.clip(k + w, 0, len(y)); return 10 * np.log10((c[e] - c[a]) / np.maximum(e - a, 1) + 1e-9)
def punch(y, ts):
    B = (40, 120, 300, 700, 1500, 3500, 8000, 15000); o = []
    for a, b in ((0, .06), (.06, .21)): q = [y[int((t + a) * SR):int((t + b) * SR)] for t in ts]; F = [np.abs(np.fft.rfft(x * np.hanning(len(x))))**2 / len(x)**2 for x in q]; f = np.fft.rfftfreq(len(q[0]), 1 / SR); o.append([10 * np.log10(np.mean([X[(f >= p) & (f < r)].sum() if len(X) == len(f) else 0 for X in F]) + 1e-14) for p, r in zip(B, B[1:])])
    return np.array(o)
def grit(S, f, t):
    o = []
    for a, b in PARTS.values():
        k = (t >= a) & (t < b); r = []
        for u, v in ((250, 700), (700, 1500), (1500, 3000), (3000, 6000), (6000, 12000)): q = S[(f >= u) & (f < v)][:, k] + 1e-12; e = q.sum(0); q = q[:, e > np.median(e) * .1]; r.append(float(np.mean(np.exp(np.log(q).mean(0)) / q.mean(0))))
        o.append(r)
    return np.array(o)
def whistle(S, f, t):
    o = []
    for a, b in PARTS.values(): A = 10 * np.log10(S[:, (t >= a) & (t < b)].mean(1) + 1e-12); d = np.where((f > 3500) & (f < 15000), A - median_filter(A, 81), -99); i = int(np.argmax(d)); o.append(f"{f[i]:.0f} Hz +{d[i]:.0f} dB")
    return o
def picture(out, t0, t1, rows):
    import cv2, librosa
    im = []
    for n, x in rows:
        y = x[int(t0 * SR):int(t1 * SR)].mean(1).astype(np.float32); M = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=SR, n_fft=2048, hop_length=max(64, len(y) // 1800), n_mels=150, fmin=30, fmax=18000), ref=1.); p = cv2.resize(cv2.applyColorMap((np.clip((M + 45) / 75, 0, 1)[::-1] * 255).astype(np.uint8), cv2.COLORMAP_INFERNO), (1800, 300), interpolation=cv2.INTER_AREA); st = 1 if t1 - t0 > 8 else .25
        for t in np.arange(np.ceil(t0 / st) * st, t1, st): cv2.putText(p, f"{t:g}", (int((t - t0) / (t1 - t0) * 1800) + 2, 18), 0, .38, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(p, n, (8, 290), 0, .7, (255, 255, 255), 2, cv2.LINE_AA); im += [p, np.full((6, 1800, 3), 255, np.uint8)]
    cv2.imwrite(out, np.vstack(im[:-1])); print("picture ->", out)
if __name__ == "__main__":
    F = sys.argv[1]; x, r = load(F), load(REF); m, o = x.mean(1), r.mean(1); print("loudness, range, peak: ours", lufs(F), "| original", lufs(REF))
    a, b = fine(r, SR), fine(x, SR); d = b - a; on = np.maximum(a, b) > a.max(1)[:, None] - 32; loud, thin = (d > 7) & on & (b > a.max(1)[:, None] - 32), (d < -9) & (a > a.max(1)[:, None] - 32); w = sorted(((abs(d[i, k]), f"{k * .1:.1f}s {FINE[i][0]}-{FINE[i][1]} Hz {d[i, k]:+.0f}") for i, k in zip(*np.nonzero(loud | thin))), reverse=True)[:6]; print(f"spots that stick out (over 7 dB louder or 9 dB quieter than the original for 0.1 s; rejected version: 228): {int((loud | thin).sum())} of {d.size} | worst: {', '.join(s for _, s in w)}")
    a, b = (np.maximum(deep(y), -50) for y in (o, m)); print("deep end 28-75 Hz, same rhythm (1 = same; rejected version: 0.43 0.54 0.37 0.34):", {n: round(float(np.corrcoef(a[int(p * 100):int(q * 100)], b[int(p * 100):int(q * 100)])[0, 1]), 2) for n, (p, q) in PARTS.items()})
    RC = json.load(open(R + "assets/gtr_remake/sound_recipe.json")); kick = [.335 + 2 * G * n for n in range(19)]; print("punch, ours minus original in dB, 40-120-300-700-1500-3500-8000-15000 Hz, first 60 ms | next 150 ms")
    for n, ts in dict(kicks=kick, snares=[k + G for k in kick], four_hits=[13.385, 14.075, 14.765, 15.455], drop=sorted({t for h in RC["hits"] if h["group"] == "main" for t, g in h["hits"]}), gunshots=[21.595, 24.345, 27.09]).items(): p = punch(m, ts) - punch(o, ts); print(f"  {n:10s}", " | ".join(" ".join(f"{v:+3.0f}" for v in q) for q in p))
    S, Q = spectrum(o, 6144, 1536), spectrum(m, 6144, 1536); a, b = grit(*S), grit(*Q); print("grit, mean gap per part (rejected version: 0.14 0.07 0.05 0.21):", {n: round(float(np.abs(u - v)[:3].mean()), 2) for n, u, v in zip(PARTS, a, b)}, "| 250-700 Hz original", a[:, 0].round(2).tolist(), "ours", b[:, 0].round(2).tolist()); print("strongest whistle per part: original", whistle(*S), "| ours", whistle(*Q))
    if "--pic" in sys.argv: i = sys.argv.index("--pic"); picture(sys.argv[i + 1], float(sys.argv[i + 2]), float(sys.argv[i + 3]), [("original", r), ("ours", x)])
