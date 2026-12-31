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
        if i < done: win.paste(row(v,i), (0, int(16+(i-top)*LH)))
    d = ImageDraw.Draw(win); y = int(16+(min(done,n)-top)*LH); (d.rectangle((92,y+4,106,y+LH-6), fill=YE) if u < 1 else None); d.rectangle((0,0,WW-1,WHH-1), outline=(60,72,104), width=2); im.paste(win, (WX, WY+dy))
def fr(reel, v, t):
    p = f"{reel}/frames/v{v}_{t:04d}.png"
    if not os.path.exists(p): h = sorted(int(q.split("_")[1][:4]) for q in os.listdir(reel+"/frames") if q.startswith(f"v{v}_")); p = f"{reel}/frames/v{v}_{min(h, key=lambda q: abs(q-t)):04d}.png"
    im = Image.open(p).convert("RGB"); return im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
def ease(u): u = min(1,max(0,u)); return u*u*(3-2*u)
def plate(reel, f):
    if f < HOOK:
        im = Image.new("RGB",(1080,1920),(8,10,18)); h = Hud()
        for i, (v, n) in enumerate((("10","10"),("100","100"),("1000","1,000"))): q = ease((f-(-6+i*6))/12) if i else 1; c = fr(reel, v, f).crop((0,600,1080,1230)).resize((668,390), Image.LANCZOS); x = int(372+(1-q)*720); y = 440+i*404; im.paste(c, (x,y)); h.txt(196,y+130,n,92 if i < 2 else 80,YE+(255,),"ma","Heavy"); h.txt(196,y+226,"lines",44,(255,255,255,255),"ma")
        return h.over(im)
    if f < OPEN:
        v, a, b, t = ("10",A,C_,f) if f < C_ else ("100",C_,D_,84+f-C_) if f < D_ else ("1000",D_,OPEN,84+f-D_); im = Image.new("RGB",(1080,1920),(8,10,18)); im.paste(fr(reel, v, t).crop((0,600,1080,1240)), (0,430)); u = min(1,(f-a+3)/((b-a)*(.62 if v == "10" else .92))); code(im, v, u); h = Hud(); n = len(SRC[v]); h.txt(1040,WY+WHH+12,f"line {min(n,int(u*n)):,} of {n:,}",34,YE+(255,),"ra"); return h.over(im)
    if f < SPLIT:
        k = ease((f-OPEN)/24); full = fr(reel, "1000", 264+f-OPEN); y0, y1 = int(430*(1-k)), int(1070+(1920-1070)*k); s0 = int(600*(1-k)); im = Image.new("RGB",(1080,1920),(8,10,18)); im.paste(full.crop((0,s0,1080,min(1920,s0+y1-y0))), (0,y0)); (code(im, "1000", 1, int(900*k)) if k < 1 and WY+900*k < 1900 else None); return im
    t = 420+f-SPLIT; im = fr(reel, "1000", min(510,t)); k = ease((f-SPLIT)/16); h = Hud()
    for i, v in enumerate(("10","100")): w = int(360*k); (im.paste(fr(reel, v, min(510,t)).crop((i*360,0,i*360+w,1920)), (i*360,0)) if w > 2 else None)
    d = h.d
    for x in (360,720): (d.rectangle((x-3,0,x+3,1920), fill=(255,255,255,255)) if k > .98 else None)
    for i, n in enumerate(("10","100","1,000")): h.panel(i*360+60,1440,240,120); h.txt(i*360+180,1452,n,58,YE+(255,),"ma","Heavy"); h.txt(i*360+180,1514,"lines",30,(255,255,255,255),"ma")
    return h.over(im)
