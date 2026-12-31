import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30; k_ = np.arange(END+1)/30
air = np.interp(t, k_, AIR[:END+1].astype(float)); v = np.interp(t, k_, np.array([kmh(f) for f in range(END+1)])); f0 = 62+(v-100)*.9+air*34+7*np.sin(2*np.pi*.8*t); ph = 2*np.pi*np.cumsum(f0)/SR
eng = np.tanh(1.6*(np.sin(ph)+.7*np.sin(2*ph+.3)+.5*np.sin(3*ph)+.35*np.sin(4.5*ph)))*(1+.25*np.sin(ph/2)); dist = np.interp(t, [0,.55,1.55,1.65,5.5,5.55,8.5,12,15,15.1,18.1,18.2,23.3,24.2,26], [.5,1.3,.35,1,1,.9,1,1,1,.35,.35,1.1,.6,1.3,.25])
fx += bp(eng, 60, 1500)*.11*dist+bp(rng.standard_normal(n), 250, 2600)*.075*(1-air)*dist+bp(rng.standard_normal(n), 500, 1400)*.05*air
r = np.flatnonzero(np.diff(AIR[:END].astype(int)) < 0)
for f in r: put(fx, fr(f+1), boom(1.0, 66), .75); put(fx, fr(f+1), bp(rng.standard_normal(int(.7*SR)), 300, 3500)*np.exp(-tt(.7)*6), .22)
for i, c in enumerate(CPS): f = int(np.searchsorted(S, c)); [put(fx, fr(f)+j*.09, ding(a, .7), .12) for j, a in enumerate((784,1047,1319)[:2+(i == 2)])]; put(fx, fr(f)-.3, whoosh(.6), .25)
f = int(np.searchsorted(S, CPS[2])); put(fx, fr(f), load("impact_01.mp3"), .4)
C_ = [(73.4,146.8,220,293.7),(73.4,155.6,233.1,293.7),(65.4,130.8,196,261.6),(73.4,146.8,185,220)]
def on(s, p): lull = 10.55 < s < 11.8 or 19.5 < s < 20.5; return {"pad":True,"bass":not lull,"arp":s > 2.6,"kick":not lull,"clap":not lull and s > 2.6,"hat":not lull}[p]
groove(mus, T, 128, C_, bars=1, on=on, claps=(1,3), arp=(0,2,3,2,1,2), arp_div=3, arp_g=.05, hi=2200, bass=(0,.75,1.5,2,2.75,3.5), bass_g=.2)
x = tt(.12); tom = lambda f: np.sin(2*np.pi*f*tt(.3)*(1+.5*np.exp(-tt(.3)*25)))*np.exp(-tt(.3)*12)
for b in range(int(T/(60/128*4))): [put(mus, b*60/128*4+k*60/128, tom(f), .13) for k, f in ((0,110),(.75,140),(1.5,98),(2.75,140),(3.25,165),(3.5,110))]
stereo(mus, fx, D+"/mix.wav")
