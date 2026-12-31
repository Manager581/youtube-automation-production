"""timeline: the same 110-frame fight in five stages, then slow motion and a finish"""
HOOK = 66; ST = 110; S0 = HOOK; S4 = S0+4*ST; HITS = {16: 2, 50: 4, 88: 7}; EXTRA = sum(HITS.values()); SLOW = S4+ST+EXTRA; OUT_ = SLOW+84; END = OUT_+72
_t = []; c = 0
while c <= ST: _t += [float(c)]*(1+HITS.get(c, 0)); c += 1
def when(f):
    """level, fight time"""
    if f < HOOK: k = f; return 4, (80+k*.72 if k < 11 else 88 if k < 18 else 88+(k-18)*.95)
    if f < S4: return (f-S0)//ST, float((f-S0) % ST)
    if f < SLOW: return 4, _t[min(f-S4, len(_t)-1)]
    if f < OUT_: k = f-SLOW; return 4, (83+k*.25 if k < 20 else 88 if k < 30 else 88+(k-30)*.36)
    return 4, 112+(f-OUT_)*1.0
CUTS = {0, *[S0+i*ST for i in range(5)], SLOW, OUT_}
