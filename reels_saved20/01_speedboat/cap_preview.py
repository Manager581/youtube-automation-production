import sys; sys.path[:0] = ["/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/kit", "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/01_speedboat"]
import captions as C; from cues import CUES; from PIL import Image
[C.fit(c) for c in CUES]; fr = [40,130,210,330,390,500,600,640,740]; sh = Image.new("RGB", (300*9, 533))
for i, f in enumerate(fr): sh.paste(Image.alpha_composite(Image.open(f"/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/01_speedboat/stills/f_{f:04d}.png").convert("RGBA").resize((1080,1920)), C.frame(CUES, f)).convert("RGB").resize((300,533)), (i*300, 0))
sh.save("/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/01_speedboat/stills/cap_sheet.png")
