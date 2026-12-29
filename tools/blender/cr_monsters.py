from kit_creatures import *
T = Matrix.Translation
def rnd(a, b): return random.uniform(a, b)

# ------------------------------------------------------------------ drowned
def drowned():
    S = '#8c9a8e'; D = '#4f5e57'; O = '#6e6040'; K = '#3f4a35'
    t = Part('Torso'); N = (0, 1.60, -.20)
    h = Part('Head', N, 'Torso'); aL = Part('ArmL', (-.215, 1.52, -.11), 'Torso'); aR = Part('ArmR', (.215, 1.50, -.11), 'Torso')
    lL = Part('LegL', (-.095, .93, 0), 'Torso'); lR = Part('LegR', (.095, .93, 0), 'Torso')
    def sk(p): return mix(mix(S, '#5e6f78', .5+nz(p, 5)), D, max(0, nz(p, 9, 3))*1.4)
    prof = [(.86, .13, .085, .10, .0), (.95, .135, .085, .105, 0), (1.06, .10, .055, .095, .005), (1.16, .125, .085, .11, -.015), (1.32, .165, .125, .125, -.05), (1.45, .185, .115, .12, -.09), (1.54, .14, .07, .10, -.12), (1.60, .062, .055, .06, -.165)]
    t.loft([ringy(y, x, f, b, cz=z, n=12) for y, x, f, b, z in prof], sk)
    for i in range(4):   # exposed ribs
        y = 1.20+.075*i; x, f, _, z = curve([(a[0],)+a[1:] for a in prof], y)
        for s in (-1, 1): t.tube([(s*x*.93, y+.045, z-f*.30), (s*x*.66, y+.012, z-f*.88), (s*.022, y-.018, z-f*1.05)], [.009, .015, .008], ['#6f7b70', '#aab3a4', '#8c968a'], n=3, cap0=False, cap1=False)
    t.tube([(0, 1.13, -.115), (0, 1.30, -.185), (0, 1.47, -.21)], [.010, .016, .014], '#98a295', n=4)
    # rotten oilskin hanging open, ragged hem
    rows = []; J = 10
    for y, rx, rb, z, o in ((.40, .27, .23, .06, 1.0), (.62, .235, .20, .04, .95), (1.02, .185, .152, .0, .83), (1.42, .222, .155, -.08, .72), (1.55, .165, .125, -.12, .62), (1.62, .092, .085, -.15, .7)):
        r = []
        for j in range(J):
            a = pi+(j-(J-1)/2)/((J-1)/2)*pi*(1-.17*o); rag = (rnd(-.13, .16) if y < .5 else 0)
            r.append(V((sin(a)*rx*(1+.05*sin(j*2.2)), y+rag, z-cos(a)*(rb if cos(a) < 0 else rb*.86))))
        rows.append(r)
    def oc(p): return mix(mix(O, '#3d4437', .5+1.2*nz(p, 6)), '#262d2b', .7*(1-smooth(.35, .9, p[1])))
    t.sheet(rows, lambda q: V((-q.x*.07, 0, -.012 if q.z > 0 else .006)), oc)
    # kelp draped over one shoulder
    for pts in ([(-.10, 1.60, -.05), (-.17, 1.55, -.22), (-.13, 1.25, -.235), (-.15, .90, -.16), (-.12, .66, -.19)], [(-.13, 1.60, .0), (-.20, 1.50, .10), (-.17, 1.15, .16), (-.20, .75, .22)], [(.12, 1.56, -.13), (.10, 1.38, -.235), (.13, 1.12, -.17)]):
        t.tube(pts, [(.028, .008)]*(len(pts)-1)+[0], [K, sh(K, 1.25), sh(K, .9), sh(K, 1.2), K], n=4, tip=True)
    for i in range(4):
        a = rnd(2.0, 4.3); y = rnd(1.05, 1.5); t.barnacle((sin(a)*.205, y, -.06-cos(a)*.150), (sin(a), .2, -cos(a)), rnd(.018, .036))
    for p in ((-.18, 1.565, -.13), (-.215, 1.545, -.08), (-.16, 1.59, -.09), (.20, 1.52, -.17)): t.barnacle(p, (p[0]*3, 1, -.4), rnd(.024, .036))
    # head: long skull, mouth hanging far too open
    h.M = T(V(N)) @ Matrix.Rotation(math.radians(-7), 4, 'Z') @ Matrix.Rotation(math.radians(8), 4, 'X')
    lv = [(.090, .052, .100, .055), (.115, .064, .112, .080), (.150, .072, .108, .100), (.185, .066, .082, .108), (.215, .080, .112, .114), (.255, .082, .106, .114), (.295, .062, .074, .085), (.318, .02, .02, .03)]
    R, cs = [], []
    for i, (y, x, f, b) in enumerate(lv):
        r = ringy(y, x, f, b, n=12); c = [sk(q*3) for q in r]
        if i == 0: c = [col('#1a1516')]*12
        if i == 3:
            for j in (1, 11): r[j].z += .030; c[j] = col('#0d1112')
            for j in (2, 10): c[j] = col('#2a3433')
        if i == 2:
            for j in (2, 3, 9, 10): r[j].x *= .82; c[j] = sh(c[j], .6)
        R.append(r); cs.append(c)
    h.loft(R, cs, jit=.05)
    h.card([(-.015, .168, -.1115), (.015, .168, -.1115), (0, .200, -.1135)], '#0c0e0f', jit=0)
    # throat / gullet and lower jaw
    h.loft([ringy(-.09, .050, .045, .05, cz=.03, n=8), ringy(.02, .042, .040, .045, cz=.015, n=8), ringy(.10, .05, .055, .05, n=8)], [S, sh(D, .9), '#1a1516'], cap0=False)
    jr = lambda y, x, f, z: [V((-x, y, z)), V((-x*.86, y-.004, z-f*.55)), V((-x*.42, y-.008, z-f)), V((x*.42, y-.008, z-f)), V((x*.86, y-.004, z-f*.55)), V((x, y, z)), V((x*.5, y+.004, z+.012)), V((-x*.5, y+.004, z+.012))]
    h.loft([jr(-.030, .030, .080, .015), jr(-.022, .048, .108, .02), jr(.012, .053, .110, .02), jr(.004, .036, .085, .01)], [sh(D, .8), S, sh(S, .9), '#1c1213'])
    for s in (-1, 1): h.tube([(s*.062, .125, -.030), (s*.052, .06, -.030), (s*.050, -.005, -.020)], [(.007, .034), (.004, .018), (.006, .026)], [sh(S, .8), sh(D, .8), sh(S, .7)], n=4)
    for i in range(7):
        x = (i-3)*.0125; z = -.104+abs(i-3)**2*.0026
        if i != 4: h.spike((x, .096, z), (x+rnd(-.003, .003), .066-rnd(0, .012), z-.002), .0065, '#a8a07f', n=3)
        if i != 1: h.spike((x*.85, .008, z+.012), (x, .034+rnd(0, .010), z+.010), .0062, '#968e70', n=3)
    for s in (-1, 1):
        h.blob((s*.034, .186, -.079), (.0135, .0125, .010), '#93b487', mat=1, seg=6, rings=3, jit=0)
        h.blob((s*.081, .165, .012), (.008, .022, .016), sh(D, 1.0), seg=4, rings=2)
    for i in range(8):   # wet hair and weed
        a = -2.4+i*.686; x, z = sin(a)*.066, cos(a)*.085+.01
        h.tube([(x*.75, .302, z*.7), (x*1.32, .235, z*1.32), (x*1.38, .10, z*1.25), (x*1.15+rnd(-.02, .02), -.02-rnd(0, .14), z*1.15)], [(.022, .006), (.020, .006), (.012, .005), 0], ['#23291f', '#2c3326', '#39422c', '#23291f'], n=3, tip=True, cap0=False)
    for p, n in (((.079, .235, -.04), (1, .3, -.4)), ((.070, .262, -.055), (1, .8, -.6))): h.barnacle(p, n, .018)
    # arms: knuckles well below the knee
    def arm(p, s, sleeve):
        x, y, z = p.pivot; q = lambda a, b, c: V((x+s*a, y+b, z-c))
        p.tube([q(.025, -.10, -.01), q(.045, -.34, -.03), q(.055, -.53, -.035), q(.058, -.64, -.01), q(.062, -.86, .04), q(.062, -.95, .055)], [.046, .036, .043, .038, .026, .030], sk, n=6)
        e = -.60 if sleeve else -.24
        p.tube([q(-.09, .010, 0), q(-.03, .022, 0), q(.014, -.030, 0), q(.032, -.13, -.01), q(.050, e+.04, -.03), q(.055, e, -.035)], [.05, .070, .074, .070, .066, .075], [oc(q(0, 0, 0)), sh(O, 1.05), O, sh(O, .8), sh(O, .7), '#2b2f28'], n=7, cap1=True)
        if sleeve: p.tube([q(.055, e+.02, -.035), q(.062, e-.12, -.02)], [(.05, .012), 0], ['#4b452f', '#262d2b'], n=4, tip=True)
        p.blob(q(.062, -.995, .065), (.026, .060, .046), lambda v: sk(v), seg=6, rings=3)
        for f in range(4):
            d = .022*f+.030; l = (.17, .21, .20, .15)[f]; b = q(.064, -1.03, d)
            p.tube([b, b+V((s*.012, -l*.5, -.016-.006*f)), b+V((-s*.004, -l, .006))], [.0125, .0125, .003], [S, sh(S, .8), '#1d2323'], n=3, cap0=False)
        p.tube([q(.045, -.97, .105), q(.035, -1.04, .135), q(.030, -1.10, .125)], [.013, .012, .003], [S, sh(S, .85), '#1d2323'], n=4)
        for _ in range(2 if sleeve else 1): 
            b = rnd(-.45, -.05); p.barnacle(q(.092 if sleeve or b > -.24 else .078, b-.06, rnd(-.02, .03)), (s, .2, rnd(-.5, .5)), rnd(.018, .03))
    arm(aL, -1, True); arm(aR, 1, False)
    def leg(p, s, boot):
        x = p.pivot.x; W = '#3a4144'
        e = .30 if boot else .44
        p.tube([(x, .95, 0), (x*1.05, .55, -.035), (x*1.05, e, .0)], [.078, .060, .068], [W, sh(W, 1.15), sh(W, .6)], n=7)
        if boot:
            p.loft([ringy(.36, .075, .075, cx=x*1.05, n=7), ringy(.10, .066, .085, .08, cx=x*1.05, n=7), ringy(.04, .072, .20, .085, cx=x*1.1, n=7), ringy(0, .072, .20, .085, cx=x*1.1, n=7)], ['#2f2d2a', '#26272a', '#33332f', '#17191a'])
            for q in ((x*1.05, .22, -.078), (x*1.5, .18, -.05)): p.barnacle(q, (.2, .1, -1), .024)
        else:
            p.tube([(x*1.05, .50, -.02), (x*1.05, .28, .0), (x*1.05, .08, .01)], [.046, .043, .030], sk, n=6)
            p.loft([ringy(.10, .034, .04, .045, cx=x*1.05, n=7), ringy(.035, .044, .16, .06, cx=x*1.1, n=7), ringy(0, .048, .17, .06, cx=x*1.1, n=7)], sk)
            for i in range(4): p.spike((x*1.1+(i-1.5)*.023, .016, -.145), (x*1.1+(i-1.5)*.032, .003, -.225+.012*i), .015, S, n=3, c2='#23292a')
    leg(lL, -1, True); leg(lR, 1, False)
    build('drowned', [t, h, aL, aR, lL, lR], ao=.28, lo=.30, ground=0, var=.22, vs=9)

# ------------------------------------------------------------------ leviathan
def leviathan():
    BK, SD, BL = '#262f33', '#46524f', '#8d8e80'
    def hide(cy, ry):
        def f(p):
            u = (p[1]-cy)/ry; c = mix(BL, SD, smooth(-.75, -.15, u+.35*nz(p, .8))); c = mix(c, BK, smooth(.0, .65, u+.45*nz(p, .55, 4)))
            m = nz(p, 1.6, 9)
            if m > .30 and u < .7: c = mix(c, '#7f8a7e', .55)      # scar / parasite patches
            if u < -.25: c = sh(c, .82+.3*(int((math.atan2(p[0], -(p[1]-cy))*9)) % 2))   # throat pleats
            return c
        return f
    r = Part('Leviathan'); j = Part('Jaw', (0, .1, 1.9), 'Leviathan')
    # skull: (z, rx, top, bottom, cy) - snout tipped up out of the sea
    H = [(-5.7, .75, .35, .25, 3.05), (-5.2, 1.55, .85, .40, 2.90), (-3.9, 2.25, 1.35, .50, 2.55), (-2.3, 2.65, 1.75, .60, 2.15), (-.6, 2.95, 2.10, .80, 1.65), (1.2, 3.15, 2.45, 1.5, 1.10), (3.0, 3.2, 2.75, 2.7, .55), (5.0, 3.0, 2.8, 2.9, .0)]
    RR, cs = [], []; n = 16
    for i, (z, x, a, b, c) in enumerate(H):
        q = ringz(z, x, a, b, cy=c, n=n, pw=.86); k = []
        for m, p in enumerate(q):
            f = hide(c-.6, a+1.0)(p)
            if i < 6 and 6 <= m <= 10: f = mix('#4a2427', '#1d1012', (z+5.7)/7)        # palate
            if m in (0,) : p.y += .22*(i % 2)
            if m in (2, 14) and 1 < i < 6: p.y += .32          # brow ridge
            if m in (3, 13) and 1 < i < 6: p.x *= .93; f = sh(f, .75)
            k.append(f)
        RR.append(q); cs.append(k)
    r.loft(RR, cs, jit=.06)
    # gum line ridge and upper teeth
    lip = lambda t: V((_p(sin(t), .8)*curve([(0, 2.72), (1, 2.3), (1.5, 1.55), (2, 0)], 0)[0], 0, 0))
    def edge(u, tab, k):   # u -1..1 around the mouth: returns point on the lip
        s = 1 if u > 0 else -1; d = abs(u); z, x, y = curve(tab, d); return V((s*x*k, y, z))
    UP = [(0, -5.72, 0, 2.95), (.12, -5.5, .75, 2.85), (.3, -4.7, 1.72, 2.5), (.55, -2.9, 2.35, 1.85), (.8, -1.0, 2.68, 1.15), (1, .6, 2.8, .45)]
    LO = [(0, -6.3, 0, .35), (.12, -6.1, .85, .30), (.3, -5.2, 1.85, .05), (.55, -3.2, 2.45, -.30), (.8, -1.1, 2.75, -.45), (1, .8, 2.8, -.35)]
    r.tube([edge(-1+i/7, UP, 1.0) for i in range(15)], [.12]+[.20]*13+[.12], '#5b3a3a', n=4)
    for i in range(23):
        u = -.92+1.84*i/22+rnd(-.015, .015); p = edge(u, UP, .95); L = rnd(.55, 1.0)*(1.45 if i % 3 == 0 else .9)*(1.15-.5*abs(u)); s = 1 if u > 0 else -1
        r.spike(p+V((0, .1, 0)), p+V((-s*.10, -L, .18+rnd(-.12, .12))), .10+.05*L, '#8f8a6c', bend=(s*.07, 0, -.14), c2='#d2ccb0', n=3)
    # lower jaw: scoop with underbite
    J = [(-6.35, .70, .10, .45, -.05), (-5.9, 1.45, .12, .85, -.20), (-4.6, 2.2, .10, 1.35, -.45), (-2.8, 2.6, .08, 1.75, -.75), (-.8, 2.85, .10, 2.0, -.95), (1.2, 2.9, .5, 2.1, -.85), (3.0, 2.6, .9, 1.9, -.6)]
    RR, cs = [], []; n = 14
    for i, (z, x, a, b, c) in enumerate(J):
        q = ringz(z, x, a, b, cy=c, n=n, pw=.85); k = []
        for m, p in enumerate(q):
            if m in (0, 1, 2, 12, 13): k.append(mix('#5a2c2e', '#1d1012', (z+6)/6)); p.y -= .35*(1 if m == 0 else .6)*(0 < i < 5)
            elif m in (3, 11): p.y += .30*(i < 5); k.append(sh(SD, .8))
            else: k.append(hide(c+.4, 1.9)(p))
        RR.append(q); cs.append(k)
    j.loft(RR, cs, jit=.05)
    # tongue: pale bloated thing
    j.loft([ringz(z, x, y, .25, cy=c, n=7) for z, x, y, c in ((-4.4, .35, .2, -.45), (-3.7, .85, .35, -.45), (-2.2, 1.05, .5, -.60), (-.4, 1.1, .6, -.7))], ['#8a5b58', '#7a4b4a', '#5a3033', '#241416'], cap1=False)
    j.tube([edge(-1+i/7, LO, 1.0)-V((0, .12, 0)) for i in range(15)], [.10]+[.19]*13+[.10], '#5b3a3a', n=4)
    for i in range(25):
        u = -.92+1.84*i/24+rnd(-.015, .015); p = edge(u, LO, .96); L = rnd(.6, 1.05)*(1.6 if i % 4 == 2 else .85)*(1.2-.55*abs(u)); s = 1 if u > 0 else -1
        j.spike(p-V((0, .2, 0)), p+V((s*.02, L, .10+rnd(-.12, .12))), .10+.05*L, '#8f8a6c', bend=(s*.12, 0, -.16), c2='#d2ccb0', n=3)
    for i in range(7):   # chin barbels
        x = -1.2+.4*i; z = -5.7+.35*abs(i-3); j.tube([(x, -.85, z), (x*1.1, -1.5, z-.25), (x*1.2+rnd(-.2, .2), -2.3-rnd(0, .6), z+.1)], [.09, .06, 0], ['#5d6660', '#4b544f', '#8f917f'], n=3, tip=True)
    # eyes: two great blind-pale ones, then a spill of smaller, asymmetrical
    def eye(p, nr, R, c):
        p, nr = V(p), V(nr).normalized(); a = nr.orthogonal().normalized(); b = nr.cross(a); q = nr.to_track_quat('Y', 'Z').to_matrix()
        nn = 8 if R > .3 else 6
        ring = lambda k, h: [p+(a*cos(2*pi*i/nn)+b*sin(2*pi*i/nn))*R*k+nr*R*h for i in range(nn)]
        r.loft([ring(1.65, -.45), ring(1.30, .22), ring(.95, .18)], ['#2b3232', '#5b605a', '#141414'], cap0=False, cap1=False)
        r.loft([ring(1.0, .05), ring(.72, .55), [p+nr*R*.78]], [sh(c, .45), c, c], cap0=False, mat=1, jit=0)
        e = nr*R*.80; r.card([p+e+b*R*.52, p+e*.95+a*R*.13, p+e-b*R*.52, p+e*.95-a*R*.13], '#050606', both=True, jit=0)
    def surf(z, a, s):
        x, t, b, c = curve(H, z); return V((s*_p(sin(a), .86)*x*.985, c+_p(cos(a), .86)*t*.985, z)), V((s*sin(a), cos(a)*1.0, -.25))
    G = '#c9d77f'
    for s in (-1, 1): p, q = surf(-1.7, 1.12, s); eye(p, q, .50, G)
    for s, z, a, R in ((-1, -2.9, 1.0, .24), (-1, -.5, .92, .30), (-1, -.7, 1.38, .20), (-1, .5, 1.22, .24), (-1, 1.5, .98, .16), (-1, -3.5, 1.18, .15), (-1, 1.35, 1.42, .13),
                       (1, -2.8, 1.22, .19), (1, -3.3, .88, .27), (1, -.45, 1.30, .26), (1, .55, .98, .19), (1, .9, 1.35, .28), (1, 1.9, 1.15, .15), (1, -2.6, .72, .13)):
        p, q = surf(z, a, s); eye(p, q, R, mix(G, '#e8c070', rnd(0, .5)))
    # lure: hangs like a small lit figure in front of the mouth
    r.tube([(0, 4.1, -2.6), (.15, 5.7, -3.8), (.25, 6.5, -5.6), (.15, 6.2, -7.2), (.05, 5.3, -7.75)], [.26, .17, .11, .08, .06], [BK, SD, '#5d6660', '#6d7468', '#8f917f'], n=5)
    r.blob((.05, 4.85, -7.75), (.17, .50, .17), '#e6e0a0', mat=1, seg=6, rings=4, jit=0); r.blob((.05, 5.42, -7.75), .15, '#f4ecb8', mat=1, seg=5, rings=3, jit=0)
    for s in (-1, 1):
        r.tube([(.05+s*.12, 5.15, -7.75), (.05+s*.36, 4.75, -7.8), (.05+s*.30, 4.3, -7.75)], [.05, .04, 0], '#8f917f', n=3, tip=True)
        r.tube([(.05+s*.07, 4.45, -7.75), (.05+s*.12, 3.9, -7.7), (.05+s*.06, 3.45, -7.75)], [.06, .045, 0], '#8f917f', n=3, tip=True)
    # gill slits, barnacles, broken harpoon
    for s in (-1, 1):
        for i in range(4):
            z = 2.6+.55*i; x, t, b, c = curve(H, z); pts = [V((s*_p(sin(a), .86)*x*1.01, c+_p(cos(a), .86)*(t if cos(a) > 0 else b), z+.22*abs(a-1.75))) for a in (1.15, 1.75, 2.3)]
            r.tube(pts, [.03, (.16, .10), .03], ['#4a2427', '#7a3335', '#4a2427'], n=4)
    for i in range(20):
        s = random.choice((-1, 1)); z = rnd(-4.8, 4.6); p, q = surf(z, rnd(.1, .75), s); r.barnacle(p, q, rnd(.12, .27))
    p, q = surf(3.4, .62, 1); r.tube([p-q*.3, p+V((.9, 1.3, .7)), p+V((1.75, 2.3, 1.5))], [.05, .05, .045], '#5a4632', n=4); r.tube([p+V((.6, .9, .5)), p+V((.9, .2, 1.4)), p+V((.6, -1.3, 2.2))], .035, '#7d7159', n=3)
    # dorsal rays with torn web
    def sail(P, z0, z1, k, topf, hf):
        prev = None
        for i in range(k+1):
            z = lerp(z0, z1, i/k); y = topf(z); hgt = hf(z)*rnd(.75, 1.15)
            tip = V((rnd(-.1, .1), y+hgt, z+hgt*.55)); base = V((0, y-.25, z))
            P.spike(base, tip, .13, BK, n=3, c2='#6d7468')
            if prev:
                a, b = prev; m = (b*.62+a*.38+tip*.62+base*.38)/2-V((0, .35*hgt, 0))
                P.card([a, a.lerp(b, .82), m, base.lerp(tip, .82), base], ['#2a3236', '#5e4a4c', '#6c5554', '#5e4a4c', '#2a3236'], both=True)
            prev = (base, tip)
    sail(r, -.2, 4.6, 4, lambda z: curve([(a, c+t) for a, _, t, _, c in H], z)[0], lambda z: 1.0+.12*z)
    # body
    segs = []; Z0, SL = 4.6, 5.55; par = 'Leviathan'
    B = [(0, 2.95, 2.75, 2.85, -.02), (.18, 2.75, 2.7, 2.6, -.25), (.35, 2.35, 2.35, 2.3, -.5), (.55, 1.8, 1.85, 1.8, -.65), (.75, 1.15, 1.25, 1.2, -.7), (.9, .6, .75, .7, -.7), (1, .10, .28, .25, -.7)]
    tot = SL*6
    for i in range(6):
        z0 = Z0+SL*i; cyp = curve(B, i/6)[3]; S = Part(f'Seg{i+1}', (0, cyp, z0), par); par = S.name; q = []
        n = 12 if i < 4 else 10
        zs = [-.55, .0, .33, .66, 1.0] if i < 5 else [-.55, 0, .3, .6, .85, 1.0]
        for m, f in enumerate(zs):
            z = z0+(f*SL if f >= 0 else f); x, t, b, c = curve(B, (max(z, z0)-Z0)/tot); k = .93 if m == 0 else 1.0; q.append(ringz(z, x*k, t*k, b*k, cy=c, n=n, pw=.92))
        x, t, b, c = curve(B, (i+.5)/6); S.loft(q, hide(c, t), jit=.06)
        sail(S, z0+.5, z0+SL-.6, 3, lambda z: sum(curve(B, (z-Z0)/tot)[a]*w for a, w in ((1, .95), (3, 1))), lambda z: 1.5-.02*(z-Z0) if i < 5 else 1.3)
        if i < 5:
            for _ in range(5-i):
                z = z0+rnd(.6, SL-.6); x, t, b, c = curve(B, (z-Z0)/tot); a = rnd(-1.2, 1.2); S.barnacle((sin(a)*x*.98, c+cos(a)*t*.98, z), (sin(a), cos(a), 0), rnd(.12, .25))
        if i in (0, 2):  # ragged pectoral / pelvic flukes
            for s in (-1, 1):
                x, t, b, c = curve(B, i/6+.05); L = 3.8 if i == 0 else 2.0; o = V((s*x*.9, c-.5, z0+1.5))
                S.fin([o, o+V((0, -.1, 1.6*L/3.8)), o+V((s*L*.55, -.7, L*.75)), o+V((s*L*.62, -.6, L*.55)), o+V((s*L, -.9, L*.78)), o+V((s*L*.8, -.6, L*.32))], .22, [BK, BK, '#5b625c', SD, '#6d7468', BK])
        if i == 5:       # eel tail blade
            y = -.7; e = z0+SL
            S.fin([(0, y+.5, z0+1.4), (0, y-.5, z0+1.4), (0, y-1.7, z0+3.6), (0, y-1.1, e+.2), (0, y-1.5, e+1.6), (0, y+.1, e+1.0), (0, y+1.7, e+2.3), (0, y+1.3, e), (0, y+1.9, z0+3.7)], .16, [SD, SD, '#6d5a58', SD, '#7d6a66', SD, '#7d6a66', SD, '#6d5a58'])
        segs.append(S)
    build('leviathan', [r, j]+segs, ao=2.6, lo=.32, rays=22, var=.18, vs=1.1)
def _p(x, k): return math.copysign(abs(x)**k, x)

# ------------------------------------------------------------------ tentacle
def tentacle():
    BK, MD, PL = '#2d3338', '#4a474d', '#a58d87'; ps = []; L = 1.5
    cen = lambda y: V((.55*sin(y*.42)*smooth(0, 10, y), y, -1.7*smooth(7, 14.4, y)*((y-7)/7.4 if y > 7 else 0)+.35*sin(y*.5)))
    rad = lambda y: max(.035, .82*(1-(y+1)/15.4)**.85)
    ys = [-1+L*i for i in range(11)]
    for i in range(10):
        P = Part(f'T{i}', cen(ys[i]) if i else (0, -1, 0), f'T{i-1}' if i else None); n = 7 if i < 6 else 6
        if i == 0: P.pivot = V((0, 0, 0)); P.pivot = V((0, 0, 0))
        q = []; cs = []
        for m, f in enumerate((-.10, .45, 1.0) if i else (0, .5, 1.0)):
            y = ys[i]+f*L; c = cen(y); R = rad(y)*(.97 if f < 0 else 1); d = (cen(y+.05)-cen(y-.05)).normalized(); a = V((1, 0, 0)); a = (a-d*a.dot(d)).normalized(); b = a.cross(d)  # b ~ +-Z
            if b.z > 0: b = -b
            ring = [c+a*sin(2*pi*k/n)*R+b*cos(2*pi*k/n)*R*(.86 if cos(2*pi*k/n) > .5 else 1.05) for k in range(n)]; q.append(ring)
            cs.append([mix(mix(PL, MD, smooth(.75, .15, cos(2*pi*k/n))), BK, smooth(.1, -.7, cos(2*pi*k/n)+.5*nz(p, 1.3))) for k, p in enumerate(ring)])
        if i == 9: q[-1] = [cen(ys[10])]; cs[-1] = [col(MD)]
        P.loft(q, cs, jit=.07, cap0=False)
        for k in range(3):   # paired suckers on -Z
            y = ys[i]+L*(k+.5)/3; c = cen(y); R = rad(y); s = -1 if (k+i) % 2 else 1; rr = R*.42
            d = (cen(y+.05)-cen(y-.05)).normalized(); f = V((0, 0, -1)); f = (f-d*f.dot(d)).normalized(); a = d.cross(f); nr = (f+a*s*.50).normalized(); u = nr.cross(d).normalized(); w = d; o = c+nr*R*.86
            g = lambda kk, h: [o+(u*cos(2*pi*e/6)+w*sin(2*pi*e/6))*rr*kk+nr*rr*h for e in range(6)]
            P.loft([g(.9, -.1), g(.95, .42), [o+nr*rr*.05]], ['#6d5653', '#c2aaa0', '#1f1214'], cap0=False)
            if i > 2 and k == 1: P.spike(o+nr*rr*.1, o+nr*rr*1.6-w*rr*.7, rr*.26, '#8f8a6c', c2='#d2ccb0')
        if i < 5:
            for _ in range(1): y = ys[i]+rnd(.2, 1.3); a = rnd(-1.2, 1.2); P.barnacle(cen(y)+V((sin(a), 0, cos(a)))*rad(y)*1.0, (sin(a), .2, cos(a)), rnd(.05, .11), '#8f9088')
        ps.append(P)
    build('tentacle', ps, ao=.9, lo=.35, var=.2, vs=2)

# ------------------------------------------------------------------ eye_thing
def eye_thing():
    F, D, P_ = '#7f6a66', '#3d3b40', '#a88a82'
    r = Part('EyeThing'); E = V((0, 2.28, -.12)); e = Part('Eye', E, 'EyeThing'); R0 = .60
    path = [(0, -.5, .05), (.05, .1, .10), (.10, .75, .16), (.02, 1.35, .20), (-.02, 1.75, .14), (0, 2.1, .02)]
    r.tube(path, [.46, .34, .23, .20, .27, .52], lambda p: mix(D, F, smooth(-.2, 1.8, p[1])+.5*nz(p, 3)), n=7)
    for k in range(3):   # twisted sinews
        pts = []
        for i in range(6):
            t = i/5; y = lerp(-.45, 2.0, t); x, z = [sum(v) for v in zip((0, 0), curve([(q[1], q[0], q[2]) for q in path], y))]; w = curve([(-.5, .44), (.1, .33), (.75, .22), (1.35, .19), (1.75, .27), (2.1, .50)], y)[0]*1.02; a = k*2.1+t*3.3; pts.append((x+sin(a)*w, y, z+cos(a)*w))
        r.tube(pts, [.10, .08, .065, .06, .065, .03], [sh(D, .9), D, P_, P_, F, D], n=3, cap0=False, cap1=False)
    for i in range(6):   # roots / feelers at the waterline
        a = i*pi/3+.3; r.tube([(sin(a)*.25, .15, cos(a)*.25+.05), (sin(a)*.62, .02, cos(a)*.62+.05), (sin(a+.3)*1.0, -.22, cos(a+.3)*1.0)], [.10, .07, 0], [D, sh(D, 1.2), '#26282c'], n=3, tip=True)
    # eyeball: polar rings around -Z
    ring = lambda an, k=1.0, n=12: [E+V((sin(2*pi*i/n)*sin(an), cos(2*pi*i/n)*sin(an), -cos(an)))*R0*k for i in range(n)]
    W = '#c8c6b4'; def_v = lambda i, an: mix(W, '#8f4a44', max(0, .75*nz((i*1.7, an*5, 0), 1.0)+.25)*smooth(.6, 1.5, an))
    A = [.50, .90, 1.4, 2.0]
    e.loft([ring(a) for a in A]+[[E+V((0, 0, R0))]], [[mix('#6b6a55', W, .2)]*12]+[[def_v(i, a) for i in range(12)] for a in A[1:]]+[col('#8f4a44')], cap0=False, jit=.03)
    e.loft([ring(.50, 1.0), ring(.36, 1.03), ring(.22, 1.035)], [['#4c5a3c']*12, ['#c4cf7a' if i % 2 else '#97a65a' for i in range(12)], ['#e2dc94']*12], cap0=False, cap1=False, mat=1, jit=0)
    e.loft([ring(.24, 1.0), [E+V((0, 0, -R0*.98))]], '#040505', cap0=False, ao=False)
    pt = [V((-.30, .06, -.555)), V((0, .025, -.64)), V((.30, .06, -.555)), V((.13, -.035, -.625)), V((0, -.09, -.64)), V((-.13, -.035, -.625))]
    e.card([E+q for q in reversed(pt)], '#040505', both=True, jit=0)   # sagging bar pupil
    # lids: thick folds, wider than the ball, with finger-like lashes
    for s, c0, c1 in ((1, .30, 1.9), (-1, .62, 1.7)):
        rows = []
        for j in range(3):
            el = lerp(c0, c1, j/2); row = []
            for i in range(8):
                a = (i-3.5)/3.5*1.42; ee = el*cos(a*.85)+.10*(1-cos(a)); row.append(E+V((sin(a)*(.55+.45*cos(ee)), s*sin(ee)*cos(a*.35), -cos(a)*cos(ee)))*R0*(1.15 if j else 1.10))
            rows.append(row)
        r.sheet(rows, lambda q: (E-q)*.075, lambda p: mix(P_, D, smooth(.25, .75, abs(p[1]-E.y))+.4*nz(p, 4)))
        for i in range(8):
            b = rows[0][i]; o = (b-E).normalized(); l = .30+.10*sin(i*2.1); r.tube([b-o*.03, b+o*l*.55+V((0, s*.09, 0)), b+o*l*.8+V((0, s*.30, -.02))], [.032, .022, 0], [P_, F, '#2a2426'], n=3, tip=True, cap0=False)
    build('eye_thing', [r, e], ao=.4, lo=.35, var=.16, vs=4)

# ------------------------------------------------------------------ follower
def follower():
    BK, SD = '#1f282c', '#3e4a4a'; r = Part('Follower')
    top = lambda z: .10+1.05*math.exp(-((z+1.1)/1.35)**2)+.55*math.exp(-((z-1.9)/1.0)**2)+.30*math.exp(-((z-3.6)/.7)**2)+.30*math.exp(-((z+3.7)/.55)**2)
    zs = [-4.88, -4.65, -4.2, -3.6, -2.9, -2.2, -1.5, -.8, 0, .9, 1.7, 2.4, 3.1, 3.8, 4.4]
    wd = lambda z: 1.25*max(.0, 1-(z/4.9)**2)**.6*(1+.15*sin(z*2))+.05
    r.loft([ringz(z, wd(z), (top(z)+.45)*(1 if z > -4.6 else .75 if z > -4.8 else .35), .35 if z > -4.8 else .15, cy=-.5, n=10, pw=1.12) for z in zs], lambda p: mix(mix(SD, BK, smooth(-.4, .5, p[1]+.4*nz(p, 1.4))), '#6c7468', .8*max(0, nz(p, 2.3, 7))), jit=.07)
    prev = None
    for i in range(15):
        z = -3.3+i*.5; hgt = (.35+.75*math.exp(-((z+.6)/1.9)**2))*rnd(.75, 1.2); b = V((rnd(-.05, .05), top(z)-.10, z)); t = b+V((rnd(-.12, .12), hgt, hgt*.8))
        r.spike(b, t, .085, BK, bend=(0, .10, -.05), c2='#8a8c7a', n=4)
        if prev and i % 5 != 4: r.card([prev[0], prev[0].lerp(prev[1], .7), (prev[1]*.35+prev[0]*.65+t*.35+b*.65)/2, b.lerp(t, .7), b], ['#20282b', '#574848', '#6b5654', '#574848', '#20282b'], both=True)
        prev = (b, t)
        if i % 2 == 0:
            for s in (-1, 1): w = wd(z); r.spike((s*w*.55, top(z)*.55-.12, z), (s*(w*.55+.28), top(z)*.55+.12, z+.30), .07, BK, n=3, c2='#8a8c7a')
    for s in (-1, 1):   # eyes just under the surface
        for x, y, z, R_ in ((.44, -.14, -4.10, .085), (.60, -.10, -3.72, .055), (.33, .06, -4.20, .045)): r.blob((s*x, y, z), (R_, R_, R_), '#b8c98a', mat=1, seg=5, rings=3, jit=0)
        for k in range(3): z = -.8+k*1.6; o = V((s*wd(z)*.8, -.45, z)); r.fin([o, o+V((0, 0, .6)), o+V((s*1.0, -.12, 1.25)), o+V((s*.85, -.05, .5))], .08, [BK, BK, '#6b5654', SD])
    for _ in range(12):
        z = rnd(-2.6, 3); a = rnd(-1, 1); h = top(z)+.45; r.barnacle((sin(a)*wd(z)*.93, -.5+cos(a)*h*.95, z), (sin(a), cos(a), 0), rnd(.05, .10))
    build('follower', [r], ao=.9, lo=.35, var=.2, vs=2)

# ------------------------------------------------------------------ whale_carcass
def whale_carcass():
    """lies belly-up along Z, head at -Z; flesh gone amidships"""
    SK, FL, BO, BB = '#454b50', '#8f5a50', '#c3bca4', '#b89c86'; r = Part('WhaleCarcass')
    def skin(p): return mix(mix(SK, '#74776f', smooth(.7, 1.7, p[1])+.6*nz(p, 1.2)), '#6a3f3a', max(0, nz(p, 2.1, 5)-.15)*2)
    g = lambda R: [V((p.x, max(-.12, p.y), p.z)) for p in R]
    # front: throat with pleats, jaw line
    pl = lambda z, x, h, n=14: g(ringz(z, x, h, .7, cy=.55, n=n, pw=.85))
    def fc(p):
        c = skin(p)
        if p[1] > .75: c = sh(mix(c, '#9a968a', .5), .72+.40*(int((p[0]+5)*4.2) % 2))
        return c
    r.loft([pl(-6.6, .35, .15), pl(-6.2, .85, .55), pl(-5.2, 1.35, 1.05), pl(-3.9, 1.62, 1.45), pl(-2.7, 1.70, 1.50), pl(-2.2, 1.66, 1.30), pl(-2.35, 1.35, .95), pl(-1.9, .9, .25)], lambda p: fc(p) if p[2] < -2.6 or p[1] < .2 else (mix(BB, FL, .5+nz(p, 3)) if p[2] < -2.25 else sh(FL, .55)), jit=.06)
    # bare jawbones peeling away from the lips
    for s in (-1, 1):
        r.tube([(s*1.45, .55, -2.9), (s*1.75, .72, -4.2), (s*1.42, .66, -5.7), (s*.55, .50, -7.0), (s*.12, .42, -7.25)], [.13, .15, .13, .10, .05], [sh(BO, .8), BO, sh(BO, 1.05), BO, sh(BO, .8)], n=5)
        for i in range(9):  # baleen
            z = -3.3-.36*i; x = curve([(-6.4, .82), (-5.2, 1.38), (-3.0, 1.62)], z)[0]; r.card([(s*x, .62, z), (s*x, .62, z-.30), (s*(x+.10), .05+rnd(0, .22), z-.17)], ['#4d4638', '#4d4638', '#8f8468'], both=True)
        o = V((s*1.6, .4, -2.8)); r.fin([o, o+V((0, 0, .9)), o+V((s*1.5, -.42, 1.9)), o+V((s*1.75, -.45, 1.5))], .16, [SK, SK, '#5b5f5e', SK])
        r.blob((s*1.63, .42, -3.35), (.07, .13, .16), '#0f0d0e', seg=6, rings=3, ao=False)
    # open hull amidships: thick torn sheet
    rows = []; J = 11
    for z, x, h in ((-2.4, 1.62, .95), (-1.5, 1.60, .55), (-.6, 1.55, .80), (.4, 1.42, .45), (1.3, 1.25, .72), (2.2, 1.08, .95), (2.7, .96, 1.05)):
        r_ = []
        for j in range(J):
            a = (j-5)/5; e = abs(a) == 1; r_.append(V((x*(math.copysign(min(1, abs(a)*1.35), a))*(1.04 if e else 1), h+rnd(-.16, .22) if e else (h*.55 if abs(a) > .75 else (.10 if abs(a) > .55 else -.05)), z)))
        rows.append(r_)
    n = len(rows)*J
    k0 = [skin(q) for R in rows for q in R]; k1 = [mix(FL, '#4a2523', .5+1.2*nz(q, 2)) if 1 <= i % J <= J-2 else col(BB) for i, q in enumerate(q for R in rows for q in R)]
    r.sheet(rows, lambda q: V((-math.copysign(.16, q.x) if abs(q.x) > .3 else 0, .14 if q.y < .3 else .02, 0)), k0+k1)
    # spine inside
    for i in range(9): z = -1.9+i*.53; r.box((rnd(-.03, .03), .22, z), (.26, .24, .34), sh(BO, .82), taper=.75); 
    for i in range(1, 9, 2): z = -1.9+i*.53; r.box((0, .26, z), (.85, .06, .13), sh(BO, .75))
    # ribs
    for i in range(8):
        z = -1.75+i*.56; k = 1-.045*i; H = (2.15-.09*abs(i-2.5)**1.5)
        for s in (-1, 1):
            if (i, s) in ((5, 1),): continue
            br = {(2, -1): .62, (6, 1): .5, (4, -1): .8}.get((i, s), 1); W = 1.42*k; lean = rnd(-.10, .10)
            P = [(s*.16, .28, z), (s*W*.72, .30, z+.02), (s*W*1.02, .95, z+.08+lean*.5), (s*W*.86, H*.80, z+.16+lean), (s*W*.40, H, z+.24+lean)]
            if br < 1: P = P[:3]+[tuple(V(P[2]).lerp(V(P[3]), br))]
            r.tube(P, [.06, .085, .085, .070, .035][:len(P)], [sh(FL, .8), mix(BO, FL, .45), BO, sh(BO, 1.08), sh(BO, 1.0)], n=4)
    # tail
    tl = [(2.45, .98, 1.10, .5), (3.4, .78, .85, .45), (4.6, .46, .52, .40), (5.6, .24, .25, .30), (6.1, .20, .12, .22)]
    r.loft([g(ringz(2.75, .60, .45, .4, cy=.45, n=12))]+[g(ringz(z, x, t, c, cy=c, n=12, pw=.9)) for z, x, t, c in tl], lambda p: (sh(FL, .6) if p[2] == 2.75 else mix(BB, FL, .4+nz(p, 3)) if p[2] < 2.5 else skin(p)), jit=.06)
    for s in (-1, 1): r.fin([(0, .22, 5.7), (0, .20, 6.35), (s*.75, .16, 6.75), (s*1.75, .05, 7.0), (s*1.35, .12, 6.2), (s*.5, .22, 5.75)], .12, [SK, SK, '#5b5f5e', SK, '#5b5f5e', SK])
    build('whale_carcass', [r], ao=1.3, lo=.33, ground=0, var=.2, vs=2)

# ------------------------------------------------------------------ sea_idol
def sea_idol():
    """'Han som ikke ser': hides its eyes with one pair of hands and holds its belly-mouth open with the other"""
    G, D, L = '#4f6b5e', '#243530', '#86a08c'; r = Part('SeaIdol')
    def st(p): return mix(mix(D, G, smooth(0, .5, p[1])+.7*nz(p, 6)), L, max(0, nz(p, 11, 4))*1.1)
    r.loft([ringy(0, .30, .29, .29, n=10, pw=.85), ringy(.10, .32, .31, .31, n=10, pw=.85, fold=.03), ringy(.125, .275, .265, .265, n=10, pw=.85), ringy(.17, .26, .25, .25, n=10)], lambda p: sh(st(p), .85))
    for i in range(10): a = 2*pi*(i+.5)/10; o = V((sin(a)*.300, .055, cos(a)*.290)); r.blob(o, (.045, .035, .045), lambda p: st(p), seg=4, rings=2)   # ring of drowned heads
    pr = [(.16, .235, .215, .22), (.28, .265, .250, .235), (.44, .245, .235, .21), (.60, .195, .165, .165), (.72, .205, .145, .15), (.79, .13, .10, .11), (.83, .085, .08, .085)]
    q = [ringy(y, x, f, b, n=12) for y, x, f, b in pr]; cs = [[st(p) for p in R] for R in q]
    for i, w, dz in ((1, .4, .02), (2, .8, .05), (3, .35, .02)): q[i][0].z += dz*2.0; cs[i][0] = col('#0b1210')
    r.loft(q, cs)
    # belly mouth lips and stone teeth
    for s in (-1, 1):
        r.tube([(s*.012, .215, -.236), (s*.075, .31, -.250), (s*.085, .42, -.240), (s*.055, .54, -.195), (s*.008, .625, -.160)], [.012, .026, .028, .022, .010], [G, L, L, L, G], n=4)
        for i in range(5): y = .27+.068*i; w = curve([(.215, .02), (.31, .070), (.42, .080), (.54, .05), (.62, .01)], y)[0]; z = curve([(.215, .238), (.31, .262), (.42, .252), (.54, .205), (.62, .165)], y)[0]; r.spike((s*w, y, -z), (s*w*.12, y+s*.016, -z+.004), .022, L, n=3, c2='#a9b9a0')
    # folded legs like a seal's flippers
    for s in (-1, 1): r.tube([(s*.20, .24, -.02), (s*.29, .22, -.17), (s*.15, .185, -.30)], [.085, .075, .03], st, n=5)
    # head: tall limpet-like hood, sealed face
    r.loft([ringy(.80, .075, .085, .08, n=12), ringy(.86, .115, .125, .12, n=12), ringy(.95, .135, .130, .15, n=12, fold=.05, folds=6), ringy(1.05, .118, .105, .145, cz=.015, n=12, fold=.07, folds=6), ringy(1.15, .070, .06, .09, cz=.045, n=12, fold=.07, folds=6), [V((0, 1.22, .085))]], st)
    r.tube([(-.055, .842, -.112), (0, .855, -.130), (.055, .842, -.112)], [.006, .010, .006], '#0b1210', n=4, ao=False)
    # upper arms -> hands over the eyes ; lower arms -> hands prying the mouth
    for s in (-1, 1):
        r.tube([(s*.15, .73, .0), (s*.27, .74, -.08), (s*.215, .80, -.20), (s*.110, .915, -.165)], [.045, .042, .034, .026], st, n=4)
        for f in range(4): r.tube([(s*(.105-.004*f), .905+.022*f, -.158), (s*(.045), .915+.021*f, -.160-.004*f), (s*.006, .925+.020*f, -.146)], [.014, .014, 0], sh(L, .95), n=3, tip=True, cap0=False)
        r.tube([(s*.17, .60, .02), (s*.33, .47, -.07), (s*.24, .37, -.235), (s*.135, .38, -.262)], [.042, .040, .032, .026], st, n=4)
        for f in range(4): r.tube([(s*.145, .345+.024*f, -.262), (s*.098, .340+.027*f, -.284), (s*.066, .340+.027*f, -.258)], [.014, .013, 0], sh(L, .95), n=3, tip=True, cap0=False)
    for p in ((.2, .15, -.2), (.24, .32, .1), (-.09, 1.02, .11), (.1, .62, .14)): r.barnacle(p, (p[0], .1, p[2]), .026)
    build('sea_idol', [r], ao=.22, lo=.25, ground=0, var=.25, vs=12)

JOBS = {f.__name__: f for f in (drowned, leviathan, tentacle, eye_thing, follower, whale_carcass, sea_idol)}
