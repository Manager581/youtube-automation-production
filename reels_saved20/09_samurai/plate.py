import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image, ImageOps; from hud import Hud; from run import *; END = SHOW   # the finished reel stops here, before the walk drags
N = END; WH, RD, GD = (255,255,255,255), (232,52,44,255), (255,210,63,255); FLASH = set(range(26,30)) | set(range(CUT,CUT+4))
PR = [(30,"PARRY"),(58,"BLOCK"),(88,"DODGE")]
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); im = im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
    if f in FLASH:
        g = ImageOps.grayscale(im).point([0 if v < 70 else 255 if v > 104 else int((v-70)*7.5) for v in range(256)]); return ImageOps.colorize(g, (12,6,8), (222,34,40)) if f % 4 > 1 else ImageOps.colorize(g, (12,6,8), (250,240,225))
    if f < WALK or f >= AFTER: return im
    h = Hud(); 
    if f < SEE: m = max(0, 2.0-(-8.4+.038*(f-WALK))); h.panel(60,1380,430,120); h.txt(86,1392,"OBJECTIVE",28,GD); h.txt(86,1428,"Reach the gate",44); h.txt(464,1392,f"{m:.0f} m",28,WH,"ra"); return h.over(im)
    d = when(f); hp = 1.0; ep = 1.0 if f < CUT+4 else max(0, 1-(f-CUT-4)/14); post = 1-.35*(d >= 30)-.3*(d >= 58)
    if f >= DUEL-40:
        for x, nm, v, a in ((60,"WANDERER",hp,"la"),(570,"RED GUARD",ep,"ra")): h.panel(x,1390,450,104); h.txt(x+24 if a == "la" else x+426,1402,nm,30,WH,a); h.bar(x+24,1450,402,18,v,WH if x == 60 else RD); h.bar(x+24,1474,402,8,1-.1*(d >= 30)-.1*(d >= 58) if x == 60 else post*(ep > 0),GD)
    for t, nm in PR:
        k = d-(t-20)
        if 0 <= k <= 24 and f < CUT:
            r = 62+max(0, t-d)*7; ok = d >= t; col = GD if ok else WH; h.d.ellipse((540-62,1240-62,540+62,1240+62), outline=col, width=7); (h.d.ellipse((540-r,1240-r,540+r,1240+r), outline=(255,255,255,150), width=4) if not ok else None); h.txt(540,1240,"!" if not ok else "OK",50,col,"mm","Heavy"); h.txt(540,1322,nm,36,col,"mm","Heavy")
    return h.over(im)
