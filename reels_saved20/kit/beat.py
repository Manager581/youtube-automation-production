"""One groove builder with enough knobs that every reel gets its own music"""
from snd import *
def groove(mus, T, bpm, chords, bars=2, kicks=(0,1,2,3), claps=(1,3), hats=.5, bass=(0,.5,1,1.5,2,2.5,3,3.5), arp=(0,2,1,3), arp_div=2, arp_oct=2, hi=2600, pad_g=.045, kick_g=.3, bass_g=.17, arp_g=.05, clap_g=.1, hat_g=.05, on=lambda s, part: True, swing=0.0):
    """on(second, part) switches 'pad','bass','arp','kick','clap','hat' in and out over time"""
    B = 60/bpm; n = int(T/B)+1
    for b in range(n):
        s = b*B; bar, beat = b//4, b % 4; c = chords[(bar//bars) % len(chords)]
        if s >= T-.05: break
        if beat == 0 and bar % bars == 0 and on(s, "pad"): d = min(4*bars*B+.15, T-s); put(mus, s, pad(c, d, hi*.4), pad_g) if d > 1 else None
        for x in bass:
            if int(x) == beat and on(s, "bass"): put(mus, s+(x-beat)*B, pluck(c[0]/(1 if c[0] < 70 else 2), .8*B, 480, 6), bass_g if x == int(x) else bass_g*.6)
        if arp and on(s, "arp"):
            for h in range(arp_div): put(mus, s+(h+(swing if h % 2 else 0))*B/arp_div, pluck(c[arp[(b*arp_div+h) % len(arp)] % len(c)]*arp_oct, .35, hi, 9), arp_g)
        if beat in kicks and on(s, "kick"): put(mus, s, kick(), kick_g)
        if beat in claps and on(s, "clap"): put(mus, s, clap(), clap_g)
        if hats and on(s, "hat"): [put(mus, s+(h+(swing if h % 2 else 0))*B*hats, hat(), hat_g*(1 if h % 2 else .5)) for h in range(int(1/hats))]
def whoosh(d=.8, lo=300, hi=3000, peak=.55): x = tt(d); return bp(rng.standard_normal(len(x)), lo, hi)*np.exp(-((x/d-peak)/.2)**2)
def boom(d=1.4, f=52): x = tt(d); return (np.sin(2*np.pi*(f*x+3*(1-np.exp(-x*18))))*np.exp(-x*3.2)+.8*bp(rng.standard_normal(len(x)), 60, 900)*np.exp(-x*4.5)+.35*bp(rng.standard_normal(len(x)), 900, 5000)*np.exp(-x*12))*np.minimum(x/.003, 1)
def zap(f0=1900, f1=260, d=.2): x = tt(d); f = f1+(f0-f1)*np.exp(-x*22); ph = 2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.4*np.sign(np.sin(ph)))*np.exp(-x*15)*np.minimum(x/.002, 1)
def ding(f=880, d=.8): x = tt(d); return sum(np.sin(2*np.pi*f*r*x)*np.exp(-x*(5+3*i))/(i+1) for i, r in enumerate((1,2,3.01,4.2)))
def step(f=120, d=.16): x = tt(d); return (np.sin(2*np.pi*f*x*(1+.4*np.exp(-x*60)))*np.exp(-x*30)+.5*bp(rng.standard_normal(len(x)), 300, 2500)*np.exp(-x*50))
def stereo(mus, fx, out, w=.18): finish(mus+fx+w*np.roll(fx, 1700), mus*.97+fx*.94+w*np.roll(fx, 2600)+.25*np.roll(mus, 620), out)
