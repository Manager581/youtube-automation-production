"""pv.py REEL_DIR COLS: stills + plate + captions -> stills/cap_sheet.png"""
import sys, os, re; K = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(sys.argv[1]); cols = int(sys.argv[2]) if len(sys.argv) > 2 else 6; sys.path[:0] = [D, K]
import captions as C; from cues import CUES; from PIL import Image
try: import plate as PL
except ImportError: PL = None
P = D+"/.pv"; os.makedirs(P, exist_ok=True); (None if os.path.islink(P+"/frames") else os.symlink(D+"/stills", P+"/frames")); [C.fit(c) for c in CUES]
fr = sorted(int(x[2:6]) for x in os.listdir(D+"/stills") if re.fullmatch(r"f_\d{4}\.png", x)); w, h = 290, 516; sh = Image.new("RGB", (w*cols, h*-(-len(fr)//cols)))
for i, f in enumerate(fr):
    im = PL.plate(P, f) if PL else Image.open(f"{P}/frames/f_{f:04d}.png").convert("RGB").resize((1080,1920)); sh.paste(Image.alpha_composite(im.convert("RGBA"), C.frame(CUES, f)).convert("RGB").resize((w-4,h-4)), (i%cols*w, i//cols*h))
sh.save(D+"/stills/cap_sheet.png")
