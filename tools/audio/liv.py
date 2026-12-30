"""Dyr, fløyter og liv i havnene.  python3 liv.py [id ...]"""
import sys
from dsp import *
from sfx import nz, band, hit, splash_
D = {}
def snd(f): D[f.__name__] = f; return f
def tone(d, f, e, form, r, rough=.0, breath=.05, bw=None, tilt=.6, fmax=8000, k=30):
    """Stemme: f(u) er tonehøyde, e(u) styrke, form er formanter."""
    n = N(d); u = np.arange(n) / n; w = f(u) * (1 + .010 * wander(n, 25, r)); a = np.maximum(0, e(u) * (1 + .18 * wander(n, 35, r)))
    y = additive(w, a, formants(form, bw or (120, 160, 220, 300, 400)), r, k, .85 * np.ones(n), fmax, tilt=tilt)
    if rough: y *= 1 - rough * .5 + rough * .5 * np.sign(np.sin(np.pi * np.cumsum(w) / SR))
    return fades(y / (np.abs(y).max() + 1e-9) + breath * filt(noise(n, r), bp(form[1], 1)) * a, .006, .04)
def out(name, y, wet=.22, peak=-4, size=1.6): save(name, verb(y, wet, 1.4, size=size), peak=peak)
def seq(calls, tail=.4):
    y = np.zeros(N(max(t + len(c) / SR for t, c in calls) + tail))
    for t, c in calls: put(y, c, t, 1)
    return y
@snd
def kraa1():
    r = rng_for('kraa1'); c = lambda m, d: tone(d, lambda u: m * (560 - 120 * u), lambda u: np.minimum(1, u * 14) * (1 - u) ** .4, (1150, 1650, 2700, 3900, 5200), r, .9, .25)
    out('kraa1', seq([(0, c(1, .24)), (.38, c(1.02, .22)), (.74, c(.97, .30))]))
@snd
def kraa2():
    r = rng_for('kraa2'); out('kraa2', seq([(0, tone(.42, lambda u: 430 - 110 * u, lambda u: np.minimum(1, u * 12) * (1 - u) ** .5, (980, 1500, 2500, 3600, 5000), r, 1.0, .3))]))
@snd
def sau1():
    r = rng_for('sau1'); out('sau1', tone(.95, lambda u: (330 - 70 * u) * (1 + .05 * np.sin(TAU * 9.5 * u * .95)), lambda u: np.minimum(1, u * 10) * (1 - u) ** .5 * (1 + .55 * np.sin(TAU * 9.5 * u * .95)), (620, 1500, 2500, 3400, 4500), r, .15, .10))
@snd
def sau2():
    r = rng_for('sau2'); out('sau2', tone(.7, lambda u: (440 - 60 * u) * (1 + .05 * np.sin(TAU * 11 * u * .7)), lambda u: np.minimum(1, u * 10) * (1 - u) ** .5 * (1 + .55 * np.sin(TAU * 11 * u * .7)), (720, 1750, 2700, 3700, 4700), r, .1, .10))
@snd
def bjeff():
    r = rng_for('bjeff'); b = lambda m: tone(.17, lambda u: m * (340 + 260 * np.sin(np.pi * np.minimum(1, u * 1.4)) - 120 * u), lambda u: np.minimum(1, u * 25) * (1 - u) ** 1.2, (820, 1500, 2600, 3500, 4600), r, .7, .35)
    out('bjeff', seq([(0, b(1)), (.30, b(1.06)), (.78, b(.95))]))
@snd
def knurr():
    r = rng_for('knurr'); out('knurr', tone(1.5, lambda u: 88 + 14 * u, lambda u: np.minimum(1, u * 3) * (1 - u) ** .4, (320, 900, 2000, 3000, 4000), r, .9, .12, tilt=.8), .1)
@snd
def mjau():
    r = rng_for('mjau'); out('mjau', tone(.72, lambda u: 520 + 260 * np.sin(np.pi * u ** .7) - 90 * u, lambda u: np.sin(np.pi * u ** .6) ** .8, (900, 1700, 3100, 4300, 5400), r, 0, .05), .15)
@snd
def hone_():
    r = rng_for('hone'); c = lambda m, d: tone(d, lambda u: m * (430 + 90 * u), lambda u: np.minimum(1, u * 20) * (1 - u), (800, 1500, 2700, 3600, 4600), r, .5, .15)
    out('hone', seq([(0, c(1, .08)), (.22, c(1.03, .08)), (.40, c(.98, .07)), (.62, c(1.05, .09)), (.86, c(1.3, .34))]), .12)
D['hone'] = D.pop('hone_')
@snd
def aerfugl_():
    r = rng_for('aer'); out('aerfugl', seq([(0, tone(.75, lambda u: 470 + 210 * np.sin(np.pi * u) ** 1.5, lambda u: np.sin(np.pi * u) ** .8, (560, 1100, 2400, 3300, 4300), r, 0, .03)), (.95, tone(.6, lambda u: 450 + 150 * np.sin(np.pi * u) ** 1.5, lambda u: np.sin(np.pi * u) ** .8, (560, 1100, 2400, 3300, 4300), r, 0, .03))]), .35)
D['aerfugl'] = D.pop('aerfugl_')
@snd
def sel_():
    r = rng_for('sel'); out('sel', seq([(0, tone(1.1, lambda u: 210 + 60 * np.sin(np.pi * u) - 50 * u, lambda u: np.minimum(1, u * 6) * (1 - u) ** .5, (480, 1050, 2300, 3100, 4200), r, .5, .12)), (1.35, tone(.5, lambda u: 190 - 40 * u, lambda u: np.minimum(1, u * 6) * (1 - u) ** .6, (430, 950, 2200, 3000, 4100), r, .6, .15))]), .3)
D['sel'] = D.pop('sel_')
@snd
def blaast_liten():
    r = rng_for('bl'); out('blaast_liten', nz(.55, lambda f, t: band(f, 1500 + 900 * np.exp(-t / .05), 1.3) * np.minimum(1, t / .012) * np.exp(-t / .11), r), .3, -6)
@snd
def blaast():
    r = rng_for('blaast'); y = nz(2.6, lambda f, t: (band(f, 520, 1.3) + .5 * band(f, 2600, 1.2)) * np.minimum(1, t / .05) * np.exp(-t / .55) + .25 * band(f, 260, .8) * np.exp(-((t - 1.6) / .3) ** 2), r)
    save('blaast', verb(y, .35, 2.4, size=2.2), peak=-3)
@snd
def damp():
    """D/S Magnas fløyte: tre toner, damp under."""
    r = rng_for('damp'); d = 2.8; n = N(d); u = np.arange(n) / n; e = np.minimum(1, u * d / .12) * np.minimum(1, (1 - u) * d / .35); y = np.zeros(n)
    for f, a in ((233, 1), (293, .8), (349, .7)): y += a * additive(f * (1 - .05 * np.exp(-u * d / .09)) * (1 + .003 * wander(n, 5, r)), e, lambda q, t=None: 1 / (1 + (q / 900) ** 2), r, 10, None, 5000)
    y = y / np.abs(y).max() + .18 * filt(noise(n, r), mul(hp(900, 2), lp(5000, 1))) * e; save('damp', verb(y, .45, 3.2, size=2.5, pre=.06), peak=-3)
@snd
def hammer():
    r = rng_for('hammer'); y = np.zeros(N(2.4))
    for i, t in enumerate((0, .42, .85, 1.24, 1.66)): put(y, hit([410, 930, 1710, 2600], .020, r, .3, .8, 300, 4500), t, .7 + .3 * r.random()); put(y, hit([160, 260], .03, r, .2, .3, 100, 1200), t, .6)
    out('hammer', y, .3, -6, 1.8)
@snd
def motor_forbi():
    """Enkel semidiesel på avstand, sløyfe."""
    r = rng_for('motor'); L = 6.0; y = np.zeros(N(L)); k = 24
    for i in range(k): cput(y, hit([74, 118, 205, 340], .035, r, .25, .25, 80, 1600) * (1 + .12 * r.normal()), i * L / k, 1.0 if i % 2 == 0 else .75)
    save('motor_forbi', circ_filter(y, lp(1500, 2)), loud=-24, loop=True)
@snd
def prat():
    r = rng_for('prat'); c = [(t, tone(d, lambda u, m=m: m * (1 + .12 * np.sin(np.pi * u)), lambda u: np.sin(np.pi * u) ** .5, fo, r, 0, .06, tilt=.9, fmax=2600)) for t, d, m, fo in ((0, .16, 128, (430, 900, 2300, 3000, 4000)), (.19, .22, 118, (600, 1100, 2400, 3000, 4000)), (.45, .13, 135, (350, 1700, 2400, 3000, 4000)), (.60, .30, 108, (520, 950, 2300, 3000, 4000)))]
    save('prat', verb(filt(seq(c), lp(1900, 2)), .15, .9), peak=-9)
if __name__ == '__main__': run(D, sys.argv[1:])
