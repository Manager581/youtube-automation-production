"""Layer passes -> one picture per frame, a bright line wiping each new layer in. In a reel's plate.py: from wipes import make; N, SEG, plate = make([(a, b, level), ...])"""
from PIL import Image, ImageDraw, ImageFilter
def make(seg, wipe=12, hard=()):
    def load(reel, L, f): im = Image.open(f"{reel}/frames/L{L}_{f:04d}.png").convert("RGB"); return im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
    def plate(reel, f):
        i = next(i for i, (a, b, _) in enumerate(seg) if a <= f < b); a, b, L = seg[i]; im = load(reel, L, f)
        if i and i not in hard and f-a < wipe:
            u = (f-a+1)/wipe; u = u*u*(3-2*u); x = int(1080*u); old = load(reel, seg[i-1][2], f); old.paste(im.crop((0,0,x,1920)), (0,0)); g = Image.new("L", (1080,1920), 0); ImageDraw.Draw(g).rectangle((x-5,0,x+5,1920), fill=255); g = Image.composite(g, g.filter(ImageFilter.GaussianBlur(14)), g); old.paste((255,255,255), (0,0), g); im = old
        return im
    return seg[-1][1], seg, plate
