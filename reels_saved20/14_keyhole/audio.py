import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
ck = np.array([clock(f) for f in range(END)])
def near(s): return float(np.interp(ck[min(int(s*30),END-1)], [0,75,112,200,266,352,388,470,570,628], [.05,.10,.14,.22,.38,.5,.72,.85,1,1]))
def tick(p): x = tt(.16); return (np.sin(2*np.pi*2100*p*x)*np.exp(-x*85)+.7*np.sin(2*np.pi*3350*p*x)*np.exp(-x*120)+.9*bp(rng.standard_normal(len(x)), 1200, 7000)*np.exp(-x*160)+.7*np.sin(2*np.pi*310*p*x)*np.exp(-x*42))
for k in range(int(T)+1): put(fx, k, tick(1 if k % 2 else .86), .62*near(k)); put(fx, k+.055, tick(1.25), .16*near(k))
air = bp(rng.standard_normal(n), 90, 600); inside = np.interp(np.arange(n)/SR*30, np.arange(END), np.clip((ck-360)/40,0,1)); fx += air*(.035+.05*inside)
whirr = bp(rng.standard_normal(n), 1800, 5200)*(1+np.sign(np.sin(2*np.pi*17*t)))*.012; fx += whirr*inside
sp = np.abs(np.gradient(np.array([path(c)[:3] for c in ck]), axis=0)).sum(1); sp = np.interp(np.arange(n)/SR*30, np.arange(END), np.clip(sp/.45,0,1.4)); fx += bp(rng.standard_normal(n), 250, 2200)*sp*.11
for k, g in ((104,.32),(372,.34)): peak_at(fx, fr(k), whoosh(.9, 300, 3600), g); put(fx, fr(k), step(150,.2), .3)
put(fx, fr(628), boom(1.4,46), .5); peak_at(fx, fr(684), whoosh(3.2, 200, 4200, .6), .5); put(fx, fr(738), boom(2.0,44), .6)
ch = [(73.4,146.8,174.6,220),(58.3,116.5,174.6,233.1),(87.3,130.8,174.6,220),(65.4,130.8,164.8,196)]
def on(s, part): return {"arp": True, "hat": s > 8.6, "bass": s > 4, "kick": 4 <= s < 20.9 or s >= 24.6, "clap": s > 13}.get(part, True)
for b in range(int(T/.5)):
    s = b*.5; cc = ch[(b//8) % 4]
    if b % 8 == 0: put(mus, s, pad(cc, 4.2, 900), .05)
    [put(mus, s+h*.25, pluck(cc[(0,2,1,3,2,3,1,2)[(b*2+h) % 8]]*4, .5, 3400, 7), .055+.03*(s > 13)) for h in range(2)]
    if on(s,"bass"): put(mus, s, pluck(cc[0], .5, 420, 5), .2)
    if on(s,"kick") and b % 2 == 0: put(mus, s, kick(), .26)
    if on(s,"hat"): put(mus, s+.25, hat(), .045)
    if on(s,"clap") and b % 4 == 2: put(mus, s, clap(), .07)
stereo(mus, fx, D+"/mix.wav")
