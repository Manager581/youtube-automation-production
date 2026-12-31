import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def key_(p=1.0): x = tt(.05); return bp(rng.standard_normal(len(x)), 1400, 6500)*np.exp(-x*130)+.35*np.sin(2*np.pi*240*p*x)*np.exp(-x*75)
def keys(a, b, r0, r1, g):
    s = fr(a)
    while s < fr(b): u = (s-fr(a))/(fr(b)-fr(a)); put(fx, s, key_(rng.uniform(.8,1.3)), g*rng.uniform(.6,1)); s += 1/(r0+(r1-r0)*u)*rng.uniform(.7,1.3)
keys(A, A+72, 11, 14, .20); keys(C_, C_+136, 14, 34, .17); keys(D_, OPEN-12, 24, 85, .13)
for i in range(3): put(fx, fr(i*6), step(150+60*i,.14), .45); peak_at(fx, fr(i*6), whoosh(.3,800,5000), .2)
[(peak_at(fx, fr(k), whoosh(.55,500,5200), .34), put(fx, fr(k+6), ding(g,.6), .12)) for k, g in ((20,392),(40,523),(60,784))]
for k, f in ((A,392),(C_,523),(D_,659)): put(fx, fr(k), boom(1.2,54), .6); put(fx, fr(k), ding(f,.9), .16)
peak_at(fx, fr(OPEN+10), whoosh(1.5,200,4200), .5); put(fx, fr(OPEN+12), boom(2.4,42), .9); put(fx, fr(OPEN+12), load("shimmer_02.mp3"), .16); put(fx, fr(SPLIT), step(170,.2), .5); peak_at(fx, fr(SPLIT+8), whoosh(.6,500,5000), .3)
e = gate(t, fr(OPEN), T, .8); crick = bp(np.sin(2*np.pi*4300*t), 3000, 6000)*np.clip(np.sin(2*np.pi*21*t),0,1)*(np.sin(2*np.pi*.9*t) > .2)*.03; lap = bp(rng.standard_normal(n), 200, 900)*(1+np.sin(2*np.pi*.37*t))*.05; crk = np.zeros(n); [put(crk, s, bp(rng.standard_normal(int(.02*SR)), 1500, 8000)*np.exp(-tt(.02)*260), rng.uniform(.1,.5)) for s in rng.uniform(fr(OPEN),T,90)]; fx += (crick+lap+crk*.5)*e
bt = .5; ch = [(98,146.8,196,246.9),(82.4,123.5,164.8,246.9),(65.4,130.8,196,261.6),(73.4,146.8,220,293.7)]; mel = [587,784,740,587,494,587,659,494, 523,659,784,659,587,740,880,0]
for b in range(int(T/bt)):
    s = b*bt; f = s*30; cc = ch[(b//4) % 4]; lv = 2 if f < HOOK else 0 if f < C_ else 1 if f < D_ else 2 if f < OPEN else 3
    if lv == 0: put(mus, s, np.sin(2*np.pi*cc[0]*2*tt(.18))*np.exp(-tt(.18)*14), .22); continue
    if b % 4 == 0: put(mus, s, pad(cc, 2.2, 900+400*lv), .05)
    [put(mus, s+h*.25, pluck(cc[(0,2,1,3,2,3,1,2)[(b*2+h) % 8]]*2, .45, 2600, 8), .07) for h in range(2)]; put(mus, s, pluck(cc[0], .45, 460, 6), .19)
    if lv >= 2: put(mus, s, kick(), .28); put(mus, s+.25, hat(), .05); (put(mus, s, clap(), .09) if b % 2 else None)
    if lv >= 3 and mel[b % 16]: x = tt(1.0); f_ = mel[b % 16]; put(mus, s, (np.sin(2*np.pi*f_*x)+.3*np.sin(4*np.pi*f_*x)*np.exp(-x*5))*np.exp(-x*3)*np.minimum(x/.01,1), .15)
stereo(mus, fx, D+"/mix.wav")
