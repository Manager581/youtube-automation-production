"""step 6: grain, dark corners and a little warm glow around the brightest parts"""
from PIL import Image, ImageFilter
import numpy as np
N = 780; y, x = np.mgrid[-1:1:1920j,-1:1:1080j]; V = (1-.42*np.clip((x*x*.8+y*y*.75)-.30,0,None))[...,None].astype(np.float32)
def plate(reel, f):
    im = Image.open(f"{reel}/frames/f_{f:04d}.png").convert("RGB"); im = im if im.size == (1080,1920) else im.resize((1080,1920), Image.LANCZOS)
    if 90 <= f < 590: return im
    a = np.asarray(im, np.float32); s = im.resize((270,480), Image.BILINEAR); h = np.clip(np.asarray(s, np.float32)-205, 0, None); h = Image.fromarray(np.uint8(np.clip(h*3,0,255))).filter(ImageFilter.GaussianBlur(9)).resize((1080,1920), Image.BILINEAR); a = a+np.asarray(h, np.float32)*np.array([.30,.15,.06],np.float32)
    r = np.random.default_rng(f); g = Image.fromarray(np.uint8(np.clip(128+r.standard_normal((1200,675))*34,0,255))).resize((1080,1920), Image.BICUBIC); g = (np.asarray(g, np.float32)-128)[...,None]; l = a.mean(2,keepdims=True)/255; a = a*V+g*.42*(1-abs(l-.4)); return Image.fromarray(np.uint8(np.clip(a,0,255)))
