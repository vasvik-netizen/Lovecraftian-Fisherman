"""Hoder, hår, hender, klær og hatter. Hodet har øyelinja i y=0, haka i -.115 og issen i +.115."""
from sdf import *

DEF = dict(skin='#b98a72', w=1.0, jaw=1.0, chin=1.0, chinz=0, cheek=1.0, brow=1.0, nose=1.0, nl=1.0, hook=0, bulb=1.0, bent=0, eye='#3d5058', es=1.0, esp=1.0, lid=.35, low=.25,
           mw=1.0, lip=1.0, lipc=None, smile=0, open=0, age=.3, fat=0, gaunt=0, ear=1.0, h=1.0, sag=0, red=.5, dirt=.2, white='#cfc9ba', pupil=1, slant=0, asym=.5, neck=1.0, look=(0, 0), patch=None, dead=0, browc='#4a3a2e', browt=1.0, browa=0, stub=0, stubc='#4b4642', scar=None)

def head(R, t, scale=1.0, neckto=None, **kw):
    """R, t: hodets stilling. Gir lag."""
    o = {**DEF, **kw}; g = type('o', (), o); M = (R * scale, np.array(t, float)); sk = hexc(g.skin)
    s = Layer('Head', sk, k=.020, M=M, res=.62, var=.07, vf=26, lod=2.0, spec=.32, rough=.6, kind='hud')
    w = g.w; H = g.h
    s.add(ell((0, .034, .010), (.077, .084, .097)))
    s.add(ell((0, -.030 * H, -.026), (.060 * w * (1 - .12 * g.gaunt), .084 * H, .062)), k=.03)
    for x in (-1, 1):
        s.add(cap((x * .052 * w * g.jaw, -.056 * H, .006), (x * .012, -.101 * H, -.060 + g.chinz), .020 + .008 * g.fat, .016), k=.03)
        s.add(ell((x * .046 * w, -.026 * H, -.058), (.019 * g.cheek, .014 * g.cheek, .018 * g.cheek)), k=.022)
        if g.fat: s.add(ell((x * .042 * w, -.062 * H, -.045), (.026 * g.fat + .008, .026, .028)), k=.03)
        s.add(cap((x * .008, .017, -.0895), (x * .050 * w, .017 - .004 * g.sag, -.066), .0105 * g.brow, .008 * g.brow), k=.014)
    s.add(ell((0, -.102 * H, -.068 + g.chinz), (.021 * g.chin * w, .014 * g.chin, .014 * g.chin)), k=.018)
    if g.fat: s.add(ell((0, -.112 * H, -.028), (.045, .024 * g.fat, .040)), k=.03)
    # øyehuler
    ex = .0315 * g.esp; er = .0128 * g.es; ez = -.0745; ey = -.002
    for x in (-1, 1):
        s.sub(ell((x * ex, ey - .001, -.099), (.020, .0135 + .003 * g.gaunt, .015 + .004 * g.gaunt)), k=.014)
        if g.gaunt: s.sub(ell((x * .064 * w, -.055 * H, -.045), (.016, .026, .020)), k=.03 * g.gaunt + .002)
        s.sub(ell((x * .084, .010, -.045), (.012, .028, .022)), k=.02)     # tinning
    # nese
    L = .046 * g.nl; nz = -.108 - .010 * (g.nose - 1) - .004 * g.hook; b = g.bent * .006
    s.add(cap((0, .010, -.088), (b, -.018, -.099 - .010 * g.hook), .0070 * (.6 + .4 * g.nose), .0085 * g.nose ** .5), k=.010)
    s.add(cap((b, -.018, -.099 - .010 * g.hook), (b * .4, -L + .004, nz), .0085 * g.nose ** .5, .0095 * g.nose * g.bulb), k=.008)
    for x in (-1, 1): s.add(ell((x * .0125 * g.nose, -L + .001, nz + .012), (.0068 * g.nose, .0065 * g.nose, .0095)), k=.007)
    # munn
    my = -.071 * H; mz = -.0875 - .004 * g.lip; W = .024 * g.mw; up = g.smile * .008
    s.add(ell((0, my + .003, -.074), (.030 * w, .021, .019)), k=.018)
    lc = lambda q, dy, dz: tube([(-W, my + up + dy * .1, mz + .0125), (-W * .5, my + dy * .8 + up * .25, mz + .003 + dz), (0, my + dy * .75, mz + dz), (W * .5, my + dy * .8 + up * .25, mz + .003 + dz), (W, my + up + dy * .1, mz + .0125)], [.0012, q, q, q, .0012])
    op = g.open * .010
    uL, lL = lc(.0040 * g.lip, .0040 + op * .25, .001), lc(.0050 * g.lip, -.0055 - op, .001)
    s.add(uL, lL, k=.005)
    gr = tube([(-W * 1.08, my + up, mz + .010), (-W * .5, my + up * .25 - op * .3, mz - .003), (0, my - op * .4, mz - .006), (W * .5, my + up * .25 - op * .3, mz - .003), (W * 1.08, my + up, mz + .010)], [.0012, .0018 + op * .5, .0018 + op * .6, .0018 + op * .5, .0012])
    s.sub(gr, k=.003)
    s.sub(cap((0, my + .012, mz - .003), (0, my + .020, mz - .004), .003), k=.006)   # nesefure
    s.sub(cap((-.014, my - .018, -.092 + g.chinz * .5), (.014, my - .018, -.092 + g.chinz * .5), .003), k=.012)
    # rynker
    a = g.age
    for x in (-1, 1):
        j = 1 + .25 * x * g.asym
        if a > .08: s.sub(tube([(x * .016 * g.nose, -L + .004, -.098), (x * .030, my + .012, -.088), (x * .036 * w, my - .010, -.076)], [.0022, .003, .001]), k=.004 + .009 * a * j)
        if a > .35:
            s.add(ell((x * ex, -.019, -.0855), (.014, .005, .006)), k=.008)
            s.sub(tube([(x * (ex - .014), -.018, -.088), (x * ex, -.026, -.0865), (x * (ex + .015), -.021, -.075)], .0016), k=.005 * a)
            for q in (-1, 0, 1): s.sub(cap((x * (ex + .019), .000 + q * .003, -.071), (x * (ex + .032), .002 + q * .009, -.058), .0011), k=.004 * a)
        if a > .7: s.sub(tube([(x * .040 * w, my + .012, -.074), (x * .047 * w, my - .018, -.056)], .002), k=.008 * a)
        if a > .8: s.add(ell((x * .036 * w, my - .022, -.056), (.014, .013, .014)), k=.014)
    if a > .3:
        for q in range(3): s.sub(tube([(-.040, .044 + q * .013, -.074), (-.015, .047 + q * .013 + .002 * g.asym, -.0885 + q * .004), (.015, .045 + q * .013, -.0885 + q * .004), (.040, .046 + q * .013, -.074)], [.0006, .0016, .0016, .0006]), k=.005 * a)
        for x in (-1, 1): s.sub(cap((x * .0045, .012, -.099), (x * .006, .030, -.096), .0012), k=.004 * a)
    # ører
    for x in (-1, 1):
        E_ = rot(0, x * 18, x * -8)
        s.add(ell((x * .080, -.010, .014), np.array((.0075, .029, .018)) * g.ear, E_), k=.008)
        s.sub(ell((x * .0885, -.008, .010), np.array((.005, .018, .009)) * g.ear, E_), k=.006)
    # øyelokk
    for i, x in enumerate((-1, 1)):
        c = np.array((x * ex, ey, ez)); lid = g.lid if np.isscalar(g.lid) else g.lid[i]
        tilt = x * (.18 * g.sag + -.12 * g.slant)
        if g.patch == x: s.add(ell(c, er * 1.12), k=.006); continue
        th = er * (.64 - .74 * lid)
        ball = ell(c, er * 1.13)
        s.add(ball.cut(half(c + np.array((0, th, -er * .4)), (tilt, -1, .30))), k=.0025)
        s.add(ball.cut(half(c + np.array((0, -er * (.64 - .42 * g.low), -er * .4)), (tilt * .3, 1, .25))), k=.0025)
    # hudfarger
    red = mix(sk, '#a03a2c', .55); dk = mix(sk, '#4a3038', .55)
    s.paint(ell((0, -L, nz), (.020 * g.nose, .018, .020)), red, .75 * g.red, .012)
    for x in (-1, 1):
        s.paint(ell((x * .044 * w, -.030, -.066), (.022, .017, .025)), red, .6 * g.red, .014)
        s.paint(ell((x * .086, -.012, .012), (.012, .03, .02)), red, .6 * g.red, .01)
        s.paint(ell((x * ex, -.006, -.088), (.021, .016, .02)), dk, .38 + .3 * g.dead + .15 * g.gaunt, .009)
        s.paint(ell((x * ex, ey, ez), er * 1.25), mix(dk, '#8a4038', .4), .5, .002)
    s.paint(ell((0, .07, -.03), (.09, .05, .09)), mix(sk, '#d8b48a', .4), .3, .02)
    if g.stub:
        s.paint(ell((0, -.085 * H, -.045), (.075, .042, .062)), g.stubc, g.stub, .010)
        s.paint(ell((0, my + .015, -.09), (.030, .009, .02)), g.stubc, g.stub * .9, .005)
    lipc = hexc(g.lipc) if g.lipc else mix(sk, '#7a3530', .6)
    s.paint(uL.grow(.0012), sh(lipc, .82), .9, .0015); s.paint(lL.grow(.0008), lipc, .9, .0015)
    s.paint(gr.grow(.0015), '#1f0f10', .95, .0012)
    for x in (-1, 1): s.paint(ell((x * .006 * g.nose, -L - .007, nz + .008), (.0035, .0025, .005)), '#28100f', .9, .002)
    s.paint(ell((0, -.13, .02), (.09, .035, .09)), sh(sk, .6), .55, .03)
    if g.dirt: s.tone(lambda P, C: C * (1 - (g.dirt * .55 * smooth(.05, .45, noise(P, 22, 9)))[:, None]))
    if g.scar:
        for q in g.scar: s.sub(tube(q, .0016), k=.004).paint(tube(q, .0028), mix(sk, '#d9a89a', .7), .9, .002)
    out = [s]
    # øyne
    look = np.array([g.look[0], g.look[1], -1.0]); look /= np.linalg.norm(look)
    e = Layer('Head', g.white, k=0, M=M, res=.34, var=.0, lod=2.0, spec=.9, rough=.15, kind='glatt'); e.eye = True
    for i, x in enumerate((-1, 1)):
        if g.patch == x: continue
        c = np.array((x * ex, ey, ez)); e.add(ell(c, er))
        if g.pupil:
            f = c + look * er; ir = .0062 * g.es ** .5
            e.paint(ell(f, ir * 1.06), sh(g.eye, .35), 1, .0006); e.paint(ell(f, ir * .84), g.eye, 1, .0008); e.paint(ell(f + np.array((0, -.0018, 0)), ir * .5), sh(g.eye, 1.6), .6, .0015); e.paint(ell(f, .0026 * g.pupil), '#050506', 1, .0005)
        e.paint(ell(c + np.array((0, er * .95, 0)), er * .75), '#3a2f2c', .7, .004)
    if any(g.patch != x for x in (-1, 1)): out.append(e)
    # bryn
    if g.browt:
        br = Layer('Head', g.browc, k=.003, M=M, res=.55, var=.35, vf=120, lod=2.0, kind='haar')
        for x in (-1, 1):
            A = g.browa if np.isscalar(g.browa) else g.browa[(x + 1) // 2]; dy = A * .008
            br.add(tube([(x * .010, .0165 - dy, -.0985), (x * .028, .0215 + dy * .3, -.0955), (x * .048 * w, .016 + dy * .5 - .004 * g.sag, -.0765)], [.0042 * g.browt, .0044 * g.browt, .0014]))
        br.disp(lambda P: .0012 * noise(P * [1, 2.5, 1], 180, 5)); out.append(br)
    # hals
    if neckto is not None:
        n = Layer('Head', sh(sk, .92), k=.02, res=1.0, var=.08, vf=26, lod=.7, spec=.3, rough=.6, kind='hud')
        top = R @ np.array((0, -.075, .022)) * scale + t; nt = np.array(neckto, float)
        n.add(cap(top, nt, .050 * g.neck, .058 * g.neck)); n.add(ell(nt, (.085, .035, .06)), k=.04)
        f = R @ np.array((0, -.1, -.03)) * scale + t
        for x in (-1, 1): n.add(cap(top + R @ np.array((x * .045, 0, .0)), nt + [x * .014, .0, -.045], .010), k=.02)
        n.paint(ell(f, (.09, .04, .08)), sh(sk, .55), .6, .03); out.append(n)
    return out, M

def strands(f, a=.0016, seed=0, sx=(1, .16, 1), sharp=1.0):
    """hårlokker langs y"""
    return lambda P: a * noise(P * np.array(sx), f, seed, 3) * sharp

def hairlayer(M, c, k=.012, a=.004, f=95, sx=(1, .14, 1), seed=0, var=.3, lod=1.2):
    l = Layer('Head', c, k=k, M=M, res=.7, var=0, lod=lod, spec=.3, rough=.55, kind='haar'); l.disp(strands(f, a, seed, sx))
    c0 = hexc(c); l.tone(lambda P, C: C * (1 + var * 1.6 * noise(P * np.array(sx), f, seed, 3))[:, None]); return l
def skull(g=.006, low=-.03, front=.055, back=-.075, H=1):
    """hårhette rundt skallen, med hårfeste"""
    b = ell((0, .034, .010), (.077 + g, .084 + g, .097 + g)).join(ell((0, -.02, .035), (.066 + g, .06, .062 + g)), .03)
    return b.sub(Prim(lambda P: smax(P[..., 1] - (front + .35 * np.abs(P[..., 0])*-1) - np.clip(P[..., 2] + .02, -.03, 0) * .3, P[..., 2] - (.000 - .0 * P[..., 1]), .03) * .8, [-INF] * 3, [INF] * 3), .006).cut(half((0, low, 0), (0, -1, .25 * 0 + (back - low) * -6)))
def hair_short(M, c, front=.055, g=.007, **k): return hairlayer(M, c, **k).add(skull(g, -.035, front, -.06))
def hair_bun(M, c, front=.066, bun=.036, at=(0, .03, .118), **k):
    return hairlayer(M, c, sx=(1, .3, .3), **k).add(skull(.008, -.045, front, -.06)).add(ell(at, bun), k=.012)
def hair_rim(M, c, g=.010, top=.045, **k):
    """krans rundt en blank isse"""
    return hairlayer(M, c, **k).add(ell((0, .012, .018), (.082 + g, .055, .096 + g)).cut(half((0, top, 0), (0, 1, -.15)), .02).sub(box((0, 0, -.10), (.2, .2, .096))))
def hair_long(M, c, L=.22, front=.066, w=1.0, part_=0, **k):
    l = hairlayer(M, c, **{'f': 70, 'a': .007, **k}).add(skull(.010, -.05, front, -.06))
    for x in (-1, 1): l.add(tube([(x * .070, .03, -.02), (x * .088 * w, -.06, -.012), (x * .092 * w, -L * .7, .0), (x * .080 * w, -L, -.01)], [.020, .024, .026, .006]), k=.03)
    l.add(tube([(0, .0, .09), (0, -.10, .085), (0, -L, .07)], [.05, .055, .02]), k=.05); return l
def beard(M, c, L=.05, full=1.0, w=1.0, H=1.0, fork=0, tidy=0, **k):
    l = hairlayer(M, c, **{'a': .0055 - .003 * tidy, 'f': 85, **k}); my = -.071 * H
    l.add(ell((0, -.082 * H, -.050), (.066 * w * full, .038, .052 * full)).disp(lambda P: 0 * P[..., 0]))
    for x in (-1, 1): l.add(cap((x * .072 * w, -.018, -.004), (x * .060 * w * full, -.075 * H, -.028), .011, .020 * full), k=.02)
    if L > 0:
        if fork:
            for x in (-1, 1): l.add(cap((x * .016, -.10 * H, -.074), (x * .032, -.10 * H - L, -.080), .034 * full, .006), k=.02)
        else: l.add(cap((0, -.095 * H, -.066), (0, -.10 * H - L, -.076), .042 * full, .010), k=.025)
    l.sub(ell((0, my, -.105), (.024, .0085, .025)), k=.006); l.sub(ell((0, -.02, -.10), (.045, .040, .045)), k=.012); return l
def moust(M, c, w=1.0, droop=.3, th=1.0, H=1.0, curl=0, **k):
    l = hairlayer(M, c, a=.0022, f=110, sx=(.35, 1, 1), k=.006, lod=1.6, **k); y = -.0585 * H
    for x in (-1, 1): l.add(tube([(0, y, -.1035), (x * .014 * w, y - .001, -.1015), (x * .030 * w, y - .012 * droop, -.090), (x * .041 * w, y - .030 * droop + .018 * curl, -.080)], [.0052 * th, .0072 * th, .0055 * th, .0012]))
    return l
def goatee(M, c, L=.03, H=1.0, **k): return hairlayer(M, c, a=.003, **k).add(cap((0, -.098 * H, -.080), (0, -.10 * H - L, -.088), .017, .004), k=.01)

# --- hatter (i hodets rom) ---
def cloth(part, c, M=None, k=.012, **kw): return Layer(part, c, k=k, M=M, var=kw.pop('var', .13), vf=kw.pop('vf', 20), **kw)
def souwester(M, c):
    l = cloth('Head', c, M, res=.8, lod=1.3, spec=.45, rough=.45); l.hatt = 0.045
    l.add(ell((0, .052, .010), (.090, .080, .108)).cut(half((0, .030, 0), (0, -1, 0)), .006))
    brim = Prim(lambda P: np.abs(P[..., 1] - (.034 - .30 * np.maximum(P[..., 2], 0) + .06 * P[..., 2] - 2.2 * P[..., 0]**2) - .004 * np.sin(5 * ang(P))) - .0032, [-.16, -.10, -.16], [.16, .08, .24])
    l.add(brim.cut(ell((0, .02, .040), (.140, .30, .185))), k=.008)
    for x in range(4): l.sub(tube([(0, .134, .01), (np.sin(x * np.pi / 2 + .78) * .066, .105, .01 - np.cos(x * np.pi / 2 + .78) * .08), (np.sin(x * np.pi / 2 + .78) * .092, .045, .01 - np.cos(x * np.pi / 2 + .78) * .11)], .0015), k=.004)
    return l
def flatcap(M, c, lean=0):
    l = cloth('Head', c, M, res=.8, lod=1.3); l.hatt = 0.062
    l.add(ell((lean * .02, .074, .004), (.100, .034, .116), rot(-9, 0, lean * 10))); l.add(ell((0, .050, .012), (.086, .028, .104)))
    l.add(ell((0, .050, -.105), (.062, .007, .046), rot(14)), k=.010); l.disp(lambda P: .002 * noise(P, 60, 2))
    l.sub(cap((-.06, .062, -.095), (.06, .062, -.095), .002), k=.006); return l
def skipper(M, c, badge='#a08c50', soft=.0):
    l = cloth('Head', c, M, res=.7, lod=1.4); l.hatt = 0.055
    l.add(loft([(.034, .086, .100, .110), (.066, .088, .100, .110)], 2.0, .004)); l.add(ell((0, .100, .004 + soft), (.114, .030, .122), rot(-8)), k=.012)
    p = cloth('Head', '#121214', M, res=.7, k=.003, spec=.8, rough=.2); p.add(ell((0, .036, -.108), (.062, .0045, .040), rot(24)))
    p.add(tube([(-.087, .042, -.03), (-.05, .040, -.094), (0, .039, -.106), (.05, .040, -.094), (.087, .042, -.03)], .0045))
    b = cloth('Head', badge, M, res=.5, k=.003, spec=.9, rough=.3).add(ell((0, .060, -.103), (.011, .010, .005))); return [l, p, b]
def knitcap(M, c, band=None, up=.05, slump=0, pom=None, roll=True):
    l = cloth('Head', c, M, res=.62, lod=1.4); l.hatt = 0.045
    l.add(ell((0, .040, .010), (.087, .088 + up * .5, .106)).cut(half((0, .030, 0), (0, -1, .10)), .006)); 
    if slump: l.add(cap((0, .10, .03), (slump * .03, .115, .03 + slump * .09), .055, .026), k=.04)
    if roll: l.add(loft([(.022, .090, .106, .112, .0), (.030, .097, .113, .119), (.056, .096, .112, .118), (.064, .089, .105, .112)], 2.0, .008), k=.003)
    l.disp(lambda P: .0021 * np.sin(ang(P, 0, .01) * 46)); l.tone(lambda P, C: C * (.86 + .20 * np.sin(ang(P, 0, .01) * 46))[:, None])
    if band: l.paint(loft([(.018, .12, .13, .14), (.060, .12, .13, .14)]), band, 1, .002)
    if pom: q = hairlayer(M, pom, a=.006, f=110, sx=(1, 1, 1)); q.add(ell((slump * .03, .135 + up * .5, .015 + slump * .09), .024)); return [l, q]
    return [l]
def headscarf(M, c, dot=None, knot=True, back=True):
    l = cloth('Head', c, M, res=.75, lod=1.4, k=.014)
    b = ell((0, .030, .014), (.090, .098, .110)).join(ell((0, -.050, .018), (.078, .070, .082)), .04)
    l.add(b); l.sub(ell((0, -.022, -.100), (.066, .078, .085)), k=.008); l.keep(half((0, -.125, 0), (0, -1, .3)), .01)
    l.disp(lambda P: .0032 * np.sin(P[..., 1] * 95 + P[..., 2] * 70 + 2.5 * noise(P, 14, 4)))
    if knot:
        l.add(ell((0, -.128, -.050), (.017, .013, .014)), k=.008)
        for x in (-1, 1): l.add(tube([(x * .008, -.130, -.054), (x * .030, -.152, -.066), (x * .040, -.186, -.060)], [.010, .013, .004]), k=.006)
    if dot: l.kind = 'monster'; l.tone(lambda P, C: np.where((((P * 48) % 1 - .5)**2).sum(-1)[:, None] < .07, hexc(dot), C))
    return l
def turban(M, c):
    """tørkle knytt i nakken, håret bak"""
    l = cloth('Head', c, M, res=.7, lod=1.4); l.add(ell((0, .044, .012), (.088, .084, .108)).cut(half((0, .050, -.09), (0, -1, -.42)), .006))
    l.add(ell((0, .0, .115), (.018, .014, .014)), k=.01)
    for x in (-1, 1): l.add(tube([(0, .0, .118), (x * .02, -.03, .13), (x * .035, -.085, .125)], [.008, .014, .004]), k=.006)
    l.disp(lambda P: .003 * np.sin(P[..., 1] * 100 - P[..., 2] * 60 + 3 * noise(P, 12, 6))); return l
def tophat(M, c, H=.13, brim=.045, tip=0, band='#0c0c0e', bowler=False, dent=False):
    N_ = (M[0] @ rot(tip * .4, 0, tip), M[1]); l = cloth('Head', c, N_, res=.8, lod=1.2, spec=.5, rough=.4); l.hatt = 0.058
    if bowler: l.add(ell((0, .066, .008), (.084, .074, .102)).cut(half((0, .044, 0), (0, -1, 0))))
    else: l.add(loft([(.046, .080, .094, .104), (.05 + H * .5, .076, .090, .100), (.046 + H, .083, .097, .107)], 2.0, .008))
    l.add(Prim(lambda P: np.abs(P[..., 1] - .048 - 2.4 * P[..., 0]**2) - .003, [-.17, 0, -.17], [.17, .1, .2]).cut(ell((0, .05, .006), (.086 + brim, .2, .104 + brim))), k=.006)
    if dent: l.sub(cap((0, .06 + H, -.05), (0, .06 + H, .06), .026), k=.02)
    l.paint(loft([(.052, .11, .12, .13), (.078, .11, .12, .13)]), band, 1, .002); return l
def eyepatch(M, side, c='#15120f'):
    x = side; return cloth('Head', c, M, k=.003, res=.6, spec=.5, rough=.4).add(ell((x * .032, -.002, -.0885), (.021, .018, .007), rot(0, -x * 18))).add(tube([(x * .045, .010, -.082), (x * .078, .030, -.03), (x * .088, .035, .03)], .0028)).add(tube([(x * .014, .010, -.094), (-x * .02, .048, -.092), (-x * .062, .075, -.045), (-x * .078, .078, .02)], .0028))
def glasses(M, c='#8d7b4c', r=.0175, pince=False, dark=None):
    l = cloth('Head', c, M, k=.001, res=.42, spec=.9, rough=.25, lod=1.6)
    for x in (-1, 1):
        l.add(torus((x * .031, -.004, -.099), (x * .18, 0, 1), r, .0014))
        if not pince: l.add(cap((x * .049, .0, -.094), (x * .086, .004, .005), .0014))
    l.add(tube([(-.0135, -.001, -.1015), (0, .004, -.1055), (.0135, -.001, -.1015)], .0014)); out = [l]
    if dark: out.append(cloth('Head', dark, M, k=0, res=.5, spec=1, rough=.05).add(*[ell((x * .031, -.004, -.099), (r, r, .002), rot(0, x * -10)) for x in (-1, 1)]))
    return out
def pipe(M, H=1.0, side=1, c='#3b2417'):
    x = side; y = -.071 * H; l = cloth('Head', c, M, k=.004, res=.5, spec=.5, rough=.35)
    l.add(tube([(x * .014, y, -.090), (x * .026, y - .010, -.128), (x * .030, y - .014, -.146)], [.0036, .0042, .0055])); l.add(cyl((x * .030, y - .020, -.152), (x * .031, y + .020, -.156), .0115, .0135)); l.sub(cyl((x * .031, y + .008, -.155), (x * .031, y + .03, -.156), .0095)); return l

# --- hender ---
def hand(part, wrist, dir_, palm, side, skin, size=1.0, curl=.35, spread=.1, thumb=.4, point=False, age=0, glove=None, fingers=4, hold=None):
    """dir_: fra håndledd mot fingre. palm: retning handflata ser."""
    d = np.array(dir_, float); d /= np.linalg.norm(d); p = np.array(palm, float); p -= d * (p @ d); p /= np.linalg.norm(p); u = np.cross(d, p) * side   # u mot tommelen
    w = np.array(wrist, float); s = size; c = glove or skin
    l = Layer(part, c, k=.007, res=.62, var=.08, vf=40, lod=1.5, spec=.3, rough=.6, kind='hand'); at = lambda a, b, e=0: w + (d * a + u * b + p * e) * s
    R = np.stack([u, d, p], 1); l.add(ell(at(.045, 0), np.array((.040, .046, .0165)) * s, R)); l.add(cap(at(-.02, 0), at(.02, 0), .024 * s, .026 * s), k=.02)
    for i in range(fingers):
        b = .030 - i * .0195; ln = (.040, .045, .041, .032)[i % 4]; a0 = (.080, .086, .083, .074)[i % 4]
        cu = (curl if np.isscalar(curl) else curl[i % len(curl)]); cu = .02 if point and i == 0 else cu; sp = (1.5 - i) * spread
        q = [at(a0, b)]; an = cu * .9
        for j, k_ in enumerate((1.0, .72, .55)):
            v = d * np.cos(an) + p * np.sin(an) + u * sp * np.cos(an); q.append(q[-1] + v * ln * k_ * s); an += cu * 1.55
        r = (.0088, .0094, .0090, .0078)[i % 4] * s * (1.12 if glove else 1)
        l.add(tube(q, [r * 1.08, r, r * .95, r * .72]), k=.004)
        if age > .5: l.add(ell(q[1], r * 1.22), k=.004)
        if not glove: l.paint(ell(q[3] - p * r * .5, r * .9), mix(skin, '#d8b9a0', .5), .5, .002)
        l.paint(ell(q[1], r * 1.5), mix(skin, '#8a3d30', .5), .35, .006)
    v = u * np.cos(thumb) + d * .75 + p * np.sin(thumb); v /= np.linalg.norm(v); t0 = at(.018, .026, .004); t1 = t0 + v * .042 * s; v2 = d * .85 + u * .25 * np.cos(thumb) + p * np.sin(thumb); v2 /= np.linalg.norm(v2); t2 = t1 + v2 * .034 * s
    l.add(tube([t0, t1, t2], [.0155 * s, .0105 * s, .0082 * s]), k=.008); return l
def sleeve(part, c, sho, elb, wri, r=(.056, .049, .040), cuff=None, folds=1.0, flare=0, bare=None, roll=False, seed=0, **kw):
    """erme fra skulder til håndledd. bare: hudfarge når ermet er brettet opp."""
    S, E, W = [np.array(q, float) for q in (sho, elb, wri)]; l = cloth(part, c, None, k=.02, **kw); out = [l]
    if bare is None:
        l.add(cap(S, E, r[0], r[1]), cap(E, W, r[1], r[2] + flare)); n = (W - E) / np.linalg.norm(W - E); l.keep(half(W, n).join(ell(E, .2), .0) if 0 else half(W, n) if (S - W) @ n < 0 else ell((S + E) / 2, 2), .004)
        l.sub(cap(W + n * .02, W - n * .02, (r[2] + flare) * .8))
        if cuff is not None: l.paint(cap(W, W - n * .045, (r[2] + flare) * 1.8).cut(half(W - n * .045, -n)), cuff, 1, .003); l.add(cap(W - n * .006, W - n * .040, (r[2] + flare) * 1.06), k=.004)
    else:
        m = E + (W - E) * .12; n = (W - E) / np.linalg.norm(W - E); l.add(cap(S, E, r[0], r[1]), cap(E, m, r[1], r[1])); l.keep(half(m, n) if (S - m) @ n < 0 else ell(S, 2), .004); l.add(cap(m - n * .022, m - n * .008, r[1] * 1.12), k=.006)
        a = Layer(part, bare, k=.02, var=.08, vf=30, spec=.3, rough=.6, lod=1.0, kind='hand'); a.add(cap(m - n * .02, m + (W - m) * .35, .040, .043), cap(m + (W - m) * .3, W, .043, .027)); a.tone(lambda P, C: C * (1 - .25 * smooth(.1, .5, noise(P, 30, 3)))[:, None]); out.append(a)
    ax = lambda P: ((P - E) @ (E - S)) / np.linalg.norm(E - S) + ((P - E) @ (W - E)) / np.linalg.norm(W - E)
    l.disp(lambda P: folds * (.0062 * np.sin(ax(P) * 62 + 9 * noise(P, 7, seed)) * np.exp(-(np.linalg.norm(P - E, axis=-1) / .15)**2) + .003 * np.sin(ax(P) * 34 + 9 * noise(P, 6, seed + 4)) + .010 * noise(P, 15, seed + 1)))
    l.wear = E; l.tone(lambda P, C: C * (1 + .30 * np.exp(-(np.linalg.norm(P - E, axis=-1) / .06)**2))[:, None]); return out

# --- klær ---
def wet(l, y0, y1, c='#15191b', a=.6): l.tone(lambda P, C: (lambda w: C * (1 - w) + hexc(c) * w)((a * (1 - smooth(y0, y1, P[:, 1] + .05 * noise(P, 9, 8))))[:, None])); return l
def folds(l, a=.008, n=9, y0=.9, seed=0, cz=0):
    """loddrette folder som blir djupere nedover"""
    l.disp(lambda P: a * smooth(y0 + .15, y0 - .5, P[..., 1]) * np.sin(ang(P, 0, cz) * n + 2.2 * noise(P * [1, .35, 1], 6, seed)) + .010 * noise(P * [1, .6, 1], 9, seed + 1) + .005 * np.sin(P[..., 1] * 42 + 8 * noise(P, 5, seed + 4)) * smooth(-.1, .5, noise(P, 4, seed + 6)) + .003 * noise(P, 34, seed + 2)); return l
def drape(l, a=.006, seed=0): l.disp(lambda P: a * 1.3 * noise(P * [1, .8, 1], 13, seed, 3) + a * 1.1 * np.sin(P[..., 1] * 48 + 5 * noise(P, 6, seed + 3)) * smooth(-.2, .5, noise(P, 5, seed + 5))); return l
def ribs(l, n=60, a=.0016, y=None, cz=0, tone=.13):
    def w(P): return 1.0 if y is None else (smooth(y[0] - .004, y[0] + .004, P[..., 1]) * smooth(y[1] + .004, y[1] - .004, P[..., 1]))
    l.disp(lambda P: a * np.sin(ang(P, 0, cz) * n) * w(P)); l.tone(lambda P, C: C * (1 + tone * np.sin(ang(P, 0, cz) * n) * w(P))[:, None]); return l
def buttons(c, pts, r=.010, part='Torso', M=None):
    l = Layer(part, c, k=0, res=.55, var=.05, spec=.8, rough=.3, M=M, lod=1.2)
    for p in pts: l.add(ell(p, (r, r, r * .55)))
    return l
def cond(f): return Prim(f, [-INF] * 3, [INF] * 3)     # beholder der f < 0
def front(w, z=-.02):
    """stripe foran, w(y) er halv bredde"""
    return cond(lambda P: np.abs(P[..., 0]) - w(P[..., 1]) + 9 * (P[..., 2] > z))
def opening(w, z=-.02, x=0): return cond(lambda P: np.maximum(np.abs(P[..., 0] - x) - w(P[..., 1]), P[..., 2] - z))   # trekkes fra
def shawl(c, S, y=1.05, k=1.0, back=.25, fringe=None, seed=0, **kw):
    """trekantet sjal: høyt ved armene, spiss foran og bak"""
    l = cloth('Torso', c, k=.012, var=.2, **kw); l.add(loft(S).cut(cond(lambda P: y + k * np.abs(P[..., 0]) - back * smooth(-.05, .12, P[..., 2]) - P[..., 1]), .006))
    l.disp(lambda P: .009 * np.sin((P[..., 1] + k * .8 * np.abs(P[..., 0])) * 70 + 4 * noise(P, 7, seed)) + .007 * noise(P, 13, seed + 1))
    if fringe: l.tone(lambda P, C: np.where((P[:, 1] < y + k * np.abs(P[:, 0]) - back * smooth(-.05, .12, P[:, 2]) + .035)[:, None], hexc(fringe), C))
    return l
def belt(c, S, y, h=.022, buckle=None, **kw):
    """S: (rx, foran, bak)"""
    l = cloth('Torso', c, k=.004, res=.8, spec=.45, rough=.5, **kw).add(loft([(y - h, *S), (y + h, *S)], r=.004)); out = [l]
    if buckle: b = cloth('Torso', buckle, k=0, res=.6, spec=.9, rough=.3); b.add(box((0, y, -S[1] - .002), (.026, h * 1.25, .006))); b.sub(box((0, y, -S[1] - .008), (.017, h * .75, .02))); out.append(b)
    return out
def placket(l, zf, y0, y1, x=.0):
    """knappestolpe som en skarp kant ned foran"""
    ys = np.linspace(y0, y1, 9); return seam(l, [(x, y, zf(x, y)) for y in ys], .003, .010, .45)
def surf(L, x, y, eps=.0):
    """z på forsida av et loft/lag ved x,y"""
    z = np.linspace(-.45, .1, 551); P = np.stack([np.full_like(z, x), np.full_like(z, y), z], -1); d = np.min([p.f(P) for o, p, k in L.ops if o == '+'], 0) if isinstance(L, Layer) else L.f(P)
    i = np.argmax(d < 0); return (z[i] if d[i] < 0 else -.1) - eps
def seam(l, pts, r=.0022, k=.006, dark=.5): q = tube(pts, r); l.sub(q, k=k); l.paint(tube(pts, r * 2.2), sh(l.c, dark), .8, .003); return l
def patch(l, p, c, st='#20201e'): l.paint(p, c, 1, .002); return l
def collar(part, c, y, r, h=.05, open_=.5, cz=-.01, fold=True, **kw):
    """krage som står opp, åpen foran"""
    l = cloth(part, c, k=.008, res=.8, **kw); S = loft([(y - .02, r * 1.12, r * 1.05, r * 1.1, cz), (y + h * .5, r, r * 1.05, r, cz - .004), (y + h, r * 1.10, r * 1.22, r * 1.05, cz - .008)], 2.0, .002).shell(.0045)
    l.add(S.sub(Prim(lambda P: np.abs(P[..., 0]) - open_ * (P[..., 1] - y + .012) + 9 * (P[..., 2] > cz), [-INF] * 3, [INF] * 3)) if open_ else S)
    if fold: l.add(loft([(y + h * .05, r * 1.42, r * 1.40, r * 1.34, cz), (y + h * .6, r * 1.26, r * 1.30, r * 1.20, cz), (y + h * 1.02, r * 1.10, r * 1.2, r * 1.06, cz - .006)], 2.0, .002).shell(.0045).sub(Prim(lambda P: np.abs(P[..., 0]) - open_ * 1.2 * (y + h * 1.2 - P[..., 1]) + 9 * (P[..., 2] > cz), [-INF] * 3, [INF] * 3)))
    return l
def scarf(c, y, r, cz=-.01, th=.020, tail=None, stripe=None, z0=-.16, part='Torso'):
    l = cloth(part, c, k=.012, res=.8, var=.2, vf=40)
    for i, q in enumerate((0, .026)): l.add(Prim(lambda P, q=q, i=i: np.sqrt((np.sqrt((P[..., 0] / r)**2 + ((P[..., 2] - cz) / (r * 1.05))**2) - 1)**2 * r * r + (P[..., 1] - y - q - .012 * np.sin(ang(P, 0, cz) + i * 2))**2) - th, [-r - th, y - .04, cz - r * 1.1 - th], [r + th, y + .08, cz + r * 1.1 + th]))
    if tail:
        x, L = tail; l.add(tube([(x * .5, y - .01, cz - r * 1.05), (x, y - .10, z0 - .012), (x * 1.15, y - L, z0 - .02)], [.020, .024, .026]).disp(lambda P: 0 * P[..., 0]))
    l.disp(lambda P: .0024 * np.sin(P[..., 0] * 260 + P[..., 1] * 90) + .003 * noise(P, 30, 2))
    if stripe: l.kind = 'monster'; l.tone(lambda P, C: np.where((np.sin(P[:, 1] * 150 + P[:, 0] * 30) > .55)[:, None], hexc(stripe), C))
    return l
def boots(c, hip, x=.095, r=.066, H=.36, part='Torso', legc=None, knee=0, spec=.4, wide=1.0, legs=True, feet=None):
    """bukser og støvler; feet = [(x,z,vri)]"""
    out = []; ft = feet or [(-x, 0, 8), (x, 0, -8)]
    for i, (fx, fz, tw) in enumerate(ft):
        pt = part if isinstance(part, str) else part[i]; s = -1 if fx < 0 else 1; hx = s * x * .85; kn = np.array(((fx + hx) / 2, hip * .55, fz * .5 - .02 - knee))
        if legs: t = cloth(pt, legc or '#33312e', k=.02, res=1.1, lod=.8); t.add(cap((hx, hip, 0), kn, r * 1.32, r * 1.05), cap(kn, (fx, H - .06, fz), r * 1.05, r * .95)); drape(t, .006, i); wet(t, .3, .75); out.append(t)
        b = cloth(pt, c, k=.02, res=1.0, spec=spec, rough=.45, lod=.8); R = rot(0, tw, 0); q = lambda a, y, z: np.array((fx, 0, fz)) + R @ np.array((a, y, z))
        b.add(cap(q(0, H - .02, 0), q(0, .10, .0), r * 1.10 * wide, r * .82)); b.keep(half((0, H, 0), (0, 1, 0)), .004); b.sub(cap(q(0, H + .02, 0), q(0, H - .02, 0), r * .92 * wide)) if 0 else None
        u = r / .066; b.add(cap(q(0, .055 * u, .015), q(0, .042 * u, -.125 * u), .052 * u, .043 * u)); b.keep(half((0, 0, 0), (0, -1, 0)), .004); b.add(box(q(0, .012, -.045 * u), (.044 * u, .012, .108 * u), .01, R), k=.008)
        b.disp(lambda P, i=i: .005 * np.sin(P[..., 1] * 60 + 4 * noise(P, 8, i)) * smooth(.05, .15, P[..., 1])); b.tone(lambda P, C: C * (1 + .5 * smooth(.2, .6, noise(P, 18, 4)))[:, None]); wet(b, 0, .12); out.append(b)
    return out
