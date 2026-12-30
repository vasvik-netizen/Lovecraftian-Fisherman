"""Monstrene fra djupet og mørket: draug, agn og lokker, sluk, klynger, blindhval, landmåler, gast, hånd og merkestein.
Kjøres av creatures.py. Lyse kropper og litt glød, så de kan sees om natta."""
from kit_creatures import *
from kit_creatures import _p
def rnd(a, b): return random.uniform(a, b)

# ------------------------------------------------------------------ draug
def draug():
    """Halv båt, rodd av en som ikke har hode å snakke om. Han sitter med ryggen mot farten, som roere gjør."""
    W, WD, IN = '#8d7a66', '#4a3f38', '#665648'; S, SD, K = '#c6cfbd', '#7f8d82', '#6c7a56'; O = '#b09a68'
    b = Part('Draug'); t = Part('Body', (0, .55, .55), 'Draug'); h = Part('Head', (0, 1.62, .42), 'Body')
    aL = Part('ArmL', (-.27, 1.42, .50), 'Body'); aR = Part('ArmR', (.27, 1.42, .50), 'Body')
    # skroget: hel hekk, avrevet foran (-Z)
    st = [(-.9, 1.02, .62, .0), (0, 1.08, .66, .0), (1.0, 1.02, .70, .02), (2.0, .80, .80, .08), (2.9, .38, .98, .22), (3.35, .06, 1.18, .42)]
    prof = lambda z, w, top, bot, k=1.0: [V((s*w*k*x, lerp(bot, top, y)-.18, z+(rnd(-.45, .35) if z < -.8 else 0))) for s, x, y in ((-1, 1, 1), (-1, .92, .55), (-1, .55, .16), (1, 0, 0), (1, .55, .16), (1, .92, .55), (1, 1, 1))]
    rows = [prof(*q) for q in st]
    b.sheet(rows, lambda q: V((-math.copysign(.055, q.x) if abs(q.x) > .02 else 0, .055, 0)), lambda p: mix(mix(W, WD, smooth(.35, -.2, p[1])+.6*nz(p, 2)), '#4c5a3f', max(0, nz(p, 1.5, 4))*1.4))
    for z, w in ((.95, .98), (-.25, 1.02), (2.15, .66)): b.box((0, .30, z), (w*2, .06, .28), IN)
    for i, (z, x) in enumerate(((-.9, 1.0), (0, 1.08), (1.0, 1.02), (2.0, .8))):      # spanter, de fremste stikker ut i lufta
        for s in (-1, 1):
            if i == 0: b.tube([(s*.45, -.05, -.8), (s*.95, .25, -1.3), (s*1.05, .75, -1.75)], [.05, .045, .02], WD, n=4)
            else: b.tube([(s*x*.5, .0, z), (s*x*.88, .22, z), (s*x*.95, .50, z)], .035, WD, n=4)
    for x, l in ((-.7, 1.1), (-.3, .6), (.15, 1.3), (.62, .8)): b.spike((x, -.08+abs(x)*.3, -.7), (x*1.1, -.05+abs(x)*.35, -.9-l), .075, W, c2=WD)
    for z, s in ((1.5, 1), (.3, -1), (2.5, -1)): b.tube([(s*.95*(1-.12*z), .52, z), (s*1.08*(1-.12*z), .1, z+.1), (s*1.0*(1-.12*z), -.4, z+.22)], [(.09, .02), (.07, .02), 0], K, n=4, tip=True)
    # likelys på en stang i hekken
    b.tube([(.10, .55, 3.0), (.04, 1.5, 3.12), (.10, 2.25, 2.95), (.02, 2.42, 2.70)], [.04, .034, .028, .02], WD, n=5)
    b.tube([(.02, 2.42, 2.70), (.02, 2.26, 2.68)], .010, '#8b8064', n=3); b.blob((.02, 2.12, 2.68), (.10, .15, .10), '#cfe6ac', mat=1, seg=6, rings=4, jit=0)
    for k in range(4): a = k*pi/2+.4; b.tube([(.02+sin(a)*.12, 1.94, 2.68+cos(a)*.12), (.02+sin(a)*.13, 2.12, 2.68+cos(a)*.13), (.02, 2.30, 2.68)], .010, '#2a2622', n=3)
    # kroppen: oljehyre, krum, hode av tare
    t.loft([ringy(.32, .25, .24, .24, cz=.55, n=9), ringy(.62, .24, .20, .22, cz=.58, n=9), ringy(1.0, .29, .20, .24, cz=.60, n=9), ringy(1.32, .34, .20, .24, cz=.52, n=9), ringy(1.50, .26, .17, .19, cz=.45, n=9), ringy(1.60, .10, .10, .10, cz=.42, n=9)], lambda p: mix(mix(O, '#4a4a38', .5+nz(p, 5)), '#2b2d28', .8*smooth(.9, .3, p[1])))
    for s in (-1, 1): t.tube([(s*.14, .42, .62), (s*.20, .56, 1.08), (s*.19, .10, 1.32)], [.13, .115, .10], ['#3c4240', '#4a504b', '#23282a'], n=7)
    for i in range(5):
        a = -1.0+i*.5; t.tube([(sin(a)*.27, 1.52, .47-cos(a)*.16), (sin(a)*.37, 1.15, .50-cos(a)*.28), (sin(a)*.40, .7-rnd(0, .2), .55-cos(a)*.30)], [(.05, .015), (.04, .012), 0], [K, sh(K, 1.3), K], n=4, tip=True)
    h.tube([(0, 1.58, .42), (0, 1.72, .40)], [.09, .08], SD, n=6)
    h.loft([ringy(1.66, .10, .11, .12, cz=.40, n=9), ringy(1.76, .155, .17, .16, cz=.39, n=9), ringy(1.90, .165, .16, .17, cz=.40, n=9), ringy(2.02, .12, .11, .13, cz=.41, n=9), ringy(2.08, .03, .03, .03, cz=.42, n=9)], lambda p: mix(S, SD, .5+nz(p, 9)))
    h.card([(-.10, 1.86, .565), (.10, 1.86, .565), (.075, 1.70, .575), (0, 1.62, .56), (-.075, 1.70, .575)], '#0c0d0c', both=True, jit=0)   # munnen, vendt mot hekken
    for s in (-1, 1): h.blob((s*.065, 1.925, .545), (.028, .022, .02), '#c4dca0', mat=1, seg=6, rings=3, jit=0)
    for i in range(17):
        a = i*2*pi/17+rnd(-.1, .1); L = rnd(.35, .95); f = .55 if cos(a) < -.75 else 1
        h.tube([(sin(a)*.05, 2.09, .41-cos(a)*.05), (sin(a)*.19, 1.98, .40-cos(a)*.19), (sin(a)*.22, 1.98-L*.5*f, .40-cos(a)*.23), (sin(a)*.20+rnd(-.05, .05), 1.98-L*f, .40-cos(a)*.24)], [(.035, .012), (.045, .012), (.035, .010), 0], [K, sh(K, 1.35), sh(K, 1.1), sh(K, .8)], n=4, tip=True, cap0=False)
    for a, s in ((aL, -1), (aR, 1)):
        q = lambda x, y, z: V((s*x, y, z))
        a.tube([q(.27, 1.42, .50), q(.40, 1.16, .74), q(.42, 1.0, 1.12)], [.095, .085, .07], [O, sh(O, .85), sh(O, .6)], n=7)
        a.blob(q(.42, .99, 1.18), (.06, .055, .08), S, seg=6, rings=3)
        a.tube([q(.36, .99, 1.24), q(1.05, .62, .72), q(2.35, .02, -.25), q(2.9, -.24, -.65)], [.028, .032, .032, .03], ['#6c5c4a', W, W, WD], n=5)
        a.loft([[q(2.85, -.16, -.62), q(2.88, -.20, -.58), q(2.86, -.32, -.62), q(2.83, -.28, -.66)], [q(3.5, -.34, -1.10), q(3.52, -.40, -1.06), q(3.44, -.62, -1.08), q(3.42, -.56, -1.12)]], [W, sh(W, .8)])
    build('draug', [b, t, h, aL, aR], ao=.4, lo=.36, var=.22, vs=6)

# ------------------------------------------------------------------ agn: den som roper om hjelp
def agn():
    S, C_ = '#b6b8a4', '#6c5a48'; b = Part('Agn'); h = Part('Head', (0, .78, 0), 'Agn'); aR = Part('ArmR', (.24, .58, 0), 'Agn'); aL = Part('ArmL', (-.24, .58, 0), 'Agn')
    b.loft([ringy(-.9, .05, .05, n=8), ringy(-.4, .16, .12, n=8), ringy(.1, .24, .15, n=8), ringy(.5, .29, .15, n=8), ringy(.68, .13, .10, n=8)], lambda p: mix(C_, '#2c2a28', .4+nz(p, 5)+.5*smooth(.2, -.6, p[1])))
    b.tube([(0, -.8, .02), (.10, -1.8, .3), (-.1, -3.4, .9), (.1, -6.5, 1.4), (0, -9, 1.2)], [.06, .07, .11, .17, .24], ['#8d8576', '#9a8f7f', '#7a6a62', '#5b4d4c', '#3d3438'], n=5)
    h.blob((0, .90, 0), (.115, .15, .13), lambda p: mix(S, '#7b7a6b', .3+nz(p, 8)), seg=9, rings=6)
    h.blob((0, .98, .025), (.125, .10, .13), '#2c2521', seg=8, rings=4)
    # et ansikt som er gjort omtrent: bare groper
    for s in (-1, 1): h.blob((s*.043, .915, -.115), (.022, .018, .015), '#191614', seg=5, rings=3, ao=False)
    h.blob((0, .835, -.112), (.034, .040, .018), '#191614', seg=6, rings=3, ao=False)
    for a, s in ((aR, 1), (aL, -1)):
        a.tube([(s*.24, .56, 0), (s*.34, .86, -.03), (s*.33, 1.18, -.04)], [.075, .062, .05], [C_, C_, sh(C_, .8)], n=6)
        a.blob((s*.33, 1.27, -.04), (.045, .08, .03), S, seg=6, rings=3)
        for f in range(4): a.tube([(s*.33+(f-1.5)*.022, 1.32, -.04), (s*.33+(f-1.5)*.034, 1.42, -.05)], [.012, .006], S, n=3)
    build('agn', [b, h, aR, aL], ao=.25, lo=.4, var=.2, vs=7)

# ------------------------------------------------------------------ lokker: kjeften under agnet
def lokker():
    """Seks fliker ligger under vannet og slår seg sammen. Hengslene er i ringen, 8,5 m ut."""
    SK, SD, FL, FD = '#4c565a', '#262e33', '#8c4a48', '#3f1c20'; r = Part('Lokker'); ps = []; R = 8.5; n = 6
    r.loft([ringy(-6, 3.0, 3.0, n=12), ringy(-2.5, 7.4, 7.4, n=12), ringy(-.6, 8.9, 8.9, n=12), ringy(-.4, 8.2, 8.2, n=12), ringy(-3.2, 4.2, 4.2, n=12), ringy(-6, 1.0, 1.0, n=12)], [SD, SK, SK, FL, FD, '#120a0c'], cap0=False, cap1=False)
    for i in range(n):
        a = 2*pi*i/n; o = V((sin(a), 0, -cos(a))); s = V((cos(a), 0, sin(a))); P = Part(f'P{i}', o*R+V((0, -.6, 0)), 'Lokker')
        # flat stilling: fliken peker utover fra hengslet. Koden snur den opp og inn.
        rows = []
        for u in (0, .22, .48, .74, .92, 1.0):
            w = [4.4, 4.7, 4.1, 2.7, 1.3, .15][len(rows)]; row = []
            for j in range(7):
                k = (j-3)/3; row.append(o*(R+9.6*u-.5*abs(k)*u)+s*(w*k)+V((0, -.6+.55*(1-k*k)*sin(pi*min(1, u*1.05))-.9*u*u, 0)))
            rows.append(row)
        nt = len(rows)*7
        P.sheet(rows, lambda q: V((0, -.38, 0)), [mix(FL, FD, .35+.9*nz((q[0], q[1], q[2]), .5)+(.5 if m % 7 in (0, 6) else 0)) for m, q in enumerate(x for R_ in rows for x in R_)]+[mix(SK, SD, .5+nz((q[0], q[1], q[2]), .6)) for R_ in rows for q in R_])
        for m in range(1, 5):
            for j in (0, 6):
                q = rows[m][j]; q2 = rows[m+1][j]
                for f in (0, .5):
                    e = q.lerp(q2, f); L = rnd(1.0, 1.9)*(1.15-.12*m); P.spike(e-V((0, .15, 0)), e+V((0, L, 0))-o*.35+s*(-.35 if j else .35), .20, '#9c9474', bend=tuple(o*.16), c2='#ded6b8', n=4)
        for m in (1, 2, 3):
            for k in (-.45, .1, .5):
                q = rows[m][3].lerp(rows[m][6 if k > 0 else 0], abs(k)); P.spike(q-V((0, .1, 0)), q+V((0, rnd(.4, .8), 0))-o*.3, .13, '#8a7f62', c2='#cfc6a6', n=3)
        P.blob(rows[4][3]+V((0, .15, 0)), (.30, .22, .30), '#b9cf86', mat=1, seg=6, rings=3, jit=0)
        ps.append(P)
    build('lokker', [r]+ps, ao=1.6, lo=.36, var=.2, vs=1)

# ------------------------------------------------------------------ sluk: svelget i midten av malstrømmen
def sluk():
    FL, FD, B = '#7a4442', '#2a1216', '#d2c9a8'; r = Part('Sluk'); ps = []
    r.loft([ringy(-.2, 6.3, 6.3, n=18), ringy(.35, 5.9, 5.9, n=18), ringy(-.4, 5.0, 5.0, n=18), ringy(-5, 2.0, 2.0, n=18), ringy(-9, .4, .4, n=18)], ['#39444a', '#59605e', FL, FD, '#080405'], cap0=False)
    for i, (R, y, k, L, up) in enumerate(((5.35, .05, 19, 1.7, 1.0), (4.2, -1.1, 15, 1.5, .8), (3.1, -2.6, 11, 1.3, .6))):
        P = Part(f'R{i}', (0, y, 0), 'Sluk')
        P.loft([ringy(y-.25, R+.28, R+.28, n=16), ringy(y+.12, R+.12, R+.12, n=16), ringy(y-.15, R-.35, R-.35, n=16)], [FD, FL, FD], cap0=False, cap1=False)
        for j in range(k):
            a = 2*pi*j/k+rnd(-.05, .05); o = V((sin(a), 0, -cos(a))); s = V((cos(a), 0, sin(a))); l = L*rnd(.7, 1.25)
            P.spike(o*R+V((0, y-.05, 0)), o*(R-l*.75)+V((0, y+l*.8*up, 0))+s*l*.35, .20, '#8f8768', bend=tuple(o*.14+V((0, .12, 0))), c2=B, n=4)
        ps.append(P)
    build('sluk', [r]+ps, ao=1.0, lo=.35, var=.2, vs=1.4)

# ------------------------------------------------------------------ klynger: hånd med for mange ledd
def klynger():
    S, D = '#b9b6a0', '#5c5a54'; r = Part('Klynger'); L = Part('L', (-.10, .16, 0), 'Klynger'); R = Part('R', (.10, .16, 0), 'Klynger')
    sk = lambda p: mix(mix(S, '#8a7f78', .4+nz(p, 6)), D, max(0, nz(p, 14, 2))*1.2)
    r.blob((0, .20, .04), (.17, .095, .22), sk, seg=10, rings=6)
    r.tube([(0, .20, .22), (0, .24, .40), (.02, .20, .56), (0, .10, .66)], [.085, .07, .05, 0], ['#9d9684', '#6d5f58', '#5a3a38', '#3a2022'], n=6, tip=True)     # håndleddet er revet av
    for i in range(5): r.tube([((i-2)*.055, .285, .12), ((i-2)*.062, .30, -.02), ((i-2)*.066, .245, -.16)], [.012, .018, .014], sh(S, 1.12), n=4)
    for x, z, e in ((-.05, -.13, .026), (.055, -.12, .030), (0, -.165, .020), (.095, -.05, .018)): r.blob((x, .285, z), (e, e, e), '#d6d58c', mat=1, seg=5, rings=3, jit=0)
    for P, s in ((L, -1), (R, 1)):
        for k, (z, d) in enumerate(((-.16, -.55), (-.05, -.18), (.07, .18), (.17, .55))):
            c, q = cos(d), sin(d); g = lambda a, y: V((s*(.12+a*c), y, z+a*q))
            P.tube([g(0, .19), g(.17, .33), g(.36, .30), g(.50, .10), g(.55, .0)], [.036, .030, .026, .018, .004], [sk((0, 0, k)), S, sh(S, .92), D, '#1f1c1a'], n=5)
    build('klynger', [r, L, R], ao=.18, lo=.4, var=.2, vs=9)

# ------------------------------------------------------------------ blindhval
def blindhval():
    """36 m, hvit, uten øyne. Noen har ført regnskap på sidene av den."""
    PA, BL, SH = '#c3c1b0', '#94968c', '#6d7371'
    H = [(-17.6, .7, .6, .5, -.2), (-17.0, 1.7, 1.5, 1.2, -.1), (-15.2, 2.5, 2.5, 1.9, .1), (-12.5, 2.9, 2.9, 2.3, .1), (-9, 3.15, 2.8, 2.6, 0), (-5, 3.2, 2.7, 2.7, 0), (-1, 3.0, 2.55, 2.5, 0), (3, 2.55, 2.2, 2.1, 0), (7, 1.85, 1.75, 1.6, .05), (11, 1.15, 1.2, 1.1, .1), (15, .55, .7, .6, .12), (17, .32, .42, .35, .12)]
    def sk(p):
        x, t, b, c = curve(H, p[2]); u = (p[1]-c)/max(.3, t); q = mix(BL, PA, smooth(-.5, .4, u+.6*nz(p, .35))); q = mix(q, '#a88f86', max(0, nz(p, .7, 8)-.2)*1.6)
        return sh(q, .86) if u < -.2 and int(p[0]*2.2+40) % 2 else q
    r = Part('Hval'); cuts = [-17.6, -1, 5, 11, 17.0]; parts = [r]; par = 'Hval'
    def seg(P, a, b, first):
        zs = [a] if first else [a-.5, a]; z = a+1.5
        while z < b-.4: zs.append(z); z += 1.7
        zs.append(b); P.loft([ringz(z, *[v*(.95 if (not first and i == 0) else 1) for v in curve(H, z)[:3]], cy=curve(H, z)[3], n=16, pw=.94) for i, z in enumerate(zs)], sk, jit=.03, smooth=False)
    seg(r, cuts[0], cuts[1], True)
    for i in range(1, 4):
        S = Part(f'Seg{i}', (0, .05, cuts[i]), par); par = S.name; seg(S, cuts[i], cuts[i+1], False); parts.append(S)
    # munn: en lang, lukket strek, og groper der øynene skulle vært
    for s in (-1, 1):
        pts = []
        for z in (-17.3, -16.2, -14.5, -12.6, -10.8): x, t, b, c = curve(H, z); pts.append((s*x*.985, c-b*.16-(.75 if z > -11 else .25 if z > -13 else 0), z))
        r.tube(pts, [.05, .10, .11, .10, .03], '#3a3335', n=4)
        x, t, b, c = curve(H, -10.0); p = V((s*x*.97, c+.35, -10.0)); r.blob(p, (.18, .42, .62), sh(PA, .62), seg=8, rings=5); r.blob(p+V((s*.10, 0, 0)), (.12, .24, .40), '#3c3a3a', seg=7, rings=4, ao=False)
        o = V((s*3.0, -1.0, -7.2)); r.fin([o, o+V((0, -.1, 2.0)), o+V((s*2.4, -1.6, 4.4)), o+V((s*3.6, -2.3, 5.0)), o+V((s*3.3, -1.9, 3.2)), o+V((s*1.7, -.9, 1.0))], .30, [PA, PA, BL, SH, BL, PA])
        # tellestreker: fire og en på skrå, mange av dem
        for g in range(6):
            z0 = -7.6+g*2.35
            for row in range(2):
                a = 1.05-row*.52
                def at(z, da): x, t, b, c = curve(H, z); return V((s*_p(sin(a+da), .94)*x*1.012, c+_p(cos(a+da), .94)*t*1.012, z))
                if g*2+row == 11: continue
                for k in range(4): r_ = parts[0] if z0 < -1.8 else parts[1]; r_.tube([at(z0+k*.36, -.16), at(z0+k*.36+rnd(-.05, .05), .16)], [.055, .035], '#4b3f40', n=3)
                r_.tube([at(z0-.25, .11), at(z0+1.35, -.11)], [.055, .035], '#6b2f30', n=3)
    for _ in range(26):
        z = rnd(-16, -2); a = rnd(-.9, .9); x, t, b, c = curve(H, z); r.barnacle((_p(sin(a), .94)*x*.99, c+_p(cos(a), .94)*t*.99, z), (sin(a), cos(a), 0), rnd(.10, .24))
    p = V((.8, 2.9, -6)); r.tube([p-V((0, .5, 0)), p+V((.5, 1.5, .8)), p+V((.9, 2.6, 1.5))], .06, '#57483a', n=4); r.tube([p+V((.5, 1.5, .8)), p+V((1.8, -.2, 2.2)), p+V((2.4, -1.4, 4))], .045, '#8a7c60', n=3)
    T = parts[-1]
    for s in (-1, 1): T.fin([(0, .15, 16.0), (0, .15, 17.4), (s*1.4, .1, 17.6), (s*4.4, -.1, 19.2), (s*3.4, .05, 17.2), (s*1.2, .2, 15.9)], .22, [PA, PA, BL, SH, BL, PA])
    build('blindhval', parts, ao=2.2, lo=.45, rays=20, var=.10, vs=.9)

# ------------------------------------------------------------------ landmåler
def landmaaler():
    """Tre bein, frakk og et hode av messing med en linse i. Måler alt den lyser på."""
    WD, BR, BD, CO, CD = '#a08762', '#c29a55', '#7a5d34', '#a39c86', '#5d5b50'; r = Part('Maaler'); h = Part('Head', (0, 3.18, 0), 'Maaler'); L = []
    aL = Part('ArmL', (-.30, 2.72, 0), 'Maaler'); aR = Part('ArmR', (.30, 2.72, 0), 'Maaler')
    r.loft([ringy(1.35, .42, .36, .40, n=10, fold=.10), ringy(1.75, .30, .24, .27, n=10, fold=.06), ringy(2.25, .24, .18, .20, n=10), ringy(2.65, .33, .20, .22, n=10), ringy(2.82, .24, .16, .18, n=10), ringy(2.94, .08, .08, .08, n=10)], lambda p: mix(mix(CO, CD, .5+nz(p, 3)), '#5a4a3a', .7*smooth(1.7, 1.35, p[1])))
    for i in range(6): r.box((0, 1.55+.21*i, -.235+.022*abs(i-3)), (.045, .045, .03), BR)
    r.tube([(0, 2.9, 0), (0, 3.20, 0)], [.05, .045], BD, n=6)
    r.loft([ringy(2.78, .20, .20, n=10), ringy(2.96, .17, .19, n=10)], [CD, CO], cap0=False, cap1=False)     # høy krage
    for i in range(3):
        a = 2*pi*i/3+(pi/3); P = Part(f'Leg{i}', (sin(a)*.16, 1.62, -cos(a)*.16), 'Maaler'); o = V((sin(a), 0, -cos(a))); s = V((cos(a), 0, sin(a)))
        for k in (-1, 1): P.tube([o*.16+s*.07*k+V((0, 1.62, 0)), o*.46+s*.055*k+V((0, .85, 0)), o*.66+s*.02*k+V((0, .30, 0))], [.032, .030, .024], [WD, sh(WD, .85), sh(WD, .7)], n=5)
        P.box(o*.45+V((0, .86, 0)), (.16, .07, .16), BD); P.spike(o*.64+V((0, .34, 0)), o*.76+V((0, -.02, 0)), .045, BD, c2='#2a2724', n=5); L.append(P)
    # hodet: teodolitt
    h.loft([ringy(3.16, .15, .15, n=10), ringy(3.22, .16, .16, n=10), ringy(3.25, .07, .07, n=10)], [BD, BR, BR])
    for s in (-1, 1): h.tube([(s*.13, 3.22, 0), (s*.15, 3.38, 0), (s*.12, 3.54, 0)], [.030, .026, .034], BR, n=5)
    h.loft([ringz(-.36, .125, .125, cy=3.50, n=10), ringz(-.30, .125, .125, cy=3.50, n=10), ringz(-.26, .095, .095, cy=3.50, n=10), ringz(.18, .080, .080, cy=3.50, n=10), ringz(.24, .055, .055, cy=3.50, n=10), ringz(.36, .05, .05, cy=3.50, n=10)], [BD, BR, BR, sh(BR, .8), BD, BR], cap0=False)
    h.loft([ringz(-.345, .105, .105, cy=3.50, n=10), ringz(-.375, .06, .06, cy=3.50, n=10), [V((0, 3.50, -.385))]], ['#8fbf7e', '#d9f0b0', '#f2ffd8'], cap0=False, mat=1, jit=0)
    h.tube([(.15, 3.40, 0), (.24, 3.40, 0)], [.10, .10], [BD, BR], n=10)
    h.tube([(0, 3.16, -.15), (0, 2.75, -.30), (0, 2.42, -.31)], .008, '#a59a7c', n=3); h.loft([ringy(2.42, .02, .02, cz=-.31, n=6), ringy(2.36, .045, .045, cz=-.31, n=6), [V((0, 2.22, -.31))]], ['#7d8284', '#565c60', '#2f3437'])      # lodd der haka skulle vært
    h.loft([ringy(3.62, .27, .30, n=12), ringy(3.645, .28, .31, n=12), ringy(3.66, .155, .17, n=12), ringy(3.93, .17, .185, n=12), ringy(3.95, .15, .165, n=12)], [CD, '#33302e', '#2a2826', '#33302e', CD])     # hatt
    for P, s in ((aL, -1), (aR, 1)):
        P.tube([(s*.28, 2.72, 0), (s*.44, 2.25, .03), (s*.42, 1.74, -.14)], [.085, .068, .06], [CO, CO, CD], n=6)
        P.blob((s*.42, 1.64, -.17), (.045, .08, .05), '#b0a894', seg=6, rings=3)
        for f in range(4): P.tube([(s*.42, 1.60, -.20+f*.025), (s*.43, 1.42, -.24+f*.03), (s*.41, 1.27, -.21+f*.03)], [.016, .013, .003], '#a39b86', n=3)
    # målestang i høyre hånd, delt i svart og hvitt
    for i in range(10): aR.tube([(.42, .15+i*.36, -.27), (.42, .15+(i+1)*.36, -.27)], .024, '#cfc6b0' if i % 2 else '#6b2422', n=5)
    aR.spike((.42, .15, -.27), (.42, -.05, -.27), .03, BD)
    build('landmaaler', [r, h, aL, aR]+L, ao=.35, lo=.38, var=.2, vs=6)

# ------------------------------------------------------------------ gast
def gast():
    """Den som ble igjen ute. Svøpt i garn, uten føtter, med en munn som ikke går igjen."""
    S, D, N_ = '#cfd0be', '#7d8a86', '#5d6a64'; r = Part('Gast'); h = Part('Head', (0, 1.78, -.08), 'Gast'); aL = Part('ArmL', (-.21, 1.56, -.05), 'Gast'); aR = Part('ArmR', (.21, 1.56, -.05), 'Gast')
    r.loft([ringy(.55, .20, .20, .30, cz=.22, n=10, fold=.25), ringy(.95, .23, .19, .24, cz=.10, n=10, fold=.16), ringy(1.30, .20, .14, .17, n=10, fold=.08), ringy(1.55, .25, .14, .16, cz=-.03, n=10), ringy(1.67, .13, .10, .11, cz=-.06, n=10), ringy(1.76, .055, .055, .055, cz=-.08, n=10)], lambda p: mix(S, D, .35+.9*nz(p, 4)+.5*smooth(1.2, .5, p[1])), cap0=False)
    for i in range(15):     # filler som løser seg opp nedover
        a = 2*pi*i/15; L = rnd(.35, .75); o = lambda k, y, z: V((sin(a)*k, y, z-cos(a)*k))
        r.tube([o(.20, 1.0, .10), o(.23, .62, .22), o(.20, .62-L*.55, .36), o(.14, .62-L, .55)], [(.075, .012), (.070, .012), (.045, .010), 0], [S, D, N_, '#35403e'], n=4, tip=True, cap0=False)
    for y, x, z in ((1.50, .262, -.03), (1.28, .22, 0), (1.05, .235, .07), (.82, .24, .14)):     # garn
        ring = [V((sin(2*pi*k/10)*x, y+.05*(k % 2), z-cos(2*pi*k/10)*x*.80)) for k in range(11)]; r.tube(ring, .008, '#3b3a30', n=3)
    h.loft([ringy(1.74, .05, .075, .06, cz=-.10, n=10), ringy(1.80, .068, .105, .08, cz=-.09, n=10), ringy(1.90, .080, .10, .10, cz=-.08, n=10), ringy(1.99, .090, .10, .11, cz=-.08, n=10), ringy(2.07, .070, .07, .085, cz=-.07, n=10), ringy(2.10, .02, .02, .02, cz=-.07, n=10)], lambda p: mix(S, D, .2+.8*nz(p, 9)))
    h.card([(-.034, 1.90, -.184), (.034, 1.90, -.184), (.042, 1.82, -.200), (.026, 1.735, -.186), (-.026, 1.735, -.186), (-.042, 1.82, -.200)], '#070808', both=True, jit=0)
    for s in (-1, 1): h.card([(s*.020, 1.965, -.186), (s*.060, 1.985, -.168), (s*.056, 1.935, -.172), (s*.030, 1.92, -.186)], '#0d1110', both=True, jit=0); h.blob((s*.040, 1.952, -.180), (.010, .010, .008), '#d9ecb8', mat=1, seg=5, rings=3, jit=0)
    for i in range(12):
        a = pi*.32+i*(2*pi-pi*.64)/11; L = rnd(.45, .85); h.tube([(sin(a)*.05, 2.10, -.07-cos(a)*.05), (sin(a)*.105, 1.98, -.07-cos(a)*.115), (sin(a)*.12, 1.98-L*.5, .0-cos(a)*.13), (sin(a)*.13, 1.98-L, .12-cos(a)*.13)], [(.03, .01), (.035, .01), (.024, .008), 0], ['#4b5450', '#69736b', '#525c56', '#39423f'], n=4, tip=True, cap0=False)
    for P, s in ((aL, -1), (aR, 1)):
        P.tube([(s*.20, 1.56, -.05), (s*.30, 1.36, -.28), (s*.24, 1.40, -.66), (s*.22, 1.38, -.76)], [.048, .036, .030, .034], [S, S, S, D], n=6)
        P.tube([(s*.20, 1.60, -.03), (s*.30, 1.36, -.25), (s*.30, 1.02, -.32)], [(.06, .05), (.07, .05), 0], [S, D, N_], n=5, tip=True)
        for f in range(4): x = s*.22+(f-1.5)*.026; P.tube([(x, 1.38, -.78), (x*1.06, 1.40, -.93), (x*1.04, 1.31, -1.05)], [.012, .010, .002], [S, S, '#3c4442'], n=3)
    build('gast', [r, h, aL, aR], ao=.25, lo=.45, var=.14, vs=8)

# ------------------------------------------------------------------ hånd fra djupet (og fra jorda)
def haand():
    S, D = '#a9ad9c', '#4d5a58'; r = Part('Haand'); F = Part('Fingre', (0, 1.42, 0), 'Haand')
    sk = lambda p: mix(mix(D, S, smooth(-1.4, .7, p[1])+.5*nz(p, 4)), '#6f5a56', max(0, nz(p, 8, 3))*.9)
    r.tube([(0, -1.6, .12), (.04, -.6, .06), (0, .4, 0), (0, .95, 0)], [.20, .19, .15, .13], sk, n=8)
    r.loft([ringy(.95, .135, .10, n=9), ringy(1.12, .20, .10, n=9), ringy(1.32, .225, .085, n=9), ringy(1.44, .20, .07, n=9)], sk)
    r.tube([(.16, 1.06, 0), (.30, 1.24, -.05), (.33, 1.44, -.14), (.29, 1.56, -.22)], [.075, .062, .050, .03], [S, S, S, D], n=6)
    for f in range(4):
        x = -.165+.108*f; l = (.80, 1.0, .95, .74)[3-f]
        F.tube([(x, 1.40, 0), (x*1.12, 1.40+.30*l, -.03), (x*1.18, 1.40+.52*l, -.15), (x*1.15, 1.40+.62*l, -.32)], [.055, .050, .042, .026], [S, S, sh(S, .92), '#38413f'], n=6)
        F.blob((x*1.12, 1.40+.30*l, -.02), (.056, .05, .055), sh(S, .95), seg=6, rings=3)
    build('haand', [r, F], ao=.3, lo=.4, var=.16, vs=5)

# ------------------------------------------------------------------ merkestein
def merkestein():
    ST, SD, PB = '#4d4a4b', '#232122', '#5d666b'; r = Part('Merkestein')
    q = []
    for y, x, z in ((-.5, .72, .40), (.1, .66, .36), (.9, .56, .30), (1.7, .52, .27), (2.35, .40, .22), (2.62, .16, .12)):
        q.append([p+V((rnd(-.05, .05)+.07*sin(y*1.7), rnd(-.05, .05), rnd(-.03, .03))) for p in ringy(y, x, z, n=9, pw=.72)])
    r.loft(q, lambda p: mix(mix(ST, SD, .45+nz(p, 2.2)), '#4a4f38', max(0, nz(p, 1.4, 5))*1.3*smooth(1.6, .2, p[1])), jit=.09)
    # blyplate med avtrykk etter ei hånd, og streker som lyser
    z = -.335; r.box((.05, 1.42, -.285), (.60, .84, .09), PB, taper=.94)
    r.blob((.05, 1.33, z), (.115, .12, .02), '#14181a', seg=9, rings=4, ao=False)
    for f in range(4): x = .05+(f-1.5)*.062; r.tube([(x, 1.40, z), (x*1.15-.008, 1.62+(.03 if f in (1, 2) else 0), z)], [(.024, .015), (.019, .012)], '#14181a', n=5, ao=False)
    r.tube([(.14, 1.32, z), (.235, 1.44, z)], [(.026, .015), (.019, .012)], '#14181a', n=5, ao=False)
    G = '#9fce9a'
    for i in range(7): r.box((-.02+.0*i, .82-.10*i, -.335-.012*i+.002*i*i), (.34 if i % 5 == 0 else .16, .022, .03), G, mat=1, jit=0)
    for s in (-1, 1): r.tube([(s*.42+.05, 2.0, -.16), (s*.50+.05, 1.55, -.27), (s*.47+.03, 1.1, -.33), (s*.52+.03, .55, -.36)], .016, '#8b8064', n=3); r.loft([ringy(.55, .015, .015, cx=s*.52+.03, cz=-.36, n=6), ringy(.47, .045, .045, cx=s*.52+.03, cz=-.36, n=6), [V((s*.52+.03, .34, -.36))]], [PB, sh(PB, .8), SD])
    for i in range(9): a = rnd(0, 6.28); d = rnd(.7, 1.15); r.blob((sin(a)*d, .02, -cos(a)*d*.8), (rnd(.10, .24), rnd(.08, .16), rnd(.10, .2)), sh(ST, rnd(.7, 1.1)), seg=6, rings=3)
    for i in range(5): x = -.5+i*.26; r.loft([ringy(.0, .035, .035, cx=x, cz=-.62-.1*(i % 2), n=6), ringy(rnd(.07, .2), .03, .03, cx=x, cz=-.62-.1*(i % 2), n=6)], '#b5a98a')     # stearinlys, brent ned
    build('merkestein', [r], ao=.4, lo=.35, ground=0, var=.24, vs=5)

JOBS = {f.__name__: f for f in (draug, agn, lokker, sluk, klynger, blindhval, landmaaler, gast, haand, merkestein)}
