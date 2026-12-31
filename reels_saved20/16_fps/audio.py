import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
F_ = np.arange(n)/SR*30; wv = np.sin(F_*.045-1.2); f0 = 78+9*np.sin(F_*.09)+6*np.sin(F_*.031); ph = 2*np.pi*np.cumsum(f0)/SR; eng = (np.sin(ph)+.6*np.sin(2*ph+.4)+.45*np.sin(3*ph)+.25*np.sin(5*ph))*(1+.25*np.sin(ph*.5)); fx += bp(eng, 50, 900)*.05; wet = bp(rng.standard_normal(n), 1600, 6500)*.016; fx += wet*(1+.4*np.abs(wv))
for s in np.arange(1.2, T-1, 1.7): x = tt(1.0); e = np.exp(-((x-.5)/.16)**2); put(fx, s-.5, (bp(rng.standard_normal(len(x)), 200, 2200)*.8+.25*saw(104*(1-.13*np.tanh((x-.5)*8)), x, 4))*e, .15)
def up(d=.55, a=300, b=1200): x = tt(d); f = a*(b/a)**(x/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/d)**.7
put(fx, fr(40), boom(1.4,50), .7); put(fx, fr(40), up(.5), .14); peak_at(fx, fr(42), whoosh(.7,500,6000), .35)
for i in range(6): a = S0+i*SEG; put(fx, fr(a), step(170+20*i,.16), .55); (put(fx, fr(a+8), up(.55, 260+60*i, 700+180*i), .13), put(fx, fr(a+24), ding(660*(1,1.125,1.25,1.5,1.667,2)[i], .8), .15)) if i else put(fx, fr(a+4), ding(330,.6), .12)
put(fx, fr(S0+6*SEG), boom(2.0,46), .7); bt = 60/112.5; ch = [(82.4,164.8,196,246.9),(65.4,130.8,196,261.6),(73.4,146.8,220,293.7),(98,146.8,196,246.9)]
# the beat itself starts choppy and fills in as the frame rate climbs
for b in range(int(T/bt)+1):
    s = b*bt; f = s*30; lv = 5 if 40 <= f < HOOK else 0 if f < 40 else min(5,(f-S0)//SEG); cc = ch[(b//4) % 4]
    if b % 4 == 0: put(mus, s, pad(cc, 4*bt+.1, 700+260*lv), .05)
    dv = (1,1,2,2,4,4)[int(lv)]; [put(mus, s+h*bt/dv, pluck(cc[(0,2,1,3,2,3,1,2)[(b*dv+h) % 8]]*2, .4, 1800+500*lv, 8), .075) for h in range(dv)]
    put(mus, s, pluck(cc[0], .4, 420+60*lv, 6), .22); (put(mus, s+bt/2, pluck(cc[0], .3, 420, 8), .13) if lv >= 1 else None)
    if lv >= 0 and b % 2 == 0 or lv >= 2: put(mus, s, kick(), .30)
    if lv >= 1: put(mus, s+bt/2, hat(), .05)
    if lv >= 3 and b % 2: put(mus, s, clap(), .11)
    if lv >= 4: [put(mus, s+h*bt/4, hat(), .025) for h in (1,3)]
stereo(mus, fx, D+"/mix.wav")
