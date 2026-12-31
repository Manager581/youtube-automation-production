"""one swing, eight versions: each cycle adds one more thing"""
import numpy as np, math
CY = 66; HIT = 36; HOOK = 66; NCY = 8; SPLIT = HOOK+NCY*CY; OUT_ = SPLIT+72; END = OUT_+66; L = 2.45
def cyc(f):
    """level, frame within the cycle, speed of time after contact"""
    if f < HOOK: return 7, f+20, 1.0
    if f < SPLIT: return (f-HOOK)//CY, (f-HOOK) % CY, 1.0
    if f < OUT_: return -1, 0, 1.0
    return 7, f-OUT_+29, .22
def stop(lv): return 5 if lv >= 3 else 0
def after(lv, k, sp=1.0):   # seconds*30 of motion since contact, with the freeze taken out
    t = k-HIT; return -1 if t < 0 else 0 if t < stop(lv) else (t-stop(lv))*sp
e = lambda x: min(max(x,0),1)**2*(3-2*min(max(x,0),1))
HOOKING = [False]
def angle(lv, k, sp=1.0):
    if lv < 0: return 72
    if k < HIT:
        if lv == 0: return 72 if k < 12 else 72*(1-(k-12)/24)
        if lv == 1: return 72+42*e(k/18) if k < 22 else 114*(1-(k-22)/14)
        return 72+42*e(k/20)+2*e((k-20)/8) if k < 28 else 116*(1-((k-28)/8)**2.6)
    t = after(lv, k, sp); back = 0 if sp < 1 or HOOKING[0] else e((k-57)/9)*72
    if lv < 3: return back
    if lv == 3: return 11*math.exp(-t/5)*abs(math.sin(t*.42))+back
    d = -17*min(1, t/3); return d+(8*math.exp(-(t-3)/4)*abs(math.sin((t-3)*.5)) if t > 3 else 0)+back*(89/72)
def shake(lv, k, sp=1.0): t = after(lv, k, sp); return 0 if lv < 5 or t < 0 else math.exp(-t/7)*(1 if k-HIT >= stop(lv) else .0)
