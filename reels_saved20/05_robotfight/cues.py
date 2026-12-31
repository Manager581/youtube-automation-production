from run import *
WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.3)
P = [("1. Skeleton","only the motion"),("2. Blocks","how much space each body takes"),("3. Models","same moves, real parts"),("4. Light","now the fight has a place"),("5. Impact","freeze, sparks and shake")]
CUES = [c(-40,HOOK-4,190,("Two robots fight,",108,WH),("built in 5 stages.",108,YE))]+[c(S0+i*ST+4, (S0+(i+1)*ST if i < 4 else SLOW)-3, 190, (b,130,WH), (s,58,YE)) for i, (b, s) in enumerate(P)]+[c(SLOW+5,OUT_-3,190,("Same punch,",108,WH),("slowed down.",108,YE)), c(OUT_+6,END,190,("Round 2?",140,WH),("@jeffs_builds_",54,YE))]
