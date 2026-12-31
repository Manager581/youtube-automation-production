from run import *; END = SHOW   # the finished reel stops here, before the walk drags
WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.3)
CUES = [c(-40,HOOK-4,190,("You asked AI for",100,WH),("a samurai game.",116,YE)), c(WALK+5,SEE-4,190,("You get a hero,",120,WH)), c(SEE+4,DUEL-4,190,("an enemy,",130,WH)), c(DUEL+4,at(48),190,("and a duel.",130,YE)), c(AFTER+8,OUTR-6,190,("One clean cut.",120,WH)), c(OUTR+30,END,190,("Would you play it?",104,WH),("@jeffs_builds_",54,YE))]
