from run import *
WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=3): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.42)
CUES = [c(-40,HOOK-3,190,("One fox.",124,WH),("10 styles.",128,YE))]+[c(HOOK+i*SEG+1,HOOK+(i+1)*SEG-2,190,(n,128,YE),(f"{i+1} of 10",58,WH),st=2) for i, n in enumerate(NAMES)]+[c(GRID+4,END,150,("Which one wins?",108,YE),("@jeffs_builds_",54,WH))]
