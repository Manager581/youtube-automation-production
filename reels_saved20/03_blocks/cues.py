import json, os
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.json"))); WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines))
CUES = [c(-40,93,220,("This video is",92,WH),(J["video"],170,WH)), c(104,176,220,("The code behind it is",84,WH),(J["code"],170,YE)), c(186,282,200,("800 blocks of video.",92,WH),("1 block of code.",92,YE)), c(300,412,220,("No footage.",112,WH),("Just text files.",96,YE)), c(436,548,220,("Press run,",112,WH),("and it plays.",112,YE)), c(572,690,200,("What should I",104,WH),("build next?",124,YE),("@jeffs_builds_",50,WH))]
