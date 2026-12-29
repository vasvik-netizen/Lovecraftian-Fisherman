from kit_creatures import *
def rnd(a, b): return random.uniform(a, b)
# =================================================================== FISH
# 1 unit long, swimming towards -Z, light grey so a tint multiplies; Tail pivot at the peduncle
BK, MD, BL = '#6f7274', '#a9acac', '#e2e1da'
def fishcol(h0=0, h=.12, pat=None, back=BK, mid=MD, belly=BL):
    def f(p):
        u = (p[1]-h0)/h; c = mix(belly, mid, smooth(-.75, .0, u)); c = mix(c, back, smooth(.15, .8, u))
        return pat(p, u, c) if pat else c
    return f
def eyes(P, x, y, z, r, iris='#c9c3a4', flat=.45):
    for s in (-1, 1):
        P.blob((s*x, y, z), (r*flat, r, r), iris, seg=6, rings=3, ao=False, jit=0)
        a = V((s*(x+r*flat*1.06), y, z)); P.card([a+V((0, sin(2*pi*i/5)*r*.55, s*cos(2*pi*i/5)*r*.55)) for i in range(5)], '#0b0c0e', jit=0)
def bodyloft(b, rows, f, n=8, pw=1.0, **k):
    """rows: z, halfwidth, top, bottom, cy"""
    b.loft([ringz(z, x, t, d, cy=c, n=n, pw=pw) for z, x, t, d, c in rows], f, **k)
def spots(b, pts, axis, c, r, k=5):
    """small decal polygons projected on to the body along an axis ('side' = both flanks, 'top')"""
    t = BVHTree.FromPolygons(b.v, b.f)
    for u, z in pts:
        for o, d in ([(V((s*1, u, z)), V((-s, 0, 0))) for s in (-1, 1)] if axis == 'side' else [(V((u, 1, z)), V((0, -1, 0)))]):
            h, nr, _, _ = t.ray_cast(o, d)
            if h is None: continue
            if nr.dot(d) > 0: nr = -nr
            a = nr.cross(V((0, 0, 1))).normalized(); q = nr.cross(a); R = r*rnd(.7, 1.25); ph = rnd(0, 6)
            pg = [h+nr*.0025+a*cos(ph+2*pi*i/k)*R*.8+q*sin(ph+2*pi*i/k)*R*1.2 for i in range(k)]
            if (pg[1]-pg[0]).cross(pg[2]-pg[0]).dot(nr) < 0: pg.reverse()
            b.card(pg, c, jit=.1)
def tailfin(t, z, L, up, dn, fork, f, th=.008, cy=0, stem=.02):
    F = ['#8b8e8f', '#8b8e8f']+['#b5b6b3']*3
    t.fin([(0, cy+stem, z), (0, cy-stem, z), (0, cy-dn, z+L), (0, cy, z+L*(1-fork)), (0, cy+up, z+L)], th, F)
def ray(P, pts, th=.006): P.fin(pts, th, ['#83878a', '#83878a']+['#b0b2b0']*(len(pts)-2))
def fish(name, b, t, **k): build(name, [b, t], ao=.10, lo=.45, var=.16, vs=26, **k)
def two(name, tz, y=0): b = Part(name.title().replace('_', '')); return b, Part('Tail', (0, y, tz), b.name)

def torsk():
    b, t = two('fish_torsk', .22)
    def pat(p, u, c):
        if abs(u-.12-.6*max(0, .1-abs(p[2]+.12))*8) < .11: return mix(c, '#f0eee6', .75)      # pale lateral line
        return mix(c, '#5b5248', .75) if nz(p, 14) > .10 and u > -.2 else c
    f = fishcol(0, .115, pat)
    bodyloft(b, [(-.50, .020, .018, .018, -.012), (-.47, .042, .045, .035, -.008), (-.39, .066, .078, .066, 0), (-.27, .082, .108, .098, 0), (-.12, .078, .108, .110, 0), (.04, .056, .080, .080, 0), (.17, .032, .048, .046, 0), (.24, .021, .030, .030, 0)], f, n=10)
    bodyloft(t, [(.22, .022, .031, .031, 0), (.32, .013, .022, .022, 0), (.38, .006, .026, .026, 0)], f, n=8); tailfin(t, .36, .14, .095, .095, .12, f)
    spots(b, [(.045, -.31), (.012, -.25), (.06, -.20), (.025, -.15), (.05, -.08), (.012, -.03), (.03, .06), (.012, .13)], 'side', '#6a5f54', .013, 4)
    for z, l, h in ((-.24, .15, .085), (-.05, .15, .065), (.10, .12, .05)): y = .105-.35*max(0, z+.1)*.85; ray(b, [(0, y-.012, z), (0, y-.03, z+l), (0, y+h*.35, z+l), (0, y+h, z+l*.45)])
    for z, l, h in ((-.02, .14, .06), (.11, .11, .045)): y = -.10+.30*max(0, z); ray(b, [(0, y, z), (0, y+.035, z+l), (0, y-h*.2, z+l), (0, y-h, z+l*.5)])
    for s in (-1, 1): ray(b, [(s*.075, .01, -.26), (s*.075, -.035, -.25), (s*.12, -.05, -.13), (s*.125, .0, -.11)]); ray(b, [(s*.03, -.09, -.30), (s*.045, -.09, -.27), (s*.06, -.155, -.20)])
    b.tube([(0, -.050, -.455), (0, -.078, -.462), (0, -.10, -.44)], [.007, .005, 0], '#cfcdc4', n=3, tip=True)   # chin barbel
    for s in (-1, 1): b.tube([(0, -.018, -.505), (s*.040, -.028, -.455), (s*.060, -.045, -.40)], [.006, .008, .003], '#6d625c', n=4)
    eyes(b, .056, .030, -.405, .021); fish('fish_torsk', b, t)
def sild():
    b, t = two('fish_sild', .27)
    f = fishcol(0, .085, lambda p, u, c: mix(c, '#ffffff', .5) if -.35 < u < .25 and nz(p, 45) > .05 else c, back='#5c6468')
    bodyloft(b, [(-.50, .012, .014, .014, .008), (-.44, .030, .038, .038, 0), (-.34, .042, .062, .066, 0), (-.18, .048, .078, .090, 0), (.0, .044, .070, .084, 0), (.16, .028, .046, .050, 0), (.28, .013, .022, .022, 0)], f, n=10)
    bodyloft(t, [(.27, .014, .023, .023, 0), (.35, .007, .020, .020, 0)], f, n=8); tailfin(t, .335, .165, .115, .115, .72, f)
    ray(b, [(0, .068, -.06), (0, .058, .07), (0, .078, .09), (0, .130, -.0)]); ray(b, [(0, -.055, .12), (0, -.030, .25), (0, -.045, .25), (0, -.085, .15)])
    for s in (-1, 1): ray(b, [(s*.036, -.045, -.31), (s*.03, -.058, -.30), (s*.055, -.085, -.18)]); ray(b, [(s*.012, -.08, .0), (s*.024, -.08, .02), (s*.03, -.11, .07)]); b.tube([(s*.037, .045, -.33), (s*.046, .0, -.305), (s*.036, -.05, -.33)], [.004, .006, .004], '#7b8082', n=3)
    eyes(b, .030, .012, -.425, .020); fish('fish_sild', b, t)
def flyndre():
    b, t = two('fish_flyndre', .31); O = '#8a7f6e'
    def f(p):
        if p[1] < -.004: return col('#dedbd2')
        c = mix('#97958c', '#7a7870', .5+nz(p, 14)); m = nz(p, 17, 3)
        return mix(c, '#d8b98a', .7) if m > .5 else (mix(c, '#55524c', .6) if m < -.12 else c)
    Z = [(-.50, .02, .012), (-.45, .07, .026), (-.36, .145, .038), (-.22, .20, .046), (-.05, .215, .046), (.10, .165, .038), (.22, .085, .028), (.32, .040, .020)]
    bodyloft(b, [(z, x, h, .016, 0) for z, x, h in Z], f, n=12)
    bodyloft(t, [(.31, .040, .020, .014, 0), (.38, .042, .012, .010, 0)], f, n=8); t.fin([(-.040, 0, .37), (.040, 0, .37), (.085, 0, .485), (0, 0, .50), (-.085, 0, .485)], .008, ['#8a877f', '#8a877f', '#aaa79c', '#aaa79c', '#aaa79c'])
    spots(b, [(.09, -.30), (-.11, -.27), (.13, -.13), (-.03, -.16), (-.15, -.08), (.05, .0), (-.08, .06), (.11, .06), (.0, .15), (.02, -.27)], 'top', '#d08a4c', .014, 5)
    for s in (-1, 1):   # continuous frilled fin around the edge
        E = [(-.42, .095), (-.30, .175), (-.14, .212), (.02, .195), (.14, .140), (.27, .055)]; W = [.02, .055, .075, .075, .06, .012]
        for (a, b_), w0, w1 in zip(zip(E, E[1:]), W, W[1:]): b.add([(s*(a[1]-.02), .004, a[0]), (s*(b_[1]-.02), .004, b_[0]), (s*(b_[1]+w1), -.004, b_[0]+.03), (s*(a[1]+w0), -.004, a[0]+.03), (s*(a[1]-.02), -.008, a[0]), (s*(b_[1]-.02), -.008, b_[0])], [(0, 1, 2, 3), (4, 5, 2, 3), (0, 1, 5, 4), (0, 3, 4), (1, 2, 5)], ['#7d7a72', '#7d7a72', '#b5b0a2', '#b5b0a2', '#cfcac0', '#cfcac0'])
    for x, z in ((.035, -.415), (-.030, -.385)):   # both eyes on the upper side
        b.blob((x, .034, z), (.022, .020, .022), O, seg=6, rings=3); b.card([(x+.011*cos(-2*pi*i/5), .0555, z+.013*sin(-2*pi*i/5)) for i in range(5)][::-1], '#0b0c0e', jit=0)
    b.tube([(.055, .010, -.462), (.0, .012, -.507), (-.030, .006, -.488)], [.004, .009, .004], '#5d5750', n=4); ray(b, [(.10, .035, -.24), (.10, .035, -.19), (.17, .075, -.13), (.18, .07, -.17)])
    fish('fish_flyndre', b, t)
def aal():
    b, t = two('fish_aal', .12); w = lambda z: .035*sin((z+.5)*7.2)*smooth(-.45, .1, z)
    f = fishcol(0, .040, lambda p, u, c: sh(c, 1+.3*nz(p, 30)), back='#5f625e', mid='#8f918a', belly='#dcd8c4')
    R = lambda z, x, t_, d: ringz(z, x, t_, d, cx=w(z), n=8)
    b.loft([R(-.50, .010, .008, .008), R(-.465, .022, .018, .018), R(-.40, .031, .032, .034), R(-.30, .035, .038, .042), R(-.16, .036, .040, .044), R(-.02, .034, .040, .042), R(.13, .030, .036, .038)], f)
    t.loft([R(.12, .030, .036, .038), R(.24, .022, .030, .032), R(.36, .013, .022, .022), R(.46, .006, .012, .012)], f)
    def rib(P, zs, s, hs):
        for (z0, h0), (z1, h1) in zip(zip(zs, hs), zip(zs[1:], hs[1:])): b0, b1 = (.030 if z0 < .2 else .018 if z0 < .45 else .004 for z0 in (z0, z1)); P.add([(w(z0)-.005, s*b0, z0), (w(z1)-.005, s*b1, z1), (w(z1), s*(b1+h1), z1), (w(z0), s*(b0+h0), z0), (w(z0)+.005, s*b0, z0), (w(z1)+.005, s*b1, z1)], [(0, 1, 2, 3), (4, 5, 2, 3), (0, 1, 5, 4), (0, 3, 4), (1, 2, 5)], ['#74766f', '#74766f', '#a3a398', '#a3a398', '#74766f', '#74766f'])
    rib(b, [-.20, -.04, .12], 1, [.012, .034, .036]); rib(b, [0, .12], -1, [.012, .030]); rib(t, [.12, .28, .42, .50], 1, [.036, .034, .028, .005]); rib(t, [.12, .28, .42, .50], -1, [.030, .034, .028, .005])
    for s in (-1, 1): ray(b, [(s*.030, .008, -.335), (s*.030, -.016, -.33), (s*.062, -.018, -.27), (s*.060, .010, -.265)]); b.tube([(0, -.004, -.504), (s*.022, -.006, -.46), (s*.028, -.010, -.42)], [.003, .005, .002], '#55544e', n=3)
    eyes(b, .021, .012, -.452, .011); fish('fish_aal', b, t)
def rokke():
    b, t = two('fish_rokke', .10)
    def f(p):
        if p[1] < -.004: return col('#e4e0d8')
        c = mix('#94938c', '#75746f', .5+nz(p, 10)); m = nz(p, 13, 6); e = abs(((abs(p[0])-.17)**2+(p[2]+.10)**2)**.5)
        if e < .035: return col('#4c4b49')
        return mix(c, '#cfc6ae', .6) if m > .10 else c
    # disc as a grid of spanwise profiles
    Z = [(-.50, .02, .010), (-.42, .10, .030), (-.32, .22, .044), (-.20, .37, .050), (-.10, .44, .050), (.0, .34, .044), (.08, .17, .032), (.13, .05, .024)]; rows = []
    for z, x, h in Z:
        up = [V((x*u, h*(1-abs(u))**1.1+.003+.018*abs(u)**2, z+(.03*abs(u)))) for u in (-1, -.62, -.28, 0, .28, .62, 1)]; dn = [V((x*u, -.014*(1-abs(u)), z+.03*abs(u))) for u in (.6, 0, -.6)]; rows.append(up+dn)
    b.loft(rows, f)
    spots(b, [(-.17, -.12), (.17, -.12)], 'top', '#4c4b49', .036, 6); spots(b, [(.27, -.16), (-.26, -.18), (.10, -.24), (-.12, -.27), (.09, -.02), (-.08, .0), (.24, -.05), (-.25, -.07)], 'top', '#d6cdb4', .015, 4)
    for s in (-1, 1): b.fin([(s*.03, .006, .07), (s*.10, .006, .07), (s*.125, 0, .17), (s*.055, 0, .185)], .012, ['#85847e', '#85847e', '#aaa79c', '#aaa79c']); b.blob((s*.038, .044, -.335), (.018, .018, .024), '#6c6a64', seg=6, rings=3); b.card([V((s*.052, .052, -.335))+V((s*.003*0, .009*sin(2*pi*i/5), s*.012*cos(2*pi*i/5))) for i in range(5)], '#0b0c0e', both=True, jit=0)
    for i in range(4): b.spike((0, .044-.004*i, -.14+.055*i), (0, .070-.004*i, -.115+.055*i), .008, '#c9c5b6')
    t.tube([(0, .008, .09), (0, .008, .22), (0, .008, .36), (0, .008, .50)], [(.026, .018), (.015, .011), (.009, .007), 0], f, n=6, tip=True)
    for i in range(5): z = .14+.055*i; t.spike((0, .016, z), (0, .040, z+.025), .007, '#c9c5b6')
    for z in (.37, .43): t.fin([(0, .010, z), (0, .008, z+.045), (0, .040, z+.05)], .005, '#8f8e88')
    fish('fish_rokke', b, t)
def hai():
    b, t = two('fish_hai', .22)
    f = fishcol(0, .085, lambda p, u, c: mix(c, '#d5d5cd', .8) if nz(p, 16, 2) > .22 and u > 0 else (c if u < -.25 else mix(c, '#7d8184', .5)), back='#666b70')
    bodyloft(b, [(-.50, .010, .008, .008, .012), (-.455, .036, .026, .020, .008), (-.38, .056, .050, .042, 0), (-.26, .068, .072, .066, 0), (-.10, .066, .076, .070, 0), (.06, .046, .056, .050, 0), (.18, .026, .032, .030, 0), (.23, .021, .024, .023, 0)], f, n=10)
    bodyloft(t, [(.22, .021, .025, .024, 0), (.32, .013, .017, .016, .004), (.38, .007, .014, .012, .010)], f, n=8)
    t.fin([(0, .022, .34), (0, -.008, .33), (0, -.085, .40), (0, -.020, .405), (0, .06, .455), (0, .125, .50), (0, .15, .485)], .010, ['#75797c', '#75797c']+['#93979a']*5)
    ray(b, [(0, .068, -.13), (0, .060, .0), (0, .072, .025), (0, .155, -.005), (0, .160, -.03)], .010); ray(b, [(0, .042, .11), (0, .028, .18), (0, .036, .20), (0, .080, .175)], .007)
    b.spike((0, .06, -.14), (0, .125, -.085), .007, '#ddd8c6')
    for s in (-1, 1):
        b.fin([(s*.050, -.030, -.27), (s*.050, -.035, -.16), (s*.12, -.065, -.10), (s*.185, -.085, -.075), (s*.165, -.075, -.125)], .012, ['#7f8386', '#7f8386', '#a5a8a8', '#c9cac6', '#93979a']); ray(b, [(s*.02, -.045, .07), (s*.03, -.040, .13), (s*.065, -.065, .17)])
        for i in range(4): z = -.325+.022*i; x = curve([(-.38, .056), (-.26, .069)], z)[0]; b.tube([(s*x*.96, .022, z), (s*x*1.01, -.004, z+.004), (s*x*.88, -.030, z)], [.001, .004, .001], '#33363a', n=3, cap0=False, cap1=False, ao=False)
        b.tube([(0, -.022, -.445), (s*.028, -.027, -.415), (s*.042, -.024, -.375)], [.004, .006, .002], '#3a2f30', n=3, ao=False)
    eyes(b, .044, .014, -.425, .012, '#a8c0a0'); fish('fish_hai', b, t)
def krabbe():
    """1 unit across the legs; 'Tail' = the claw pair, so it can still be wiggled"""
    b, t = two('fish_krabbe', -.14, .10)
    def f(p): return mix(mix('#8f8c88', '#bdb9b0', smooth(.02, .16, p[1])+.6*nz(p, 14)), '#6a6663', max(0, nz(p, 22, 4))*1.6) if p[1] > .055 else col('#d9d4c8')
    b.loft([ringy(.030, .11, .08, .09, n=12), ringy(.065, .20, .135, .125, n=12), ringy(.095, .215, .150, .130, n=12, fold=.035, folds=6), ringy(.135, .165, .115, .10, n=12), ringy(.155, .08, .06, .05, n=12)], f)
    for x, z in ((-.09, .02), (.07, .05), (.10, -.05), (-.05, -.06), (0, .02)): b.spike((x, .135, z), (x, .175, z), .02, '#cfcabf')
    for s in (-1, 1):
        for i in range(4):
            z = -.075+.058*i; a = .55-.42*i; o = V((s*.17, .07, z)); d = V((s*cos(a), 0, -sin(a))); L = (.27, .32, .31, .25)[i]
            b.tube([o, o+d*L*.48+V((0, .085, 0)), o+d*L*.80+V((0, -.01, 0)), o+d*L*1.05+V((0, -.07, 0))], [.019, .018, .012, 0], ['#8f8c88', '#b3afa7', '#8f8c88', '#4b4745'], n=4, tip=True)
        b.tube([(s*.045, .10, -.135), (s*.050, .135, -.16)], [.009, .008], '#a5a29b', n=4); b.blob((s*.050, .142, -.163), .013, '#0d0d0f', seg=5, rings=2, ao=False)
        k = 1.25 if s > 0 else .95
        t.tube([(s*.15, .075, -.09), (s*.27, .09, -.15), (s*.25, .085, -.24)], [.022, .028, .024], '#9a9791', n=5)
        o = V((s*.24, .085, -.25)); t.blob(o+V((-s*.01, 0, -.045*k)), (.040*k, .034*k, .062*k), f if 0 else '#aba79f', seg=6, rings=4)
        t.spike(o+V((s*.018*k, 0, -.08*k)), o+V((-s*.035*k, 0, -.175*k)), .021*k, '#8a8681', bend=(s*.022, 0, 0), c2='#3b3735', n=4); t.spike(o+V((-s*.030*k, 0, -.075*k)), o+V((-s*.055*k, 0, -.155*k)), .015*k, '#8a8681', bend=(-s*.012, 0, 0), c2='#3b3735', n=4)
    build('fish_krabbe', [b, t], ao=.12, lo=.4, var=.12, vs=20)
def blekksprut():
    """squid: mantle leads (-Z); 'Tail' = the arms"""
    b, t = two('fish_blekksprut', .10)
    def f(p): return mix(mix('#d6cfc8', '#a39a97', smooth(-.04, .06, p[1])), '#6e5f60', .7 if nz(p, 15) > .08 else 0)
    bodyloft(b, [(-.50, .006, .006, .006, 0), (-.42, .034, .032, .032, 0), (-.28, .060, .058, .058, 0), (-.12, .070, .066, .066, 0), (.0, .066, .062, .062, 0), (.02, .050, .048, .048, 0), (.05, .046, .042, .042, 0), (.09, .050, .042, .042, 0), (.13, .032, .030, .030, 0)], f, n=8)
    for s in (-1, 1): b.fin([(0, .012, -.49), (0, .012, -.24), (s*.10, .006, -.25), (s*.185, .0, -.34), (s*.09, .006, -.44)], .012, ['#a39a97', '#a39a97', '#cbc3bd', '#cbc3bd', '#cbc3bd'])
    spots(b, [(.02, -.34), (.035, -.24), (-.005, -.20), (.03, -.12), (.005, -.07), (.035, -.02)], 'side', '#7d5f60', .012, 4)
    eyes(b, .046, .004, .075, .024, '#d9d2a8')
    for i in range(8):
        a = 2*pi*(i+.5)/8; o = V((sin(a)*.022, cos(a)*.022, .10)); L = rnd(.24, .31); w = rnd(-.02, .02)
        t.tube([o, o+V((sin(a)*.03, cos(a)*.03, L*.45)), o+V((sin(a)*.018+w, cos(a)*.018-.01, L))], [.013, .010, 0], ['#a39a97', '#c5bbb5', '#7a6c6c'], n=4, tip=True, cap0=False)
    for s in (-1, 1): t.tube([(s*.02, -.005, .10), (s*.045, -.01, .30), (s*.035, -.005, .43), (s*.045, 0, .50)], [.007, .005, (.014, .006), 0], ['#a39a97', '#c5bbb5', '#e0d8d0', '#8a7c7a'], n=4, tip=True, cap0=False)
    fish('fish_blekksprut', b, t)
def dyphav():
    b, t = two('fish_dyphav', .22)
    f = fishcol(0, .20, lambda p, u, c: sh(mix(c, '#4b494c', .45), 1+.6*nz(p, 18)), back='#4a4b50', mid='#77777a', belly='#8f8a86')
    n = 10; Z = [(-.40, .10, .10, -.01, .07), (-.33, .155, .13, .0, .075), (-.22, .185, .155, .08, .06), (-.08, .17, .16, .17, .03), (.06, .11, .11, .125, .02), (.17, .05, .055, .06, .01), (.23, .032, .036, .036, .01)]
    RR = [ringz(z, x, t_, d, cy=c, n=n) for z, x, t_, d, c in Z]; cs = [[f(p) if not (i < 3 and abs(m-5) <= 1) else col('#2a1d20') for m, p in enumerate(R)] for i, R in enumerate(RR)]
    b.loft(RR, cs)
    b.loft([ringz(z, x, .015, d, cy=c, n=8) for z, x, d, c in ((-.47, .07, .035, -.085), (-.40, .135, .075, -.095), (-.26, .165, .10, -.085), (-.10, .145, .11, -.06), (.02, .08, .07, -.04))], lambda p: col('#2a1d20') if p[1] > -.085 and abs(p[0]) < .05 else f(p))
    for i in range(9):
        a = (i-4)/4*1.25; x, z = sin(a)*.135, -.25-cos(a)*.15; b.spike((x, .065, z), (x*.96, -.015-rnd(0, .04), z-.005), .010, '#c7c2ac', c2='#efead6'); 
        x, z = sin(a+.1)*.135, -.27-cos(a+.1)*.185; b.spike((x, -.095, z), (x*1.02, .0+rnd(0, .055), z-.02), .011, '#c7c2ac', bend=(0, 0, -.012), c2='#efead6')
    b.tube([(0, .20, -.20), (0, .33, -.27), (0, .36, -.40), (0, .27, -.49)], [.013, .009, .006, .006], ['#4a4b50', '#77777a', '#8f8a86', '#a9a59c'], n=4); b.blob((0, .245, -.50), (.026, .034, .026), '#a8f0dc', mat=1, seg=6, rings=4, jit=0)
    for s in (-1, 1): b.spike((0, .23, -.50), (s*.03, .165, -.49), .005, '#a9a59c'); ray(b, [(s*.13, -.02, -.02), (s*.12, -.06, -.01), (s*.20, -.09, .09), (s*.21, -.02, .10)])
    for s in (-1, 1): b.blob((s*.125, .125, -.29), (.012, .017, .017), '#d8ead0', mat=1, seg=5, rings=2, jit=0)
    ray(b, [(0, .13, .06), (0, .06, .18), (0, .10, .22), (0, .20, .15)]); ray(b, [(0, -.09, .07), (0, -.04, .18), (0, -.08, .22), (0, -.15, .16)])
    bodyloft(t, [(.22, .032, .037, .037, .01), (.33, .014, .024, .024, .01)], f, n=8); t.fin([(0, .032, .32), (0, -.012, .32), (0, -.11, .47), (0, -.04, .45), (0, .01, .50), (0, .06, .45), (0, .13, .48)], .008, ['#5a5b60', '#5a5b60']+['#8d8b8a']*5)
    fish('fish_dyphav', b, t)
def aberrant():
    b, t = two('fish_aberrant', .22); FL = '#a98f8a'
    def pat(p, u, c):
        c = mix(c, '#b59a92', .45)
        return mix(c, '#6b4a4c', .8) if nz(p, 20) > .24 else c
    f = fishcol(0, .13, pat, back='#6b6668')
    b.loft([ringz(z, x, a, d, cx=cx, cy=c, n=10) for z, x, a, d, c, cx in ((-.34, .070, .085, .075, .0, 0), (-.25, .092, .125, .115, .0, .008), (-.12, .088, .115, .135, 0, .018), (.0, .075, .125, .095, 0, .012), (.12, .042, .060, .062, 0, .0), (.23, .024, .033, .033, 0, 0))], lambda p: '#3a1c20' if p[2] < -.335 else f(p))
    # upper head, and a lower jaw split in two halves that open sideways
    b.loft([ringz(z, x, a, d, cy=c, n=10) for z, x, a, d, c in ((-.50, .026, .020, .012, .050), (-.45, .052, .046, .016, .042), (-.38, .068, .070, .024, .028), (-.31, .076, .085, .05, .010))], lambda p: '#5a2a2e' if p[1] < .034-(p[2]+.5)*.12 else f(p))
    for s in (-1, 1):
        m = [(s*.045, -.035, -.30), (s*.085, -.070, -.37), (s*.100, -.085, -.44), (s*.075, -.080, -.505)]
        b.tube(m, [(.034, .036), (.024, .030), (.019, .024), (.010, .012)], [f((0, -.05, 0)), '#b59a92', '#c4aaa0', '#8d6e6a'], n=6)
        b.tube([V(q)+V((-s*.022, .012, 0)) for q in m], [.018, .013, .011, .006], '#7a3338', n=4)
        for i in range(4): p = V(m[1]).lerp(V(m[3]), i/3.6) if i else V(m[1]).lerp(V(m[0]), .3); b.box(p+V((-s*.012, .040-.003*i, 0)), (.015, .026, .0165), '#e6dfc6' if i != 3 else '#b8a777', taper=.85, jit=.06)
    for i in range(8):   # human upper teeth
        a = (i-3.5)/3.5*1.25; b.box((sin(a)*.047, .018, -.415-cos(a)*.068), (.0165, .030, .011), '#e6dfc6' if i != 5 else '#a8946a', rot=Matrix.Rotation(-a, 3, 'Y'), taper=1.12, jit=.06)
    # too many eyes, forward-facing human ones among them
    def eye(p, nr, r):
        p, nr = V(p), V(nr).normalized(); q = nr.to_track_quat('Y', 'Z').to_matrix(); b.blob(p, (r, r*.6, r), '#e3ddd2', seg=6, rings=3, rot=q, ao=False, jit=0)
        for k, h, c in ((.62, .57, '#7d6a3c'), (.32, .63, '#08080a')): b.card([p+q @ V((cos(2*pi*i/5)*r*k, r*h, -sin(2*pi*i/5)*r*k)) for i in range(5)], c, jit=0)
    for p, nr, r in (((.052, .070, -.405), (1, .35, -.5), .026), ((-.052, .070, -.405), (-1, .35, -.5), .026), ((.078, .062, -.33), (1, .4, -.2), .017), ((.066, .104, -.30), (1, .9, -.2), .014), ((-.070, .096, -.32), (-1, .7, -.3), .020), ((.104, -.02, -.17), (1, -.1, 0), .022)): eye(p, nr, r)
    # a fin that is nearly a hand
    for i in range(4): b.tube([(.075, -.055, -.16+.014*i), (.125+.01*i, -.085, -.12+.030*i), (.150+.006*i, -.128+.006*i, -.10+.045*i)], [.010, .008, 0], ['#a98f8a', '#c4aaa0', '#d8cbbd'], n=3, tip=True)
    ray(b, [(-.080, -.02, -.17), (-.080, -.06, -.16), (-.15, -.09, -.05), (-.14, -.02, -.04)])
    for i in range(5): z = -.16+.06*i; y = curve([(-.2, .12), (0, .12), (.12, .055)], z)[0]; b.spike((.012, y-.012, z), (.012+rnd(-.02, .02), y+rnd(.05, .10), z+.05), .010, '#8d6e6a', c2='#e0d6c4')
    bodyloft(t, [(.22, .025, .034, .034, 0), (.33, .012, .022, .022, 0)], f, n=8); t.fin([(0, .022, .32), (0, -.022, .32), (0, -.12, .44), (0, -.03, .40), (0, -.02, .50), (0, .03, .41), (0, .10, .49), (0, .07, .39)], .008, ['#8d6e6a', '#8d6e6a']+[FL]*6)
    fish('fish_aberrant', b, t)

# =================================================================== NATURE
def rockcol(base='#6d7072', dark='#3c4245', top=None, wet=.3, s=1.0):
    def f(p):
        c = mix(base, dark, .5+1.0*nz(p, .9*s)+.35*nz(p, 2.7*s, 3)); c = mix(c, '#7b7a5e', .55*max(0, nz(p, 1.6*s, 8)-.12)*3)
        c = mix('#252b2d', c, smooth(-.05, wet, p[1]+.15*nz(p, 2)))
        return top(p, c) if top else c
    return f
def rock(name, r, n, rings, sq, seed, lean=0):
    def fn():
        p = Part(name.title().replace('_', '')); off = seed*7.3; R = []
        for i in range(rings):
            t = i/(rings-1); k = (1-t**2.6)**.5*.92+.08; y = -.15+(r[1]+.15)*t
            R.append([V((sin(a)*r[0]*k*w+lean*t, y+(.16*nz((sin(a)*3, i, cos(a)*3), 1, off) if i else 0), -cos(a)*r[2]*k*w)) for a, w in ((2*pi*j/n+i*.25, 1+sq*nz((sin(2*pi*j/n)*1.4, i*.75, cos(2*pi*j/n)*1.4), 1, off)) for j in range(n))])
        p.loft(R, rockcol(), cap0=False, jit=.13); build(name, [p], ao=.7, lo=.4, ground=0, var=.12, vs=2)
    return fn
def sea_stack():
    p = Part('SeaStack'); n = 14; R = []
    Z = [(-6, 3.6), (-3, 3.0), (-.6, 2.45), (.7, 1.95), (2.2, 2.3), (4.2, 2.0), (6.0, 2.15), (8.0, 1.55), (9.8, 1.75), (11.2, 1.35), (12, .75)]
    for i, (y, r) in enumerate(Z): R.append([V((sin(a)*r*w+.13*max(0, y), y+(.7*nz((sin(a)*2, i*.8, cos(a)*2), 1, 3) if 0 < i < 10 else 0), -cos(a)*r*w*.85)) for a, w in ((2*pi*j/n+.09*i, 1+.75*nz((sin(2*pi*j/n)*1.6, i*.42, cos(2*pi*j/n)*1.6), 1, 11)) for j in range(n))])
    def top(q, c):
        if q[1] > 10.4+nz(q, 1.2): return mix(c, '#d2d0c4', .75)
        if q[1] > 3 and nz((q[0]*3, q[1]*.35, q[2]*3), 1, 6) > .18: return mix(c, '#b9b8ad', .6)   # guano streaks
        if q[1] < 1.2: c = mix(c, '#2d3626', .6)
        return sh(c, .88+.2*((int(q[1]*1.1)) % 2))
    p.loft(R, rockcol('#666b6e', '#363d41', top, 1.2, .5), jit=.13); build('sea_stack', [p], ao=2.5, lo=.4, var=.12, vs=.8)
def skerry():
    p = Part('Skerry'); n = 16; R = []
    for i, (y, x, z) in enumerate(((-2, 4.3, 3.2), (-.5, 4.0, 2.8), (.15, 3.6, 2.45), (.55, 2.9, 2.0), (1.0, 2.35, 1.5), (1.45, 1.4, .9), (1.75, .6, .4))): R.append([V((sin(a)*x*w-.5*max(0, y), y+(.30*nz((sin(a)*2, i, cos(a)*2), 1, 5) if i > 1 else 0), -cos(a)*z*w)) for a, w in ((2*pi*j/n, 1+.38*nz((sin(2*pi*j/n)*1.7, i*.5, cos(2*pi*j/n)*1.7), 1, 21)) for j in range(n))])
    def top(q, c):
        c = mix('#2b3524', c, smooth(.1, .5, q[1])); return mix(c, '#dad8cd', .85*smooth(.95, 1.35, q[1]+.7*nz(q, 1.6)))
    p.loft(R, rockcol('#6a6e70', '#3a4144', top, .4, .7), jit=.12); build('skerry', [p], ao=1.2, lo=.4, var=.12, vs=1.2)
def pine(name, H, lean, tiers, seed):
    def fn():
        random.seed(seed); p = Part(name.title().replace('_', '')); cx = lambda y: lean*(y/H)**1.7
        ys = [0, H*.35, H*.7, H*.93]; p.tube([(cx(y), y-.1*(y == 0), 0) for y in ys], [.17, .12, .075, .0], ['#3a322d', '#574a41', '#5d5046', '#4a4038'], n=5, tip=True, cap0=False)
        for i in range(tiers):   # flagged foliage: long on the lee (+X), stunted to windward
            t = i/(tiers-1); y = H*lerp(.30, .84, t); r = lerp(1.15, .45, t)*rnd(.85, 1.1)*H/6; h = H*lerp(.17, .20, t); n = 7; o = cx(y); G = mix('#33433b', '#4c5a4b', t)
            ring = [V((o+sin(a)*r*(1.35 if sin(a) > 0 else .50)*w, y-.16*r*(1+sin(3*a)*.8)+(.10*r if sin(a) > 0 else .05), -cos(a)*r*.85*w)) for a, w in ((2*pi*j/n+i, rnd(.72, 1.2)) for j in range(n))]
            p.loft([[V((o, y+.10*h, 0))], ring, [V((cx(y+h)+.05, y+h, 0))]], ['#1c2624', G, sh(G, 1.35)], jit=.12)
        for k in range(2): y = H*(.14+.09*k); p.spike((cx(y), y, 0), (cx(y)+(.55 if k else -.35), y+.12, .2-.4*k), .035, '#5d5046')
        build(name, [p], ao=.9, lo=.42, ground=0, var=.15, vs=1.5)
    return fn
def birch_dead():
    p = Part('BirchDead'); B = '#b5b2a6'; f = lambda q: '#3a3836' if nz((q[0]*1.5, q[1]*4.5, q[2]*1.5), 1, 2) > .16 else mix('#6b675f', B, smooth(0, .9, q[1]))
    P = [V(q) for q in ((0, -.1, 0), (.08, 1.0, .03), (-.02, 2.0, .08), (.18, 3.0, .02), (.12, 3.9, .1), (.40, 4.7, .05))]; p.tube(P, [.13, .10, .082, .06, .038, 0], f, n=5, tip=True, cap0=False)
    for y, a, L in ((1.55, 2.6, 1.0), (2.1, .3, 1.35), (2.7, 4.2, 1.1), (3.15, 1.5, .95), (3.6, 5.6, .8)):
        i = int(y); o = V(curve([(q.y, q.x, q.y, q.z) for q in P], y)); d = V((sin(a), 0, cos(a))); m = o+d*L*.5+V((0, L*.38, 0)); e = o+d*L+V((.15, L*.62, 0)); p.tube([o, m, e], [.038, .024, 0], [B, '#8b877d', '#4b4744'], n=3, tip=True, cap0=False); p.spike(m, m+V((d.z*.3, L*.42, -d.x*.3)), .017, '#6b675f', c2='#3f3c3a')
    build('birch_dead', [p], ao=.4, lo=.5, ground=0, var=.12, vs=3)
def tree_twisted():
    p = Part('TreeTwisted'); K = '#4a4540'; f = lambda q: mix('#2b2a2a', mix(K, '#77705f', .5+nz(q, 3)), smooth(-.1, 1.0, q[1]))
    p.tube([(0, -.1, 0), (.10, .5, .05), (-.22, 1.1, .16), (-.05, 1.75, -.12), (.42, 2.2, -.05), (.95, 2.45, .15)], [.30, .20, .19, .15, .11, .05], f, n=6, cap0=False)
    for i in range(5): a = i*1.26; p.spike((sin(a)*.12, .22, cos(a)*.12), (sin(a)*.75, -.05, cos(a)*.65), .10, '#4a4540', bend=(0, .08, 0), c2='#2b2a2a')
    for o, a, b in (((-.05, 1.72, -.1), (-.55, 2.15, -.35), (-.35, 2.95, -.55)), ((.42, 2.2, -.05), (.55, 2.75, -.3), (1.15, 3.25, -.25)), ((.93, 2.44, .14), (1.45, 2.35, .3), (1.95, 2.75, .2)), ((-.2, 1.15, .15), (-.65, 1.35, .45), (-.95, 1.15, .75)), ((.75, 2.36, .08), (.95, 2.85, .4), (.75, 3.3, .65))):
        o, a, b = V(o), V(a), V(b); p.tube([o, a, b], [.085, .055, 0], [K, '#5d564b', '#2f2c2b'], n=4, tip=True, cap0=False); d = b-a
        p.spike(a, a+V((d.z*.6, d.y*.2+.32, -d.x*.6)), .03, '#4a4540', c2='#2b2a2a'); p.spike(a.lerp(b, .5), a.lerp(b, .5)+V((-d.y*.45, .12, d.x*.5)), .022, '#4a4540', c2='#2b2a2a')
    p.blob((-.13, 1.42, -.13), (.075, .11, .06), '#0e0d0e', seg=5, rings=2, ao=False)   # knot-hole
    build('tree_twisted', [p], ao=.6, lo=.42, ground=0, var=.15, vs=4)
def blades(name, n, h, w, spread, c0, c1, bend, wind=.12, segs=1, head=None, var=0):
    def fn():
        p = Part(name.title().replace('_', ''))
        for i in range(n):
            a = 2.4*i; r = spread*math.sqrt((i+.5)/n); o = V((sin(a)*r, 0, cos(a)*r)); q = a+rnd(-.6, .6); s = V((cos(q), 0, -sin(q)))*w*rnd(.8, 1.2)/2; H = h*rnd(.65, 1.1); d = V((sin(q), 0, cos(q)))*bend*H+V((wind*H, 0, 0)); c = mix(c0, c1, rnd(0, 1)); t = o+d+V((0, H, 0))
            if segs == 1: p.card([o-s, o+s, t], [sh(c, .45), sh(c, .45), sh(c, 1.2)])
            else: m = o+d*.35+V((0, H*.55, 0)); p.card([o-s, o+s, m+s*.8, t, m-s*.8], [sh(c, .45), sh(c, .45), c, sh(c, 1.25), c])
            if head and i % 3 == 0: p.card([t-V((s.x*2.2, H*.16, s.z*2.2)), t+V((s.x*2.2, -H*.16, s.z*2.2)), t+V((.03, H*.12, 0))], head)
        build(name, [p], var=var)
    return fn
def heather():
    p = Part('Heather')
    for i in range(16):
        a = 2.4*i; k = math.sqrt((i+.5)/16); d = V((sin(a), 0, cos(a))); q = a+rnd(-1.2, 1.2); s = V((cos(q), 0, -sin(q)))*rnd(.022, .034); H = rnd(.24, .38)*(1.1-.45*k); o = d*.09*k; t = o+d*.26*k+V((.03, H, 0)); c = mix('#6a4f5e', '#8c7180', rnd(0, 1))
        p.card([o+(t-o)*.02, t-s-V((0, H*.22, 0)), t+V((0, .03, 0)), t+s-V((0, H*.22, 0))] if i % 2 else [o-s*.6, o+s*.6, t], ['#26261f', mix('#4c4f38', c, .5), sh(c, 1.15), mix('#4c4f38', c, .5)] if i % 2 else ['#2c2d22', '#2c2d22', '#6f7048'])
    build('heather', [p], var=.1)
def driftwood():
    p = Part('Driftwood'); f = lambda q: mix('#6c6860', '#aaa598', .5+1.1*nz((q[0]*.8, q[1]*4, q[2]*4), 1))
    p.tube([(-1.15, .10, .12), (-.6, .13, -.02), (.1, .12, .04), (.75, .17, -.08), (1.2, .34, -.16)], [.06, .115, .13, .10, .05], f, n=6)
    p.spike((.55, .16, -.04), (.80, .52, .30), .055, '#8f8a7e', c2='#c0bbad'); p.spike((-.35, .15, 0), (-.62, .42, -.25), .045, '#8f8a7e', c2='#c0bbad'); p.spike((1.1, .30, -.14), (1.45, .22, .05), .05, '#8f8a7e', c2='#c0bbad')
    build('driftwood', [p], ao=.35, lo=.42, ground=0, var=.15, vs=5)
def kelp_pile():
    p = Part('KelpPile'); f = lambda q: mix('#23281d', '#4a4a2e', .5+1.3*nz(q, 5)+.6*q[1])
    p.loft([ringy(-.02, .62, .45, .5, n=9, fold=.14, folds=4), ringy(.13, .40, .28, .32, n=9, fold=.12, folds=5, dy=lambda a: .05*sin(3*a)), [V((.05, .24, 0))]], f, cap0=False)
    for i in range(6):
        a = i*1.05+.3; d = V((sin(a), 0, cos(a)*.8)); s = V((d.z, 0, -d.x))*.055; c = mix('#4a4a2e', '#6b6238', rnd(0, 1)); m = d*.42+V((0, .20, 0)); e = d*rnd(.75, 1.0)+V((0, .02, 0))
        p.card([V((0, .20, 0))-s*.4, m-s, e, m+s], [sh(c, .7), c, sh(c, 1.2), sh(c, .85)])
    for i in range(3): a = i*2.2+1; p.blob((sin(a)*.3, .19, cos(a)*.2), .035, '#6f6a3e', seg=4, rings=2)
    build('kelp_pile', [p], ao=.25, lo=.45, ground=0, var=.12, vs=6)
def gull():
    b = Part('Gull'); W, G = '#d8d8d2', '#8b9196'
    b.loft([ringz(-.24, .035, .038, .035, cy=.045, n=6), ringz(-.12, .055, .055, .055, cy=.015, n=6), ringz(.04, .058, .050, .060, cy=0, n=6), ringz(.20, .022, .020, .02, cy=.012, n=6)], lambda p: mix(W, '#b0b2b0', smooth(0, -.05, p[1])), cap1=False)
    b.spike((0, .042, -.235), (0, .030, -.315), .016, '#c9a04a', c2='#b56a3a'); b.fin([(-.03, .012, .17), (.03, .012, .17), (.065, .012, .30), (-.065, .012, .30)], .01, W)
    for s in (-1, 1): b.blob((s*.034, .058, -.205), .007, '#101012', seg=3, rings=2, ao=False, jit=0)
    ps = [b]
    for s, k in ((-1, 'L'), (1, 'R')):
        w = Part('Wing'+k, (s*.045, .035, -.04), 'Gull')
        w.add([V((s*.045, .035, z)) for z in (-.12, .08)]+[V((s*.30, .085, z)) for z in (-.17, .03)]+[V((s*.68, .04, .10))]+[V((s*.045, .022, -.02)), V((s*.30, .072, -.07))], [(0, 1, 3, 2), (2, 3, 4), (0, 5, 6, 2), (5, 1, 3, 6), (2, 6, 4), (6, 3, 4)], [G, G, G, '#a5aaad', '#1c1d20', W, W]); ps.append(w)
    build('gull', ps, ao=.15, lo=.6, var=.05)

JOBS = dict(fish_torsk=torsk, fish_sild=sild, fish_flyndre=flyndre, fish_aal=aal, fish_rokke=rokke, fish_hai=hai, fish_krabbe=krabbe, fish_blekksprut=blekksprut, fish_dyphav=dyphav, fish_aberrant=aberrant,
    pine_a=pine('pine_a', 6.0, 1.1, 6, 4), pine_b=pine('pine_b', 4.4, 1.7, 5, 9), birch_dead=birch_dead, tree_twisted=tree_twisted,
    rock_a=rock('rock_a', (1.1, 1.05, .9), 9, 5, .75, 1), rock_b=rock('rock_b', (1.15, .7, .95), 9, 4, .5, 2), rock_c=rock('rock_c', (.75, 1.9, .7), 8, 6, .55, 3, .2), sea_stack=sea_stack, skerry=skerry,
    grass_tuft=blades('grass_tuft', 12, .42, .05, .16, '#6e6f4c', '#8f8757', .28), heather=heather, reed=blades('reed', 10, 1.35, .045, .22, '#7d7a56', '#9a8f66', .06, .10, 1, '#5a4636'), driftwood=driftwood, kelp_pile=kelp_pile, gull=gull)
