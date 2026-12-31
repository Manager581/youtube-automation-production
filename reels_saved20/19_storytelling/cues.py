WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.2)
CUES = [c(-40,74,190,("Every good story",100,WH),("takes 4 steps.",112,YE)), c(82,204,190,("1. Want",128,YE),("Someone wants something.",64,WH)), c(214,334,190,("2. Problem",128,YE),("Something gets in the way.",64,WH)), c(344,474,190,("3. Choice",128,YE),("Go home, or jump?",64,WH)), c(546,614,190,("4. Change",128,YE),("The choice changes them.",64,WH)), c(630,750,190,("Want. Problem.",96,WH),("Choice. Change.",96,YE),("@jeffs_builds_",54,WH))]
