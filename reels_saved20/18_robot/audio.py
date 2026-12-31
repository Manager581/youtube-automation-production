import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *
T = 25.0; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def servo(f0, f1, d=.5): x = tt(d); u = x/d; f = f0+(f1-f0)*np.sin(u*np.pi/2); ph = 2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.35*np.sin(2*ph)+.2*np.sin(3.02*ph))*np.sin(np.pi*u)**.5*(1+.25*np.sin(2*np.pi*46*x))
def chirp(fs, d=.09): return np.concatenate([np.sin(2*np.pi*f*tt(d))*np.sin(np.pi*tt(d)/d)**.6 for f in fs])
fx += bp(rng.standard_normal(n), 60, 300)*.05+.012*np.sin(2*np.pi*120*t)*(t > 2.8)
for f in (5,22,25,29,31,40): put(fx, fr(f), bp(rng.standard_normal(int(.05*SR)), 2000, 9000)*np.exp(-tt(.05)*60), .3)
put(fx, fr(40), chirp((523,659,784,1047), .07), .16); x = tt(1.4); put(fx, fr(34), np.sin(2*np.pi*(60+110*x)*x)*np.minimum(x,1)*np.exp(-np.maximum(x-1,0)*9), .2)
for f in (84,87,90): put(fx, fr(f), step(420, .09), .4)
for f, a, b_, d in ((86,240,430,.6),(118,420,300,.45),(146,300,470,.5),(176,460,330,.45),(202,280,520,.55),(302,500,300,.4),(312,200,260,.4),(327,220,560,.75),(352,420,340,.45),(366,330,430,.5),(382,430,330,.45),(614,260,420,.5),(654,420,300,.4)): put(fx, fr(f), servo(a, b_, d), .07)
for f in (234,237,240,258,261,264,276,278,280,283,285,287,289,291,293): put(fx, fr(f), step(900+20*(f % 7), .05), .3)
for f in (326,350): put(fx, fr(f), step(90, .25), .6)
put(fx, fr(364), step(140,.12), .35); put(fx, fr(380), step(120,.12), .35); put(fx, fr(618), step(95,.25), .55)
x = tt(.32); put(fx, fr(560), bp(rng.standard_normal(len(x)), 700, 5000)*np.abs(np.sin(2*np.pi*(9-14*x)*x))*np.exp(-x*5), .6)
put(fx, fr(590), chirp((880,1175), .1), .12); put(fx, fr(606), chirp((1175,880), .1), .1); put(fx, fr(672), chirp((784,988,1175,1568), .08), .17)
C_ = [(87.3,174.6,220,261.6),(65.4,196,246.9,329.6),(73.4,174.6,220,293.7),(98,146.8,196,246.9)]
# quiet pulse while it wakes, full groove for the dance and the finish; 120 bpm lines the kick up with every pose
def on(s, p): full = 14.49 <= s < 18.6 or s >= 22.49; soft = s < 14 ; return {"pad":s < 18.6 or s >= 22.4,"bass":full,"arp":full or (3 < s < 14),"kick":full,"clap":full,"hat":full}[p]
groove(mus, T, 120, C_, bars=1, on=on, arp=(0,2,3,1,2,3), arp_div=2, hi=2400, arp_g=.05, bass=(0,.75,1.5,2,2.5,3.25), bass_g=.24, kick_g=.38, clap_g=.15, hat_g=.07, pad_g=.05)
stereo(mus, fx, D+"/mix.wav")
