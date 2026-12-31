import os, sys, io, tokenize, keyword; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image, ImageDraw, ImageFont, ImageFilter; from functools import lru_cache; from hud import Hud; from run import *
N = END; MONO = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 25); LH, WX, WY, WW, WHH = 33, 40, 1092, 1000, 500; BG, YE = (13,16,26), (255,210,63)
SRC = {v: open(f"{D}/scene_{v}.py").read().rstrip("\n").split("\n") for v in ("10","100","1000")}
def paint_line(d, x, y, l):
    cw = MONO.getlength("M")
    try: toks = list(tokenize.generate_tokens(io.StringIO(l.strip()+"\n").readline))
    except (tokenize.TokenError, IndentationError, SyntaxError): toks = []
    ind = len(l)-len(l.lstrip()); d.text((x,y), l[:72], font=MONO, fill=(214,220,236))
    for t in toks:
        col = (255,121,150) if t.type == tokenize.NAME and keyword.iskeyword(t.string) else (255,196,106) if t.type == tokenize.NUMBER else (150,220,140) if t.type == tokenize.STRING else (120,190,255) if t.type == tokenize.NAME and l.strip()[t.end[1]:t.end[1]+1] == "(" else None
        p = ind+t.start[1]
        if col and p < 72 and t.start[0] == t.end[0]: s = t.string[:72-p]; d.rectangle((x+p*cw,y,x+(p+len(s))*cw,y+LH-3), fill=BG); d.text((x+p*cw,y), s, font=MONO, fill=col)
@lru_cache(4000)
def row(v, i): im = Image.new("RGB",(WW,LH),BG); d = ImageDraw.Draw(im); d.text((70,2), str(i+1), font=MONO, fill=(92,104,136), anchor="ra"); paint_line(d, 92, 2, SRC[v][i]); return im
def code(im, v, u, dy=0):
    L = SRC[v]; n = len(L); vis = WHH/LH; done = u*n; top = max(0, done-vis+1.4) if n > 12 else 0; win = Image.new("RGB",(WW,WHH),BG)
    for i in range(int(top), min(n, int(top+vis)+2)):
        if i < int(done): win.paste(row(v,i), (0, int(16+(i-top)*LH)))
        elif i < done: cw = MONO.getlength("M"); k = int((done-i)*min(72,len(L[i]))); win.paste(row(v,i).crop((0,0,int(92+k*cw),LH)), (0, int(16+(i-top)*LH)))
    d = ImageDraw.Draw(win); q = min(int(done),n-1); y = int(16+(q-top)*LH); x = 92+int((min(done-q,1))*min(72,len(L[q])))*MONO.getlength("M"); (d.rectangle((x+2,y+4,x+16,y+LH-6), fill=YE) if u < 1 or v == "10" else None); d.rectangle((0,0,WW-1,WHH-1), outline=(60,72,104), width=2); im.paste(win, (WX, WY+dy))
def fr(reel, v, t):
    p = f"{reel}/frames/v{v}_{t:04d}.png"
    if not os.path.exists(p): h = sorted(int(q.split("_")[1][:4]) for q in os.listdir(reel+"/frames") if q.startswith(f"v{v}_")); p = f"{reel}/frames/v{v}_{min(h, key=lambda q: abs(q-t)):04d}.png"
    im = Image.open(p).convert("RGB"); return im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
def ease(u): u = min(1,max(0,u)); return u*u*(3-2*u)
def plate(reel, f):
    if f < HOOK:   # one full-screen scene, two dividers sweeping: thirds, mostly 10, mostly 100, mostly 1,000
        K = ((0,360,720),(10,374,734),(30,925,1025),(50,55,1010),(70,24,70),(84,0,40)); i = max(q for q in range(5) if K[q][0] <= f); u = ease((f-K[i][0])/(K[i+1][0]-K[i][0])); x1, x2 = (int(K[i][c]+(K[i+1][c]-K[i][c])*u) for c in (1,2)); z = 70*f/HOOK
        im = Image.new("RGB",(1080,1920)); edges = (0,x1,x2,1080); h = Hud()
        for v, a, b in zip(("10","100","1000"), edges, edges[1:]):
            if b-a > 0: im.paste(fr(reel, v, f).resize((1080,1920), Image.LANCZOS, box=(z,z*1.78,1080-z,1920-z*1.78)).crop((a,0,b,1920)), (a,0))
        for x in (x1,x2): (h.d.rectangle((x-4,0,x+4,1920), fill=(255,255,255,255)) if 4 < x < 1076 else None)
        for n, a, b in zip(("10","100","1,000"), edges, edges[1:]):
            if b-a > 250: k = min(1,(b-a-250)/90) if b-a < 340 else 1; big = min(1,(b-a-340)/500) if b-a > 340 else 0; c = (a+b)/2; sz = int(58+62*big); w = 120+80*big; ht = 60+35*big; h.panel(c-w,1440-20*big,2*w,2*ht,col=(8,12,20,int(170*k))); h.txt(c,1446-16*big,n,sz,(*YE,int(255*k)),"ma","Heavy"); h.txt(c,1446-16*big+sz*1.08,"lines",int(30+16*big),(255,255,255,int(255*k)),"ma")
        return h.over(im)
    if f < OPEN:
        v, a, b, t = ("10",A,C_,f) if f < C_ else ("100",C_,D_,84+f-C_) if f < D_ else ("1000",D_,OPEN,84+f-D_); im = Image.new("RGB",(1080,1920),(8,10,18)); z = 54*(f-a)/(b-a); im.paste(fr(reel, v, t).resize((1080,640), Image.LANCZOS, box=(z,600+z*.593,1080-z,1240-z*.593)), (0,430)); u = min(1,(f-a+3)/((b-a)*(.96 if v == "10" else .92))); code(im, v, u); h = Hud(); n = len(SRC[v]); h.txt(1040,WY+WHH+12,f"line {min(n,int(u*n)+1):,} of {n:,}",34,YE+(255,),"ra"); return h.over(im)
    if f < SPLIT:
        k = ease((f-OPEN)/24); full = fr(reel, "1000", 264+f-OPEN); y0, y1 = int(430*(1-k)), int(1070+(1920-1070)*k); s0 = int(600*(1-k)); z = 54*(1-k); im = Image.new("RGB",(1080,1920),(8,10,18)); e = min(1920,s0+y1-y0); zz = z*(e-s0)/1080; im.paste(full.resize((1080,e-s0), Image.LANCZOS, box=(z,s0+zz,1080-z,e-zz)), (0,y0)); (code(im, "1000", 1, int(900*k)) if k < 1 and WY+900*k < 1900 else None); return im
    t = 420+f-SPLIT; im = fr(reel, "1000", min(510,t)); k = ease((f-SPLIT)/16); h = Hud()
    for i, v in enumerate(("10","100")): w = int(360*k); (im.paste(fr(reel, v, min(510,t)).crop((i*360,0,i*360+w,1920)), (i*360,0)) if w > 2 else None)
    d = h.d
    for x in (360,720): (d.rectangle((x-3,0,x+3,1920), fill=(255,255,255,255)) if k > .98 else None)
    for i, n in enumerate(("10","100","1,000")): h.panel(i*360+60,1440,240,120); h.txt(i*360+180,1452,n,58,YE+(255,),"ma","Heavy"); h.txt(i*360+180,1514,"lines",30,(255,255,255,255),"ma")
    h.txt(540,1586,"camera and render settings are shared, not counted",30,(255,255,255,190),"ma"); return h.over(im)
