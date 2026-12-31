import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image; from run import *
N = END
def load(reel, f): im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); return im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
def plate(reel, f):
    if not SPLIT <= f < OUT_: return load(reel, f)
    k = (f-SPLIT) % CY; im = load(reel, HOOK+k).crop((0,470,1080,1430)); out = Image.new("RGB", (1080,1920), (255,255,255)); out.paste(im, (0,-4)); out.paste(load(reel, HOOK+7*CY+k).crop((0,470,1080,1430)), (0,964)); return out
