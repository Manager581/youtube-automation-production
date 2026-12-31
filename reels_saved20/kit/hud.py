"""Game interface drawn over a frame: bars, panels, numbers, target brackets"""
from PIL import Image, ImageDraw, ImageFilter
import captions as C
class Hud:
    def __init__(s): s.im = Image.new("RGBA", (1080,1920), (0,0,0,0)); s.d = ImageDraw.Draw(s.im)
    def txt(s, x, y, t, sz=40, col=(255,255,255,255), an="la", st="Bold"): f = C.font(sz, st); s.d.text((x+2, y+3), t, font=f, fill=(0,0,0,150), anchor=an); s.d.text((x, y), t, font=f, fill=col, anchor=an)
    def panel(s, x, y, w, h, col=(8,12,20,150), r=18): s.d.rounded_rectangle((x, y, x+w, y+h), r, fill=col)
    def bar(s, x, y, w, h, v, col, back=(255,255,255,50)):
        s.d.rounded_rectangle((x, y, x+w, y+h), h/2, fill=back); v = min(1, max(0, v))
        if v*w > h: s.d.rounded_rectangle((x, y, x+v*w, y+h), h/2, fill=col)
    def bracket(s, x, y, r, col, w=5, k=.45):
        for a in (-1, 1):
            for b in (-1, 1): s.d.line([(x+a*r, y+b*r*(1-k)), (x+a*r, y+b*r), (x+a*r*(1-k), y+b*r)], fill=col, width=w, joint="curve")
    def over(s, base): sh = Image.new("RGBA", s.im.size, (0,0,0,0)); return Image.alpha_composite(base.convert("RGBA"), s.im)
