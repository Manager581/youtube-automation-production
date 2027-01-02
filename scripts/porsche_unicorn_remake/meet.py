"""meet.py - lets a wide clip and a close-up of the same wheel meet without a seam: the wide picture is redrawn in the close-up's own geometry, hub on hub and tyre on tyre,
and lamp, arch, bumper and air intake are bent into place by a smooth field. So the camera can fly in from one clip to the other and back out again, with real surroundings around the close-up instead of mirrored ones.
The pairs were read off both pictures on a grid (fractions of the clip's width and height)."""
import numpy as np, cv2
from scipy.interpolate import RBFInterpolator
SW, SH = 1408, 2496; AR = SH / SW
rot = lambda a: np.array([[np.cos(np.radians(a)), -np.sin(np.radians(a))], [np.sin(np.radians(a)), np.cos(np.radians(a))]])      # + = clockwise on the screen
FRONT = dict(hub=((.4234, .5512), (.500, .5375)), rho=2.35, turn=-10., s=1.168, q=9.9, box=(-1.35, 1.35, -1.9, 1.9), k=700, pairs=[       # S01w frame 60 -> S01c2 frame 0
    (.536, .374, .515, .1657), (.4395, .3687, .342, .146), (.625, .378, .695, .188), (.532, .346, .480, .113), (.548, .402, .580, .218), (.758, .396, .915, .146), (.649, .438, .820, .2447), (.7766, .3146, .757, .0906),
    (.559, .4106, .622, .225), (.4597, .452, .505, .305), (.597, .5334, .795, .439), (.613, .439, .755, .236), (.863, .311, .90, .109), (.302, .657, .29, .837)],
    ring=[((.4195, .552, .176, .1773, 0.), (.455, .552, .36, .42, 0.), -19.5)])
REAR = dict(hub=((.7272, .4795), (.531, .561)), rho=3.05, turn=0., s=1., q=0., box=(-1.6, 1.25, -2.0, 2.0), k=520, pairs=[                   # S08a frame 0 -> S08b frame 0
    (.674, .33, .55, .1034), (.816, .36, .972, .2194), (.725, .321, .70, .075), (.80, .366, .939, .233), (.483, .355, .239, .15), (.685, .3575, .50, .2006), (.596, .405, .139, .351), (.667, .584, .2556, .9185),
    (.7317, .43, .611, .417), (.7937, .516, .739, .69)],
    ring=[((.728, .4775, .123, .190, 30.4), (.525, .563, .459, .541, 17.6), 0.), ((.7396, .4796, .0998, .1563, 25.3), (.5315, .565, .3755, .4836, 10.4), 0.)])      # tyre and rim: centre, short and long half axis, lean to the left
class Meet:
    def __init__(m, d):
        m.d = d; (wx, wy), (cx, cy) = d["hub"]; A = np.array(d["pairs"], float); w, c = A[:, :2].copy(), A[:, 2:].copy()
        for wide, close, t in d["ring"]:       # the same ellipse in both pictures, point for point
            for r, (x, y, a, b, lean), q in ((0, wide, 0.), (1, close, t)):
                g = np.radians(np.arange(0, 360, 30) + q); e = np.c_[a * np.cos(g), b * np.sin(g)] @ rot(-lean).T * [1, 1 / AR] + [x, y]
                if r: c = np.r_[c, e]
                else: w = np.r_[w, e]
        Uw = (w - [wx, wy]) * [1, AR] @ rot(-d["q"]).T / d["s"]; Uc = (c - [cx, cy]) * [1, AR]; m.L = rot(-d["turn"]) / d["rho"]; e = Uw - Uc @ m.L.T; far = 2.1 * np.c_[np.cos(np.radians(np.arange(0, 360, 30))), np.sin(np.radians(np.arange(0, 360, 30)))]
        m.f = RBFInterpolator(np.r_[Uc, far, [[0, 0]]], np.r_[e, far * 0, [[0, 0]]], kernel="thin_plate_spline", smoothing=.004); x0, x1, y0, y1 = d["box"]; k = m.k = d["k"]; m.w, m.h = round((x1 - x0) * k), round((y1 - y0) * k); m.c0 = np.array([-x0 * k, -y0 * k])
        n = 20; gx, gy = np.meshgrid(np.arange(-n, m.w + 2 * n, n), np.arange(-n, m.h + 2 * n, n)); u = np.c_[gx.ravel(), gy.ravel()]; u = (u - m.c0) / k; r = np.hypot(*u.T); v = m.f(u) * np.clip((2.1 - r) / .5, 0, 1)[:, None]
        m.E = cv2.warpAffine(v.reshape(*gx.shape, 2).astype(np.float32), np.array([[n, 0, -n], [0, n, -n]], float), (m.w, m.h), flags=cv2.INTER_LINEAR); m.err = np.abs(e).max()
    def canvas(m, pic, pad, track, w):
        """pic: the wide clip's picture (with pad pixels around it), track = size, turn, x, y of its hub, w = 0 plain .. 1 bent onto the close-up"""
        s, q, hx, hy = track; R = rot(q) * s * SW; J = R @ m.L / m.k; X = np.arange(m.w, dtype=np.float32) - np.float32(m.c0[0]); Y = (np.arange(m.h, dtype=np.float32) - np.float32(m.c0[1]))[:, None]; ex, ey = m.E[..., 0], m.E[..., 1]; R = (R * w).astype(np.float32); J = J.astype(np.float32)
        mx = J[0, 0] * X + J[0, 1] * Y + np.float32(hx * SW + pad); my = J[1, 0] * X + J[1, 1] * Y + np.float32(hy * SH + pad)
        if w > 0: mx = mx + R[0, 0] * ex + R[0, 1] * ey; my = my + R[1, 0] * ex + R[1, 1] * ey
        return cv2.remap(pic, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    def to_close(m):
        """canvas pixel -> pixel of the close-up's first frame (3 x 3)"""
        k = SW / m.k; cx, cy = m.d["hub"][1]; return np.array([[k, 0, cx * SW - k * m.c0[0]], [0, k, cy * SH - k * m.c0[1]], [0, 0, 1.]])
if __name__ == "__main__":
    for n, d in (("front", FRONT), ("rear", REAR)): m = Meet(d); print(n, "canvas", m.w, m.h, "largest bend", round(float(m.err * d["rho"]), 2), "W of the close-up")
