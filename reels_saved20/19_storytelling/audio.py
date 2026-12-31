import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+"/../kit", D]
from beat import *
T = 25.0; n = int(T*SR); mus = np.zeros(n); fx = np.zeros(n); fr = lambda k: k/30; WANT, PROB, CHOI, LEAP, LAND, OUTR = 78, 210, 340, 480, 540, 620
def blip(f0, f1, d=.13): x = tt(d); f = f0+(f1-f0)*x/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/d)**.6
for a in (12,30): put(fx, fr(a), blip(420,760), .2)
for a, p in ((128,1),(150,1.15)): put(fx, fr(a), blip(380*p,820*p,.2), .26); put(fx, fr(a+18), step(200,.12), .3)
for a, b in ((82,118),(180,254),(424,452),(462,478),(622,746)): [put(fx, fr(k), step(300+40*((k-a)//9 % 2),.08), .2) for k in range(a+9,b,9)]
for i in range(4): put(fx, fr(6+i*9), ding(660*(1,1.25,1.5,2)[i], .5), .10)
put(fx, fr(108), ding(1320,1.2), .22); put(fx, fr(108), load("shimmer_02.mp3"), .12); peak_at(fx, fr(184), whoosh(.9,600,5000), .35)
x = tt(2.0); put(fx, fr(244), bp(rng.standard_normal(len(x)),40,300)*np.minimum(x/.2,1)*np.exp(-x*1.4), 1.6); [put(fx, fr(246+k*2.3), step(90+7*(k % 4),.25), .5*(1-k/14)) for k in range(12)]; put(fx, fr(262), blip(700,300,.22), .28)
put(fx, fr(342), step(160,.2), .35); put(fx, fr(346), ding(523,.9), .12); put(fx, fr(352), blip(420,360,.2), .16); put(fx, fr(392), blip(420,640,.2), .18)
for k in range(400,452,13): put(fx, fr(k), thud(50,.3), .55); put(fx, fr(k+4), thud(46,.3), .35)
put(fx, fr(LEAP), blip(300,1100,.4), .24); peak_at(fx, fr(LEAP+22), whoosh(1.9,200,3600,.5), .5); put(fx, fr(LAND), boom(2.2,44), 1.0); [put(fx, fr(LAND+k*2.5), ding(880*r,1.2), .13) for k, r in enumerate((1,1.25,1.5,2,2.5,3))]; put(fx, fr(LAND), load("shimmer_02.mp3"), .2)
for a in (566,584,602): put(fx, fr(a), blip(460,900,.16), .18)
bt = .5; mn = [(110,130.8,164.8,220),(87.3,130.8,174.6,220)]; mj = [(130.8,164.8,196,261.6),(98,146.8,196,246.9),(110,130.8,164.8,220),(87.3,130.8,174.6,261.6)]
for b in range(int(T/bt)):
    s = b*bt; f = s*30; hot = f < WANT-4 or f >= LAND; dark = 250 <= f < LEAP-2
    if LEAP-2 <= f < LAND: continue
    cc = (mn if dark else mj)[(b//4) % (2 if dark else 4)]
    if b % 4 == 0: put(mus, s, pad(cc, 2.2, 700 if dark else 1100), .055)
    if not dark: [put(mus, s+h*bt/2, pluck(cc[(0,2,1,3,2,3,1,2)[(b*2+h) % 8]]*2, .45, 3000, 8), .08) for h in range(2)]; put(mus, s, pluck(cc[0], .45, 500, 6), .18)
    else: put(mus, s, pluck(cc[0]/2, .6, 260, 4), .24 if b % 2 == 0 else .1)
    if hot: put(mus, s, kick(), .3); put(mus, s+.25, hat(), .05); (put(mus, s, clap(), .1) if b % 2 else None)
x = tt(2.0); put(mus, fr(LEAP), pad((130.8,196,261.6,392), 2.1, 1600)*np.linspace(.3,1,int(2.1*SR)), .06)
stereo(mus, fx, D+"/mix.wav")
