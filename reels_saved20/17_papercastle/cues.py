WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.25)
CUES = [c(-40,80,190,("This castle is paper.",92,WH),("The paper is code.",100,YE)), c(94,160,190,("A night sky,",116,WH)), c(170,284,190,("walls and towers,",104,WH)), c(294,360,190,("one ribbon road.",106,WH)), c(384,474,190,("Lights on.",130,YE)), c(486,614,190,("And a paper dragon.",98,WH)), c(630,750,190,("What pops up next?",98,WH),("@jeffs_builds_",54,YE))]
