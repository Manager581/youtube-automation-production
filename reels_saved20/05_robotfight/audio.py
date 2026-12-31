import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *; from run import *
T = END/30; n = int(T*SR); t = np.arange(n)/SR; mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30
def clang(f, d=.7): x = tt(d); return sum(np.sin(2*np.pi*f*r*x+i)*np.exp(-x*(7+4*i)) for i, r in enumerate((1,1.62,2.71,4.1,5.6)))*.35
def tap(f): x = tt(.09); return np.sin(2*np.pi*f*x)*np.exp(-x*55)+.4*bp(rng.standard_normal(len(x)), 800, 4000)*np.exp(-x*90)
def hit(s, h, lv):
    g = {16:.5, 50:.75, 88:1.0}[h]; peak_at(fx, s-.03, whoosh(.32, 500, 4200), .18+.08*lv)
    if lv == 0: put(fx, s, tap(1100+200*g), .4*g)
    elif lv == 1: put(fx, s, tap(260), .7*g); put(fx, s, step(150, .14), .5*g)
    else: put(fx, s, clang(300-60*g), .16*g+.04*lv); put(fx, s, step(120, .22), .5*g+.05*lv)
    if lv == 4: put(fx, s, boom(1.5 if h == 88 else .7, 46 if h == 88 else 66), 1.0*g); put(fx, s+HITS[h]/30, bp(rng.standard_normal(int(.5*SR)), 2500, 9000)*np.exp(-tt(.5)*9), .22*g)
for i in range(4):
    for h in HITS: hit(fr(S0+i*ST+h), h, i)
    peak_at(fx, fr(S0+i*ST+31), whoosh(.34, 400, 3500), .2+.08*i); put(fx, fr(S0+i*ST+109), step(90, .3), .3+.1*i)
o = 0
for h, w in HITS.items(): hit(fr(S4+h+o), h, 4); o += w
peak_at(fx, fr(S4+33), whoosh(.34, 400, 3500), .5); put(fx, fr(S4+EXTRA+108), boom(.8, 58), .6)
hit(fr(11), 88, 4); put(fx, fr(40), boom(.8, 58), .6)
put(fx, fr(SLOW)-.1, whoosh(1.0, 100, 900, .8), .5); put(fx, fr(SLOW+20), boom(2.6, 36), 1.3); put(fx, fr(SLOW+20), load("impact_01.mp3"), .7); put(fx, fr(SLOW+20), clang(120, 2.2), .3); put(fx, fr(OUT_+4), step(95, .3), .4)
crowd = bp(rng.standard_normal(n), 350, 1700)*(1+.35*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.7*t)); k = np.arange(END+1)/30; lvl = np.zeros(END+1); lvl[:HOOK] = .05; lvl[S0+3*ST:] = .04; [lvl.__setitem__(slice(f,min(f+45,END+1)), np.linspace(.13,.05,len(lvl[f:f+45]))) for f in (11,S4+16,S4+52,S4+94,SLOW+20,OUT_)]; fx += crowd*np.interp(t, k, lvl)
g_ = np.zeros(n); C_ = [(73.4,146.8,174.6,220),(58.3,116.5,174.6,233.1),(65.4,130.8,196,261.6),(55,138.6,164.8,220)]; off = fr(S0)
def on(s, p):
    st = int(s/(ST/30)); sl = fr(SLOW)-off <= s < fr(OUT_)-off
    return not sl and {"pad":True,"bass":st >= 1,"arp":True,"kick":st >= 2 or s < 0,"clap":st >= 3,"hat":st >= 2}[p]
groove(g_, T-off, 130.909, C_, bars=1, on=on, arp=(0,1,2,3,2,1), arp_div=4, arp_g=.035, hi=2600, bass_g=.2, kick_g=.32); m_ = int(off*SR); mus[m_:] += g_[:n-m_]; h_ = np.zeros(n); groove(h_, off, 130.909, C_, bars=1, arp_div=4, arp=(0,1,2,3,2,1), arp_g=.035); mus[:m_] += h_[:m_]
stereo(mus, fx, D+"/mix.wav", .12)
