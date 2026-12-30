from kit_creatures import *
T = Matrix.Translation
def RX(d): return Matrix.Rotation(math.radians(d), 4, 'X')
def RY(d): return Matrix.Rotation(math.radians(d), 4, 'Y')
def RZ(d): return Matrix.Rotation(math.radians(d), 4, 'Z')
SKIN = '#d6b7a4'; WHITE = '#c9c4b6'

def parts(sh_y, sh_x, neck, hip=None, hipx=.10, shz=0):
    t = Part('Torso'); d = {'t': t, 'h': Part('Head', neck, 'Torso')}
    for s, k in ((-1, 'L'), (1, 'R')):
        d['a'+k] = Part('Arm'+k, (s*sh_x, sh_y, shz), 'Torso')
        if hip: d['l'+k] = Part('Leg'+k, (s*hipx, hip, 0), 'Torso')
    return d

def head(p, neck, skin=SKIN, brow='#4a3a2e', s=1.12, tilt=0, jaw=1.0, nose=1.0, fem=0, old=0, eye='#2a3138', smile=0, gaunt=0, hat=1):
    """head local space: y=0 neck joint, chin ~.05, eyes ~.17, crown ~.30"""
    p.M = T(neck) @ RX(tilt) @ Matrix.Scale(s, 4)
    lv = [(.044, .030, .055, .03), (.054, .040*jaw, .092, .035), (.085, .060*jaw, .096, .060), (.115, .073*jaw, .097, .082), (.145, .080, .095, .097),
          (.170, .076, .079, .103), (.194, .083, .096-.006*fem, .107), (.235, .083, .093, .107), (.275, .065, .070, .084), (.300, .032, .034, .042)]
    if hat: lv = lv[:-2]
    rings, cs = [], []
    for i, (y, rx, f, b) in enumerate(lv):
        r = ringy(y, rx, f, b, n=12, pw=.92); c = [col(skin)]*12
        if i == 5:
            for j in (1, 11): r[j].z += .010; c[j] = sh(mix(skin, '#5a4048', .45), .72)
            for j in (2, 10): c[j] = sh(skin, .82)
        if i == 4:
            for j in (1, 2, 10, 11): c[j] = mix(skin, '#b0594a', .16); r[j] *= 1.0
            if gaunt or old:
                for j in (2, 10): r[j].x *= .96
        if i == 3 and (old or gaunt):
            for j in (2, 3, 9, 10): r[j].x *= .88; c[j] = sh(skin, .78)
        if i in (6,): c = [sh(skin, .95)]*12
        if i in (0, 1): c = [sh(skin, .86)]*12
        rings.append(r); cs.append(c)
    p.loft(rings, cs, jit=.03)
    # neck
    p.loft([ringy(-.05, .058, .055, .055, cz=.02, n=8), ringy(.075, .047, .05, .05, cz=.012, n=8)], sh(skin, .72), cap0=False, cap1=False)
    # nose
    w, l = .021*nose, .040*nose; red = mix(skin, '#a8483c', .25)
    p.add([(0, .196, -.090), (-w, .120, -.090), (w, .120, -.090), (0, .128, -.094-l), (0, .112, -.092), (0, .165, -.101-l*.45), (-w*.6, .165, -.083), (w*.6, .165, -.083)],
          [(0, 6, 5), (0, 5, 7), (6, 1, 3, 5), (5, 3, 2, 7), (1, 4, 3), (4, 2, 3), (0, 7, 2, 4, 1, 6)], [skin, skin, skin, red, sh(skin, .6), mix(skin, red, .4), sh(skin, .85), sh(skin, .85)], jit=.02)
    for x in (-1, 1):
        # eye: sclera + iris, brow, ear
        p.blob((x*.034, .168, -.076), (.0155, .0095+.001*fem, .012), WHITE, seg=5, rings=3, ao=False, jit=0)
        p.card([(x*.0315+.0078*sin(2*pi*i/6), .1675+.0085*cos(2*pi*i/6), -.0895) for i in range(6)], sh(eye, .55), jit=0)
        p.box((x*.036, .1795, -.0855), (.036, .007, .014), sh(skin, .74), rot=RZ(x*(4-16*smile-8*old)).to_3x3())
        p.box((x*.037, .1935, -.092), (.040, .013-.006*fem+.003*old, .016), brow, rot=(RZ(x*(7-22*smile-20*old)) @ RY(-x*18)).to_3x3(), taper=.8)
        p.blob((x*.083, .158, .012), (.012, .026, .018), red, seg=5, rings=2)
    p.box((0, .0875, -.0965), (.042, .0055, .006), sh(mix(skin, '#5c2622', .7), .62), ao=False)
    p.box((0, .0795, -.0955), (.030, .008, .008), mix(skin, '#96493f', .5), taper=1.2)

def beard(p, c, L=.06, full=1.0, point=.4, c2=None):
    c2 = c2 or sh(c, 1.18); rise = lambda k: (lambda a: k*(1-cos(a))**1.0*.5)
    st = lambda f: [sh(c, f*(1.12 if i % 2 else .9)) for i in range(12)]
    R = [ringy(.098, .070, .088, .02, dy=rise(.09)), ringy(.092, .086*full, .108, .03, dy=rise(.085)), ringy(.055, .083*full, .116*full, .02, dy=rise(.05)),
         ringy(.02, .066*full, .108*full, -.01), ringy(.02-L*.6, .044*full, .092*full, -.02, dy=lambda a: .012*sin(6*a)), [V((0, .02-L*(1+point), -.075*full))]]
    p.loft(R, [st(.8), st(1), st(1.05), st(.98), [mix(c, c2, .5)]*12, c2], jit=.07)
def moustache(p, c, w=.05, droop=.028):
    for x in (-1, 1): p.tube([(0, .108, -.112), (x*w*.55, .104, -.111), (x*w, .104-droop, -.094)], [.0125, .012, 0], [c, sh(c, 1.1), sh(c, .9)], n=5, tip=True)
def hair(p, c, low=.12, front=.262, vol=1.06, bald=0, ex=.7):
    """cap of hair; front hairline high, back low"""
    f = lambda a: (front-low)*((1+cos(a))/2)**ex
    R = [ringy(low, .086*vol, .094, .112*vol, dy=f, n=12), ringy(low+.03, .092*vol, .100, .118*vol, dy=lambda a: f(a)*.86, n=12)]
    if bald: R[1] = ringy(.232, .084*vol, .088, .108*vol, n=12); p.loft(R, c, cap0=False, cap1=False); return
    R += [ringy(.285, .070*vol, .078, .092*vol), [V((0, .316*vol, .01))]]
    p.loft(R, [c, sh(c, 1.1), c, sh(c, 1.15)], cap0=False)

def fringe(p, c):
    """horseshoe of hair around a bald crown"""
    A = [(-.62+1.24*i/8)*pi+pi for i in range(9)]
    ln = lambda y, k, u=0: [V((sin(a)*.083*k, y+u*abs(cos(a/2))*0-(.035*(1-abs(sin(a/2)))), -cos(a)*(.108 if cos(a) < 0 else .092)*k)) for a in A]
    p.loft([ln(.215, .97), ln(.195, 1.10), ln(.135, 1.14), ln(.095, 1.0)], [sh(c, .9), sh(c, 1.15), c, sh(c, .7)], closed=False, cap0=False, cap1=False)
def souwester(p, c):
    b = lambda a: -.052*((1-cos(a))/2)**1.5+.012*cos(a)
    R = [ringy(.205, .085, .097, .108), ringy(.200, .148, .142, .215, dy=b), ringy(.208, .150, .144, .218, dy=b), ringy(.226, .096, .108, .121), ringy(.262, .090, .101, .114), ringy(.302, .064, .072, .084), [V((0, .325, .01))]]
    p.loft(R, [sh(c, .55), sh(c, .72), sh(c, 1.12), sh(c, .82), c, sh(c, 1.08), sh(c, 1.2)], cap0=False)
    p.box((0, .238, -.108), (.05, .012, .01), sh(c, .62))
def flatcap(p, c):
    R = [ringy(.212, .087, .098, .110), ringy(.226, .104, .128, .122, dy=lambda a: -.006*cos(a)), ringy(.252, .108, .128, .124, dy=lambda a: -.012*cos(a)), ringy(.278, .078, .080, .100), [V((0, .288, .02))]]
    p.loft(R, [sh(c, .6), sh(c, .85), c, sh(c, 1.12), sh(c, 1.2)], cap0=False)
    p.loft([[V((x*.074*k, y-.012*abs(x)**2, z)) for x, y, z in ((-1, .214, -.066), (-.55, .212, -.150-e), (.55, .212, -.150-e), (1, .214, -.066))] for k, y, e in ((1, 0, 0),)]+
           [[V((x*.074, y, z)) for x, y, z in ((-1, .224, -.066), (-.55, .220, -.148), (.55, .220, -.148), (1, .224, -.066))]], [sh(c, .55), sh(c, .8)])
def skipper(p, c):
    R = [ringy(.206, .087, .098, .110), ringy(.240, .090, .102, .113), ringy(.256, .118, .128, .132, dy=lambda a: .014*cos(a)), ringy(.276, .112, .118, .124, dy=lambda a: .012*cos(a)), [V((0, .286, .0))]]
    p.loft(R, [sh(c, .5), sh(c, .5), c, sh(c, 1.15), sh(c, 1.05)], cap0=False)
    p.loft([[V((x, y, z)) for x, y, z in ((-.07, .214, -.070), (-.04, .196, -.146), (.04, .196, -.146), (.07, .214, -.070))], [V((x, y, z)) for x, y, z in ((-.07, .222, -.070), (-.04, .203, -.145), (.04, .203, -.145), (.07, .222, -.070))]], '#1d1c1e')
    p.box((0, .230, -.103), (.022, .018, .008), '#a08c50')
def knitcap(p, c, band, pom=None, slump=0):
    R = [ringy(.205, .088, .100, .112), ringy(.207, .097, .110, .121), ringy(.236, .097, .110, .121), ringy(.240, .090, .102, .113), ringy(.285, .076, .084, .098, cz=slump*.3), ringy(.325, .042, .042, .055, cz=slump*.8), [V((0, .345-slump*.2, slump*1.4))]]
    p.loft(R, [sh(band, .6), band, sh(band, 1.1), sh(c, .8), c, sh(c, 1.1), sh(c, 1.15)], cap0=False)
    if pom: p.blob((0, .352-slump*.2, slump*1.4), .032, pom, seg=6, rings=4, jit=.12)
def scarfhead(p, c, tail=True, knot=True, dot=None):
    f = lambda a: .115*((1+cos(a))/2)**1.2
    def cc(q): return c if not dot or nz(q, 40) < .12 else dot
    R = [ringy(.040, .058, .070, .070), ringy(.085, .092, .060, .105)]
    # open-faced hood: oval opening framed by a rolled edge
    N = 12; rim = []; mid = []; back = []
    for i in range(N):
        a = 2*pi*i/N; x, y = sin(a), cos(a)
        k = 1 if y > 0 else 1.0
        rim.append(V((x*.082, .152+y*(.082 if y > 0 else .112), -.074-.026*max(0, y)-.012*max(0, -y))))
        mid.append(V((x*.103, .155+y*(.112 if y > 0 else .135), -.058-.040*max(0, y)-.02*max(0, -y))))
        back.append(V((x*.104, .160+y*(.150 if y > 0 else .120), .035)))
    b2 = [V((q.x*.72, .165+(q.y-.16)*.78, .112)) for q in back]
    p.loft([rim, mid, back, b2, [V((0, .16, .135))]], [sh(c, .7), sh(c, 1.12), c, sh(c, .92), sh(c, .85)], cap0=False)
    if knot:
        p.blob((0, .018, -.088), (.022, .018, .016), sh(c, 1.1), seg=6, rings=3)
        for x in (-1, 1): p.spike((x*.008, .016, -.092), (x*.045, -.045, -.108), .015, sh(c, 1.05), n=4)
    if tail: p.fin([(-.075, .09, .098), (.075, .09, .098), (.0, -.07, .135)], .012, c)

def arm(p, s, c, L=.56, r=.072, cuff=None, skin=SKIN, bare=0, hand=1.0, fwd=.05, mitt=None, wide=1.0, thick=1.0):
    """hangs straight down from the shoulder pivot; s=-1 left, 1 right"""
    x, y, z = p.pivot; q = lambda a, b, d: (x+s*a, y+b, z-d); cu = cuff or sh(c, .8); sk = mitt or skin
    k = thick; path = [q(-.085, .012, 0), q(-.030, .018, 0), q(.012, -.030, 0), q(.022, -.12, 0), q(.032, -L*.50, -.012), q(.036, -L*.78, fwd*.4), q(.038, -L*.97, fwd), q(.038, -L, fwd)]
    rad = [r*.62, r*.92, r*1.0, r*.95, r*.84*k, r*.80*wide, r*.86*wide*wide, r*.6]
    cc = [c, sh(c, 1.1), sh(c, 1.05), c, sh(c, .9), c, cu, sh(cu, .5)]
    if bare: cc = [c, sh(c, 1.08), c, c, sh(cu, 1.05), skin, sh(skin, .95), skin]; rad[5] = r*.62; rad[6] = r*.5; rad[7] = r*.42
    p.tube(path, rad, cc, n=7)
    if bare: p.tube([q(.028, -L*.42, -.01), q(.033, -L*.56, -.008)], [r*1.0, r*.98], cu, n=8)
    h = hand; hy = -L-.055*h
    p.blob(q(.036, hy+.012, fwd+.006), (.025*h, .050*h, .040*h), lambda v: sk if v[1] > y+hy-.005 else mix(sk, sh(sk, .78), .6), seg=6, rings=4)
    p.blob(q(.034, hy-.040*h, fwd+.020), (.021*h, .034*h, .034*h), sh(sk, .92), seg=5, rings=2)   # curled fingers
    p.tube([q(.020, hy+.03, fwd+.035), q(.012, hy-.01, fwd+.055), q(.012, hy-.035*h, fwd+.05)], [.013*h, .013*h, .006], sh(sk, 1.04), n=4)

def leg(p, s, c, boot, r=.085, bootH=.36, wet=True):
    x, y, z = p.pivot; b = boot
    p.tube([(x, y+.02, 0), (x, y*.55, -.012), (x, bootH-.05, .0)], [r*1.12, r*.92, r*.86], [c, sh(c, .92), sh(c, .7)], n=7, cap0=True, cap1=False)
    p.loft([ringy(bootH-.02, r*.8, r*.8, cx=x, n=7), ringy(bootH, r*1.10, r*1.1, cx=x, n=7), ringy(bootH-.045, r*1.08, r*1.08, cx=x, n=7), ringy(.115, r*.82, r*1.0, r*.9, cx=x, n=7), ringy(.045, r*.92, r*2.35, r*1.0, cx=x+s*.008, n=7), ringy(.02, r*1.0, r*2.55, r*1.08, cx=x+s*.01, n=7), ringy(0, r*1.0, r*2.5, r*1.08, cx=x+s*.01, n=7)],
           [sh(b, .5), sh(b, 1.25), sh(b, 1.1), b, sh(b, 1.2), sh(b, .55), sh(b, .5)])

def wetfn(c, hem, up=.35, noisy=.25, stain='#2c2f2e', k=.55):
    """mid-tone cloth that darkens towards a wet hem and is mottled"""
    return lambda p: mix(sh(c, 1+noisy*nz(p, 7)), stain, k*(1-smooth(hem, hem+up, p[1]+.08*nz(p, 9))))

def buttons(t, xs, ys, zf, c, r=.013):
    for y in ys:
        for x in xs: t.blob((x, y, zf(y)), (r, r, r*.6), c, seg=5, rings=2)

def fisher():
    d = parts(1.375, .205, (0, 1.455, -.01), .86); t = d['t']; c = '#9a7840'; w = wetfn(c, .42, .45)
    prof = [(.44, .285, .215, .225), (.62, .262, .195, .205), (.80, .238, .178, .182), (.965, .218, .165, .165), (1.0, .212, .160, .160), (1.18, .222, .170, .165), (1.32, .215, .150, .150), (1.41, .165, .110, .115), (1.475, .085, .085, .085)]
    zf = lambda y: -curve([(a, f) for a, _, f, _ in prof], y)[0]
    t.loft([ringy(y, x, f, b, n=14, pw=.9, fold=.05 if y < .7 else .02, folds=5) for y, x, f, b in prof], w, cap1=False)
    # shoulder cape, placket, belt rope, collar, pockets
    t.loft([ringy(1.165, .235, .183, .182, n=14, pw=.9, fold=.02), ringy(1.185, .243, .190, .188, n=14, pw=.9, fold=.02), ringy(1.33, .232, .165, .165, n=14, pw=.9), ringy(1.425, .165, .118, .122, n=14)], [sh(c, .6), sh(c, .95), sh(c, 1.12), sh(c, 1.1)], cap0=False, cap1=False)
    t.loft([ringy(1.40, .110, .108, .105, n=10), ringy(1.485, .112, .125, .100, n=10, dy=lambda a: .025*-cos(a)), ringy(1.475, .085, .092, .078, n=10, dy=lambda a: .02*-cos(a))], [sh(c, .75), sh(c, 1.2), sh(c, .5)], cap0=False, cap1=False)
    t.loft([[V((x, y, zf(y)-o)) for x, o in ((-.028, .002), (-.028, .014), (.028, .014), (.028, .002))] for y in (.47, .70, .97, 1.16)], [sh(c, .55), sh(c, .8), sh(c, .9), sh(c, .95)])
    buttons(t, (0,), (.62, .78, 1.08), lambda y: zf(y)-.018, '#3b3026')
    t.tube([p for p in ringy(.985, .222, .172, .170, n=12, pw=.9)]+[ringy(.985, .222, .172, .170, n=12, pw=.9)[0]], .014, '#8d8066', n=4, cap0=False, cap1=False)
    for x in (-.03, .035): t.tube([(x*.4, .98, -.185), (x, .90, -.195), (x*1.3, .84, -.20)], [.011, .010, .012], '#7d7159', n=4)
    for x in (-1, 1): t.box((x*.135, .80, -.150), (.105, .04, .035), sh(c, .82), rot=(RY(-x*30) @ RX(-6)).to_3x3())
    h = d['h']; head(h, h.pivot, skin='#b5836a', brow='#5d5348', nose=1.15, eye='#33454f')
    beard(h, '#6b5b4b', L=.085, full=1.03); moustache(h, '#75644f', .056, .03); hair(h, '#5a4c3f', low=.10, front=.20, bald=1); souwester(h, '#9f7c42')
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, sh(c, 1.0), wide=1.08, r=.078, skin='#b5836a', cuff=sh(c, .85), hand=1.12); leg(d['l'+k], s, '#3c3a38', '#2b2a2b', bootH=.40)
    return d

def knit(c, band, y0, y1, c2):
    def f(p):
        y = p[1]
        if y0 < y < y1: return band if (int((y-y0)/.03) % 2 == 0) else c2
        return sh(c, 1+.15*nz(p, 12))
    return f

def sweater_torso(t, c, band, trousers, k=1.0, yoke=True, hem=.86, bell=0):
    st = lambda f, a, b: [sh(a if i % 2 else b, f) for i in range(16)]
    prof = [(.80, .168, .130, .135), (hem-.012, .172, .135, .14), (hem-.01, .188, .146, .150), (hem+.05, .182, .145, .146), (hem+.07, .195, .155+bell, .152), (1.08, .200, .152+bell, .155), (1.20, .214, .158+bell*.5, .158), (1.245, .216, .155, .157), (1.29, .213, .150, .154), (1.34, .205, .138, .146), (1.40, .165, .108, .118), (1.445, .092, .085, .085)]
    A = col(c)
    cs = [[col(trousers)]*16, [sh(trousers, .7)]*16, [sh(A, .7)]*16, [sh(A, .85)]*16, [A]*16, [sh(A, 1.04)]*16, [A]*16]
    cs += [st(1, band, A), st(1, A, band), st(1, band, band), [sh(A, 1.05)]*16, [sh(A, .9)]*16] if yoke else [[sh(A, 1.05)]*16]*5
    t.loft([ringy(y, x*k, f*k, b*k, n=16, pw=.9) for y, x, f, b in prof], cs, cap1=False, jit=.04, flatc=True)
    t.loft([ringy(1.42, .090, .092, .085, n=10), ringy(1.455, .090, .095, .080, n=10), ringy(1.505, .078, .084, .068, n=10), ringy(1.50, .062, .066, .055, n=10)], [sh(A, .8), sh(A, 1.1), A, sh(A, .5)], cap0=False, cap1=False)

def man_a():
    d = parts(1.355, .195, (0, 1.45, -.01), .86, .092); t = d['t']; c = '#5b6b78'
    sweater_torso(t, c, '#b8b2a2', '#4a4640'); tr = '#4f4a42'
    for x in (-1, 1): t.tube([(x*.085, .87, -.160), (x*.085, 1.0, -.168)], .012, '#3a2f28', n=4)   # brace ends
    h = d['h']; head(h, h.pivot, skin='#c0917a', brow='#7a5a35', nose=1.0, jaw=1.04, eye='#3d5560'); hair(h, '#7f6038', low=.115, front=.215, bald=1); moustache(h, '#8a6a3e', .044, .012); flatcap(h, '#55504a')
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, cuff=sh(c, .75), skin='#c0917a', r=.068, hand=1.05); leg(d['l'+k], s, tr, '#38302a', r=.080, bootH=.30)
    return d

def man_b():
    d = parts(1.30, .255, (0, 1.39, -.03), .80, .115); t = d['t']; c = '#8a8274'; ap = '#7b7468'
    prof = [(.72, .215, .19, .17), (.80, .232, .222, .185), (.95, .248, .262, .19), (1.08, .252, .258, .19), (1.20, .252, .215, .18), (1.30, .225, .165, .16), (1.36, .165, .12, .125), (1.41, .09, .085, .085)]
    st = lambda i: [sh(c, 1.08 if j % 2 else .84) for j in range(16)]
    t.loft([ringy(y, x, f, b, n=16, pw=.9) for y, x, f, b in prof], [[sh('#403c3a', .9)]*16, [col('#403c3a')]*16]+[st(i) for i in range(6)], cap1=False)
    zf = lambda y: curve([(a, f) for a, _, f, _ in prof], y)[0]; xf = lambda y: curve([(a, f) for a, f, _, _ in prof], y)[0]
    # leather apron wrapping the belly, with bib
    rows = []
    for y, hw, o in ((.40, .95, .028), (.58, .95, .022), (.78, .95, .016), (1.0, .95, .014), (1.06, .62, .014), (1.24, .46, .012)):
        r = []
        for i in range(7):
            a = (i-3)/3*hw*1.25; yy = max(y, .72); X = math.copysign(abs(sin(a))**.9, a)*(xf(yy)+o); Z = -cos(a)**.9*(zf(yy)+o)
            r.append(V((X, y+(.012*sin(i*2.1) if y < .5 else 0), Z-.012*(y < .7)*cos(i*2.4))))
        rows.append(r)
    grid = [q for r in rows for q in r]; inner = [q*1 for q in grid]
    for q in inner: q.z += .012; q.x *= .985
    n = len(grid); F = []
    for off, _ in ((0, 0), (n, 1)): F += [(off+i*7+j, off+i*7+j+1, off+i*7+j+8, off+i*7+j+7) for i in range(5) for j in range(6)]
    ed = [j for j in range(7)]+[i*7+6 for i in range(1, 6)]+[35+j for j in range(5, -1, -1)]+[i*7 for i in range(4, 0, -1)]
    F += [(a, b, b+n, a+n) for a, b in zip(ed, ed[1:]+ed[:1])]
    def ac(p): return mix(mix(ap, '#5f3530', .55*max(0, nz(p, 6)+.15)), '#38332f', .5*(1-smooth(.38, .62, p[1])))
    t.add(grid+inner, F, ac)
    for x in (-1, 1): t.tube([(x*.10, 1.235, -.200), (x*.115, 1.34, -.12), (x*.10, 1.385, -.0)], .012, sh(ap, .7), n=4)
    t.loft([ringy(1.375, .105, .105, .10, n=10), ringy(1.43, .10, .11, .085, n=10), ringy(1.42, .075, .08, .06, n=10)], [sh(c, .8), sh(c, 1.15), sh(c, .5)], cap0=False, cap1=False)
    h = d['h']; sk = '#bd8069'; head(h, h.pivot, skin=sk, brow='#6e6a64', nose=1.35, jaw=1.22, s=1.16, eye='#3a3d3a')
    hair(h, '#8b867c', low=.10, front=.215, bald=1); skipper(h, '#2f3640'); moustache(h, '#98938a', .062, .038)
    for x in (-1, 1): h.tube([(x*.088, .17, -.02), (x*.088, .11, -.035), (x*.068, .062, -.065)], [.014, .022, .008], '#8f8a80', n=5)
    h.tube([(.028, .088, -.095), (.045, .078, -.150), (.052, .076, -.172)], [.006, .006, .008], '#2a211c', n=5)
    h.loft([ringy(.066, .012, .012, cx=.054, cz=-.180, n=6), ringy(.085, .018, .018, cx=.054, cz=-.180, n=6), ringy(.108, .017, .017, cx=.054, cz=-.182, n=6), ringy(.100, .011, .011, cx=.054, cz=-.182, n=6)], ['#4a2c1e', '#6b4029', '#5a3522', '#1a1210'])
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, r=.088, L=.53, bare=1, skin=sk, hand=1.25); leg(d['l'+k], s, '#403c3a', '#2d2927', r=.098, bootH=.30)
    return d

def skirt(t, c, prof, folds=8, amp=.06, n=20, hem=.02, stain='#2b2a2c'):
    w = wetfn(c, hem, .35, .12, stain, .6)
    def f(p): return sh(w(p), 1+.10*sin(folds*math.atan2(p[0], -p[2])+1.1))
    t.loft([ringy(y, x, zf, b, n=n, fold=amp*(1-smooth(.1, 1.0, y)*.9), folds=folds, dy=(lambda a: .012*sin(3*a)) if y < .1 else None) for y, x, zf, b in prof], f, cap1=False)
    return prof

def shoes(t, x=.085, c='#2a2523'):
    for s in (-1, 1): t.blob((s*x, .035, -.235), (.045, .045, .085), c, seg=6, rings=3, fn=lambda p: V((p.x, max(0, p.y), p.z)))

def woman_a():
    d = parts(1.255, .165, (0, 1.345, -.01)); t = d['t']; sk = '#54545f'; sw = '#7c5048'
    skirt(t, sk, [(.02, .315, .285, .33), (.10, .312, .28, .325), (.45, .245, .215, .255), (.78, .185, .150, .185), (.93, .145, .118, .13), (.97, .142, .115, .125)])
    t.loft([ringy(y, x, f, b, n=12, pw=.92) for y, x, f, b in ((.94, .146, .120, .128), (1.10, .165, .145, .135), (1.22, .172, .140, .135), (1.31, .14, .10, .11), (1.36, .07, .07, .07))], '#6b6a66', cap1=False)
    # apron panel
    t.loft([[V((x*w, y, -z)) for x, z in ((-1, zc-.055), (-.5, zc-.012), (0, zc), (.5, zc-.012), (1, zc-.055), (0, zc-.09))] for y, w, zc in ((.20, .135, .285), (.45, .125, .238), (.78, .105, .172), (.955, .085, .135))], ['#7f7b72', '#a09b8e', '#aba698', '#aba698'])
    # shawl: big triangular wrap, crossing ends in front, fringe
    pat = lambda a, b: [sh(a if (i % 3) else b, 1) for i in range(18)]
    dy = lambda a: -.26*((1-cos(a))/2)**2.2+.02*cos(a)-.03*sin(a)**2
    zig = lambda a: dy(a)+.018*sin(9*a)
    t.loft([ringy(1.045, .200, .165, .200, n=18, dy=zig), ringy(1.075, .228, .180, .215, n=18, dy=dy), ringy(1.20, .218, .162, .180, n=18, dy=lambda a: dy(a)*.45), ringy(1.29, .175, .128, .140, n=18), ringy(1.365, .100, .105, .095, n=18), ringy(1.39, .075, .082, .07, n=18)],
           [pat(sh(sw, .6), sh(sw, .45)), pat('#a8988a', sw), pat(sw, sh(sw, 1.25)), pat(sh(sw, 1.1), sw), pat(sh(sw, 1.15), sh(sw, .95)), sh(sw, .6)], cap0=False, cap1=False, jit=.07)
    t.fin([(-.045, 1.26, -.150), (.045, 1.29, -.145), (.075, .93, -.200), (.01, .90, -.205)], .016, [sh(sw, 1.15), sh(sw, 1.1), sh(sw, .85), sh(sw, .8)])
    h = d['h']; head(h, h.pivot, hat=0, skin='#c79a85', brow='#5d4636', s=1.08, jaw=.90, nose=.8, fem=1, eye='#3f4f4a', smile=.5)
    hair(h, '#6d513a', low=.10, front=.258, vol=1.07, ex=1.5); h.blob((0, .235, .125), (.050, .046, .040), '#644a35', seg=7, rings=4)
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, '#6b6a66', L=.50, r=.062, cuff='#8f8b80', skin='#c79a85', hand=.88)
    shoes(t); return d

def woman_b():
    d = parts(1.30, .185, (0, 1.385, -.01), .80, .095); t = d['t']; c = '#5f6a55'; w = wetfn(c, .33, .45)
    prof = [(.34, .275, .225, .235), (.55, .248, .200, .210), (.80, .208, .165, .175), (.93, .180, .145, .148), (1.08, .196, .172, .155), (1.22, .197, .155, .150), (1.34, .15, .105, .115), (1.41, .08, .08, .08)]
    zf = lambda y: -curve([(a, f) for a, _, f, _ in prof], y)[0]
    t.loft([ringy(y, x, f, b, n=14, pw=.92, fold=.05 if y < .6 else .015, folds=6) for y, x, f, b in prof], w, cap1=False)
    t.loft([ringy(.90, .190, .155, .157, n=14, pw=.92), ringy(.905, .196, .161, .163, n=14, pw=.92), ringy(.95, .196, .161, .163, n=14, pw=.92), ringy(.955, .186, .15, .153, n=14, pw=.92)], ['#2e2a26', '#4b3d30', '#54453a', '#2e2a26'], cap0=False, cap1=False)
    t.box((0, .927, -.168), (.05, .045, .015), '#8f8a78')
    t.loft([[V((x, y, zf(y)-o)) for x, o in ((.02, .0), (.02, .013), (.075, .010), (.075, -.004))] for y in (.38, .60, .88)], [sh(c, .5), sh(c, .78), sh(c, .85)])
    t.loft([[V((x, y, zf(y)-o)) for x, o in ((.02, .0), (.02, .013), (.075, .010), (.075, -.004))] for y in (.97, 1.10, 1.28)], [sh(c, .7), sh(c, .85), sh(c, .9)])
    buttons(t, (.047,), (.55, .72, 1.05, 1.18), lambda y: zf(y)-.018, '#2a2824')
    t.loft([ringy(1.34, .125, .118, .115, n=10), ringy(1.42, .128, .138, .110, n=10, dy=lambda a: -.03*cos(a)), ringy(1.405, .09, .095, .08, n=10, dy=lambda a: -.02*cos(a))], [sh(c, .75), sh(c, 1.25), sh(c, .5)], cap0=False, cap1=False)
    h = d['h']; head(h, h.pivot, skin='#b98872', brow='#4a4038', s=1.10, jaw=.96, nose=1.0, fem=.6, eye='#3a4650')
    hair(h, '#8f7a5c', low=.13, front=.238, vol=1.0, bald=1); scarfhead(h, '#8c4a40')
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, L=.52, r=.068, cuff=sh(c, .8), skin='#b98872', hand=1.0); leg(d['l'+k], s, '#46423e', '#2a2a2c', r=.078, bootH=.38)
    return d

def elder():
    # bent forward: spine curves towards -Z
    d = parts(1.13, .185, (0, 1.215, -.215), .74, .09, shz=-.15); t = d['t']; c = '#5a5148'; w = wetfn(c, .30, .4)
    prof = [(.32, .235, .185, .215, .03), (.55, .222, .180, .20, .03), (.78, .205, .165, .19, .02), (.92, .200, .150, .185, -.01), (1.05, .205, .140, .185, -.07), (1.15, .190, .120, .165, -.125), (1.215, .130, .09, .125, -.165), (1.245, .075, .07, .075, -.20)]
    t.loft([ringy(y, x, f, b, cz=z, n=14, pw=.92, fold=.04 if y < .6 else .015, folds=6) for y, x, f, b, z in prof], w, cap1=False)
    t.loft([[V((x, y, z)) for x, z in ((-.02, z0), (-.02, z0-.014), (.025, z0-.014), (.025, z0))] for y, z0 in ((.36, -.155), (.55, -.148), (.78, -.143), (.95, -.160), (1.08, -.212))], sh(c, .75))
    buttons(t, (0,), (.55, .78), lambda y: -.170, '#8a7c5c')
    # wool scarf
    t.loft([ringy(1.185, .125, .125, .125, cz=-.18, n=12), ringy(1.225, .130, .140, .115, cz=-.19, n=12, fold=.03), ringy(1.275, .105, .110, .095, cz=-.20, n=12), ringy(1.27, .07, .08, .07, cz=-.205, n=12)], ['#54302c', '#7a443d', '#8a5148', '#3a2220'], cap0=False, cap1=False)
    t.fin([(.05, 1.21, -.315), (.11, 1.21, -.300), (.115, .90, -.245), (.055, .88, -.25)], .018, ['#7a443d', '#7a443d', '#94877a', '#94877a'])
    h = d['h']; sk = '#b48f7c'; head(h, h.pivot, skin=sk, brow='#c4beb2', nose=1.4, old=1, s=1.10, eye='#5b6b70', tilt=4)
    hair(h, '#b9b3a6', low=.08, front=.215, vol=1.04, bald=1); beard(h, '#b3ada0', L=.15, full=1.0, point=.35, c2='#8f897d'); moustache(h, '#c6c0b3', .055, .045); knitcap(h, '#6a3f3a', '#4d5a60', slump=.05)
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, L=.48, r=.064, cuff=sh(c, .7), skin=sk, hand=1.0, fwd=.13 if s > 0 else .06); leg(d['l'+k], s, '#3f3b37', '#2f2824', r=.076, bootH=.22)
    a = d['aR']; x, y, z = .223, .615, -.30
    a.tube([(x, y+.03, z+.10), (x, y+.055, z+.06), (x, y+.05, z), (x, y-.05, z-.015), (x+.012, .30, z-.04), (x, .0, z-.07)], [.011, .015, .017, .014, .013, .011], ['#3f2c1e', '#5a4029', '#6a4c31', '#4f3825', '#463222', '#2b2420'], n=5)
    return d

def child():
    d = parts(.835, .125, (0, .895, -.008), .50, .062); t = d['t']; c = '#7a6a4e'
    prof = [(.43, .118, .095, .10), (.475, .120, .097, .10), (.48, .150, .122, .125), (.53, .148, .12, .122), (.55, .158, .13, .132), (.68, .148, .122, .122), (.80, .140, .105, .11), (.87, .095, .078, .08), (.90, .06, .06, .06)]
    N = 14; A = col(c); pt = [sh('#b9ae96', 1) if i % 2 else A for i in range(N)]
    t.loft([ringy(y, x, f, b, n=N, pw=.92) for y, x, f, b in prof], [['#3e3f45']*N, ['#2b2b30']*N, [sh(A, .7)]*N, [sh(A, .9)]*N, pt, [A]*N, [sh(A, 1.08)]*N, [A]*N, [sh(A, .7)]*N], cap1=False, flatc=True)
    t.loft([ringy(.845, .088, .092, .088, n=10), ringy(.875, .100, .112, .092, n=10, fold=.04), ringy(.925, .092, .100, .082, n=10), ringy(.92, .06, .065, .055, n=10)], ['#3c4a55', '#5f7482', '#6d8492', '#2d3740'], cap0=False, cap1=False)
    t.fin([(-.075, .885, -.090), (-.025, .885, -.105), (-.030, .63, -.140), (-.085, .64, -.132)], .016, ['#5f7482', '#5f7482', '#a8a597', '#a8a597'])
    h = d['h']; head(h, h.pivot, skin='#cfa28c', brow='#a08558', s=.98, jaw=.94, nose=.62, fem=1, eye='#3b5866', smile=.9)
    hair(h, '#a98d5c', low=.085, front=.225, vol=1.06, bald=1); knitcap(h, '#8a4a40', '#a39a86', pom='#b3aa96')
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, L=.34, r=.050, cuff=sh(c, .8), hand=.72, mitt='#6b3c38', fwd=.03); leg(d['l'+k], s, '#3e3f45', '#33302e', r=.052, bootH=.17)
    return d

def priest():
    d = parts(1.39, .185, (0, 1.495, -.01)); t = d['t']; c = '#3b3a40'
    skirt(t, c, [(.02, .275, .245, .29), (.12, .27, .24, .28), (.55, .225, .19, .225), (.95, .185, .145, .165), (1.15, .188, .150, .155), (1.32, .190, .140, .145), (1.42, .145, .10, .11), (1.49, .07, .07, .07)], folds=7, amp=.055, n=18, stain='#26262a')
    # front stole panels (samarie) and buttons
    prof = [(.05, .252), (.12, .245), (.55, .193), (.95, .148), (1.15, .153), (1.32, .143), (1.40, .115)]
    for s in (-1, 1): t.loft([[V((s*x, y, -z+o)) for x, o in ((.022, -.002), (.022, -.018), (.082, -.006), (.082, .012))] for y, z in prof], [sh(c, .75)]+[sh(c, 1.35)]*6)
    buttons(t, (0,), [.35+.13*i for i in range(7)], lambda y: -curve(prof, y)[0]-.006, '#6f6d70', r=.010)
    # ruff: pleated disc
    n = 28; f = lambda k: (lambda a: k*cos(a*14))
    tilt = lambda k: (lambda a: k*cos(a*14)+.012*-cos(a))
    W = '#d6d3c8'
    t.loft([ringy(1.468, .070, .075, .07, n=n), ringy(1.462, .165, .170, .165, n=n, dy=tilt(.016)), ringy(1.488, .172, .177, .172, n=n, dy=tilt(.016)), ringy(1.505, .075, .08, .072, n=n)], [['#7d7c7a']*n, ['#a9a7a0']*n, [W if i % 2 else '#b5b2a8' for i in range(n)], ['#98968f']*n], cap0=False, cap1=False, jit=.02)
    h = d['h']; head(h, h.pivot, hat=0, skin='#c0a08e', brow='#77706a', nose=1.2, old=.6, jaw=.92, gaunt=1, eye='#23282c', s=1.10)
    fringe(h, '#8d8780')
    for x in (-1, 1): h.tube([(x*.078, .175, -.03), (x*.076, .12, -.04), (x*.068, .085, -.06)], [.010, .014, .004], '#8d8780', n=5)
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, L=.55, r=.070, wide=1.22, cuff=sh(c, .8), skin='#c0a08e', hand=.95)
    a = d['aL']; t.fin([(0, 0, 0), (.001, 0, 0), (0, .001, 0)], .0001, c) if 0 else None
    # black book held in the left hand
    x, y, z = -.232, .775, -.055
    a.box((x, y, z-.01), (.045, .17, .125), '#1f1c1d'); a.box((x, y+.002, z-.014), (.030, .160, .125), '#b9b09a')
    shoes(t, .08, '#1c1a1a'); return d

def robed():
    d = parts(1.40, .195, (0, 1.47, -.03)); t = d['t']; c = '#4b524e'; w0 = [(.0, .345, .33, .40), (.09, .335, .31, .385), (.50, .262, .22, .28), (.95, .215, .165, .195), (1.02, .200, .155, .175), (1.22, .218, .165, .17), (1.36, .20, .14, .155), (1.45, .13, .10, .12), (1.52, .07, .07, .08)]
    skirt(t, c, w0, folds=9, amp=.07, n=22, hem=.0, stain='#1c2222')
    # kelp rope girdle, hanging ends, bone/hook charms
    rg = ringy(.985, .215, .168, .192, n=12); t.tube(rg+[rg[0]], .016, '#6a6a48', n=4, cap0=False, cap1=False)
    for x, l in ((-.035, .62), (.02, .50), (.05, .70)): t.tube([(x*.4, .98, -.185), (x, .85, -.215), (x*1.5, l, -.235)], [.012, .010, .007], ['#6a6a48', '#5b5f42', '#474b38'], n=4)
    t.tube([(.075, .70, -.235), (.075, .655, -.238), (.055, .635, -.24), (.035, .655, -.24)], [.007, .008, .007, .001], '#b8b09a', n=4)
    # mantle with ragged edge
    t.loft([ringy(1.10, .225, .19, .235, n=18, dy=lambda a: .03*sin(9*a)-.10*((1-cos(a))/2)**2), ringy(1.14, .255, .205, .250, n=18, dy=lambda a: .03*sin(9*a)-.10*((1-cos(a))/2)**2), ringy(1.32, .236, .165, .185, n=18), ringy(1.44, .15, .125, .14, n=18), ringy(1.50, .10, .105, .10, n=18)], [sh(c, .45), sh(c, .8), sh(c, 1.12), sh(c, 1.15), sh(c, .9)], cap0=False, cap1=False)
    # hood: egg-shaped opening (void) sweeping to a drooping point
    h = d['h']; h.M = T(h.pivot); N = 14
    def oval(rx, up, dn, cy, z, tilt=0, k=1):
        r = []
        for i in range(N):
            a = 2*pi*i/N; y = cos(a)*(up if cos(a) > 0 else dn)
            r.append(V((sin(a)*rx*(1-.18*max(0, cos(a))), cy+y, z-tilt*y)))
        return r
    H = [oval(.055, .07, .09, .13, .02), oval(.078, .115, .115, .135, -.085, .22), oval(.092, .145, .135, .137, -.155, .32), oval(.106, .165, .142, .140, -.135, .30), oval(.128, .180, .150, .145, -.03, .12), oval(.118, .160, .145, .150, .075, -.1), oval(.075, .10, .10, .165, .150, -.25), oval(.034, .045, .04, .150, .215, -.4), [V((0, .10, .255))]]
    h.loft(H, ['#020303', '#060808', sh(c, .5), sh(c, 1.25), c, sh(c, .95), sh(c, .9), sh(c, .8), sh(c, .7)], cap0=True)
    for s, k in ((-1, 'L'), (1, 'R')):
        a = d['a'+k]; x, y, z = a.pivot; q = lambda i, j, m: (x+s*i, y+j, z-m)
        a.tube([q(-.03, .04, 0), q(.0, .0, 0), q(.02, -.22, .0), q(.04, -.42, .02), q(.045, -.56, .05), q(.045, -.50, .05)], [.045, .078, .074, (.082, .10), (.088, .150), (.05, .09)], [c, sh(c, 1.1), c, sh(c, .95), sh(c, .6), '#0a0c0c'], n=9)
        for f in range(4): a.tube([q(.045, -.50, .02+f*.022), q(.045, -.61, .015+f*.028), q(.040, -.70+.015*abs(f-1.5), .03+f*.026)], [.011, .009, 0], ['#7f8a84', '#8b958d', '#4c5350'], n=4, tip=True)
    return d

def elder_woman():
    """Mor Åse: samme krumme rygg og stokk som elder, men skaut, sjal og skjørt."""
    d = parts(1.13, .185, (0, 1.215, -.215), None, .09, shz=-.15); t = d['t']; c = '#5a5148'; sw = '#6f5a3c'
    prof = [(.02, .300, .270, .31, .04), (.12, .295, .262, .30, .04), (.45, .250, .212, .245, .03), (.78, .212, .172, .198, .02), (.92, .200, .150, .185, -.01), (1.05, .205, .140, .185, -.07), (1.15, .190, .120, .165, -.125), (1.215, .130, .09, .125, -.165), (1.245, .075, .07, .075, -.20)]
    t.loft([ringy(y, x, f, b, cz=z, n=18, fold=.06 if y < .6 else .015, folds=8) for y, x, f, b, z in prof], wetfn(c, .02, .35, .12, '#2b2a2c', .6), cap1=False)
    # forkle
    t.loft([[V((x*w, y, z)) for x, z in ((-1, zc+.055), (-.5, zc+.012), (0, zc), (.5, zc+.012), (1, zc+.055), (0, zc+.09))] for y, w, zc in ((.18, .135, -.235), (.45, .125, -.195), (.78, .105, -.165), (.95, .085, -.172))], ['#7f7b72', '#a09b8e', '#aba698', '#aba698'])
    # sjal over skuldrene, med tunger
    pat = lambda a, b: [sh(a if (i % 3) else b, 1) for i in range(18)]
    dy = lambda a: -.20*((1-cos(a))/2)**2.2-.03*sin(a)**2
    t.loft([ringy(.93, .232, .190, .215, cz=-.03, n=18, dy=lambda a: dy(a)+.018*sin(9*a)), ringy(.97, .245, .185, .225, cz=-.04, n=18, dy=dy), ringy(1.10, .228, .150, .195, cz=-.10, n=18, dy=lambda a: dy(a)*.45), ringy(1.19, .165, .115, .145, cz=-.155, n=18), ringy(1.265, .095, .10, .085, cz=-.205, n=18), ringy(1.262, .07, .08, .07, cz=-.205, n=18)],
           [pat(sh(sw, .6), sh(sw, .45)), pat('#a8988a', sw), pat(sw, sh(sw, 1.3)), pat(sh(sw, 1.1), sw), sh(sw, 1.15), sh(sw, .6)], cap0=False, cap1=False, jit=.07)
    h = d['h']; sk = '#b98f7a'; head(h, h.pivot, skin=sk, brow='#c4beb2', nose=1.15, old=1, s=1.08, jaw=.92, fem=1, eye='#5b6b70', tilt=4, smile=.7)
    hair(h, '#c9c4b8', low=.13, front=.232, vol=1.0, bald=1); scarfhead(h, '#8a3f34', dot='#cbb98f')
    for s, k in ((-1, 'L'), (1, 'R')): arm(d['a'+k], s, c, L=.48, r=.062, cuff=sh(c, .7), skin=sk, hand=.92, fwd=.13 if s > 0 else .06)
    a = d['aR']; x, y, z = .223, .615, -.30
    a.tube([(x, y+.03, z+.10), (x, y+.055, z+.06), (x, y+.05, z), (x, y-.05, z-.015), (x+.012, .30, z-.04), (x, .0, z-.07)], [.011, .015, .017, .014, .013, .011], ['#3f2c1e', '#5a4029', '#6a4c31', '#4f3825', '#463222', '#2b2420'], n=5)
    shoes(t, .08); return d

def lamp(p, x, y, z, k=1.0):
    """liten lykt som henger i ringen sin; y er toppen"""
    f = '#2c2620'; q = lambda r, h: [V((x+r*k*sin(2*pi*i/6), y-h*k, z-r*k*cos(2*pi*i/6))) for i in range(6)]
    p.tube([(x, y+.02*k, z), (x, y-.03*k, z)], [.004*k, .004*k], f, n=4)
    p.loft([q(.010, .025), q(.040, .055), q(.036, .062)], f)
    p.blob((x, y-.098*k, z), (.026*k, .036*k, .026*k), '#ffcf7a', mat=1, seg=6, rings=4, jit=0)
    p.loft([q(.034, .134), q(.040, .140), q(.034, .158)], f)
    for i in range(0, 6, 2):
        a = 2*pi*i/6; u, w = x+.035*k*sin(a), z-.035*k*cos(a); p.tube([(u, y-.055*k, w), (u, y-.142*k, w)], [.004*k]*2, f, n=4)

def lykt():
    """Lyktekona: den hettekledde, med lykter der ansiktet skulle vært"""
    d = robed(); t = d['t']; h = d['h']
    # stang over skuldrene med lykter i hver ende
    t.tube([(-.62, 1.40, -.02), (-.3, 1.475, .06), (0, 1.49, .09), (.3, 1.475, .06), (.62, 1.40, -.02)], [.013, .017, .019, .017, .013], '#4a3a2a', n=5)
    for x, y, k in ((-.60, 1.385, 1.35), (-.44, 1.42, 1.0), (.46, 1.42, 1.1), (.61, 1.385, 1.45)): lamp(t, x, y, -.02, k)
    for x, y, z, k in ((-.12, 1.00, -.235, 1.0), (.10, 1.02, -.235, .8), (.17, .86, -.235, 1.1), (-.02, .84, -.25, .85)): lamp(t, x, y, z, k)
    # i hetta: bare lykter
    for x, y, z, k in ((-.034, .235, -.115, .62), (.036, .225, -.120, .66), (.0, .150, -.135, .55)): lamp(h, x, y, z, k)
    return d

CH = dict(elder_woman=elder_woman, lykt=lykt, fisher=fisher, man_a=man_a, man_b=man_b, woman_a=woman_a, woman_b=woman_b, elder=elder, child=child, priest=priest, robed=robed)
def make(name):
    build(name, list(CH[name]().values()), ao=.30, lo=.36, ground=0, var=.10, vs=6, sat=.80)
JOBS = {k: (lambda k=k: make(k)) for k in CH}
