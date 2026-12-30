from kit_props import *
CREAM, TAR, GREEN, FOUL = '#c9bd9c', '#2b2825', '#2f6b4a', '#6b3a30'
MAN = '#8a7a5c'
def paint(c, wear=.35, under='#8d7f69'): return mix(sh(c, rnd(.88, 1.08)), under, wear*rnd(0, 1)**2.2)
def hulltext(P, H, s, t0, v0, dt, dv, c, off=.045):
    """letters painted on the hull skin on both bows; dt/dv = grid cell in hull parameters"""
    n = len(s)*3-1
    for sd in (-1, 1):
        q = lambda gx, gy: H.pt(t0+(gx if sd < 0 else n-gx)*dt, v0+gy*dv, sd, off)
        for i, ch in enumerate(s):
            for st in FONT[ch].split():
                a, b = (i*3+int(st[0]), int(st[1])), (i*3+int(st[2]), int(st[3])); L = math.hypot(b[0]-a[0], b[1]-a[1]); d = ((b[0]-a[0])/L*.3, (b[1]-a[1])/L*.3); r = (-d[1], d[0])
                P.quad([q(a[0]-d[0]-r[0], a[1]-d[1]-r[1]), q(b[0]+d[0]-r[0], b[1]+d[1]-r[1]), q(b[0]+d[0]+r[0], b[1]+d[1]+r[1]), q(a[0]-d[0]+r[0], a[1]-d[1]+r[1])], (sd, .1, 0), c, ao=False, jit=.1)

PAINT = ('Paint_Skrog', 'Paint_List', 'Paint_Hus', 'Paint_Navn')     # flater spilleren kan male om, materiale 2 til 5
def terna_hull():
    return Hull(9, [(0, .05), (.035, .34), (.09, .68), (.17, 1.0), (.27, 1.24), (.38, 1.40), (.5, 1.47), (.62, 1.47), (.74, 1.41), (.87, 1.24), (1, .92)],
             [(0, 1.72), (.09, 1.54), (.17, 1.42), (.27, 1.31), (.38, 1.22), (.5, 1.17), (.62, 1.16), (.74, 1.19), (.87, 1.26), (1, 1.36)],
             [(0, -.45), (.09, -.62), (.27, -.80), (.74, -.85), (.87, -.7), (1, -.30)], [(0, 0), (.17, .22), (.5, .8), (.8, .7), (1, .55)], [(0, 1.0), (.17, .45), (.3, 0), (.75, 0), (1, -.75)])
def boat():
    P = Part('Boat'); TS = [0, .035, .09, .17, .27, .38, .5, .62, .74, .87, 1]; H = terna_hull()
    VS = [0, .30, .48, .57, .66, .75, .84, .92, 1]
    def hc(j, t, sd):
        if j < 1: return paint(FOUL, .3, '#4d4a3c')
        if j < 3: return paint(TAR, .3, '#54483b')
        if j == 7: return paint(TAR, .25, '#6a5b48')
        return paint(CREAM, .45)
    cream = lambda j: j >= 3 and j != 7
    H.strakes(P, TS, VS, hc, lip0=3, skip=lambda i, j, s: cream(j)); P.dm = 2; H.strakes(P, TS, VS, hc, lip0=3, skip=lambda i, j, s: not cream(j)); P.dm = 0
    # transom, planked across
    for j, (a, b) in enumerate(zip(VS, VS[1:])):
        q = [H.pt(1, a, -1, .022), H.pt(1, a, 1, .022), H.pt(1, b, 1, .022), H.pt(1, b, -1, .022)]; P.dm = 2*cream(j); P.quad(q, (0, 0, 1), hc(j, 1, 1)); P.dm = 0
    H.stem(P, 0, [0, .25, .5, .75, 1.0, 1.10], .13, .09, sh(TAR, 1.15)); H.stem(P, 1, [0, .35, .7], .12, .06, TAR, fwd=1)
    H.keel(P, TS, .13, .20, [sh(TAR, rnd(.8, 1.1)) for _ in TS])
    P.box((0, -.40, 4.52), (.06, 1.05, .40), sh(FOUL, .8)); P.box((0, .15, 4.45), (.07, .5, .10), TAR)      # rudder
    P.bar((0, -.94, 3.2), (0, -.94, 4.65), .07, .09, TAR)
    # deck, watertight: runs right into the hull skin
    D = lambda t: .70+.32*smooth(.34, .03, t)
    NP = 8
    dk = [[weather('#8b7a5e', .5, '#8d8b80') for _ in range(NP)] for _ in range(3)]
    for i, (a, b) in enumerate(zip(TS, TS[1:])):
        L = [H.edge(t, D(t), -1, .02) for t in (a, b)]; R = [H.edge(t, D(t), 1, .02) for t in (a, b)]
        for q in range(NP if i > 1 else 3):
            m = NP if i > 1 else 3; f = [L[0].lerp(R[0], q/m), L[0].lerp(R[0], (q+1)/m), L[1].lerp(R[1], (q+1)/m), L[1].lerp(R[1], q/m)]; P.quad(f, UP, sh(dk[(i+q) % 3][q], rnd(.92, 1.06)))
        for sd in (-1, 1):   # bulwark inside
            d0, d1, s0, s1 = H.edge(a, D(a), sd, .03), H.edge(b, D(b), sd, .03), H.pt(a, 1, sd), H.pt(b, 1, sd)
            for s_ in (s0, s1): s_.x = sd*max(0, abs(s_.x)-.05)
            k = paint('#7f8f7e', .5); P.quad([d0, d1, s1, s0], (-sd, .15, 0), [sh(k, .7)]*2+[k]*2)
        if i > 1 and i < 9:
            for sd in (-1, 1): p = H.edge(a, D(a), sd, .08); s_ = H.pt(a, 1, sd); P.bar(p, (s_.x-sd*.10, s_.y, s_.z), .07, .07, paint('#7f8f7e', .5), up=(0, 0, 1), skip_ends=True)
    e0, e1 = H.edge(1, .7, -1, .02), H.edge(1, .7, 1, .02); y = 1.36
    P.quad([e0+V((0, 0, -.05)), e1+V((0, 0, -.05)), V((.9, y, 4.45)), V((-.9, y, 4.45))], (0, 0, -1), paint('#7f8f7e', .5))
    # green gunwale + rubbing strake
    for sd in (-1, 1):
        cs = [sh(GREEN, rnd(.85, 1.15)) for _ in TS]; P.dm = 3; H.strip(P, TS, 1, .06, .11, .085, cs, sd, .03); P.dm = 0; H.strip(P, TS, .80, .055, .01, .05, [sh(MAN, rnd(.6, .9)) for _ in TS], sd)
    P.dm = 3; P.box((0, 1.39, 4.47), (1.98, .085, .17), GREEN); P.dm = 5; hulltext(P, H, 'TERNA', .075, .60, .0105, .058, '#23211f')
    text(P, 'TERNA', (0, 1.02, 4.515), (1, 0, 0), .17, '#23211f', (0, 0, 1), w=.17); P.dm = 0
    # bow pulpit rail, aft quarter rail
    for sd in (-1, 1):
        top = []
        for t in (.02, .10, .19, .28):
            b = H.pt(t, 1, sd); b.x -= sd*.03; q = b+V((0, .34-.5*max(0, t-.19), 0)); top.append(q); P.tube([b, q], .016, '#4a4c4a', n=3, cap0=False, cap1=False)
        P.tube(top+[H.pt(.33, 1, sd)+V((-sd*.03, .06, 0))], .019, '#55584f', n=3, cap0=False)
        top = []
        for t in (.80, .90, .995):
            b = H.pt(t, 1, sd); b.x -= sd*.03; q = b+V((0, .42, 0)); top.append(q); P.tube([b, q], .016, '#4a4c4a', n=3, cap0=False, cap1=False)
        P.tube(top, .019, '#55584f', n=3)
    P.tube([H.pt(.02, 1, sd)+V((-sd*.03, .34, 0)) for sd in (-1, 1)], .019, '#55584f', n=3)
    # foredeck: hatch, windlass, anchor, rope
    y = .72; P.box((0, y+.10, -1.75), (1.20, .22, 1.10), paint('#6e6047', .3), skip='d')
    for i in range(5): P.box((-.52+.26*i, y+.235, -1.75), (.25, .05, 1.2), weather('#7a8574', .6), wob=.006, skip='d')
    for z in (-2.1, -1.4): P.box((0, y+.275, z), (1.26, .035, .07), '#3a3a38')
    P.box((0, .93, -3.0), (.62, .10, .34), '#4a4136')
    for x in (-.27, .27): P.box((x, 1.10, -3.0), (.09, .38, .22), '#574a3a', taper=.7)
    P.lathe((-.42, 1.18, -3.0), [(.10, 0), (.07, .08), (.07, .76), (.10, .84)], ['#5d5444', '#6b5f4a', '#6b5f4a', '#5d5444'], n=5, axis='x')
    P.torus((.62, .83, -2.55), .17, .045, '#8c7a55', axis='y', n=9, m=4)
    A = V((-.52, 1.0, -3.2)); P.bar(A, A+V((.18, .55, .55)), .05, .05, '#3f3d3b'); P.bar(A+V((-.22, .02, -.12)), A+V((.24, .02, .06)), .06, .05, '#3f3d3b')
    # crane arm (port)
    X, Z = -1.12, -.55; P.tube([(X, .70, Z), (X, 2.30, Z)], [.065, .05], [TAR, '#4a463e'], n=6, cap0=False)
    tip = V((-2.02, 2.72, -1.05)); P.bar((X, 2.12, Z), tip, .08, .10, '#6d6250', w2=.05); P.tube([(X, 1.55, Z), V((X, 2.12, Z)).lerp(tip, .5)], .028, '#4a463e', n=4)
    P.rope((X, 2.30, Z), tip, .010, '#a39269', seg=1); P.rope(tip, tip-UP*.75, .010, '#a39269', seg=1); P.box(tip-UP*.80, (.08, .14, .06), '#4d4335'); P.torus(tip-UP*.94, .05, .014, '#33322f', axis='z', n=5, m=3)
    P.lathe((X+.02, 1.28, Z+.02), [(.12, 0), (.05, .04), (.05, .18), (.12, .22)], '#3b3a38', n=7, axis='x'); P.bar((X+.25, 1.28, Z+.02), (X+.25, 1.50, Z+.12), .025, .025, '#3b3a38')
    wheelhouse(P)
    # mizzen with furled tan sail
    zc = 3.35; P.tube([(0, .70, zc), (0, 3.2, zc+.03), (.02, 5.6, zc+.10)], [.08, .07, .04], ['#6b5a42', '#7d6a4c', '#8b7a5c'], n=6, cap0=False); P.lathe((.02, 5.6, zc+.1), [(.05, 0), (.05, .05), (0, .09)], '#c7b98f', n=5)
    P.tube([(0, 1.95, zc+.05), (0, 2.12, zc+1.55)], .035, '#7d6a4c', n=5)
    sl = [(0, .02, .04), (.10, .13, .1), (.35, .16, .28), (.6, .13, .55), (.8, .15, .8), (1.0, .09, 1.1), (1.0, .03, 1.38)]
    P.tube([(rnd(-.02, .02), 2.02+.17*z/1.5+r*.9, zc+z) for a, r, z in sl], [r for a, r, z in sl], [sh('#7d4a33', rnd(.75, 1.15)) for _ in sl], n=7)
    P.tube([(0, 2.1, zc+.02), (.03, 2.9, zc+.10), (.02, 3.5, zc+.08)], [.13, .07, .02], [sh('#7d4a33', .8), '#86513a', '#7d4a33'], n=6)
    for z in (.28, .6, .95): P.torus((0, 2.02+.17*z/1.5+.12, zc+z), .155 if z < .9 else .125, .014, '#b7a57c', axis='z', n=6, m=3)
    # signal mast on the wheelhouse roof, lantern, rigging
    P.tube([(0, 2.96, 1.05), (.03, 4.75, 1.12)], [.05, .032], ['#7d6a4c', '#8b7a5c'], n=6, cap0=False); P.bar((-.55, 4.25, 1.10), (.58, 4.29, 1.10), .035, .04, '#7d6a4c')
    lamp = V((.02, 4.02, .74)); P.bar((.02, 4.35, 1.12), (.02, 4.33, .70), .035, .04, '#3b3a38'); P.rope((.02, 4.33, .74), lamp+UP*.24, .008, '#33322f', seg=1); lantern(P, lamp, 1.35)
    bow = V((0, 1.83, -4.5)); mt = V((.03, 4.7, 1.12)); ms = V((.02, 5.5, zc+.1)); RP = dict(r=.0085, c='#4d463a', ao=False)
    P.rope(mt, bow, seg=3, sag=.05, **RP); P.rope(mt, ms, seg=2, sag=.06, **RP)
    for sd in (-1, 1): P.rope(ms-UP*.3, H.pt(.88, 1, sd), seg=1, **RP); P.rope(ms-UP*.3, H.pt(.78, 1, sd), seg=1, **RP); P.rope((sd*.55, 4.27, 1.1), (sd*.9, 2.95, .5), seg=1, **RP)
    # fenders
    for sd, zs in ((-1, (-2.0, .1, 2.6)), (1, (-1.8, .5, 2.8))):
        for i, z in enumerate(zs):
            t = (z+4.5)/9; q = H.pt(t, H.v_at(t, .62), sd)
            if i != 1: P.torus(q+V((sd*.09, 0, 0)), .22, .085, sh('#26272a', rnd(.8, 1.2)), axis='x', n=8, m=4); top = q+V((sd*.09, .22, 0))
            else: P.tube([q+V((sd*.12, y, 0)) for y in (.30, .22, 0, -.24, -.32)], [.03, .10, .12, .10, .03], ['#8c7a55', '#a08c62', '#8c7a55', '#7a6a4a', '#5a4e38'], n=6); top = q+V((sd*.12, .3, 0))
            P.rope(top, H.pt(t, 1, sd)+V((sd*.05, .07, 0)), .014, '#a39269', seg=1)
    # aft deck clutter: fish crates, net heap, boat hook
    for x, y, z, r in ((-.72, .70, 3.55, 8), (-.70, .96, 3.57, -5)):
        q = T((x, y, z)) @ RY(r); o = P.M; P.M = q
        for s_ in (-1, 1): P.box((0, .13, s_*.27), (.42, .24, .03), weather('#8f8064', .5)); P.box((s_*.21, .13, 0), (.03, .24, .52), weather('#8f8064', .5))
        P.box((0, .06, 0), (.40, .05, .52), '#59606a' if y > .8 else '#4a4236', skip='d'); P.M = o
        if y > .8:
            for i in range(3): P.tube([(x-.12+.12*i, y+.13, z-.2), (x-.1+.11*i, y+.17, z), (x-.12+.12*i, y+.12, z+.24)], [.012, .045, .012], ['#6d7a80', '#97a3a5', '#7c8788'], n=5)
    P.blob((.70, .78, 3.55), (.42, .24, .50), lambda p: mix('#4a5a50', '#7a6a4c', .5+nz(p, 5)), seg=8, rings=4, wob=.12)
    for i, a in enumerate((.3, 2.2, 4.4)): P.blob((.70+cos(a)*.33, .90, 3.55+sin(a)*.38), .055, '#b0894a' if i % 2 else '#8f5a3a', seg=5, rings=3)
    # moving parts
    hub = V((0, 1.83, .72)); W = Part('Wheel', hub, 'Boat'); W.torus(hub, .30, .024, '#7d5533', axis='z', n=14, m=4)
    for i in range(8):
        a = 2*pi*i/8; d = V((cos(a), sin(a), 0)); W.tube([hub+d*.05, hub+d*.29], .014, '#8c6238', n=4, cap0=False, cap1=False); W.tube([hub+d*.32, hub+d*.38, hub+d*.43], [.012, .021, .013], '#9a6d40', n=4)
    W.lathe(hub-V((0, 0, .05)), [(.06, 0), (.07, .05), (.045, .09)], ['#7d5533', '#b08d45', '#c9a552'], n=8, axis='z')
    pc = V((0, -.52, 4.18)); Q = Part('Propeller', pc, 'Boat'); Q.lathe(pc-V((0, 0, .10)), [(.06, 0), (.065, .10), (.045, .19), (0, .24)], '#8d7440', n=5, axis='z')
    for i in range(3):
        o = T(pc) @ RZ(120*i) @ RY(28); bl = [V((x, y, 0)) for x, y in ((-.03, .04), (.03, .04), (.12, .20), (.09, .33), (-.02, .36), (-.10, .22))]; q = [o @ p for p in bl]; n = o.to_3x3() @ V((0, 0, 1)); Q.quad(q, n, '#a08548'); Q.quad([p-n*.012 for p in q], -n, '#7d6836')
    P.tube([(0, -.50, 3.7), (0, -.52, 4.12)], .05, TAR, n=5, cap0=False)
    rb = V((1.36, 1.24, -.55)); R = Part('Rod', rb, 'Boat'); d = V((.42, .80, -.42)).normalized(); tip = rb+d*2.75+V((.12, -.10, -.1))
    pth = [rb-d*.12, rb+d*.45, rb+d*1.2, rb+d*2.0, tip]; R.tube(pth, [.021, .020, .015, .010, .005], ['#4a3423', '#4a3423', '#b08a4c', '#c29c5a', '#c8a868'], n=5)
    R.tube([rb-d*.13, rb+d*.12], .028, '#6b4a30', n=6); u = d.cross(UP).normalized(); r0 = rb+d*.32-d.cross(u)*.06; R.lathe(r0-V((.035, 0, 0)), [(.065, 0), (.03, .015), (.03, .055), (.065, .07)], '#a88a48', n=7, axis='x')
    for k in (1.2, 2.0): q = rb+d*k; R.torus(q+V((0, .025, 0)), .018, .004, '#3a3a3a', axis='x', n=5, m=3)
    for a, b in zip([r0]+[p+V((0, .03, 0)) for p in pth[2:4]], [p+V((0, .03, 0)) for p in pth[2:4]]+[tip]): R.rope(a, b, .0025, '#d8d4c4', seg=1, ao=False)
    R.rope(tip, tip-UP*.45, .0025, '#d8d4c4', seg=1, ao=False); R.spike(tip-UP*.45, tip-UP*.56, .022, '#a8443a', n=4)
    P.lathe((1.36, 1.14, -.55), [(.045, 0), (.045, .13)], '#3b3a38', n=6)
    def grade(p, n, c):
        if p.y < .30 and abs(p.x) > .02 and n.y < .5: c = mix(c, '#4a5a42', .55*smooth(.32, -.05, p.y)*(.5+nz(p, 3)))
        if .15 < p.y < .5: c = mix(c, '#b5b3a4', .18*max(0, nz((p.x*6, p.y, p.z*6), 1)))          # salt
        if p.y > .3 and n.y < .3: c = mix(c, '#5b4634', .30*max(0, nz((p.x*3, p.y*.4, p.z*3), 1, 4)+.05))   # rust/tar runs
        return c
    # slitasje og utstyr: bulkete blikk på taket, teine, tau, kasse, dekk og en ekstra lykt
    for i in range(9):
        x = -.98+.245*i; P.bar((x, 3.065-.10*(x/1.1)**2, .16), (x, 3.065-.10*(x/1.1)**2, 2.38), .05, .035, mix(sh('#7a3427', rnd(.75, 1.2)), '#96522b', rnd(0, .6)))
    P.box((.62, 3.085, 1.55), (.62, .03, .7), '#4c5653', rot=RY(7)); P.box((-.15, 3.09, .85), (.5, .03, .55), '#8a4a28', rot=RY(-11))
    for y_, r_ in ((3.13, .22), (3.19, .21), (3.25, .19)): P.torus((.62, y_, 1.55), r_, .035, sh('#9a8557', rnd(.75, 1.1)), axis='y', n=9, m=3)
    for z_ in (1.7, 2.0, 2.3): P.tube([(-.30, 3.05, z_), (-.28, 3.40, z_), (0, 3.52, z_), (.24, 3.40, z_), (.26, 3.05, z_)], .02, '#6d5a3f', n=3, cap0=False, cap1=False)
    for x_, y_ in ((-.28, 3.36), (0, 3.52), (.24, 3.36), (-.30, 3.2), (.26, 3.2)): P.bar((x_, y_, 1.66), (x_, y_, 2.34), .025, .025, '#6d5a3f')
    build('boat', [P, W, Q, R], [('CamFirst', (0, 2.35, 1.2), None), ('Lamp', lamp, None), ('RodTip', tip, 'Rod'), ('Exhaust', (-.62, 3.95, 1.95), None)], ao=.45, lo=.46, grade=grade, budget=5600, own=PAINT)
    print('  boat main', P.tris(), 'rod', R.tris(), 'wheel', W.tris())

def wheelhouse(P):
    WC, IN, TR = '#c4b996', '#8a6f4c', '#3f6b50'; hw, zf, zb, y0, ys, yt, yr = .95, .38, 2.25, .70, 1.86, 2.78, 2.92
    def wall(a, b, ya, yb, n, k, th=.05, ends=True):
        a, b, n = V((a[0], 0, a[1])), V((b[0], 0, b[1])), V(n); u = (b-a).normalized()
        for i in range(k):
            p, q = a.lerp(b, i/k), a.lerp(b, (i+1)/k); kc = paint(WC, .55)
            P.dm = 4; P.quad([p+UP*ya, q+UP*ya, q+UP*yb, p+UP*yb], n, [sh(kc, .8 if ya < 1 else 1)]*2+[kc]*2); P.dm = 0
        k = max(1, k//2)
        for i in range(k): p, q = a.lerp(b, i/k)-n*th, a.lerp(b, (i+1)/k)-n*th; P.quad([p+UP*ya, q+UP*ya, q+UP*yb, p+UP*yb], -n, sh(IN, rnd(.8, 1.1)))
        P.quad([a+UP*yb, b+UP*yb, b-n*th+UP*yb, a-n*th+UP*yb], UP, TR); P.quad([a+UP*ya, b+UP*ya, b-n*th+UP*ya, a-n*th+UP*ya], -UP, TR)
        if ends:
            for p, s in ((a, -1), (b, 1)): P.quad([p+UP*ya, p-n*th+UP*ya, p-n*th+UP*yb, p+UP*yb], u*s, TR)
    N, S = (0, 0, -1), (0, 0, 1)
    wall((-hw, zf), (hw, zf), y0, ys, N, 9); wall((-hw, zf), (hw, zf), yt, yr, N, 1)
    for s in (-1, 1):
        E = (s, 0, 0); X = s*hw; wall((X, zf), (X, zb), y0, ys, E, 9); wall((X, zf), (X, zb), yt, yr, E, 1); wall((X, 1.50), (X, zb), ys, yt, E, 3)
        wall((s*.36, zb), (s*hw, zb), y0, yr, S, 3)
        P.box((s*(hw-.03), (ys+yt)/2, zf+.03), (.06, yt-ys, .06), TR, skip='du'); P.box((s*.32, (ys+yt)/2, zf+.025), (.032, yt-ys, .04), TR, skip='du')
        P.bar((X-s*.02, ys, zf-.02), (X-s*.02, ys, 1.52), .10, .035, TR); P.box((s*(hw-.01), 1.81, zb-.01), (.07, 2.22, .07), TR, skip='du'); P.box((s*(hw-.01), 1.28, zf+.01), (.07, 1.16, .07), TR, skip='du')
        P.bar((s*.36, y0, zb+.0), (s*.36, 2.64, zb+.0), .06, .09, TR, up=(0, 0, 1))
    P.bar((-hw-.04, ys, zf-.01), (hw+.04, ys, zf-.01), .10, .035, TR)
    wall((-.36, zb), (.36, zb), 2.60, yr, S, 2)
    P.box((0, .75, zb), (.72, .10, .12), '#6b5a42')       # coaming
    # door, hooked open outside against the port side of the opening
    d0 = V((-.40, .80, zb+.06)); dd = V((-.35, 0, .55)).normalized(); dn = V((dd.z, 0, -dd.x)); P.bar(d0+dd*.33+UP*.0, d0+dd*.33+UP*1.78, .66, .04, paint(TR, .3), up=dn); P.quad([d0+dd*x+dn*.024+UP*y for x, y in ((.14, 1.05), (.52, 1.05), (.52, 1.55), (.14, 1.55))], dn, '#26343a'); P.quad([d0+dd*x-dn*.024+UP*y for x, y in ((.14, 1.05), (.52, 1.05), (.52, 1.55), (.14, 1.55))], -dn, '#26343a')
    # cambered roof
    xs = [-1.10, -.6, 0, .6, 1.10]; yy = lambda x: 3.05-.10*(x/1.1)**2; z0, z1 = .12, 2.42
    for a, b in zip(xs, xs[1:]):
        for q0, q1 in ((z0, 1.2), (1.2, z1)): P.quad([(a, yy(a), q0), (b, yy(b), q0), (b, yy(b), q1), (a, yy(a), q1)], UP, mix(sh('#6e3026', rnd(.8, 1.15)), '#8f4a26', rnd(0, .5)))
        P.quad([(a, yy(a)-.10, z0), (b, yy(b)-.10, z0), (b, yy(b)-.10, z1), (a, yy(a)-.10, z1)], -UP, sh('#a89c7c', rnd(.85, 1.0)))
        for z, n in ((z0, N), (z1, S)): P.quad([(a, yy(a), z), (b, yy(b), z), (b, yy(b)-.10, z), (a, yy(a)-.10, z)], n, TR)
    for s in (-1, 1): P.quad([(s*1.1, yy(1.1), z0), (s*1.1, yy(1.1), z1), (s*1.1, yy(1.1)-.1, z1), (s*1.1, yy(1.1)-.1, z0)], (s, 0, 0), TR)
    # interior
    for i in range(3): P.box((-.60+.6*i, 1.15, .50), (.60, .92, .22), sh(IN, rnd(.75, .95)), skip='dn', wob=.004)
    P.box((0, 1.625, .50), (1.80, .045, .26), '#6d5235'); P.box((0, 1.74, .60), (.13, .30, .12), '#5d452d')
    P.lathe((.40, 1.64, .50), [(.075, 0), (.06, .14), (.085, .17), (.085, .22)], ['#5d452d', '#6d5235', '#b08d45', '#c9a552'], n=8); P.lathe((.40, 1.862, .50), [(.07, 0), (.045, .04), (0, .055)], ['#c9a552', '#8fa3a0', '#b9cac4'], n=8, ao=False)
    P.box((-.45, 1.652, .50), (.46, .012, .20), '#cbbf9d', rot=RY(7)); P.box((-.55, 1.662, .49), (.10, .008, .012), '#7a3a2e', rot=RY(40), ao=False)
    P.lathe((-.80, 1.64, .47), [(.035, 0), (.035, .08)], '#8f9a94', n=6); P.bar((.68, 1.64, .52), (.70, 1.84, .60), .02, .03, '#3b3a38'); P.blob((.70, 1.86, .605), .028, '#8a2f28', seg=5, rings=3)
    for x in (.70, .84): P.lathe((x, 1.50, .612), [(.05, 0), (.05, .02)], ['#b08d45', '#d9d4c2'], n=8, axis='z')
    P.box((-.885, 2.25, 1.85), (.03, .5, .5), '#6d5235'); P.quad([(-.865, y, z) for y, z in ((2.04, 2.05), (2.04, 1.65), (2.46, 1.65), (2.46, 2.05))], (1, 0, 0), ['#a89c78', '#b8ab86', '#c4b892', '#b0a47e'], ao=False)
    P.box((.72, 1.12, 1.85), (.36, .06, .62), '#6d5235'); P.box((.72, .92, 1.85), (.30, .40, .5), '#5d452d', skip='du')
    lantern(P, (-.78, 2.56, .62), .62); P.rope((-.78, 2.68, .62), (-.78, 2.86, .62), .006, '#33322f', seg=1)
    # outside: lifebuoy, stovepipe, horn, name boards, grab rail
    P.torus((1.0, 1.42, 1.72), .24, .055, '#c9c0ac', axis='x', n=10, m=4)
    for a in (0, 90, 180, 270): P.box((1.0, 1.42+.24*sin(math.radians(a)), 1.72+.24*cos(math.radians(a))), (.12, .13, .13), '#8a3a30')
    P.tube([(-.62, 2.95, 1.95), (-.62, 3.78, 1.95)], [.075, .07], ['#3a302a', '#2a2624'], n=7, cap0=False); P.lathe((-.62, 3.86, 1.95), [(.12, -.02), (0, .07)], '#3a302a', n=7); P.lathe((-.62, 2.97, 1.95), [(.12, 0), (.09, .06)], '#54504a', n=7)
    P.tube([(.55, 3.10, .75), (.55, 3.10, .30), (.55, 3.10, .22)], [.025, .045, .085], ['#8d7440', '#a88a48', '#5a4a28'], n=6)
    P.box((0, 2.985, .10), (1.0, .17, .03), sh(TAR, 1.1)); text(P, 'TERNA', (0, 2.985, .083), (-1, 0, 0), .105, '#d8cba0', (0, 0, -1), w=.17)

def rowboat():
    P = Part('Rowboat'); TS = [0, .08, .22, .4, .6, .8, 1]; W = '#8a7452'
    H = Hull(4.2, [(0, .03), (.08, .24), (.22, .50), (.4, .66), (.6, .69), (.8, .60), (1, .40)], [(0, .80), (.22, .54), (.5, .44), (.8, .48), (1, .62)], [(0, .02), (.08, -.12), (.4, -.20), (.8, -.18), (1, -.02)],
             [(0, .05), (.3, .5), (.7, .6), (1, .4)], [(0, .45), (.22, .1), (.4, 0), (.8, 0), (1, -.2)])
    c = [sh('#3a322a', 1), '#4a4034', '#7d8c80', '#a9a48c']
    H.strakes(P, TS, [0, .35, .62, .82, 1], lambda j, t, s: paint(c[j], .5, '#7a6a50'), lap=.012, inner=lambda j, t, s: weather(W, .6), th=.03)
    for sd in (-1, 1): H.strip(P, TS, 1, .03, .05, .045, [sh('#6b5a42', rnd(.8, 1.2)) for _ in TS], sd, .01)
    q = [H.pt(1, v, s) for s, v in ((-1, 0), (-1, .5), (-1, 1), (1, 1), (1, .5), (1, 0))]; P.quad(q, (0, 0, 1), '#8d8a74'); P.quad([p-V((0, 0, .03)) for p in q], (0, 0, -1), '#6b5a42'); P.box((0, .635, 2.085), (.86, .045, .07), '#6b5a42')
    H.stem(P, 0, [0, 1.12], .06, .05, '#4a4034'); H.keel(P, [0, .08, .4, .8, 1], .05, .05, '#4a4034')
    for a, b in ((.22, .4), (.4, .7), (.7, .94)): P.quad([H.edge(a, .02, -1, .05), H.edge(a, .02, 1, .05), H.edge(b, .02, 1, .05), H.edge(b, .02, -1, .05)], UP, weather(W, .5))
    for t in (.30, .55, .80): x = abs(H.edge(t, .25, 1, .035).x); z = -2.1+4.2*t; P.box((0, .27, z), (2*x, .035, .22), weather('#9a8560', .6), skip='ew')
    for s in (-1, 1):
        a, b = V((s*.30, .33, 1.15)), V((s*.36, .50, -1.35)); P.tube([a, b], .02, '#a08c66', n=4); P.bar(b, b+(b-a).normalized()*.5, .11, .02, '#b0a07c')
    build('rowboat', P, ao=.35, lo=.4, budget=600, grade=lambda p, n, c: mix(c, '#46543e', .5*smooth(.15, -.05, p.y)))

def sail(P, a, b, yb, drop, belly, c, nx=7, ny=6, tear=.35):
    """torn square sail hung from yard a-b down to yb; belly = vector"""
    a, b, B = V(a), V(b), V(belly); G = []
    for j in range(ny+1):
        q = j/ny; r = []
        for i in range(nx+1):
            s = i/nx; p = a.lerp(b, s*(1-.05*q)+.025*q); L = (a.lerp(b, s).y-yb)*(1-(.22*abs(nz((s*3.1, 0, yb), 1.7))+rnd(0, .18))*(j == ny)); p = p-UP*L*q+B*sin(pi*s)*sin(pi*(.15+.7*q))+V((0, 0, rnd(-.10, .10)*q)); r.append(p)
        G.append(r)
    vs, F = [q for r in G for q in r], []
    for j in range(ny):
        for i in range(nx):
            a_, b_, c_, d_ = j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i
            for f, dx, dy in (((a_, b_, c_), .67, .33), ((a_, c_, d_), .33, .67)) if random.random() < .5 else (((a_, b_, d_), .33, .33), ((b_, c_, d_), .67, .67)):
                if j < 1 or nz(((i+dx)*.9, (j+dy)*.8, yb), .75, 5)*1.2+rnd(-.12, .12) < tear-.10*j+.05: F.append(f)
    sc = lambda p: mix(sh(c, .95+.4*nz(p, .8)), '#3c4238', .5*max(0, nz((p.x*2, p.y*.5, p.z), .7, 2)+.2))
    P.add(vs, F, sc, out=-B, jit=.08); P.add([q+B.normalized()*.015 for q in vs], F, sc, out=B, jit=.08)
def ghost():
    P = Part('GhostShip'); TS = [i/15 for i in range(16)]; TS[1] = .035; W = '#5d645c'
    H = Hull(22, [(0, .08), (.035, .75), (.133, 1.75), (.27, 2.55), (.45, 2.9), (.7, 2.85), (.87, 2.5), (1, 1.9)], [(0, 4.9), (.13, 4.0), (.3, 3.2), (.55, 2.9), (.72, 3.2), (.86, 4.1), (1, 5.2)],
             [(0, -.4), (.07, -1.3), (.2, -1.7), (.85, -1.8), (1, -.6)], [(0, 0), (.2, .35), (.5, .85), (.8, .7), (1, .4)], [(0, 2.4), (.13, 1.2), (.27, .2), (.4, 0), (.8, 0), (1, -1.6)])
    VS = [0, .2, .36, .46, .56, .66, .76, .85, .93, 1]
    hole = lambda i, j, s: (s == 1 and ((i-8.5)/2.1)**2+((j-5.2)/1.5)**2 < 1) or (s == -1 and ((i-4)/1.6)**2+((j-5)/1.2)**2 < 1) or (j == 8 and random.random() < .34) or (j == 7 and random.random() < .10) or (3 < j < 7 and random.random() < .03)
    keep = {}
    H.strakes(P, TS, VS, lambda j, t, s: mix(sh(W, rnd(.6, 1.15)), ['#2f3a30', '#6d7a6a', '#544a3c'][random.randrange(3)], rnd(0, .5)), lap=0, skip=lambda i, j, s: keep.setdefault((i, j, s), hole(i, j, s)), inner=lambda j, t, s: sh('#262c2a', rnd(.7, 1.2)), th=.12)
    P.quad([H.pt(1, 0, -1), H.pt(1, .5, -1), H.pt(1, 1, -1), H.pt(1, 1, 1), H.pt(1, .5, 1), H.pt(1, 0, 1)], (0, 0, 1), sh(W, .8), both='#2b312e')
    for x in (-1.0, 0, 1.0): window(P, (x, 3.2, H.pt(1, H.v_at(1, 3.2)).z+.02), (1, 0, 0), (0, -.25, 1), .6, .75, SICK if x else None, trim='#5f665c', nx=1, ny=2, sill=False)
    H.stem(P, 0, [0, .3, .6, .9, 1.08], .30, .22, '#39403a')
    H.keel(P, TS, .28, .40, '#2f3833')
    # ribs showing in the gaps, deck with missing planks
    for i in range(2, 14):
        for s in (-1, 1): P.tube([H.pt(TS[i], v, s, -.10) for v in (.45, .7, 1.0, 1.0+rnd(.03, .12))], .07, sh('#3d423a', rnd(.8, 1.2)), n=3, up=(0, 0, 1))
    dy = lambda t: curve([(0, 3.6), (.13, 3.1), (.3, 2.3), (.7, 2.2), (.71, 3.0), (1, 3.7)], t)
    for i, (a, b) in enumerate(zip(TS, TS[1:])):
        for q in range(4):
            if random.random() < .16 and 3 < i < 12: continue
            L0, R0, L1, R1 = H.edge(a, dy(a), -1, .1), H.edge(a, dy(a), 1, .1), H.edge(b, dy(b), -1, .1), H.edge(b, dy(b), 1, .1); f = [L0.lerp(R0, q/4), L0.lerp(R0, (q+1)/4), L1.lerp(R1, (q+1)/4), L1.lerp(R1, q/4)]; P.quad(f, UP, sh('#565b50', rnd(.6, 1.15)), both='#1d2220')
    for s in (-1, 1): H.strip(P, TS[:9 if s > 0 else 16], 1, .10, .12, .14, [sh('#454c42', rnd(.7, 1.2)) for _ in TS[:9 if s > 0 else 16]], s)
    # stern cabin
    P.box((0, 4.3, 7.8), (3.0, 2.0, 2.8), '#474e46', taper=.92, skip='d'); P.box((.05, 5.38, 7.8), (3.5, .16, 3.3), '#333a35', wob=.05)
    for x in (-.8, .8): window(P, (x, 4.4, 6.44), (1, 0, 0), (0, 0, -1), .5, .6, SICK if x < 0 else None, trim='#5f665c', nx=1, ny=2, sill=False)
    door(P, (0, 3.3, 6.44), (1, 0, 0), (0, 0, -1), .75, 1.6, '#2f3330', trim='#5f665c', nb=3)
    P.tube([(0, 4.7, -10.2), (0, 6.0, -13.2), (.1, 6.7, -15.2)], [.24, .17, .06], ['#4a4f45', '#565b50', '#6a6c60'], n=6)     # bowsprit
    M = '#5a5a4c'; SL = '#a3a591'
    def mast(z, top, r, lean, yards, broken=False):
        pt = lambda y: V((lean[0]*(y-2)/10, y, z+lean[1]*(y-2)/10)); ys = [1.8, top*.4, top*.72, top]
        P.tube([pt(y) for y in ys], [r, r*.85, r*.6, r*(.5 if broken else .25)], [sh(M, .7), M, sh(M, 1.1), M], n=6, cap0=False)
        if broken:
            for i in range(3): a = i*2.1; P.spike(pt(top-.1)+V((cos(a)*.08, 0, sin(a)*.08)), pt(top+rnd(.4, .9))+V((cos(a)*.1, 0, sin(a)*.1)), .08, '#9a917a')
        for y, w, tilt, bot, tear in yards:
            c = pt(y)+V((0, 0, -r-.08)); a, b = c+V((-w, -tilt*w, .10*w)), c+V((w, tilt*w, -.05*w)); P.tube([a, c, b], [.05, .10, .05], [M, sh(M, .8), M], n=5)
            if bot: sail(P, a*.96+c*.04-UP*.08, b*.96+c*.04-UP*.08, bot, 0, (.0, 0, -.75), SL, tear=tear)
        for s in (-1, 1):
            for dz in (-.3, .9): P.rope(pt(top*.72), H.pt((z+dz+11)/22, 1, s), .022, '#33382f', seg=1, ao=False)
            for k in (.25, .5): 
                a = [pt(top*.72).lerp(H.pt((z+dz+11)/22, 1, s), 1-k) for dz in (-.3, .9)]; P.rope(a[0], a[1], .016, '#33382f', seg=1, ao=False)
        return pt(top)
    a = mast(-5.6, 14.5, .26, (.5, -.35), [(12.2, 2.3, .10, 8.6, .20), (8.0, 3.1, -.06, 4.2, .12)]); b = mast(.8, 17.5, .30, (-.6, .4), [(15.0, 2.4, -.12, 11.2, .16), (10.6, 3.4, .05, 5.6, .22), (17.0, 1.2, .2, 0, 0)]); d = mast(6.0, 9.2, .22, (.9, .8), [(7.6, 2.0, .42, 0, 0)], True)
    P.rope(a, (.1, 6.7, -15.1), .022, '#33382f', seg=3, sag=.3, ao=False); P.rope(a, b, .02, '#33382f', seg=3, sag=.4, ao=False); P.rope(b, d, .02, '#33382f', seg=3, sag=.7, ao=False)
    # jib rag, hanging kelp, green stern lantern, anchor chain
    P.grid([[V((.08, 6.6, -14.6)), V((0, 6.0, -12.5)), V((-.1, 5.4, -10.4))], [V((.2, 9.0, -11.9)), V((.4, 8.2, -11.0)), V((.1, 7.5, -9.6))], [V((.45, 11.6, -9.0)), V((.45, 11.0, -8.6)), V((.4, 10.5, -8.2))]], lambda p: sh(SL, .9+.3*nz(p, 1)), (1, 0, 0), both=True, drop=lambda j, i: (j, i) == (0, 1))
    for i in range(16):
        s = random.choice((-1, 1)); t = rnd(.1, .95); q = H.pt(t, rnd(.7, 1.0), s, .06); L = rnd(.8, 2.2); P.tube([q, q-UP*L*.5+V((s*.10, 0, rnd(-.1, .1))), q-UP*L+V((-s*.05, 0, rnd(-.1, .1)))], [.03, .08, 0], ['#2f3a2a', '#4a5638', '#5c6240'], n=3, tip=True)
    P.bar((0, 5.1, 10.6), (0, 6.3, 11.2), .08, .08, '#33382f'); lantern(P, (0, 5.95, 11.3), 2.6, glow='#a8e6b0')
    P.torus(H.pt(.07, .72, -1, .15), .24, .07, '#4a3a30', axis='x', n=8, m=4)
    def grade(p, n, c):
        if p.y < 3 and n.y < .5: c = mix(c, '#39482f', .75*smooth(1.6, -.1, p.y)*(.75+nz(p, 1.3)))
        return mix(c, '#93a08c', .25*max(0, nz((p.x*2, p.y*.3, p.z*2), 1, 2))) if p.y > .4 else c
    P.warp(lambda p: V((p.x+.018*p.y+.12*nz(p, .2), p.y-.25*smooth(3, 11, p.z)*0+.25*(p.z/11)**2, p.z)))
    build('ghost_ship', P, ao=1.2, lo=.34, vs=1.0, var=.16, grade=grade, budget=4000)

def wreck():
    P = Part('Wreck'); TS = [0, .04, .12, .2, .28, .36, .44, .52, .6, .68, .76, .84, .92, 1]; W = '#6b665a'
    H = Hull(14, [(0, .06), (.04, .55), (.12, 1.15), (.28, 1.85), (.5, 2.1), (.76, 1.95), (1, 1.2)], [(0, 3.3), (.2, 2.6), (.5, 2.2), (.8, 2.5), (1, 3.1)], [(0, -.3), (.12, -.9), (.5, -1.1), (.84, -1.0), (1, -.2)],
             [(0, 0), (.2, .3), (.5, .85), (.8, .7), (1, .4)], [(0, 1.6), (.12, .8), (.28, 0), (.8, 0), (1, -.8)])
    VS = [0, .18, .34, .46, .58, .70, .81, .91, 1]
    for a, b, M in ((0, 7, T((0, .55, 0)) @ RY(4) @ RZ(-58) @ RX(3)), (8, 13, T((.7, .45, .7)) @ RY(-13) @ RZ(-74) @ RX(-4))):
        P.M = M; ts = TS[a:b+1]; m = {}; lastc = len(ts)-2
        def gone(i, j, s):
            near = (lastc-i) if a == 0 else i
            if a == 0 and j in (4, 5) and i < 5: return False
            return j >= 7-min(2, i % 3) and random.random() < .55 or (near == 0 and random.random() < .5) or (near == 1 and j > 3 and random.random() < .4) or (s < 0 and j > 3 and random.random() < .30)
        H.strakes(P, ts, VS, lambda j, t, s: mix(sh(['#3f3b36', '#5a4038', W][min(2, j//2)], rnd(.7, 1.15)), '#8d8a80', rnd(0, .45)), lap=.02, skip=lambda i, j, s: m.setdefault((i, j, s), gone(i, j, s)), inner=lambda j, t, s: sh('#4a443a', rnd(.6, 1.1)), th=.09)
        for i, t in enumerate(ts):
            if t in (0,): continue
            for s in (-1, 1): e = rnd(.75, 1.08); P.tube([H.pt(t, v*e, s, -.13) for v in (0.02, .3, .6, .85, 1)], [.10, .09, .08, .07, .05], sh('#7a7262', rnd(.7, 1.15)), n=4, up=(0, 0, 1))
        P.bar(H.pt(max(ts[0], .12), 0)*1+V((0, -.1, 0)), H.pt(min(ts[-1], .84), 0)+V((0, -.1, 0)), .26, .34, '#4a443a')
        if a == 0:
            H.stem(P, 0, [0, .3, .6, .9, 1.1], .26, .2, '#4a443a')
            for i, (t0, t1) in enumerate(zip(ts[1:6], ts[2:7])):
                for q in range(3):
                    if random.random() < .3: continue
                    L0, R0, L1, R1 = [H.edge(t, 1.7, s, .1) for t in (t0, t1) for s in (-1, 1)]; P.quad([L0.lerp(R0, q/3), L0.lerp(R0, (q+1)/3), L1.lerp(R1, (q+1)/3), L1.lerp(R1, q/3)], UP, weather('#827c6c', .7), both='#2f2c27')
            P.tube([(0, .2, -2.8), (.1, 3.2, -2.7), (.05, 6.2, -2.4)], [.17, .15, .10], ['#5a5346', '#7a7262', '#8d8676'], n=6)
            for i in range(3): P.spike((.05+.05*cos(i*2.1), 6.1, -2.4+.05*sin(i*2.1)), (.05+.12*cos(i*2.1), 6.1+rnd(.4, .9), -2.4+.12*sin(i*2.1)), .07, '#a79c82')
            hulltext(P, H, 'HAVGUD', .07, .59, .0085, .026, '#a8a493')
        else:
            P.quad([H.pt(1, v, s) for s, v in ((-1, 0), (-1, .5), (-1, 1), (1, 1), (1, .5), (1, 0))], (0, 0, 1), W, both='#3a362f')
    P.M = Matrix.Identity(4)
    for i in range(11):     # strewn planks
        p = V((rnd(-3.8, 4.4), rnd(.02, .12), rnd(-6, 7))); d = V((rnd(-1, 1), rnd(-.04, .10), rnd(-1, 1))).normalized()*rnd(.6, 1.6); P.bar(p-d, p+d, rnd(.16, .28), .06, weather('#7a7262', .7))
    P.rope((1.2, 3.8, -4.5), (4.0, .05, -2.0), .03, '#6d6248', sag=.6, seg=5)
    P.warp(lambda p: V((p.x, max(p.y, -.6), p.z)))
    build('wreck', P, ao=1.0, lo=.34, ground=0, vs=1.2, var=.16, budget=2500, grade=lambda p, n, c: mix(c, '#47513a', .7*smooth(1.1, 0, p.y)*(.7+nz(p, 1.5))))
JOBS = dict(boat=boat, rowboat=rowboat, ghost_ship=ghost, wreck=wreck)
