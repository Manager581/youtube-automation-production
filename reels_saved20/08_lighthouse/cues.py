WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines))
def step(i, big, sub): a = 75+75*i; return c(a+5, a+75, 215, (f"{i} of 8",46,WH), (big,132,WH), (sub,60,YE), st=3)
CUES = [c(-40,73,230,("One lighthouse.",104,WH),("8 steps of light.",104,YE)), c(79,149,230,("Start with nothing.",96,WH)), step(1,"Moonlight","one cold light, far away"), step(2,"Shadows","now it has weight"), step(3,"Sky fill","blue in the dark parts"), step(4,"Windows","somebody is home"), step(5,"The beam","one turn every 10 seconds"), step(6,"Fog","light needs air to hit"), step(7,"Rain","wet rock shines"), step(8,"Lightning","a blink of daylight"), c(762,870,225,("Would you sail",104,WH),("in this?",128,YE),("@jeffs_builds_",50,WH))]
