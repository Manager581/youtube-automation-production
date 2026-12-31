import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); mus = np.zeros(n); fx = np.zeros(n); BT = 13.5/30
def env(x, a, d): return np.minimum(x/a,1)*np.exp(-x*d)
def marimba(f,d=.5): x = tt(d); return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*3.93*f*x)*np.exp(-x*30))*env(x,.002,9)
def lead(f,d=.42): x = tt(d); return bp(saw(f*.996,x)+saw(f*1.004,x)+saw(f*2,x)*.3, hi=4200)*env(x,.004,5)*.6
def sq(f,d=.24): x = tt(d); y = np.sign(np.sin(2*np.pi*f*x)-.35); return y*env(x,.001,7)*.5
def bell(f,d=.6): x = tt(d); return np.sin(2*np.pi*f*x+1.4*np.exp(-x*9)*np.sin(2*np.pi*2*f*x))*env(x,.002,6)
def brass(f,d=.34): x = tt(d); return bp(sum(saw(f*k,x) for k in (1,1.005,.5)), hi=1200+2600*.5)*np.minimum(x/.02,1)*np.exp(-x*4)*.7
def strings(f,d=.7): x = tt(d); return bp(sum(saw(f*k*(1+.004*np.sin(2*np.pi*5*x)),x) for k in (.997,1,1.004)), hi=2600)*np.minimum(x/.06,1)*np.minimum((d-x)/.2,1)*.5
def fm(f,d=.4): x = tt(d); return np.sin(2*np.pi*f*x+2.5*np.exp(-x*14)*np.sin(2*np.pi*3.5*f*x))*env(x,.002,7)
def felt(f,d=1.0): x = tt(d); return (np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x)*np.exp(-x*5))*env(x,.008,3.4)
def click(f,d=.16): x = tt(d); return (np.sin(2*np.pi*f*1.5*x)*np.exp(-x*32)+.6*bp(rng.standard_normal(len(x)),1500,6000)*np.exp(-x*120)+.5*np.sin(2*np.pi*f*x)*np.exp(-x*14))
def synth(f,d=.5): x = tt(d); return bp(saw(f*.994,x)+saw(f*1.006,x)+.5*saw(f*.5,x), hi=3400)*env(x,.006,4)*.6
IN = [marimba,lead,sq,bell,brass,strings,fm,felt,click,synth]; GA = [.24,.16,.17,.20,.17,.20,.20,.26,.26,.16]
RF = [[(0,392),(.5,523),(1,659),(1.5,587),(2,523),(2.5,587),(3,659),(3.5,784)],[(0,440),(.5,523),(1,659),(1.5,784),(2,698),(2.5,659),(3,587),(3.5,523)]]
CH = [(130.8,164.8,196,261.6),(110,130.8,164.8,220),(87.3,130.8,174.6,220),(98,146.8,196,246.9)]
def bar(s, k, i, g=1, full=True):
    cc = CH[i % 4]; put(mus, s, pad(cc, 4*BT, 900), .04*g)
    for b, f in RF[i % 2]: put(mus, s+b*BT, IN[k](f*(.5 if k in (4,) else 1)), GA[k]*g)
    for b in range(4): put(mus, s+b*BT, pluck(cc[0], .4, 480, 6), .19*g); put(mus, s+(b+.5)*BT, pluck(cc[0]*2, .25, 700, 10), .07*g); (put(mus, s+b*BT, kick(), .30), put(mus, s+(b+.5)*BT, hat(), .05), (put(mus, s+b*BT, clap(), .10) if b % 2 else None)) if full else None
for i in range(6): s = i*BT; k = HK[i]; cc = CH[(i//2) % 4]; [put(mus, s+h*BT/2, IN[k]((523,784)[h]), GA[k]*1.1) for h in range(2)]; put(mus, s, kick(), .32); put(mus, s, pluck(cc[0], .4, 480, 6), .2); put(mus, s+BT/2, hat(), .05); put(fx, s, step(300,.09), .3); (put(mus, s, clap(), .1) if i % 2 else None)
for i in range(10): bar((HOOK+i*SEG)/30, i, i); put(fx, (HOOK+i*SEG)/30, ding(1047*(1,1.125,1.25,1.335,1.5)[i % 5], .5), .10); peak_at(fx, (HOOK+i*SEG)/30-.02, whoosh(.36,900,6000), .20)
for q in range(2): s = (GRID+q*SEG)/30; [put(mus, s+b*BT, sum(IN[k](f)[:int(.24*SR)]*GA[k] for k in (1,3,5)), .6) for b, f in RF[q]]; bar(s, 0, q, .9)
[put(fx, (GRID+j*1.5)/30, blipx, .12) for j, blipx in enumerate(np.sin(2*np.pi*(400+60*j)*tt(.07))*np.sin(np.pi*tt(.07)/.07) for j in range(10))]
put(fx, GRID/30, boom(1.4,50), .5); put(fx, (GRID+SEG)/30, step(200,.12), .4); put(mus, (END-6)/30, pad(CH[0], .3, 900), .01)
for f in range(0, GRID, 7): put(fx, f/30, bp(rng.standard_normal(int(.05*SR)), 500, 3000)*np.exp(-tt(.05)*80), .09)
stereo(mus, fx, D+"/mix.wav")
