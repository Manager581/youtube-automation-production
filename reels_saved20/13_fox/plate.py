import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image, ImageFilter; import numpy as np; from scipy import ndimage as nd; from functools import lru_cache
from hud import Hud; from run import *
N = END; Y, X = np.mgrid[0:1920,0:1080].astype(np.float32); RS = np.random.RandomState(4)
def cloud(n, sd, amp=1): r = np.random.RandomState(sd).rand(n*16//9+2, n).astype(np.float32); a = np.asarray(Image.fromarray(np.uint8(r*255)).resize((1080,1920), Image.BICUBIC), np.float32)/255; return (a-.5)*2*amp
PAPER = 1-.07*np.abs(cloud(540,1))-.03*np.abs(cloud(200,2)); LOWN = [.10*cloud(6,i)+.09*cloud(18,i+9)+.05*cloud(70,i+30) for i in range(3)]; WX = [8*cloud(16,40+i)+4*cloud(60,60+i) for i in range(6)]; WYY = [8*cloud(16,80+i)+4*cloud(60,90+i) for i in range(6)]
EDGE = np.clip(np.minimum(np.minimum(X,1079-X),np.minimum(Y,1919-Y))+18*cloud(26,77)-26, 0, 26)/26
P = 14.; a_, b_ = (X+Y)/np.sqrt(2)/P, (X-Y)/np.sqrt(2)/P; DOT = np.hypot(a_-np.round(a_), b_-np.round(b_))          # halftone screen
T = 24; ty, tx = np.mgrid[0:T,0:T].astype(np.float32)-(T-1)/2; rr = np.hypot(tx,ty); STUD = np.ones((T,T),np.float32); STUD[0] = STUD[:,0] = 1.12; STUD[-1] = STUD[:,-1] = .74; ring = np.exp(-((rr-7.6)/1.1)**2); STUD += ring*np.clip(-(tx+ty)/11,-1,1)*.34; STUD[(rr < 7)] *= 1.06; STUD += .20*np.exp(-(((tx-2)-6)**2+((ty-2)-6)**2)/9)*-1; STW = np.tile(STUD,(80,45))[...,None]
BR = np.array([[201,26,9],[254,138,24],[245,110,30],[170,125,85],[242,205,55],[255,240,58],[75,159,74],[35,120,65],[120,190,90],[155,215,165],[190,225,210],[0,85,191],[90,147,219],[143,203,242],[173,216,240],[255,255,255],[245,235,215],[228,205,158],[88,57,39],[53,33,30],[27,42,52],[160,165,169],[190,185,200],[252,151,172],[200,112,160]],np.float32)
LAST = {}
def load(reel, f):
    p = f"{reel}/frames/f_{f:04d}.png"
    if not os.path.exists(p): h = sorted(int(q[2:6]) for q in os.listdir(reel+"/frames") if q.startswith("f_")); p = f"{reel}/frames/f_{min(h, key=lambda q: abs(q-f)):04d}.png"
    im = Image.open(p).convert("RGB"); return im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
def u8(a): return Image.fromarray(np.uint8(np.clip(a,0,255)))
def look(im, s, k):
    if s == 2: q = im.resize((90,160), Image.BOX); a = np.asarray(q,np.float32); g = a.mean(2,keepdims=True); q = u8((g+(a-g)*1.25-128)*1.12+130).quantize(26, Image.MEDIANCUT, dither=Image.NONE).convert("RGB"); return q.resize((1080,1920), Image.NEAREST)
    if s == 4:
        a = np.asarray(im,np.float32); l = a.mean(2)/255; c = np.roll(a,(3,5),(0,1)); c = np.round(c/51)*51; g = c.mean(2,keepdims=True); c = np.clip(g+(c-g)*1.3,0,255)*np.array([1,.965,.86],np.float32); ink = nd.uniform_filter(l,3) < .27; tone = np.clip((.74-nd.uniform_filter(l,9))*1.25,0,.55); d = np.clip((tone-DOT)*9,0,1)[...,None]; o = c*(1-.55*d); o[ink] = (22,14,20); o *= PAPER[...,None]
        sky = (np.abs(a-np.array([246,230,184],np.float32)).sum(2) < 40); r = np.clip((.16+.34*(1-Y/1000)-DOT)*9,0,1)*sky; return u8(o*(1-r[...,None])+np.array([95,190,225],np.float32)*r[...,None])
    if s == 7:
        i = (k//3) % 6; a = np.asarray(im,np.float32); wy, wx = Y+WYY[i], X+WX[i]; iy, ix = np.clip(wy,0,1919).astype(np.int32), np.clip(wx,0,1079).astype(np.int32); a = a[iy,ix]; sm = u8(a).filter(ImageFilter.GaussianBlur(7)); b = np.asarray(sm,np.float32); a = np.asarray(u8(a).filter(ImageFilter.GaussianBlur(1.6)),np.float32); ed = np.clip(np.abs(a-b).mean(2)/42,0,1)[...,None]; t = a/255; t = t**(1.0+np.stack(LOWN,-1)*4.2)
        t = 1-(1-t)*(.80+.9*LOWN[1][...,None]); t *= 1-.34*ed; m = EDGE[...,None]; t = t*m+(1-m); return u8(t*255*(PAPER[...,None]*np.array([1,.992,.965],np.float32)))
    if s == 8: q = np.asarray(im.resize((45,80), Image.BOX),np.float32); d = ((q[:,:,None]-BR[None,None])**2*np.array([.9,1.2,.7],np.float32)).sum(-1); c = BR[d.argmin(-1)]; j = .97+.06*np.random.RandomState(1).rand(80,45,1).astype(np.float32); return u8(np.repeat(np.repeat(c*j,T,0),T,1)*STW)
    if s == 9:
        a = np.asarray(im.resize((540,960), Image.BILINEAR),np.float32); e = np.maximum(np.abs(a-np.roll(a,2,0)).max(2),np.abs(a-np.roll(a,2,1)).max(2)); e = np.clip((e-14)/50,0,1); e[:4] = 0; e[:,:4] = 0; c = nd.maximum_filter(a,(5,5,1)); mx = c.max(2,keepdims=True)+1; mn = c.min(2,keepdims=True); c = np.clip((c-mn*.75)/(mx-mn*.75),0,1)**1.2; L = u8(c*e[...,None]*255); g1 = np.asarray(L.filter(ImageFilter.GaussianBlur(4)),np.float32); g2 = np.asarray(L.filter(ImageFilter.GaussianBlur(17)),np.float32); fl = 1+.03*np.sin(k*1.7); o = np.array([9,7,24],np.float32)+np.asarray(L,np.float32)*.95+(g1*1.5+g2*2.0)*fl+(e**3)[...,None]*95; return u8(o).resize((1080,1920), Image.BICUBIC)
    if s == 0: a = np.asarray(im,np.float32); g = a.mean(2,keepdims=True); return u8((g+(a-g)*1.12)*1.04)
    return im
@lru_cache(4)
def styled(reel, s, f): return look(load(reel, f), s, f)
def plate(reel, f):
    if f < GRID: im = styled(reel, style(f), held(f)).copy()
    else:
        im = Image.new("RGB",(1080,1920),(16,14,24)); g = f-GRID; t = g % SEG; sw = g >= SEG
        for j in range(10):
            s = (j+5) % 10 if sw else j; q = min(1,max(0,(g-j*1.5+2)/6)) if not sw else 1; q = 1-(1-q)**3; k = HOOK+s*SEG+t//HOLD[s]*HOLD[s]; c = look(load(reel, k), s, k).crop((0,690,1080,1290)).resize((532,292), Image.BILINEAR if s != 2 else Image.NEAREST); w, h = max(2,int(532*q)), max(2,int(292*q)); im.paste(c.resize((w,h)) if q < 1 else c, (4+j%2*540+(532-w)//2, 424+j//2*298+(292-h)//2))
        return im
    if f < HOOK: return im
    h = Hud(); s = style(f)
    for i in range(10): x = 540+(i-4.5)*46; r = 13 if i == s else 8; h.d.ellipse((x-r,1500-r,x+r,1500+r), fill=(255,210,63,255) if i <= s else (255,255,255,150), outline=(20,14,24,190), width=2)
    return h.over(im)
