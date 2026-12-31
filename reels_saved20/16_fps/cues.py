import json, os; from run import *
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"bench.json"))); B_ = J["stages"]; FPS_ = [1000/b["ms"] for b in B_]; GAIN = FPS_[-1]/FPS_[0]
STEP = [0]+[FPS_[i]/FPS_[i-1]-1 for i in range(1,6)]; BEST = max(range(1,6), key=lambda i: STEP[i])
WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4, sh=.3): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=sh)
cut = (B_[3]["info"][0]-B_[4]["info"][0])/1e6
SUB = [f"{B_[0]['info'][0]/1e6:.1f} million triangles a frame", "every copy points at one mesh", f"{B_[1]['info'][2]} shadow lights down to {B_[2]['info'][2]}", f"far car: {J['car_lo']:,} triangles, not {J['car_hi']:,}", f"{cut:.1f} million fewer triangles" if STEP[4] > .04 else f"{cut:.1f} million fewer triangles, almost no gain", "fewer samples, smaller reflections"]
CUES = [c(-40,HOOK-3,170,("Same street.",112,WH),(f"{GAIN:.1f}x faster.",122,YE))]+[c(S0+i*SEG+2,S0+(i+1)*SEG-3,170,((n if i == 0 else f"{i}. {n}"),88 if len(n) < 20 else 78,YE),(SUB[i],50,WH)) for i, n in enumerate(FIX)]+[c(S0+6*SEG+4,END,170,("Biggest win:",96,WH),(FIX[BEST].lower()+".",92,YE),("@jeffs_builds_",54,WH))]
