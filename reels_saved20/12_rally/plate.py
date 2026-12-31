import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image, ImageDraw; from hud import Hud; from run import *
N = END; WH, OR, TL = (255,255,255,255), (255,122,40,255), (40,214,208,255)
yy = np.linspace(0, S[735], 160); mx, my = px(yy), yy
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); im = im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
    if f < 36 or f >= 745: return im
    h = Hud(); h.panel(60,1360,330,144); v = round(float(kmh(f))); h.txt(90,1372,str(v),92,WH,st="Heavy"); h.txt(378,1428,"km/h",31,(255,255,255,200),"ra"); h.bar(90,1476,270,12,(v-90)/50,OR)
    h.panel(410,1360,300,144); t = f/30; h.txt(434,1374,"TIME",28,(255,255,255,190)); h.txt(434,1412,f"0:{t:04.1f}",60,WH,st="Heavy")
    h.panel(730,1180,290,324); h.txt(754,1192,f"GATE {min(3,cp(f))} / 3",28,(255,255,255,210)); sx = lambda x: 875+x*2.6; sy = lambda y: 1486-y/S[735]*238
    pts = [(sx(a), sy(b)) for a, b in zip(mx, my)]; h.d.line(pts, fill=(255,255,255,110), width=8, joint="curve"); k = int(np.searchsorted(yy, S[f])); (h.d.line(pts[:k], fill=TL, width=8, joint="curve") if k > 1 else None)
    for c in CPS: x, y = sx(float(px(c))), sy(c); h.d.ellipse((x-9,y-9,x+9,y+9), fill=TL if S[f] >= c else (255,255,255,230))
    x, y = sx(float(px(S[f]))), sy(S[f]); h.d.ellipse((x-13,y-13,x+13,y+13), fill=OR, outline=WH, width=4); return h.over(im)
