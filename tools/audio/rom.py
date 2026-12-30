"""Lyder til rommene man kan gå inn i.  python3 rom.py [id ...]"""
import sys
from dsp import *
from sfx import hit, nz, band, creak_
D = {}
def snd(f): D[f.__name__] = f; return f
def sloyfe(L, ch=2): return np.zeros((ch, N(L)))
def romklang(y, wet=.3, t=1.4): return verb(y, wet, t)

@snd
def bank():         # fire bank i tre, og så ett til
    r = rng_for('bank'); y = np.zeros(N(3.6))
    for i, t in enumerate((.05, .5, .95, 1.4, 2.7)): put(y, hit([112, 188, 305, 470], .06, r, .5, .35, 150, 1800), t, 1.0 if i < 4 else .6)
    save('bank', romklang(y, .22, .7))
@snd
def bjelle():
    r = rng_for('bjelle'); y = np.zeros(N(2.2))
    for t, g in ((0, 1), (.11, .5), (.21, .3)): put(y, modal([2210, 3480, 5320, 6900], [.5, .35, .2, .1], [1, .6, .35, .2], 1.8, r), t, g)
    save('bjelle', romklang(y, .15, .6))
@snd
def drypp():
    r = rng_for('drypp'); y = np.zeros(N(1.6)); put(y, bubble(880, .03, 1.4), 0, 1); put(y, bubble(1320, .02, 1.2), .045, .5); put(y, bubble(700, .02), .11, .2); save('drypp', romklang(y, .55, 2.4))
@snd
def is_():
    r = rng_for('is'); y = np.zeros(N(2.6)); put(y, hit([340, 910, 1730, 2950], .05, r, .5, .9, 900, 7000), 0, 1)
    for k in range(14): put(y, hit([r.uniform(900, 2600), r.uniform(2800, 5000)], .02, r, .15, .6, 1500, 8000), .02+r.exponential(.18), r.uniform(.08, .35))
    t = T(1.6); put(y, np.sin(TAU*np.cumsum(260*np.exp(-t*1.6)+55)/SR)*np.exp(-t/.35), .02, .5); save('is', romklang(y, .4, 2.2))
@snd
def penn():         # noen som skriver
    r = rng_for('penn'); y = np.zeros(N(2.8)); t = .05
    while t < 2.4:
        d = r.uniform(.05, .17); put(y, fades(filt(noise(N(d), r), mul(hp(1800, 2), lp(6500, 2)))*np.sin(np.pi*np.arange(N(d))/N(d)), .004, .01), t, r.uniform(.4, 1)); t += d+r.uniform(.02, .08)+(.22 if r.random() < .15 else 0)
    save('penn', romklang(y, .12, .6), peak=-9)
@snd
def pust():         # mange som puster ut samtidig
    r = rng_for('pust'); d = 3.4; y = nz(d, lambda f, t: (band(f, 420, .8)+.5*band(f, 1100, .6))*np.sin(np.pi*np.clip(t/3.0, 0, 1))**1.5, r); save('pust', romklang(y, .35, 1.6), peak=-6)
@snd
def bell_fjern():
    r = rng_for('bell_fjern'); y = np.zeros(N(8)); put(y, bell(98, 7, r), .9, 1); save('bell_fjern', filt(verb(y, .6, 4), lp(620, 2)), peak=-5)
@snd
def ild():
    r = rng_for('ild'); L = 14; s = sloyfe(L); n = N(L)
    for _ in range(330):
        t, d = r.uniform(0, L), r.uniform(.0008, .006); q = T(d*7); c = filt(noise(len(q), r), bp(np.exp(r.uniform(np.log(700), np.log(5000))), 1.2), .01)*np.exp(-q/d); p = r.uniform(.2, .8)*np.pi/2; a = min(4, .3*r.pareto(1.7)+.08); cput(s[0], c, t, a*np.cos(p)); cput(s[1], c, t, a*np.sin(p))
    w = np.stack([circ_filter(noise(n, r), bp(190, .9)) for _ in range(2)]); save('ild', s/s.std()*.7+w/w.std()*.4, loud=-27, loop=True, roll=True)
@snd
def vann():         # drypp og sildring i stein
    r = rng_for('vann'); L = 19; s = sloyfe(L); n = N(L)
    for _ in range(26): t, p, g = r.uniform(0, L), r.uniform(.1, .9)*np.pi/2, r.uniform(.2, 1); b = bubble(r.uniform(600, 1700), r.uniform(.012, .03), 1.3); cput(s[0], b, t, g*np.cos(p)); cput(s[1], b, t, g*np.sin(p))
    w = np.stack([circ_filter(noise(n, r), mul(hp(500, 2), lp(1900, 2))) for _ in range(2)]); y = s+.018*w/w.std(); save('vann', y+.8*circ_conv(y, make_ir(3.0, 6, size=2)), loud=-27, loop=True, roll=True)
@snd
def klokkeverk():
    r = rng_for('klokkeverk'); L = 8; y = np.zeros(N(L))
    for i in range(16): cput(y, hit([1250, 2380, 3900] if i % 2 else [980, 1900, 3300], .012, r, .12, .3, 900, 6000), i*.5, 1 if i % 2 else .8); cput(y, hit([240, 410], .03, r, .2, .1, 150, 900), i*.5+.03, .35)
    save('klokkeverk', y+.3*circ_conv(y[None], make_ir(.9, 4, size=.7))[0], loud=-27, loop=True, roll=True)
@snd
def maskin():       # et skip som ikke har gått på femten år, men som kjennes i dørken
    r = rng_for('maskin'); L = 12; n = N(L); u = np.arange(n)/n; y = sum(np.sin(TAU*round(f*L)*u+i)*a for i, (f, a) in enumerate(((36, 1), (54, .5), (73, .35), (109, .15))))*(1+.45*np.sin(TAU*9*u)); w = circ_filter(noise(n, r), bp(150, 1.0)); save('maskin', y/y.std()+.3*w/w.std(), loud=-26, loop=True, roll=True)
D['is'] = D.pop('is_')
if __name__ == '__main__': run(D, sys.argv[1:])
