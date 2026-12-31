WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.42)
P = [("Crystal","sapphire, hard to scratch"),("Hands","three speeds, one axle"),("Dial","the face you read"),("Gear train","turns seconds into hours"),("Mainspring","the engine, wound tight"),("Balance wheel","8 beats a second"),("Rotor","your wrist winds it"),("Case","holds it all together")]
CUES = [c(-40,73,190,("What's inside",108,WH),("a watch?",130,YE)), c(82,148,200,("Take it apart.",108,WH))]+[c(153+60*i, 209+60*i, 190, (b,124,WH), (s,58,YE), st=3) for i, (b, s) in enumerate(P)]+[c(636,698,190,("Now close it.",108,WH)), c(706,780,190,("Still ticking.",112,WH),("@jeffs_builds_",54,YE))]
