import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image; from hud import Hud; from run import *; from cues import B_, FPS_, STEP, J
N = END; WH, DIM, YE, RD, GR = (255,255,255,255), (255,255,255,135), (255,210,63,255), (255,84,76,255), (96,226,140,255)
def ease(u): u = min(1,max(0,u)); return u*u*(3-2*u)
def tone(v): t = (v-FPS_[0])/(FPS_[-1]-FPS_[0]); return RD if t < .34 else YE if t < .75 else GR
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); im = im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS); h = Hud()
    if f < HOOK: k = 5 if f >= 40 else 0; v = FPS_[k]; prev = FPS_[0]; u = ease((f-40)/12) if k else 1
    elif f < S0+6*SEG: k = (f-S0)//SEG; v = FPS_[k]; prev = FPS_[max(0,k-1)]; u = ease((f-S0-k*SEG-8)/16)
    else: k = 5; v = prev = FPS_[5]; u = 1
    v = prev+(v-prev)*u; b = B_[k]; tri, me, sh = b["info"]
    h.panel(60,1180,960,330); h.txt(92,1198,"BLENDER, FRAMES PER SECOND",26,DIM); h.txt(88,1226,f"{v:.2f}" if v < 10 else f"{v:.1f}",128,tone(v),"la","Heavy")
    for i, (n, t) in enumerate(((f"{1000/v:,.0f} ms","per frame"),(f"{tri/1e6:.2f} M","triangles"),(f"{sh}","shadow lights"),(f"{me}","unique meshes"))): h.txt(790,1200+i*42,n,34,WH,"ra"); h.txt(806,1205+i*42,t,27,DIM)
    if HOOK <= f < S0+6*SEG and k: u2 = ease((f-S0-k*SEG-20)/10); g = STEP[k]*100; col = GR if g >= 15 else YE if g >= 4 else RD; (h.txt(478,1300,f"{g:+.0f}%",52,(*col[:3],int(255*u2)),"la","Heavy") if u2 > 0 else None)
    mx = max(FPS_)
    for i in range(6):
        x = 92+i*152; on = i <= k if HOOK <= f else i in (0,k); w = 136; val = FPS_[i]/mx if on else 0; val *= u if i == k else 1; h.d.rounded_rectangle((x,1474,x+w,1486), 6, fill=(255,255,255,40)); (h.d.rounded_rectangle((x,1474,x+max(12,w*val),1486), 6, fill=tone(FPS_[i])) if on else None); h.txt(x,1434,("start" if i == 0 else f"fix {i}"),24,WH if on else DIM)
    h.txt(540,1522,f"measured on one laptop: 540 x 960, {J['samples']} samples, average of 6 frames",24,DIM,"ma"); return h.over(im)
