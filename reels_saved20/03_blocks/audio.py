import sys; sys.path.insert(0, "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/kit")
from snd import *
T = 23.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); f = lambda k: k/30
def click(p=1.0): x = tt(.05); return (np.sin(2*np.pi*rng.uniform(900,1900)*p*x)+.7*bp(rng.standard_normal(len(x)), 1500, 7000))*np.exp(-x*95)
def rain(a, b, k, g, p=1.0):
    for s in np.sort(rng.uniform(a, b, k)): put(fx, s, click(p), g*rng.uniform(.3, 1))
for l in range(8): put(fx, f(10+l*4.2), thud(70-3*l, .3), .3); rain(f(7+l*4.2), f(12+l*4.2), 22, .06)
put(fx, f(96), thud(40, .9), 1.1); peak_at(fx, f(98), load("impact_01.mp3"), .35); rain(f(122), f(150), 150, .075, .8)
put(fx, f(22), thud(120, .2), .3); put(fx, f(133), thud(110, .25), .5)
for a, b in ((190, 246), (292, 350), (424, 480), (558, 612)): rain(f(a), f(b), 170, .055, 1.1); put(fx, f(b), thud(58, .4), .55); peak_at(fx, f(a-6), load("whoosh_05.mp3"), .22)
for i in range(7): put(fx, f(96+(35+i)*60/128*30), thud(130, .16), .22)
for i in range(26): put(fx, f(300)+i*.085+rng.uniform(-.02,.02), load("typewriter_key.wav")[:int(.12*SR)], .14)
put(fx, f(470), load("shimmer_01.mp3"), .16); ks, hs, cs = kick(), hat(), clap(); B = 60/128; roots = [49, 58.27, 65.41, 43.65]
for b in range(int((T-3.2)/B)):
    s = 3.2+b*B; r = roots[(b//4) % 4]; thin = f(285) < s < f(412)
    if not thin or b % 2 == 0: put(mus, s, ks, .42)
    put(mus, s+B/2, hs, .11)
    if b % 2: put(mus, s, cs, .12)
    for j in (0, 1.5, 2.5): put(mus, s+j*B/4, pluck(r*2 if j == 2.5 else r, .22, 620, 12), .19)
    if not thin:
        for j, m in enumerate((8, 9, 12, 9)): put(mus, s+j*B/4, pluck(r*m, .16, 4200, 20), .035)
for i in range(3): put(mus, i*1.05, pluck(98, .9, 900, 4), .12)
finish(mus+fx+(np.roll(fx, 380)*.25), mus+fx*.9+np.roll(mus, 540)*.18, "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/03_blocks/mix.wav", fade=.4)
