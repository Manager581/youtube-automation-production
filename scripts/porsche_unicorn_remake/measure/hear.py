"""hear.py FILE [--pic OUT.png T0 T1] : holds our sound (wav or mp4) against the original's, with the GT-R remake's measuring code (scripts/gtr_remake/measure/sound_check.py). About 10 s.
Prints loudness, spots that stick out, the deep end's rhythm, the punch of each kind of hit, grit, whistles, gaps between the hits, and what a single phone speaker loses.
These numbers say "alike", never "good": only a listen decides."""
import importlib.util, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../../../"); q = importlib.util.spec_from_file_location("gtr_check", R + "scripts/gtr_remake/measure/sound_check.py"); c = importlib.util.module_from_spec(q); q.loader.exec_module(c)
c.REF = R + "research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"; c.T = 669 / 60; c.PARTS = dict(build=(0, 2.36), beat=(2.38, 11.14)); SR = c.SR; S16 = .14742; D = 2.380
at = lambda b, k: D + (16 * b + k) * S16
def band(y, lo, hi):
    from scipy.signal import butter, sosfiltfilt
    z = sosfiltfilt(butter(3, (lo, hi), "bp", fs=SR, output="sos"), y) ** 2; p = np.r_[0, np.cumsum(z)]; i = np.arange(int(c.T * 100)) * SR // 100; w = int(.010 * SR); a, b = np.clip(i - w, 0, len(y)), np.clip(i + w, 0, len(y)); return 10 * np.log10((p[b] - p[a]) / np.maximum(b - a, 1) + 1e-9)
if __name__ == "__main__":
    F = sys.argv[1]; x, r = c.load(F), c.load(c.REF); m, o = x.mean(1), r.mean(1); print("loudness, range, peak: ours", c.lufs(F), "| original", c.lufs(c.REF))
    a, b = c.fine(r, SR), c.fine(x, SR); k = min(a.shape[1], b.shape[1]); a, b = a[:, :k], b[:, :k]; d = b - a; on = np.maximum(a, b) > a.max(1)[:, None] - 32; loud, thin = (d > 7) & on & (b > a.max(1)[:, None] - 32), (d < -9) & (a > a.max(1)[:, None] - 32); w = sorted(((abs(d[i, j]), f"{j * .1:.1f}s {c.FINE[i][0]}-{c.FINE[i][1]} Hz {d[i, j]:+.0f}") for i, j in zip(*np.nonzero(loud | thin))), reverse=True)[:8]; print(f"spots that stick out: {int((loud | thin).sum())} of {d.size} | worst: {', '.join(s for _, s in w)}")
    u, v = (np.maximum(c.deep(y), -50) for y in (o, m)); print("deep end 28-75 Hz, same movement (1 = same):", {n: round(float(np.corrcoef(u[int(p * 100):int(e * 100)], v[int(p * 100):int(e * 100)])[0, 1]), 2) for n, (p, e) in c.PARTS.items()})
    print("punch, ours minus original in dB, 40-120-300-700-1500-3500-8000-15000 Hz, first 60 ms | next 150 ms")
    for n, ts in dict(first=[.006], bars=[at(i, 0) for i in range(4)], kicks=[at(i, j) for i in range(4) for j in (4, 8) if at(i, j) < 10.9], claps=[at(i, j) for i in range(4) for j in (3, 6, 10) if at(i, j) < 10.9]).items(): p = c.punch(m, [t - .003 for t in ts]) - c.punch(o, [t - .003 for t in ts]); print(f"  {n:6s}", " | ".join(" ".join(f"{z:+3.0f}" for z in q) for q in p))
    S, Q = c.spectrum(o, 6144, 1536), c.spectrum(m, 6144, 1536); a, b = c.grit(*S), c.grit(*Q); print("grit 250-700 .. 12000 Hz: original", a.round(2).tolist(), "| ours", b.round(2).tolist()); print("strongest whistle: original", c.whistle(*S), "| ours", c.whistle(*Q))
    for lo, hi in ((250, 1000), (1000, 4000), (4000, 12000)):
        a, b = band(o, lo, hi)[240:1105], band(m, lo, hi)[240:1105]; print(f"gaps {lo}-{hi} Hz after the drop: quietest tenth, original {np.percentile(a, 10):.0f} dB ours {np.percentile(b, 10):.0f} dB | middle {np.median(a):.0f} / {np.median(b):.0f} | loudest tenth {np.percentile(a, 90):.0f} / {np.percentile(b, 90):.0f} | movement alike {np.corrcoef(a, b)[0, 1]:.2f}")
    p = lambda y: 10 * np.log10((y ** 2).mean() + 1e-12); print(f"one phone speaker loses: original {p(o) - p(r):+.1f} dB, ours {p(m) - p(x):+.1f} dB")
    if "--pic" in sys.argv: i = sys.argv.index("--pic"); c.picture(sys.argv[i + 1], float(sys.argv[i + 2]), float(sys.argv[i + 3]), [("original", r), ("ours", x)])
