import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *
T = 26.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30; G, M, L, S, B_, FU = 90, 190, 290, 390, 490, 590
wind = bp(rng.standard_normal(n), 140, 700)*(1+.5*np.sin(2*np.pi*.13*t)+.3*np.sin(2*np.pi*.31*t+1))*.10+bp(rng.standard_normal(n), 900, 2600)*(1+np.sin(2*np.pi*.11*t+2))*.012
full = gate(t, 0, fr(G), .02)+gate(t, fr(L), T, .4); snow = gate(t, 0, fr(G), .02)+gate(t, fr(S), T, .4); fx += wind*(full*.6+snow*.6)
cr = np.zeros(n); [put(cr, s, bp(rng.standard_normal(int(.02*SR)), 1500, 8000)*np.exp(-tt(.02)*260), rng.uniform(.1,.5)) for s in rng.uniform(0,T,170)]; fx += cr*full*.45
def creak(d=.5): x = tt(d); f = 340+60*np.sin(2*np.pi*3*x); return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-((x-d/2)/.12)**2)*(.6+.4*np.sin(2*np.pi*38*x))
for k in (20,64,330,412,470,540,620,690,742): put(fx, fr(k), bp(creak(), 500, 2600), .06)
put(fx, fr(G), boom(1.4,46), .7); 
for k, f in ((G,392),(M,440),(L,523),(S,587),(B_,659),(FU,784)): put(fx, fr(k), step(200,.12), .5); put(fx, fr(k), ding(f,1.4), .15)
x = tt(.7); put(fx, fr(L), bp(rng.standard_normal(len(x)), 700, 7000)*np.exp(-x*7)*np.minimum(x/.02,1), .7); put(fx, fr(S), load("shimmer_02.mp3"), .14); peak_at(fx, fr(B_+4), whoosh(1.0,300,2400), .3); put(fx, fr(FU), boom(2.2,44), .6)
def felt(f, d=1.8): x = tt(d); return (np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2*f*x)*np.exp(-x*4)+.12*np.sin(2*np.pi*3*f*x)*np.exp(-x*7))*np.exp(-x*2.6)*np.minimum(x/.008,1)
bt = 60/90; ch = [(98,146.8,196,246.9),(82.4,123.5,164.8,246.9),(65.4,130.8,196,261.6),(73.4,146.8,220,293.7)]; mel = [587,0,494,440,392,0,440,494, 523,0,494,392,440,0,0,0]
for b in range(int(T/bt)+1):
    s = b*bt; f = s*30; cc = ch[(b//4) % 4]; bare = G <= f < L
    if b % 4 == 0: put(mus, s, pad(cc, 4*bt+.3, 620 if bare else 950), .045)
    put(mus, s, felt(cc[(0,2,1,3)[b % 4]]), .16); put(mus, s+bt/2, felt(cc[(2,3,2,1)[b % 4]]*2, 1.2), .08)
    m = mel[b % 16]; (put(mus, s, felt(m*(1 if bare else 2) if m else 1), .11) if m and not bare else None)
    if f >= S or f < G: put(mus, s, kick(), .16 if b % 2 == 0 else 0); put(mus, s+bt/2, hat(), .022)
    if f >= FU: put(mus, s, felt(cc[0]/2, 1.6), .2)
stereo(mus, fx, D+"/mix.wav")
