"""All sound effects and ambience loops.  python3 sfx.py [id ...]"""
import sys
from dsp import *
D = {}
def snd(f): D[f.__name__] = f; return f
def variants(base, k):
    def deco(f):
        for i in range(1, k + 1): D[f'{base}{i}'] = (lambda i=i: f(i))
        return f
    return deco

# ------------------------------------------------------------ building blocks
def nz(dur, S, r, nfft=512): return fades(tvshape(noise(N(dur), r), S, nfft=nfft), 0, dur * .25)
def band(f, fc, w): return np.exp(-(np.log2(np.maximum(f, 20) / fc) / w) ** 2)
def hit(freqs, d, r, dur=.5, click=.4, lo=300, hi=5000):
    """Struck object: modes + contact noise."""
    y = modal(freqs, [d * (freqs[0] / f) ** .7 for f in freqs], [1 / (i + 1) ** .8 for i in range(len(freqs))], dur, r)
    t = T(dur); return fades(y, 0, dur * .3) + click * filt(noise(len(t), r), mul(hp(lo, 2), lp(hi, 2))) * np.exp(-t / .006) * 2

def splash_(r, dur=1.4, size=1.0):
    n = N(dur); y = np.zeros(n)
    y += nz(dur, lambda f, t: band(f, 900 / size + 2600 * np.exp(-t / .10), 1.5) * (1 - np.exp(-t / .004)) * np.exp(-t / (.13 * size)), r)
    y += .5 * nz(dur, lambda f, t: band(f, 3500, 1.0) * np.clip(t / .08, 0, 1) * np.exp(-t / (.32 * size)), r)  # falling spray
    tt = np.arange(n) / SR
    y += 1.2 * np.sin(TAU * np.cumsum(70 / size + 130 * np.exp(-tt / .05)) / SR) * np.exp(-tt / (.09 * size)) * np.minimum(1, tt / .004)
    for _ in range(int(70 * size)):
        t = .03 + r.exponential(.22 * size); f = np.exp(r.uniform(np.log(350), np.log(2600))) / size ** .5
        put(y, bubble(f, r.uniform(.008, .03)), t, r.uniform(.04, .28) * np.exp(-t / .5))
    return y

def creak_(r, dur, r0, r1, modes, rough=.25):
    """Stick-slip: irregular pulse train exciting wooden plate modes."""
    n = N(dur); x = np.zeros(n); t = .03
    w = wander(n, 3, r); 
    while t < dur - .12:
        u = t / dur; rate = (r0 + (r1 - r0) * u) * 2 ** (.45 * w[int(t * SR)])
        x[int(t * SR)] = (np.sin(np.pi * u) ** .6) * r.uniform(.5, 1)
        t += (1 + r.normal(0, rough * .4)) / rate if r.random() > .03 else .05
    ir = modal(modes, [.03 * (modes[0] / m) ** .4 for m in modes], [1 / (1 + .35 * i) for i in range(len(modes))], .25, r)
    y = signal.fftconvolve(x, ir)[:n]
    y += .12 * filt(noise(n, r), mul(hp(600, 2), lp(3500, 2))) * gaussian_filter1d(np.abs(y), 80)
    return fades(filt(y, mul(hp(110, 2), lp(5200, 2))), .003, .05)

def voice_seq(contours, amp, body, r, **kw): return additive(contours, amp, body, r, **kw)

# ------------------------------------------------------------ UI
@snd
def ui_click():
    r = rng_for('ui_click'); y = hit([820, 1370, 2210, 3300], .018, r, .16, .25, 900, 5000)
    put(y, hit([410, 760], .02, r, .1, .05), 0, .7); save('ui_click', fades(y, .0005, .05), peak=-3)
@snd
def ui_open():
    r = rng_for('ui_open'); y = np.zeros(N(.75))
    put(y, nz(.4, lambda f, t: band(f, 700 + 3000 * t / .4, .9) * np.sin(np.pi * np.clip(t / .32, 0, 1)) ** 2, r), 0, .5)
    put(y, pluck(hz(midi('D4')), .7, r, .35, 1.0, body=HARP), .05, .5); put(y, pluck(hz(midi('A4')), .6, r, .35, .9, body=HARP), .13, .45)
    save('ui_open', verb(y, .25, .8))
@snd
def ui_back():
    r = rng_for('ui_back'); y = np.zeros(N(.6))
    put(y, nz(.35, lambda f, t: band(f, 3000 - 2300 * t / .35, .9) * np.sin(np.pi * np.clip(t / .28, 0, 1)) ** 2, r), 0, .4)
    put(y, pluck(hz(midi('A3')), .5, r, .3, .7, body=HARP), .03, .55); put(y, pluck(hz(midi('D3')), .5, r, .3, .7, body=HARP), .11, .5)
    save('ui_back', verb(y, .25, .7))
@snd
def coin():
    r = rng_for('coin'); y = np.zeros(N(.9))
    for t, g, m in ((0, 1, 1), (.075, .6, 1.09), (.135, .75, .94), (.24, .3, 1.02), (.30, .2, 1.03), (.345, .12, 1.03)):
        F = [2350 * m, 3920 * m, 5480 * m, 7810 * m, 9650 * m]
        put(y, modal(F, [.10, .13, .08, .05, .03], [.6, 1, .6, .35, .15], .5, r) * np.minimum(1, T(.5) / .0008), t, g)
        put(y, hit([600 * m, 1400 * m], .01, r, .06, .3), t, g * .5)
    save('coin', verb(filt(y, lp(9000, 2)), .15, .5))
@snd
def page():
    r = rng_for('page'); n = N(.65); g = np.zeros(n)
    for t in np.sort(r.beta(2, 2.2, 110)) * .52: put(g, np.exp(-T(.03) / r.uniform(.002, .008)), t, r.uniform(.2, 1) ** 2)
    env = curve([(0, 0), (.12, .5), (.3, 1), (.42, .55), (.5, .9), (.56, .1), (.65, 0)], n, .008)
    e = at(gaussian_filter1d(g, 25) * env + .25 * env)
    y = nz(.65, lambda f, t: e(t) * (band(f, 1500 + 2500 * t / .6, 1.1) + .3 * band(f, 5500, .7) + .5 * band(f, 700, .6)), r, 256)
    put(y, hit([190, 330], .02, r, .1, .1), .5, .35); save('page', fades(y, .005, .05))

# ------------------------------------------------------------ fishing
@snd
def cast():
    r = rng_for('cast'); y = np.zeros(N(2.1))
    c = lambda t: 350 + 1500 * np.exp(-((t - .24) / .09) ** 2)
    put(y, nz(.6, lambda f, t: (band(f, c(t), .55) + .35 * band(f, 2.7 * c(t), .5)) * np.exp(-((t - .24) / .085) ** 2), r), 0, 1.6)
    # line paying off the spool
    n = N(.95); t = np.arange(n) / SR; rate = 95 - 50 * t; tick = np.diff(np.floor(np.cumsum(rate) / SR), prepend=0)
    line = signal.fftconvolve(tick, modal([2100, 3300, 4700], [.004, .003, .002], [1, .7, .4], .03, r))[:n] * curve([(0, 0), (.08, 1), (.8, .35), (.95, 0)], n)
    put(y, line, .27, .10)
    put(y, nz(.95, lambda f, t: band(f, 3200 - 1200 * t, .5) * np.clip(t / .06, 0, 1) * np.exp(-t / .4), r), .27, .16)
    pl = np.zeros(N(.8)); put(pl, bubble(310, .05, 1.8), 0, 1); put(pl, bubble(520, .035, 1.4), .06, .6); put(pl, bubble(800, .02, 1), .13, .3)
    put(pl, splash_(r, .8, .5), 0, .28); put(y, pl, 1.22, .75)
    save('cast', verb(y, .12, .8), drive=3)
@snd
def reel_loop():
    r = rng_for('reel_loop'); L = 1.2; n = N(L); x = np.zeros(n); K = 24           # 20 clicks/s, 4 crank turns
    y = np.zeros(n)
    for i in range(K):
        a = .75 + .25 * np.sin(TAU * i / 6); m = 1 + .015 * np.sin(TAU * i / 6)
        cput(y, hit([1250 * m, 2380 * m, 3710 * m, 5200 * m], .012, r, .07, .3, 1200, 6000), i * L / K + .0015 * r.normal(), a)
        cput(y, hit([560, 980], .012, r, .05, .1), (i + .45) * L / K, .3 * a)
    ph = np.arange(n) / n
    whir = tvshape(noise(n, r), lambda f, t: (band(f, 900, .5) + .5 * band(f, 2600, .4)) * (.8 + .2 * np.sin(TAU * 4 * t / L)), True)
    gear = sum(np.sin(TAU * round(h * 140 * L) * ph + h) / h ** 1.3 for h in range(1, 9))
    save('reel_loop', circ_filter(y + .22 * whir + .05 * gear, mul(hp(120, 2), lp(7500, 2))), peak=-6, loop=True)
@snd
def line_snap():
    r = rng_for('line_snap'); y = np.zeros(N(1.3))
    n = N(.45); t = np.arange(n) / SR                              # tension squeal then snap
    put(y, additive(620 + 520 * (t / .45) ** 2 + 8 * wander(n, 25, r), .22 * (t / .45) ** 1.5 * np.clip((.45 - t) / .004, 0, 1), bp(1500, .8), r, 10), 0, 1)
    put(y, hit([1900, 3100, 4700], .008, r, .1, 2.2, 700, 9000), .45, .8)
    p = pluck(330, .6, r, .8, .35, .07); k = np.arange(len(p)) / SR                    # recoil twang with falling pitch
    put(y, np.interp(np.cumsum(1 - .45 * np.clip(k / .5, 0, 1)), np.arange(len(p)), p), .455, .6)
    put(y, nz(.35, lambda f, t: band(f, 3800 * np.exp(-t / .12) + 500, .5) * np.exp(-t / .07), r), .46, 1.0)
    save('line_snap', verb(y, .15, .7), drive=9)

def _catch(name, wrong):
    r = rng_for('catch'); y = np.zeros(N(2.9)); put(y, splash_(r, 1.4, 1.15), 0, .55)
    nt = [('D4', .28), ('A4', .42), ('D5', .56), ('F#5', .74)] if not wrong else [('D4-20', .28), ('Ab4+25', .44), ('C#5-35', .62), ('D5+45', .86)]
    for i, (m, t) in enumerate(nt):
        f = hz(midi(m)); p = pluck(f, 2.0, r, .45, 1.9, body=LANGELEIK)
        if wrong:                                                                  # sagging pitch
            k = np.arange(len(p)) / SR; p = np.interp(np.cumsum(1 - .045 * np.clip(k / 1.5, 0, 1) + .004 * np.sin(TAU * 4.5 * k)), np.arange(len(p)), p)
        put(y, p, t, .42); put(y, bell(f, 2.0, r, 1.6 if not wrong else 2.4, .05, bright=.72, warble=1 if not wrong else 7), t, .16 if not wrong else .22)
    if wrong:
        n = N(2.6); t = np.arange(n) / SR
        g = additive(52 + 3 * wander(n, 3, r), np.clip(t / .9, 0, 1) * np.clip((2.6 - t) / .9, 0, 1), CELLO, r, 40, .5 * np.ones(n)); put(y, g / np.abs(g).max(), .25, .30)
        put(y, nz(2.4, lambda f, t: formants(VOW['oe'])(f * (1 + .1 * t)) * np.sin(np.pi * t / 2.4) ** 2, r), .4, .10)
        save(name, verb(y, .35, 2.2))
    else: save(name, verb(y, .22, 1.4))
D['catch'] = lambda: _catch('catch', False); D['catch_wrong'] = lambda: _catch('catch_wrong', True)
@snd
def splash(): save('splash', verb(splash_(rng_for('splash'), 1.7, 1.4), .12, .9), drive=6)
@snd
def anchor():
    r = rng_for('anchor'); y = np.zeros(N(3.2)); t = 0.0                          # chain rattle, splash, thud
    while t < 1.55:
        F = np.array([930, 1480, 2360, 3270, 4650]) * r.uniform(.88, 1.14)
        put(y, hit(list(F), .035, r, .2, .5, 700, 6000), t, r.uniform(.15, .42)); put(y, hit([170, 310, 520], .03, r, .15, .1), t, r.uniform(.1, .3))
        t += r.uniform(.035, .075) * (1 + .5 * (t < .2))
    put(y, splash_(r, 1.6, 1.8), .95, .8); put(y, hit([58, 97, 141], .16, r, .7, .1, 60, 500), 2.35, .5)
    save('anchor', verb(y, .15, 1.0), drive=5)

@snd
def winch():
    r = rng_for('winch'); L = 1.6; n = N(L); y = np.zeros(n)                      # slow pawl on iron, wet rope
    for i in range(8):
        cput(y, hit([310, 545, 910, 1480], .03, r, .16, .35, 300, 3200), i * L / 8 + .003 * r.normal(), .8 + .2 * (i % 2))
        cput(y, hit([95, 160], .04, r, .15, .1), (i + .5) * L / 8, .5)
    cput(y, creak_(r, 1.0, 34, 52, [230, 410, 690, 1100]), .2, .35)
    wet = tvshape(noise(n, r), lambda f, t: band(f, 700, .8) * (.6 + .4 * np.sin(TAU * 5 * t / L)), True)
    save('winch', circ_filter(y + .14 * wet, mul(hp(70, 2), lp(5200, 2))), peak=-6, loop=True)
@snd
def clank():
    r = rng_for('clank'); y = np.zeros(N(1.6)); put(y, hit([187, 402, 655, 1130, 1790], .22, r, 1.2, .6, 200, 3000), 0, 1); put(y, hit([240, 530, 890], .10, r, .6, .4, 200, 2500), .11, .45)
    for i in range(6): put(y, bubble(r.uniform(280, 700), .04, 1.4), .15 + .1 * i + .03 * r.random(), .25)
    save('clank', verb(filt(y, lp(2600, 2)), .45, 2.0, size=2), drive=4)
@snd
def wire():
    r = rng_for('wire'); y = np.zeros(N(2.4)); n = N(2.2); t = np.arange(n) / SR  # taut wire: rising groan and hum
    g = additive(58 * (1 + .35 * np.clip(t / 1.8, 0, 1)) + .8 * wander(n, 5, r), np.sin(np.pi * np.clip(t / 2.2, 0, 1)) ** .7, CELLO, r, 40, .5 * np.ones(n)); put(y, g / np.abs(g).max(), 0, .6)
    put(y, creak_(r, 2.0, 30, 110, [190, 350, 620, 1050, 1700]), .1, .8); save('wire', verb(y, .25, 1.4), drive=4)

# ------------------------------------------------------------ boat, village
@snd
def bump():
    r = rng_for('bump'); y = np.zeros(N(1.5))
    put(y, hit([72, 118, 176, 263, 391, 540], .11, r, 1.0, .9, 80, 1800), 0, 1); put(y, hit([95, 214, 330, 710], .05, r, .5, .5), .085, .4)
    put(y, nz(.7, lambda f, t: (band(f, 480, .8) + .5 * band(f, 1500, .6)) * np.clip(t / .05, 0, 1) * np.exp(-t / .16), r), .06, .8)
    put(y, creak_(r, .8, 70, 35, [310, 520, 870, 1400]), .3, .22); save('bump', verb(y, .15, .9), drive=10)
@variants('creak', 3)
def creak(i):
    r = rng_for(f'creak{i}'); a = [(1.7, 45, 95, [260, 430, 690, 1130, 1820]), (2.3, 38, 24, [205, 365, 610, 980, 1500]), (1.2, 120, 190, [340, 590, 940, 1500, 2300])][i - 1]
    y = creak_(r, *a)
    put(y, creak_(r, a[0] * .5, a[2], a[1], [m * 1.13 for m in a[3]]), a[0] * .45, .5); save(f'creak{i}', verb(y, .2, 1.0))
@snd
def foghorn():
    r = rng_for('foghorn'); n = N(4.2); t = np.arange(n) / SR; y = np.zeros(n)
    e = curve([(0, 0), (.25, .8), (.5, 1), (3.3, .95), (3.55, .5), (3.95, 0), (4.2, 0)], n, .03); fall = curve([(0, .94), (.3, 1), (3.3, 1), (4.0, .84)], n, .03)
    for f, g in ((92.5, 1), (93.1, .8), (138.9, .5), (185.4, .22)):
        y += g * additive(f * fall * (1 + .002 * wander(n, 6, r)), e, fgain([(60, 0), (200, 0), (420, -3), (900, -12), (2000, -26), (5000, -50)]), r, 30, .6 + .4 * e)
    y += .02 * filt(noise(n, r), lp(900, 2)) * e * y.std() / .1
    save('foghorn', verb(y / np.abs(y).max(), .55, 3.6, extra=3.2, size=2.2, pre=.09))
@snd
def bell_():
    r = rng_for('bell'); y = bell(hz(midi('E3')), 6.5, r, 6.5, .35, bright=.95)
    put(y, bell(hz(midi('E3')), 4.4, r, 5, .15, bright=.85), 2.1, .45); save('bell', verb(filt(y, lp(6500, 1)), .3, 3.0, extra=1.0, size=2))
D['bell'] = D.pop('bell_')
@variants('gull', 3)
def gull(i):
    r = rng_for(f'gull{i}'); calls = [[(0, .55, 1), (.75, .4, .97)], [(0, .22, 1.05), (.27, .2, 1.1), (.52, .2, 1.12), (.77, .22, 1.08), (1.05, .42, .98)], [(0, .95, .88)]][i - 1]
    y = np.zeros(N(calls[-1][0] + calls[-1][1] + .1))
    for t0, d, m in calls:
        n = N(d); u = np.arange(n) / n; f = m * (760 + 560 * np.sin(np.pi * np.clip(u * 1.15, 0, 1) ** .55) - 130 * u) * (1 + .012 * wander(n, 30, r))
        e = np.minimum(1, u * d / .03) * (1 - u) ** .5 * (1 + .25 * wander(n, 40, r)); e = np.maximum(e, 0)
        c = additive(f, e, formants((1250, 2500, 3900, 5400, 7000), (500, 600, 700, 900, 900), (0, 1, -6, -14, -24)), r, 14, .85 * np.ones(n), 9000, tilt=.5)
        c *= 1 + .35 * np.sin(np.pi * np.cumsum(f) / SR * 1.0) * np.clip((u - .4) / .15, 0, 1)       # subharmonic rasp
        put(y, fades(c + .05 * filt(noise(n, r), bp(2600, 1)) * e, .008, .05), t0)
    save(f'gull{i}', verb(filt(y, lp(6500, 2)), .4, 1.8, size=2, pre=.05))
@variants('step_wood', 3)
def step_wood(i):
    r = rng_for(f'step_wood{i}'); m = [1, 1.09, .93][i - 1]; y = np.zeros(N(.42))
    put(y, hit([118 * m, 203 * m, 347 * m, 560 * m, 890 * m], .035, r, .3, .35, 200, 2500), 0, 1); put(y, hit([150 * m, 420 * m, 760 * m], .02, r, .2, .4, 400, 3500), .065 + .01 * i, .45)
    if i == 2: put(y, creak_(r, .3, 90, 60, [420, 770, 1200]), .08, .10)
    save(f'step_wood{i}', fades(y, .001, .08), peak=-3)
@variants('step_grass', 3)
def step_grass(i):
    r = rng_for(f'step_grass{i}'); n = N(.42); g = np.zeros(n)
    for t in np.append(r.gamma(2, .025, 45), .16 + r.gamma(2, .03, 30)): put(g, np.exp(-T(.03) / r.uniform(.002, .01)), t, r.uniform(.1, 1))
    e = at(gaussian_filter1d(g, 40)); y = nz(.42, lambda f, t: e(t) * (band(f, 2300, 1.1) + .35 * band(f, 6000, .7)) * np.exp(-t / .2), r, 256)
    put(y, hit([85, 140], .025, r, .2, .5, 60, 500), .01, y.std() * 6); save(f'step_grass{i}', fades(y, .003, .1))
@variants('step_stone', 3)
def step_stone(i):
    r = rng_for(f'step_stone{i}'); m = [1, .92, 1.1][i - 1]; y = np.zeros(N(.36))
    put(y, hit([640 * m, 1130 * m, 1910 * m, 2870 * m], .010, r, .2, 1.1, 500, 5000), 0, .7); put(y, hit([130 * m, 220 * m], .02, r, .2, .2, 100, 900), 0, .8)
    put(y, hit([900 * m, 1600 * m, 2500 * m], .007, r, .1, 1.0, 900, 6000), .055 + .008 * i, .35)
    for _ in range(14): put(y, hit([r.uniform(1800, 5000)], .004, r, .03, .5, 1500, 7000), .05 + r.gamma(2, .03), r.uniform(.02, .10))
    save(f'step_stone{i}', verb(y, .12, .5), drive=8)
@snd
def door():
    r = rng_for('door'); y = np.zeros(N(2.3)); put(y, hit([680, 1240, 2300, 3400], .02, r, .2, .6), 0, .4); put(y, hit([420, 910, 1750], .02, r, .2, .5), .11, .45)
    c = creak_(r, 1.25, 38, 105, [330, 540, 860, 1420, 2100]); put(y, c / np.abs(c).max(), .25, .42)
    put(y, hit([78, 131, 224, 372, 610], .07, r, .6, .8, 90, 2500), 1.6, 1.0); put(y, hit([720, 1310, 2500], .02, r, .2, .5), 1.66, .3); save('door', verb(y, .18, .9), drive=9)
@snd
def repair():
    r = rng_for('repair'); y = np.zeros(N(2.4))
    for t, g, p in ((.02, .8, 1), (.42, .95, 1.03), (.80, 1, 1.07), (1.32, .55, 1.12), (1.52, .85, 1.14)):
        put(y, hit([165 * p, 290 * p, 505 * p, 840 * p], .04, r, .4, .8, 200, 3500), t, g * .8)
        put(y, hit([2050 * p, 3420 * p, 5150 * p, 6900 * p], .05, r, .35, .5, 1500, 7000), t, g * .28)
    save('repair', verb(y, .16, .8), drive=6)

# ------------------------------------------------------------ motifs
@snd
def quest():
    r = rng_for('quest'); y = np.zeros(N(4.6))
    for i, (m, t, g) in enumerate((('A3', .0, .8), ('E4', .34, .8), ('F4', .68, .9), ('D4', 1.25, .7), ('B4', 1.6, .55))):
        f = hz(midi(m)); put(y, pluck(f, 3, r, .4, 2.6, body=HARP), t + .008 * r.normal() + .02, .5 * g); put(y, bell(f * 2, 2.8, r, 2.6, .03, bright=.7), t + .02, .13 * g)
    t0, v = bowed([(0, 1.3, midi('D3'), .7), (1.3, 2.0, midi('E3'), 1)], r, CELLO, attack=.5, release=.8, bright=.6, tail=1); put(y, v / np.abs(v).max(), .1, .28)
    save('quest', verb(y, .4, 2.4))
@snd
def quest_done():
    r = rng_for('quest_done'); y = np.zeros(N(4.4))
    for m, t, g in (('D3', 0, .8), ('A3', .16, .7), ('F4', .32, .8), ('G4', .62, .8), ('A4', .92, .9), ('D5', 1.36, 1), ('F#4', 1.38, .6), ('A3', 1.36, .7), ('D3', 1.36, .8)):
        f = hz(midi(m)); put(y, pluck(f, 3, r, .5, 2.4, body=HARP), t + .015 + .005 * r.normal(), .45 * g); put(y, bell(f * 2, 2.4, r, 2.0, .02, bright=.65), t + .015, .08 * g)
    for m in ('D3', 'A3', 'F#4'): put(y, reed(hz(midi(m)), 1.7, r, .8, attack=.35, release=1.0), 1.3, .10)
    save('quest_done', verb(y, .32, 2.0))

# ------------------------------------------------------------ dread
@variants('whisper', 4)
def whisper(i):
    r = rng_for(f'whisper{i}'); dur = [2.4, 3.0, 1.9, 3.4][i - 1]; n = N(dur); vs = list('aouei') + ['oe', 'y', 's']
    def one(rr, shift):
        t, KF, AM, FR = 0.06, [], [(0, 0)], [(0, 0)]
        while t < dur - .4:
            d = rr.uniform(.11, .26); v = np.array(VOW[vs[rr.integers(8)]]) * shift
            if rr.random() < .55:                                     # sibilant / fricative onset
                s = rr.uniform(.05, .13); FR += [(t, 0), (t + s * .5, rr.uniform(.5, 1)), (t + s, 0)]; t += s * .7
            KF += [(t, v), (t + d, v * rr.uniform(.93, 1.05, 5))]; AM += [(t, .1), (t + d * .35, rr.uniform(.55, 1)), (t + d, .12)]; t += d
            if rr.random() < .22: AM += [(t + .02, 0), (t + .14, 0)]; t += rr.uniform(.14, .28)
        AM += [(t + .15, 0), (dur + 1, 0)]; FR += [(dur + 1, 0)]
        kt = np.array([k for k, _ in KF]); kv = np.array([v for _, v in KF]); am = at(curve(AM, n, .012)); fr = at(curve(FR, n, .006)); sib = rr.uniform(3800, 5600)
        def S(f, t):
            tt = t.ravel(); g = 0
            for j, (b, a) in enumerate(zip((110, 130, 180, 260, 350), (.7, 1, .7, .45, .25))):
                g = g + a / np.sqrt(1 + ((f - np.interp(tt, kt, kv[:, j])[None]) / b) ** 2)
            return g * am(t) * (f > 150) + .55 * fr(t) * band(f, sib, .45)
        return nz(dur, S, rr)
    y = one(r, 1.0); z = one(r, .82 if i % 2 else 1.18); y = y + .45 * np.roll(z, N(.05))
    b = N(.05); y = y + .2 * filt(y[::-1], lp(3000))                       # faint reversed ghost
    save(f'whisper{i}', verb(filt(y, lp(8000, 2)), .22, 1.8, size=1.5))
@snd
def growl():
    r = rng_for('growl'); dur = 2.8; n = N(dur); t = np.arange(n) / SR
    f = curve([(0, 48), (.5, 66), (1.5, 58), (2.8, 36)], n, .1) * (1 + .05 * wander(n, 14, r)); e = curve([(0, 0), (.35, .7), (1.0, 1), (1.9, .8), (2.7, 0), (2.8, 0)], n, .05)
    ph = np.cumsum(f) / SR; e2 = e * (1 + .5 * np.sin(np.pi * ph)) * (1 + .25 * wander(n, 25, r)).clip(.1)
    y = 0
    for k in (1, 1.007, .749): y = y + additive(f * k, e2, formants((190, 480, 1050, 2100, 3000), (90, 130, 220, 400, 500), (0, -4, -10, -22, -30)), r, 60, .9 * np.ones(n), 5000, tilt=.7)
    nzs = filt(noise(n, r), formants((230, 620, 1300, 2300, 3300), (150, 220, 350, 500, 600), (0, -3, -8, -16, -24))); y = y / y.std() + .35 * nzs / nzs.std() * e2 * (.4 + .6 * (ph % 1))
    save('growl', verb(np.tanh(.5 * y), .25, 1.8, size=1.6))
@snd
def leviathan():
    r = rng_for('leviathan'); dur = 5.6; n = N(dur); y = np.zeros(n); t = np.arange(n) / SR
    e = curve([(0, 0), (.8, .7), (1.8, 1), (3.6, .9), (5.3, 0), (5.6, 0)], n, .12); form = curve([(0, .75), (1.4, 1.25), (2.6, .9), (4, 1.35), (5.6, .7)], n, .2)
    f = curve([(0, 41), (1.2, 55), (2.4, 73), (3.4, 62), (5.6, 33)], n, .22) * (1 + .012 * wander(n, 6, r))
    for k, g in ((1, 1), (1.011, .7), (1.498, .5), (2.02, .35)):               # body: many detuned throats
        a = additive(f * k, e, lambda q: 1.0, r, 48, .93 * np.ones(n), 3500, tilt=.55); y += g * a
    fm = at(form); y = tvshape(y, lambda q, tt: formants((170, 430, 980, 1900, 2800), (80, 110, 170, 300, 400), (0, -3, -9, -20, -30))(q / fm(tt)), nfft=2048)
    y /= np.abs(y).max()
    w = curve([(0, 240), (.9, 260), (1.7, 520), (2.3, 410), (3.0, 640), (4.4, 210), (5.6, 170)], n, .12) * (1 + .006 * np.sin(TAU * 6 * t))   # singing whale overtone
    we = curve([(0, 0), (.9, 0), (1.6, .8), (2.5, .5), (3.1, 1), (4.6, .2), (5.2, 0), (5.6, 0)], n, .1)
    v = additive(w, we, fgain([(100, -4), (500, 0), (1200, -8), (3000, -28), (6000, -50)]), r, 8, tilt=1.2) + .6 * additive(w * 1.02 + 5, we, fgain([(100, -4), (500, 0), (1200, -10), (3000, -30)]), r, 5)
    y += .42 * v / np.abs(v).max() + .35 * np.sin(TAU * np.cumsum(f * .5 + 8) / SR) * e
    y += .10 * filt(noise(n, r), lp(260, 2)) * e / .1 * .3
    o = verb(np.tanh(1.4 * y), .5, 4.5, extra=1.4, size=3, pre=.07, low=1.3); save('leviathan', fades(o, .02, .9))
@snd
def sting():
    r = rng_for('sting'); y = np.zeros(N(2.6)); n = N(1.7); t = np.arange(n) / SR
    for m in ('C#4', 'D4', 'G4', 'Ab4', 'D5', 'Eb5', 'A5'):
        f = hz(midi(m)) * 2 ** ((curve([(0, -1.2), (.07, 0), (1.7, .35)], n, .01) + .06 * wander(n, 8, r)) / 12)
        e = np.minimum(1, t / .012) * (.35 + .65 * np.exp(-t / .22)) * np.clip((1.7 - t) / .9, 0, 1) * (1 + .35 * np.sin(TAU * 13 * t + r.uniform(0, 6)))
        put(y, additive(f, e, VIOLIN, r, 26, .85 * np.ones(n), 7500), .03, .8)
    y /= np.abs(y).max(); put(y, drum(46, r, 1.6, .55, 1.2, .5), .03, .8); put(y, drum(71, r, 1.0, .3, 1.0, .5), .03, .35)
    save('sting', verb(filt(y, fgain([(30, 0), (1500, 0), (3000, -5), (6000, -12), (12000, -24)])), .35, 2.2, size=2), peak=-4)
@snd
def heartbeat():
    r = rng_for('heartbeat'); y = np.zeros(N(2 * .96))
    for b in range(2):
        for dt, g, f in ((.03, 1, 47), (.31, .7, 56)):
            t = T(.35); h = np.sin(TAU * np.cumsum(f * (1 + .9 * np.exp(-t / .025))) / SR) * np.exp(-t / .07) * np.minimum(1, t / .006)
            h = np.tanh(1.8 * h) + .10 * filt(noise(len(t), r), lp(240, 2)) * np.exp(-t / .04) + .25 * np.sin(TAU * 118 * t) * np.exp(-t / .035); cput(y, fades(h, .003, .05), b * .96 + dt, g * r.uniform(.96, 1.04))
    save('heartbeat', circ_filter(y, mul(hp(28, 2), lp(900, 1))), loop=True)

# ------------------------------------------------------------ ambience loops (circular)
def st(f): return np.stack([f(0), f(1)])
def cn(L, S, r, nfft=1024): return tvshape(noise(N(L), r), S, True, nfft)
def per(L, r, rate): w = wander(N(L), rate, r, True); return at(w)
def cbubbles(L, r, count, f0, f1, gmax, ampcurve=None):
    y = np.zeros((2, N(L)))
    for _ in range(count):
        t = r.uniform(0, L); a = r.uniform(.05, 1) ** 2 * gmax * (ampcurve(t) if ampcurve else 1); p = r.uniform(.1, .9) * np.pi / 2
        b = bubble(np.exp(r.uniform(np.log(f0), np.log(f1))), r.uniform(.008, .04), r.uniform(.2, 1.4)); cput(y[0], b, t, a * np.cos(p)); cput(y[1], b, t, a * np.sin(p))
    return y
def swells(L, r, count, rise, fall):
    """Periodic sum of asymmetric wave envelopes; returns sample-rate curve."""
    n = N(L); y = np.zeros(n)
    for i in range(count):
        a, d = rise * r.uniform(.7, 1.3), fall * r.uniform(.7, 1.4); t = T(a + 5 * d)
        cput(y, np.where(t < a, np.sin(np.pi / 2 * t / a) ** 2, np.exp(-(t - a) / d)) * np.clip((t[-1] - t) / d, 0, 1), (i + r.uniform(-.25, .25)) * L / count + L, r.uniform(.55, 1))
    return y
@snd
def sea_calm():
    r = rng_for('sea_calm'); L = 32
    a = swells(L, r, 5, 2.4, 2.0); out = []
    for c in range(2):
        A = at(np.roll(a, N(.25 * c))); B = at(swells(L, r, 7, 1.0, 1.1)); w = per(L, r, .3)
        out.append(cn(L, lambda f, t: band(f, 260 + 260 * A(t), 1.5) * (.35 + .8 * A(t)) + .16 * band(f, 2600, 1.2) * A(t) ** 2 + .22 * band(f, 850, .8) * B(t) * (1 + .2 * w(t)), r))
    y = np.stack(out); y /= y.std(); lap = swells(L, r, 14, .15, .35); y += 1.0 * cbubbles(L, r, 420, 260, 1300, 1.0, lambda t: lap[int(t * SR) % len(lap)])
    save('sea_calm', circ_filter(y, hp(45)), loud=-26, roll=True)
@snd
def sea_rough():
    r = rng_for('sea_rough'); L = 36; a = swells(L, r, 7, 1.6, 1.5); out = []
    for c in range(2):
        A = at(np.roll(a, N(.18 * c))); B = at(np.roll(a, N(.5 + .1 * c)) ** 1.5); C = at(swells(L, r, 11, .25, .8)); w = per(L, r, .5)
        out.append(cn(L, lambda f, t: band(f, 130 + 200 * A(t), 1.3) * (.5 + 1.2 * A(t)) + .42 * band(f, 700 + 500 * A(t), 1.1) * (.2 + A(t)) + .20 * band(f, 3200, 1.3) * B(t) + .35 * band(f, 1100, .9) * C(t) + .07 * band(f, 520 * 2 ** (.3 * w(t)), .15), r))
    y = np.stack(out); y /= y.std(); y += cbubbles(L, r, 700, 180, 1100, 1.1, lambda t: a[int(t * SR) % len(a)])
    for _ in range(5): cput(y[0], (d := filt(drum(44, r, 1.2, .3, .5, .5), lp(300))), (q := r.uniform(0, L)), .9); cput(y[1], d, q, .9)      # hull slams
    save('sea_rough', circ_filter(y, hp(35)), loud=-21, roll=True)
def _wind(L, r, base, whistle, spread=.5):
    g = wander(N(L), .22, r, True); out = []
    for c in range(2):
        G = at(np.clip(.5 + .28 * np.roll(g, N(.3 * c)), .05, 1.4)); w1, w2, w3 = per(L, r, .4), per(L, r, .35), per(L, r, 1.5)
        out.append(cn(L, lambda f, t: band(f, base * (.7 + .9 * G(t)), 1.2) * (.25 + G(t) ** 1.5) + whistle * G(t) ** 2.5 * (band(f, 610 * 2 ** (.35 * (G(t) - .5) + .06 * w1(t)), .045) + .6 * band(f, 930 * 2 ** (.4 * (G(t) - .5) + .07 * w2(t)), .04)) + .10 * band(f, 2600, .9) * G(t) ** 2 * (1 + .3 * w3(t)), r, 2048))
    return np.stack(out)
@variants('thunder', 3)
def thunder(i):
    r = rng_for(f'thunder{i}'); L = [6.5, 8.0, 9.5][i - 1]; n = N(L); t = np.arange(n) / SR
    env = np.zeros(n)                                  # flere drønn etter hverandre, svakere og mørkere
    for k in range(9): a = r.uniform(0, L * .55) if k else .0; env += np.exp(-r.uniform(.0, .25) * k) * np.clip((t - a) / r.uniform(.02, .16), 0, 1) * np.exp(-np.clip(t - a, 0, None) / r.uniform(.35, 1.2)) * (t >= a)
    y = np.stack([filt(noise(n, r), lambda f: lp(110, 1.2)(f) * hp(28, 2)(f)) * env * (1 + .5 * wander(n, 7, r)) for _ in range(2)]); y /= np.abs(y).max()
    mid = np.stack([filt(noise(n, r), bp(420, .7)) for _ in range(2)]) * env ** 1.6 * np.exp(-t / 1.6); y += [.5, .22, .10][i - 1] * mid / np.abs(mid).max()
    if i == 1: cr = filt(noise(n, r), bp(1900, .5)) * sum(np.exp(-np.clip(t - a, 0, None) / .035) * (t >= a) * r.uniform(.4, 1) for a in (0, .05, .11, .21, .28)); y += .45 * cr / np.abs(cr).max()
    save(f'thunder{i}', fades(np.stack([verb(c, .3, 3.2)[..., :n] if verb(c, .3, 3.2).ndim == 1 else verb(c, .3, 3.2)[j, :n] for j, c in enumerate(y)]), .001, 1.5), drive=5)
@snd
def wind(): save('wind', circ_filter(_wind(34, rng_for('wind'), 230, 1.1), hp(45)), loud=-24, roll=True)
@snd
def night():
    r = rng_for('night'); L = 40; n = N(L); ph = np.arange(n) / n; y = np.zeros((2, n))
    for f, g in ((36.7, 1), (55.1, .8), (58.3, .45), (77.8, .35), (110.4, .22), (116.6, .16), (164.8, .07)):   # dread drone, D/A/Bb beating; integer cycles
        for c in range(2):
            for q in range(2):
                k = round((f + r.uniform(-.25, .25)) * L); a = 1 + .45 * wander(n, .15, r, True)
                y[c] += g * a * (np.sin(TAU * k * ph + r.uniform(0, 6)) + .3 * np.sin(TAU * 2 * k * ph + r.uniform(0, 6)) + .14 * np.sin(TAU * 3 * k * ph))
    y /= y.std(); y += .9 * (lambda w: w / w.std())(_wind(L, r, 210, .5)) * .35
    ir = make_ir(5, 9, size=3, pre=.06); s = np.zeros((2, n))
    for i in range(6):
        c = creak_(r, r.uniform(1, 2.2), r.uniform(25, 60), r.uniform(25, 80), [m * r.uniform(.8, 1.1) for m in (230, 400, 660, 1050)]); c /= np.abs(c).max(); p = r.uniform(.2, .8) * np.pi / 2; t = (i + r.uniform(.1, .8)) * L / 6
        cput(s[0], c, t, .9 * np.cos(p)); cput(s[1], c, t, .9 * np.sin(p))
    m = N(4); u = np.arange(m) / m                                                         # one far-off call per loop
    call = additive(150 + 45 * np.sin(np.pi * u) ** 2 - 30 * u, np.sin(np.pi * u) ** 2, formants((300, 620, 1400, 2400, 3300)), r, 8); cput(s[0], call / np.abs(call).max(), 23, .5); cput(s[1], call / np.abs(call).max(), 23.02, .35)
    save('night', circ_filter(y + .25 * s + 1.1 * circ_conv(s, ir), mul(hp(28), fgain([(30, -7), (60, -4), (100, 1), (200, 2), (600, 1), (20000, 0)]))), loud=-25, roll=True)
@snd
def rain():
    r = rng_for('rain'); L = 28; n = N(L); y = []
    for c in range(2):
        w = per(L, r, .4); h = cn(L, lambda f, t: (band(f, 4200, 1.3) + .5 * band(f, 900, 1.2)) * (1 + .13 * w(t)), r); y.append(h / h.std())
    y = np.stack(y) * .55
    bank = [bubble(f, d, .4) for f, d in zip(np.exp(r.uniform(np.log(900), np.log(6500), 60)), r.uniform(.0015, .009, 60))] + [filt(noise(N(.012), r), bp(f, 1), .01) * np.exp(-T(.012) / .002) for f in r.uniform(1500, 6000, 30)]
    for _ in range(14000): b = bank[r.integers(90)]; p = r.uniform(0, np.pi / 2); t = r.uniform(0, L); a = .25 * r.pareto(2.2) + .05; a = min(a, 2.5); cput(y[0], b, t, a * np.cos(p)); cput(y[1], b, t, a * np.sin(p))
    y += .5 * cbubbles(L, r, 900, 400, 1500, 1.5); save('rain', circ_filter(y, mul(hp(120, 2), lp(9500, 2))), loud=-25, roll=True)
@snd
def underwater():
    r = rng_for('underwater'); L = 30; n = N(L); ph = np.arange(n) / n; y = []
    for c in range(2):
        w, v = per(L, r, .2), per(L, r, .5); h = cn(L, lambda f, t: band(f, 110 * 2 ** (.35 * w(t)), 1.0) + .22 * band(f, 330 * 2 ** (.4 * v(t)), .35) + .05 * band(f, 700 * 2 ** (.3 * w(t)), .3), r, 2048); y.append(h / h.std())
    y = np.stack(y)
    for f, g in ((49, .7), (73.4, .35), (77.8, .25)):
        for c in range(2): y[c] += g * np.sin(TAU * round((f + .1 * c) * L) * ph + c) * (1 + .5 * wander(n, .15, r, True))
    s = np.zeros((2, n))
    for _ in range(9):                                                                     # rising bubble streams
        t, f, p = r.uniform(0, L), r.uniform(280, 520), r.uniform(.2, .8) * np.pi / 2
        for j in range(r.integers(5, 14)): b = bubble(f * r.uniform(.8, 1.5), r.uniform(.02, .05), 1.2); t += r.exponential(.07); cput(s[0], b, t, r.uniform(.2, .8) * np.cos(p)); cput(s[1], b, t, r.uniform(.2, .8) * np.sin(p))
    m = N(5); u = np.arange(m) / m; call = additive(190 + 120 * np.sin(np.pi * u * 1.4) * u, np.sin(np.pi * u) ** 2, lp(500, 1), r, 5); call /= np.abs(call).max(); cput(s[0], call, 11, .5); cput(s[1], call, 11.03, .6)
    save('underwater', circ_filter(y + .6 * s + 1.0 * circ_conv(s, make_ir(4, 4, size=3, damp=.7)), mul(hp(30), lp(1100, 2))), loud=-23, roll=True)
@snd
def engine():
    r = rng_for('engine'); L = 4; n = N(L); y = np.zeros(n); K = 16                          # 4 strokes per second at pitch 1.0
    for i in range(K):
        t0 = i * L / K; g = r.uniform(.88, 1.06); t = T(.45)
        th = np.sin(TAU * np.cumsum(58 * (1 + .9 * np.exp(-t / .018))) / SR) * np.exp(-t / .075) * np.minimum(1, t / .003)
        th = np.tanh(2.0 * th) + .5 * modal([97, 151, 236, 388], [.06, .045, .03, .02], [1, .7, .5, .35], .45, r)
        ch = filt(noise(len(t), r), mul(hp(140, 2), lp(1500, 2))) * np.exp(-t / .035) * np.minimum(1, t / .004)     # exhaust chuff
        cput(y, fades(th + .9 * ch, .001, .08), t0 + .002 * r.normal(), g)
        cput(y, hit([1150, 1930, 2870], .008, r, .06, .3, 800, 4000), t0 + .125 + .001 * r.normal(), .13); cput(y, hit([820, 1480], .010, r, .06, .3, 600, 3000), t0 + .17, .10)   # tappets
        cput(y, hit([210, 340], .02, r, .12, .2, 100, 900), t0 + .128, .28)
    ph = np.arange(n) / n; y += .06 * sum(np.sin(TAU * round(28 * h * L) * ph + h) / h for h in range(1, 7)) + .05 * cn(L, lambda f, t: band(f, 420, 1.2), r)
    pipe = make_ir(.35, 8, size=.4, pre=.004, damp=.5)[:1]; save('engine', circ_filter(y + .35 * circ_conv(y[None], pipe)[0], mul(hp(32), lp(4500, 1))), loop=True, roll=True)
@snd
def tavern():
    r = rng_for('tavern'); L = 34; n = N(L); mur = np.zeros((2, n)); vs = [VOW[k] for k in ('a', 'o', 'u', 'e', 'oe', 'y')]
    for v in range(9):
        t = r.uniform(0, 2); base = r.choice([98, 108, 118, 132, 185, 205]) * r.uniform(.94, 1.06); p = r.uniform(.12, .88) * np.pi / 2; lvl = r.uniform(.35, 1)
        while t < L - 1.5:
            d = r.uniform(.9, 2.8); m = N(d); syl = [(0, 0)]; F = []; k = .04
            while k < d - .2: q = r.uniform(.10, .24); syl += [(k, .08), (k + q * .4, r.uniform(.5, 1)), (k + q, .1)]; F.append((k, vs[r.integers(6)])); k += q
            syl += [(d, 0)]; e = curve(syl, m, .015); u = np.arange(m) / m
            f = base * (1.12 - .22 * u + .06 * wander(m, 2.5, r)); src = additive(f, e, lambda q: 1.0, r, 14, fmax=2200, tilt=.9)
            kt = np.array([a for a, _ in F]); kv = np.array([b for _, b in F], float)
            src = tvshape(src, lambda ff, tt: sum(a / np.sqrt(1 + ((ff - np.interp(tt.ravel(), kt, kv[:, j])[None]) / b) ** 2) for j, (a, b) in enumerate(((1, 70), (.6, 100)))), nfft=1024)
            cput(mur[0], src, t, lvl * np.cos(p)); cput(mur[1], src, t, lvl * np.sin(p)); t += d + r.exponential(1.6)
    mur = circ_filter(mur, mul(hp(90, 2), lp(620, 2))); mur /= mur.std(); room = make_ir(1.0, 6, damp=.6); mur = mur + .6 * circ_conv(mur, room)
    fire = np.zeros((2, n)); act = at(np.clip(1 + .6 * wander(n, .3, r, True), .1, 3))
    for _ in range(520):
        t = r.uniform(0, L); a = min(5, .3 * r.pareto(1.6) + .08) * act(t); d = r.uniform(.0008, .005); f = np.exp(r.uniform(np.log(900), np.log(5000))); q = T(d * 7); c = filt(noise(len(q), r), bp(f, 1.2), .01) * np.exp(-q / d); p = r.uniform(.45, .75) * np.pi / 2; cput(fire[0], c, t, a * np.cos(p)); cput(fire[1], c, t, a * np.sin(p))
    roar = np.stack([cn(L, lambda f, t, w=per(L, r, 3): band(f, 190, 1.2) * (1 + .3 * w(t)) + .06 * band(f, 1500, 1), r) for _ in range(2)]); roar /= roar.std()
    s = np.zeros((2, n))
    for _ in range(7): c = hit([1450 * r.uniform(.8, 1.3), 2900, 4300], .05, r, .4, .3) if r.random() < .5 else hit([170, 330, 520], .03, r, .3, .3); t = r.uniform(0, L); cput(s[0], c, t, .5); cput(s[1], c, t, .4)   # mugs, chairs
    s = circ_filter(s, lp(2200, 2)); save('tavern', circ_filter(mur + .55 * fire / fire.std() * .8 + .28 * roar + 1.0 * s + .8 * circ_conv(s, room), hp(60)), loud=-25, roll=True)

# ------------------------------------------------------------ djupet og mørket
def _throat(r, dur, f, e, fm, vow, rough=.2, k=30, tilt=.7):
    """Strupe: grunntone f(t), styrke e(t) og formanter som glir etter fm(t)."""
    n = N(dur); y = 0
    for q in (1, 1.012): y = y + additive(f * q, e * (1 + rough * wander(n, 30, r)).clip(.05), lambda x: 1.0, r, k, .9 * np.ones(n), 6500, tilt=tilt)
    m = at(fm); y = tvshape(y, lambda x, t: formants(VOW[vow], (110, 140, 220, 320, 420), (0, -4, -10, -16, -24))(x / m(t)), nfft=1024)
    return y / (np.abs(y).max() + 1e-9)
@snd
def draug_skrik():
    r = rng_for('draug_skrik'); d = 3.0; n = N(d)
    f = curve([(0, 150), (.25, 330), (.9, 470), (1.6, 430), (2.4, 210), (3, 120)], n, .06) * (1 + .03 * wander(n, 11, r)); e = curve([(0, 0), (.2, .7), (.8, 1), (1.7, .8), (2.7, 0), (3, 0)], n, .04)
    y = _throat(r, d, f, e, curve([(0, .7), (.8, 1.25), (2, 1.0), (3, .7)], n, .1), 'o', .5) + .6 * _throat(r, d, f * .5, e, curve([(0, .7), (3, .8)], n), 'u', .6)
    g = filt(noise(n, r), bp(700, .8)) * e; w = np.zeros(n)          # gurgler: munnen er full av vann
    for _ in range(46): put(w, bubble(r.uniform(180, 620), r.uniform(.02, .07), 1.5), r.uniform(.1, 2.6), r.uniform(.2, .8))
    save('draug_skrik', verb(np.tanh(1.5 * (y + .25 * g / np.abs(g).max() + .25 * w * e)), .4, 3.0, size=2.2))
@snd
def hvalsang():
    r = rng_for('hvalsang'); d = 7.0; n = N(d)
    f = curve([(0, 92), (1.2, 140), (2.0, 118), (3.4, 205), (4.4, 88), (7, 61)], n, .22) * (1 + .008 * wander(n, 5, r)); e = curve([(0, 0), (.9, .8), (2.2, .5), (3.3, 1), (4.6, .7), (6.5, 0), (7, 0)], n, .14)
    y = _throat(r, d, f, e, curve([(0, .8), (3.4, 1.3), (7, .7)], n, .3), 'u', .1, 14, 1.1) + .5 * np.sin(TAU * np.cumsum(f * .25) / SR) * e
    save('hvalsang', fades(verb(y, .6, 5.0, extra=1.6, size=3, pre=.08, low=1.4), .02, 1.0))
@snd
def rop():
    """Noen som roper om hjelp. Begge gangene er helt like."""
    r = rng_for('rop'); d = 1.15; n = N(d); f = curve([(0, 190), (.18, 300), (.55, 285), (1.0, 170), (1.15, 150)], n, .03) * (1 + .012 * wander(n, 7, r)); e = curve([(0, 0), (.08, 1), (.5, .9), (.95, 0), (1.15, 0)], n, .02)
    one = _throat(r, d, f, e, curve([(0, .95), (.5, 1.08), (1.15, .9)], n, .05), 'e', .12, 24); y = np.zeros(N(3.4)); put(y, one, .02); put(y, one, 1.72)
    save('rop', verb(filt(y, mul(hp(180), lp(2600, 2))), .45, 2.6, size=2))
@snd
def sluk_loop():
    r = rng_for('sluk_loop'); L = 8; w = per(L, r, .5)
    y = np.stack([cn(L, lambda f, t: (band(f, 120, 1.1) + .5 * band(f, 420, .8) * (1 + .4 * w(t)) + .10 * band(f, 1700, 1)), r) for _ in range(2)]); y /= y.std()
    n = N(L); ph = np.arange(n) / n; g = np.sin(TAU * (34 * L) * ph + 2.0 * np.sin(TAU * 4 * ph)) * (.6 + .4 * np.sin(TAU * 4 * ph)); save('sluk_loop', circ_filter(y + .9 * g, mul(hp(26), lp(3500, 1))), loud=-21, roll=True)
@snd
def maaler_klikk():
    r = rng_for('maaler_klikk'); y = np.zeros(N(1.6))
    for t, g in ((.02, 1), (.16, .6), (.30, .8), (.62, .5)): put(y, hit([1650, 2740, 4100, 5300], .025, r, .25, .35, 700, 7000), t, g)
    put(y, creak_(r, .7, 24, 40, [420, 910, 1500], .2), .55, .35); save('maaler_klikk', verb(y, .25, 1.4))
@snd
def gast_skrik():
    r = rng_for('gast_skrik'); d = 3.2; n = N(d); f = curve([(0, 520), (.5, 760), (1.4, 910), (2.2, 640), (3.2, 380)], n, .1) * (1 + .02 * np.sin(TAU * 5.5 * np.arange(n) / SR)) * (1 + .01 * wander(n, 9, r)); e = curve([(0, 0), (.4, .6), (1.3, 1), (2.6, .2), (3.2, 0)], n, .08)
    y = _throat(r, d, f, e, curve([(0, .9), (1.4, 1.2), (3.2, .9)], n, .2), 'a', .25, 12, 1.2); b = filt(noise(n, r), bp(1500, 1.0)) * e
    save('gast_skrik', verb(y + .5 * b / np.abs(b).max(), .55, 3.6, size=2.4))
@snd
def kraft():
    """En kraft blir brukt: et lodd som treffer bunnen, og noe som svarer."""
    r = rng_for('kraft'); y = np.zeros(N(4.2)); put(y, drum(38, r, 2.4, .6, 1.0, .3), .02, 1.0); f = hz(midi('D2')); n = N(2.6); t = np.arange(n) / SR
    sw = additive(f * (1 + .02 * np.sin(TAU * .7 * t)), curve([(0, 0), (.9, 1), (2.6, 0)], n, .1), formants((260, 640, 1500, 2400, 3200)), r, 30, tilt=.8); put(y, sw / np.abs(sw).max(), .05, .55)
    for m, q, g in (('D4', .10, .3), ('Eb4', .22, .25), ('A4', .5, .18)): put(y, bell(hz(midi(m)), 3, r, 3.0, .05, bright=.5), q, g)
    w = nz(1.6, lambda x, tt: band(x, 900, .9), r); put(y, w[::-1] / np.abs(w).max(), .0, .22); save('kraft', verb(y, .4, 3.2, size=2.2))

if __name__ == '__main__': run(D, sys.argv[1:])
