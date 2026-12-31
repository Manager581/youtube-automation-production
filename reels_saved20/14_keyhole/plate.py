import os, sys, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image; from hud import Hud; from run import *
N = END; WH, DIM, GD = (255,255,255,255), (255,255,255,120), (255,210,63,255)
_c = np.array(json.load(open(D+"/clear.json")), float); _p = np.pad(_c, 4, "edge"); CL = np.array([np.median(_p[i:i+9]) for i in range(len(_c))])
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); im = im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
    h = Hud(); t = clock(f); mm = CL[f]; k = max(i for i, s in enumerate(STOPS) if t >= s[0])
    h.panel(60,1330,960,176); h.txt(92,1346,"LENS TO NEAREST SURFACE",26,DIM); h.txt(92,1378,f"{mm/10:.1f} cm" if mm < 1000 else f"{mm/1000:.2f} m",58,GD)
    h.txt(988,1346,f"STOP {k+1} OF {len(STOPS)}",26,DIM,"ra"); h.txt(988,1384,STOPS[k][1],46,WH,"ra")
    x0, x1, y = 96, 984, 1476; X = [x0+(x1-x0)*i/(len(STOPS)-1) for i in range(len(STOPS))]; nx = STOPS[k+1][0] if k+1 < len(STOPS) else 628; u = k+min(1, (t-STOPS[k][0])/max(1, nx-STOPS[k][0]))*(k+1 < len(STOPS)); p = x0+(x1-x0)*u/(len(STOPS)-1)
    h.d.line((x0,y,x1,y), fill=(255,255,255,80), width=5); h.d.line((x0,y,p,y), fill=GD, width=5)
    for i, x in enumerate(X): r = 9; h.d.ellipse((x-r,y-r,x+r,y+r), fill=GD if u >= i else (150,150,150,255))
    h.d.ellipse((p-14,y-14,p+14,y+14), fill=WH); return h.over(im)
