"""the run itself, shared by the scene, the interface and the sound"""
import math, bisect
END = 780; DIE = 640; BY = 58; HIT = 44; VEL = {"rock": 1.55, "fighter": .55}
TARGETS = [(14,-3.5,1.5,"rock"),(32,4,3.5,"rock"),(50,-2,-2.5,"rock"),(66,3.5,-1,"rock"),
 (100,5,2,"rock"),(118,0,4.5,"rock"),(136,-5,1,"rock"),(156,-2,-3,"rock"),(178,4,-2,"rock"),(198,6,2.5,"rock"),(220,0,1,"rock"),(243,-5,3.5,"rock"),
 (300,3,2,"fighter"),(320,-3,3.5,"fighter"),(344,-5,-1.5,"fighter"),(366,2,-3,"fighter"),(388,5.5,1,"fighter"),(410,0,4,"fighter"),(434,-3.5,0,"fighter"),
 (500,-11,4,"boss"),(520,11,4,"boss"),(540,-16,3,"boss"),(560,16,3,"boss"),(580,0,4,"boss"),(596,0,4,"boss"),(612,0,4,"boss"),(628,0,4,"boss")]
_k = [(-20,-2,0)]+[(h-9, max(-6,min(6,x*(.45 if k == "boss" else 1))), z*(.6 if k == "boss" else 1)) for h, x, z, k in TARGETS]+[(700,0,0),(740,1.5,1.5),(790,3,4)]
def ship(f):
    i = max(1, min(len(_k)-1, bisect.bisect_right([q[0] for q in _k], f))); a, b = _k[i-1], _k[i]; u = min(1, max(0, (f-a[0])/(b[0]-a[0]))); u = u*u*(3-2*u); return a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u
def roll(f):
    import numpy as np; u = np.clip((f-712)/34, 0, 1); return 2*math.pi*u*u*(3-2*u)
def bossp(f): u = min(1, max(0, (f-440)/44)); u = 1-(1-u)**3; return 0, 210+(BY-210)*u, 4+18*(1-u)
SCORE = {"rock": 100, "fighter": 250, "boss": 500}
def score(f): return sum(SCORE[k] for h, _, _, k in TARGETS if h <= f)+(5000 if f >= DIE+24 else 0)
def shield(f): return 1-.22*(f >= 414)-.25*(f >= 552)
