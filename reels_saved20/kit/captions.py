"""Shared caption layer for the reels: words pop in one by one, white + one accent colour, soft shadow.
render_layer(cues, n_frames) yields RGBA strips; cue = dict(a, b, lines=[(text, size, colour)], y, stagger)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob
W, H = 1080, 1920
def _find(style):
    for i in range(20):
        try: f = ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", 40, index=i)
        except OSError: break
        if f.getname()[1] == style: return i
    raise SystemExit(f"Avenir Next {style} not found")
IDX = {"Heavy": _find("Heavy"), "Bold": _find("Bold")}
_c = {}
def font(sz, st="Heavy"): return _c.setdefault((sz, st), ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", sz, index=IDX[st]))
_s = {}
def sprite(word, sz, col, st):
    k = (word, sz, col, st)
    if k not in _s:
        f = font(sz, st); pad = 36; w = int(f.getlength(word)); im = Image.new("RGBA", (w+2*pad, int(sz*1.4)+2*pad), (0,0,0,0)); d = ImageDraw.Draw(im)
        d.text((pad, pad+5), word, font=f, fill=(0,0,0,215)); im = im.filter(ImageFilter.GaussianBlur(11)); g = Image.new("RGBA", im.size, (0,0,0,0)); ImageDraw.Draw(g).text((pad, pad), word, font=f, fill=col, stroke_width=max(1, sz//60), stroke_fill=(0,0,0,70))
        _s[k] = (Image.alpha_composite(im, g), w, pad)
    return _s[k]
def fit(cue, quiet=False):
    """shrink any line that would leave the 60 px side margins"""
    for i, (t, sz, col) in enumerate(cue["lines"]):
        w = font(sz).getlength(t)
        if w > W-120: new = int(sz*(W-120)/w); cue["lines"][i] = (t, new, col); (None if quiet else print(f"caption shrunk {sz}->{new}: {t}"))
def shade(im, y, h, k):
    """soft dark band behind a caption that sits on a busy picture"""
    key = ("shade", y, h)
    if key not in _s: g = Image.new("L", (1, H), 0); g.putdata([int(255*max(0, 1-abs((v-y)/h))**.8) if v > y else int(255*max(0, 1-abs((v-y)/(h*1.6)))**.8) for v in range(H)]); _s[key] = g.resize((W, H))
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)]*3+[_s[key].point(lambda v: int(v*k))]))
def frame(cues, f):
    im = Image.new("RGBA", (W, H), (0,0,0,0))
    for c in cues:
        if c.get("shade") and c["a"] <= f < c["b"]: shade(im, c["y"]+90, 260, c["shade"]*min(1, (f-c["a"]+1)/6, (c["b"]-f)/6)); break
    for c in cues:
        if not c["a"] <= f < c["b"]: continue
        y = c["y"]; n = 0
        for t, sz, col in c["lines"]:
            words = t.split(" "); fo = font(sz); sp = fo.getlength(" "); x = (W-fo.getlength(t))/2
            for w in words:
                s, ww, pad = sprite(w, sz, col, "Heavy"); u = (f-c["a"]-n*c.get("stagger", 3))/5; out = (c["b"]-f)/4
                if u > 0:
                    u = min(u, 1); e = 1-(1-u)**3; k = .72+.28*e+.06*(4*u*(1-u)); al = min(1, e*1.2)*min(1, max(out, 0)); q = s if abs(k-1) < .004 else s.resize((int(s.width*k), int(s.height*k)), Image.BICUBIC)
                    if al < .995: q = q.copy(); q.putalpha(q.getchannel("A").point(lambda v: int(v*al)))
                    im.alpha_composite(q, (max(0, int(x+ww/2-q.width/2)), int(y+sz*.7-q.height/2+(1-e)*18)))
                x += ww+sp; n += 1
            y += int(sz*1.16)
    return im
