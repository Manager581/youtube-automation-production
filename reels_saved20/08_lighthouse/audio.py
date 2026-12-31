import sys; sys.path.insert(0, "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/kit")
from snd import *
T = 29.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30; N1, N2 = rng.standard_normal(n), rng.standard_normal(n)
full = gate(t, 0, 2.5, .02)+gate(t, 22.5, 29, .3); wind = bp(N1, 180, 900)*(.6+.4*np.sin(2*np.pi*.11*t+1))*(.6+.4*np.sin(2*np.pi*.29*t)); sea = bp(N2, 60, 700)*(.45+.55*np.sin(2*np.pi*.17*t)**2)
amb = np.clip(full+np.interp(t, [2.5,5,7.5,22.5], [0,.12,.3,.75])*(t > 2.5)*(t < 22.5), 0, 1); bed = (wind*.2+sea*.42)*amb; rain = bp(N1*.7+N2*.3, 2200, 9500)*.055*(gate(t,0,2.5,.02)+gate(t,20,29,.35))
def thunder(d=2.6): x = tt(d); y = bp(rng.standard_normal(len(x)), 28, 210)*np.exp(-x*1.5)*(1+.8*np.sin(2*np.pi*3.1*x+1)*np.exp(-x)); y[:int(.25*SR)] += bp(rng.standard_normal(int(.25*SR)), 700, 6000)*np.exp(-tt(.25)*16)*.28; return y
for b, g in ((14,.9),(52,.6),(697,1),(722,.6),(768,.8),(815,1),(846,.6)): put(fx, fr(b)+.05, thunder(), g*1.5)
scale = [110,130.8,146.8,164.8,196,220,261.6,293.7]
for i in range(8):
    at = fr(150+75*i)+.1; put(mus, at, pluck(scale[i], 2.4, 2200, 1.9), .16); put(mus, at, pluck(scale[i]*2, 2.0, 3000, 2.6), .07); put(fx, at, thud(55, .5), .32); peak_at(fx, at+.12, load(f"whoosh_0{(1,2,5)[i % 3]}.mp3"), .16)
    put(mus, at, pad((scale[i]/2, scale[i]*.75), 2.7, 260+130*i), .05+.008*i)
put(mus, 0, pad((55,82.4,110,164.8), 2.7, 900), .1); put(mus, 22.6, pad((55,82.4,110,164.8), 3.3, 1300), .1); put(mus, 25.3, pad((49,73.4,98,146.8), 3.7, 1500), .1)
x = tt(1.9); horn = bp(saw(87.3, x)+saw(88.1, x), hi=520)*np.minimum(x/.12,1)*np.minimum((1.9-x)/.3,1); put(fx, 17.75, horn, .16); put(fx, 25.6, horn, .13)
put(fx, 2.5, thud(38, .6), .7); L = mus+fx+bed+rain; finish(L, mus+np.roll(fx, 420)+np.roll(bed, 900)+np.roll(rain, 1400), "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/08_lighthouse/mix.wav")
