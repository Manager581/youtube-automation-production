import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def metal(f, d=.6): x = tt(d); return sum(np.sin(2*np.pi*f*r*x)*np.exp(-x*(9+4*i)) for i, r in enumerate((1,2.76,5.4,8.93)))*.4
def crumble(d=1.0):
    o = np.zeros(int(d*SR))
    for _ in range(60): put(o, rng.random()**1.8*d*.8, step(rng.uniform(180,700), .07), rng.uniform(.1,.5))
    return o
def swing(s, lv, sp=1.0):
    h = s+fr(HIT)
    if lv >= 1: put(fx, s+.1, whoosh(.6, 200, 900), .12)
    if lv >= 1: peak_at(fx, h-.09, whoosh(.34 if lv >= 2 else .5, 400, 4000), .55 if lv >= 2 else .25)
    put(fx, h, step(300), .3); put(fx, h, metal(620), .1 if lv < 3 else .2)
    if lv >= 3: put(fx, h, step(150, .25), .55)
    if lv >= 4: put(fx, h+fr(stop(lv)), crumble(1.1), .5)
    if lv >= 5: put(fx, h, thud(80, .5), .5)
    if lv >= 6: put(fx, h+fr(5), bp(rng.standard_normal(int(.9*SR)), 500, 7000)*np.exp(-tt(.9)*7), .22)
    if lv >= 7: put(fx, h, boom(2.2, 38), 1.25); put(fx, h, load("impact_01.mp3"), .8); put(fx, h, thud(34, 1.3), 1.0)
swing(-20/30, 7)
for i in range(NCY): swing(fr(HOOK+i*CY), i)
swing(fr(SPLIT), 7); swing(fr(OUT_-29), 7); x = tt(1.8); put(fx, fr(OUT_+7), np.sin(2*np.pi*(70-14*x)*x)*np.exp(-x*1.6), .35)
C_ = [(55,110,164.8,196),(55,116.5,174.6,220),(49,98,146.8,196),(51.9,103.8,155.6,207.7)]; hits = [fr(16)]+[fr(HOOK+i*CY+HIT) for i in range(NCY)]
near = lambda s: any(-.35 < s-h < .25 for h in hits)
groove(mus, T, 109.09, C_, bars=1, on=lambda s, p: {"pad":True,"bass":not near(s),"arp":2.2 < s < 19.6 and not near(s),"kick":2.2 < s < 17.6 and not near(s),"clap":4.4 < s < 17.6 and not near(s),"hat":s > 2.2 and s < 19.6 and not near(s)}[p], arp=(0,2,1,2), arp_div=2, hi=1800, kicks=(0,2), kick_g=.18, bass=(0,1.5,2.5), bass_g=.14)
stereo(mus, fx, D+"/mix.wav", .1)
