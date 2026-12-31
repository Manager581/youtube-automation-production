"""lift the blackout so the skyline still reads while everything is off"""
from PIL import Image
N = 780
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); k = 1 if 75 <= f < 140 else max(0, 1-(f-140)/40) if f >= 140 else 0
    return im.point([int(255*min(1, (v/255)**(1-.42*k)*(1+.35*k))) for v in range(256)]*3) if k else im
