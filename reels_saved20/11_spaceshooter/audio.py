import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
fx += (bp(rng.standard_normal(n), 60, 420)*.1+.03*saw(74, t, 6)*(1+.2*np.sin(2*np.pi*7*t)))*np.interp(t, [0,23.7,24.4,T], [1,1,1.6,.4])
for i, (h, x, z, k) in enumerate(TARGETS):
    [put(fx, fr(q), zap(1700+60*(i % 5), 240, .18), .13) for q in (h-13,h-10,h-7) if q >= 0]; put(fx, fr(h), boom(1.1, 58-(i % 4)*3), .42 if k != "boss" else .3); put(fx, fr(h)+.03, ding(1318 if k == "rock" else 1568, .3), .035)
    if k == "fighter": [put(fx, fr(q), zap(900, 160, .24), .1) for q in (h-44,h-30)]
for k in range(486, DIE-6, 13): put(fx, fr(k), zap(700, 110, .3), .12)
for k in (414, 552): put(fx, fr(k), boom(.6, 90), .35); put(fx, fr(k), ding(220, .5), .12)
for i in range(4): x = tt(.42); put(fx, fr(446)+i*.5, np.sin(2*np.pi*(330+90*(x > .2))*x)*np.minimum(1,(.42-x)/.05)*.8, .09)
for i in range(9): put(fx, fr(DIE+i*3), boom(.8, 62), .3)
put(fx, fr(DIE+24), boom(3.0, 40), 1.0); put(fx, fr(DIE+20), load("impact_01.mp3"), .6); put(fx, fr(706), whoosh(1.4, 200, 2600), .5)
E_ = [(82.4,164.8,196,246.9),(82.4,155.6,196,246.9),(65.4,130.8,164.8,196),(73.4,146.8,185,220)]
def on(s, p): return {"pad":True,"bass":True,"arp":s < 2.5 or s > 6,"kick":not 14.9 < s < 16.2 and s < 21.4,"clap":s < 2.5 or (6 < s < 14.9) or (16.2 < s < 21.4),"hat":s < 21.4 and not 14.9 < s < 16.2}[p]
groove(mus, T, 140, E_, bars=1, on=on, arp=(0,1,2,3,2,1), arp_div=4, arp_g=.035, hi=3000, bass_g=.2, kick_g=.32)
stereo(mus, fx, D+"/mix.wav")
