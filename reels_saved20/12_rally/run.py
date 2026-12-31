"""the track: one curve, one ground formula, one falling-body rule. Shared by scene, interface and sound"""
import numpy as np
END = 780
def px(y): return 24*np.sin(y/95)+8*np.sin(y/43+1)
sp = 1.12+.1*np.sin(np.arange(END+60)/47)+.05*np.sin(np.arange(END+60)/19); S = np.concatenate([[0],np.cumsum(sp)])   # metres along y at each frame
LIPS = [-17.0]+[float(S[f]) for f in (318, 585)]; CPS = [float(S[f]) for f in (165, 440, 735)]
def ramp(y, c, A=2.4): return np.where(y < c, A*np.clip((y-c+15)/15, 0, 1)**2, A*np.exp(-((y-c)/3.2)**2))
def road(y): return 1.5*np.sin(y/41)+.7*np.sin(y/19+.6)+sum(ramp(y, c) for c in LIPS)
_g = np.random.RandomState(4).rand(256,256)
def vn(x, y): i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); a = lambda p, q: _g[(i+p) % 256, (j+q) % 256]; return (a(0,0)*(1-u)+a(1,0)*u)*(1-v)+(a(0,1)*(1-u)+a(1,1)*u)*v
def dunes(x, y): r = 1-np.abs(2*vn(x/46+7, y/60+3)-1); return 15*r**1.6+7*vn(x/19, y/27)+1.2*vn(x/6, y/8)-6
def ground(x, y): x, y = np.asarray(x, float), np.asarray(y, float); d = np.abs(x-px(y)); w = np.clip((d-5.5)/24, 0, 1); w = w*w*(3-2*w); return road(y)*(1-w)+dunes(x, y)*w+np.clip(d-60,0,None)*.1
# the car: rides the road, and when the road drops away gravity takes over
Z = np.zeros(END+60); AIR = np.zeros(END+60, bool); z, vz = float(road(-20)), 0.0; n = 10; G = 22.0
for f in range(-30, END+60):
    for k in range(n):
        y = S[max(f,0)]+(sp[max(f,0)]*(k/n) if f >= 0 else (f+k/n)*sp[0]); y2 = y+sp[max(f,0)]/n; dt = 1/30/n; r2 = float(road(y2)); vz -= G*dt; z += vz*dt; air = z > r2+.02
        if z <= r2: vz = max(vz, (r2-float(road(y)))/dt); z = r2; vz = min(vz, (r2-float(road(y)))/dt+.0)
    if f >= 0: Z[f] = z; AIR[f] = air
_r = np.flatnonzero(np.diff(np.concatenate([[0],AIR.astype(int),[0]]))); AIR[:] = False
for _a, _b in zip(_r[::2], _r[1::2]):
    if _b-_a > 12: AIR[_a:_b] = True   # only real jumps count, not a bump between two samples
def kmh(f): return sp[f]*30*3.6
def cp(f): return sum(S[f] >= c for c in CPS)
