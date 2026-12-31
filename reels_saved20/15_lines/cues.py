from run import *
WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4, sh=.0): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=sh)
CUES = [c(-40,HOOK-3,170,("Same scene.",118,WH),("How many lines?",108,YE),sh=.5), c(A+2,C_-3,170,("10 lines",150,YE),("Boxes and cones.",72,WH)), c(C_+2,D_-3,170,("100 lines",146,YE),("Color, light, a loop of trees.",60,WH)), c(D_+2,OPEN-3,170,("1,000 lines",136,YE),("Every log. Every shingle.",66,WH)), c(OPEN+34,SPLIT-6,170,("Can you spot",104,WH),("the cat?",116,YE),sh=.3), c(SPLIT+4,END,170,("Where would",104,WH),("you stop?",112,WH),("@jeffs_builds_",54,YE),sh=.45)]
