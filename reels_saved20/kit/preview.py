"""preview.py REEL_DIR: stills/f_*.png + captions -> stills/cap_sheet.png"""
import sys, os, re; D = sys.argv[1]; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), D]
import captions as C; from cues import CUES; from PIL import Image
[C.fit(c) for c in CUES]; fr = sorted(int(x[2:6]) for x in os.listdir(D+"/stills") if re.fullmatch(r"f_\d{4}\.png", x)); sh = Image.new("RGB", (288*len(fr), 512))
for i, f in enumerate(fr): sh.paste(Image.alpha_composite(Image.open(f"{D}/stills/f_{f:04d}.png").convert("RGBA").resize((1080,1920)), C.frame(CUES, f)).convert("RGB").resize((288,512)), (i*288, 0))
sh.save(D+"/stills/cap_sheet.png")
