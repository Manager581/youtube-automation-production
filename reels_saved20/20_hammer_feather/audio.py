import sys; sys.path.insert(0, "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/kit")
from snd import *
T = 24.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); T0 = .6386
ch = [(130.8,155.6,196),(103.8,130.8,155.6),(116.5,146.8,174.6),(98,123.5,146.8)]
for i in range(6): put(mus, i*4, pad(ch[i % 4], 4.3), .045); put(mus, i*4, pad((ch[i % 4][0]/2,), 4.3, 300), .1)
for b in range(48):
    s = b*.5; c = ch[int(s//4) % 4]; quiet = 8 <= s < 11 or 14.2 <= s < 18
    if not quiet: put(mus, s, kick(), .34*(b % 2 == 0)); put(mus, s+.25, hat(), .07)
    for j, k in enumerate((0,1,2,1)): put(mus, s+j*.125, pluck(c[k]*(4 if j % 2 else 2), .3, 2600, 14), .035 if not quiet else .018)
a = 105/30; put(fx, a, hat(), .3); put(fx, a+T0*2, thud(70), .95); put(fx, a+4.26, bp(rng.standard_normal(6000), 1500, 5000)*np.hanning(6000), .05)
pump = (bp(saw(48, t, 12), 60, 900)*(1+.5*np.sin(2*np.pi*13*t))+bp(rng.standard_normal(n), 900, 5000)*.6)*gate(t, 8.35, 10.65, .25)*.12; hiss = bp(rng.standard_normal(n), 3000, 9000)*np.interp(t, [8.3,8.5,10.6,10.8], [0,1,.1,0])*.07
v = 345/30; put(fx, v, hat(), .18); put(fx, v+T0*2, bp(thud(60), hi=260), 1.0); r = 428/30
rise = bp(rng.standard_normal(n), 300, 2500)*np.interp(t, [r, r+T0*6, r+T0*6+.03], [0,1,0])**2*.13; put(fx, r+T0*6, thud(44, .9), 1.1)
for i, c in enumerate((3, 8, 11, 14, 18.4, 22)): peak_at(fx, c, load(f"whoosh_0{(1,2,5)[i % 3]}.mp3"), .2)
put(fx, 22.05, load("shimmer_01.mp3"), .14)
M = mus+fx+pump+hiss+rise; finish(M, M+.5*(np.roll(mus, 620)-mus), "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/20_hammer_feather/mix.wav")
