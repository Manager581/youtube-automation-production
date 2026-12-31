import sys; sys.path.insert(0, "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/kit")
from snd import *
T = 26.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30; B = .5
w = rng.standard_normal(n); on = {"windows":4.5,"signs":6.5,"lamps":8.5,"traffic":10.5,"rain":12.5,"wet":14.5,"haze":16.5}; OFF = 2.5
hook = gate(t, 0, OFF, .02)
rain = bp(w, 1800, 9000)*.05+bp(rng.standard_normal(n), 300, 900)*.03
city = bp(rng.standard_normal(n), 60, 260)*.12
hum = sum(np.sin(2*np.pi*f*t+i)*a for i, (f, a) in enumerate(((120,.5),(240,.3),(360,.18),(600,.07))))*(1+.2*np.sin(2*np.pi*.7*t))
fx += rain*(hook+gate(t, on["rain"], T, .5))+city*(hook+gate(t, on["traffic"], T, .4))+hum*.03*(hook+gate(t, on["signs"], T, .3))
put(fx, OFF, thud(52, .9), .9); x = tt(.7); put(fx, OFF, np.sin(2*np.pi*(240*np.exp(-x*3.2))*x)*np.exp(-x*3), .25)
def clunk(p=1.0): x = tt(.22); return (np.sin(2*np.pi*190*p*x)*np.exp(-x*30)+.6*bp(rng.standard_normal(len(x)), 900, 4200)*np.exp(-x*70))
for i, s in enumerate(on.values()): put(fx, s, clunk(1+.04*i), .55); put(fx, s, thud(58, .4), .5)
for k in range(14): put(fx, 4.5+k*.05, clunk(1.5+.08*k), .1)
for k in (0,.07,.16,.2,.31): x = tt(.05); put(fx, 6.5+k, bp(rng.standard_normal(len(x)), 2000, 9000)*np.exp(-x*60), .3)
put(fx, 14.5, load("shimmer_02.mp3"), .12); peak_at(fx, 16.6, load("whoosh_05.mp3"), .22); peak_at(fx, 18.5, load("whoosh_03.mp3"), .3); put(fx, 18.5, load("impact_01.mp3"), .45)
for s, p in ((10.9,-1),(12.0,1),(13.6,-1),(15.6,1),(17.3,-1),(19.7,1),(21.5,-1),(23.4,1)):
    x = tt(1.1); e = np.exp(-((x-.5)/.2)**2); put(fx, s-.5, bp(rng.standard_normal(len(x)), 180, 1500)*e+.3*saw(92*(1-.12*np.tanh((x-.5)*7)), x, 5)*e, .16)
ch = [(82.4,164.8,196,246.9),(65.4,130.8,164.8,246.9),(98,146.8,196,293.7),(73.4,146.8,185,220)]; arp = (0,2,1,3,2,1,3,2)
for b in range(52):
    s = b*B; cc = ch[(b//8) % 4]
    if OFF-.01 <= s < 4.5: continue
    full = s < OFF or s >= 18.5
    if b % 8 == 0 or s in (4.5, 18.5): put(mus, s, pad(cc, 4.1 if b % 8 == 0 else 3.6, 1000), .045)
    put(mus, s, pluck(cc[0], .45, 520, 6), .2); put(mus, s+.25, pluck(cc[0], .3, 520, 8), .11)
    if full or s >= 6.5:
        for h in range(2): put(mus, s+h*.25, pluck(cc[arp[(b*2+h) % 8]]*2, .35, 2600, 9), .055)
    if full or s >= 8.5: put(mus, s, kick(), .32)
    if full or s >= 10.5: put(mus, s+.25, hat(), .06)
    if (full or s >= 12.5) and b % 2: put(mus, s, clap(), .11)
finish(mus+fx+.18*np.roll(fx, 1700), mus*.97+fx*.94+.18*np.roll(fx, 2600)+.25*np.roll(mus, 620), "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/10_neoncity/mix.wav")
