"""timeline. d is the duel clock: 0 = both on guard, 116 = the last cut"""
HOOK = 72; WALK = 72; SEE = 180; DUEL = 250; END = 700; SHOW = 596; CLASH = {30: 7, 58: 5}
_t = []; c = -10
while c <= 480: _t += [float(c)]*(1+CLASH.get(c, 0)); c += 1
def when(f):
    if f < HOOK: return 103+f*.5 if f < 26 else 116 if f < 30 else 116+(f-30)*.8
    if f < DUEL: return -10-(DUEL-f)
    return _t[f-DUEL]
def at(d): return DUEL+_t.index(float(d))      # frame when the duel clock first shows d
AFTER = at(128); OUTR = at(196); CUTS = {0, WALK, SEE, DUEL, OUTR}
CUT = at(116)
