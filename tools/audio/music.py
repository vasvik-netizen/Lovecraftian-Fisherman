"""Composed score.  python3 music.py [id ...]"""
import sys
from dsp import *
D = {}
def mus(f): D[f.__name__] = f; return f
def H(s): return float(hz(midi(s)))
def nrm(y, r=.1):
    """Scale to a common RMS over the active part so mix gains are meaningful."""
    a = np.abs(y).max(0) if y.ndim == 2 else np.abs(y); s = y[..., a > a.max() * .05]; return y * (r / (np.sqrt((s ** 2).mean()) + 1e-12))
SYMP = [H(x) for x in ('D4', 'E4', 'F4', 'A4', 'B4', 'D5')]
def fiddle(mx, score, beat, t0, r, g=1.0, pan=0.0, send=.55, vel=1.0, symp=SYMP, **kw):
    nt, _ = parse(score, beat, t0, vel); a, y = bowed(nt, r, VIOLIN, **kw)
    if symp: y = sympathetic(y, symp, 2.2, .06)
    mx.add(nrm(y), a, g, pan, send)
def section(mx, score, beat, t0, r, g=1.0, body=VIOLIN, voices=4, send=.6, pan=0.0, **kw):
    nt, _ = parse(score, beat, t0); a, y = ensemble(nt, r, voices, body=body, **kw); mx.add(nrm(y), a, g, pan, send)
def chord(names): return names.split()
def drone(n, f, r, g=1.0, harm=9, swell=.35, slope=1.5):
    """Endless circular string/organ drone (integer cycles per loop), stereo."""
    ph = np.arange(n) / n; L = n / SR; y = np.zeros((2, n))
    for c in range(2):
        for q in (-.10, .13):
            fr = f + q * f / 110 + r.normal(0, .02)
            for h in range(1, harm + 1): y[c] += (1 + swell * wander(n, .2, r, True)) * np.sin(TAU * round(fr * h * L) * ph + r.uniform(0, 6)) / h ** slope
    return g * nrm(y)
def air(mx, r, g, fc=500):
    for c in range(2):
        w = at(wander(mx.n, .1, r, True)); y = tvshape(noise(mx.n, r), lambda f, t: np.exp(-(np.log2(np.maximum(f, 20) / (fc * 2 ** (.5 * w(t)))) / 1.1) ** 2) * (1 + .3 * w(t)), True); mx.dry[c] += g * nrm(y)
def finish(name, mx, ir, eq=None, loud=-18.0, fade=None):
    y = mx.render(ir); g = mul(hp(30, 2), lp(12500, 2)); y = circ_filter(y, mul(g, eq) if eq else g)
    if fade: y = fades(y, .02, fade)
    save(name, y, loud=loud, peak=-2.0)
DARK = fgain([(30, 0), (200, 0), (900, 0), (2500, 2), (5000, 1), (12000, -4)])

# ------------------------------------------------------------------ THEME
# Slow D-dorian waltz. A = question, A' = answer, B rises an octave, A'' returns on two fiddles in thirds.
A1 = 'A4:1.5 B4:.5 A4:1 | F4:2 E4/D4:1 | G4:1.5 A4:.5 G4:1 | E4:2 C4:1 | F4:1.5 G4:.5 A4:1 | C5/D5:2 C5:1 | B4:1 A4:1 G4:1 | B4/A4:2.6 -:.4'
A2 = 'A4:1.5 B4:.5 A4:1 | F4:2 E4/D4:1 | G4:1.5 A4:.5 G4:1 | E4:2 C4:1 | F4:1 E4:1 D4:1 | C4:1 E4:1 G4:1 | F4/E4:1.5 F4:.5 E4:1 | D4:2.6 -:.4'
B1 = 'D5:2 E5:1 | G5/F5:1.5 E5:.5 D5:1 | C5:2 A4:1 | B4:1.5 C5:.5 A4:1 | G4:1 A4:1 B4:1 | D5/C5:2 D5:1 | E5:1.5 D5:.5 C#5:1 | B4/A4:2.6 -:.4'
CH_A1 = ['D A D4 F4', 'D A D4 F4', 'C G E4 G4', 'A2 E A3 C4', 'D A D4 F4', 'G2 D B3 D4', 'E B2 G3 B3', 'A2 E A3 C4']
CH_A2 = ['D A D4 F4', 'D A D4 F4', 'C G E4 G4', 'A2 E A3 C4', 'Bb2 F Bb3 D4', 'C G C4 E4', 'A2 E G3 C#4', 'D A D4 F4']
CH_B = ['D A D4 F4', 'F2 C A3 C4', 'A2 E A3 C4', 'G2 D B3 D4', 'E B2 G3 B3', 'C G C4 E4', 'A2 E A3 C#4', 'A2 E G3 C#4']
def low(c):  # bare letters mean octave 3 (bass/fifth)
    return [x if x[-1].isdigit() else x + '3' for x in c.split()]
def waltz(mx, chords, beat, t0, r, g=1.0, organ=1.0, harp=1.0):
    for i, c in enumerate(chords):
        n = low(c); b = t0 + i * 3 * beat
        root = H(n[0]) / (2 if midi(n[0]) > 47 else 1)
        mx.add(nrm(reed(root, 2.7 * beat, r, 1, ((0, 1), (4, .5)), ORGAN, .12, .5, 24)), b, .42 * g * organ, 0, .35)
        for k, m in enumerate(n[1:]): mx.add(nrm(reed(H(m), 2.75 * beat, r, 1, ((-3, 1), (4, .7)), ORGAN, .25, .6, 20)), b + .02 * k, .13 * g * organ, (-.3, .1, .35)[k], .5)
        mx.add(pluck(root * 2, 3.0, r, .3, 2.6, body=HARP), b + r.normal(0, .008) + .01, .34 * g * harp, -.25, .4)
        for bt in (1, 2):
            sw = -.045 if bt == 1 else 0                                  # second beat leans early (springar)
            for k, m in enumerate(n[2:]): mx.add(pluck(H(m), 2.2, r, .28, 1.8, body=HARP), b + (bt + sw) * beat + .016 * k + r.normal(0, .007), .15 * g * harp * (1 if bt == 1 else .8), .25 + .1 * k, .5)
@mus
def theme():
    r = rng_for('theme'); beat = 60 / 68; bar = 3 * beat; mx = Mix(32 * bar); s = 8 * bar
    mx.dry += drone(mx.n, H('D2'), r, .22) + drone(mx.n, H('A2'), r, .12) + drone(mx.n, H('D3'), r, .05, 14, .7, 1.0); air(mx, r, .012)
    waltz(mx, CH_A1, beat, 0, r, .75, .9, .7); waltz(mx, CH_A2, beat, s, r, .9); waltz(mx, CH_B, beat, 2 * s, r, 1.05); waltz(mx, CH_A2, beat, 3 * s, r, .85)
    # A: pump organ carries the tune alone
    for t, d, m, v in parse(A1, beat)[0]: mx.add(nrm(reed(float(hz(m)), d * .97, r, 1, ((-6, 1), (5, .9)), REED, .08, .2)), t + r.normal(0, .01) + .01, .30 * v, -.1, .55)
    fiddle(mx, A2, beat, s, r, .62, .12); fiddle(mx, B1, beat, 2 * s, r, .72, .12, bright=.95)
    section(mx, 'D3:3 | A3:3 | E3:3 | D3:2 C3:1 | B2:3 | E3:2 G3:1 | A3:2 G3:1 | A2:3', beat, 2 * s, r, .42, CELLO, 3, attack=.25, release=.4)
    fiddle(mx, A2, beat, 3 * s, r, .60, .2)
    fiddle(mx, 'F4:1.5 G4:.5 F4:1 | D4:2 C4:1 | E4:1.5 F4:.5 E4:1 | C4:2 A3:1 | D4:1 C4:1 Bb3:1 | G3:1 C4:1 E4:1 | D4:1.5 D4:.5 C#4:1 | A3:2.6 -:.4', beat, 3 * s, r, .34, -.35)
    mx.add(bell(H('D3'), 7, r, 7, .1, bright=.8), 0, .10, .3, 1); mx.add(bell(H('A3'), 6, r, 6, .1, bright=.75), 2 * s, .08, -.4, 1)
    mx.add(nrm(choir([H('D3'), H('A3'), H('F4')], 7 * bar, r, 'o', 3, 4, 4)), 2 * s, .15, 0, .8)
    finish('theme', mx, make_ir(3.2, 31, size=1.6), DARK)

# ------------------------------------------------------------------ SAIL DAY   E dorian, wide open
@mus
def sail_day():
    r = rng_for('sail_day'); beat = 60 / 58; mx = Mix(96 * beat); S = 8 * beat
    ch = ['E2 B2 G3 D4 F#4', 'E2 C#3 A3 E4', 'G2 D3 B3 A4', 'D2 A2 F#3 D4 E4', 'E2 B2 G3 D4', 'A2 E3 C#4 G4', 'C2 G2 E3 B3', 'D2 A2 F#3 C#4', 'G2 D3 B3 D4', 'D2 A2 F#3 A3', 'A2 E3 C#4 E4', 'E2 B2 G3 B3 F#4']
    mx.dry += drone(mx.n, H('E2'), r, .07) + drone(mx.n, H('B2'), r, .05); air(mx, r, .018, 700)
    pat = [(0, 0), (1.5, 2), (2, 3), (3.5, 1), (4, 0), (5, 2), (6.5, 3)]
    for i, c in enumerate(ch):
        c = chord(c); t = i * S; f = [H(x) for x in c]; dyn = (.7, .7, .8, .85, .75, .9, .8, .9, 1.1, 1.1, 1, .75)[i]
        for k, x in enumerate(f):                                    # soft bowed pad
            a, y = ensemble([(t, S * .98, float(midi(c[k])), 1)], r, 2, 12, body=CELLO if k < 3 else VIOLIN, attack=1.6, release=2.0, bright=.55, vib=9, bow=.05, tail=2.2, kmax=26); mx.add(nrm(y), a, .13 * dyn * (1.25 if k == 0 else 1 if k < 3 else .55), (-.3, .3, -.5, .5, 0)[k], .7)
        for b, k in pat:
            if r.random() < (.62 if i % 4 else .85): mx.add(pluck(f[k % len(f)] * (2 if k else 1), 4.5, r, .38, 3.6, body=HARP), t + b * beat + r.normal(0, .015) + .02, .24 * dyn * r.uniform(.7, 1), (-.4, .1, .4, -.15)[k], .7)
        if i % 3 == 2: mx.add(bell(f[-1] * 2, 5, r, 4, .02, bright=.6), t + 5.5 * beat, .05, .5, 1)
    tune = '-:4 B4:3 C#5:1 | D5:4 B4:2 A4:2 | B4/A4:6 -:2 | -:2 E4:1 G4:1 B4:3 A4:1 | C#5:4.5 D5:.5 B4:1 A4:2 | G4:4 E4:2 G4:2 | G4/F#4:6 -:2 | B4:2 E5/D5:4 E5:2 | F#5:3 E5:1 D5:4 | E5:3 D5:1 C#5:2 A4:2 | C#5/B4:5.5 -:2.5'
    fiddle(mx, tune, beat, S, r, .50, .08, .8, symp=[H(x) for x in ('E4', 'F#4', 'A4', 'B4', 'D5', 'E5')], attack=.12, release=.35, bright=.8, glide=.03)
    section(mx, 'G3:4 A3:4 | F#3:5 A3:3 | E3:4 C#4:4 | G3:5 -:3', beat, 8 * S, r, .26, CELLO, 2, pan=-.3, attack=.3, release=.6)
    finish('sail_day', mx, make_ir(4.0, 32, size=2.2), DARK)

# ------------------------------------------------------------------ SAIL NIGHT   C# phrygian, no pulse
@mus
def sail_night():
    r = rng_for('sail_night'); L = 92; mx = Mix(L); n = mx.n
    mx.dry += drone(n, H('C#2') / 2, r, .32, 7, .5, 1.1) + drone(n, H('C#2'), r, .20, 10, .6, 1.3) + drone(n, H('D2') * 1.003, r, .10, 8, .9, 1.4) + drone(n, H('G#2') * .994, r, .07, 8, .9, 1.4); air(mx, r, .03, 300)
    wrong = [(.5, .6, 1), (1, .9, .8), (1.17, .8, .7), (1.46, .5, .6), (2.09, .7, .5), (2.56, .4, .35), (3.17, .25, .25), (4.41, .15, .15)]
    for t, m, g in ((2, 'C#4', .9), (5.4, 'D4', .55), (11, 'G#3', .8), (18.5, 'F#4', .5), (20.1, 'E4', .6), (22.4, 'C#4', .7), (31, 'D4', .8), (34.2, 'C#4', .5), (43, 'B3', .8), (45.5, 'G4', .5), (52, 'C#4', .9), (58, 'G#4', .4), (59.3, 'A4', .4), (61.2, 'D4', .7), (70, 'E4', .6), (72.2, 'D4', .7), (75.5, 'C#4', .8), (84, 'G3', .7)):
        mx.add(bell(H(m) * 2 ** (r.normal(-10, 22) / 1200), 8, r, 7.5, .06, wrong, 3.5, .85), t + r.uniform(0, .3), .20 * g, r.uniform(-.7, .7), 1.1)
    for t, d, a, b in ((8, 9, 'C#5', 'D5'), (26, 10, 'G#5', 'G5'), (38, 9, 'D5', 'C#5'), (64, 11, 'E5', 'F5+30'), (79, 9, 'A4', 'G#4')):   # sul-ponticello glissandi pairs
        for k in range(3):
            m = N(d); p = curve([(0, midi(a) + .15 * k), (d * .4, midi(a) - .1 * k), (d, midi(b) + .3 * k)], m, .4) + .04 * wander(m, 5, r); e = np.sin(np.pi * np.arange(m) / m) ** 2 * (1 + .25 * wander(m, 6, r)).clip(0)
            y = additive(hz(p), e, mul(VIOLIN, hp(500, 1)), r, 14, .9 * np.ones(m), 7000) ; y = nrm(y) + .02 * nrm(filt(noise(m, r), bp(H(a) * 2, 3)) * e) * 4; mx.add(y, t + .5 * k, .075, (-.6, .6, 0)[k], 1.1)
    for t, d, c, v in ((14, 11, 'C#3 D3 G#3', 'u'), (47, 13, 'B2 C3 F#3', 'o'), (74, 12, 'C#3 D3 G3 A3', 'u')): mx.add(nrm(choir([H(x) for x in c.split()], d, r, v, 3, 5, 5, 14)), t, .17, 0, .9)
    # a broken memory of the theme, far away
    fiddle(mx, 'G#4:3 A4:1 G#4:2 | E4:4 D4:2 | C#4:5 -:3 | -:4 E4:2 F#4:1 G4:4 F#4:1 | D4:3 C#4:6', .92, 30, r, .20, -.35, 1.5, symp=[H('C#4'), H('D4'), H('G#4')], attack=.3, release=.6, bright=.55, vib=24, glide=.07)
    for t in (0.5, 24, 49, 68): mx.add(drum(34, r, 3, 1.1, .4, .08), t, .55, 0, .9)
    finish('sail_night', mx, make_ir(6.0, 33, size=3, pre=.05, damp=.5, dur=7), fgain([(30, -5), (60, -3), (110, 0), (1500, 1), (4000, -6), (12000, -14)]), loud=-19)

# ------------------------------------------------------------------ HARBOR   G dorian pols, slightly wrong
HA = 'G4:1 Bb4:1 D5:1 | C5:1.5 Bb4:.5 A4:1 | Bb4:1 G4:1 D4:1 | F4:2 D4:1 | G4:1 Bb4:1 D5:1 | E5:1.5 D5:.5 C5:1 | D5:1 Bb4:1 G4:1 | A4:2 D4:1'
HA2 = 'G4:1 Bb4:1 D5:1 | C5:1.5 Bb4:.5 A4:1 | Bb4:1 G4:1 D4:1 | F4:2 D4:1 | G4:1 A4:1 Bb4:1 | C5:1 D5:.5 C5:.5 A4:1 | Bb4:.5 A4:.5 F#4:1 A4:1 | G4:2.7 -:.3'
HB = 'D5:1 G5:1 F5:1 | E5:1.5 D5:.5 C5:1 | D5:1 F5:1 D5:1 | C5:2 A4:1 | Bb4:1 D5:1 G5:1 | F5:1.5 E5:.5 D5:1 | C5:1 Bb4:1 A4:1 | D5:2.7 -:.3'
HB2 = 'D5:1 G5:1 F5:1 | E5:1.5 D5:.5 C5:1 | D5:1 F5:1 D5:1 | C5:2 A4:1 | Bb4:1 D5:1 G5:1 | Ab5:1.5 G5:.5 F5:1 | Eb5:1 C5:1 A4:1 | G4:2.7 -:.3'
HC = dict(Gm='G2 Bb3 D4', C='C3 G3 E4', F='F2 A3 C4', D='D3 F#3 C4', Bb='Bb2 F3 D4', Ab='Ab2 Eb4 C4', Cm='C3 G3 Eb4')
@mus
def harbor():
    r = rng_for('harbor'); beat = 60 / 112; bar = 3 * beat; s = 8 * bar; mx = Mix(48 * bar); air(mx, r, .012, 600)
    prog = [('Gm C Gm F Gm C Gm D', HA), ('Gm C Gm F Gm F D Gm', HA2), ('Gm C Bb F Gm Bb F D', HB), ('Gm C Bb F Gm Ab Cm Gm', HB2), ('Gm C Gm F Gm C Gm D', HA), ('Gm C Gm F Gm F D Gm', HA2)]
    for q, (pr, mel) in enumerate(prog):
        t0 = q * s; wrong = (0, 3, 2, 9, 5, 12)[q]; lead = (1, 1, 1.05, 1.05, .0, 1)[q]
        for i, c in enumerate(pr.split()):
            nn = HC[c].split(); b = t0 + i * bar
            mx.add(nrm(reed(H(nn[0]), beat * 1.05, r, 1, ((0, 1), (6, .5)), REED, .04, .18, 26)), b + r.normal(0, .006) + .01, .28, -.35, .3)
            mx.add(pluck(H(nn[0]), 1.6, r, .25, 1.0, body=HARP), b + .01, .30, 0, .3)
            for bt in (1, 2):
                for m in nn[1:]: mx.add(nrm(reed(H(m), beat * .5, r, 1, ((-7, 1), (7, .8)), REED, .035, .12, 22)), b + (bt - .05 * (bt == 1)) * beat + r.normal(0, .007) + .01, .105 * (1 if bt == 1 else .85), -.3, .35)
        if lead:
            nt = parse(mel, beat, t0)[0]
            for t, d, m, v in nt:
                late = .0 if q < 5 else .02 * r.random(); f = float(hz(m)); f *= 2 ** (r.normal(0, wrong * .6) / 1200)
                mx.add(nrm(reed(f, d * .93, r, 1, ((-9 - wrong, 1), (0, .9), (10 + wrong, .8)), REED, .035, .1, 34, .07)), t + late + r.normal(0, .009) + .01, .34 * lead * v, .2, .35)
                if q in (2, 3): mx.add(nrm(reed(f / 2, d * .93, r, 1, ((-5, 1), (6, .8)), REED, .05, .1, 34)), t + .01, .15, .25, .35)
        if q in (1, 3, 4, 5):   # fiddle takes over the fifth strain, elsewhere shadows softly
            fiddle(mx, mel, beat, t0, r, .46 if q == 4 else .16, .45 if q != 4 else .1, .4, symp=[H(x) for x in ('G4', 'A4', 'D5', 'E5')], attack=.045, detune=0 if q != 5 else -14)
        if q == 4: mx.add(nrm(reed(H('G3'), s * .98, r, 1, ((-6, 1), (9, .8)), REED, .6, .8, 24)), t0, .08, -.2, .5)
        for i in range(8): mx.add(drum(82, r, .5, .09, .5, .35), t0 + i * bar + .01 + r.normal(0, .006), .16, .1, .3)    # foot stomp
    mx.add(bell(H('G3') * .985, 7, r, 6, .08, bright=.7), 3 * s + 5 * bar, .10, .7, 1.4)
    finish('harbor', mx, make_ir(1.5, 34, size=1.0), DARK)

# ------------------------------------------------------------------ ISLAND   E phrygian langeleik, neutral second/sixth
@mus
def island():
    r = rng_for('island'); beat = 60 / 66; mx = Mix(88 * beat); t = 0
    mx.dry += drone(mx.n, H('E2'), r, .13, 8, .6) + drone(mx.n, H('F2'), r, .035, 6, 1.0); air(mx, r, .03, 450)
    ph = ['E4:1 F4+35:.5 G4:.5 E4:1 B3:1 -:2', 'E4:.5 F4+35:.5 G4:1 A4:.5 G4:.5 F4+35:2 -:1', 'B4:1.5 C5+40:.5 B4:1 G4:1 A4:.5 F4+35:.5 E4:2 -:1',
          'E4:1 F4+35:.5 E4:.5 D4:1 E4:2 -:2', 'B4:1 A4:.5 G4:.5 Bb4:2 -:1 A4:.5 G4:.5 F4+35:1.5 -:.5', 'E5:1.5 D5:.5 B4:1 C5+40:1 B4:2 -:1',
          'G4:.5 A4:.5 B4:1 D5:.5 C5+40:.5 B4:1.5 -:1.5', 'F4+35:1 E4:.5 D4:.5 F4+35:1 E4:3 -:2', 'E4:1 F4+35:.5 G4:.5 E4:1 A#3:1 -:3', 'B3:.5 D4:.5 F4+35:1 E4:4 -:3']
    b = 0; i = 0; plan = [0, 1, 3, 2, 4, 5, 6, 7, 0, 2, 5, 8, 9]
    for p in plan:
        nt, L = parse(ph[p], beat, 0)
        if b * beat + L > mx.n / SR - .5: break
        for k, (a, d, m, v) in enumerate(nt):
            rub = 1 + .03 * np.sin(k); tm = b * beat + a * rub + r.normal(0, .012) + .02; f = float(hz(m))
            mx.add(pluck(f, 4, r, .62, 2.8, .11, LANGELEIK, 2.5), tm, .42 * r.uniform(.8, 1.05), .1, .5)
            if k % 3 == 0:                                            # strum across the drone strings
                for j, dr in enumerate(('E3', 'B3', 'E4')): mx.add(pluck(H(dr) * 2 ** (r.normal(0, 5) / 1200), 4, r, .4, 3.2, .2, LANGELEIK, 3), tm + .018 * (j + 1), .13 * r.uniform(.6, 1), -.35 + .1 * j, .5)
        b += L / beat; i += 1
    for t, a, d in ((9, 'B5', 7), (27, 'F5+35', 8), (46, 'E6', 7), (63, 'Bb5', 8)):              # glassy harmonics
        y = bowed([(0, d, midi(a), 1)], r, VIOLIN, attack=2, release=2.5, bright=.35, vib=6, bow=.12, tail=2.6)[1]; mx.add(nrm(y), t, .055, r.choice([-.6, .6]), 1.3)
    for t, d, c in ((18, 10, 'E3 F3'), (54, 12, 'E3 B3 C4')): mx.add(nrm(choir([H(x) for x in c.split()], d, r, 'u', 2, 4, 4, 12)), t, .11, 0, 1)
    for _ in range(9): mx.add(modal([r.uniform(380, 520), 910, 1530], [.03, .02, .012], [1, .5, .3], .2, r), r.uniform(0, mx.n / SR), .10, r.uniform(-.8, .8), 1.5)     # knocking wood
    section(mx, 'E2:7 F2:3 E2:8 -:4', beat, 44 * beat, r, .22, CELLO, 2, attack=.8, release=1.2, bright=.6)
    for t in (0.02, 22 * beat, 44 * beat, 66 * beat): mx.add(drum(48, r, 2.5, .7, .4, .15), t, .35, 0, .9)
    finish('island', mx, make_ir(3.4, 35, size=2), DARK, loud=-19)

# ------------------------------------------------------------------ CHASE   D phrygian/octatonic, 144 bpm
@mus
def chase():
    r = rng_for('chase'); beat = 60 / 144; bar = 4 * beat; mx = Mix(40 * bar); tr = [0, 0, 3, 1, 0]
    os_ = 'D2:.5! D2:.5 Eb2:.5 D2:.5! D2:.5 F2:.5 Eb2:.5! D2:.5 | D2:.5! D2:.5 Eb2:.5 D2:.5! Ab2:.5 G2:.5 Eb2:.5! C#2:.5'
    def shift(s, k): return ' '.join(x if x[0] in '-|' else '%s:%s' % (NM[int(midi(x.split(':')[0])) + k], x.split(':')[1]) for x in s.split())
    NM = {12 * (o + 1) + i: q + str(o) for o in range(0, 8) for i, q in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))}
    mx.dry += drone(mx.n, H('D1') , r, .10, 9, .4, 1.0)
    for q in range(5):
        t0 = q * 8 * bar; half = q == 3
        o = ' '.join([shift(os_, tr[q])] * 4)
        section(mx, o, beat, t0, r, .72 if not half else .40, CELLO, 3, .35, stacc=.55, attack=.022, release=.09, bright=.95, vib=0, glide=.004, bow=.09, kmax=50)
        if q in (1, 2, 4): section(mx, shift(' '.join(['D3:.5 -:.5 D3:.5 -:.25 D3:.25 Eb3:.5 -:.5 D3:.5 C#3:.5'] * 8), tr[q]), beat, t0, r, .46, CELLO, 3, .4, .3, stacc=.6, attack=.02, release=.08, bright=.95, vib=0, glide=.004, bow=.1)
        for b in range(8):
            B = t0 + b * bar
            hits = [(0, 1, 41), (1.5, .75, 41), (3, .85, 48)] if not half else [(0, 1.05, 36)]
            if not half: hits += [(k * .5, .22, 88) for k in range(8) if k not in (0, 3, 6)]
            if b % 4 == 3: hits += [(2 + k * .25, .3 + .07 * k, 70 - 3 * k) for k in range(8)]
            for a, g, f in hits: mx.add(drum(f * r.uniform(.98, 1.02), r, 1.3 if f < 60 else .5, .30 if f < 60 else .10, .9, .4), B + a * beat + r.normal(0, .004) + .01, .46 * g, 0 if f < 60 else r.uniform(-.5, .5), .25)
            if q and b % 2 == 1: mx.add(modal([412, 655, 1190, 1874], [.05, .04, .03, .02], [1, .8, .5, .3], .3, r), B + 3.5 * beat, .16, .5, .7)
        if q in (1, 2, 4): mx.add(nrm(ensemble([(0, 2 * bar, midi('D5') + tr[q], .5), (2 * bar, 2 * bar, midi('Eb5') + tr[q], .8), (4 * bar, 2 * bar, midi('F5') + tr[q], .9), (6 * bar, 2 * bar, midi('Ab5') + tr[q], 1.1)], r, 4, 22, attack=.5, release=.4, vib=26, bright=.75)[1]), t0, .24, .1, .6)
    # low-brass-like organ cry carrying the theme inverted into phrygian
    mel = 'A3:3 Bb3:1 | A3:2 F3:2 | Eb3:3 F3:1 | D3:4 | A3:3 Bb3:1 | C4:2 Bb3:1 Ab3:1 | G3:2 Eb3:2 | D3:4'
    for q in (2, 4):
        nt = parse(shift(mel, tr[q]), beat, q * 8 * bar)[0]
        for t, d, m, v in nt:
            for oct_, g in ((.5, .8), (1, 1)): mx.add(nrm(reed(float(hz(m)) * oct_, d * .95, r, 1, ((-8, 1), (0, .8), (9, .8)), CELLO, .06, .15, 40, tilt=.6)), t, .24 * g, -.15, .5)
    a = 3 * 8 * bar                                                                    # breakdown: cluster crescendo
    for m, p in (('Eb4', -.6), ('E4', .6), ('A4', -.2), ('Bb4', .3)):
        k = N(8 * bar); u = np.arange(k) / k; e = (.12 + .88 * u ** 2) * (1 + .4 * np.sin(TAU * np.cumsum(6 + 6 * u) / SR + r.uniform(0, 6))) * np.clip((1 - u) * 60, 0, 1) * np.clip(u * 40, 0, 1)
        y = additive(hz(midi(m) + 2 * u ** 2 + .05 * wander(k, 6, r)), e, VIOLIN, r, 30, .8 * np.ones(k), 8000); mx.add(nrm(y), a, .13, p, .6)
    finish('chase', mx, make_ir(1.9, 36, size=1.6), fgain([(30, -7), (60, -4), (110, 0), (400, 1), (1500, 5), (3000, 5), (6000, 1), (12000, -6)]), loud=-17)

# ------------------------------------------------------------------ ENDING   one-shot; the theme finally cadences in D major, but the sea answers
@mus
def ending():
    r = rng_for('ending'); beat = 60 / 70; bar = 3 * beat; mx = Mix(60); s = 8 * bar; t1 = .6
    n = mx.n; env = curve([(0, 0), (4, 1), (47, 1), (58, 0), (60, 0)], n, .5); mx.dry += (drone(n, H('D2'), r, .20) + drone(n, H('A2'), r, .12)) * env
    E1 = 'A4:1.5 B4:.5 A4:1 | F4:2 E4/D4:1 | G4:1.5 A4:.5 G4:1 | E4:2 C4:1 | F4:1.5 G4:.5 A4:1 | C5/D5:2 C5:1 | B4:1 A4:1 G4:1 | A4:2.8 -:.2'
    E2 = 'D5:1.5 E5:.5 D5:1 | F5:2 E5:1 | C5:1.5 D5:.5 C5:1 | A4:2 G4:1 | F4:1 G4:1 A4:1 | B4:1 C#5:1 E5:1 | D5:5'
    for t, d, m, v in parse(E1, beat, t1)[0]: mx.add(nrm(reed(float(hz(m)), d * .97, r, 1, ((-5, 1), (5, .9)), REED, .09, .25)), t, .20 * v, -.15, .7)
    fiddle(mx, E1, beat, t1, r, .40, .2, .7, bright=.7); waltz(mx, CH_A1, beat, t1, r, .6, .8, .9)
    CE = ['D A F4 A4', 'Bb2 F D4 F4', 'F2 C A3 C4', 'A2 E A3 C4', 'Bb2 F Bb3 D4', 'G2 D B3 E4']
    waltz(mx, CE, beat, t1 + s, r, 1.0); fiddle(mx, E2, beat, t1 + s, r, .62, .1, .7, release=.6, bright=.95)
    section(mx, 'F4:3 | D4:3 | A4:2 G4:1 | E4:3 | D4:3 | D4:2 G4:1 | F#4:5', beat, t1 + s, r, .30, VIOLIN, 4, attack=.2, release=.7, pan=-.2)
    section(mx, 'D3:3 | Bb2:3 | F3:3 | A2:3 | Bb2:3 | G2:2 A2:1 | D3:5', beat, t1 + s, r, .40, CELLO, 3, attack=.2, release=.9)
    for i, (c, v) in enumerate((('D3 A3 F4', 'a'), ('Bb2 F3 D4', 'a'), ('F3 A3 C4', 'o'), ('A2 E3 C4', 'o'), ('Bb2 F3 D4', 'a'), ('G2 D3 B3', 'a'))): mx.add(nrm(choir([H(x) for x in c.split()], bar, r, v, 3, .6, 1.0)), t1 + s + i * bar, .17, 0, .8)
    e = t1 + s + 6 * bar                                                                # final chord ~36 s
    mx.add(nrm(choir([H(x) for x in ('D2', 'D3', 'A3', 'F#4')], 8, r, 'a', 3, .8, 6)), e, .24, 0, .9)
    for k, m in enumerate(('D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'F#4')): mx.add(pluck(H(m), 6, r, .4, 4.5, body=HARP), e + .07 * k, .3, -.4 + .12 * k, .6)
    for k, (m, d) in enumerate((('A4', 5), ('F4', 7.6), ('D4', 10.4))): mx.add(pluck(H(m), 5, r, .35, 4, body=LANGELEIK), e + d, .22 - .03 * k, .2, 1)     # last three notes of the tune, minor third returns
    for d, g in ((0, .16), (7.5, .10), (15, .07)): mx.add(bell(H('D3'), 9, r, 8, .05, bright=.8), e + d, g, .4, 1.2)
    k = N(9); u = np.arange(k) / k; w = additive(75 + 40 * np.sin(np.pi * u) ** 2 - 12 * u, np.sin(np.pi * u) ** 2, formants((190, 430, 950, 1900, 2800)), r, 20, fmax=2500); mx.add(nrm(w), e + 11, .10, -.3, 1.6)
    y = mx.render(make_ir(4.2, 37, size=2.2)); m = np.ones(n); f = N(5); m[-f:] = (.5 + .5 * np.cos(np.pi * np.arange(1, f + 1) / f)); m[:N(.3)] = np.linspace(0, 1, N(.3))
    save('ending', circ_filter(y, mul(hp(30, 2), lp(12500, 2), DARK)) * m, loud=-18, peak=-2)

if __name__ == '__main__': run(D, sys.argv[1:])
