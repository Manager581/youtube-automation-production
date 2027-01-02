"""Reads the photo scan once and boils the street down to a few thousand characters:
87 stone outlines with tilt and colour, a 14x14 map of the bed between them, the weeds, and the pebbles around the dive spot.
Writes them into street.metal (the whole code side of the reel; its byte count is the number on screen).
Usage: venv/bin/python scripts/scan_vs_math/fit_street.py SCAN_DIR"""
import sys, os, json, re, cv2, numpy as np
from scipy import ndimage as ndi
from skimage.segmentation import watershed
from skimage.feature import peak_local_max
S = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); A = "cobblestone_floor_08_"
TILE, HSCALE, K = 2000.0, 48.1, 14                       # mm; 48.1 mm = height range measured against the normal map (r 0.94)
TARGET = np.array([773.0, 1605.0])
d = cv2.imread(f"{S}/{A}diff_4k.jpg")[..., ::-1]; h = cv2.imread(f"{S}/{A}disp_4k.png", -1)[..., 0].astype(np.float32) / 65535
n = cv2.imread(f"{S}/{A}nor_gl_4k.jpg")[..., ::-1].astype(np.float32) / 127.5 - 1
P = 400; W = lambda a: np.pad(a, ((P, P), (P, P)) if a.ndim == 2 else ((P, P), (P, P), (0, 0)), mode="wrap"); Q, N, MM = 100, 1024, TILE / 1024
q4 = lambda a: cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
hf = np.hypot(n[..., 0] - cv2.GaussianBlur(n[..., 0], (0, 0), 6), n[..., 1] - cv2.GaussianBlur(n[..., 1], (0, 0), 6))
e = q4(cv2.GaussianBlur(W(hf), (0, 0), 9)); lh = q4(W(h)); col = q4(W(d)).astype(np.float32); lum = col.mean(2); rel = lh - cv2.GaussianBlur(lh, (0, 0), 45)
mask = (-(e - np.median(e)) / e.std() + (cv2.GaussianBlur(lum, (0, 0), 2.5) - 118) / 26 + rel / rel.std() * .8) > 0
disk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)); mask = ndi.binary_fill_holes(mask); mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, disk) > 0
dt = ndi.distance_transform_edt(mask); ds = ndi.gaussian_filter(dt, 4); pk = peak_local_max(ds, min_distance=24, threshold_abs=11, labels=ndi.label(mask)[0])
mk = np.zeros(mask.shape, int); mk[tuple(pk.T)] = np.arange(1, len(pk) + 1); lab = watershed(-ds, mk, mask=mask)
par = {i: i for i in range(1, len(pk) + 1)}
def find(i):
    while par[i] != i: i = par[i]
    return i
pair, box = {}, {i: s for i, s in enumerate(ndi.find_objects(lab), 1) if s}
for ax in (0, 1):
    b = np.roll(lab, -1, ax); m = (lab != b) & (lab > 0) & (b > 0)
    for u, v in zip(lab[m], b[m]): pair[(min(u, v), max(u, v))] = pair.get((min(u, v), max(u, v)), 0) + 1
for (u, v), c in pair.items():
    if c > .5 * min(box[u][0].stop - box[u][0].start, box[v][0].stop - box[v][0].start): par[find(u)] = find(v)
L = np.array([0] + [find(i) for i in range(1, len(pk) + 1)])[lab]
enc = lambda v: "".join(chr(35 + c + (c > 56)) for c in np.clip(np.round(np.atleast_1d(v) * 90), 0, 90).astype(int))      # one character = 0..90, no quote, no backslash
two = lambda v: (lambda k: "".join(chr(35 + c + (c > 56)) for c in (k // 91, k % 91)))(int(round(np.clip(v, 0, 1) * 8280)))
def outline(m):
    m = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), 1.6); cs, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
    cc = np.r_[c, c[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(cc, axis=0).T))]; best = (0, None); o = c.min(0) - 10; m0 = np.zeros((400, 400), np.uint8); cv2.fillPoly(m0, [np.round(c - o).astype(np.int32)], 1)
    for off in np.linspace(0, 1, 16, endpoint=False):
        t = (np.arange(K) + off) / K * s[-1]; p = np.c_[np.interp(t, s, cc[:, 0]), np.interp(t, s, cc[:, 1])]; ctr = p.mean(0); p = ctr + (p - ctr) * 1.012
        m1 = np.zeros_like(m0); cv2.fillPoly(m1, [np.round(p - o).astype(np.int32)], 1); iou = (m0 & m1).sum() / (m0 | m1).sum()
        if iou > best[0]: best = (iou, p)
    return best
recs, ious = [], []
for i in np.unique(L)[1:]:
    m = L == i; ys, xs = np.nonzero(m); cx, cy = xs.mean(), ys.mean()
    if not (Q <= cx < Q + N and Q <= cy < Q + N) or m.sum() < 900: continue
    iou, p = outline(m); ious.append(iou); er = ndi.binary_erosion(m, iterations=7); er = er if er.sum() > 80 else m; y, x = np.nonzero(er)
    c = np.array([(p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2]); half = (p.max(0) - p.min(0)) / 2; M_ = np.c_[np.ones(len(x)), (x - c[0]) * MM / 100, (y - c[1]) * MM / 100]
    hh = np.linalg.lstsq(M_, lh[er] * HSCALE, rcond=None)[0]; cc = np.linalg.lstsq(M_, col[er], rcond=None)[0]; pos = ((c - Q) * MM) % TILE
    recs.append(two(pos[0] / TILE) + two(pos[1] / TILE) + enc(half * MM / 150) + enc(((p - c) / half * .5 + .5).ravel()) + enc([hh[0] / 60, hh[1] / 48 + .5, hh[2] / 48 + .5]) + enc(cc[0] / 255) + enc(cc[1:].ravel() / 120 + .5))
J = ndi.binary_erosion(L == 0, iterations=3); wt = J.astype(np.float32); G = 14
def grid(a):                                              # mean of a over the joints near each grid node
    sg = N / G / 1.6; num = cv2.GaussianBlur(a * wt, (0, 0), sg); den = cv2.GaussianBlur(wt, (0, 0), sg); f = num / np.maximum(den, 1e-4); at = (np.arange(G) * N / G + Q).astype(int); return f[np.ix_(at, at)]
bed, lit = grid(lh * HSCALE), grid(lum)
print(f"stones {len(recs)}  outline overlap {np.mean(ious):.3f} (worst {min(ious):.3f})  bed height {bed.min():.1f}..{bed.max():.1f} mm  bed brightness {lit.min():.0f}..{lit.max():.0f}  joint colour {col[J].mean(0).round(1)}")
# weeds: clusters of green
lab_ = cv2.cvtColor(d, cv2.COLOR_RGB2LAB).astype(np.float32); g = (lab_[..., 1] < 121) & (lab_[..., 2] > 139); g = cv2.dilate(cv2.morphologyEx(W(g.astype(np.uint8)), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((25, 25), np.uint8)); gl, gn = ndi.label(g); weeds = []
for i, s in enumerate(ndi.find_objects(gl), 1):
    m = gl[s] == i; cy, cx = ndi.center_of_mass(m); cy += s[0].start - P; cx += s[1].start - P; r = max(m.shape) * TILE / 4096 / 2
    if 0 <= cx < 4096 and 0 <= cy < 4096 and m.sum() > 1500: weeds.append((cx * TILE / 4096, cy * TILE / 4096, r))
weeds = sorted(weeds, key=lambda w: -w[2])[:24]; print("weeds", len(weeds), [tuple(round(v) for v in w) for w in weeds[:6]])
# pebbles, straws and leaves around the dive spot, read off the scan by eye: mm from the spot, radii, angle, sRGB
PEB = """-6.9 10.3 11 7.7 10 150 142 130;-1.2 -15.1 3.1 2.1 -25 225 205 170;-6.2 -7.2 3.8 2.4 60 150 100 95;30.9 3.1 3.4 2.9 0 228 224 214;36.3 -24.9 3.4 2.9 20 78 82 92;15.4 -14.6 2.2 1.7 90 80 82 90;29.1 -19.2 3.4 3.1 80 205 180 145
23.3 6 3.1 2.4 70 205 160 110;-23 9.3 4.4 2 110 185 182 165;-33.9 12 2.7 2.2 0 205 195 172;-1.7 20.6 2.6 2.1 -40 215 170 150;21.9 23 2.6 1.9 20 190 188 185;-13.7 45.9 4.1 2.6 35 200 198 192;-4.8 54.5 4.1 3.4 90 150 148 145;-16.6 -38 4.3 3.1 80 175 145 110
-12.9 22.8 3.4 2.4 70 150 120 90;53.1 -5.5 2.9 2.6 0 165 165 162;37.4 -10.3 1.4 1.3 0 225 222 215;6.9 26.6 2.1 1.7 0 215 185 125;-15.1 -8.6 2.4 1.2 130 220 215 205;-32.6 -47.7 1.7 1.4 90 200 150 80;29.7 9.4 2.4 2.3 0 225 190 160;14.9 5.7 2.1 2 0 220 195 180
12.9 18 2.1 1.9 0 205 195 185;-40.3 -17.1 2.1 1.9 0 60 60 65;-35.1 -9.4 2.4 2.2 0 90 90 88;106.7 -19.2 9.8 8 0 185 110 85;-106.7 7.5 9 4.9 0 85 88 95;-76 15.8 6.4 3 80 195 165 125;155.5 -9.8 6.4 6.2 0 170 162 148;50.3 .8 4.5 3.8 20 185 170 145;-25.9 -78.9 4.1 2.6 0 225 220 205
-39.4 -121.7 5.3 3 85 190 115 80;-15 -113 5.6 3 85 150 115 85;-142 26 3 3 0 80 82 88;-186 24 6.8 3.8 80 170 150 120;-4 135 3 2.6 0 135 145 140;-1 174 2.8 2.6 0 190 120 60;-3 161 2.7 2.6 0 130 132 130;124.7 9.8 3.8 2.6 40 200 180 150;79.6 -20.3 3.4 2.3 0 200 185 160;-66 -179 2.3 2 0 225 222 215;-49 -176 2.5 2.3 0 200 175 140"""
peb = [[float(x) for x in q.split()] for q in PEB.replace("\n", ";").split(";")]
def real_colour(o):                                       # the pebble's own colour in the scan, not my reading of it
    yy, xx = np.mgrid[-14:14:57j, -14:14:57j]; a = np.radians(o[4]); u, v = (np.cos(a) * xx + np.sin(a) * yy) / o[2], (np.cos(a) * yy - np.sin(a) * xx) / o[3]; m = u * u + v * v < .36
    X, Y = ((TARGET[0] + o[0] + xx[m]) * 4096 / TILE).astype(int) % 4096, ((TARGET[1] + o[1] + yy[m]) * 4096 / TILE).astype(int) % 4096; return np.median(d[Y, X], axis=0)
peb = [o[:5] + list(real_colour(o)) for o in peb]; print("rose pebble", np.round(peb[2][5:]))
STRAW = [(-34.2, -109.3, -24.8, -88.6, -7.9, -53), (-122.4, 28.9, -101.8, 15, -77.4, 14.6), (-101.8, 17.7, -92, 22, -84, 30), (163, 7, 172, 5, 185, 11), (12, 52, 22, 47, 33, 50), (66, 2, 80, 9, 97, 4)]
LEAF = [(1.5, 59.7, 14.6, 31.6, 4.2), (-7.9, 89.8, -6, 59.7, 3.2), (-16.5, 87.9, -26.7, 69.1, 4.4), (-7, 90, 7, 78, 2.6)]
weeds = [w for w in weeds if np.hypot(w[0] - 765, w[1] - 1678) > 60]; print("pebbles", len(peb), "weeds", len(weeds))
T = open(f"{HERE}/street.template.metal").read()
fill = {"STONES": "".join(recs), "BED": enc((bed.ravel() - 5) / 30) + enc((lit.ravel() - 60) / 100), "WEEDS": "".join(two(w[0] / TILE) + two(w[1] / TILE) + enc(min(w[2], 60) / 60) for w in weeds),
        "PEBBLES": "".join(enc([o[0] / 380 + .5, o[1] / 380 + .5, o[2] / 20, o[3] / 20, (o[4] % 180) / 180]) + enc(np.array(o[5:8]) / 255) for o in peb), "STRAWS": "".join(enc(np.array(s) / 380 + .5) for s in STRAW), "LEAVES": "".join(enc(np.r_[np.array(l[:4]) / 380 + .5, l[4] / 20]) for l in LEAF), "NL": str(len(LEAF)), "NT": str(len(STRAW)), "NS": str(len(recs)), "NW": str(len(weeds)), "NP": str(len(peb))}
for k, v in fill.items(): T = T.replace(f"@{k}@", v)
open(f"{HERE}/street.metal", "w").write(T); print("street.metal", os.path.getsize(f"{HERE}/street.metal"), "bytes")
