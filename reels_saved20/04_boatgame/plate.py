"""Layer passes -> one picture per frame: a bright line wipes each new layer in, then a first-try / final split."""
from PIL import Image, ImageDraw, ImageFilter
import functools
N = 900; WIPE = 12
SEG = [(0,75,7),(75,165,0),(165,240,1),(240,315,2),(315,390,3),(390,465,4),(465,540,5),(540,615,6),(615,900,7)]
def load(reel, L, f):
    im = Image.open(f"{reel}/frames/L{L}_{f:04d}.png").convert("RGB"); return im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
def plate(reel, f):
    i = next(i for i, (a, b, _) in enumerate(SEG) if a <= f < b); a, b, L = SEG[i]
    if 720 <= f < 810:
        im = Image.new("RGB", (1080,1920)); k = min((f-720)/8, 1); k = 1-(1-k)**3
        im.paste(load(reel, 0, f).crop((0,470,1080,1430)), (0, int(-960*(1-k)))); im.paste(load(reel, 7, f).crop((0,470,1080,1430)), (0, 960)); ImageDraw.Draw(im).rectangle((0,955,1080,965), fill="white"); return im
    im = load(reel, L, f)
    if i >= 2 and f-a < WIPE:
        u = (f-a+1)/WIPE; u = u*u*(3-2*u); x = int(1080*u); old = load(reel, SEG[i-1][2], f); old.paste(im.crop((0,0,x,1920)), (0,0)); g = Image.new("L", (1080,1920), 0); ImageDraw.Draw(g).rectangle((x-5,0,x+5,1920), fill=255); g = Image.composite(g, g.filter(ImageFilter.GaussianBlur(14)), g); old.paste((255,255,255), (0,0), g); im = old
    return im
