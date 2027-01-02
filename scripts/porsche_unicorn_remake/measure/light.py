"""light.py : brightness and colour of the original's calm frames next to ours, per location. Prints numbers only.
L = lightness 0..100 at the 2nd, 10th, 25th, 50th, 75th, 90th, 98th percent; a, b = colour cast (Lab) of the dark, middle and bright thirds; C = mean strength of colour"""
import cv2, json, os, sys, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_ + "/.."); import edl
R = H_ + "/../../../"; REF = R + "research/porsche_unicorn_remake/ref_DhLokgRRUFO/ref_0.mp4"; W = os.environ["PU_WORK"]
G = dict(wood=dict(wheel=96, front=160, right=195, left=222, side=240, door=256, rear=303, wheel2=334, nose=361, crest=378, tail2=405), road=dict(jeff=441, unicorn=474, nose2=502, whole=520, haunch=538, doors=581, pipes=615), yard=dict(friends=654))
def st(x):
    l = cv2.cvtColor(cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_BGR2LAB).reshape(-1, 3); q = np.percentile(l[:, 0], [2, 10, 25, 50, 75, 90, 98]); t = np.percentile(l[:, 0], [33, 67]); z = [l[l[:, 0] < t[0]], l[(l[:, 0] >= t[0]) & (l[:, 0] < t[1])], l[l[:, 0] >= t[1]]]; return np.r_[q, [v for k in z for v in k[:, 1:].mean(0)], np.hypot(l[:, 1], l[:, 2]).mean()]
if __name__ == "__main__":
    mine = sys.argv[1] if len(sys.argv) > 1 else None; v = cv2.VideoCapture(REF); m = cv2.VideoCapture(mine) if mine else None
    for g, d in G.items():
        A, B = [], []
        for n, f in d.items():
            v.set(1, f); A.append(st(v.read()[1]))
            if m: m.set(1, f); B.append(st(m.read()[1]))
            else: B.append(st(cv2.imread(f"{W}/sr/{edl.L[n]['clip']}/{round(edl.src(n, f) * 10):05d}.jpg")))
        for t, X in (("original", A), ("ours", B)): x = np.mean(X, 0); print(f"{g:5s} {t:8s} L " + " ".join(f"{q:5.1f}" for q in x[:7]) + "  dark a,b %+.1f %+.1f  middle %+.1f %+.1f  bright %+.1f %+.1f  C %.1f" % tuple(x[7:]))
    print("per shot, median L / bright L / colour strength, original -> ours"); 
    for g, d in G.items():
        for (n, f) in d.items():
            v.set(1, f); a = st(v.read()[1]); 
            if m: m.set(1, f); b = st(m.read()[1])
            else: b = st(cv2.imread(f"{W}/sr/{edl.L[n]['clip']}/{round(edl.src(n, f) * 10):05d}.jpg"))
            print(f"  {n:8s} {a[3]:5.1f}/{a[5]:5.1f}/{a[13]:4.1f} -> {b[3]:5.1f}/{b[5]:5.1f}/{b[13]:4.1f}")
