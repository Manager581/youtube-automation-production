import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *
T = 25.0; n = int(T*SR); mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def box_(f, d=1.6): x = tt(d); return (np.sin(2*np.pi*f*x)*np.exp(-x*3.6)+.35*np.sin(2*np.pi*3.01*f*x)*np.exp(-x*9)+.18*np.sin(2*np.pi*5.4*f*x)*np.exp(-x*20))*np.minimum(x/.002,1)
def rustle(d=.35, seed=0): x = tt(d); r = np.random.RandomState(seed); g = np.repeat(r.rand(int(d*90)+2), SR//90)[:len(x)]; return bp(rng.standard_normal(len(x)), 1800, 9500)*g*np.sin(np.pi*np.clip(x/d,0,1))
def snap(p=1.0): x = tt(.14); return bp(rng.standard_normal(len(x)), 700, 6500)*np.exp(-x*70)+.6*np.sin(2*np.pi*170*p*x)*np.exp(-x*36)
SKY, HILL, WALL, TOWR, LIGHT, DRAG, RIB = 88, 124, 166, 204, 390, 480, 300
put(fx, fr(14), rustle(1.4,1), .5); peak_at(fx, fr(44), whoosh(1.3,200,1800), .35); put(fx, fr(58), boom(1.2,58), .6)
for i, a in enumerate((SKY,HILL,HILL+10,WALL,WALL+14,TOWR,TOWR+4,TOWR+8,TOWR+12,TOWR+18)+tuple(256+5*k for k in range(8))): sm = i > 9; put(fx, fr(a-3), rustle(.3,i), .16 if sm else .34); put(fx, fr(a+9), snap(1+.03*i), .15 if sm else .42)
for i in range(15): put(fx, fr(SKY+48+i*3), box_(1760*(1,1.125,1.25,1.5,1.667)[i % 5], .8), .05)
put(fx, fr(RIB), rustle(1.9,40), .3); peak_at(fx, fr(RIB+30), whoosh(1.6,500,4200), .25); put(fx, fr(RIB-20), step(110,.25), .5)
put(fx, fr(LIGHT), boom(1.8,50), .6); [put(fx, fr(LIGHT+k*3), snap(1.6), .14) for k in range(7)]
for k in range(362,690,13): put(fx, fr(k), step(420,.06), .13)
for k in range(DRAG,640,9): put(fx, fr(k), rustle(.26,k), .15)
peak_at(fx, fr(DRAG+20), whoosh(1.6,150,1600), .5); peak_at(fx, fr(DRAG+92), whoosh(1.3,200,2200), .4); put(fx, fr(620), boom(1.8,48), .4)
B_ = 60/108; ch = [(130.8,164.8,196,261.6),(110,130.8,164.8,220),(87.3,130.8,174.6,220),(98,146.8,196,246.9)]; mel = [784,659,523,587,659,784,880,784, 659,523,440,523,587,659,523,0, 698,880,1047,880,784,698,659,698, 784,740,784,988,880,784,587,0]
for b in range(int(T/B_)+1):
    s = b*B_; cc = ch[(b//4) % 4]; full = s >= fr(LIGHT)
    if b % 4 == 0: put(mus, s, pad(cc, 4*B_+.2, 850), .05)
    for h in range(3): put(mus, s+h*B_/3, box_(cc[(0,2,3)[h]]*2, 1.0), .06)
    m = mel[b % 32]; (put(mus, s, box_(m), .17) if m else None)
    if s > fr(WALL): put(mus, s, pluck(cc[0], .5, 420, 6), .17 if b % 2 == 0 else .09)
    if full: put(mus, s, kick(), .26 if b % 2 == 0 else 0); put(mus, s+B_/2, hat(), .035); (put(mus, s, clap(), .07) if b % 2 else None); (put(mus, s+B_/2, box_(m*2, .8), .05) if m else None)
stereo(mus, fx, D+"/mix.wav")
