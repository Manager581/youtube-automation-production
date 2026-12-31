from run import *
WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=3): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines))
P = [("One plain swing.","no tricks yet"),("+ Wind-up","pull back first"),("+ Speed","slow, then very fast"),("+ Freeze","5 still frames on contact"),("+ Pieces","62 chunks of stone"),("+ Shake","the camera feels it too"),("+ Dust and sparks","the energy goes somewhere"),("+ Low sound","turn it up")]
CUES = [c(-40,62,190,("How to make a hit",92,WH),("feel heavy.",140,YE))]+[c(HOOK+i*CY+3, HOOK+(i+1)*CY-1, 190, (b,116,WH if i == 0 else YE), (s,58,WH)) for i, (b, s) in enumerate(P)]+[c(SPLIT+3,OUT_-1,120,("Before",96,WH)), c(SPLIT+3,OUT_-1,1080,("After",96,YE)), c(OUT_+6,END,190,("Try it on yours.",112,WH),("@jeffs_builds_",54,YE))]
