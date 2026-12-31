import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *; END = SHOW   # the finished reel stops here, before the walk drags
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def taiko(f=70, d=1.1): x = tt(d); return (np.sin(2*np.pi*(f*x+2.2*(1-np.exp(-x*26))))*np.exp(-x*4.6)+.5*bp(rng.standard_normal(len(x)), 120, 900)*np.exp(-x*26))*np.minimum(x/.002,1)
def rim(): x = tt(.12); return (np.sin(2*np.pi*860*x)+.5*np.sin(2*np.pi*1420*x))*np.exp(-x*48)
def flute(f, d, g=1.0): x = tt(d); v = 1+.007*np.sin(2*np.pi*5.2*x)*np.clip((x-.25)/.4,0,1); ph = 2*np.pi*np.cumsum(f*v*(1-.045*np.exp(-x*16)))/SR; e = np.minimum(x/.09,1)*np.minimum((d-x)/.18,1); return g*(np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+.16*bp(rng.standard_normal(len(x)), f*.9, f*3))*np.maximum(e,0)
def koto(f, d=1.4): x = tt(d); return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(3+2.2*k))/k for k in range(1,7))*np.minimum(x/.002,1)
def ring(f, d=1.6): x = tt(d); return sum(np.sin(2*np.pi*f*r*x+i)*np.exp(-x*(3.4+2.4*i)) for i, r in enumerate((1,1.47,2.09,2.56,3.9,5.2)))*.3+bp(rng.standard_normal(len(x)), 4000, 12000)*np.exp(-x*32)*.8
def swish(d=.34, a=900, b=6500): return whoosh(d, a, b, .6)
wind = bp(rng.standard_normal(n), 180, 900)*(1+.6*np.sin(2*np.pi*.17*t)+.3*np.sin(2*np.pi*.41*t))*.055+bp(rng.standard_normal(n), 2500, 7000)*(1+.7*np.sin(2*np.pi*.23*t+1))*.014; fx += wind
for a, b in ((WALK,SEE),(OUTR,END)): [put(fx, fr(k), bp(rng.standard_normal(int(.16*SR)), 400, 3200)*np.exp(-tt(.16)*22), .24) for k in range(a+4,b,16)]
c1, c2, cu, dv = at(30), at(58), CUT, at(88)
for k in (22, c1-1, c2-1, dv-3, cu-1): peak_at(fx, fr(k), swish(), .55 if k in (22,cu-1) else .38)
for k in (c1, c2): put(fx, fr(k), ring(1240 if k == c1 else 1480), .42); put(fx, fr(k), step(180,.2), .5); put(fx, fr(k), boom(.7, 60), .4)
for k in (26, cu): put(fx, fr(k), boom(2.6, 38), 1.0); put(fx, fr(k)+.03, ring(1960, 2.4), .14)
put(fx, fr(at(152)), bp(rng.standard_normal(int(1.5*SR)), 1500, 8000)*np.exp(-tt(1.5)*2.6)*np.minimum(tt(1.5)/.08,1), .3); put(fx, fr(at(172)), ring(2300,.5), .06); put(fx, fr(at(188)), step(900,.07), .5)
D_ = [146.8,174.6,196,220,261.6,293.7]; bt = .5
for b in range(int(T/bt)):
    s = b*bt; f = s*30
    if HOOK <= f < DUEL-6 or f >= OUTR: 
        if b % 4 == 0: put(mus, s, taiko(62), .42)
        if b % 8 in (3,6): put(mus, s, taiko(84,.6), .22)
        if b % 2: put(mus, s, koto(D_[(b*5+b//8) % 6]*(2 if b % 8 > 4 else 1)), .12)
    elif DUEL <= f < cu-34 or f < 20:
        put(mus, s, taiko(58 if b % 4 == 0 else 76,.8), .44 if b % 2 == 0 else .3); put(mus, s+.25, taiko(92,.4), .22); (put(mus, s+.375, rim(), .12) if b % 2 else None)
        if b % 4 == 0: put(mus, s, pad((73.4,146.8,155.6,220), 2.1, 700), .05)
for s, f, d in ((fr(HOOK)+.3,440,1.1),(fr(HOOK)+1.5,392,.5),(fr(HOOK)+2.0,349.2,1.4),(fr(SEE)+.1,293.7,1.0),(fr(SEE)+1.1,261.6,1.2),(fr(cu-34),220,1.05),(fr(AFTER)+.5,440,.9),(fr(AFTER)+1.4,523.3,1.2),(fr(OUTR)+.2,587.3,1.0),(fr(OUTR)+1.3,523.3,.5),(fr(OUTR)+1.8,440,1.4),(fr(OUTR)+3.6,392,.6),(fr(OUTR)+4.2,440,2.2)): put(mus, s, flute(f, d), .15)
for a, d in ((HOOK,3.6),(SEE,2.3),(AFTER,2.3),(OUTR,7.0)): put(mus, fr(a), pad((73.4,110,146.8,220), d, 800), .05)
stereo(mus, fx, D+"/mix.wav")
