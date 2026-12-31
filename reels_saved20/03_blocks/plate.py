"""wind-up before the burst: the picture pushes in on the finished cube, faster and faster, and starts to tremble"""
import math
from PIL import Image
N = 690
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB")
    if not 36 < f < 96: return im
    u = (f-36)/60; z = 1+.10*u+.20*u**3; w, h = 1080/z, 1920/z; t = 7*max(0, (f-74)/22)**2
    x = min(max(0, 572-w*.53+t*math.sin(f*2.9)), 1080-w); y = min(max(0, 1150-h*.60+t*math.cos(f*3.7)), 1920-h)
    return im.resize((1080,1920), Image.LANCZOS, box=(x, y, x+w, y+h))
