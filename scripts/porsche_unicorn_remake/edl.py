"""edl.py - the cut list of the remake: which moment of which clip stands at which frame of the film (60 fps, 669 frames, the original's own shot table).
L: name of the layer -> clip, first and last film frame, clip frame at the first film frame, clip frames per film frame, lock = the point of the clip the camera holds on to (x, y at clip frame 'base').
Cars run at one clip frame per film frame (2.5 x speed, like the original). Wherever Jeff or the unicorn is in the picture it is .6, with real in-between frames, so that nobody moves like in a silent film."""
L = dict(
    wide_in =dict(clip="S01w",  f=(0, 64),    p0=0,  v=1.0, lock=(.495, .526), base=0),
    wheel   =dict(clip="S01c2", f=(46, 129),  p0=0,  v=.4,  lock=(.500, .543), base=0),
    wide_out=dict(clip="S01w",  f=(116, 141), p0=27, v=-1., lock=(.495, .526), base=0),
    front   =dict(clip="S02",   f=(140, 179), p0=25, v=1.0, lock=(.500, .474), base=25),
    right   =dict(clip="S03",   f=(176, 214), p0=0,  v=1.0, lock=(.570, .451), base=0),
    left    =dict(clip="S04",   f=(212, 231), p0=2,  v=1.0, lock=(.437, .412), base=2),
    side    =dict(clip="S05",   f=(229, 249), p0=12, v=1.0, lock=(.466, .588), base=12),
    door    =dict(clip="S06",   f=(247, 267), p0=8,  v=1.0, lock=(.500, .500), base=8),
    tail    =dict(clip="S07",   f=(265, 284), p0=32, v=1.0, lock=(.500, .560), base=32),
    rear    =dict(clip="S08a",  f=(284, 319), p0=0,  v=1.0, lock=(.729, .483), base=0),
    wheel2  =dict(clip="S08b",  f=(318, 354), p0=0,  v=.8,  lock=(.530, .560), base=0),
    nose    =dict(clip="S09a",  f=(353, 370), p0=40, v=1.0, lock=(.610, .450), base=40),
    crest   =dict(clip="S09b",  f=(369, 389), p0=26, v=1.0, lock=(.500, .500), base=26),
    tail2   =dict(clip="S10",   f=(388, 425), p0=0,  v=1.0, lock=(.550, .537), base=0),
    jeff    =dict(clip="S11",   f=(423, 461), p0=92, v=.6,  lock=(.500, .500), base=92),
    unicorn =dict(clip="S12",   f=(459, 494), p0=16, v=.6,  lock=(.410, .380), base=16),
    nose2   =dict(clip="S13a",  f=(492, 512), p0=6,  v=1.0, lock=(.520, .546), base=6),
    whole   =dict(clip="S13b",  f=(511, 531), p0=7,  v=1.0, lock=(.600, .540), base=7),
    haunch  =dict(clip="S14",   f=(529, 556), p0=4,  v=1.0, lock=(.515, .529), base=4),
    macro   =dict(clip="S09b",  f=(542, 562), p0=36, v=1.0, lock=(.500, .500), base=26),
    doors   =dict(clip="S15b2", f=(553, 600), p0=0,  v=1.0, lock=(.428, .583), base=0),
    pipes   =dict(clip="S16b2", f=(598, 636), p0=0,  v=1.0, lock=(.540, .610), base=0),
    friends =dict(clip="S17",   f=(634, 669), p0=26, v=.6,  lock=(.420, .400), base=26),
)
def src(name, f):
    """Clip frame (to a fifth) that stands at film frame f."""
    d = L[name]; a, b = d["f"]; return round((d["p0"] + d["v"] * (min(max(f, a), b) - a)) * 5) / 5
def needed():
    """{clip: sorted clip frames the film uses}"""
    o = {}
    for n, d in L.items(): o.setdefault(d["clip"], set()).update(src(n, f) for f in range(d["f"][0], d["f"][1] + 1))
    return {k: sorted(v) for k, v in o.items()}
if __name__ == "__main__":
    n = needed(); print({k: (len(v), v[0], v[-1], any(x % 1 for x in v)) for k, v in n.items()}, sum(map(len, n.values())))
