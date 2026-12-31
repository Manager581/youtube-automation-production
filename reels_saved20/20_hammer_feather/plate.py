"""slow push-in on every shot so nothing sits still; smooth sub-pixel zoom, no re-render"""
from PIL import Image
N = 720; SH = [(0,90,.05),(90,240,.035),(240,330,.05),(330,420,.045),(420,550,.0),(550,660,.07),(660,720,.05)]
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); a, b, g = next(s for s in SH if s[0] <= f < s[1])
    if im.size != (1080,1920): im = im.resize((1080,1920), Image.LANCZOS)
    if not g: return im
    z = 1/(1+g*(f-a)/(b-a)); cx, cy = 540, 1100; return im.transform((1080,1920), Image.AFFINE, (z,0,cx*(1-z),0,z,cy*(1-z)), Image.BICUBIC)
