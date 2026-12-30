"""De som ikke er mennesker: marmæle, selkone, utrøstskarv, torskekonsul, nøkk, skipsnisse, krabbekone og steinkall."""
from folk import *
from folk import folk, lag, SEN

def kropp(p, nk, R, scale, up=.155, fwd=-.035, lean=0):
    """hodets stilling uten menneskehode"""
    n = np.array((0, nk, -.012 - lean), float); t = n + R @ np.array((0, up, fwd)); p.pivots['Head'] = tuple(n); p.nk = nk; p.M = (R * scale, t); return p.M
def skinn(M, c, part='Head', **kw): return Layer(part, c, M=M, **{**dict(k=.020, res=.62, var=.10, vf=30, lod=2.0, spec=.40, rough=.45, kind='hud'), **kw})
def oyne(M, pts, r, iris='#101010', hvit='#cfc9ba', ut=.35, pup=.0030, lang=1.0, irr=.55):
    """øyne på siden eller foran; ut: hvor mye de ser framover"""
    e = Layer('Head', hvit, k=0, M=M, res=.36, var=0, lod=2.0, spec=.9, rough=.15, kind='glatt'); e.eye = True
    for c in pts:
        c = np.array(c, float); d = np.array((c[0] * (1 - ut) * 12, .02, -ut)); d /= np.linalg.norm(d); e.add(ell(c, r)); f = c + d * r
        e.paint(ell(f, r * irr * 1.12), sh(iris, .35), 1, .0008); e.paint(ell(f, r * irr), iris, 1, .001); e.paint(ell(f + [0, -r * .15, 0], r * irr * .55), sh(iris, 1.7), .6, .002); e.paint(ell(f, (pup * lang, pup, pup * lang)), '#030304', 1, .0006)
        e.paint(ell(c + [0, r * .95, 0], r * .7), '#241d1a', .7, .004)
    return e
def flekker(l, c, f=40, t=.30, a=.8): l.tone(lambda P, C: (lambda w: C * (1 - w) + hexc(c) * w)((a * smooth(t, t + .12, noise(P, f, 17)))[:, None])); return l
def buk(l, c, y0, y1): l.tone(lambda P, C: (lambda w: C * (1 - w) + hexc(c) * w)((1 - smooth(y0, y1, P[:, 1] + .012 * noise(P, 25, 4)))[:, None])); return l
def skjell(l, f=150, a=.0012): l.disp(lambda P: a * np.sin(P[..., 1] * f) * np.sin(ang(P) * 24 + np.pi * np.floor(P[..., 1] * f / np.pi))); l.tone(lambda P, C: C * (1 + .16 * np.sin(P[:, 1] * f) * np.sin(ang(P) * 24 + np.pi * np.floor(P[:, 1] * f / np.pi)))[:, None]); return l
def fast(*ls):
    for l in ls: l.ledd = 'fast'
    return ls

@folk
def marmael(p):
    """sitter på ei tønne på kaia, halen henger ned foran"""
    p.sitter = True; sk = '#6f8272'; nk = .86; M = kropp(p, nk, rot(-4, 0, 5), 1.12, up=.125, fwd=-.03); h = skinn(M, sk)
    h.add(ell((0, .030, .010), (.092, .088, .100)), ell((0, -.040, -.030), (.078, .052, .064)))
    for x in (-1, 1): h.sub(ell((x * .040, .0, -.094), (.026, .022, .016)), k=.012); h.add(ell((x * .052, -.040, -.066), (.022, .018, .018)), k=.02); h.add(cap((x * .018, .034, -.094), (x * .060, .030, -.076), .008, .006), k=.012)
    h.add(ell((0, -.024, -.094), (.012, .010, .010)), k=.012); W = tube([(-.044, -.052, -.066), (-.02, -.060, -.092), (0, -.060, -.097), (.02, -.060, -.092), (.044, -.050, -.066)], .0022); h.sub(W, k=.005).paint(W.grow(.002), '#20292a', .9, .0015); h.add(cap((-.022, -.069, -.089), (.022, -.069, -.089), .005), k=.006)
    for x in (-1, 1):   # finner for ører, gjeller på halsen
        fi = skinn(M, '#5a7468', k=.004, spec=.5); [fi.add(cap((x * .085, -.005 + i * .006, .012), (x * (.140 - abs(i - 1) * .012), .030 + (i - 1) * .034, .040), .007, .002), k=.012) for i in range(3)]; p.add(fi)
        [h.sub(tube([(x * .052, -.082 - i * .011, -.026), (x * .066, -.080 - i * .011, .004)], .0018), k=.005) for i in range(3)]
        h.paint(ell((x * .056, -.036, -.074), (.024, .018, .02)), '#9a7a6a', .5, .012)
    buk(h, '#a9ad90', -.075, -.020); flekker(h, '#46574c', 60, .32, .7); p.add(h, oyne(M, [(x * .040, .002, -.076) for x in (-1, 1)], .0215, '#b08a2c', '#c9cfb4', ut=.8, pup=.0070, irr=.72))
    n = skinn(None, sk, k=.02, res=1.0, lod=.8); n.add(cap((0, nk + .05, -.02), (0, nk - .02, -.01), .044, .054)); p.add(n)
    k = hairlayer(M, '#3b4a24', a=.007, f=50, sx=(1, .12, 1)); k.add(skull(.010, -.04, .070, -.05)); [k.add(tube([(np.sin(a) * .085, .03, .02 + np.cos(a) * .06), (np.sin(a) * .105, -.06, .02 + np.cos(a) * .075), (np.sin(a) * .115, -.13 - .02 * (i % 3), .02 + np.cos(a) * .08)], [.014, .013, .004]), k=.012) for i, a in enumerate(np.linspace(-2.0, 2.0, 11))]; p.add(k)
    S = [(.46, .125, .13, .13), (.56, .120, .115, .110), (.68, .112, .095, .092), (.77, .110, .085, .085), (.83, .070, .062, .066), (.875, .045, .045, .045)]; S = [(*q, 0, 0) for q in S]
    b = skinn(None, sk, 'Torso', k=.02, res=1.0, lod=1.0); b.add(loft(S)); b.add(ell((0, .72, -.07), (.07, .05, .03)), k=.03); buk(b, '#a9ad90', .5, .5); b.tone(lambda P, C: (lambda w: C * (1 - w) + hexc('#a9ad90') * w)((smooth(.03, -.07, P[:, 2]) * (1 - smooth(.05, .10, np.abs(P[:, 0]))))[:, None])); flekker(b, '#46574c', 45, .30, .7); p.add(b)
    h_ = skinn(None, '#4f6a5e', 'Torso', k=.03, res=1.0, spec=.6, rough=.3, lod=1.0); h_.add(tube([(0, .52, .0), (0, .50, -.12), (.02, .40, -.22), (.03, .22, -.215), (.0, .08, -.24), (-.02, .035, -.32)], [.125, .118, .096, .066, .040, .024], .02)); skjell(h_, 130, .0022)
    for x in (-1, 1): h_.add(tube([(-.02, .035, -.32), (-.02 + x * .06, .030, -.40), (-.02 + x * .13, .028, -.43)], [.018, .020, .004]), k=.02)
    p.add(h_); h_.ledd = 'fast'
    t = tre('Torso', '#5a4630', k=0, res=.9); t.add(loft([(.0, .150, .150, .150, .02), (.20, .178, .178, .178, .02), (.40, .152, .152, .152, .02)], 2.0, .004)); t.disp(lambda P: -.004 * (np.abs(np.sin(ang(P, 0, .02) * 8)) < .12)); r = metall('Torso', '#4a423c'); [r.add(loft([(y - .012, *[q] * 3, .02), (y + .012, *[q] * 3, .02)], 2.0, .003)) for y, q in ((.07, .168), (.33, .172))]; p.add(t, r); fast(t, r)
    s = cloth('Torso', '#8a3a26', k=.012, var=.2); s.add(loft(ut(S, .012, .70, None)).cut(cond(lambda P: .80 - .5 * np.abs(P[..., 0]) - P[..., 1]), .006)); drape(s, .006); p.add(s)     # et tørkle noen har gitt ham
    g = armer(p, S, sk, sk, ((.05, .70, -.01), (.03, .52, -.10), (.1, -.9, -.5), (0, 0, 1), .2), ((.06, .72, -.06), (-.01, .82, -.22), (-.2, .9, -.4), (-.4, .3, -1), .25), sh=.085, size=.86, tyk=.62, kr=dict(L=.15, R=.2), hud=dict(spread=.28))
    for l in p.layers:
        if l.part.startswith('Arm'): l.spec = .4; flekker(l, '#46574c', 45, .3, .7)
    for a, k_ in ((-1, 'L'), (1, 'R')): w, d = g['w' + k_], g[k_][1]; f = skinn(None, '#5a7468', 'Arm' + k_, k=.01, lod=1.2); f.add(tube([w - d * .02, w - d * .05 + [a * .03, .02, .03], w - d * .10 + [a * .012, .01, .05]], [.010, .008, .003])); p.add(f)
    p.view = dict(at=(0, .80, -.05), frame=.86, yaw=16, rimc='#8fc0b0')

@folk
def selkone(p):
    sk = '#4b453e'; nk = 1.33; M = kropp(p, nk, rot(6, -10, 4), 1.16, up=.140); h = skinn(M, sk, spec=.35)
    h.add(ell((0, .020, .012), (.088, .084, .104)), ell((0, -.022, -.050), (.066, .054, .066)))
    for x in (-1, 1): h.add(ell((x * .021, -.034, -.103), (.028, .023, .024)), k=.010); h.sub(ell((x * .044, .010, -.084), (.022, .019, .014)), k=.010); h.add(ell((x * .046, .034, -.072), (.020, .008, .014)), k=.012); h.sub(ell((x * .092, -.002, .010), (.008, .010, .008)), k=.008)
    h.add(ell((0, -.056, -.080), (.024, .014, .024)), k=.012); W = tube([(-.036, -.054, -.082), (-.016, -.050, -.116), (0, -.044, -.124), (.016, -.050, -.116), (.036, -.054, -.082)], .0016); h.sub(W, k=.005).paint(W.grow(.0015), '#17120f', .9, .0015); h.sub(cap((0, -.022, -.128), (0, -.046, -.126), .0014), k=.004)
    ne = ell((0, -.014, -.121), (.013, .009, .010)); h.add(ne, k=.004); h.paint(ne.grow(.002), '#120f0f', 1, .001); [h.paint(ell((x * (.012 + .010 * (i % 3)), -.030 - .006 * (i // 3), -.128), .0022), '#1c1715', .9, .001) for x in (-1, 1) for i in range(6)]
    buk(h, '#857a66', -.066, -.020); flekker(h, '#2c2926', 42, .22, .85); p.add(h, oyne(M, [(x * .043, .010, -.073) for x in (-1, 1)], .0185, '#1a1210', '#2a201c', ut=.75, pup=.0100, irr=.9))
    hk = cloth('Head', '#7c3a30', M, k=.012, res=.6, lod=1.4); hk.add(ell((0, .024, .024), (.100, .096, .116)).shell(.006).cut(half((0, .045, -.034), (0, .55, -1)), .006)); drape(hk, .004, 3); p.add(hk); v = cloth('Head', '#d8d0bc', M, k=0, res=.40, lod=2.2); [v.add(tube([(x * (.026 + .004 * i), -.030 - .006 * (i % 3), -.112), (x * (.075 + .006 * i), -.036 - .012 * (i % 3), -.112 + .006 * i), (x * (.112 + .004 * i), -.056 - .014 * (i % 3), -.092 + .008 * i)], [.0013, .0011, .0006])) for x in (-1, 1) for i in range(5)]; p.add(v)
    n = skinn(None, sk, k=.03, res=1.0, lod=.8); n.add(cap((0, nk + .10, -.022), (0, nk + .0, .010), .078, .084)); flekker(n, '#2c2926', 30, .22, .85); p.add(n)
    S = prof(nk, .195, .15, .15, .175, .205, .03, .30); frakk(p, S, '#4c5a60', 0, a=.014, n=11, wetto=(.03, .55)); forkle(p, S, '#8a8068', .020, .24, .74, (.12, .18))
    p.add(shawl('#6a2f2a', ut(S, .026, .90, None), 1.04, .85, fringe='#a07a58')); p.add(reim(p, '#8a7a5a', [(.0, 1.08, zf(S, .05)(0, 1.08)), (.012, 1.05, zf(S, .055)(0, 1.05))], .012) and metall('Torso', '#9a9a90').add(torus((0, 1.07, zf(S, .058)(0, 1.07)), (0, .2, 1), .020, .004)))
    g = armer(p, S, '#4c5a60', sk, 'kryss', 'kryss2', size=1.0, hud=dict(spread=.2), cuff='#38444a')
    s = skinn(None, '#4b4844', 'ArmL', k=.02, res=.9, lod=1.0, spec=.5, kind='stoff'); q = g['L'][0]; s.add(tube([q + [-.17, .035, .0], q + [-.03, .055, -.035], q + [.12, .03, -.01]], [.040, .050, .036]), tube([q + [.10, .03, -.01], q + [.15, -.10, .01], q + [.14, -.26, .02]], [.036, .040, .014])); drape(s, .008, 2); flekker(s, '#8a8578', 34, .25, .7); p.add(s)     # skinnet, over armen
    sko(p, '#2a2624'); p.view = dict(at=(0, 1.20, 0), frame=.92)

@folk
def skarv(p):
    """en av brødrene fra Utrøst: skarvehode, sjømannsjakke"""
    fj = '#232a2c'; nk = 1.36; M = kropp(p, nk, rot(-2, 24, 0), 1.18, up=.235, fwd=-.050); h = hairlayer(M, fj, k=.018, a=.0032, f=70, sx=(1, 1, .25), var=.35, lod=2.0)
    h.add(ell((0, .012, .010), (.052, .056, .082)), ell((0, -.005, -.050), (.036, .036, .050))); [h.add(tube([(x * .010, .062, .02), (x * .014, .080, .055), (x * .018, .072, .095)], [.012, .010, .002]), k=.012) for x in (-1, 0, 1)]; p.add(h)
    n = hairlayer(None, fj, k=.02, a=.005, f=45, sx=(1, .3, 1), var=.35, lod=1.2); t = M[1]; n.add(tube([t + [0, -.02, .02], t + [0, -.10, .045], (0, nk + .04, .0), (0, nk - .05, .0)], [.050, .050, .062, .085], .02)); p.add(n)
    g_ = skinn(M, '#c89a3a', k=.01, res=.5, spec=.4); g_.add(ell((0, -.030, -.066), (.026, .020, .040)), ell((0, -.004, -.078), (.032, .018, .026))); p.add(g_)
    b = Layer('Head', '#8a7f6a', k=.004, M=M, res=.42, lod=2.0, spec=.7, rough=.3, var=.2, kind='hud'); b.add(tube([(0, .004, -.080), (0, .000, -.150), (0, -.003, -.205), (0, -.018, -.222)], [.019, .012, .009, .003])); b.add(tube([(0, -.020, -.080), (0, -.018, -.150), (0, -.015, -.200)], [.013, .007, .004])); b.sub(tube([(-.03, -.010, -.09), (0, -.010, -.21)], .0012)).sub(tube([(.03, -.010, -.09), (0, -.010, -.21)], .0012)); b.tone(lambda P, C: C * (1 - .55 * smooth(.0, .012, P[:, 1]))[:, None]); p.add(b)
    p.add(oyne(M, [(x * .038, .012, -.050) for x in (-1, 1)], .0125, '#2f9a80', '#d9c88a', ut=.35, pup=.0042, irr=.80)); sy = skipper(M, '#26323c', '#a08c50', soft=.004)
    for l in sy: l.M = (M[0] * .78, M[1] + M[0] @ np.array((0, .012, .012)))
    p.add(sy); S = prof(nk, .215, .150, .150, .190, .195); genser(p, S, '#8d8570', .006, ribbe=64); f = frakk(p, S, '#26323c', .024, .52, None, apen=lambda y: .030 + .05 * smooth(1.05, 1.34, y), a=.008, n=8); slag(p, S, '#1f2a33', .034, .80, .97, .10); z = zf(S, .028)
    p.add(buttons('#b3974c', [(s * .085, y, z(.085, y) - .004) for y in (.80, .92, 1.04) for s in (-1, 1)], .011)); p.add(scarf('#a8482c', nk - .010, .092, tail=(.055, .26), z0=-.17))
    g = armer(p, S, '#26323c', fj, 'lomme', 'fram', size=1.02, tyk=1.08, cuff='#8d7440', kr=dict(R=.25), hud=dict(age=1)); q = g['R'][0]
    fk = tre('ArmR', '#6a4a30', k=.004, res=.6); fk.add(tube([q + [0, .035, -.02], q + [-.02, .050, -.10], q + [-.03, .060, -.13]], [.0045, .005, .008])); fk.add(cyl(q + [-.03, .045, -.135], q + [-.03, .105, -.140], .016, .020)); p.add(fk)     # pipa
    for x in (-1, 1):   # vingefjær stikker ut under jakka
        v = hairlayer(None, '#1b2224', k=.008, a=.004, f=60, sx=(1, .2, 1), var=.3, lod=.9); v.part = 'Torso'; [v.add(tube([(x * (.10 + .025 * i), .66, .13), (x * (.11 + .035 * i), .50 - .03 * i, .17), (x * (.11 + .040 * i), .34 + .035 * i, .18)], [.024, .026, .006])) for i in range(4)]; p.add(v)
    for s in (-1, 1):   # svømmeføtter
        l = cloth('Torso', '#3a3833', k=.014, spec=.4); l.add(cap((s * .085, .80, 0), (s * .090, .44, -.01), .078, .060)); drape(l, .005, s); f_ = skinn(None, '#3d3a36', 'Torso', k=.010, res=.8, lod=1.0); f_.add(cap((s * .090, .46, -.01), (s * .095, .06, .02), .034, .026)); [f_.add(cap((s * .095, .040, .01), (s * .095 + a, .018, -.17 + abs(a) * .3), .024, .013), k=.03) for a in (-.075, .0, .075)]; f_.keep(half((0, 0, 0), (0, -1, 0))); l.ledd = f_.ledd = 'bein'; p.add(l, f_)
    p.view = dict(at=(-.03, 1.32, -.02), frame=1.0, yaw=8)

@folk
def torsk(p):
    """konsul Gadus: torskehode, flosshatt og urkjede"""
    nk = 1.40; M = kropp(p, nk, rot(6, -34, 0), 1.24, up=.135, fwd=-.02); h = skinn(M, '#7c7650', spec=.6, rough=.3)
    h.add(ell((0, .000, .030), (.074, .096, .110)), ell((0, -.008, -.075), (.056, .062, .085)), ell((0, -.012, -.140), (.036, .034, .038))); h.add(tube([(-.0, -.066, -.030), (0, -.062, -.100), (0, -.046, -.150)], [.038, .032, .022]), k=.012)
    W = tube([(-.058, -.052, -.075), (-.044, -.040, -.125), (-.018, -.030, -.168), (0, -.029, -.176), (.018, -.030, -.168), (.044, -.040, -.125), (.058, -.052, -.075)], .0045); h.sub(W, k=.006).paint(W.grow(.004), '#3a1c18', .95, .002); [h.add(tube([(x * .056, -.044, -.075), (x * .042, -.030, -.127), (0, -.020, -.176)], .007), k=.006) for x in (-1, 1)]
    for x in (-1, 1): h.sub(tube([(x * .055, .070, .055), (x * .082, .020, .085), (x * .074, -.050, .070), (x * .035, -.085, .030)], .004), k=.010); h.sub(ell((x * .030, .014, -.135), .0045), k=.004); h.sub(ell((x * .056, .022, -.074), (.012, .024, .024)), k=.010)
    h.add(tube([(0, -.078, -.112), (.004, -.105, -.118), (.0, -.128, -.108)], [.006, .004, .0015]), k=.006); buk(h, '#c2b592', -.070, -.015); flekker(h, '#4c4a30', 55, .12, .8); sl = tube([(-.075, .030, .0), (-.078, .034, .10)], .003); p.add(h, oyne(M, [(x * .054, .024, -.074) for x in (-1, 1)], .0235, '#b89a4a', '#d8cda6', ut=.25, pup=.0095, irr=.74))
    for x in (-1, 1): fi = skinn(M, '#8a7f55', k=.004, spec=.5); [fi.add(cap((x * .072, -.020, .070), (x * (.115 + .008 * i), -.055 + i * .026, .150), .006, .002), k=.018) for i in range(4)]; p.add(fi)
    ht = tophat(M, '#1c1a1e', H=.135, brim=.036, tip=-8, band='#6a2a2a'); ht.M = (ht.M[0] * .86, ht.M[1] + M[0] @ np.array((0, .040, .020))); p.add(ht); mo = metall('Head', '#c9a550', M=M, res=.42); mo.add(torus((-.074, .024, -.082), (-1, .1, -.5), .026, .0022), tube([(-.082, .0, -.078), (-.085, -.06, -.05), (-.070, -.13, -.02)], .0012)); p.add(mo)
    n = skinn(None, '#a59a72', k=.03, res=1.0, lod=.7); n.add(cap((0, nk + .07, .0), (0, nk - .03, .0), .078, .090)); p.add(n)
    S = prof(nk, .215, .165, .225, .235, .215); skjorte(p, S, '#c9c2ae'); ve = cloth('Torso', '#5a2a2c', k=.006); ve.add(loft(ut(S, .010, .80, 1.30)).cut(front(lambda y: .16 + 0 * y))).sub(opening(lambda y: .10 * smooth(1.02, 1.28, y))); ribs(ve, 60, .0006, tone=.12); p.add(ve); z = zf(S, .012); p.add(buttons('#c9a550', [(0, y, z(0, y) - .004) for y in (.84, .91, .98, 1.04)], .008))
    kj = metall('Torso', '#c9a550', res=.5); kj.add(tube([(.0, .96, z(0, .96) - .006), (.05, .915, z(.05, .915) - .008), (.11, .94, z(.11, .94) - .006)], .0035)); p.add(kj); f = frakk(p, S, '#23242a', .024, .40, None, apen=lambda y: .125 + .03 * smooth(.9, 1.3, y), a=.007, n=7); slag(p, S, '#1a1b20', .034, .78, .97, .08, gap=.09)
    p.add(collar('Torso', '#d3ccb8', nk - .015, .098, .055, .35)); bw = cloth('Torso', '#8a2f2a', k=.004, res=.6); y, zz = nk - .015, zf(S, .02)(0, nk - .06) - .02; [bw.add(ell((x * .032, y, zz), (.030, .020, .012))) for x in (-1, 1)]; bw.add(ell((0, y, zz - .005), .011)); p.add(bw)
    g = armer(p, S, '#23242a', '#8a8258', 'hofte', ((.05, .72, -.02), (.02, .66, -.26), (-.1, -.1, -1), (-1, 0, 0), 1.2), size=1.0, tyk=1.12, hud=dict(glove='#cfc8b4'), cuff='#d3ccb8'); q = g['R'][0]; s = tre('ArmR', '#2c1d16', k=0); s.add(cap(q + [0, .03, 0], (q[0] + .02, .02, q[2] - .02), .011)); kn = metall('ArmR', '#c9a550'); kn.add(ell(q + [0, .045, 0], (.020, .016, .030))); p.add(s, kn)
    bein(p, '#15140f', '#3a3a40', H=.12, x=.10, r=.074); p.view = dict(at=(.0, 1.31, -.03), frame=1.0, yaw=16)

@folk
def nokk(p):
    """nøkken: hestehode, siv og nøkkeroser, fele av bein"""
    sk = '#34423a'; nk = 1.62; M = kropp(p, nk, rot(16, -20, 6), 1.22, up=.17, fwd=-.06, lean=.06); h = skinn(M, sk, spec=.7, rough=.25)
    h.add(ell((0, .030, .015), (.062, .074, .082)), tube([(0, .020, -.030), (0, -.040, -.100), (0, -.105, -.155)], [.058, .042, .036], .02), ell((0, -.118, -.166), (.038, .030, .030)))
    for x in (-1, 1): h.add(tube([(x * .030, .090, .020), (x * .044, .128, .018), (x * .040, .160, .008)], [.018, .015, .003]), k=.012); h.sub(ell((x * .044, .120, .005), (.007, .024, .008)), k=.004); h.sub(ell((x * .050, .012, -.052), (.016, .018, .018)), k=.010); h.add(cap((x * .034, .036, -.060), (x * .058, .030, -.024), .008), k=.010); h.sub(ell((x * .022, -.110, -.186), (.008, .012, .010)), k=.006); h.sub(ell((x * .052, -.050, -.090), (.014, .04, .03)), k=.02)
    W = tube([(-.040, -.112, -.128), (-.026, -.136, -.170), (0, -.142, -.184), (.026, -.136, -.170), (.040, -.112, -.128)], .003); h.sub(W, k=.006).paint(W.grow(.003), '#0c1210', .95, .002); h.tone(lambda P, C: C * (1 + .35 * smooth(.1, .5, noise(P, 26, 8)))[:, None]); te = cloth('Head', '#c9c4a8', M, k=0, res=.4, lod=2); [te.add(cap((x * .008, -.136, -.180 + abs(x) * .004), (x * .008, -.147, -.181 + abs(x) * .004), .0034, .0026)) for x in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]; p.add(h, te)
    p.add(oyne(M, [(x * .047, .014, -.050) for x in (-1, 1)], .0140, '#bcd8c4', '#dfe8d6', ut=.45, pup=.0022, irr=.7))
    m = hairlayer(M, '#28351d', k=.01, a=.008, f=42, sx=(1, .12, 1), var=.5, lod=1.4); m.add(ell((0, .075, .045), (.034, .040, .060)))
    for i in range(13): a = -2.6 + i * .43; r = .055 + .018 * (i % 2); m.add(tube([(np.sin(a) * .03, .085, .03 + np.cos(a) * .03), (np.sin(a) * r * 1.25, .0, .045 + np.cos(a) * r), (np.sin(a) * r * 1.6, -.15 - .04 * (i % 3), .050 + np.cos(a) * r), (np.sin(a) * r * 1.7, -.30 - .06 * (i % 4), .045 + np.cos(a) * r)], [.012, .013, .011, .003]), k=.008) if abs(a) > .75 else None
    p.add(m); n = skinn(None, sk, k=.03, res=1.0, lod=.8, spec=.7); n.add(tube([M[1] + [0, -.01, .03], (0, nk + .06, .0), (0, nk - .05, -.0)], [.062, .066, .085], .02)); p.add(n)
    S = prof(nk, .200, .125, .105, .140, .165, .10, .20, lean=.06); b = skinn(None, sk, 'Torso', k=.02, res=1.0, lod=1.0, spec=.7, rough=.25); b.add(loft(ut(S, 0, .85, None))); b.disp(lambda P: .006 * np.sin(P[..., 1] * 78) * smooth(.02, .10, np.abs(P[..., 0])) * smooth(1.0, 1.15, P[..., 1])); p.add(b)
    kj = cloth('Torso', '#39471f', k=.012, var=.35, spec=.5, rough=.35); kj.add(loft(ut(S, .020, .12, 1.10))); kj.disp(lambda P: .016 * np.sin(ang(P) * 17 + 3 * noise(P * [1, .3, 1], 7)) * smooth(1.12, .5, P[..., 1]) + .01 * noise(P * [1, .2, 1], 30)); kj.keep(cond(lambda P: .14 + .12 * np.abs(np.sin(ang(P) * 8.5)) - P[..., 1]), .01); p.add(kj); z = zf(S, .03)
    bl = cloth('Torso', '#4d6a35', k=.0, var=.2, spec=.6, rough=.3)
    for i, (x, y) in enumerate(((-.13, 1.42), (.10, 1.20), (-.06, 1.02), (.15, .92), (-.16, .80), (.03, .74))): c = np.array((x, y, zf(S, .012 if y > 1.1 else .034)(x, y) - .006)); bl.add(ell(c, (.052, .052, .007), rot(-8, x * 160, 0)))
    p.add(bl); ro = cloth('Torso', '#d9d2c0', k=.0, res=.6); gu = cloth('Torso', '#c99a34', k=0, res=.6)
    for x, y in ((-.13, 1.42), (.10, 1.20), (-.06, 1.02)):
        c = np.array((x, y, zf(S, .012 if y > 1.1 else .034)(x, y) - .016)); gu.add(ell(c + [0, 0, -.010], .009)); [ro.add(ell(c + [np.cos(a) * .022, np.sin(a) * .022, -.004], (.017, .008, .006), rot(0, 0, np.degrees(a)))) for a in np.arange(0, 6.28, .785)]
    p.add(ro, gu); g = armer(p, S, sk, sk, ((.08, .74, -.10), (-.015, .845, -.30), (-.2, .5, -1), (0, 1, .2), .9), ((.10, .73, -.08), (-.10, .76, -.30), (-1, .1, -.3), (0, -1, 0), .9), size=1.12, tyk=.72, hud=dict(age=1, spread=.16))
    for l in p.layers:
        if l.part.startswith('Arm'): l.spec = .7; l.rough = .25
    a = np.array((-.055, nk * .945, -.150)); b_ = g['L'][0] + np.array((0, .005, .01)); ax = b_ - a; ax /= np.linalg.norm(ax); up = np.array((-.35, .75, -.55)); up -= ax * (up @ ax); up /= np.linalg.norm(up); sd = np.cross(up, ax); R = np.stack([sd, ax, up], 1); at = lambda s_, t, u: a + sd * s_ + ax * t + up * u
    f = tre('ArmL', '#b3a98a', k=.02, res=.6); f.spec = .6; f.add(ell(at(0, .045, 0), (.076, .072, .020), R), ell(at(0, .165, 0), (.062, .060, .020), R)); [f.sub(ell(at(s_ * .076, .108, 0), (.024, .026, .06), R), k=.006) for s_ in (-1, 1)]; hs = tre('ArmL', '#a89c7c', res=.6); hs.add(cap(at(0, .20, .010), at(0, .40, .004), .011, .009), ell(at(0, .425, .0), (.012, .020, .018), R)); br = cloth('ArmL', '#d9d2b8', k=0, res=.4); [br.add(cap(at(.006 * i, .04, .026), at(.004 * i, .38, .020), .0011)) for i in (-1, 0, 1)]; p.add(f, hs, br)
    bu = tre('ArmR', '#c9bfa0', k=0, res=.5); q = g['R'][0]; e = at(0, .11, .040); d = e - q; d /= np.linalg.norm(d); bu.add(cap(q - d * .06, q + d * .48, .0045)); p.add(bu); 
    for s_ in (-1, 1): be = skinn(None, sk, 'Torso', k=.02, res=1.0, lod=1.0, spec=.7, rough=.25); be.add(tube([(s_ * .085, .80, .0), (s_ * .088, .46, -.035), (s_ * .090, .26, .035), (s_ * .092, .10, .0)], [.075, .052, .032, .030], .02), ell((s_ * .092, .11, -.004), (.040, .030, .044))); ho = skinn(None, '#1c1f1c', 'Torso', k=.008, res=.7, lod=1.0, spec=.8, rough=.2); ho.add(loft([(.0, .058, .072, .050, .0, s_ * .092), (.085, .040, .046, .040, .0, s_ * .092)], 2.0, .006)); be.ledd = ho.ledd = 'bein'; p.add(be, ho)
    p.view = dict(at=(-.02, 1.50, -.08), frame=1.08, yaw=14, rimc='#8fd0b0', key=.8, rim=1.4)

@folk
def nisse(p):
    """skipsnissen: seksti centimeter, fugleføtter"""
    sk = '#a8775a'; nk = .64; M = hode(p, nk, rot(-6, 14, 6), .98, up=.115, fwd=-.03, skin=sk, w=1.15, jaw=1.1, fat=.5, age=1.0, nose=1.75, nl=1.10, bulb=1.4, hook=.5, cheek=1.3, brow=1.3, lid=.25, low=.3, es=1.15, mw=1.2, smile=.8, eye='#5a8a5a', browc='#c4baa4', browt=1.9, browa=.3, red=1.0, ear=1.75, neck=.9)
    p.add(beard(M, '#cfc6b2', .13, 1.05), moust(M, '#d6cdb8', 1.2, .3, 1.4, curl=.8), hair_short(M, '#c4baa4', .050, .012)); l = cloth('Head', '#8f2f24', M, k=.012, res=.62, lod=1.4); l.hatt = .05
    l.add(ell((0, .046, .010), (.092, .060, .108)).cut(half((0, .032, 0), (0, -1, .10)), .006)); l.add(tube([(0, .075, .01), (.012, .145, .030), (.040, .205, .065), (.085, .215, .110)], [.074, .050, .028, .012], .02)); l.disp(lambda P: .0018 * np.sin(P[..., 1] * 190) + .004 * noise(P, 22, 4)); p.add(l); po = hairlayer(M, '#cfc6b2', a=.006, f=110, sx=(1, 1, 1)); po.add(ell((.092, .212, .118), .020)); p.add(po)
    S = [(.30, .120, .115, .120), (.38, .130, .135, .120), (.48, .125, .115, .105), (.56, .118, .095, .092), (.61, .080, .070, .072), (.655, .048, .048, .050)]; S = [(*q, 0, 0) for q in S]; genser(p, S, '#5f6f74', .004, y0=.32, ribbe=44); f = frakk(p, S, '#4a3c2c', .014, .20, None, apen=lambda y: .045 + .02 * y, a=.008, n=7); lapp(f, S, .014, -.085, .36, .024, .026, '#7a5a34'); lapp(f, S, .014, .09, .44, .020, .020, '#5a6a4a'); p.add(belt('#2a1d15', (.142, .148, .134), .375, .013, '#a08c50'))
    g = armer(p, S, '#4a3c2c', sk, ((.05, .70, .01), (.0, .60, -.13), (-.4, -.5, -.6), (-.5, .1, .6), .6), ((.05, .74, -.06), (.0, .86, -.20), (-.1, 1, -.1), (-1, 0, .1), 1.2), sh=.092, size=.80, tyk=.70, hud=dict(age=1)); q = g['R'][0]
    t = tre('ArmR', '#7a5a38', k=0, res=.6); t.add(cap(q + [0, -.08, .01], q + [0, .11, -.01], .0085)); hm = metall('ArmR', '#6a6a68'); hm.add(box(q + [0, .118, -.01], (.018, .018, .046), .004)); p.add(t, hm)   # hammeren han banker i skroget med
    sn = metall('Torso', '#8d7440', res=.5); sn.add(torus((-.10, .32, zf(S, .02)(-.10, .33) - .012), (.2, .1, 1), .020, .003)); [sn.add(cap((-.10 + i * .010, .302, zf(S, .02)(-.10, .33) - .012), (-.10 + i * .014, .245, zf(S, .02)(-.10, .33) - .014), .003)) for i in (-1, 0, 1)]; p.add(sn)
    for s in (-1, 1):
        b = cloth('Torso', '#3a3a34', k=.012); b.add(cap((s * .055, .34, 0), (s * .062, .17, -.005), .058, .046)); drape(b, .004, s); fo = skinn(None, '#b08a3c', 'Torso', k=.006, res=.6, lod=1.2, spec=.5); fo.add(cap((s * .062, .18, -.005), (s * .066, .035, .005), .017, .014)); [fo.add(tube([(s * .066, .028, .0), (s * .066 + a, .022, -.055 + abs(a) * .4), (s * .066 + a * 1.7, .010, -.105 + abs(a) * .9)], [.015, .012, .004]), k=.008) for a in (-.032, 0, .032)]; fo.add(cap((s * .066, .024, .01), (s * .066, .012, .055), .011, .004), k=.008); fo.keep(half((0, 0, 0), (0, -1, 0))); fo.disp(lambda P: .0014 * np.sin(P[..., 1] * 220)); b.ledd = fo.ledd = 'bein'; p.add(b, fo)
    p.kne = (.062, .17); p.view = dict(at=(.01, .645, -.02), frame=.74, yaw=10)

@folk
def krabbe(p):
    """Mor Taskekrabbe: skallet er både rygg og hatt"""
    sk = '#8a4a2c'; nk = 1.22; M = kropp(p, nk, rot(8, 0, 0), 1.20, up=.080, fwd=-.10, lean=.05); h = skinn(M, sk, spec=.5, rough=.4)
    h.add(ell((0, .010, .010), (.092, .062, .070)), ell((0, -.035, -.020), (.072, .045, .052))); [h.add(cap((x * .030, .030, -.050), (x * .042, .076, -.078), .012, .010), k=.010) for x in (-1, 1)]; [h.add(tube([(x * .018, -.030, -.066), (x * .022, -.062, -.074), (x * .010, -.092, -.066)], [.015, .013, .004]), k=.006) for x in (-1, 1)]; [h.add(tube([(x * .046, -.028, -.050), (x * .056, -.068, -.062), (x * .040, -.100, -.056)], [.012, .010, .003]), k=.006) for x in (-1, 1)]
    h.disp(lambda P: .0022 * noise(P, 90, 6)); buk(h, '#c9a274', -.08, -.03); flekker(h, '#5a2a1c', 60, .25, .6); p.add(h, oyne(M, [(x * .043, .084, -.082) for x in (-1, 1)], .0165, '#141010', '#2a2220', ut=.8, pup=.006, irr=.85)); ns = skinn(None, sk, k=.03, res=1.0, lod=.8, spec=.5); ns.add(tube([M[1] + [0, -.01, .03], (0, nk + .01, -.03), (0, nk - .06, .0)], [.055, .072, .095], .02)); flekker(ns, '#5a2a1c', 40, .25, .6); p.add(ns); fo = cloth('Head', '#a8623a', M, k=0, res=.4, lod=2); [fo.add(tube([(x * .012, .012, -.066), (x * .030, .050, -.130), (x * .060, .110, -.165)], [.0035, .0026, .001])) for x in (-1, 1)]; p.add(fo)
    S = prof(nk, .230, .175, .190, .220, .235, .05, .33, lean=.05); frakk(p, S, '#3f4a44', 0, a=.014, n=11, wetto=(.03, .45)); forkle(p, S, '#8f8266', .022, .24, .84, (.13, .20))
    s = Layer('Torso', '#96502c', k=.02, res=1.0, lod=1.5, spec=.55, rough=.4, var=.2, vf=18, kind='hud'); c = np.array((0, 1.16, .125)); R = rot(-24)   # skallet
    s.add(ell(c, (.345, .30, .165), R)).sub(ell(c + [0, -.05, -.10], (.300, .27, .150), R), k=.02).sub(half((0, 0, .015), (0, .25, 1)) if 0 else ell((0, 1.00, -.10), (.26, .30, .20)), k=.02)
    [s.add(ell(c + R @ np.array((np.sin(a) * .335, np.cos(a) * .290, -.020)), (.030, .026, .020)), k=.018) for a in np.linspace(-1.9, 1.9, 17)]; s.disp(lambda P: .004 * noise(P, 26, 3) + .0022 * np.maximum(0, noise(P, 95, 9))); flekker(s, '#5c2a1a', 14, .05, .6); s.tone(lambda P, C: C * (1 + .30 * smooth(1.25, 1.45, P[:, 1]))[:, None]); p.add(s)
    ru = cloth('Torso', '#cfc8b2', k=.004, res=.8, spec=.3); rr = np.random.default_rng(4)
    for i in range(16): a, e = rr.uniform(-1.2, 1.2), rr.uniform(-.3, 1.1); d = R @ np.array((np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e))); q = c + d * np.array((.335, .29, .160)); ru.add(cap(q - d * .004, q + d * .009, .015, .008)).sub(cap(q + d * .005, q + d * .03, .005))
    p.add(ru)
    def klo(part, w, d, pa, s_, k):
        u = np.cross(d, pa) * s_; l = Layer(part, '#9a5230', k=.014, res=.7, lod=1.5, spec=.55, rough=.4, var=.2, kind='hand'); R_ = np.stack([u, d, pa], 1); l.add(cap(w - d * .03, w + d * .02, .034 * k, .036 * k), ell(w + d * .085 * k, np.array((.062, .085, .040)) * k, R_)); l.add(tube([w + d * .13 * k + u * .030 * k, w + d * .20 * k + u * .046 * k, w + d * .265 * k + u * .014 * k], [.032 * k, .024 * k, .006 * k])); l.add(tube([w + d * .12 * k - u * .030 * k, w + d * .185 * k - u * .044 * k, w + d * .245 * k - u * .010 * k], [.024 * k, .017 * k, .005 * k]), k=.006)
        l.paint(ell(w + d * .255 * k, .050 * k), '#1c1210', .95, .012); l.disp(lambda P: .002 * noise(P, 70, 2)); return l
    g = armer(p, S, '#3f4a44', sk, ((.10, .73, -.06), (-.03, .70, -.27), (-.3, .1, -1), (0, 1, 0), .3), ((.13, .73, -.02), (.16, .80, -.22), (.12, 1, -.30), (-.25, 0, -1), .3), size=1, tyk=1.12, uten='LR', cuff='#8f8266')
    for k_, s_, st in (('L', -1, .92), ('R', 1, 1.22)): w, d, pa, u = g['w' + k_], *g[k_][1:]; p.add(klo('Arm' + k_, w, d, pa, s_, st))
    for x in (-1, 1):   # et par små armer til, foldet foran
        a_ = Layer('Torso', '#a05a34', k=.008, res=.8, lod=1.2, spec=.5, rough=.4, var=.2, kind='hand'); a_.add(tube([(x * .17, .90, -.10), (x * .20, .80, -.22), (x * .05, .83, -.315)], [.026, .020, .013])); a_.add(tube([(x * .05, .83, -.315), (x * .015, .85, -.33), (-x * .02, .845, -.325)], [.015, .010, .003]), tube([(x * .05, .825, -.315), (x * .02, .815, -.33), (-x * .01, .82, -.33)], [.012, .008, .003])); p.add(a_)
    q = g['L'][0]; ku = tre('ArmL', '#8a7046', k=.004); ku.add(loft([(q[1] + .012, .080, .080, .080, q[2] - .13, q[0]), (q[1] + .085, .105, .105, .105, q[2] - .13, q[0])], 2.0, .004)).sub(loft([(q[1] + .030, .070, .070, .070, q[2] - .13, q[0]), (q[1] + .105, .096, .096, .096, q[2] - .13, q[0])], 2.0, .004)); ribs(ku, 40, .003, cz=q[2] - .13); sj = cloth('ArmL', '#3a4454', k=.004, spec=.6); [sj.add(ell(q + [rr.uniform(-.06, .06), .070 + rr.uniform(0, .02), -.13 + rr.uniform(-.06, .06)], (.026, .013, .016), rot(0, rr.uniform(0, 180)))) for _ in range(14)]; p.add(ku, sj)   # kurv med blåskjell
    for x in (-1, 1): f_ = Layer('Torso', '#8a4a2c', k=.006, res=.9, spec=.5, kind='hand'); f_.add(cap((x * .09, .12, -.10), (x * .10, .012, -.30), .034, .010)); f_.ledd = 'bein'; p.add(f_)
    p.view = dict(at=(0, 1.13, -.06), frame=1.06, yaw=14)

@folk
def steinkall(p):
    """bergtroll som har stått lenge: stein, mose og ei lita furu"""
    sk = '#625f56'; nk = 1.62; M = hode(p, nk, rot(16, 10, 4), 1.62, up=.170, fwd=-.12, lean=.12, skin=sk, w=1.22, jaw=1.35, chin=1.4, age=1.0, nose=2.1, nl=1.25, bulb=1.35, hook=.6, brow=2.0, cheek=1.3, lid=.42, low=.3, es=.80, mw=1.35, lip=.7, smile=-.35, eye='#c9a03a', browc='#54603a', browt=2.2, browa=-.2, red=0, dirt=.6, ear=1.6, neck=1.7, asym=1.2)
    for l in p.layers:
        if l.kind == 'hud': l.disp(lambda P: .004 * noise(P, 34, 5) + .003 * noise(P, 90, 6)); flekker(l, '#aaa899', 30, .30, .6); flekker(l, '#5a6438', 16, .28, .6); l.spec = .15; l.rough = .9
    mo = lambda M_=None, **k: hairlayer(M_, '#55622f', **{**dict(a=.007, f=60, sx=(1, 1, 1), var=.5, k=.02), **k}); ha = mo(M); ha.add(skull(.016, -.02, .062, -.05)); [ha.add(tube([(x * .080, .0, .0), (x * .088, -.06, .005), (x * .080, -.12, .0)], [.022, .020, .006])) for x in (-1, 1)]; p.add(ha, beard(M, '#667040', .12, 1.1, a=.008, f=45))
    S = [(.40, .20, .17, .18, .0), (.48, .31, .25, .27, .0), (.58, .37, .31, .32, .0), (.75, .39, .33, .33, .0), (1.05, .42, .30, .34, -.02), (1.32, .43, .26, .31, -.06), (1.52, .33, .21, .27, -.10), (1.66, .17, .16, .18, -.12)]; S = [(*q, 0) for q in S]
    b = Layer('Torso', sk, k=.05, res=1.3, lod=1.0, spec=.12, rough=.9, var=.22, vf=9, kind='stoff'); b.add(loft(S)); rr = np.random.default_rng(11); [b.add(ell((rr.uniform(-.34, .34), rr.uniform(.6, 1.45), rr.choice((-.18, .20))), rr.uniform(.07, .14)), k=.05) for _ in range(16)]
    sten = lambda P: .022 * noise(P, 8, 5) + .012 * np.abs(noise(P, 17, 7)) + .004 * noise(P, 60, 8); b.disp(sten); b.tone(lambda P, C: C * (1 + .35 * noise(P * [1, 3, 1], 6, 3))[:, None]); flekker(b, '#aaa899', 12, .30, .5); flekker(b, '#56602f', 7, .20, .85); p.add(b)
    m = mo(); m.part = 'Torso'; m.add(ell((-.30, 1.50, -.04), (.17, .055, .17)), ell((.28, 1.52, -.02), (.18, .05, .18)), ell((0, 1.54, .10), (.22, .06, .13))); p.add(m)
    st = tre('Torso', '#5a4632'); st.add(tube([(.31, 1.52, .0), (.33, 1.72, .01), (.32, 1.98, .02)], [.016, .012, .005])); na = mo(a=.010, f=80); na.c = hexc('#2f4426'); na.part = 'Torso'; [na.add(Prim(lambda P, y=y, r=r: np.hypot(P[..., 0] - .325, P[..., 2] - .012) - np.clip((y + .11 - P[..., 1]) * r, -.02, r * .13), [.325 - .15, y, -.14], [.325 + .15, y + .11, .165]).cut(half((0, y, 0), (0, -1, 0)), .004)) for y, r in ((1.66, .95), (1.75, .80), (1.84, .62), (1.92, .42))]; p.add(st, na)
    g = armer(p, S, sk, sk, ((.12, .66, .02), (.10, .40, -.10), (0, -1, -.2), (-1, 0, 0), .6), ((.12, .66, .0), (.02, .54, -.36), (-.3, -.5, -1), (-.3, -.9, .2), .7), sh=.36, size=1.9, tyk=2.35, hud=dict(age=1))
    for l in p.layers:
        if l.part.startswith('Arm'): l.disp(lambda P: .012 * noise(P, 10, 5) + .004 * noise(P, 60, 8)); l.spec = .12; l.kind = 'stoff' if l.kind != 'hand' else l.kind; flekker(l, '#56602f', 9, .25, .8)
    for s in (-1, 1):
        l = Layer('Torso', sk, k=.05, res=1.2, spec=.12, rough=.9, var=.22, vf=9); l.add(cap((s * .19, .66, .0), (s * .21, .10, -.0), .185, .150)); l.add(ell((s * .22, .06, -.12), (.15, .085, .20))); [l.add(ell((s * .22 + a, .045, -.29), (.050, .048, .055)), k=.02) for a in (-.09, 0, .09)]; l.keep(half((0, 0, 0), (0, -1, 0))); l.disp(sten); flekker(l, '#56602f', 7, .15, .85); l.ledd = 'bein'; p.add(l)
    p.kne = (.20, .30); p.view = dict(at=(.02, 1.52, -.10), frame=1.35, yaw=12)
