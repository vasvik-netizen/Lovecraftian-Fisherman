"""Musikk og lyd for stemning: egen musikk per havn, tid og vær, uro-laget, korte motiver, lydbilde og øyeblikk.
python3 stemning.py [id ...]     python3 stemning.py --alle kjører fire om gangen."""
import sys
from music import *
from sfx import hit, nz, band, creak_, splash_
D = {}
def snd(f): D[f.__name__] = f; return f
def ped(mx, c, t, d, r, g=1.0, a=1.6, rel=2.0, bright=.5, send=.7, wide=True):
    """Myk strykeakkord. c = 'E2 B2 G3'."""
    for k, m in enumerate(c.split()):
        _, y = ensemble([(t, d, float(midi(m)), 1)], r, 2, 12, body=CELLO if midi(m) < 60 else VIOLIN, attack=a, release=rel, bright=bright, vib=8, bow=.05, tail=rel + .3, kmax=24)
        mx.add(nrm(y), t, .13 * g * (1.25 if k == 0 else 1 if k < 3 else .6), (-.3, .3, -.5, .5, 0)[k % 5] if wide else 0, send)
def orgel(mx, c, t, d, r, g=1.0, body=ORGAN, a=.25, rel=.7, wide=.3, cents=(-3, 4), send=.6):
    for k, m in enumerate(c.split()): mx.add(nrm(reed(H(m), d, r, 1, ((cents[0], 1), (cents[1], .7)), body, a, rel, 24)), t + .012 * k, .15 * g * (1.5 if k == 0 else 1), wide * (-1) ** k * min(1, k), send)
def harpe(mx, m, t, r, g=1.0, pan=0.0, send=.6, t60=3.2, bright=.36, body=HARP): mx.add(pluck(H(m), 4.5, r, bright, t60, body=body), t, .26 * g, pan, send)
def kor(mx, c, t, d, r, g=1.0, v='o', a=2.5, rel=3, vib=14, n=3, send=.8): mx.add(nrm(choir([H(x) for x in c.split()], d, r, v, n, a, rel, vib)), t, .16 * g, 0, send)
def hode(d, t60, seed, size=1.8, **k):
    return make_ir(t60, seed, size=size, **k)
def motiv(name, mx, ir, loud=-18, fade=2.0):
    """Korte motiver: ikke sløyfe. Halen må få dø ut, så bufferen er lengre enn musikken."""
    y = circ_filter(mx.render(ir), mul(hp(30, 2), lp(12500, 2), DARK)); save(name, fades(y, .02, fade), loud=loud, peak=-2.5)

# ================================================================== HAVNENE
@snd
def havn_natt():        # polkaen fra Vardhamna, etter at alle har gått hjem
    r = rng_for('havn_natt'); beat = 60 / 70; bar = 3 * beat; s = 8 * bar; mx = Mix(4 * s); air(mx, r, .012, 420)
    mx.dry += drone(mx.n, H('G2'), r, .10) + drone(mx.n, H('D3'), r, .04)
    pr = ['Gm C Gm F Gm C Gm D', 'Gm C Gm F Gm F D Gm', 'Gm C Bb F Gm Bb F D', 'Gm C Bb F Gm Ab Cm Gm']
    for q, (p, mel) in enumerate(zip(pr, (HA, HA2, HB, HB2))):
        for i, c in enumerate(p.split()):
            n = HC[c].split(); b = q * s + i * bar; harpe(mx, n[0], b + .01, r, .95, -.2)
            for bt in (1, 2):
                for m in n[1:]:
                    if r.random() < .8: harpe(mx, m, b + bt * beat + r.normal(0, .015) + .01, r, .38, .3)
        if q != 2:
            for t, d, m, v in parse(mel, beat, q * s)[0]: mx.add(nrm(reed(float(hz(m)), d * .96, r, 1, ((-5, 1), (6, .7)), REED, .1, .3, 26)), t + r.normal(0, .014) + .02, .19 * v, .15, .7)
        else: fiddle(mx, mel, beat, q * s, r, .30, -.3, 1.1, symp=[H(x) for x in ('G4', 'A4', 'D5')], attack=.12, release=.4, bright=.6)
    finish('havn_natt', mx, hode(0, 2.8, 41), DARK, loud=-21)
@snd
def havn_skjelvika():   # fabrikken: alt går i takt, og siste runde har én fot for mye
    r = rng_for('havn_skjelvika'); beat = 60 / 92; bar = 4 * beat; mx = Mix(32 * bar); air(mx, r, .02, 300); mx.dry += drone(mx.n, H('D1') * 1.5, r, .06, 6) + drone(mx.n, H('D2'), r, .12, 8, .2)
    mel = 'D3:2 F3:1 E3:1 | D3:3 C3:1 | D3:2 F3:1 G3:1 | A3:4 | Bb3:2 A3:1 G3:1 | F3:2 E3:2 | D3:1 E3:1 F3:1 C3:1 | D3:4'
    hi = 'A4:4 | A4:3 G4:1 | A4:4 | C5:2 B4:2 | D5:3 C5:1 | A4:4 | G4:2 F4:1 E4:1 | F4:4'
    ch = ['D2 A2 F3', 'C2 G2 E3', 'D2 A2 F3', 'F2 A2 C3', 'Bb1 F2 D3', 'F2 A2 C3', 'G2 Bb2 E3', 'D2 A2 F3']
    for q in range(4):
        t0 = q * 8 * bar
        for b in range(8):
            B = t0 + b * bar
            for k in range(4):                              # støvler på betong, helt like
                mx.add(hit([92, 151, 240], .06, r, .35, .35, 200, 2400), B + k * beat + .01, .15 * (1 if k % 2 == 0 else .75), -.15 + .3 * (k % 2), .5)
                if q == 3: mx.add(hit([96, 160, 250], .06, r, .3, .3, 200, 2400), B + k * beat + .01 + .09, .055, .5, .7)
            mx.add(modal([523, 811, 1377, 2210], [.16, .1, .06, .03], [1, .7, .4, .2], .7, r), B + 3 * beat + .01, .045, .5, 1.1)
            mx.add(nz(.7, lambda f, t: band(f, 2600, .9) * np.exp(-t / .16) * (1 - np.exp(-t / .02)), r), B + 1.5 * beat, .035, -.6, 1)
            orgel(mx, ch[b], B, bar * .94, r, .75 + .15 * (q > 0), a=.08, rel=.2)
            for k in range(8): mx.add(nrm(reed(H(ch[b].split()[0]) * 2, beat * .28, r, 1, ((0, 1),), REED, .02, .06, 22)), B + k * .5 * beat + .01, .09 * (1.3 if k % 4 == 0 else 1), -.3, .3)
        if q: section(mx, mel, beat, t0, r, .40, CELLO, 3, attack=.07, release=.2, bright=.75, vib=8)
        if q >= 2: section(mx, hi, beat, t0, r, .20, VIOLIN, 2, attack=.3, release=.5, bright=.55, pan=.3)
    finish('havn_skjelvika', mx, hode(0, 2.2, 42, 2.2), DARK, loud=-19.5)
@snd
def havn_klokkar():     # koral uten menighet; klokka svarer fra feil sted
    r = rng_for('havn_klokkar'); beat = 60 / 54; mx = Mix(72 * beat); air(mx, r, .015, 380)
    ch = [('A2 E3 C4 A4', 2), ('G2 D3 B3 G4', 2), ('F2 C3 A3 A4', 2), ('E2 E3 B3 G4', 2), ('A2 E3 C4 E4', 2), ('D3 F3 A3 F4', 2), ('E3 G3 B3 E4', 3), ('E3 G#3 B3 E4', 3),
          ('F2 C3 A3 C5', 2), ('C3 E3 G3 C5', 2), ('D3 F3 A3 B4', 2), ('A2 E3 A3 A4', 2), ('Bb2 D3 F3 A4', 2), ('E2 B2 G#3 G#4', 2), ('A2 E3 A3 A4', 6)]
    b = 0
    for q in range(2):
        for i, (c, d) in enumerate(ch):
            orgel(mx, c, b * beat, d * beat * .96, r, 1.15 if q == 0 else .8, a=.3, rel=.8, wide=.35, send=.9)
            if q: kor(mx, ' '.join(c.split()[1:]), b * beat, d * beat * .95, r, .75, 'oe' if i % 2 else 'o', .5, 1.0, 10, 3, 1)
            b += d
    for t, m, g in ((10, 'A3', .10), (31, 'A3', .08), (46, 'A3', .10), (70, 'G#3', .10)): mx.add(bell(H(m) / 2, 9, r, 8, .04, bright=.72), t, g, -.5, 1.4)
    n = mx.n / SR; fiddle(mx, 'E5:3 D5:1 C5:2 | B4:4 -:2 | C5:3 B4:1 A4:2 | G#4:6', beat, 36 * beat, r, .16, .4, 1.4, attack=.3, release=.8, bright=.45, symp=None)
    finish('havn_klokkar', mx, hode(0, 5.5, 43, 3), DARK, loud=-20)
@snd
def havn_flate():       # Taraværet synger. Ingen teller, så takten går som pusten
    r = rng_for('havn_flate'); mx = Mix(86); air(mx, r, .02, 500); mx.dry += drone(mx.n, H('D2'), r, .12, 8, .5) + drone(mx.n, H('A2'), r, .07, 8, .5)
    v = ['D4 F#4 A4 B4 A4', 'A4 G4 F#4 E4 D4', 'D4 E4 G4 A4 C5 A4', 'B4 A4 G4 E4 F#4 D4']; svar = ['D3 A3', 'G3 B3', 'D3 F#3', 'C3 G3', 'A3 E4', 'D3 A3 F#4']
    t = 1.2; k = 0
    while t < 74:
        ph = v[k % 4].split(); D_ = []; u = t
        for i, m in enumerate(ph):
            d = r.uniform(.65, 1.25) * (1.9 if i == len(ph) - 1 else 1); D_.append((u, d, float(midi(m)), 1)); u += d
        for a, d, m, _ in D_:
            y = choir([float(hz(m))], d * 1.02, r, ('a', 'o', 'e', 'o', 'a', 'u')[int(a * 3) % 6], 4 if k % 3 else 2, .14, .35, 20); mx.add(nrm(y), a, .26 if k % 3 else .22, 0, .75)
        kor(mx, svar[k % 6], u - 1.0, 3.6, r, 1.25, 'u' if k % 2 else 'o', .5, 1.4, 12, 3); mx.add(drum(62, r, 1.6, .45, .3, .12), u - 1.0, .20, 0, .6)
        for j in range(3): harpe(mx, ('D3', 'A3', 'D4')[j], u + .5 + .31 * j + r.uniform(0, .1), r, .5, -.4 + .3 * j)
        t = u + r.uniform(2.2, 3.6); k += 1
    finish('havn_flate', mx, hode(0, 2.6, 44, 2), DARK, loud=-19.5)
@snd
def havn_krogh():       # rust, tau og et trekkspill som har stått i sjøen
    r = rng_for('havn_krogh'); beat = 60 / 63; bar = 4 * beat; mx = Mix(20 * bar); air(mx, r, .025, 260); mx.dry += drone(mx.n, H('E2') / 2, r, .12, 9, .6, 1.1) + drone(mx.n, H('E2'), r, .10, 8, .6)
    for t, f in ((3, 61), (17, 73), (29, 55), (44, 82), (58, 61), (69, 69)):                      # skroget synger
        d = 6.5; n = N(d); e = np.sin(np.pi * np.arange(n) / n) ** 1.5; y = sum(np.sin(TAU * np.cumsum(f * k * (1 + .006 * wander(n, .8, r))) / SR + k) * a for k, a in ((1, 1), (2.76, .5), (5.4, .28), (8.9, .12))) * e * (1 + .4 * wander(n, 3, r)); mx.add(nrm(y), t % (mx.n / SR), .10, r.uniform(-.6, .6), 1.2)
    bass = ['E2', 'E2', 'G2', 'A2', 'E2', 'C2', 'B1', 'E2']
    mel = 'E4:1.5 G4:.5 F#4:1 E4:1 | B3:3 -:1 | D4:1.5 E4:.5 G4:1 E4:1 | F#4:3 -:1 | G4:1.5 A4:.5 B4:1 G4:1 | E4:2 C4:2 | D4:1 C4:.5 B3:.5 A#3:1 B3:1 | E4:3 -:1'
    for b in range(20):
        B = b * bar; harpe(mx, bass[b % 8], B + .02, r, 1.2, -.1, t60=2); harpe(mx, bass[b % 8], B + 2.5 * beat + r.normal(0, .02), r, .7, -.1, t60=1.6)
        mx.add(modal([188, 402, 731, 1190], [.3, .22, .12, .06], [1, .6, .5, .3], 1.4, r), B + (1, 3)[b % 2] * beat + r.uniform(0, .06), .05, .55, 1)
    for q in (0, 1):
        for t, d, m, v in parse(mel, beat, (2 + q * 9) * bar)[0]:
            y = nrm(reed(float(hz(m)) * 2 ** (r.normal(-8, 9) / 1200), d * .9, r, 1, ((-14, 1), (11, .9)), REED, .06, .16, 30, .14, breath=.05)); mx.add(y, t + r.normal(0, .02) + .03, .25 * v, .2, .5)
            if q: mx.add(nrm(reed(float(hz(m)) / 2, d * .9, r, 1, ((-6, 1), (9, .8)), REED, .08, .16, 28, .1)), t + .03, .12, .25, .5)
    for i, t in enumerate((13, 38, 64)): mx.add(nrm(creak_(r, 2.2, 9 + 3 * i, 22, [210, 347, 512, 890])), t, .05, .7, 1.1)
    finish('havn_krogh', mx, hode(0, 2.6, 45, 1.8, damp=.5), DARK, loud=-20)
@snd
def havn_null():        # helt nøyaktig: ingen note er et tusendels sekund feil
    r = rng_for('havn_null'); mx = Mix(80); air(mx, r, .008, 900)
    row = ['A4', 'E5', 'B4', 'C#5', 'A4', 'E5', 'B4', 'D5']; low_ = ['A2 E3', 'A2 E3', 'F#2 C#3', 'F#2 C#3', 'D3 A3', 'D3 A3', 'E3 B3', 'E3 B3', 'A2 E3', 'A2 E3']
    for i in range(160):
        s, k = i // 16, i % 8; q = np.random.default_rng(1); m = row[k] if s % 4 != 3 else ['G#4', 'E5', 'B4', 'C#5', 'G#4', 'E5', 'B4', 'E5'][k]
        mx.add(pluck(H(m), 2.6, q, .5, 1.7, body=LANGELEIK, detune=0), i * .5, .15 * (1.25 if k == 0 else 1), -.25 + .5 * (k % 2), .55)
    for i in range(80): mx.add(hit([1850, 3120], .008, np.random.default_rng(2), .08, .15, 1500, 6000), float(i), .030, 0, .4)
    for s in range(10): orgel(mx, low_[s], s * 8.0, 7.7, r, .8, a=.8, rel=.6, cents=(0, 0))
    for t, d, c in ((24, 14, 'A3 B3 E4'), (56, 14, 'G#3 B3 E4')): kor(mx, c, t, d, r, .6, 'u', 5, 5, 0, 2)
    for i in range(4): mx.add(nrm(np.sin(TAU * 440 * T(5)) * np.sin(np.pi * np.arange(N(5)) / N(5)) ** 2), 14 + 20 * i, .035, .3, 1)
    finish('havn_null', mx, hode(0, 3.4, 46, 2.4, damp=.15), DARK, loud=-21)
@snd
def havn_umal():        # Umåløya øver på hovedtemaet. Det er nesten riktig, og litt for pent
    r = rng_for('havn_umal'); beat = 60 / 60; bar = 3 * beat; mx = Mix(24 * bar); air(mx, r, .012, 800); mx.dry += drone(mx.n, H('D3'), r, .06, 6, .3) + drone(mx.n, H('A3'), r, .04, 6, .3)
    A = 'A4:1.5 B4:.5 A4:1 | F#4:2 E4:1 | G4:1.5 A4:.5 G4:1 | E4:2 C#4:1 | F#4:1.5 G4:.5 A4:1 | D5:2 C#5:1 | B4:1 A4:1 G4:1 | A4:2.6 -:.4'
    ch = ['D3 A3 F#4', 'D3 A3 F#4', 'G3 B3 D4', 'A2 E3 C#4', 'D3 A3 F#4', 'B2 F#3 D4', 'G2 D3 B3', 'A2 E3 C#4']
    for q in range(3):
        nt = parse(A, beat, q * 8 * bar)[0]
        for i, (t, d, m, v) in enumerate(nt):
            c = r.normal(0, 4) + (0, 9, 22)[q] * np.sin(i * 1.7); m2 = m + (1 if (q == 1 and i == 9) or (q == 2 and i in (4, 9, 15)) else 0)       # den gjetter feil på samme sted
            y = np.zeros(N(3.5))
            for k, a in ((1, 1), (2, .35), (3.01, .22), (6.2, .06)): y += a * np.exp(-T(3.5) / (1.1 / k ** .6)) * np.sin(TAU * float(hz(m2)) * 2 ** (c / 1200) * k * T(3.5))
            mx.add(fades(nrm(y), .002, .2), t + .01, .30 * v, .15, .8)
            if q == 2 and i % 5 == 3: mx.add(fades(nrm(y[::-1]), .4, .02), t - 1.2, .06, -.6, 1.2)
        for i, c in enumerate(ch): kor(mx, c, (q * 8 + i) * bar, bar * .9, r, .7 + .15 * q, 'a' if q else 'u', .9, 1.3, 6, 2)
        if q: fiddle(mx, A, beat, q * 8 * bar + .06 * q, r, .16, -.4, 1.2, detune=-11 * q, attack=.2, release=.5, bright=.5)
    finish('havn_umal', mx, hode(0, 4.2, 47, 2.6), DARK, loud=-20)

# ================================================================== SJØEN
@snd
def sjo_morgen():       # sola kommer: samme verden som sail_day, men i dur og med plass
    r = rng_for('sjo_morgen'); beat = 60 / 52; S = 8 * beat; mx = Mix(8 * S); air(mx, r, .02, 900); mx.dry += drone(mx.n, H('E2'), r, .08) + drone(mx.n, H('B2'), r, .05)
    ch = ['E2 B2 G#3 F#4', 'C#3 G#3 E4 B4', 'A2 E3 C#4 G#4', 'B2 F#3 D#4 E4', 'E2 B2 G#3 B4', 'F#2 C#3 A3 E4', 'A2 E3 B3 C#4', 'B2 E3 F#3 B3']
    for i, c in enumerate(ch):
        ped(mx, c, i * S, S * .98, r, (.6, .7, .8, .85, 1.05, 1.05, .95, .7)[i], bright=.6)
        f = c.split()
        for b, k in ((0, 0), (1, 1), (2.5, 2), (3.5, 3), (5, 2), (6, 1)):
            if r.random() < .8: harpe(mx, f[k], i * S + b * beat + r.normal(0, .015) + .02, r, .75, (-.4, -.1, .2, .45)[k])
        if i % 2: harpe(mx, 'B5', i * S + 6.5 * beat, r, .25, .5, 1.1)
    fiddle(mx, '-:2 B4:3 C#5:1 G#5/E5:2 | F#5/E5:5 D#5:1 C#5:2 | C#5:3 B4:1 A4:2 G#4:2 | F#4:5 -:3', beat, 2 * S, r, .42, .1, .9, symp=[H(x) for x in ('E4', 'G#4', 'B4', 'E5')], attack=.16, release=.5, bright=.75, glide=.03)
    fiddle(mx, 'E5:3 F#5:1 A5/G#5:4 | F#5:2 E5:2 C#5:4 | B4:3 C#5:1 E5:3 C#5:1 | B4:6 -:2', beat, 4 * S, r, .46, .1, .9, symp=[H(x) for x in ('E4', 'G#4', 'B4', 'E5')], attack=.16, release=.6, bright=.85, glide=.03)
    section(mx, 'G#3:4 B3:4 | A3:4 F#3:4 | E3:4 A3:4 | F#3:6 -:2', beat, 4 * S, r, .24, CELLO, 2, pan=-.3, attack=.35, release=.8)
    finish('sjo_morgen', mx, hode(0, 4.2, 48, 2.3), DARK, loud=-18.5)
@snd
def sjo_kveld():        # lav sol, cello alene
    r = rng_for('sjo_kveld'); beat = 60 / 50; S = 8 * beat; mx = Mix(8 * S); air(mx, r, .02, 420); mx.dry += drone(mx.n, H('B1'), r, .10) + drone(mx.n, H('F#2'), r, .06)
    ch = ['B2 F#3 D4 A4', 'G2 D3 B3 F#4', 'D3 A3 F#4', 'A2 E3 C#4 B4', 'B2 F#3 D4', 'E2 B2 G3 F#4', 'G2 D3 B3 A4', 'F#2 C#3 A#3 E4']
    for i, c in enumerate(ch):
        orgel(mx, c, i * S, S * .96, r, .62, a=1.2, rel=1.4); ped(mx, c, i * S, S * .98, r, .5)
        for b in (0, 3, 5): harpe(mx, c.split()[(b + i) % 3], i * S + b * beat + r.normal(0, .02) + .03, r, .6, r.uniform(-.4, .4))
    for q, m, g in ((1, 'F#3:3 G3:1 B3:4 | A3:3 F#3:1 D3:4 | E3:2 F#3:1 A3:1 C#4:4', .62), (4, 'D4:3 C#4:1 B3:2 F#3:2 | G3:3 A3:1 B3:2 E3:2 | D4/B3:5 A3:1 G3:2 | F#3:5 -:3', .68)):
        nt, _ = parse(m, beat, q * S); a, y = bowed(nt, r, CELLO, attack=.14, release=.5, bright=.8, glide=.04, vib=20); mx.add(nrm(y), a, g, .05, .6)
    mx.add(bell(H('B3'), 7, r, 6, .03, bright=.7), 7 * S + 4 * beat, .06, .5, 1.3)
    finish('sjo_kveld', mx, hode(0, 4.4, 49, 2.4), DARK, loud=-19)
@snd
def sjo_skodde():       # nesten ingenting. Det som er der, kommer fra en annen kant hver gang
    r = rng_for('sjo_skodde'); mx = Mix(88); air(mx, r, .05, 320); mx.dry += drone(mx.n, H('F2'), r, .13, 7, 1.0, 1.7) + drone(mx.n, H('B2'), r, .035, 5, 1.2, 1.8)
    for t, m, p in ((4, 'C5', -.8), (6.2, 'B4', -.7), (15, 'F4', .8), (24, 'E5', .1), (26.6, 'C5', .3), (28.1, 'B4', .4), (39, 'F4', -.6), (47, 'Ab4', .7), (49.3, 'G4', .6), (60, 'C5', -.8), (62.2, 'B4', -.7), (64.7, 'F4', -.5), (77, 'E5', .5)): harpe(mx, m, t, r, .75, p, 1.5, 3.6, .3)
    for t, d, c, v in ((9, 10, 'F3 C4', 'u'), (33, 11, 'F3 B3', 'u'), (54, 9, 'E3 C4', 'o'), (69, 11, 'F3 Ab3 B3', 'u')): kor(mx, c, t, d, r, .75, v, 4, 5, 10, 3, 1.2)
    for t, f in ((19, 87.3), (42, 82.4), (66, 87.3)):                                         # svaret fra et horn som ikke er der
        n = N(5); u = np.arange(n) / n; mx.add(nrm(additive(f * (1 - .02 * u), np.sin(np.pi * u) ** .8, mul(CELLO, lp(500, 2)), r, 12)), t, .10, r.choice([-.7, .7]), 1.7)
    for t, a, b in ((12, 'B5', 'C6'), (52, 'F5', 'E5')):
        n = N(9); u = np.arange(n) / n; mx.add(nrm(additive(hz(midi(a) + (midi(b) - midi(a)) * u ** 2 + .04 * wander(n, 5, r)), np.sin(np.pi * u) ** 2, VIOLIN, r, 8, .5 * np.ones(n), 6000)), t, .028, -.4, 1.5)
    finish('sjo_skodde', mx, hode(0, 6.5, 50, 3, pre=.06, damp=.55), DARK, loud=-22)
@snd
def sjo_storm():        # tunge drag i seksåttedel, som å gå rett mot sjøen
    r = rng_for('sjo_storm'); e = 60 / 168; bar = 6 * e; mx = Mix(40 * bar); mx.dry += drone(mx.n, H('D1') * 1.0, r, .10, 9, .5, 1.0) + drone(mx.n, H('D2'), r, .10, 9, .6)
    ro = ['D2', 'D2', 'F2', 'C2', 'D2', 'Bb1', 'G2', 'A1']; tx = {'D2': 'D3 F3 A3', 'F2': 'C3 F3 Ab3', 'C2': 'C3 Eb3 G3', 'Bb1': 'D3 F3 Bb3', 'G2': 'D3 G3 Bb3', 'A1': 'C#3 E3 Bb3'}
    for b in range(40):
        B = b * bar; m = ro[(b // 2) % 8] if b < 32 else 'D2'; lull = 24 <= b < 28; g = (.62 if b < 8 else .85 if b < 16 else 1.0) * (.45 if lull else 1)
        n = midi(m); lab = lambda k: float(n + k)
        ost = [(B + i * e, e, lab(k), 1.25 if i % 3 == 0 else .8) for i, k in enumerate((0, 7, 12, 3 if m != 'A1' else 4, 12, 7))]
        a, y = ensemble(ost, r, 2, 9, body=CELLO, attack=.03, release=.12, stacc=.8, bright=.85, vib=0, bow=.08, kmax=36, tail=.3); mx.add(nrm(y), max(a, 0), .42 * g, -.2, .35)
        for i, f, q in ((0, 38, 1), (3, 46, .55)): mx.add(drum(f * r.uniform(.98, 1.02), r, 1.5, .34, .7, .3), B + i * e + .01, .50 * g * q, 0, .35)
        if b % 2 == 0: ped(mx, tx[m], B, 2 * bar * .9, r, 1.3 * g, .35, .5, .8, .5)
    for b, mel in ((8, 'A4:9 Bb4:3 | A4:6 F4:6 | G4:9 E4:3 | D4:12'), (16, 'D5:9 Eb5:3 | D5:6 A4:6 | Bb4:6 C5:3 Bb4:3 | A4:12'), (28, 'F5:9 E5:3 | D5:6 C5:6')):
        section(mx, mel, e, b * bar, r, .40, VIOLIN, 4, attack=.18, release=.4, bright=.85, vib=22, pan=.15); section(mx, ' '.join('%s%d:%s' % (x.split(':')[0][:-1], int(x.split(':')[0][-1]) - 1, x.split(':')[1]) if x != '|' else x for x in mel.split()), e, b * bar, r, .26, CELLO, 2, attack=.18, release=.4, pan=-.3)
    finish('sjo_storm', mx, hode(0, 2.6, 51, 2.4), fgain([(30, -7), (60, -4), (110, 0), (500, 1), (2000, 4), (5000, 1), (12000, -6)]), loud=-18)
@snd
def uro():              # legges oppå annen musikk når noe er på vei
    r = rng_for('uro'); L = 36; mx = Mix(L); n = mx.n; air(mx, r, .05, 200)
    for f, g in ((H('D2') / 2, .09), (H('D2'), .12), (H('Eb2') * 1.004, .11), (H('A2') * .985, .06)): mx.dry += drone(n, f, r, g, 9, 1.0, 1.2)
    for m, p in (('D5', -.7), ('Eb5', .7), ('G#5', .2), ('A5', -.3)):                                    # tett klynge ved stolen, puster i sløyfe
        u = np.arange(n) / n; e = (.5 + .5 * np.sin(TAU * (u * r.integers(2, 5) + r.random()))) ** 2 * (1 + .35 * np.sin(TAU * round(8.5 * L) * u)); y = np.zeros(n)
        for k in (1, 2, 3, 4): y += np.sin(TAU * round(H(m) * k * L) * u + 1.5 * wander(n, 1.5, r, True) + k) / k ** .8
        mx.add(nrm(y * e), 0, .085, p, .8)
    for t in (5, 14, 22, 31): mx.add(drum(46, r, 2.6, .7, .3, .05), t, .20, 0, .8)
    finish('uro', mx, hode(0, 4, 52, 2.6), fgain([(30, -4), (60, -2), (120, 0), (4000, 0), (12000, -8)]), loud=-21)

# ================================================================== KORTE MOTIVER
@snd
def aapning():          # en fele alene over sjøen, så hele temaet i ett drag
    r = rng_for('aapning'); beat = 60 / 62; mx = Mix(30); n = mx.n; env = curve([(0, 0), (3, 1), (21, 1), (27, 0), (30, 0)], n, .5); mx.dry += (drone(n, H('D2'), r, .15) + drone(n, H('A2'), r, .09)) * env
    fiddle(mx, 'A4:1.5 B4:.5 A4:1 | F4:2 E4/D4:1 | G4:1.5 A4:.5 G4:1 | E4:2 C4:1 | F4:1 E4:1 D4:1 | C4:1 E4:1 G4:1 | F4/E4:1.5 F4:.5 E4:1 | D4:4', beat, .8, r, .55, .1, .8, attack=.12, release=.7, bright=.75)
    for i, c in enumerate(('D3 A3 F4', 'C3 G3 E4', 'Bb2 F3 D4', 'A2 E3 C#4')): ped(mx, c, .8 + (i + 4 if i < 3 else 6.99) * 3 * beat - (0 if i < 3 else 1.5 * beat), 3 * beat * (.95 if i < 3 else .45), r, .8, .8, 1)
    e = .8 + 21 * beat; ped(mx, 'D2 A2 D3 F3 A3', e, 3.5, r, 1.0, .5, 3); mx.add(bell(H('D3'), 8, r, 7, .05, bright=.78), e, .16, .3, 1.1)
    motiv('aapning', mx, hode(0, 4, 53, 2.2), fade=3)
@snd
def soloppgang():
    r = rng_for('soloppgang'); mx = Mix(24)
    ped(mx, 'E2 B2 E3', .1, 8, r, .9, 3.5, 3); ped(mx, 'A2 E3 C#4 G#4', 5.5, 5, r, 1, 2, 3); ped(mx, 'E2 B2 G#3 B3 E4', 10, 5.5, r, 1.25, 1.6, 4, .75)
    for k, m in enumerate(('E3', 'B3', 'E4', 'G#4', 'B4', 'E5', 'G#5')): harpe(mx, m, 9.9 + .11 * k, r, .8, -.45 + .15 * k)
    fiddle(mx, 'B4:3 C#5:1 E5:3 G#5/F#5:1 B5/G#5:6', .85, 5.2, r, .46, .1, .9, symp=[H(x) for x in ('E4', 'G#4', 'B4')], attack=.3, release=1.2, bright=.8); kor(mx, 'E3 B3 G#4', 10, 5, r, .8, 'a', 2, 4)
    motiv('soloppgang', mx, hode(0, 4.6, 54, 2.4), fade=4)
@snd
def kveld():
    r = rng_for('kveld'); mx = Mix(17); orgel(mx, 'B2 F#3 D4', .1, 4, r, .9, a=1); orgel(mx, 'G2 D3 B3', 4, 3.4, r, .9, a=.6); orgel(mx, 'F#2 C#3 F#3', 7.3, 4, r, .9, a=.6, rel=2)
    nt, _ = parse('F#4:2 E4:1 D4:3 | B3:2 A3:1 C#4:5', .8, 1.2); a, y = bowed(nt, r, CELLO, attack=.2, release=.9, bright=.7, vib=18); mx.add(nrm(y), a, .45, 0, .8); mx.add(bell(H('F#3'), 7, r, 6, .03, bright=.7), 7.4, .10, .4, 1.3)
    motiv('kveld', mx, hode(0, 4, 55, 2.2), loud=-20, fade=3)
@snd
def ankomst():          # lyset fra havna: tre toner og ei klokke
    r = rng_for('ankomst'); mx = Mix(11); mx.add(bell(H('G3'), 7, r, 5, .06, bright=.75), .1, .14, -.3, 1)
    for t, m, d in ((.7, 'D4', .5), (1.2, 'G4', .5), (1.7, 'Bb4', 1.0), (2.7, 'A4', .45), (3.15, 'G4', 2.4)): mx.add(nrm(reed(H(m), d, r, 1, ((-6, 1), (6, .8)), REED, .07, .4, 28)), t, .30, .15, .7)
    orgel(mx, 'G2 D3 Bb3', .6, 2.0, r, .9, a=.3); orgel(mx, 'G2 D3 B3', 3.1, 2.4, r, 1, a=.25, rel=1.2)
    motiv('ankomst', mx, hode(0, 2.8, 56, 1.8), loud=-20)
@snd
def sovn():
    r = rng_for('sovn'); beat = .92; mx = Mix(17); mx.dry += drone(mx.n, H('D3'), r, .05, 5) * curve([(0, 0), (2, 1), (10, 1), (15, 0), (17, 0)], mx.n, .4)
    for t, d, m, v in parse('A4:1.5 B4:.5 A4:1 | F4:2 D4:1 | G4:1 E4:1 C4:1 | D4:4', beat, .5)[0]: mx.add(pluck(float(hz(m)), 4.5, r, .3, 3.5, body=HARP), t + r.normal(0, .02), .34, .1, .9)
    for i, c in enumerate(('D3 A3', 'Bb2 F3', 'C3 G3', 'D3 A3 F4')): kor(mx, c, .4 + i * 3 * beat, 3 * beat, r, .8, 'u', .8, 1.6, 10, 3)
    motiv('sovn', mx, hode(0, 4.2, 57, 2.2), loud=-22, fade=4)
@snd
def mareritt():         # vuggevisa, men noen teller med
    r = rng_for('mareritt'); beat = .92; mx = Mix(17); mx.dry += (drone(mx.n, H('D2'), r, .12, 8, .9) + drone(mx.n, H('Eb2'), r, .09, 8, .9)) * curve([(0, 0), (4, 1), (11, 1), (14, 0), (17, 0)], mx.n, .4)
    for i, (t, d, m, v) in enumerate(parse('A4:1.5 B4:.5 A4:1 | F4:2 D4:1 | Ab4:1 E4:1 C#4:1 | Eb4:4', beat, .5)[0]): mx.add(pluck(float(hz(m)) * 2 ** (-6 * i / 1200), 4.5, r, .3, 3, body=HARP), t, .32, .1, 1)
    for k in range(5): mx.add(hit([112, 188, 305], .06, r, .5, .3, 150, 1500), 1 + 2.4 * k, .10 + .02 * k, -.4, 1)
    kor(mx, 'D3 Eb3 A3', 5, 6, r, .9, 'u', 3, 3, 30)
    motiv('mareritt', mx, hode(0, 4.5, 58, 2.6), loud=-21, fade=3)
@snd
def vakkert():          # noe fint skjer
    r = rng_for('vakkert'); mx = Mix(13); ped(mx, 'D3 A3 E4 F#4', .1, 5, r, .9, 2.2, 3.5, .5)
    for k, m in enumerate(('D4', 'A4', 'E5', 'F#5', 'A5', 'E6')): harpe(mx, m, .5 + .34 * k + .05 * k * k, r, .75 - .07 * k, -.5 + .2 * k, 1.1)
    kor(mx, 'D4 A4', 1.5, 3.5, r, .5, 'u', 2, 3.5); motiv('vakkert', mx, hode(0, 5, 59, 2.6), loud=-22, fade=3)
@snd
def galt():             # noe er litt feil
    r = rng_for('galt'); mx = Mix(12); n = N(7); u = np.arange(n) / n
    for m, p, b in (('E3', -.4, -.6), ('F3', .4, .1), ('B3', 0, .5)): mx.add(nrm(additive(hz(midi(m) + b * u ** 2 + .03 * wander(n, 4, r)), np.sin(np.pi * u ** .7) ** 1.5, CELLO, r, 20, .55 * np.ones(n))), .1, .17, p, .9)
    harpe(mx, 'B4', .3, r, .7, -.3, 1.2); harpe(mx, 'C5', 1.5, r, .6, .3, 1.3); mx.add(drum(52, r, 2.6, .6, .3, .04), .1, .25, 0, .8)
    motiv('galt', mx, hode(0, 4.6, 60, 2.8), loud=-22, fade=3)

# ================================================================== LYDBILDE (sløyfer)
def stereo(n, r, g, c=0.0):
    a = [circ_filter(noise(n, r), g) for _ in range(2)]; return np.stack([a[0], a[1] * (1 - c) + a[0] * c])
def puls(n, r, rate, lo, p=2.0): w = wander(n, rate, r, True); w = (w - w.min()) / (w.max() - w.min()); return lo + (1 - lo) * w ** p
def drypp_i(s, r, L, k, f0, f1, d0, d1, g=1.0):
    for _ in range(k):
        t, p = r.uniform(0, L), r.uniform(.1, .9) * np.pi / 2; b = bubble(np.exp(r.uniform(np.log(f0), np.log(f1))), r.uniform(d0, d1), r.uniform(.3, 1.2)) * g * r.uniform(.2, 1) ** 1.5
        cput(s[0], b, t, np.cos(p)); cput(s[1], b, t, np.sin(p))
@snd
def kai():              # vann mot påler, en fender og tau
    r = rng_for('kai'); L = 27; n = N(L); s = np.zeros((2, n))
    for _ in range(34):
        t, p, d = r.uniform(0, L), r.uniform(.15, .85) * np.pi / 2, r.uniform(.35, .9); f = r.uniform(420, 900); y = nz(d, lambda q, u: band(q, f * (1 + .8 * u / d), .7) * np.sin(np.pi * np.clip(u / d, 0, 1)) ** 1.5, r); y = y / y.std() * r.uniform(.25, .8); cput(s[0], y, t, np.cos(p)); cput(s[1], y, t, np.sin(p))
    drypp_i(s, r, L, 240, 380, 1500, .008, .03, 2.2)
    for t in (4.2, 12.9, 21.1): y = nrm(creak_(r, 1.3, 14, 26, [330, 520, 840])) * 2.4; cput(s[0], y, t, .5); cput(s[1], y, t, .3)
    for t in (8, 17.6, 24): cput(s[1], hit([74, 131, 205], .09, r, .5, .1, 100, 700) * 1.5, t, .8); cput(s[0], hit([74, 131, 205], .09, r, .5, .1, 100, 700) * 1.5, t, .4)
    q = stereo(n, r, bp(520, .8)); s += .10 * q / q.std() * s.std() * 3 * puls(n, r, .4, .4); save('kai', s, loud=-25, loop=True, roll=True)
@snd
def brenning():         # dønning som bryter på land og drar seg tilbake over stein
    r = rng_for('brenning'); L = 32; n = N(L); s = np.zeros((2, n))
    for i, t in enumerate((0, 7.4, 14.1, 21.9, 27.2)):
        d = 7.0; g = r.uniform(.7, 1); p = r.uniform(.3, .7) * np.pi / 2
        slag = nz(d, lambda f, u: band(f, 240 + 900 * np.exp(-((u - 1.6) / .7) ** 2), 1.5) * np.clip(u / 1.5, 0, 1) ** 2.2 * np.exp(-np.maximum(u - 1.6, 0) / 1.0), r); sus = nz(d, lambda f, u: band(f, 2900 - 220 * u, 1.0) * np.clip((u - 1.4) / .6, 0, 1) * np.exp(-np.maximum(u - 2, 0) / 1.5), r)
        y = slag / slag.std() + .42 * sus / sus.std(); q = nz(d, lambda f, u: band(f, 2900 - 220 * u, 1.0) * np.clip((u - 1.4) / .6, 0, 1) * np.exp(-np.maximum(u - 2, 0) / 1.5), r)
        cput(s[0], y, t, g * np.cos(p)); cput(s[1], y + .2 * q / q.std(), t, g * np.sin(p))
        for _ in range(26): c = hit([r.uniform(700, 1900), r.uniform(2000, 3500)], .008, r, .06, .2, 1200, 6000); k = r.integers(2); cput(s[k], c, t + 3 + r.exponential(.9), r.uniform(.2, .8))
    b = stereo(n, r, mul(bp(210, .7), hp(50, 2)), .3); s += .30 * b / b.std() * puls(n, r, .2, .5); save('brenning', s, loud=-24, loop=True, roll=True)
@snd
def furu():             # vind i bar
    r = rng_for('furu'); L = 30; n = N(L); g = puls(n, r, .22, .12, 1.6); a = at(g)
    y = np.stack([tvshape(noise(n, r), lambda f, t: band(f, 700 + 900 * a(t), .95) * a(t) + .12 * band(f, 3800, .8) * a(t) ** 2, True) for _ in range(2)]); save('furu', y, loud=-25, loop=True, roll=True)
@snd
def lyng():             # tørt gress og lyng
    r = rng_for('lyng'); L = 26; n = N(L); g = puls(n, r, .5, .06, 2.4); y = stereo(n, r, mul(hp(1900, 2), lp(7000, 2))) * g * (1 + .5 * np.abs(wander(n, 9, r, True))); w = stereo(n, r, bp(380, .7), .4) * puls(n, r, .2, .3); save('lyng', y / y.std() + .45 * w / w.std(), loud=-28, loop=True, roll=True)
@snd
def skrog():            # sjøen langs skutesida når det går framover
    r = rng_for('skrog'); L = 24; n = N(L); y = stereo(n, r, mul(bp(620, .55), hp(120, 2)), .25) * puls(n, r, 1.1, .35, 1.4); s = y / y.std() * .5; z = np.zeros((2, n)); drypp_i(z, r, L, 420, 300, 1700, .006, .022, 1.6)
    k = stereo(n, r, mul(hp(2200, 2), lp(6000, 2)), 0) * puls(n, r, 1.6, .0, 3); save('skrog', s + z / z.std() * .25 + .22 * k / k.std(), loud=-24, loop=True, roll=True)
@snd
def rigg():             # vind i stag og antenne. Den synger bare i sterk vind
    r = rng_for('rigg'); L = 30; n = N(L); w = puls(n, r, .3, .1, 1.5); y = np.zeros((2, n))
    for k, (f, q) in enumerate(((410, 40), (547, 50), (735, 45), (1120, 60))):
        a = at(w); z = tvshape(noise(n, r), lambda ff, t: 1 / np.sqrt(1 + (q * (np.maximum(ff, 1) / (f * (.94 + .12 * a(t))) - f * (.94 + .12 * a(t)) / np.maximum(ff, 1))) ** 2) * a(t) ** (1.5 + k * .4), True, 2048); p = (.2, .8, .4, .65)[k] * np.pi / 2; z = z / z.std() / (k + 1.2); y += np.stack([z * np.cos(p), z * np.sin(p)])
    b = stereo(n, r, bp(900, .6)) * w ** 2; y += .5 * b / b.std()
    for _ in range(12): t = r.uniform(0, L); cput(y[r.integers(2)], modal([880, 1410, 2300], [.05, .03, .02], [1, .5, .3], .3, r), t, r.uniform(.6, 1.6))       # fall mot mast
    save('rigg', y, loud=-26, loop=True, roll=True)
@snd
def fabrikk():          # hermetikkfabrikken gjennom veggene
    r = rng_for('fabrikk'); L = 16; n = N(L); u = np.arange(n) / n; y = sum(np.sin(TAU * round(f * L) * u + i) * a for i, (f, a) in enumerate(((49, 1), (98.5, .5), (147, .25), (196, .12)))) * (1 + .25 * np.sin(TAU * 32 * u)); w = circ_filter(noise(n, r), bp(330, .9)) * (.6 + .4 * np.sin(TAU * 32 * u) ** 2); y = y / y.std() * .7 + .5 * w / w.std()
    for i in range(16): cput(y, hit([310, 540, 980], .05, r, .35, .4, 300, 2500) * 1.8, i + .02, 1 if i % 4 else 1.4); cput(y, nz(.3, lambda f, t: band(f, 2400, .8) * np.exp(-t / .07), r) * 1.2, i + .5)
    save('fabrikk', circ_filter(y, lp(1500, 1)), loud=-27, loop=True, roll=True)
@snd
def tare():             # tareskogen: klukk, gurgl og blader som gnis
    r = rng_for('tare'); L = 25; n = N(L); s = np.zeros((2, n)); drypp_i(s, r, L, 170, 180, 700, .018, .06, 3)
    for _ in range(12):
        t, f = r.uniform(0, L), r.uniform(150, 330); k = r.integers(2)
        for i in range(r.integers(3, 8)): cput(s[k], bubble(f * (1 + .06 * i), .035, .8), t + i * r.uniform(.05, .09), 1.6)
    y = stereo(n, r, mul(bp(1300, .7), hp(400, 1))) * puls(n, r, .5, .05, 2.2); save('tare', s / s.std() * .7 + .4 * y / y.std(), loud=-27, loop=True, roll=True)

# ================================================================== ØYEBLIKK
def rom(y, wet=.4, t=2.6, **k): return verb(y, wet, t, **k)
for i in range(1, 4):
    def _tau(i=i): r = rng_for(f'tau{i}'); save(f'tau{i}', rom(creak_(r, (1.5, 2.1, 1.2)[i - 1], (11, 7, 17)[i - 1], (24, 15, 31)[i - 1], [(290, 460, 760), (240, 390, 610), (350, 560, 900)][i - 1]), .12, .7), peak=-7)
    D[f'tau{i}'] = _tau
    def _kast(i=i):
        r = rng_for(f'kast{i}'); d = (4.6, 5.4, 3.8)[i - 1]; y = np.stack([nz(d, lambda f, t: band(f, 260 + 620 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2, .8) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6 + .25 * band(f, 1500, .5) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 4, r) for _ in range(2)]); save(f'kast{i}', y, peak=-7)
    D[f'kast{i}'] = _kast
@snd
def lom():              # smålom over vannet ved kvelden
    r = rng_for('lom'); y = np.zeros(N(6))
    for t, d, a, b, c in ((.1, 1.5, 560, 860, 640), (2.0, 1.9, 600, 1010, 600)):
        n = N(d); u = np.arange(n) / n; f = np.interp(u, [0, .3, .65, 1], [a, b, b * .97, c]) * (1 + .006 * np.sin(TAU * 7 * u * d)); e = np.sin(np.pi * u) ** .6; put(y, additive(f, e, fgain([(300, -6), (700, 0), (1600, -8), (3000, -22), (6000, -45)]), r, 7), t)
    save('lom', rom(y, .9, 4.5), peak=-7)
@snd
def ugle():
    r = rng_for('ugle'); y = np.zeros(N(5))
    for t, d, f in ((.1, .55, 370), (1.5, .16, 352), (1.75, .16, 360), (2.0, 1.1, 372)):
        n = N(d); u = np.arange(n) / n; put(y, additive(f * (1 + .02 * np.sin(np.pi * u)) * (1 + .012 * np.sin(TAU * 9 * u * d) * (d > .8)), np.sin(np.pi * u) ** .5, lp(700, 2), r, 4) + .1 * filt(noise(n, r), bp(f, 5)) * np.sin(np.pi * u), t)
    save('ugle', rom(y, .7, 3), peak=-8)
@snd
def gjess():            # trekk som går over
    r = rng_for('gjess'); d = 9; y = np.zeros(N(d))
    for _ in range(46):
        t = r.triangular(.1, 4.5, 8.4); q = r.uniform(.14, .26); n = N(q); u = np.arange(n) / n; f0 = r.choice([410, 455, 520]) * r.uniform(.96, 1.04); f = f0 * np.interp(u, [0, .35, 1], [.85, 1.25, 1.05]); put(y, additive(f, np.sin(np.pi * u) ** .7, formants((900, 1500, 2600)), r, 16), t, np.exp(-((t - 4.5) / 2.6) ** 2) * r.uniform(.4, 1))
    save('gjess', rom(filt(y, lp(3500, 1)), .6, 3.2), peak=-8)
@snd
def fjernsang():        # noen synger på land. Ordene når ikke fram
    r = rng_for('fjernsang'); y = np.zeros(N(13))
    for t, d, m, v in parse('D4:1.4 F#4:.8 A4:1.6 B4:.7 A4:2 | G4:.9 E4:1.2 F#4:.7 D4:2.6', .95, .3)[0]: put(y, choir([float(hz(m)), float(hz(m)) / 2], d, r, r.choice(['a', 'o', 'e']), 3, .15, .35, 24).mean(0), t)
    save('fjernsang', filt(rom(y, 1.4, 5), mul(hp(220, 2), lp(1500, 2))), peak=-7)
@snd
def aarer():            # fire åretak. Så et femte, uten tollepinne
    r = rng_for('aarer'); y = np.zeros(N(13.5))
    for i in range(5):
        t = .3 + 2.35 * i + (1.1 if i == 4 else 0); g = 1 if i < 4 else .8
        if i < 4: put(y, creak_(r, .8, 16, 30, [310, 520, 860]) * .5, t); put(y, hit([210, 380, 640], .035, r, .3, .3, 200, 2000), t + .78, .45)
        a = nz(1.1, lambda f, u: band(f, 700 + 500 * u, .8) * np.sin(np.pi * np.clip(u / 1.0, 0, 1)) ** 1.4, r); put(y, a / a.std() * .1, t + .25, g)
        for _ in range(9): put(y, bubble(r.uniform(700, 1900), .014, .8), t + 1.3 + r.exponential(.25), .12 * r.uniform(.3, 1))
    save('aarer', rom(filt(y, lp(3800, 1)), .55, 2.4), peak=-6)
@snd
def bank_kjol():        # tre dunk nedenfra, saktere og saktere
    r = rng_for('bank_kjol'); y = np.zeros(N(6))
    for t, g in ((.05, .8), (1.15, .9), (2.75, 1)): put(y, hit([82, 137, 221, 348], .13, r, 1.4, .25, 80, 900), t, g); put(y, creak_(r, .5, 18, 30, [190, 330]) * .12, t + .1)
    save('bank_kjol', rom(filt(y, lp(1300, 2)), .5, 2.4), peak=-3)
@snd
def klokke_dyp():       # klokka under vannet ved Klokkarøya
    r = rng_for('klokke_dyp'); y = np.zeros(N(16))
    for t in (.1, 4.6, 9.1): put(y, bell(73, 7, r, 8, .15, bright=.8, warble=2.2), t); 
    y = filt(rom(y, .9, 5), mul(lp(760, 2), hp(40, 2)));  y = y * (1 + .18 * wander(len(y), 1.4, r)); save('klokke_dyp', y, peak=-4)
@snd
def boyeklokke():
    r = rng_for('boyeklokke'); y = np.zeros(N(8))
    for t, g in ((.05, 1), (.9, .4), (2.6, .8), (3.2, .3), (4.9, .6)): put(y, bell(392, 3.2, r, 2.6, .2, bright=.85), t, g)
    save('boyeklokke', rom(filt(y, lp(3000, 1)), .4, 2.5), peak=-8)
@snd
def sild():             # stim som koker i overflata
    r = rng_for('sild'); d = 7; y = np.zeros(N(d))
    for _ in range(330): t = r.triangular(0, 2.6, 6.4); put(y, nz(.09, lambda f, u: band(f, r.uniform(2200, 5000), .7) * np.exp(-u / .02), r), t, r.uniform(.2, 1)); 
    for _ in range(150): put(y, bubble(r.uniform(900, 3000), .008, .6), r.triangular(0, 2.6, 6.4), r.uniform(.05, .3))
    save('sild', rom(y, .15, .8), peak=-9)
for i in (1, 2):
    def _vak(i=i): r = rng_for(f'vak{i}'); save(f'vak{i}', rom(splash_(r, .9, (.45, .6)[i - 1]), .2, 1.2), peak=-9)
    D[f'vak{i}'] = _vak
@snd
def stjerne():
    r = rng_for('stjerne'); n = N(2.6); u = np.arange(n) / n; y = nz(2.6, lambda f, t: band(f, 7200 - 2300 * t, .28) * np.sin(np.pi * np.clip(t / 2, 0, 1)) ** 2, r); y = y / y.std() * .3
    for k, m in enumerate(('E7', 'B6', 'G#6', 'E6')): put(y, np.sin(TAU * H(m) * T(1.6)) * np.exp(-T(1.6) / .35), .15 + .16 * k, .35)
    save('stjerne', rom(y, .7, 3), peak=-12)
@snd
def druknet():          # du går under
    r = rng_for('druknet'); d = 6; n = N(d); t = np.arange(n) / SR; y = 1.3 * splash_(r, 1.6, 2.2); y = np.append(y, np.zeros(n - len(y))); m = nz(d, lambda f, u: band(f, 210 * np.exp(-u / 5) + 60, 1.1) * np.clip(u / .5, 0, 1) * np.exp(-u / 3), r); y = y * np.exp(-t / .5) + m / m.std() * .22
    for _ in range(60): q = r.exponential(1.1) + .3; put(y, bubble(r.uniform(140, 620), r.uniform(.02, .07), 1), q, .35 * np.exp(-q / 2.5))
    for q in (1.2, 2.5, 4.1): put(y, drum(44, r, .7, .12, .5, .05), q, .5); put(y, drum(40, r, .7, .1, .5, .05), q + .25, .35)
    save('druknet', y, peak=-4)
@snd
def tau_kast():         # fortøyning: trosse i dekk, slag om pullerten, skroget mot fender
    r = rng_for('tau_kast'); y = np.zeros(N(3.2)); put(y, hit([130, 220, 390], .05, r, .4, .8, 200, 2500), .05, .8)
    for k in range(3): z = nz(.35, lambda f, t: band(f, 1500, .8) * np.sin(np.pi * np.clip(t / .3, 0, 1)), r); put(y, z / z.std() * .12, .6 + .38 * k)
    put(y, creak_(r, 1.0, 12, 26, [260, 430, 700]) * .5, 1.7); put(y, hit([64, 118, 190], .12, r, .7, .15, 80, 800), 1.6, .9); save('tau_kast', rom(y, .2, 1), peak=-6)
@snd
def gren():             # noe brekker inne mellom trærne
    r = rng_for('gren'); y = np.zeros(N(1.6))
    for t, g in ((0, .5), (.05, 1), (.33, .3)): put(y, hit([620, 1240, 2100], .012, r, .15, 1.2, 700, 7000), t, g)
    save('gren', rom(y, .5, 2), peak=-7)

if __name__ == '__main__':
    if sys.argv[1:] == ['--alle']:
        from concurrent.futures import ThreadPoolExecutor
        ids = sorted(D, key=lambda k: k.startswith(('havn', 'sjo', 'uro')), reverse=True)
        def en(k): p = subprocess.run([sys.executable, __file__, k], capture_output=True, text=True); print(p.stdout.split('\n')[0] if p.returncode == 0 else f'FEIL {k}\n{p.stderr[-900:]}', flush=True)
        with ThreadPoolExecutor(4) as ex: list(ex.map(en, ids))
    else: run(D, sys.argv[1:])
