import sys; sys.path.insert(0, "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/kit")
from snd import *
T = 26.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def tick(p=1.0): x = tt(.035); return (np.sin(2*np.pi*3400*p*x)+.6*np.sin(2*np.pi*5200*p*x)+.5*bp(rng.standard_normal(len(x)), 3000, 11000))*np.exp(-x*190)
def metal(f): x = tt(.9); return sum(np.sin(2*np.pi*f*r*x)*np.exp(-x*(5+3*i)) for i, r in enumerate((1,2.76,5.4,8.93)))*.4
near = np.interp(np.arange(208)/8, [0,2.4,2.8,16.9,17.1,18.9,19.1,23.2,23.4,26], [1,1,.25,.25,.85,.85,.25,.25,1,1])
for i in range(208): put(fx, i/8, tick(1 if i % 2 else .86), .17*near[i])
for i in range(9): put(fx, fr(78+i*2.5+6), metal(520+90*i), .1); peak_at(fx, fr(84), load("whoosh_03.mp3"), .3) if i == 0 else None
note = [220,261.6,293.7,329.6,392,440,523.3,392]
for i in range(8): s = fr(150+60*i); put(fx, s+.05, metal(note[i]*2), .14); peak_at(fx, s+.12, load("whoosh_05.mp3"), .14); put(mus, s, pluck(note[i]/2, 1.8, 1800, 2.2), .16)
for i in range(9): s = fr(632+i*4+19); put(fx, s, thud(150-8*i, .14), .4); put(fx, s, metal(900-50*i), .12)
put(fx, fr(686), load("impact_01.mp3"), .5); put(fx, fr(687), thud(48, .7), .7); put(fx, fr(700), load("shimmer_02.mp3"), .12)
ch = [(110,164.8,220,261.6),(87.3,130.8,174.6,220),(130.8,196,261.6,329.6),(98,146.8,196,246.9)]; B = .5
for b in range(52):
    s = b*B; cc = ch[(b//8) % 4]
    if b % 8 == 0: put(mus, s, pad(cc, 4.2, 900), .045); 
    if s < 2.4 or 21 < s < 23.2: continue
    if b % 4 == 0 or b % 8 == 5: put(mus, s, kick(), .3)
    if b % 4 == 2: put(mus, s, clap(), .1)
    put(mus, s+.27, hat(), .05); put(mus, s, pluck(cc[0]/2, .45, 420, 6), .16 if b % 2 == 0 else .07)
finish(mus+fx+.2*np.roll(fx, 1900), mus+fx*.92+.2*np.roll(fx, 2700)+.3*np.roll(mus, 700), "/Users/jefflawrence/Documents/youtube-automation-production/reels_saved20/07_watch/mix.wav")
