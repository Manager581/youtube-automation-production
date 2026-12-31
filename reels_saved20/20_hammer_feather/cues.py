WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.35)
CUES = [c(-40,88,170,("Hammer or feather?",98,WH),("Which lands first?",98,YE)), c(93,160,150,("With air",128,WH),("2x slower",50,YE)), c(163,238,150,("The feather floats.",96,WH),("2x slower",50,YE)),
 c(244,328,250,("Now pump",118,WH),("the air out.",118,YE)), c(333,381,150,("No air",128,WH),("2x slower",50,YE)), c(384,418,150,("Same time.",128,YE)), c(424,548,150,("Same drop.",108,WH),("Same speed.",108,YE),("6x slower",50,WH)),
 c(555,658,170,("David Scott did this",88,WH),("on the Moon in 1971.",88,YE)), c(664,720,230,("Galileo was right.",104,WH),("@jeffs_builds_",54,YE))]
