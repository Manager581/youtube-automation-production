"""A human eye made by code alone: no photo, no texture file, no model file.
Millimetres. x right, y up, z towards the viewer, centre of the eyeball at 0."""
import bpy, numpy as np
from math import pi, sqrt
RP, RC, RI, ZI = 1.34, 2.75, 5.95, 10.05                        # pupil, collarette, iris radius, depth of the iris root
# ---------- numbers: smooth noise from a handful of random waves ----------
def waves(p, f, n=18, s=0, spread=.6):
    q = np.random.default_rng(s); p = np.asarray(p, np.float32); k = q.normal(size=(n, p.shape[-1])); k *= (f * np.exp(q.uniform(-spread, spread, n)) / np.linalg.norm(k, axis=1))[:, None]; o = np.zeros(p.shape[:-1], np.float32)
    for i in range(n): o += np.sin(p @ k[i].astype(np.float32) + np.float32(q.uniform(0, 2 * pi)))
    return o * sqrt(2 / n)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixc(a, b, k): return a * (1 - k[..., None]) + np.asarray(b) * k[..., None]
def spline(P, n):
    m = P.shape[1]; t = np.linspace(0, m - 1 - 1e-6, n); i = t.astype(int); f = (t - i)[None, :, None]; a, b, c, d = (P[:, np.clip(i + k, 0, m - 1)] for k in (-1, 0, 1, 2)); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
# ---------- iris ----------
def ring(th, r, a, b): return np.stack([np.cos(th) * a, np.sin(th) * a, r * b], -1)               # seamless coordinates round the pupil
def relief(th, r):                                              # the height of the iris: dome, collarette ridge, folds
    w = RC + .22 * waves(ring(th, r, 2.2, 0), 2.2, s=40) + .10 * waves(ring(th, r, 9, 0), 2, s=41)
    z = ZI + .42 * (1 - r / RI) + .15 * np.exp(-((r - w) / .36) ** 2) - .10 * sm(1.75, 1.40, r)
    for k, c in enumerate((4.25, 4.85, 5.35)): z = z - .05 * np.exp(-((r - c - .12 * waves(ring(th, r, 2, 0), 2, s=50 + k)) / .07) ** 2) * sm(-.3, .8, waves(ring(th, r, 2.5, 0), 1.6, s=53 + k))
    return z, w
_q = np.random.default_rng(5); _n = 30                         # crypts: lens-shaped openings that push the fibres aside
CRYPT = np.stack([_q.uniform(-pi, pi, _n), np.where(_q.random(_n) < .45, _q.normal(RC + .5, .35, _n), _q.uniform(RC - .2, RI - .5, _n)), .012 + .060 * _q.random(_n) ** 3, _q.uniform(.12, .5, _n)], 1)
DIVE = (-.62, 3.02); CRYPT = np.vstack([CRYPT[[np.hypot(a[1] * np.cos(a[0]) - DIVE[1] * np.cos(DIVE[0]), a[1] * np.sin(a[0]) - DIVE[1] * np.sin(DIVE[0])) > .95 for a in CRYPT]], [DIVE[0], DIVE[1], .046, .42]])
SPOT3 = np.array([DIVE[1] * np.cos(DIVE[0]) - .15 * np.sin(DIVE[0]), DIVE[1] * np.sin(DIVE[0]) + .15 * np.cos(DIVE[0])])     # where the film ends up
def part(th, r, line=False):                                   # line: th is a list of fibres, and each keeps to one side of an opening
    hole = np.zeros(np.broadcast(th, r).shape, np.float32); th = np.array(np.broadcast_to(th, hole.shape), np.float32); row = np.arange(len(th))
    for c, rc, a, b in CRYPT:
        a = a * 2.75 / rc; d = (th - c + pi) % (2 * pi) - pi; e = (r - rc) / b; m = np.maximum(0, 1 - e * e); hit = (m > 0) & (np.abs(d) < 5 * a)
        if not hit.any(): continue
        sd = np.sign(d); q = (a * m) ** 2 * np.exp(-(d / (3 * a)) ** 2)
        if line: f = d.reshape(-1, d.shape[-1]); k = np.abs(e.reshape(f.shape)).argmin(1); sd = np.sign(f[np.arange(len(f)), k]).reshape(d.shape[:-1])[..., None]
        new = sd * np.sqrt(np.maximum(0, d * sd) ** 2 + q); th = np.where(hit, th + (new - d) * (sm(0, .2, m) if line else 1), th); hole = np.where(hit, np.maximum(hole, np.sqrt(m) * np.exp(-(d / (.30 * a)) ** 2)), hole)
    return th, hole
GOLD, BLUE, PALE, MOSS, RUST = (.82, .84, .56), (.69, .82, .765), (.89, .93, .90), (.80, .86, .63), (.66, .36, .16)
GLOW = np.array([(1.4, .40), (1.8, .52), (2.3, .68), (2.8, 1.0), (3.3, 1.0), (3.9, .88), (4.6, .92), (5.2, .9), (6, .9)])
SPOT = np.array([(-2.45, 2.95, .13), (-1.02, 2.85, .20), (-2.72, 2.75, .09), (-.72, 4.95, .17), (1.9, 3.5, .07), (.55, 4.1, .06), (-1.35, 3.6, .05), (2.9, 4.4, .07)])
def colour(x, y, z, tint=0.):
    r = np.hypot(x, y); th = np.arctan2(y, x); p = np.stack([x, y, z * .6], -1); _, w = relief(th, r); s = ring(th, r, 9, .7)
    c = mixc(np.asarray(GOLD), BLUE, sm(w - .30, w + .42, r + .22 * waves(s, 2, s=60)))
    c = mixc(c, PALE, .75 * sm(.1, 1.7, waves(p, 1.2, s=42) + .6 * waves(s, 2.2, s=43)) * sm(w - .2, w + .5, r)); c = mixc(c, MOSS, .75 * sm(.0, 1.2, waves(p, .9, s=44)) * sm(3.9, 5.0, r))
    for t, q, a in SPOT: d = np.hypot(x - q * np.cos(t), y - q * np.sin(t)) / a; c = mixc(c, RUST, .85 * sm(1.15, .5, d + .35 * waves(p, 9, s=46)))
    return np.clip(c * np.exp(.20 * tint + .16 * waves(p, 6, s=45))[..., None] * (np.interp(r, *GLOW.T) * (1 - .78 * sm(5.0, 5.95, r)))[..., None], .003, .95)
def strands(n, k, r0, r1, dep, wid, rad, seed, pts=36, wob=1., sig=.42, skew=.03):
    """n wandering strands round the pupil, each a loose bundle of k fibres"""
    q = np.random.default_rng(seed); t0 = ((np.arange(n) + q.uniform(0, 1, n)) / n * 2 * pi)[:, None]; u = np.linspace(0, 1, pts); a, b = (r0 + q.normal(0, .14 if r0 > RP else .02, n))[:, None], (r1 + q.normal(0, .05, n))[:, None]; r = a + (b - a) * u; own = np.repeat(q.uniform(0, 99, n)[:, None], pts, 1)
    P = ring(t0, r, r, .0) + [0, 0, seed * 1.7]; t = t0 + q.normal(0, skew, (n, 1)) * (u - .5) * 2 + wob * (.045 * waves(P, 1.1, s=seed) + .010 * waves(P, 3.5, s=seed + 1) + .006 * waves(np.stack([r * 3, own], -1), 2.2, s=seed + 2))
    w = wid * np.exp(q.normal(0, sig, n).clip(-1, .6))[:, None] * (1 + .25 * waves(P, 2.2, s=seed + 3)).clip(.5, 1.5); d = dep + .05 * waves(P, 1.8, s=seed + 4) + q.normal(0, .035, n)[:, None]
    edge = sm(0, .22 if r0 > RP else .03, u) * sm(0, .12, 1 - u); d = d - .16 * (1 - edge) * (r0 > RP); tc, _ = part(t, r, True); body = np.stack([r * np.cos(tc), r * np.sin(tc), relief(tc, r)[0] + d], -1)
    o = q.uniform(.62, 1.08, (n, k, 1)); tw = q.uniform(0, 2 * pi, (n, k, 1)) + q.normal(0, 2.2, (n, k, 1)) * u; rr = np.broadcast_to(r[:, None], (n, k, pts)); j = np.stack([rr * 4, np.broadcast_to(q.uniform(0, 99, (n, k, 1)), rr.shape)], -1)
    th = tc[:, None] + (o * np.cos(tw) + .22 * waves(j, 1.6, s=seed + 5)) * w[:, None] / rr; z = relief(th, rr)[0] + d[:, None] + (o * np.sin(tw) * .8 + .16 * waves(j, 1.9, s=seed + 6)) * w[:, None]
    X = np.stack([rr * np.cos(th), rr * np.sin(th), z], -1).reshape(-1, pts, 3); ra = rad * np.exp(q.normal(0, .35, (n * k, 1))) * (.05 + .95 * edge ** .5); g = q.normal(0, 1, n)[:, None]
    hue = 1 + np.array([.10, 0, .12]) * q.normal(0, 1, (n * k, 1, 3)).clip(-2, 2)
    return (X, ra, colour(*np.moveaxis(X, -1, 0), np.repeat(g, k, 0) + q.normal(0, .5, (n * k, 1))) * hue), (body, .80 * w * edge ** .6, colour(*np.moveaxis(body, -1, 0), g) * .92)
def tissue(nt=2200, nr=400):                                    # the soft bed the fibres lie in, sunk at the crypts
    th, r = np.meshgrid(np.linspace(-pi, pi, nt, endpoint=False), RP - .02 + (RI + .35 - RP) * np.linspace(0, 1, nr) ** 1.05); t2, hole = part(th, r); z, w = relief(t2, r)
    s = ring(th, r, 30, 1.); f = .045 * waves(ring(th, r, 10, .8), 2, s=70) + .030 * (1 - 2 * np.abs(waves(s, 1.6, s=71)).clip(0, 1)) + .016 * (1 - 2 * np.abs(waves(s, 4, s=72)).clip(0, 1)) + .008 * waves(s, 9, s=73)
    z = z - .08 + f - .15 * hole - .5 * sm(RI, RI + .3, r); c = colour(r * np.cos(t2), r * np.sin(t2), z) * (.58 + 4 * f - .22 * hole)[..., None].clip(.03, 1.1); i = np.arange(nr - 1)[:, None] * nt; j = np.arange(nt); k = (j + 1) % nt
    return np.stack([r * np.cos(t2), r * np.sin(t2), z], -1).reshape(-1, 3), np.stack([i + j, i + nt + j, i + nt + k, i + k], -1).reshape(-1, 4), c.reshape(-1, 3)
# ---------- handing shapes to the renderer ----------
def curves(name, X, ra, col, mat):
    c = bpy.data.hair_curves.new(name); n, m = X.shape[:2]; c.add_curves([m] * n); c.attributes["position"].data.foreach_set("vector", X.astype(np.float32).ravel()); k = np.ones((n * m, 4), np.float32); k[:, :3] = np.broadcast_to(col, X.shape).reshape(-1, 3)
    (c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", np.broadcast_to(ra, X.shape[:2]).astype(np.float32).ravel()); c.attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", k.ravel()); c.materials.append(mat)
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); return o
def mesh(name, V, F, mat, **at):
    m = bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set("co", V.astype(np.float32).ravel()); m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32)); m.update(calc_edges=True); m.shade_smooth()
    for k, v in at.items(): one = v.ndim == 1; m.attributes.new(k, "FLOAT" if one else "FLOAT_COLOR", "POINT").data.foreach_set("value" if one else "color", (v if one else np.c_[v, np.ones(len(v))]).astype(np.float32).ravel())
    m.materials.append(mat); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
class Mat:                                                      # short way to wire a material
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.t.nodes.new("ShaderNodeOutputMaterial")
    def __call__(s, kind, out=0, **k):
        n = s.t.nodes.new("ShaderNode" + kind)
        for a, v in k.items():
            if a[0].islower() and a[0] != "_": setattr(n, a, v); continue
            i = n.inputs[int(a[1:])] if a[0] == "_" else n.inputs[a.replace("_", " ")]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
            else: i.default_value = v
        return n.outputs[out]
    def att(s, name, out="Color"): return s("Attribute", out, attribute_name=name)
    def math(s, op, a, b=0., c=0.): return s("Math", operation=op, _0=a, _1=b, _2=c)
    def mix(s, f, a, b): return s("MixShader", _0=f, _1=a, _2=b)
    def end(s, x): s.t.links.new(x, s.o.inputs["Surface"]); return s.m
def blur(G, n):
    k = np.hanning(2 * n + 3)[1:-1]; k /= k.sum()
    for _ in (0, 1): G = np.stack([np.convolve(np.pad(r, n, "edge"), k, "valid") for r in G]).T
    return G
END = [0., 0., 10.3]                                            # the point the camera ends up at, filled in below
def close_up(cords, fib):                                       # round the dive spot: fibrils on every cord, a web of threads, grains of pigment
    q = np.random.default_rng(77); M, R = 400, 1.25; grid = lambda p: np.clip(((p - SPOT3) / R * .5 + .5) * (M - 1), 0, M - 1); H = np.full((M, M), ZI - .3, np.float32); paths = []
    for body, w, c in cords:
        for i in np.flatnonzero(np.hypot(*np.moveaxis(body[..., :2] - SPOT3, -1, 0)).min(1) < 1.1):
            n = 300; B = spline(body[i:i + 1], n)[0]; w_ = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, body.shape[1]), w[i]); near = np.hypot(*(B[:, :2] - SPOT3).T) < 1.1 + .1 * q.random()
            if near.sum() < 12: continue
            B, w_ = B[near], w_[near]; u = np.linspace(0, len(B) - 1, 90); B = np.stack([np.interp(u, np.arange(len(B)), B[:, j]) for j in range(3)], 1); w_ = np.interp(u, np.arange(len(w_)), w_); T = np.gradient(B, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N1 = np.cross(T, [0, 0, 1.]); N1 /= np.linalg.norm(N1, axis=1)[:, None]; paths.append((B, w_, N1, np.cross(N1, T), c[i].mean(0)))
            for a in np.linspace(0, pi, 11): g = grid(B[:, :2] + N1[:, :2] * (w_ * .85 * np.cos(a))[:, None]).astype(int); np.maximum.at(H, (g[:, 1], g[:, 0]), B[:, 2] + w_ * .85 * np.sin(a))
    k = 46; B, w_, N1, N2, c = (np.stack([p[j] for p in paths])[:, None] for j in range(5)); m = len(paths); u = np.linspace(0, 1, 90); a = q.uniform(-.25, pi + .25, (m, k, 1)) + q.normal(0, 1.3, (m, k, 1)) * (u - .5) + .5 * waves(np.stack([np.broadcast_to(u * 9, (m, k, 90)), np.broadcast_to(q.uniform(0, 99, (m, k, 1)), (m, k, 90))], -1), 1.6, s=130)
    o = (w_ * q.uniform(1.0, 1.10, (m, k, 1)))[..., None]; X = (B + o * (np.cos(a)[..., None] * N1 + np.sin(a)[..., None] * N2)).reshape(-1, 90, 3); ra = np.repeat(.0013 * np.exp(q.normal(0, .35, (m * k, 1))), 90, 1); tone = q.normal(0, .5, (m * k, 1)); hue = 1 + np.array([.14, 0, .16]) * q.normal(0, 1, (m * k, 1, 3)).clip(-2, 2); curves("fibrils", X, ra, (colour(*np.moveaxis(X, -1, 0), tone) * hue * 1.06).clip(0, .96), fib)
    H += .006; top = H.copy()
    for _ in range(7): top = np.maximum.reduce([np.roll(top, s, a) for a in (0, 1) for s in (-1, 0, 1)])
    high = float(top[M // 2, M // 2]); top = blur(.72 * top + .28 * blur(H, 9), 9); 
    def soft(G, p): g = grid(p); i = np.minimum(g.astype(int), M - 2); f = g - i; x, y, fx, fy = i[..., 0], i[..., 1], f[..., 0], f[..., 1]; return (G[y, x] * (1 - fx) + G[y, x + 1] * fx) * (1 - fy) + (G[y + 1, x] * (1 - fx) + G[y + 1, x + 1] * fx) * fy
    n, m = 2600, 40; d = q.normal(0, .34, (n, 2)); a = DIVE[0] + np.where(q.random(n) < .5, q.normal(0, .35, n), q.normal(pi / 2, .6, n)); L = q.uniform(.12, .55, n); u = np.linspace(-.5, .5, m); a_ = a[:, None] + q.normal(0, .8, (n, 1)) * u + .25 * waves(np.stack([np.broadcast_to(u * 5, (n, m)), np.broadcast_to(q.uniform(0, 99, (n, 1)), (n, m))], -1), 1.5, s=131)
    p = (SPOT3 + d)[:, None] + np.cumsum(np.stack([np.cos(a_), np.sin(a_)], -1) * (L / m)[:, None, None], 1) - np.stack([np.cos(a), np.sin(a)], -1)[:, None] * (L / 2)[:, None, None]; end = sm(.5, .42, np.abs(u)); z = soft(top, p) + q.uniform(-.012, .016, (n, 1)); k = (u + .5); z = np.maximum(z, z[:, :1] * (1 - k) + z[:, -1:] * k - .010 * np.sin(pi * k)) - .03 * (1 - end); X = np.concatenate([p, z[..., None]], -1); END[:] = [*SPOT3, high]
    curves("web", X, q.uniform(.0006, .0019, (n, 1)) * (.3 + .7 * end), (colour(*np.moveaxis(X, -1, 0), q.normal(.5, .5, (n, 1))) * 1.1).clip(0, .96), fib)
    cells = 120; at = q.integers(0, n, cells); j = q.integers(6, m - 6, cells); d = np.hypot(*np.moveaxis(X[..., :2] - SPOT3, -1, 0)); near = np.argwhere((d > .010) & (d < .11) & (X[..., 2] > soft(top, X[..., :2]) + .007)); k = near[q.choice(len(near), 14, False)]; at[:14], j[:14] = k.T; cnt = (q.uniform(20, 170, cells) * np.where(q.random(cells) < .25, 1.7, .7)).astype(int); who = np.repeat(np.arange(cells), cnt); N_ = len(who); along = np.clip(j[who] + q.normal(0, 4.5, N_), 0, m - 1).astype(int); C = X[at[who], along] + q.normal(0, 1, (N_, 3)) * [.0042, .0042, .0026]; C[:, 2] += .0012; r = .0017 * np.exp(q.normal(0, .32, N_))
    a, b = np.meshgrid(np.linspace(0, pi, 9), np.linspace(0, 2 * pi, 12, endpoint=False), indexing="ij"); S = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3); Q = np.linalg.qr(q.normal(size=(N_, 3, 3)))[0]; V = C[:, None] + np.einsum("nij,nvj->nvi", Q, S[None] * (r[:, None] * q.uniform([1, .62, .55], [1.5, .95, .9], (N_, 3)))[:, None])
    i, j = np.meshgrid(np.arange(8), np.arange(12), indexing="ij"); F = np.stack([i * 12 + j, (i + 1) * 12 + j, (i + 1) * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12], -1).reshape(-1, 4); F = (np.arange(N_)[:, None, None] * len(S) + F).reshape(-1, 4); base = np.array([(.72, .36, .10), (.42, .17, .045), (.20, .075, .025), (.82, .55, .22)])[q.integers(0, 4, cells)][who] * np.exp(q.normal(0, .25, (N_, 1)))
    g = Mat("grain"); mesh("grains", V.reshape(-1, 3), F, g.end(g("BsdfPrincipled", Base_Color=g.att("col"), Roughness=.28, Specular_IOR_Level=.5, Subsurface_Weight=.6, Subsurface_Radius=(1, .5, .2), Subsurface_Scale=.002)), col=np.repeat(base, len(S), 0).clip(0, .95))
def iris():
    f = Mat("fibre"); c = f.att("col"); nb = f("Bump", Strength=.6, Distance=.0005, Height=f("TexNoise", Vector=f("NewGeometry", "Position"), Scale=420., Detail=3.)); fib = f.end(f.mix(.10, f.mix(.55, f("BsdfDiffuse", Color=c, Normal=nb), f("BsdfTranslucent", Color=c)), f("BsdfGlossy", Roughness=.32, Normal=nb))); cords = []
    t = Mat("tissue"); tis = t.end(t("BsdfPrincipled", Base_Color=t.att("col"), Roughness=.5, Specular_IOR_Level=.15, Subsurface_Weight=.8, Subsurface_Radius=(.9, 1., 1.), Subsurface_Scale=.06))
    b = Mat("dark"); drk = b.end(b("BsdfDiffuse", Color=(.010, .009, .010, 1)))
    V, F, C = tissue(); mesh("tissue", V, F, tis, col=C); a = np.linspace(0, 2 * pi, 90, endpoint=False); k = np.arange(90)
    mesh("lens", np.r_[np.c_[np.cos(a) * 2.2, np.sin(a) * 2.2, a * 0 + ZI - .25], [[0, 0, ZI + .1]]], np.stack([k, (k + 1) % 90, k * 0 + 90], 1), drk)
    for n, k, r0, r1, dep, wid, rad, seed, wob, skew in ((430, 26, RC - .5, RI + .1, -.02, .024, .0028, 1, .5, .03), (480, 22, RC - .6, RI + .1, -.06, .030, .0032, 11, .5, .03), (900, 8, RC - .7, RI + .1, -.03, .010, .0023, 21, .65, .10), (420, 14, RP, RC + .8, -.04, .013, .0026, 31, .5, .01), (480, 11, RP, RC + .6, -.07, .018, .0030, 61, .5, .01)):
        fine, body = strands(n, k, r0, r1, dep, wid, rad, seed, wob=wob, skew=skew); curves(f"fibres{seed}", *fine, fib); curves(f"cords{seed}", *body, fib); cords.append(body)
    close_up(cords, fib)
    th, s = np.meshgrid(np.linspace(-pi, pi, 1400, endpoint=False), np.linspace(0, 2 * pi, 16, endpoint=False)); bead = .036 + .012 * waves(ring(th, th * 0, 17, 0), 1.4, s=90) + .005 * waves(ring(th, th * 0, 40, 0), 1.5, s=91); rr = RP - .005 + bead * np.cos(s); z = relief(th, th * 0 + RP)[0] - .05 + bead * 1.3 * np.sin(s)
    i = np.arange(16)[:, None] * 1400; i2 = (np.arange(16)[:, None] + 1) % 16 * 1400; j = np.arange(1400); k = (j + 1) % 1400; r_ = Mat("ruff"); mesh("ruff", np.stack([rr * np.cos(th), rr * np.sin(th), z], -1).reshape(-1, 3), np.stack([i + j, i + k, i2 + k, i2 + j], -1).reshape(-1, 4), r_.end(r_("BsdfPrincipled", Base_Color=(.035, .016, .008, 1), Roughness=.45)))
def veins(V, c):                                                # blood vessels wander in from the corners and fork
    q = np.random.default_rng(21); S = 40; G = np.zeros((1001, 1001), np.float32); o = np.arange(-8, 9); oy, ox = np.meshgrid(o, o, indexing="ij"); todo = [(s * q.uniform(11.2, 11.9), q.uniform(-4, 4), pi * (s > 0) + q.normal(0, .4), q.uniform(.010, .034), 0) for s in (-1, 1) for _ in range(12)]
    while todo:
        x, y, a, w, g = todo.pop(); k = q.uniform(.2, .65); bend = q.normal(0, .006)
        for i in range(int(q.integers(60, 190))):
            a += q.normal(bend, .11); x, y = x + .035 * np.cos(a), y + .035 * np.sin(a)
            if x * x + y * y < 38 or x * x + y * y > 143: break
            j, i_ = round(y * S) + 500, round(x * S) + 500; G[j - 8:j + 9, i_ - 8:i_ + 9] = np.maximum(G[j - 8:j + 9, i_ - 8:i_ + 9], k * np.exp(-((ox + i_ - 500 - x * S) ** 2 + (oy + j - 500 - y * S) ** 2) / (2 * (w * S) ** 2))); w *= .997
            if g < 3 and q.random() < .016: todo.append((x, y, a + q.choice([-1, 1]) * q.uniform(.4, .9), w * .75, g + 1))
    f = [np.clip(V[..., k] * S + 500, 0, 999) for k in (1, 0)]; j, i = (v.astype(int) for v in f); u, v = f[0] - j, f[1] - i; red = (G[j, i] * (1 - u) * (1 - v) + G[j + 1, i] * u * (1 - v) + G[j, i + 1] * (1 - u) * v + G[j + 1, i + 1] * u * v) * (V[..., 2] > 0)
    c = c * (1 - sm(-2, -11, V[..., 0])[..., None] * [.34, .46, .50]); return mixc(mixc(c, (.72, .42, .36), .40 * sm(8.2, 11.8, np.hypot(V[..., 0], V[..., 1] * .6))), (.60, .12, .09), red * .8)
TINT = (.66, .68, .66, 1)                                       # what the cornea and the chamber let through
CORNEA = []
def clear(k):                                                   # k = 0: a real cornea that bends light, 1: not there; the light on the iris stays the same
    a, b = CORNEA; a.inputs["IOR"].default_value = 1.336 - .3359 * k; t = np.array(TINT[:3]); a.inputs[0].default_value = (*t ** (1 - k), 1); b.inputs[0].default_value = (*t ** (1 + k), 1)
def globe():
    m = Mat("globe"); a, b = m("BsdfGlass", IOR=1.336, Roughness=0., Color=TINT), m("BsdfTransparent", Color=TINT); CORNEA[:] = a.node, b.node; glass = m.mix(m("LightPath", "Is Shadow Ray"), a, b)
    white = m("BsdfPrincipled", Base_Color=m.att("col"), Roughness=.25, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.7, Subsurface_Radius=(1.2, .7, .5), Subsurface_Scale=.6); mat = m.end(m.mix(m.att("k", "Fac"), glass, white))
    nt, np_ = 1500, 620; ph, t = np.meshgrid(np.linspace(0, pi * .75, np_), np.linspace(0, 2 * pi, nt, endpoint=False), indexing="ij"); zc, Rc = 5.45, 7.8
    d = zc * np.cos(ph) + np.sqrt(np.maximum(0, Rc ** 2 - (zc * np.sin(ph)) ** 2)); R = np.logaddexp(d * 4, 48) / 4; V = np.stack([R * np.sin(ph) * np.cos(t), R * np.sin(ph) * np.sin(t), R * np.cos(ph)], -1); e = RIMZ(V[..., 0]) - .05 - 9 * sm(2, -2, V[..., 0]); V[..., 2] = np.where(V[..., 2] > 0, np.logaddexp(V[..., 2] * 3, e * 3) / 3, V[..., 2])
    r = np.hypot(V[..., 0], V[..., 1]); k = np.where(ph < 1.2, sm(5.65, 6.40, r + .05 * waves(V, 1., s=80) + .02 * waves(V, 5, s=81)), 1.); c = veins(V, np.array([.78, .75, .74]) * np.exp(.04 * waves(V, .5, s=82))[..., None])
    i = np.arange(np_ - 1)[:, None] * nt; j = np.arange(nt); q = (j + 1) % nt; mesh("globe", V.reshape(-1, 3), np.stack([i + j, i + nt + j, i + nt + q, i + q], -1).reshape(-1, 4), mat, k=k.ravel(), col=c.reshape(-1, 3))
# ---------- lids, lashes, brow ----------
def line(pts, soft=.7):                                         # a smooth line through (x, y) points
    a = np.array(pts, float); g = np.linspace(-20, 20, 1601); y = np.interp(g, a[:, 0], a[:, 1]); k = np.exp(-(np.linspace(-3, 3, 241) / soft) ** 2 / 2); y = np.convolve(np.pad(y, 120, "edge"), k / k.sum(), "valid"); return lambda x: np.interp(x, g, y)
UP = line([(-20, -6), (-16, -3.9), (-14, -2.0), (-12, -.7), (-10, .15), (-8.5, 1.05), (-7, 1.95), (-5.9, 2.75), (-4.6, 3.35), (-3.1, 3.95), (-1.6, 4.3), (0, 4.45), (1.8, 4.42), (3.5, 4.15), (5.2, 3.65), (6.9, 2.8), (8.6, 1.7), (9.9, .6), (11.3, -.85), (13, -1.9), (20, -4)])
LOW = line([(-20, -5), (-16, -4.05), (-12.7, -3.95), (-10.6, -3.95), (-8.5, -4.1), (-6.8, -4.35), (-5, -4.75), (-3.8, -5.1), (-2.1, -5.55), (0, -5.75), (2.2, -5.6), (4, -5.15), (5.6, -4.6), (7.1, -3.85), (8.6, -2.9), (9.65, -2.0), (11.3, -.9), (13, -1.95), (20, -4.05)])
FOLD = line([(-20, -5), (-17, -2.7), (-15.5, -.65), (-14, 1.05), (-12.9, 2.8), (-11.9, 4.1), (-10.6, 5.0), (-9.1, 5.75), (-7.4, 6.3), (-5.5, 6.6), (-3.3, 6.7), (-1.2, 6.65), (1.1, 6.5), (3.2, 6.2), (5.4, 5.95), (7.5, 5.45), (9.2, 4.8), (10.7, 4.05), (12.2, 3.1), (13.7, 1.8), (16, -.6), (20, -4)])
RIMZ = line([(-20, 8), (-11, 7.4), (-9, 6.9), (-6, 3), (0, -4), (6, 2.5), (9, 6.1), (11, 6.4), (13, 5.6), (20, 3.3)], .8)
def ball(x, y):                                                 # depth of the eyeball, carried on past its rim at the two corners
    r2 = x * x + y * y; z = np.maximum(np.sqrt(np.maximum(144 - r2, 0)), np.where(r2 < 60, 5.45 + np.sqrt(np.maximum(60.84 - r2, 0)), 0)); e = RIMZ(x); return np.logaddexp(z * 2.5, e * 2.5) / 2.5
def lid(up, nx=1300, nt=620):
    x = np.linspace(-18, 17, nx); m = (UP if up else LOW)(x); s = 1 if up else -1; c = sm(13, 10.9, x) * sm(-17, -15, x); b = ball(x, m); nose = x * (.87 + .13 * np.tanh(x / 4)); k = np.exp(-np.linspace(-3, 3, 361) ** 2 / 2); ease = lambda v: np.convolve(np.pad(v, 180, "edge"), k / k.sum(), "valid"); far = ease(ball(nose, m)); P = []
    if up:
        f = FOLD(x); fz = ease(ball(nose, f)); brow = -.016 * (np.logaddexp(x, 0)) ** 2 + .09 * np.logaddexp(-x, 0)
        for y, z in ((m + .4 * c, b - .5 * c + 1.5 * (1 - c)), (m + .02 * c, b + .10 * c + 1.5 * (1 - c)), (m - .03 * c, b + .5 * c + 1.5 * (1 - c)), (m + .08 * c, b + 1.1 * c + 1.5 * (1 - c)), (m + .42 * c, b + 1.55), (m + .95, far + 1.62), (.5 * (m + f) + .3, .5 * (far + fz) + 1.75), (f + .2, fz + 1.55), (f + 1.3, fz + .9), (f + .8, fz + 2.0), (f - .02, fz + 2.5), (f + .22, fz + 3.2), (f + 1.2, fz + 3.9), (f + 2.9, fz + 4.7 + .4 * brow), (np.maximum(f + 5, 11.5), 15.6 + brow), (np.maximum(f + 9, 17), 16.4 + brow)): P.append(np.stack([x, y, z], -1))
    else:
        for dy, dz in ((.4, -.5), (.02, .08), (.08, .42), (.26, .92), (.58, 1.42), (1.3, 1.80), (3.0, 1.80), (5.5, 1.25), (9, 1.5), (15, 2.6)): k = c if dy < 1 else 1; P.append(np.stack([x, m - dy * k, (b if dy < 1 else far) + dz * k + 1.42 * (1 - k)], -1))
    V = spline(np.stack(P, 1), nt); q = np.linspace(0, len(P) - 1, nt)[None] * np.ones((nx, 1)); d = np.abs(V[..., 1] - m[:, None]); uv = np.stack([V[..., 0], np.cumsum(np.r_["1", np.zeros((nx, 1)), np.linalg.norm(np.diff(V, axis=1), axis=-1)], 1), d * 0 + 7. * up], -1)
    out = sm(3.6, 5.2, q); w = np.stack([uv[..., 0] * .35 + .10 * uv[..., 1], uv[..., 1] * 1.5, uv[..., 2]], -1); crease = 1 - np.abs(waves(w, 1.9, s=100)).clip(0, 1); V[..., 2] += out * ((.020 if up else .022) * (crease ** 4 - .3) + .035 * waves(V * [.5, 1, .2], 1.1, s=101) + .010 * waves(V * [1, 1, .3], 4., s=102))
    skin = np.array([.82, .60, .45]) * np.exp(.07 * waves(V, .55, s=103))[..., None]; skin = mixc(skin, (.84, .46, .36), .45 * sm(.1, 1.3, waves(V, .45, s=104)) * out); wet = np.array([.36, .085, .025]); C = mixc(np.broadcast_to(wet, V.shape), skin, sm(3.1, 4.6, q))
    if up: C = mixc(C, (.34, .15, .07), sm(4.4, 5.2, q) * sm(9.6, 8.2, q) * (.25 + .7 * sm(3, -6, V[..., 0])))
    else: C = mixc(C, (.60, .30, .24), .7 * sm(4.3, 5, q) * sm(6.3, 5.0, q)); C = mixc(C, (.55, .33, .30), .5 * sm(5.2, 6.6, q) * sm(8.2, 7, q) * sm(4, -8, V[..., 0]))
    i = np.arange(nx - 1)[:, None] * nt; j = np.arange(nt - 1); F = np.stack([i + j, i + nt + j, i + nt + j + 1, i + j + 1], -1).reshape(-1, 4); return V, F if not up else F[:, ::-1], C, uv, q
def hairs(name, root, d0, d1, L, rad, mat, n=18):               # each hair turns from direction d0 to d1 along its length
    u = np.linspace(0, 1, n)[None, :, None]; d = d0[:, None] * (1 - u) ** 1.2 + d1[:, None] * (1 - (1 - u) ** 1.2); d /= np.linalg.norm(d, axis=-1, keepdims=True); X = root[:, None] + np.cumsum(d, 1) * (L[:, None, None] / n); curves(name, X, rad[:, None] * (1 - .88 * u[..., 0] ** 1.5), np.ones(3), mat)
def face():
    m = Mat("skin"); uv = m.att("place", "Vector"); warp = m("VectorMath", operation="ADD", _0=uv, _1=m("VectorMath", operation="SCALE", _0=m("TexNoise", 1, Vector=uv, Scale=1.6, Detail=3.), Scale=.55)); noise = lambda sc, d=3., **k: m("TexNoise", Vector=uv, Scale=sc, Detail=d, **k)
    dome = lambda x, y: (lambda d: m.math("MULTIPLY", d, d))(m("TexVoronoi", feature="F1", Vector=m("Mapping", Vector=warp, Scale=(x, y, 1)), Scale=1.)); rough = noise(.9); h = m.math("MULTIPLY_ADD", dome(2.5, 5.2), m.math("MULTIPLY_ADD", rough, -1.6, .1), m.math("MULTIPLY_ADD", dome(6.5, 11.), -.22, m.math("MULTIPLY", noise(5.5), .35))); wet = m.att("wet", "Fac"); blot = noise(1.1, 6., Roughness=.65)
    col = m("Mix", 2, data_type="RGBA", blend_type="MULTIPLY", _0=1., _6=m.att("col"), _7=m("ValToRGB", Fac=blot)); ramp = col.node.inputs[7].links[0].from_node.color_ramp; ramp.elements[0].position, ramp.elements[1].position = .32, .66; ramp.elements[0].color, ramp.elements[1].color = (.95, .80, .75, 1), (1.04, 1.04, 1.02, 1)
    skin = m.end(m("BsdfPrincipled", Base_Color=col, Roughness=.5, Specular_IOR_Level=.3, Normal=m("Bump", Strength=.45, Distance=.06, Height=h), Coat_Weight=m.math("MULTIPLY_ADD", wet, .1, .9), Coat_Roughness=m.math("MULTIPLY_ADD", wet, -.10, m.math("MULTIPLY_ADD", noise(2.2), .20, .05)), Coat_Normal=m("Bump", Strength=1., Distance=.075, Height=h), Subsurface_Weight=1., Subsurface_Radius=(1., .36, .2), Subsurface_Scale=.42)); roots = {}
    for up in (1, 0): V, F, C, U, q = lid(up); roots[up] = V, q; mesh("lid%d" % up, V.reshape(-1, 3), F, skin, col=C.reshape(-1, 3), place=U.reshape(-1, 3), wet=sm(4.0, 3.0, q).ravel())
    hm = Mat("hair"); hair = hm.end(hm("BsdfHairPrincipled", model="CHIANG", parametrization="MELANIN", Melanin=.84, Melanin_Redness=.6, Roughness=.28, Radial_Roughness=.35)); q = np.random.default_rng(9)
    def at(up, x, lv): V, k = roots[up]; i = np.clip(((x + 18) / 35 * (V.shape[0] - 1)).round().astype(int), 0, V.shape[0] - 1); j = np.clip((lv / k[0, -1] * (V.shape[1] - 1)).round().astype(int), 0, V.shape[1] - 1); return V[i, j]
    g = 88; c = np.sort(-10.8 + 22 * q.random(g) ** .85); c += .16 * waves(c[:, None], 3, s=110); own = np.repeat(np.arange(g), q.integers(1, 4, g)); n = len(own); x = c[own] + q.normal(0, .17, n); G = lambda s: q.normal(0, s, g)[own] + q.normal(0, s * .35, n); o = np.ones(n); L = np.interp(x, [-11, -5, 2, 6, 9, 11], [2.2, 3.0, 4.2, 6.0, 6.6, 5.4]) * np.exp(G(.20)).clip(.5, 1.25)
    s = np.interp(x, [-11, -6, -1, 3, 8, 11], [-.75, -.45, .05, .7, 1.25, 1.5]) + G(.24) - 1.5 * (x - c[own]) / L; lift = np.interp(x, [-11, -3, 2, 5, 8, 11], [.55, .85, .70, .30, -.05, -.40]) + G(.26)
    hairs("lashes", at(1, x, q.uniform(3.0, 4.2, n)), np.stack([s * .8, -.50 * o + G(.12), .9 * o], -1), np.stack([s * 1.25, lift, .3 * o], -1), L, q.uniform(.018, .034, n), hair)
    c = np.sort(q.uniform(-7.5, 10.4, 40)); x = np.repeat(c, 2) + q.normal(0, .16, 80); n = 80; s = np.interp(x, [-8, -1, 4, 10], [-.6, .05, .75, 1.2]) + np.repeat(q.normal(0, .22, 40), 2) + q.normal(0, .14, n); o = np.ones(n)
    hairs("lower", at(0, x, q.uniform(3.9, 4.6, n)), np.stack([s, -.10 * o + q.normal(0, .1, n), .95 * o], -1), np.stack([s * .65, -1.15 * o + q.normal(0, .15, n), -.15 * o], -1), np.interp(x, [-8, 0, 6, 10], [2.0, 3.0, 4.4, 4.0]) * q.uniform(.45, 1.15, n), q.uniform(.013, .025, n), hair)
    n = 900; x = q.uniform(-17, 16, n); y = 9.9 + 7 * q.random(n) ** .8; k = (y - 9.9) / 7; V, lv = roots[1]; i = ((x + 18) / 35 * (V.shape[0] - 1)).astype(int); j = np.array([np.abs(V[a, 300:, 1] - b).argmin() + 300 for a, b in zip(i, y)]); hairs("brow", V[i, j], np.stack([.9 + q.normal(0, .2, n), .15 + q.normal(0, .3, n), .5 * np.ones(n)], -1), np.stack([1. + q.normal(0, .2, n), -.25 + q.normal(0, .3, n), .0 * np.ones(n)], -1), q.uniform(2, 4.5, n), q.uniform(.025, .045, n), hair)
    dm = Mat("down"); down = dm.end(dm("BsdfHairPrincipled", model="CHIANG", parametrization="MELANIN", Melanin=.12, Roughness=.3)); n = 1100
    for up in (0, 1): V, k = roots[up]; i = q.integers(60, V.shape[0] - 60, n); j = q.integers(int(V.shape[1] * (.66 if up else .5)), V.shape[1] - 4, n); g = np.stack([.7 + q.normal(0, .3, n), q.normal(-.2, .35, n), .45 + q.normal(0, .15, n)], -1); hairs("down%d" % up, V[i, j], g, g * [1.1, 1, .1], q.uniform(.5, 1.5, n), q.uniform(.004, .008, n), down, 8)
    x = np.linspace(-6.5, 7.2, 700); a = np.linspace(0, 2 * pi, 14, endpoint=False); y = LOW(x); z = ball(x, y); rr = ((.13 + .03 * waves(x[:, None], .8, s=120) + .02 * waves(x[:, None], 4, s=121)) * np.sqrt(sm(-6.55, -4, x) * sm(7.25, 4.5, x)))[:, None]; T = np.stack([np.repeat(x[:, None], 14, 1), y[:, None] + .02 + rr * 1.1 * np.cos(a), z[:, None] + .12 + rr * np.sin(a)], -1); i = np.arange(699)[:, None] * 14; j = np.arange(14); k = (j + 1) % 14
    w = Mat("tear"); mesh("tear", T.reshape(-1, 3), np.stack([i + j, i + k, i + 14 + k, i + 14 + j], -1).reshape(-1, 4), w.end(w.mix(w("LightPath", "Is Shadow Ray"), w("BsdfGlass", IOR=1.336, Roughness=0.), w("BsdfTransparent"))))
def corners():
    n = 260; u = np.linspace(0, 1, n); x, v = np.meshgrid(np.r_[np.linspace(-17.5, -8, n), np.linspace(9, 14.5, n)], u, indexing="ij"); a, b = LOW(x) - .9, UP(x) + .9; y = a + (b - a) * v; p = np.stack([x, y, x * 0], -1); lump = 1.0 * np.exp(-((x + 14.2) / 1.5) ** 2 - ((y + 2.9) / 1.1) ** 2)
    z = ball(x, y) - .30 + lump * (1 + .10 * waves(p, 2.5, s=140)) + .05 * waves(p, 1.3, s=141) + .012 * waves(p, 6, s=145); vein = (1 - np.abs(waves(p * [1, 1.6, 1], 1.5, s=143)).clip(0, 1)) ** 9; C = np.array([.56, .25, .20]) * np.exp(.12 * waves(p, 1.6, s=142) + .05 * waves(p, 6, s=144) - .25 * lump - .55 * sm(-12.5, -9, x) * (x < 0) - .35 * vein)[..., None] * (1 - vein[..., None] * [0, .35, .3]); i = np.arange(2 * n - 1)[:, None] * n; j = np.arange(n - 1); F = np.stack([i + j, i + n + j, i + n + j + 1, i + j + 1], -1)[np.arange(2 * n - 1) != n - 1].reshape(-1, 4)
    m = Mat("flesh"); mesh("flesh", np.stack([x, y, z], -1).reshape(-1, 3), F, m.end(m("BsdfPrincipled", Base_Color=m.att("col"), Roughness=.3, Coat_Weight=1., Coat_Roughness=.05, Subsurface_Weight=.8, Subsurface_Radius=(1., .36, .2), Subsurface_Scale=.5)), col=C.reshape(-1, 3))
REST = {}
def pupil(p):                                                   # open or tighten the pupil to p mm: the whole iris stretches with it
    for o in bpy.data.objects:
        if not o.name.startswith(("fibr", "cords", "web", "grains", "tissue", "ruff")): continue
        a = o.data.attributes["position"].data
        if o.name not in REST: v = np.empty(len(a) * 3, np.float32); a.foreach_get("vector", v); REST[o.name] = v.reshape(-1, 3)
        v = REST[o.name].copy(); r = np.hypot(v[:, 0], v[:, 1]); v[:, :2] *= (np.where(r < RI, RI - (RI - r) * (RI - p) / (RI - RP), r) / r)[:, None]; a.foreach_set("vector", v.ravel()); o.data.update_tag()
def build(): iris(); globe(); face(); corners()
