WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.4)
CUES = [c(-40,76,190,("I asked Claude to",92,WH),("wake up a robot.",112,YE)), c(90,192,190,("It looks around.",112,WH)), c(208,304,190,("It counts its fingers.",92,WH),("three. okay.",60,YE)), c(320,424,190,("It stands up.",116,WH),("sort of.",64,YE)), c(440,552,190,("It finds the beat.",104,WH)), c(572,652,190,("Then it sees you.",106,WH)), c(674,750,190,("Did I cook?",144,YE),("@jeffs_builds_",54,WH))]
