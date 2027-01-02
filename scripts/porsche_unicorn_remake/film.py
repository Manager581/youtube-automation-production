"""film.py - every frame of the 911 + unicorn remake (1080x1920, 60 fps, 669 frames). frame(f) -> float32 BGR 0..1.
The camera of the original is an edit: each shot flies in, rests for a few frames and flies out, always around one fixed point (a wheel hub, the crest), with long motion blur. ride[...] holds those paths for our clips;
they follow the numbers in measured/camera.json, which were measured on the original. The film is cut only from our own clips (edl.py), held steady by measured/track.json.
Keyframe tools, grain and light come from the GT-R remake (scripts/gtr_remake/fx.py)."""
import functools, json, os, sys, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../gtr_remake"]
from fx import K, clamp, smooth, seg
import edl, look911, meet
SC = float(os.environ.get("PU_SCALE", 1)); W, H = round(1080 * SC), round(1920 * SC); WORK = os.environ["PU_WORK"]; A = HERE + "/../../assets/porsche_unicorn_remake/"; SW, SH = 1408, 2496; N = 669
TR = json.load(open(A + "measured/track.json")); cv2.setNumThreads(int(os.environ.get("PU_THREADS", 2))); MIR = cv2.BORDER_REFLECT_101
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
PAD = 420
@functools.lru_cache(maxsize=4)
def raw_pic(clip, p): x = cv2.imread(f"{WORK}/sr/{clip}/{round(p * 10):05d}.jpg"); assert x is not None, (clip, p); return x
@functools.lru_cache(None)
def rim_weights():
    x = np.abs(np.arange(SW + 2 * PAD) - (SW + 2 * PAD - 1) / 2) - SW / 2; y = np.abs(np.arange(SH + 2 * PAD) - (SH + 2 * PAD - 1) / 2) - SH / 2; d = np.hypot(np.maximum(x, 0)[None], np.maximum(y, 0)[:, None]).astype(np.float32); s = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1)); return s(d / 70), s((d - 60) / 240)
@functools.lru_cache(maxsize=int(os.environ.get("PU_CACHE", 4)))
def pic(clip, p):
    """The clip's picture with PAD pixels of soft surroundings: mirrored along the direction of the car's own lines (so that a sill or a reflection runs on straight instead of bouncing back as a zigzag), and the further out the more out of focus."""
    x = raw_pic(clip, p); a = SLOPE.get(clip, 0); y = cv2.copyMakeBorder(x, PAD, PAD, PAD, PAD, MIR) if not a else cv2.remap(x, *slanted(a), cv2.INTER_LINEAR, borderMode=MIR); h, w = y.shape[:2]; q = cv2.resize(y, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
    for sg, k in zip((1.7, 6.5), rim_weights()): y = cv2.blendLinear(y, cv2.resize(cv2.GaussianBlur(q, (0, 0), sg), (w, h), interpolation=cv2.INTER_LINEAR), 1 - k, k)
    return y
SLOPE = dict(S01w=36, S01c2=50, S08a=41, S08b=41, S09a=45, S10=40, S11=24, S12=42, S13a=44, S13b=44, S14=44, S15b2=46, S16b2=42, S17=22)      # how steeply the car's lines climb to the right, degrees
@functools.lru_cache(None)
def slanted(a):
    t = np.tan(np.radians(a)); X, Y = np.meshgrid(np.arange(-PAD, SW + PAD, dtype=np.float32), np.arange(-PAD, SH + PAD, dtype=np.float32)); d = np.maximum(X - (SW - 1), 0) - np.maximum(-X, 0); X = X - 2 * d; Y = Y + 2 * d * np.float32(t)      # past the left or right edge: back along the line
    e = np.where((Y > SH - 1) & (d == 0), Y - (SH - 1), 0) - np.where((Y < 0) & (d == 0), -Y, 0); return cv2.convertMaps((X + 2 * e / np.float32(t)).astype(np.float32), (Y - 2 * e).astype(np.float32), cv2.CV_16SC2)
_P = np.array([[1, 0, -PAD], [0, 1, -PAD], [0, 0, 1.]])
def pad(fn): return lambda t: fn(t) @ _P
def tr(name, f):
    """size, turn, x, y of the lock point in the clip frame that stands at film frame f"""
    t = TR[name]; p = edl.src(name, f); return [float(np.interp(p, t["p"], t[k])) for k in "srxy"]
def mat(name, f, z, r, x, y, hold=0., turn=0., lock=None, wide=1.):
    """Clip picture (twice its size) -> screen. z 1 = the clip's own width fills the screen. hold / turn 1 = the clip's own push-in / turn is taken out."""
    s, q, lx, ly = tr(name, f)
    if lock: lx, ly = lock
    a = np.radians(r - turn * q); k = z * W / SW / s**hold; c, d = np.cos(a) * k, np.sin(a) * k; lx, ly = lx * SW, ly * SH
    L = np.array([[c, -d], [d, c]], np.float64)
    if wide != 1: u = np.array([np.cos(np.radians(20)), -np.sin(np.radians(20))]); L = L @ (np.eye(2) + (wide - 1) * np.outer(u, u))      # wider along the short axis of the wheel: the same car seen more from the side
    return np.c_[L, np.array([x * W, y * H]) - L @ [lx, ly]]
def blur(img, fn, f, sh=1., border=MIR, fine=3.2, most=44, flags=cv2.INTER_LINEAR, size=(SW, SH)):
    """The picture under a moving camera: the average over the open shutter (sh frames long). The point the camera holds on to stays sharp, the edges streak."""
    a, b = fn(f - sh / 2), fn(f + sh / 2); c = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1], [W / 2, H / 2, 1]], np.float64).T; i = np.linalg.inv(np.vstack([fn(f), [0, 0, 1]])) @ c; d = np.abs(a @ i - b @ i).max() / SC; n = int(clamp(d / fine, 1, most))
    if n <= 1: return cv2.warpAffine(img, fn(f), (W, H), flags=cv2.INTER_AREA if flags is None else flags, borderMode=border).astype(np.float32) / 255
    acc = np.zeros((H, W) + img.shape[2:], np.float32)
    for k in range(n): cv2.accumulate(cv2.warpAffine(img, fn(f - sh / 2 + sh * (k + .5) / n), (W, H), flags=flags, borderMode=border), acc)
    return acc / (n * 255)
def over(bg, fg, al): return bg * (1 - al[..., None]) + fg * al[..., None]
def over4(bg, rgba): return bg * (1 - rgba[..., 3:]) + rgba[..., :3]
# ------------------------------------------------------------------ the rides: z, r (turn, + = clockwise), x, y (where the held point stands on the screen)
RIDE = dict(
    front =dict(z=[(140, 1.06), (141, 1.05), (144, 1.0), (147, 1.02), (150, 1.0), (165, 1.0), (174, .98), (179, .97)], r=[(140, 1.6), (144, 1.2), (147, .2), (179, -.6)],
                x=[(140, .50), (165, .495), (168, .465), (171, .405), (174, .30), (176, .17), (178, -.02), (179, -.14)], y=[(140, .60), (141, .565), (144, .525), (147, .462), (150, .487), (153, .508), (157, .495), (165, .495), (179, .515)]),
    right =dict(z=[(176, 1.2), (178, 1.17), (181, 1.10), (184, 1.05), (190, 1.03), (200, 1.03), (207, 1.04), (214, 1.02)], r=[(176, 2.4), (181, 1.2), (190, 0), (200, 0), (207, 1.2), (214, .3)],
                x=[(176, 1.28), (177, 1.12), (178, .99), (181, .75), (184, .655), (187, .59), (190, .563), (195, .555), (201, .555), (205, .575), (208, .625), (211, .775), (213, .98), (214, 1.10)], y=[(176, .41), (181, .445), (190, .465), (214, .47)]),
    left  =dict(z=[(212, 1.04), (217, 1.02), (225, 1.02), (231, 1.06)], r=[(212, -2.6), (217, 0), (225, 0), (231, -.4)], x=[(212, -.02), (213, .10), (214, .22), (217, .395), (220, .432), (225, .435), (231, .43)], y=[(212, .44), (220, .44), (225, .44), (227, .43), (229, .40), (230, .36), (231, .30)]),
    side  =dict(z=[(229, 1.0), (231, 1.02), (234, 1.05), (238, 1.07), (244, 1.07), (249, 1.09)], r=[(229, 1.2), (238, .2), (249, -.6)], x=[(229, .50), (238, .495), (249, .49)], y=[(229, .598), (231, .590), (234, .582), (238, .577), (243, .575), (246, .579), (249, .590)]),
    door  =dict(z=[(247, 1.0), (250, 1.02), (255, 1.05), (259, 1.07), (262, 1.13), (267, 1.25)], r=[(247, .5), (255, 0), (260, .3), (264, 2.4), (267, 3.6)], x=[(247, .50), (258, .50), (264, .53), (267, .55)], y=[(247, .476), (249, .485), (252, .494), (255, .50), (259, .50), (262, .492), (264, .478), (266, .452), (267, .432)]),
    tail  =dict(z=[(265, 1.14), (267, 1.06), (270, 1.0), (276, .985), (279, .93), (282, .74), (284, .60)], r=[(265, -.8), (270, 0), (276, .2), (284, 4)], x=[(265, .50), (284, .50)], y=[(265, .52), (270, .535), (276, .53), (284, .50)]),
    rear  =dict(z=[(265, 7.2), (267, 5.3), (270, 4.1), (273, 3.9), (276, 3.65), (279, 2.95), (281, 2.25), (283, 1.82), (284, 1.69), (287, 1.48), (290, 1.38), (294, 1.315), (298, 1.28), (303, 1.265), (307, 1.28), (311, 1.335), (314, 1.45), (317, 1.65), (319, 1.80)],
                r=[(265, -2), (273, -6), (279, -11), (284, -16), (288, -10), (294, -6.4), (303, -4.8), (309, -5), (314, -4.4), (319, -3)], x=[(265, .50), (279, .50), (284, .55), (288, .62), (292, .665), (297, .69), (303, .695), (308, .69), (312, .66), (316, .585), (319, .515)], y=[(265, .50), (284, .505), (290, .485), (303, .475), (311, .48), (319, .50)]),
    wheel2=dict(z=[(318, .575), (319, .625), (322, .80), (325, .94), (328, 1.04), (331, 1.085), (334, 1.095), (337, 1.08), (340, 1.03), (343, .95), (346, .85), (349, .73), (352, .60), (354, .52)], r=[(318, -3.4), (319, -3), (322, -5), (325, -7.6), (328, -9.2), (331, -9.9), (334, -10), (337, -9.6), (340, -8.4), (343, -6.4), (346, -4), (349, -1), (352, 3), (354, 6)],
                x=[(318, .525), (319, .515), (323, .50), (334, .495), (354, .49)], y=[(318, .50), (322, .51), (328, .52), (334, .508), (354, .50)]),
    nose  =dict(z=[(353, 1.75), (354, 1.60), (356, 1.31), (358, 1.17), (360, 1.115), (363, 1.115), (365, 1.20), (367, 1.48), (369, 2.1), (370, 2.5)], r=[(353, -24), (354, -21), (357, -11), (360, -7), (363, -7.6), (366, -14), (369, -27), (370, -32)], x=[(353, .53), (356, .56), (360, .585), (364, .58), (367, .55), (370, .51)], y=[(353, .52), (357, .48), (360, .47), (364, .475), (370, .50)]),
    crest =dict(z=[(369, .68), (370, .74), (372, .88), (374, .98), (377, 1.04), (381, 1.04), (383, .98), (385, .84), (387, .66), (389, .5)], r=[(369, 27), (370, 22), (373, 8), (376, 1.5), (379, 0), (381, .6), (384, 4), (387, 14), (389, 24)], x=[(369, .5), (389, .5)], y=[(369, .5), (389, .5)]),
    tail2 =dict(z=[(388, 2.05), (390, 1.72), (393, 1.50), (396, 1.32), (399, 1.20), (402, 1.145), (405, 1.12), (409, 1.09), (412, 1.05), (416, .99), (420, .92), (423, .81), (425, .72)], r=[(388, -23), (390, -18), (393, -14), (396, -11), (400, -9), (405, -8.2), (412, -8.2), (417, -7.6), (421, -7), (425, -6)],
                x=[(388, .60), (390, .57), (394, .54), (398, .54), (405, .545), (412, .54), (425, .55)], y=[(388, .56), (390, .53), (394, .52), (400, .525), (405, .52), (425, .505)]),
    jeff  =dict(z=[(423, 1.42), (425, 1.35), (428, 1.295), (432, 1.275), (437, 1.27), (446, 1.285), (450, 1.30), (454, 1.31), (458, 1.37), (461, 1.47)], r=[(423, -21), (425, -18.6), (428, -13.8), (432, -10.8), (436, -10), (446, -10.2), (450, -10.6), (454, -12.6), (458, -17), (461, -23)],
                x=[(423, .53), (425, .545), (428, .545), (434, .525), (461, .53)], y=[(423, .66), (425, .635), (428, .60), (431, .565), (435, .525), (440, .508), (461, .50)]),
    unicorn=dict(z=[(459, 1.08), (461, 1.13), (464, 1.215), (468, 1.285), (474, 1.30), (482, 1.285), (486, 1.22), (489, 1.16), (492, 1.07), (494, .99)], r=[(459, 0), (461, -3.4), (464, -8), (468, -9.7), (474, -10), (482, -9.6), (486, -8), (489, -5.4), (492, -.5), (494, 4)], x=[(459, .42), (468, .402), (494, .41)], y=[(459, .455), (462, .425), (466, .44), (474, .44), (486, .435), (494, .46)]),
    nose2 =dict(z=[(492, 1.25), (494, 1.185), (497, 1.15), (501, 1.135), (504, 1.14), (507, 1.11), (509, 1.03), (511, .92), (513, .82)], r=[(492, -16), (494, -12), (497, -8.2), (501, -7), (505, -7.4), (509, -8.8), (513, -10.4)], x=[(492, .52), (498, .54), (506, .54), (513, .55)], y=[(492, .505), (500, .495), (513, .492)]),
    whole =dict(z=[(509, 2.06), (511, 1.84), (513, 1.57), (515, 1.36), (517, 1.22), (519, 1.15), (522, 1.13), (525, 1.145), (527, 1.19), (529, 1.28), (531, 1.40)], r=[(509, -11), (513, -10.4), (517, -9.3), (521, -8.6), (525, -9.0), (527, -9.9), (529, -11.6), (531, -14)], x=[(510, .55), (513, .557), (517, .585), (520, .595), (525, .59), (531, .57)], y=[(510, .492), (515, .486), (519, .48), (531, .49)]),
    haunch=dict(z=[(529, 1.52), (531, 1.39), (534, 1.285), (537, 1.215), (540, 1.17), (543, 1.115), (546, 1.04), (549, .87), (552, .67), (556, .44)], r=[(529, -16), (531, -13.6), (534, -10), (537, -8.4), (541, -7.5), (546, -6.5), (552, -2), (556, 3)], x=[(529, .5), (556, .5)], y=[(529, .5), (556, .5)]),
    doors =dict(z=[(551, 5.2), (553, 4.45), (555, 3.85), (557, 3.2), (559, 2.65), (562, 2.12), (565, 1.72), (567, 1.48), (570, 1.35), (573, 1.275), (577, 1.225), (582, 1.215), (588, 1.235), (592, 1.31), (596, 1.50), (599, 1.76), (600, 1.88)], r=[(551, -4), (556, -6), (562, -8), (566, -15.5), (569, -11), (573, -8.2), (578, -6.6), (588, -6.8), (593, -9.6), (597, -14.4), (600, -20)],
                x=[(551, .5), (564, .5), (567, .53), (570, .525), (574, .49), (580, .455), (588, .455), (595, .475), (600, .50)], y=[(551, .5), (563, .51), (565, .54), (567, .615), (570, .61), (574, .58), (579, .548), (588, .535), (600, .505)]),
    pipes =dict(z=[(598, .86), (600, .93), (603, 1.0), (606, 1.05), (610, 1.10), (615, 1.15), (619, 1.22), (623, 1.33), (626, 1.50), (629, 1.78), (632, 2.3), (634, 2.85), (636, 3.6)], r=[(598, 2), (600, -1), (603, -4), (607, -6.4), (612, -7.6), (617, -8), (622, -9.4), (627, -12), (631, -16), (636, -25)], x=[(598, .55), (606, .55), (620, .555), (630, .53), (636, .52)], y=[(598, .60), (603, .555), (608, .565), (615, .57), (624, .55), (636, .515)]),
    friends=dict(z=[(634, 1.0), (636, 1.08), (639, 1.17), (643, 1.255), (648, 1.325), (654, 1.385), (660, 1.465), (664, 1.57), (667, 1.75), (669, 2.0)], r=[(634, 2), (636, -2), (639, -6.4), (643, -9.4), (648, -11), (655, -12), (661, -13.2), (665, -15.4), (669, -22)], x=[(634, .50), (640, .47), (648, .455), (660, .455), (669, .48)], y=[(634, .32), (637, .36), (641, .41), (645, .435), (652, .43), (669, .44)]),
)
TURN = dict(rear=1., tail2=1., doors=1., friends=.6, left=1., nose=1., right=1., whole=1., pipes=0., wheel2=1.)        # shots whose own levelling-out is taken back, because the original keeps its lean
LOCK = dict()
WIDE = dict(nose2=[(505, 1.), (507.5, .965), (509.5, .91), (511.5, .852), (513.5, .80)], whole=[(509.5, 1.26), (511.5, 1.174), (513.5, 1.09), (515.5, 1.03), (518, 1.), (523, 1.), (525.5, 1.035), (527.5, 1.10), (529.5, 1.19), (531, 1.26)])      # 493-529 is one orbit in the original: the wheel stays where it is while the car turns its nose to us. Our two clips meet on the same wheel at 511/512
SHUT = dict(front=[(140, 2.6), (150, 1.6), (165, 1.2), (179, 1.7)], right=[(176, 1.7), (190, 1.2), (214, 1.7)], left=[(212, 1.6), (220, 1.), (226, 1.3), (231, 1.8)], side=[(229, 1.8), (236, 1.), (249, 1.8)], door=[(247, 1.8), (254, 1.), (267, 1.8)], tail=[(265, 1.6), (284, 2.)],
            rear=[(265, 1.6), (284, 2.4), (300, 1.4), (319, 2.2)], wheel2=[(318, 2.2), (334, 1.2), (354, 2.4)], nose=[(353, 2.2), (361, 1.), (370, 1.9)], crest=[(369, 1.8), (379, 1.), (389, 1.9)], tail2=[(388, 1.9), (404, 1.2), (425, 2.2)], jeff=[(423, 2.2), (436, 1.), (450, 1.), (461, 2.2)], unicorn=[(459, 2.2), (470, 1.), (482, 1.), (494, 2.2)],
            nose2=[(492, 2.2), (502, 1.1), (512, 2.2)], whole=[(511, 2.2), (520, 1.), (531, 2.2)], haunch=[(529, 2.2), (540, 1.5), (556, 1.8)], doors=[(551, 1.8), (567, 2.1), (582, 1.), (600, 2.2)], pipes=[(598, 2.), (612, 1.2), (636, 1.9)], friends=[(634, 2.2), (647, 1.), (660, 1.), (669, 2.4)])
def ride(name, t, f):
    k = RIDE[name]; return mat(name, f, K(t, *k["z"]), K(t, *k["r"]), K(t, *k["x"]), K(t, *k["y"]), turn=TURN.get(name, 0.), lock=LOCK.get(name), wide=K(t, *WIDE[name]) if name in WIDE else 1.)
def shot(name, f, sh=None): d = edl.L[name]; return blur(pic(d["clip"], edl.src(name, f)), pad(lambda t: ride(name, t, f)), f, sh or K(f, *SHUT[name]))
# ------------------------------------------------------------------ the first shot: one flight from the whole car into the front wheel, out of two clips that meet at the same wheel size
TYRE = dict(wide_in=.31, wide_out=.31, wheel=.73)      # tyre width in the clip's first frame, in frame widths
D1 = [(0, .322), (9, .345), (18, .38), (27, .42), (36, .468), (45, .523), (54, .59), (63, .66), (72, .73), (81, .79), (90, .828), (102, .842), (112, .845), (117, .83), (120, .805), (123, .765), (126, .71), (129, .645), (132, .57), (135, .49), (138, .41), (141, .34)]
T1 = [(0, -.5), (9, -3.), (18, -6.), (27, -8.8), (36, -11.), (45, -12.8), (54, -14.2), (63, -15.2), (72, -15.8), (84, -16.), (110, -16.), (117, -15.), (123, -12.6), (129, -9.), (135, -4.), (141, 3.)]
@functools.lru_cache(None)
def meeting(n): return meet.Meet(meet.FRONT if n == "front" else meet.REAR)
@functools.lru_cache(None)
def feather(): x = np.minimum(np.arange(SW), np.arange(SW)[::-1]) / (.085 * SW); y = np.minimum(np.arange(SH), np.arange(SH)[::-1]) / (.085 * SW); d = np.clip(np.minimum(x[None], y[:, None]), 0, 1).astype(np.float32); return (d * d * (3 - 2 * d))[..., None]
@functools.lru_cache(maxsize=2)
def soft_edged(clip, p): x = raw_pic(clip, p); m = feather(); return np.dstack([x * m, m * 255]).astype(np.uint8)
def covers(M, m=.09):
    """True when the clip's own picture, without its soft edge, fills the whole screen"""
    q = np.linalg.inv(np.vstack([M, [0, 0, 1]])) @ np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], float).T; return q[0].min() > m * SW and q[0].max() < (1 - m) * SW and q[1].min() > m * SW and q[1].max() < SH - m * SW
def meet_frame(n, wide, close, f, base, top, sh, bend, a):
    """The wide clip in the close-up's geometry (base), the close-up (top) over it with a soft edge, as strongly as a says."""
    if a > .995 and covers(top(f - sh / 2)) and covers(top(f + sh / 2)): return blur(raw_pic(edl.L[close]["clip"], edl.src(close, f)), top, f, sh)
    m = meeting(n); c = m.canvas(pic(edl.L[wide]["clip"], edl.src(wide, f)), PAD, tr(wide, f), bend); T = m.to_close(); x = blur(c, lambda t: base(t) @ T, f, sh)
    return x if a < .003 else over4(x, blur(soft_edged(edl.L[close]["clip"], edl.src(close, f)), top, f, sh, border=cv2.BORDER_CONSTANT) * a)
def fly(name, t, f, plain=False):
    s, q, lx, ly = tr(name, f); hub = None
    if plain: s, q, hub = 1., 0., meet.FRONT["hub"][1]
    M = mat(name, f, K(t, *D1) / (TYRE[name] * s), K(t, *T1) + (10. if name == "wheel" else 0.) - q, K(t, (0, .49), (60, .495), (141, .495)), K(t, (0, .497), (141, .50)), lock=hub); return M
def opening(f):
    sh = K(f, (0, 4.2), (30, 3.6), (60, 2.8), (86, 1.4), (110, 1.2), (122, 2.4), (141, 2.6)); wide = "wide_in" if f < 80 else "wide_out"
    if f <= 46 or f >= 137: return blur(pic("S01w", edl.src(wide, f)), pad(lambda t: fly(wide, t, f)), f, sh)
    a = smooth((f - 57) / 4.5) * (1 - smooth((f - 119) / 4.5)); return meet_frame("front", wide, "wheel", f, lambda t: fly("wheel", t, f, True), lambda t: fly("wheel", t, f), sh, smooth((f - 46) / 11) * (1 - smooth((f - 124) / 13)), a)
# ------------------------------------------------------------------ cut-outs
@functools.lru_cache(None)
def cutout(clip, p, dark=1., soft=1.2):
    """Car cut out of its picture, colour multiplied in, 4 channels, uint8. Mask: work/mask/<clip>_<p>.png (vt/cut)."""
    x = raw_pic(clip, p) * np.float32(dark); m = cv2.imread(f"{WORK}/mask/{clip}_{round(p * 10):05d}.png", 0).astype(np.float32) / 255; m = cv2.resize(m, (SW, SH), interpolation=cv2.INTER_CUBIC); m = cv2.GaussianBlur(np.clip((m - .3) / .5, 0, 1), (0, 0), soft); return np.dstack([x * m[..., None], m * 255]).astype(np.uint8)
@functools.lru_cache(None)
def fender():
    x = cutout("S15b2", 46., .5).astype(np.float32); m = np.zeros((SH, SW), np.float32); q = np.array([(.10, .62), (.25, .51), (.45, .445), (.60, .385), (.67, .392), (.735, .412), (.80, .445), (.87, .52), (.85, .58), (.70, .62), (.25, .80), (.08, .74)]) * [SW, SH]
    cv2.fillPoly(m, [q.astype(np.int32)], 1.); m = cv2.GaussianBlur(m, (0, 0), 7); return (x * m[..., None]).astype(np.uint8)
def lay(bg, rgba, fn, f, sh=1.2, al=1.): y = blur(rgba, fn, f, sh, border=cv2.BORDER_CONSTANT); return over4(bg, y * al)
# the rim of the rear wheel in S08a: an ellipse around the hub (half axes in clip pixels x 2, lean)
RIM = (242., 158., 22.)
@functools.lru_cache(None)
def rim():
    x = raw_pic("S08a", 0.); m = np.zeros((SH, SW), np.float32); _, _, lx, ly = tr("rear", 284); cv2.ellipse(m, ((lx * SW, ly * SH), (RIM[1] * 2 * 1.02, RIM[0] * 2 * 1.02), -RIM[2]), 1., -1, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 3); return np.dstack([x * m[..., None], m * 255]).astype(np.uint8)
def rear_wheel(f):
    """S08a flies at the rear wheel and becomes S08b at the same wheel size; on the way out the camera backs off into S08a again."""
    m = meet.REAR; s, _, hx, hy = tr("rear", f); sh = K(f, *SHUT["rear" if f < 319 else "wheel2"]); hub = m["hub"][1]
    def base(t):       # the close-up's first frame on the screen
        if f < 319: n, z = "rear", K(t, *RIDE["rear"]["z"]) * s / m["rho"]
        else: n, z = "wheel2", K(t, *RIDE["wheel2"]["z"])
        k = RIDE[n]; return mat("wheel2", f, z, K(t, *k["r"]), K(t, *k["x"]), K(t, *k["y"]), lock=hub)
    top = (lambda t: ride("wheel2", t, f)) if f >= 319 else (lambda t: mat("wheel2", f, K(t, *RIDE["rear"]["z"]) * s / m["rho"], K(t, *RIDE["rear"]["r"]), K(t, *RIDE["rear"]["x"]), K(t, *RIDE["rear"]["y"]), turn=1.))
    return meet_frame("rear", "rear", "wheel2", f, base, top, sh, smooth((f - 311) / 7), smooth((f - 314.5) / 4))
def through_wheel(f):
    """S07 is seen through the empty rim of the next car's wheel; the rim itself sits small in the middle and grows into its place."""
    x = shot("tail", f); k = RIDE["rear"]; big = blur(pic("S08a", 0.), pad(lambda t: ride("rear", t, 284)), f, 2.4, most=40); z = K(f, *k["z"]); r = np.radians(K(f, *k["r"]) - RIM[2]); cx, cy = K(f, *k["x"]) * W, K(f, *k["y"]) * H; e = z * W / SW; u, v = (XX - cx) * np.cos(r) + (YY - cy) * np.sin(r), -(XX - cx) * np.sin(r) + (YY - cy) * np.cos(r)
    # the hole starts as a round window and takes the wheel's own shape as it gets there
    q = smooth((f - 272) / 9); a, b = RIM[1] * e * (1 + .25 * (1 - q)), RIM[0] * e * (1 - .12 * (1 - q)); d = np.sqrt((u / a)**2 + (v / b)**2); soft = K(f, (265, .10), (273, .035), (279, .10), (284, .16)); hole = 1 - smooth((d - 1 + soft) / (2 * soft)); ring = np.exp(-((d - 1.03) / .10)**2)
    big = big * (1 - .55 * ring[..., None] * (1 - q)); y = over(big, x, hole); g = K(f, (265, .30), (270, .34), (276, .38), (279, .47), (282, .74), (284, 1.0)); zr = K(284, *k["z"])
    fn = lambda t: mat("rear", 284, zr * K(t, (266.3, .04), (267, .45), (268, .82), (269.6, 1.), (284, 1.)) * K(t, (265, .30), (270, .34), (276, .38), (279, .47), (282, .74), (284, 1.0)), K(t, *k["r"]) + 40 * (1 - smooth((t - 266) / 18)), K(t, *k["x"]), K(t, *k["y"]), turn=1.); return y if f < 267 else lay(y, rim(), fn, f, 1.2)      # as in the original: first the plain tail, then the small wheel is there within three frames
# the crest of S09b, cut out by its own shape; and the hood without it
CREST = (.491, .4955); CF = 46.
@functools.lru_cache(None)
def crest_cut():
    x = raw_pic("S09b", CF); y = x.astype(np.float32); hsv = cv2.cvtColor(x, cv2.COLOR_BGR2HSV); g = ((hsv[..., 1] > 70) & (hsv[..., 2] > 90)).astype(np.uint8); b = np.zeros((SH, SW), np.uint8); cv2.ellipse(b, (int(CREST[0] * SW), int(CREST[1] * SH)), (int(.135 * SW), int(.068 * SH)), 0, 0, 360, 1, -1); g = cv2.morphologyEx(g * b, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    c, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = cv2.convexHull(max(c, key=cv2.contourArea)); m = np.zeros((SH, SW), np.float32); cv2.drawContours(m, [c], -1, 1., -1); m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), 1.3); return np.dstack([y * m[..., None], m * 255]).astype(np.uint8), m
@functools.lru_cache(None)
def hood():
    x = raw_pic("S09b", CF); m = cv2.dilate(crest_cut()[1], np.ones((61, 61))); k = cv2.resize(x, (SW // 8, SH // 8), interpolation=cv2.INTER_AREA); y = cv2.resize(cv2.inpaint(k, (cv2.resize(m, (SW // 8, SH // 8)) > .05).astype(np.uint8), 5, cv2.INPAINT_TELEA), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]; y = cv2.GaussianBlur(x * (1 - m) + y * m, (0, 0), 11); return np.clip(255 * (y / 255)**1.7 * .46, 0, 255).astype(np.uint8)      # out of focus: sharp drops would smear into a star field
def crest_at(t, f): return mat("macro", f, K(t, (541, .62), (545, .60), (548, .57), (551, .535), (553, .51), (555, .445), (557, .372), (559, .308), (562, .244), (565, .204)), K(t, (541, 20), (546, 62), (550, 74), (556, 76), (565, 74)), K(t, (541, .84), (543, .665), (545, .555), (547, .512), (549, .50), (565, .50)), K(t, (541, .455), (543, .478), (546, .495), (549, .50), (565, .50)), lock=CREST)
def into_hood(f):
    """S14 is seen through a soft round hole in the next car's hood, which closes around the crest; then the camera backs off and the whole car is there."""
    x = shot("haunch", f) if f < 557 else None; c = crest_cut()[0]
    if f >= 545:
        hd = blur(hood(), lambda t: mat("macro", f, K(t, (545, 1.75), (549, 1.5), (553, 1.24), (558, 1.0)), K(t, (545, 52), (552, 68), (558, 74)), .5, .5, lock=CREST), f, 2.)
        if f >= 551: w = smooth((f - 551.5) / 3.5); dk = K(f, (553, .50), (556, .55), (560, .70), (564, .92), (566, 1.)); hd = hd * (1 - w) + shot("doors", max(f, 553)) * (w * dk) if w < 1 else shot("doors", f) * dk
        if x is not None: R = K(f, (544, 1.25), (545, .92), (546, .68), (547, .55), (548, .445), (550, .29), (552, .19), (554, .115), (556, .05), (557, .0)) * W; d = np.hypot(XX - .5 * W, YY - .5 * H); s = max(4., .17 * R + 12 * SC); hd = over(hd, x, 1 - smooth((d - R + s) / (2 * s)))
        x = hd
    a = 1 - smooth((f - 559) / 5); return lay(x, c, lambda t: crest_at(t, f), f, K(f, (543, 2.2), (549, 1.2), (565, 1.2)), a) if a > .01 else x
# ------------------------------------------------------------------ light
SKY = dict(jeff=(423, [(-.3, .36), (0, .278), (.1, .242), (.2, .225), (.3, .20), (.4, .185), (.5, .165), (.6, .15), (.7, .135), (.8, .115), (.87, .10), (.93, .09), (1., .073), (1.3, .0), (1.3, -.17), (-.3, -.17)]),
           doors=(565, [(-.3, .53), (0, .387), (.1, .335), (.2, .27), (.28, .215), (.35, .17), (.45, .13), (.52, .095), (.6, .045), (.65, .01), (.85, -.17), (-.3, -.17)]))      # film frame whose clip frame the ridge was traced in, the sky above it
@functools.lru_cache(None)
def sky_shape(n): m = np.zeros((SH + 2 * PAD, SW + 2 * PAD), np.uint8); cv2.fillPoly(m, [(np.array(SKY[n][1]) * [SW, SH] + PAD).astype(np.int32)], 255); return cv2.GaussianBlur(m, (0, 0), 9)
def sky_at(n, f):
    """The traced sky, moved and smeared exactly like the shot it belongs to."""
    r = SKY[n][0]; (s, q, *_), (s0, q0, *_) = tr(n, f), tr(n, r); k = RIDE[n]; t1 = TURN.get(n, 0.)
    return blur(sky_shape(n), pad(lambda t: mat(n, r, K(t, *k["z"]) * s / s0, K(t, *k["r"]) + (1 - t1) * (q - q0), K(t, *k["x"]), K(t, *k["y"]), turn=t1)), f, K(f, *SHUT[n]))
def flash(x, k, sky=None):
    """The cut lands on a burst of light: the sky and the lamps burn out and bloom, the ground gets lighter, the black paint stays black."""
    if k < .004: return x
    l = x.max(2, keepdims=True); hot = smooth_a((l - .56) / .26); g = cv2.GaussianBlur(cv2.resize(x * hot, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 20 * SC); g = cv2.resize(g, (W, H)); mid = smooth_a((l - .22) / .3)
    if sky is not None:      # dark clouds: the marked sky itself lights up and spills over the ridge
        q = cv2.resize(cv2.GaussianBlur(cv2.resize(sky, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9 * SC), (W, H)); x = np.clip(x * (1 + k * (.45 * mid + .2 * hot)), 0, 1); return 1 - (1 - x) * (1 - np.clip(k * (1. * sky + .5 * q * (1 - sky)), 0, 1))[..., None]
    return 1 - (1 - np.clip(x * (1 + k * (.32 * mid + 1.7 * hot)), 0, 1)) * (1 - np.clip(g * .5 * k, 0, 1))
def smooth_a(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
FLASH = [(-2, 0), (138, 0), (140, .55), (141, .9), (144, .62), (147, .34), (150, .16), (154, 0), (282, 0), (284, .8), (286, 1.0), (289, .62), (292, .32), (297, 0), (422, 0), (424, .7), (426, 1.0), (428, .88), (431, .48), (435, .16), (439, 0), (563, 0), (565, .5), (566, .92), (569, 1.0), (572, .84), (576, .48), (582, .15), (588, 0), (670, 0)]
# ------------------------------------------------------------------ the film
VEIL = {140: .05, 177: .15, 213: .22, 230: .20, 265: .05, 353: .05, 388: .06, 424: .10, 460: .10, 493: .07, 530: .06, 599: .05, 600: .06, 636: .05}      # cuts are hard; on the frame at the cut the original lays a thin veil of light over the picture (share of light grey)
EV = json.load(open(A + "measured/light.json"))["ev"] if os.path.exists(A + "measured/light.json") and os.environ.get("PU_EV", "1") != "0" else [0.] * N      # exposure in stops, frame by frame: measure/ride.py
SPAN = [("front", 141, 177), ("right", 178, 212), ("left", 213, 230), ("side", 231, 247), ("door", 248, 265), ("rear", 284, 309), ("nose", 353, 369), ("crest", 370, 388), ("tail2", 389, 423), ("jeff", 424, 459), ("unicorn", 460, 492), ("nose2", 493, 511), ("whole", 512, 529), ("haunch", 530, 542), ("doors", 566, 599), ("pipes", 600, 635), ("friends", 636, 668)]
def raw(f):
    if f <= 140:
        x = opening(f)
        if f >= 125: x = lay(x, cutout("S02", 25.), lambda t: mat("front", 140, K(t, (124, .03), (126, .06), (129, .125), (132, .235), (135, .39), (138, .66), (141, 1.05)), K(t, (124, 16), (132, 8), (141, 1.6)), .495, K(t, (124, .50), (135, .50), (141, .565))), f, 1.3, smooth((f - 124) / 2))
        return x
    if 266 <= f <= 283: return through_wheel(f)
    if 310 <= f <= 352: return rear_wheel(f)
    if 543 <= f <= 565: return into_hood(f)
    if f in (510, 511, 512, 513): a = {510: .12, 511: .36, 512: .68, 513: .90}[f]; return shot("nose2", f) * (1 - a) + shot("whole", f) * a
    n = next(n for n, a, b in SPAN if a <= f <= b); x = shot(n, f)
    if 412 <= f <= 423:      # the next car's nose comes in from the left and wipes the picture
        x = lay(x, cutout("S03", 20., .5), lambda t: mat("right", 196, K(t, (411, .80), (424, 1.0)), K(t, (411, -34), (424, -26)), K(t, (411, -.42), (414, -.30), (417, -.13), (420, .10), (423, .42), (425, .74)), K(t, (411, .47), (424, .44))), f, 1.8)
    if 600 <= f <= 611:      # the front of the same car drops out of the picture at the bottom, as if the camera had flown over it
        x = lay(x, fender(), lambda t: mat("doors", 599, K(t, (598, 1.5), (611, 1.75)), K(t, (598, -14), (604, -4), (611, 4)), K(t, (598, .33), (600, .27), (603, .22), (606, .21), (611, .20)), K(t, (598, .90), (600, .965), (603, 1.03), (606, 1.10), (611, 1.24)), lock=(.76, .50)), f, 2.)
    return x
def frame(f):
    n = next((n for n, a, b in SPAN if a <= f <= b), "wheel2" if 319 <= f <= 352 else None); g = "road" if f >= 424 and f < 635 else "yard" if f >= 635 else "wood"; x = raw(f); x = look911.grade(x, g, f); k = K(f, *FLASH); x = flash(x, k, sky_at("jeff" if f < 500 else "doors", f) if g == "road" and k > .004 else None); x = look911.expose(x, EV[f]); v = VEIL.get(f, 0); x = x + v * (np.float32([.70, .69, .67]) - x) if v else x; return look911.finish(x, f, K(f, *SHUT[n]) if n else 2., SC)
