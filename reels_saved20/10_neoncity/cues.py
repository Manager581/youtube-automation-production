WH, YE = (255,255,255,255), (255,210,63,255)
def c(a, b, y, *lines, st=4): return dict(a=a, b=b, y=y, stagger=st, lines=list(lines), shade=.62)
P = [("Windows","someone is home"),("Signs","color with a job"),("Street lamps","pools of light"),("Traffic","now it moves"),("Rain","now it has weather"),("Wet road","every light, twice"),("Haze","depth for free")]
CUES = [c(-40,70,190,("I built a city",112,WH),("in code.",130,YE)), c(80,131,200,("Lights off.",124,WH))]+[c(137+60*i, 192+60*i, 190, (b,124,WH), (s,58,YE), st=3) for i, (b, s) in enumerate(P)]+[c(562,652,190,("All on.",140,YE)), c(664,780,190,("Which city next?",112,WH),("@jeffs_builds_",54,YE))]
