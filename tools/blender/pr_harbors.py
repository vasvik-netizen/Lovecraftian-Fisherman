"""Egne bygg, kaier og løsøre for hver havn. Framsida vender mot -Z, dekk på kaier ligger på y = 1,08."""
from kit_props import *
import kit_props
from pr_buildings import barrel, crate, fish, ggrade, base, shell, steps, gab, bracket_lamp, N_, S_, E_, W_, XU, ZU
from pr_small import pgrade, pile, deck, lamp_geo, boulder
FONT.update(C='0424 0400 0020', P='0004 0424 2422 0222', Y='0412 2412 1210', F='0004 0424 0222', W='0400 0012 1220 2024')
FONT.update({'0': '0004 0424 2420 2000', '1': '1014 0314', '2': '0424 2422 2202 0200 0020', '3': '0424 2420 0020 0222', '4': '0402 0222 2420', '5': '2404 0402 0222 2220 2000',
             '6': '2404 0400 0020 2022 2202', '7': '0424 2410', '8': '0004 0424 2420 2000 0222', '9': '0020 2024 2404 0402 0222'})
RUST, IRON, BONE = '#7a4a30', '#3a3836', '#b9b29a'
def win(P, ce, u, n, w, h, lit=None, nx=2, ny=2, trim='#b9b6aa', t=.09, jit=.12):
    """billig vindu: ramme bak, ruter foran"""
    ce, u, n = V(ce), V(u), V(n); r = lambda c, a, b, d: [c+u*x*a/2+UP*y*b/2+n*d for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P.quad(r(ce, w+2*t, h+2*t, .06), n, sh(trim, rnd(.85, 1.05)))
    for i in range(nx):
        for j in range(ny):
            c = ce+u*((i+.5)/nx-.5)*w+UP*((j+.5)/ny-.5)*h; k = sh(lit or '#222c32', rnd(1-jit, 1.0)); g = r(c, w/nx-.05, h/ny-.05, .085)
            P.quad(g, n, [k, sh(k, .92), sh(k, .66), sh(k, .6)] if lit else [sh(k, .7), sh(k, .9), sh(k, 1.6), k], mat=1 if lit else 0, jit=0, ao=False)
def leaf(P, ce, u, n, w, h, c, trim='#8a8678', lit=None):
    """billig dør"""
    ce, u, n = V(ce), V(u), V(n); P.quad([ce+u*x*(w/2+.12)+UP*y+n*.05 for x, y in ((-1, 0), (1, 0), (1, h+.12), (-1, h+.12))], n, trim)
    k = weather(c, .2); P.quad([ce+u*x*w/2+UP*y+n*.08 for x, y in ((-1, .02), (1, .02), (1, h), (-1, h))], n, [sh(k, .6)]*2+[k]*2); P.box(ce+u*w*.36+n*.11+UP*h*.47, (.07, .07, .07), '#8d7840')
    if lit: pane(P, ce+n*.095+UP*h*.76, u, n, w*.42, h*.2, lit)
def tin_roof(P, a, b, c, d, n, k, col='#6b6660', th=.08):
    """bølgeblikk: a-b takfot, d-c møne"""
    a, b, c, d = V(a), V(b), V(c), V(d); n = V(n).normalized()
    for i in range(k):
        q0, q1 = i/k, (i+1)/k; w = mix(sh(col, rnd(.8, 1.15)), RUST, rnd(0, 1)**2.2); o = n*(th if i % 2 else th*.4)
        P.quad([a.lerp(b, q0)+o, a.lerp(b, q1)+o, d.lerp(c, q1)+o, d.lerp(c, q0)+o], n, [sh(w, .8)]*2+[w]*2)
    P.quad([a, b, c, d], -n, sh(col, .35))
def ruler(P, ce, u, n, w, y0, y1, c0='#1f2326', num=None, wd=.13):
    """målestav: svarte og hvite felt, en meter hver"""
    ce, u, n = V(ce), V(u), V(n); y = y0; i = 0
    while y < y1-.01:
        t = min(y+.5, y1); s = 1 if i % 4 in (0, 3) else -1
        P.quad([ce+u*(x*w/4+s*w/4)+UP*q+n*.03 for x, q in ((-1, y), (1, y), (1, t), (-1, t))], n, c0, jit=0, ao=False)
        if num and i % 2 == 0: text(P, str(num(i//2)), ce+u*w*.95+UP*(y+.3)+n*.03, u, .42, c0, n, w=wd)
        y += .5; i += 1

# ------------------------------------------------------------------ Skjelvika: hermetikkfabrikken
BR = '#6e4638'
def cannery():
    P = Part('Cannery'); W, D, y0, ye, T_ = 17.0, 10.0, .9, 5.4, 4; tr = '#8f8a7a'; tw = W/T_; yp = 7.7; X = W/2; Z = D/2
    base(P, W, D, y0, 8, 4, c='#6d6e6b')
    for a, b, n, k in (((-X, 0, -Z), (X, 0, -Z), N_, 14), ((-X, 0, Z), (X, 0, Z), S_, 9), ((X, 0, -Z), (X, 0, Z), E_, 7), ((-X, 0, -Z), (-X, 0, Z), W_, 7)): stones(P, a, b, y0, ye, k, 5, n, BR, bulge=.02)
    for i in range(T_):     # sagtak: loddrett glass mot vest, blikk mot øst
        x0, x1 = -X+i*tw, -X+(i+1)*tw
        for s in (-1, 1): P.quad([(x0, ye-.03, s*Z), (x1, ye-.03, s*Z), (x0+.12, yp, s*Z)], (0, 0, s), sh(BR, rnd(.85, 1.05)))
        P.quad([(x0, ye, -Z), (x0, ye, Z), (x0, yp, Z), (x0, yp, -Z)], W_, '#4a4640'); win(P, (x0, (ye+yp)/2+.05, 0), ZU, W_, D-.8, yp-ye-.5, sh(AMBER, .8), nx=8, ny=2, trim=IRON)
        tin_roof(P, (x1+.05, ye-.05, -Z-.25), (x1+.05, ye-.05, Z+.25), (x0-.1, yp+.05, Z+.25), (x0-.1, yp+.05, -Z-.25), (yp-ye, tw, 0), 9)
    z = -Z
    for i, x in enumerate((-7.2, -5.2, -3.2, 3.2, 5.2, 7.2)): win(P, (x, 3.4, z), XU, N_, 1.15, 2.0, AMBER, nx=2, ny=4, trim=tr, jit=.03)
    # port på gløtt, med lys og damp bak
    P.quad([(-1.6, y0, z-.05), (1.6, y0, z-.05), (1.6, 4.2, z-.05), (-1.6, 4.2, z-.05)], N_, '#14110f', ao=False); P.quad([(-.2, y0, z-.07), (.35, y0, z-.07), (.35, 4.0, z-.07), (-.2, 4.0, z-.07)], N_, [sh(AMBER, .9), sh(AMBER, .9), sh(AMBER, .5), sh(AMBER, .5)], mat=1, jit=0)
    for s, x in ((-1, -.95), (1, 1.12)):
        for i in range(3): P.box((x+(i-1)*.5, y0+1.65, z-.14), (.49, 3.3, .08), weather('#54606a', .5))
        P.bar((x-.7, y0+.4, z-.2), (x+.7, y0+2.9, z-.2), .05, .14, sh('#54606a', .7))
    P.bar((-2.6, 4.35, z-.15), (2.9, 4.35, z-.15), .14, .16, IRON)
    P.box((0, 4.95, z-.14), (8.4, .82, .12), '#2a2c2c', skip='f'); text(P, 'RUSTAD', (-2.0, 4.95, z-.25), W_, .5, '#cbbf98', N_, w=.17) if 0 else text(P, 'HERMETIKK', (0, 4.95, z-.25), W_, .52, '#cbbf98', N_, w=.17)
    # lasterampe
    P.box((0, .4, z-1.3), (9.0, 1.0, 2.4), '#6c6c68', skip='d', wob=.02)
    for i in range(3): P.box((0, .62-.24*i, z-2.7-.34*i), (2.6, .30, .36), sh('#74746f', rnd(.8, 1.05)), skip='d')
    for x in (-4.1, 4.1): bracket_lamp(P, (x, 3.9, z), N_, .5, 1.5)
    # pipe i tegl, litt for høy
    a = len(P.v); H = 21.0; R = lambda y: 1.25-.55*y/H; ys = [-1, 1.4, 1.5, 5, 9, 13, 17, 19.6, 19.9, 20.6, 21]
    P.lathe((5.6, 0, 7.0), [((R(y)+(.18 if y < 1.45 or 19.7 < y < 20.8 else 0)), y) for y in ys], [sh(BR, f) for f in (.6, .8, .9, 1.05, .95, 1.05, .9, .7, .5, .4, .3)], n=9, jit=.12)
    text(P, 'RC', (5.6, 16.4, 7-R(16.4)-.02), W_, 1.3, '#a59c84', N_, w=.17)
    for y in (6, 10, 14): P.lathe((5.6, y, 7.0), [(R(y)+.03, 0), (R(y)+.03, .14)], IRON, n=9, cap0=False, cap1=False)
    P.warp(lambda p: V((p.x+.0035*p.y*p.y*.3, p.y, p.z)), a)
    # rør som går inn i veggen, og ut igjen
    for i in range(3): x = X+.35+.32*i; P.tube([(X-.1, 1.4+.5*i, -2+i*.5), (x, 1.4+.5*i, -2+i*.5), (x, 1.6+.5*i, 3.2), (X-.1, 1.6+.5*i, 3.6)], .12, [RUST, sh(RUST, .8), '#5a5046', RUST], n=5)
    build('cannery', P, ao=1.6, lo=.36, ground=0, budget=2200, vs=1.0, grade=lambda p, n, c: mix(ggrade(hi=1.6, amt=.5)(p, n, c), '#1d1b1a', .5*smooth(3, 21, p.y)*(p.z > 5.2)+.35*max(0, nz((p.x*1.5, p.y*.2, p.z*1.5), 1, 4))))
def row_house():        # alle er like. også flekkene, også nummeret.
    P = Part('RowHouse'); P.M = RY(90); W, D, y0, ye, yr = 6.2, 4.6, .4, 4.7, 6.9; c = '#6f6d64'; tr = '#4a4d4a'; X = W/2
    base(P, W, D, y0, 4, 3); shell(P, W, D, y0, ye, yr, c, .5, 'h', nx=10, corner=tr); roof(P, W, D, ye, yr, 'slate', rows=3, segs=4, over=.22, ox=.2, c='#35383a', barge=tr)
    leaf(P, (X, y0, 1.1), ZU, E_, .9, 1.95, '#3c2f2a', tr); steps(P, (X+.1, 0, 1.1), ZU, E_, 1.2, y0)
    win(P, (X, 1.75, -.8), ZU, E_, 1.0, 1.2, AMBER, trim=tr); win(P, (X, 3.75, -.8), ZU, E_, .8, 1.05, None, trim=tr); win(P, (X, 3.75, 1.1), ZU, E_, .8, 1.05, sh(AMBER, .8), trim=tr); win(P, (X, 5.5, 0), ZU, E_, .5, .55, None, trim=tr, nx=1, ny=1)
    # rett oppreist skygge i det tente vinduet
    o = V((X+.1, 1.15, -.8)); P.quad([o+V((0, 0, x))+UP*y for x, y in ((-.2, 0), (.2, 0), (.2, .55), (.08, .62), (.09, .85), (-.09, .85), (-.08, .62), (-.2, .55))], E_, '#120d0a', ao=False)
    win(P, (-X, 1.8, 0), ZU, W_, .8, 1.0, sh(AMBER, .7), trim=tr); P.box((X+.05, 2.75, 1.1), (.06, .34, .46), '#cfc9b4', skip='w'); text(P, '14', (X+.1, 2.75, 1.1), -ZU, .22, '#1c1c1c', E_)
    chimney(P, -.8, 0, 6.2, 7.9, .6, '#5f4a40'); build('row_house', P, ao=1.0, lo=.40, ground=0, budget=1000, grade=lambda p, n, c: mix(ggrade(lichen=.1)(p, n, c), '#22201e', .3*max(0, nz((p.x, p.y*.3, p.z), 1.3, 4))))
def can(P, x, y, z, r=.11, h=.13, c='#8d8f8c'):
    P.lathe((x, y, z), [(r, 0), (r, h)], [sh(c, .7), c], n=6, cap0=False, jit=.1); P.lathe((x, y, z), [(r*1.03, h*.25), (r*1.03, h*.75)], '#7c3b2c', n=6, cap0=False, cap1=False)
def tin_shed():
    P = Part('TinShed'); W, D = 9.0, 5.6; X, Z = W/2, D/2; y1, y2 = 2.7, 4.1; k = '#5d594f'
    for a, b, n, t in (((-X, 0, Z), (X, 0, Z), S_, y1), ((-X, 0, -Z), (-X, 0, Z), W_, lambda s: y2+(y1-y2)*s), ((X, 0, -Z), (X, 0, Z), E_, lambda s: y2+(y1-y2)*s)): wallv(P, a, b, 0, t, 10, n, '#66625a', .6, seg=1); wallv(P, V(a)*.985, V(b)*.985, 0, t, 3, -n, '#2c2824', .1, seg=1, batten=0)
    P.box((0, -.6, 0), (W, 1.3, D), '#6c6c68', skip='d'); tin_roof(P, (-X-.3, y1-.05, Z+.4), (X+.3, y1-.05, Z+.4), (X+.3, y2+.12, -Z-.7), (-X-.3, y2+.12, -Z-.7), (0, D, y2-y1), 14); P.quad([(-X, y1-.1, Z), (X, y1-.1, Z), (X, y2-.05, -Z-.5), (-X, y2-.05, -Z-.5)], -UP, '#26221f')
    for x in (-X, -1.5, 1.5, X): P.bar((x, 0, -Z), (x, y2, -Z), .16, .16, '#4d463d', up=ZU)
    for i in range(5):
        for j in range(2 if i % 2 else 3): crate(P, -3.5+i*1.7+rnd(-.05, .05), .05+.72*j, 1.4, 1.0, 0, '#83704e', h=.7) if (i+j) % 2 == 0 else P.box((-3.5+i*1.7, .41+.72*j, 1.4), (1.0, .7, 1.0), weather('#83704e', .4))
    P.box((2.6, .5, -1.6), (3.0, .9, .9), '#5d503d', skip='d')
    for i in range(10): can(P, 1.4+.24*i, .95, -1.6)
    for i in range(6): can(P, 1.9+.24*i, 1.08, -1.6)
    lantern(P, (0, 3.2, -Z-.2), 1.6); P.rope((0, 4.0, -Z-.2), (0, 3.45, -Z-.2), .015, IRON, seg=1)
    build('tin_shed', P, ao=1.0, lo=.38, ground=0, budget=1300, grade=ggrade(amt=.4))
def qgrade(p, n, c):
    if p.y < 1.0 and abs(n.y) < .5: c = mix(mix(c, '#8f8b7a', .3*max(0, nz((p.x*3, p.y*.3, p.z*3), 1))), '#33402a', .8*smooth(.5, -.2, p.y))
    return c
def rails(P, z0, z1, y, k):
    for i in range(k): P.box((0, y, lerp(z0, z1, (i+.5)/k)), (1.5, .07, .22), sh('#4b4034', rnd(.75, 1.1)), skip='d')
    for s in (-1, 1): P.box((s*.5, y+.08, (z0+z1)/2), (.07, .13, abs(z1-z0)+.02), '#6a5040', skip='d')
def quay_rail():
    P = Part('QuayRail'); P.box((0, .55, 0), (3.1, 1.06, 4.0), '#77766f', skip='dnf'); P.box((0, -2.5, 0), (2.7, 5.0, 4.0), '#5c5d58', skip='dunf'); rails(P, -2, 2, 1.09, 5)
    for s in (-1, 1): P.box((s*1.48, 1.12, 0), (.14, .12, 4.0), '#8a8676', skip='dnf'); P.lathe((s*1.6, .45, .8), [(.2, -.08), (.2, .08)], '#26272a', n=7, axis='x')
    build('quay_rail', P, ao=.6, lo=.42, budget=200, grade=qgrade)
def quay_rail_end():
    P = Part('QuayRailEnd'); P.box((0, .55, 0), (6, 1.06, 6), '#77766f', skip='d'); P.box((0, -2.5, 0), (5.6, 5, 5.6), '#5c5d58', skip='du'); rails(P, -3, 3, 1.09, 7)
    # skinnene fortsetter ned i sjøen
    for s in (-1, 1): P.tube([(s*.5, 1.17, -2.9), (s*.5, .95, -4.0), (s*.5, -.2, -6.0), (s*.5, -2.4, -8.4)], .055, ['#6a5040', '#5a4436', '#3d4230', '#2c3326'], n=4)
    for i in range(6): q = i/5; P.box((0, lerp(.95, -2.2, q**1.2), lerp(-3.7, -8.0, q)), (1.5, .08, .22), sh('#403a2e', rnd(.8, 1.1)), rot=RX(-28))
    for x, z in ((-2.6, -2.6), (2.6, 1.4)): P.lathe((x, 1.08, z), [(.16, 0), (.13, .3), (.22, .38), (.2, .48)], IRON, n=6, cap0=False)
    c = V((-2.2, 1.08, .9)); P.bar(c, c+UP*4.2, .26, .26, IRON, up=ZU); P.bar(c+UP*4.1-XU*.6, c+UP*4.1+XU*3.0, .2, .26, IRON); P.bar(c+UP*2.8, c+UP*4.1+XU*1.4, .12, .14, IRON); P.rope(c+UP*4+XU*2.8, c+UP*2.2+XU*2.8, .02, '#6a6458', seg=1); P.torus(c+UP*2.1+XU*2.8, .12, .03, RUST, axis='z', n=6, m=3)
    f = lamp_geo(P, 2.6, -2.6, 1.08, 3.1, 0, (-.75, 0, -.35), n=5); build('quay_rail_end', P, [('Lamp', f, None)], ao=.7, lo=.42, budget=500, grade=qgrade)
def rail_track():
    P = Part('RailTrack'); rails(P, -2, 2, .05, 5); build('rail_track', P, ao=.2, lo=.5, budget=120, grade=ggrade(hi=.4, amt=.3))
def rail_cart():
    P = Part('RailCart'); B = lambda w, l, y: [V((x*w, y, z*l)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P.loft([B(.42, .7, .45), B(.62, .95, 1.15)], [sh(RUST, .6), RUST], cap1=False); P.loft([B(.40, .68, .5), B(.59, .92, 1.15)], ['#1d1512', '#3a2a22'], cap0=False, cap1=False, out=lambda p: V((-p.x, 0, -p.z)))
    for s in (-1, 1):
        for z in (-.5, .5): P.lathe((s*.5, .28, z), [(.2, -.05), (.2, .05)], IRON, n=7, axis='x')
    for i in range(7): P.quad([(q[0]+rnd(-.4, .4)*0+(-.35+.12*i), .98, q[1]) for q in ((-.07, -.8), (.07, -.8), (.05, .8), (-.05, .8))], UP, sh('#8d8f8c', rnd(.6, 1.1)))
    build('rail_cart', P, ao=.4, lo=.4, ground=0, budget=200)
def tin_stack():
    P = Part('TinStack'); P.box((0, .06, 0), (1.3, .12, .5), '#5d503d', skip='d')
    for j in range(4):
        for i in range(5-j): can(P, (i-(4-j)/2)*.25, .12+.2*j, 0, .12, .2)
    build('tin_stack', P, ao=.2, lo=.5, ground=0, budget=640)

# ------------------------------------------------------------------ Klokkarhamna: kirkebakken
def stone_cottage():
    P = Part('StoneCottage'); W, D, ye, yr = 7.6, 5.0, 2.2, 4.6; X, Z = W/2, D/2; c = '#6b6d69'
    for a, b, n, k in (((-X, 0, -Z), (X, 0, -Z), N_, 9), ((-X, 0, Z), (X, 0, Z), S_, 7), ((X, 0, -Z), (X, 0, Z), E_, 6), ((-X, 0, -Z), (-X, 0, Z), W_, 6)): stones(P, a, b, -.5, ye, k, 4, n, c, bulge=.12)
    for s in (-1, 1): wallv(P, (s*X, 0, -Z), (s*X, 0, Z), ye-.05, gab(ye, yr), 8, (s, 0, 0), '#3c352e', .4, seg=1)
    roof(P, W, D, ye, yr, 'turf', rows=4, segs=7, over=.45, th=.2, barge='#4d463d', fringe=1.0)
    leaf(P, (1.0, .05, -Z-.08), XU, N_, .85, 1.7, '#4a5a58', '#4d463d'); win(P, (-1.4, 1.25, -Z-.08), XU, N_, .7, .65, AMBER, trim='#4d463d'); win(P, (2.7, 1.25, -Z-.08), XU, N_, .5, .5, None, trim='#4d463d')
    win(P, (X+.05, 3.1, 0), ZU, E_, .5, .5, sh(AMBER, .7), trim='#4d463d', nx=1); chimney(P, -2.2, 0, 3.8, 5.4, .8, '#6a6b67', lean=.1)
    # Gudruns tavle ved døra
    P.box((2.0, 1.35, -Z-.16), (.75, .55, .05), '#5d4a36', skip='f'); P.quad([(1.68, 1.12, -Z-.2), (2.32, 1.12, -Z-.2), (2.32, 1.58, -Z-.2), (1.68, 1.58, -Z-.2)], N_, '#1d2422', ao=False)
    for y in (1.46, 1.35, 1.24): P.quad([(1.76, y, -Z-.21), (2.2+rnd(-.1, .04), y, -Z-.21), (2.2, y+.03, -Z-.21), (1.76, y+.03, -Z-.21)], N_, '#c9cbbd', ao=False)
    crook(P, (.01, -.01), .3, 4, .08, 4.6); build('stone_cottage', P, ao=1.0, lo=.4, ground=0, budget=1100, grade=ggrade(hi=2.0, amt=.65))
def parsonage():
    P = Part('Parsonage'); W, D, y0, ye, yr = 9.0, 5.8, .6, 4.4, 7.6; c = '#24241f'; tr = '#a9a698'; Z = D/2
    base(P, W, D, y0, 6, 4); shell(P, W, D, y0, ye, yr, c, .35, nx=16, nz_=10, corner=tr); roof(P, W, D, ye, yr, 'slate', rows=4, segs=6, over=.4, ox=.35, c='#2f3436', barge=tr)
    leaf(P, (0, y0, -Z), XU, N_, 1.1, 2.1, '#5a2520', tr, lit=AMBER); steps(P, (0, 0, -Z-.12), XU, N_, 2.0, y0, 3)
    for x in (-3.3, -1.7, 1.7, 3.3): win(P, (x, 1.9, -Z), XU, N_, .75, 1.3, AMBER if x == 1.7 else None, trim=tr, ny=3); win(P, (x, 3.7, -Z), XU, N_, .75, .95, AMBER if x == -3.3 else None, trim=tr)
    for s in (-1, 1): win(P, (s*W/2, 5.6, 0), ZU, (s, 0, 0), .7, .9, None, trim=tr); win(P, (s*W/2, 2.0, 0), ZU, (s, 0, 0), .8, 1.2, sh(AMBER, .7) if s > 0 else None, trim=tr)
    for x in (-2.6, 2.6): chimney(P, x, 0, 7.0, 8.8, .7, '#5f5a54')
    P.bar((0, 7.6, 0), (0, 8.9, 0), .1, .1, IRON); P.bar((-.35, 8.5, 0), (.35, 8.5, 0), .1, .1, IRON); crook(P, (-.01, .006), .15, 5, .06, 7.6); build('parsonage', P, ao=1.0, lo=.4, ground=0, budget=1300, grade=ggrade(lichen=.2))
def lychgate():
    P = Part('Lychgate'); k = '#3a352e'
    for s in (-1, 1):
        for z in (-.8, .8): P.bar((s*1.5, -.6, z), (s*1.45, 2.6, z), .22, .22, k, up=ZU)
        P.bar((s*1.5, 1.2, -.8), (s*1.5, 1.2, .8), .12, .14, k); stones(P, (s*1.7, 0, -.35), (s*5.0, 0, -.35), -.6, 1.0, 4, 2, N_, '#6b6d69', y2=.8); stones(P, (s*1.7, 0, .35), (s*5.0, 0, .35), -.6, 1.0, 4, 2, S_, '#6b6d69', y2=.8)
        P.quad([(s*1.7, 1.02, -.35), (s*5.0, .82, -.35), (s*5.0, .82, .35), (s*1.7, 1.02, .35)], UP, '#5d6350'); P.quad([(s*5.0, -.6, -.35), (s*5.0, -.6, .35), (s*5.0, .82, .35), (s*5.0, .82, -.35)], (s, 0, 0), '#5c5e59')
    a = len(P.v); roof(P, 2.2, 3.7, 2.5, 4.3, 'slate', rows=3, segs=3, over=.3, ox=.3, c='#33383a', barge=k); P.warp(lambda p: V((p.z, p.y, -p.x)), a)
    P.bar((-1.6, 2.55, 0), (1.6, 2.55, 0), .18, .2, k); P.bar((0, 4.3, -1.2), (0, 5.2, -1.2), .08, .08, k); P.bar((-.25, 4.9, -1.2), (.25, 4.9, -1.2), .08, .08, k)
    lantern(P, (0, 2.05, 0), 1.5, glow='#c8d6a0'); P.rope((0, 2.5, 0), (0, 2.3, 0), .015, k, seg=1); build('lychgate', P, ao=.7, lo=.4, ground=0, budget=450, grade=ggrade(hi=1.4, amt=.6, lichen=.4))
def bell_frame():       # klokka mangler, tauet er slitt
    P = Part('BellFrame'); k = '#4d463b'
    for s in (-1, 1):
        for z in (-.9, .9): P.bar((s*1.3, -.8, z*1.2), (s*.95, 4.3, z*.5), .2, .2, k, up=ZU)
        P.bar((s*1.1, 2.0, -.8), (s*1.1, 2.0, .8), .12, .14, k)
    P.bar((-1.3, 4.3, 0), (1.3, 4.3, 0), .26, .26, k); P.bar((-1.2, 4.2, -.4), (1.2, 4.2, -.4), .14, .14, k); P.bar((-1.2, 4.2, .4), (1.2, 4.2, .4), .14, .14, k)
    for s in (-1, 1): tin_roof(P, (-1.6, 4.5, s*1.0), (1.6, 4.5, s*1.0), (1.6, 5.4, 0), (-1.6, 5.4, 0), (0, 1, s*.9), 5, '#3b3f3e'); P.torus((s*.35, 4.05, 0), .12, .03, RUST, axis='x', n=6, m=3)
    P.rope((0, 4.2, 0), (.05, 1.1, 0), .025, '#a08c62', seg=3, n=4); P.blob((.05, 1.05, 0), .09, '#a08c62', seg=5, rings=3); build('bell_frame', P, ao=.5, lo=.45, ground=0, budget=350, grade=ggrade(hi=1.4, amt=.6))
def short_grave():      # plass til støvler og litt til, med tranlys
    P = Part('ShortGrave'); n = 6; P.loft([[V((x*.3, y, .5+rnd(-.03, .03))) for x, y in ((-1, -.3), (1, -.3), (1, .5), (.6, .75), (-.6, .75), (-1, .5))], [V((x*.3, y, .62)) for x, y in ((-1, -.3), (1, -.3), (1, .5), (.6, .75), (-.6, .75), (-1, .5))]], '#686b68')
    P.blob((0, -.02, 0), (.34, .16, .48), lambda p: mix('#4a4634', '#5d6240', .5+nz(p, 3)), seg=6, rings=3, wob=.08); P.lathe((.0, .14, -.32), [(.06, 0), (.05, .13)], '#d0c7a4', n=5, cap0=False); P.lathe((0, .29, -.32), [(0, -.02), (.03, .03), (0, .12)], ['#e08a30', '#ffc860', '#ffe9a8'], n=4, mat=1, jit=0)
    build('short_grave', P, ao=.3, lo=.45, ground=0, budget=100, grade=ggrade(hi=.5))
def mole():
    P = Part('Mole')
    for i in range(3):
        for s in (-1, 1): P.box((s*.78, .35, -1.33+1.33*i), (1.5, 1.45, 1.3), sh('#6a6c68', rnd(.75, 1.15)), skip='d', wob=.05)
    for s in (-1, 1):
        for i in range(3): boulder(P, (s*(1.65+rnd(0, .3)), rnd(-.5, .1), -1.4+1.4*i), (.8, .7, .8), seg=6, rings=3)
    P.box((0, -2.6, 0), (3.2, 4.6, 4), '#454a46', skip='dunf'); build('mole', P, ao=.6, lo=.42, budget=320, grade=qgrade)
def mole_end():
    P = Part('MoleEnd')
    for i in range(4):
        for j in range(4): P.box((-2.25+1.5*i, .35, -2.25+1.5*j), (1.46, 1.45, 1.46), sh('#6a6c68', rnd(.75, 1.15)), skip='d', wob=.05)
    for i in range(12): a = 2*pi*i/12; boulder(P, (cos(a)*3.2, rnd(-.7, -.1), sin(a)*3.2), (.95, .8, .95), seg=6, rings=3)
    P.box((0, -2.8, 0), (5.4, 5, 5.4), '#454a46', skip='du')
    P.bar((-2.4, .9, -2.4), (-2.3, 4.4, -2.4), .16, .16, IRON, up=ZU); P.bar((-3.0, 3.7, -2.4), (-1.6, 3.7, -2.4), .14, .16, IRON); P.bar((-2.6, 3.1, -2.4), (-2.0, 2.9, -2.4), .1, .12, IRON)     # skeivt kors mot sjøen
    for x, z in ((2.5, 1.2), (-2.5, 1.4)): P.torus((x, 1.1, z), .16, .04, RUST, axis='x', n=7, m=3)
    f = lamp_geo(P, 2.45, -2.45, 1.05, 2.9, -.10, (-.75, 0, -.35), n=5); build('mole_end', P, [('Lamp', f, None)], ao=.7, lo=.42, budget=750, grade=qgrade)

# ------------------------------------------------------------------ Flåtehamna: pålehus og flåter
KELP, KELP2 = '#4d4a28', '#6b5f30'; BOG = '#5f5644'; FISHY = '#c9d86a'
def thatch(P, W, D, ye, yr, over=.7, k='#5d5432', sag=.0, ridge=.35, ny=4, x0=0, z0=0):
    """bratt valmtak tekket med tare"""
    R = []
    for j in range(ny+1):
        q = j/ny; e = (1-q)**1.15; w, d = lerp(W*ridge/2, W/2+over, e), lerp(.06, D/2+over, e); y = lerp(ye-.35, yr, q); ring = []
        for x, z in ((-1, -1), (-.35, -1.06), (.35, -1.06), (1, -1), (1.05, 0), (1, 1), (.35, 1.06), (-.35, 1.06), (-1, 1), (-1.05, 0)): ring.append(V((x0+x*w+rnd(-.07, .07), y+rnd(-.09, .09)*(j < ny), z0+z*d+rnd(-.07, .07))))
        R.append(ring)
    P.loft(R, lambda p: mix(sh(k, rnd(.7, 1.15)), '#33401f', max(0, nz(p, 1.3))), cap0=False, jit=.12); P.quad(R[0], -UP, '#1f1b14')
    for i in range(18):     # frynser av tare
        a = R[0][i % 10].lerp(R[0][(i+1) % 10], rnd(0, 1)); P.spike(a+UP*.08, a-UP*rnd(.35, .95), .09, [sh(KELP, rnd(.7, 1.2)), KELP2], ao=False)
def stilts(P, W, D, y, nx=3, nz_=2, lo_=-1.2, r=.11):
    for i in range(nx):
        for j in range(nz_): x, z = lerp(-W/2, W/2, i/(nx-1)), lerp(-D/2, D/2, j/(nz_-1)); P.tube([(x*1.12+rnd(-.15, .15), lo_, z*1.12+rnd(-.15, .15)), (x+rnd(-.08, .08), y*.5, z), (x, y, z)], [r, r*1.05, r*.9], sh(BOG, rnd(.7, 1.1)), n=5, cap0=False)
    P.bar((-W/2, y*.75, -D/2), (W/2, y*.25, -D/2), .07, .1, sh(BOG, .8)); P.bar((W/2, y*.75, D/2), (-W/2, y*.25, D/2), .07, .1, sh(BOG, .8))
def ladder(P, x, z0, y, L, w=1.1, k=7):
    """bratt trapp fra plattform på z0 ned mot -Z"""
    for s in (-1, 1): P.bar((x+s*w/2, y, z0), (x+s*w/2, -.15, z0-L), .07, .16, BOG)
    for i in range(k): q = (i+.6)/k; P.box((x, y*(1-q), z0-L*q), (w, .07, .3), weather('#7d7358', .4))
def plankfloor(P, W, D, y, k, c='#75694f', z0=0, x0=0):
    for i in range(k): P.box((x0+(i+.5)/k*W-W/2, y, z0), (W/k*.96, .1, D+rnd(-.15, .15)), weather(c, .45), wob=.01)
def fishlamp(P, ce, s=1.0):
    """lykt av fiskeskinn: oppblåst, med pigger og hale"""
    ce = V(ce); P.blob(ce, (.17*s, .19*s, .2*s), [sh(FISHY, .5)]+[sh(FISHY, .7)]*6+[FISHY]*6+[sh(FISHY, .8)]*6+[sh(FISHY, .6)], seg=6, rings=4, mat=1, jit=0)
    for i in range(5): a = 2*pi*i/5; d = V((sin(a), rnd(-.3, .4), cos(a))); P.spike(ce+d*.15*s, ce+d*.28*s, .025*s, '#6b6a3a', ao=False)
    P.rope(ce+UP*.45*s, ce+UP*.17*s, .012, '#8c7a55', seg=1)
def stilt_a():
    P = Part('StiltA'); W, D, y = 5.2, 4.4, 2.3; Z = D/2; stilts(P, W+1.0, D+1.4, y); plankfloor(P, W+1.6, D+2.4, y, 9, z0=-.4)
    y0 = y+.05; ye = y+2.1; x = W/2
    for a, b, n in (((-x, 0, -Z), (x, 0, -Z), N_), ((-x, 0, Z), (x, 0, Z), S_), ((x, 0, -Z), (x, 0, Z), E_), ((-x, 0, -Z), (-x, 0, Z), W_)): wallv(P, a, b, y0, ye+.25, 8, n, '#6b5f48', .6, seg=1)
    thatch(P, W, D, ye, y+5.2); leaf(P, (.4, y0, -Z), XU, N_, .85, 1.6, '#8a7a4c', BOG); win(P, (-1.5, y+1.15, -Z), XU, N_, .6, .6, FISHY, nx=1, ny=1, trim=BOG); win(P, (x, y+1.15, 0), ZU, E_, .6, .6, sh(FISHY, .7), nx=1, ny=1, trim=BOG)
    ladder(P, .4, -Z-1.5, y, 2.4); fishlamp(P, (1.6, y+1.35, -Z-1.1), 1.3); fishlamp(P, (-2.4, y+1.5, -Z-.9), 1.0)
    crook(P, (.03, -.01), .1, 4, .14, 7); build('stilt_a', P, ao=1.0, lo=.38, ground=0, budget=1000, grade=ggrade(hi=2.0, amt=.5))
def stilt_b():       # to hytter i høyden, bro imellom
    P = Part('StiltB'); plankfloor(P, 7.6, 3.6, 1.7, 9, z0=-.3); stilts(P, 6.8, 3.0, 1.7, 4, 2)
    for x0, y, W, D, h in ((-1.7, 1.75, 3.2, 2.8, 3.0), (1.9, 3.1, 2.6, 2.6, 3.4)):
        a = len(P.v); x, Z = W/2, D/2
        for p, q, n in (((-x, 0, -Z), (x, 0, -Z), N_), ((-x, 0, Z), (x, 0, Z), S_), ((x, 0, -Z), (x, 0, Z), E_), ((-x, 0, -Z), (-x, 0, Z), W_)): wallv(P, p, q, y, y+2.1, 5, n, '#62573f', .6, seg=1)
        thatch(P, W, D, y+1.9, y+1.9+h, .55, ny=3, ridge=.12); leaf(P, (.2, y, -Z), XU, N_, .75, 1.5, '#7a6a44', BOG); win(P, (-1.0, y+1.05, -Z), XU, N_, .45, .5, FISHY, nx=1, ny=1, trim=BOG); P.warp(lambda p: p+V((x0, 0, 0)), a)
    for x in (.8, 3.0): 
        for z in (-1.1, 1.1): P.bar((x, 1.7, z), (x, 3.1, z), .12, .12, BOG, up=ZU)
    P.box((1.9, 3.06, -.35), (3.0, .1, 3.4), '#6b5f48'); ladder(P, -.6, -2.1, 1.7, 2.0); P.bar((.5, 1.75, -1.9), (1.3, 3.1, -1.7), .08, .12, BOG); fishlamp(P, (.3, 3.0, -1.9), 1.2)
    P.rope((-3.2, 3.4, -1.9), (3.4, 4.4, -1.9), .015, '#8c7a55', sag=.4)
    for i in range(5): fish(P, (-2.4+i*1.1, 3.25+.16*i-.3, -1.9), .55)
    crook(P, (-.03, .0), .1, 4, .12, 7); build('stilt_b', P, ao=1.0, lo=.38, ground=0, budget=1250, grade=ggrade(hi=2.0, amt=.5))
def stilt_hall():       # sangerhuset: langt, åpent, fullt av lys
    P = Part('StiltHall'); W, D, y = 10.0, 5.4, 1.5; Z = D/2; stilts(P, W+.6, D+1.6, y, 5, 2, r=.14); plankfloor(P, W+1.6, D+2.8, y, 12, z0=-.4); ye = y+2.4
    for a, b, n, k in (((-W/2, 0, Z), (W/2, 0, Z), S_, 12), ((W/2, 0, -Z), (W/2, 0, Z), E_, 6), ((-W/2, 0, -Z), (-W/2, 0, Z), W_, 6)): wallv(P, a, b, y+.05, ye, k, n, '#6b5a3e', .5, seg=1); wallv(P, V(a)*.98, V(b)*.98, y+.05, ye, 3, -n, '#5a4426', .1, seg=1, batten=0)
    for s in (-1, 1): wallv(P, (s*W/2, 0, -Z), (s*1.9, 0, -Z), y+.05, ye, 5, N_, '#6b5a3e', .5, seg=1); wallv(P, (s*W/2, 0, -Z+.1), (s*1.9, 0, -Z+.1), y+.05, ye, 2, S_, '#5a4426', .1, seg=1, batten=0); win(P, (s*3.4, y+1.25, -Z), XU, N_, 1.3, .8, FISHY, nx=3, ny=1, trim=BOG); P.bar((s*1.9, y, -Z), (s*1.9, ye, -Z), .2, .2, BOG, up=ZU)
    P.bar((-2, ye-.1, -Z), (2, ye-.1, -Z), .2, .24, BOG); thatch(P, W, D, ye, y+6.4, .8, ridge=.55, ny=5)
    P.box((0, y+.5, .6), (5.0, .1, .8), '#8a774f'); P.box((0, y+.3, .6), (4.4, .4, .3), '#4d4330')
    for i in range(6): fishlamp(P, (-3.9+1.55*i, y+1.9-.15*(i % 2), -Z-1.0 if i % 2 else .8), 1.15)
    ladder(P, 0, -Z-1.7, y, 1.7, 2.4, 5); crook(P, (.0, -.012), .25, 6, .14, 7); build('stilt_hall', P, ao=1.0, lo=.38, ground=0, budget=1700, grade=ggrade(hi=2.0, amt=.5))
def dive_hut():      # Ivers hus: hjelm, slange, pumpe
    P = Part('DiveHut'); W, D, y = 5.0, 4.2, 1.2; Z = D/2; x = W/2; stilts(P, W+.4, D+1.4, y); plankfloor(P, W+1.8, D+2.6, y, 8, z0=-.4)
    for a, b, n in (((-x, 0, -Z), (x, 0, -Z), N_), ((-x, 0, Z), (x, 0, Z), S_), ((x, 0, -Z), (x, 0, Z), E_), ((-x, 0, -Z), (-x, 0, Z), W_)): wallv(P, a, b, y+.05, y+2.2, 8, n, '#4f5a55', .6, seg=1)
    thatch(P, W, D, y+2.0, y+4.2, .6, ny=3); leaf(P, (.9, y+.05, -Z), XU, N_, .9, 1.7, '#3f3a30', BOG); win(P, (-1.2, y+1.15, -Z), XU, N_, .8, .6, AMBER, nx=2, ny=1, trim=BOG); ladder(P, .9, -Z-1.6, y, 1.5, 1.2, 4)
    c = V((-2.3, y+.05, -Z-1.0)); P.bar(c, c+UP*1.3, .1, .1, BOG, up=ZU); P.blob(c+UP*1.55, .3, '#9a7440', seg=8, rings=5, jit=.1); P.lathe(c+UP*1.2, [(.34, 0), (.3, .12)], '#8a6536', n=8)
    P.lathe(c+UP*1.57-ZU*.33, [(.13, -.03), (.13, .05)], '#c49a58', n=7, axis='z'); P.quad([c+UP*1.57-ZU*.37+V((sin(-a)*.1, cos(a)*.1, 0)) for a in [2*pi*i/6 for i in range(6)]], N_, '#0c1012', ao=False)
    P.tube([(-1.6, y+.12, -Z-.7), (-1.0, y+.12, -Z-1.4), (-.4, y+.12, -Z-.8), (-1.0, y+.14, -Z-.5), (-1.5, y+.16, -Z-1.1), (-3.2, y-.1, -Z-1.7), (-3.6, -.1, -Z-2.4)], .05, '#7a3f2c', n=4)
    fishlamp(P, (1.9, y+1.5, -Z-.9), 1.1); crook(P, (-.015, .01), .1, 4, .1, 6); build('dive_hut', P, ao=1.0, lo=.38, ground=0, budget=950, grade=ggrade(hi=1.4, amt=.5))
def raft():
    P = Part('Raft')
    for i in range(6): x = -1.2+.48*i; P.tube([(x+rnd(-.03, .03), .72, -2.0), (x, .74, 0), (x+rnd(-.03, .03), .72, 2.0)], .24, [sh(BOG, rnd(.7, 1.1)) for _ in range(3)], n=6)
    plankfloor(P, 2.6, 4.0, 1.03, 1); P.v[-8:] = P.v[-8:]
    for i in range(7): P.box((0, 1.04, -1.75+.58*i), (2.7+rnd(-.2, .2), .08, .5), weather('#7d7156', .5), wob=.015)
    for s in (-1, 1): P.lathe((s*1.0, .35, -1.2), [(.33, 0), (.36, .5), (.33, 1.0)], '#5a4a34', n=7, axis='z'); pile(P, s*1.45, 1.5, 1.7, .1, n=5)
    P.rope((-1.45, 1.6, 1.5), (-1.45, 1.6, -2.5), .025, '#8c7a55', sag=.3); build('raft', P, ao=.5, lo=.42, budget=480, grade=pgrade)
def raft_end():
    P = Part('RaftEnd')
    for i in range(10): x = -2.7+.6*i; P.tube([(x, .72, -3.0+rnd(-.2, .2)), (x, .72, 3.0+rnd(-.2, .2))], .28, sh(BOG, rnd(.7, 1.1)), n=6)
    for i in range(10): P.box((0, 1.04, -2.7+.6*i), (6+rnd(-.4, .2), .08, .53), weather('#7d7156', .5), wob=.015)
    for x in (-2.8, 2.8):
        for z in (-2.7, 2.7): pile(P, x, z, 2.0+rnd(-.3, .4), .12, n=5)
    P.bar((-2.8, 1, -2.7), (-2.9, 4.4, -2.7), .12, .12, BOG, up=ZU); P.rope((-2.9, 4.3, -2.7), (2.8, 2.2, -2.7), .02, '#8c7a55', sag=.4)
    for i in range(4): q = (i+.7)/4.4; fishlamp(P, V((-2.9, 4.3, -2.7)).lerp(V((2.8, 2.2, -2.7)), q)-UP*(.45+1.6*q*(1-q)), 1.2)
    build('raft_end', P, [('Lamp', (-.4, 2.9, -2.7), None)], ao=.6, lo=.42, budget=950, grade=pgrade)
def walkway():
    P = Part('Walkway')
    for i in range(8): P.box((0, 1.04, -1.75+.5*i), (1.3+rnd(-.1, .2), .07, .42), weather('#7d7156', .5), wob=.02)
    for s in (-1, 1): P.bar((s*.5, .95, -2), (s*.5, .95, 2), .1, .12, BOG); pile(P, s*.62, rnd(-1, 1), 1.0+rnd(0, .8), .08, (s*.2, 0), n=4)
    build('walkway', P, ao=.4, lo=.42, budget=260, grade=pgrade)
def fish_post():
    P = Part('FishPost'); P.tube([(0, -.6, 0), (.05, 1.4, 0), (-.02, 2.7, 0)], [.08, .07, .05], BOG, n=5, cap0=False); P.bar((-.02, 2.65, 0), (.65, 2.75, 0), .05, .05, BOG); fishlamp(P, (.55, 2.25, 0), 1.7); build('fish_post', P, ao=.3, lo=.5, ground=0, budget=150)
def kelp_man():         # flettet av tare. ansikt foran, ingenting bak.
    P = Part('KelpMan'); P.tube([(0, -.8, .05), (0, 2.4, .08)], [.07, .05], BOG, n=5, cap0=False); P.bar((-.85, 1.62, .04), (.85, 1.7, .04), .06, .06, BOG)
    k = lambda p: mix(sh(KELP, rnd(.7, 1.2)), KELP2, max(0, nz(p, 3)+.3)); P.lathe((0, 0, 0), [(.34, .55), (.3, .8), (.22, 1.1), (.33, 1.5), (.2, 1.75), (.12, 1.85)], k, n=7, jit=.15); P.blob((0, 2.1, 0), (.22, .28, .2), k, seg=7, rings=5, wob=.05, jit=.15)
    P.quad([V((sin(-2*pi*i/7)*.17, 2.1+cos(2*pi*i/7)*.22, -.215)) for i in range(7)], N_, '#a59a72')
    for s in (-1, 1): P.quad([V((s*.07+sin(-2*pi*i/5)*.04, 2.15+cos(2*pi*i/5)*.05, -.225)) for i in range(5)], N_, '#0d0d0a', ao=False)
    P.quad([(-.05, 1.94, -.225), (.05, 1.94, -.225), (.03, 2.02, -.225), (-.03, 2.02, -.225)], N_, '#0d0d0a', ao=False)
    for i in range(14): a = rnd(0, 2*pi); q = V((sin(a)*.33, rnd(.6, 1.6), cos(a)*.33)); P.spike(q, q-UP*rnd(.3, .7)+V((sin(a)*.12, 0, cos(a)*.12)), .06, [KELP, KELP2], ao=False)
    for s in (-1, 1):
        for i in range(4): q = V((s*(.35+.15*i), 1.66, .04)); P.spike(q, q-UP*rnd(.35, .8), .06, [KELP, KELP2], ao=False)
    build('kelp_man', P, ao=.4, lo=.42, ground=0, budget=330)

# ------------------------------------------------------------------ Kroghs vrak
def steel(c='#4a3a34', w=.6): return mix(sh(c, rnd(.75, 1.15)), RUST, w*rnd(0, 1))
def ship_hull(a, b): return Hull(44, [(0, .1), (.06, 1.5), (.2, 3.2), (.4, 3.8), (.75, 3.8), (.9, 3.3), (1, 2.2)], [(0, 9.0), (.2, 7.2), (.5, 6.3), (.8, 6.8), (1, 7.6)], [(0, -.5), (.08, -1.4), (.9, -1.4), (1, 1.6)], [(0, .1), (.2, .6), (.5, .95), (.8, .8), (1, .35)], [(0, 2.8), (.15, .8), (.3, 0), (.85, 0), (1, -2.6)])
def half_ship():
    P = Part('HalfShip'); H = ship_hull(0, 0); TS = [.50, .55, .60, .66, .72, .78, .84, .90, .95, 1.0]; VS = [0, .16, .32, .48, .64, .8, 1]; tear = {}
    for s in (-1, 1):
        for j in range(6): tear[(j, s)] = random.choice((0, 0, 1, 1, 2)) if j > 1 else 0
    H.strakes(P, TS, VS, lambda j, t, s: steel('#6b2f26' if j < 2 else '#33363a', .75), lap=.0, skip=lambda i, j, s: i < tear[(j, s)], inner=lambda j, t, s: steel('#33241d', .5), th=.12)
    P.quad([H.pt(1, v, s) for s, v in ((-1, 0), (-1, .5), (-1, 1), (1, 1), (1, .5), (1, 0))], S_, '#33363a', both='#241b17')
    for t in TS[:7]:
        for s in (-1, 1): P.tube([H.pt(t-.012, v, s, -.2) for v in (.03, .3, .6, 1.0)], .09, steel(), n=4, up=(0, 0, 1))
    zt = lambda t: -22+44*t; ez = lambda t, y, s: H.edge(t, y, s, .15)
    # golv, mellomdekk og hoveddekk
    for y, t0, c in ((.05, .5, '#54483a'), (3.2, .55, '#4a3f36'), (6.2, .60, '#5c4a3c')):
        for a, b in zip([t0, .7, .85], [.7, .85, 1.0]): P.quad([ez(a, y, -1), ez(a, y, 1), ez(b, y, 1), ez(b, y, -1)], UP, steel(c, .4), both='#241b17')
    # skott med dør og varme i
    z = zt(.72); x = 3.6; P.quad([H.edge(.72, y, s, .15) for s, y in ((-1, .05), (1, .05), (1, 1.6), (1, 3.2), (-1, 3.2), (-1, 1.6))], N_, '#4a3a32'); leaf(P, (.6, .05, z), XU, N_, 1.0, 2.0, '#6d4a36', IRON, lit=AMBER); win(P, (-1.8, 1.7, z), XU, N_, 1.1, .7, AMBER, nx=3, ny=1, trim=IRON)
    P.quad([H.edge(.72, y, s, .15) for s, y in ((-1, 3.2), (1, 3.2), (1, 6.2), (-1, 6.2))], N_, '#3d302a'); win(P, (1.4, 4.7, z), XU, N_, .8, .8, sh(AMBER, .8), trim=IRON)
    for i in range(3): barrel(P, -2.7+.75*i, .05, z-1.0, 1.0, c='#5a3a2a', n=6)
    P.box((2.4, .5, z-2.4), (1.0, .9, 2.4), '#5d503d', skip='d'); lantern(P, (1.0, 2.4, z-3.0), 1.8); P.rope((1.0, 3.2, z-3), (1.0, 2.7, z-3), .02, IRON, seg=1)
    for i in range(9): s = random.choice((-1, 1)); y = rnd(1, 5.6); q = H.pt(.5+rnd(0, .04), H.v_at(.5, y), s); P.spike(q, q+V((-s*rnd(.1, .8), rnd(-.4, .4), -rnd(.5, 1.3))), .22, steel(), n=3, ao=False)      # revne plater
    # overbygg
    def deckhouse(z0, z1, w, y0, y1, n, lit):
        c = '#8f8b7c'; zc = (z0+z1)/2; P.box((0, (y0+y1)/2, zc), (w, y1-y0, z1-z0), [mix(c, RUST, q) for q in (.5, .5, .4, .5, .1, .2, .1, .15)], skip='d'); P.box((0, y1+.06, zc), (w+.7, .12, z1-z0+.7), IRON)
        for s in (-1, 1):
            for i in range(n): P.lathe((s*w/2, (y0+y1)/2+.15, lerp(z0, z1, (i+.5)/n)), [(.26, -.05), (.26, .05)], '#8a7a50', n=7, axis='x'); q = V((s*(w/2+.055), (y0+y1)/2+.15, lerp(z0, z1, (i+.5)/n))); P.quad([q+V((0, cos(2*pi*k/7)*.2, sin(2*pi*k/7)*.2)) for k in range(7)], (s, 0, 0), AMBER if (i+(s > 0)) % lit == 0 else '#1a2226', mat=1 if (i+(s > 0)) % lit == 0 else 0, jit=0, ao=False)
    deckhouse(zt(.66), zt(.92), 5.4, 6.2, 8.6, 4, 2); deckhouse(zt(.68), zt(.80), 4.6, 8.7, 11.0, 2, 1)
    win(P, (0, 9.95, zt(.68)), XU, N_, 3.6, .9, AMBER, nx=5, ny=1, trim='#7a705e'); win(P, (-1.5, 7.4, zt(.66)), XU, N_, .8, .8, AMBER, trim='#7a705e'); leaf(P, (.8, 6.25, zt(.66)), XU, N_, .8, 1.8, '#5a3a2c', '#7a705e')
    P.lathe((0, 8.7, zt(.87)), [(1.15, 0), (1.15, 3.2), (1.15, 3.3), (1.15, 4.1), (1.22, 4.15), (1.22, 4.4), (.9, 4.4), (.9, 3.8)], ['#5a2a22', '#6b3228', '#a39c84', '#a39c84', '#26221f', '#1a1716', '#0d0b0a', '#0d0b0a'], n=9, cap0=False)
    P.tube([(1.6, 8.7, zt(.83)), (1.6, 10.2, zt(.83)), (1.6, 10.6, zt(.82))], [.25, .22, .42], '#7a705e', n=6)
    P.tube([(0, 6.2, zt(.62)), (.2, 13.5, zt(.62))], [.2, .12], '#5a4a3a', n=6, cap0=False); P.bar((0, 7.4, zt(.62)), (2.6, 11.8, zt(.52)), .16, .18, '#5a4a3a'); P.rope((2.6, 11.8, zt(.52)), (2.6, 3.2, zt(.52)), .025, '#6d6248', seg=1); P.box((2.6, 3.0, zt(.52)), (.5, .5, .5), RUST); P.rope((.2, 13.4, zt(.62)), (0, 11.4, zt(.72)), .02, IRON, seg=1); P.rope((.2, 13.4, zt(.62)), (2.6, 11.8, zt(.52)), .02, IRON, seg=1)
    for s in (-1, 1): H.strip(P, TS[2:], 1, .06, .08, .14, [steel() for _ in TS[2:]], s); P.quad([(x_*.05, .0, 0) for x_ in (0, 1, 1)], UP, IRON) if 0 else None
    # tau som holder det hele oppe, og hengende sjøgras
    for s in (-1, 1): P.rope(H.pt(.62, 1, s), (s*7.5, -.2, zt(.52)), .05, '#6d6248', seg=1)
    for i in range(12): s = random.choice((-1, 1)); q = H.pt(rnd(.6, .98), rnd(.5, 1), s, .05); P.spike(q, q-UP*rnd(.6, 1.8), .09, ['#2f3a2a', '#5c6240'], ao=False)
    P.warp(lambda p: V((p.x, p.y, p.z-11))); m = T((0, .25, 0)) @ RZ(-6) @ RX(-2.5); P.warp(lambda p: m @ p if p.y > .3 else p)
    build('half_ship', P, [('Smoke', m @ V((0, 13.2, zt(.87)-11)), None)], ao=1.8, lo=.32, ground=0, vs=.9, var=.16, budget=3000, grade=lambda p, n, c: mix(mix(c, RUST, .55*max(0, nz((p.x*1.4, p.y*.25, p.z*1.4), 1, 4))), '#3f4a34', .6*smooth(1.6, 0, p.y)))
def bow_half():      # den andre halvparten, på feil side av øya
    P = Part('BowHalf'); H = ship_hull(0, 0); TS = [0, .04, .1, .16, .22, .28, .34, .40]; VS = [0, .2, .4, .6, .8, 1]; tear = {(j, s): random.choice((0, 1, 1, 2)) for j in range(5) for s in (-1, 1)}
    H.strakes(P, TS, VS, lambda j, t, s: steel('#6b2f26' if j < 2 else '#33363a', .85), lap=0, skip=lambda i, j, s: i > 6-tear[(j, s)], inner=lambda j, t, s: steel('#33241d', .5), th=.12); H.stem(P, 0, [0, .3, .6, 1.05], .3, .2, IRON)
    for t in TS[2:]:
        for s in (-1, 1): P.tube([H.pt(t, v, s, -.2) for v in (.03, .3, .6, 1.0)], .1, steel(), n=4, up=(0, 0, 1))
    P.quad([H.edge(.05, 6.8, -1, .1), H.edge(.05, 6.8, 1, .1), H.edge(.3, 5.8, 1, .1), H.edge(.3, 5.8, -1, .1)], UP, steel('#5c4a3c'), both='#241b17')
    for s in (-1, 1): q = H.pt(.09, .72, s, .08); P.torus(q, .35, .1, IRON, axis='x', n=7, m=3); P.bar(q, q-UP*1.6, .14, .14, RUST); P.bar(q-UP*1.6-ZU*.6, q-UP*1.6+ZU*.6, .14, .16, RUST)
    from pr_boats import hulltext
    hulltext(P, H, 'FORT', .10, .80, .012, .03, '#a8a493')
    m = T((0, -2.2, 0)) @ RX(24) @ RZ(9); P.warp(lambda p: m @ (p+V((0, 0, 12)))); build('bow_half', P, ao=1.6, lo=.34, ground=0, vs=.9, var=.16, budget=1500, grade=lambda p, n, c: mix(mix(c, RUST, .55*max(0, nz((p.x*1.4, p.y*.25, p.z*1.4), 1, 4))), '#3f4a34', .5*smooth(2, 0, p.y)))
def boiler_house():
    P = Part('BoilerHouse'); r = 2.0; P.lathe((0, 1.75, 0), [(r*.55, -4.3), (r*.95, -3.9), (r, -3.7), (r, -1.2), (r, 1.2), (r, 3.6), (r*.95, 3.8), (r*.55, 4.2)], [sh('#4a3c36', f) for f in (.7, .8, .95, 1.1, .9, 1.05, .9, .7)], n=12, axis='x', jit=.12)
    for x in (-2.4, 0, 2.4): P.lathe((x, 1.75, 0), [(r+.05, -.12), (r+.05, .12)], sh(RUST, .8), n=12, axis='x', cap0=False, cap1=False)
    P.box((0, 1.25, -r-.15), (1.7, 2.6, .9), '#5a4a40', skip='d'); leaf(P, (0, .05, -r-.6), XU, N_, 1.0, 2.0, '#6d4a36', IRON, lit=AMBER)
    for x in (-2.3, 2.3): P.lathe((x, 1.9, -r*.99), [(.42, -.12), (.42, .06)], '#8a7a50', n=9, axis='z'); q = V((x, 1.9, -r-.13)); P.quad([q+V((-sin(2*pi*k/9)*.33, cos(2*pi*k/9)*.33, 0)) for k in range(9)], N_, AMBER, mat=1, jit=0)
    P.lathe((2.2, 3.4, 0), [(.32, 0), (.32, 2.6), (.42, 2.62), (.42, 2.75)], ['#3a302a', '#4a3a30', '#1c1816', '#1c1816'], n=7, cap0=False); P.bar((.9, 3.5, .2), (2.2, 5.2, 0), .05, .05, IRON)
    for i in range(6): P.box((-3.2+1.3*i, .1, .2), (.3, .5, 3.6), '#4d443a', skip='d')
    build('boiler_house', P, [('Smoke', (2.2, 6.2, 0), None)], ao=1.0, lo=.4, ground=0, budget=650, grade=lambda p, n, c: mix(ggrade()(p, n, c), RUST, .6*max(0, nz((p.x*1.5, p.y*.4, p.z*1.5), 1, 3))))
def scrap_pile():
    P = Part('ScrapPile')
    for i in range(12): a = rnd(0, 6.28); r = rnd(.2, 1.5); P.box((cos(a)*r, .2+(1.5-r)*.5*rnd(.5, 1), sin(a)*r), (rnd(.5, 1.5), .05, rnd(.4, 1.1)), steel(w=1), rot=RY(rnd(0, 180)) @ RX(rnd(-35, 35)) @ RZ(rnd(-30, 30)))
    for i in range(4): a = rnd(0, 6.28); P.tube([(cos(a)*.3, .1, sin(a)*.3), (cos(a)*1.3, rnd(.8, 1.8), sin(a)*1.3)], .09, steel(w=1), n=5)
    P.torus((1.1, .5, -.9), .5, .1, RUST, axis='z', n=9, m=4); P.lathe((-1.0, .3, -1.0), [(.35, -.5), (.35, .5)], '#5a3a2a', n=7, axis='x'); build('scrap_pile', P, ao=.5, lo=.4, ground=0, budget=360)
def pier_rust():
    P = Part('PierRust')
    for i in range(3): P.box((rnd(-.06, .06), 1.03, -1.33+1.33*i), (2.8+rnd(-.2, .2), .08, 1.4), steel('#5a4a42', .9), rot=RZ(rnd(-1.5, 1.5)))
    for s in (-1, 1): P.box((s*1.0, .9, 0), (.16, .2, 4.0), IRON, skip='u'); P.tube([(s*1.1, -5, .6), (s*1.1, 1.0, .6)], .14, RUST, n=6, cap0=False); P.lathe((s*.8, .4, -1.0), [(.34, -.55), (.36, 0), (.34, .55)], ['#5a3a2a', RUST, '#5a3a2a'], n=8, axis='z')
    for z in (-1.8, 0, 1.8): P.tube([(1.38, 1.05, z), (1.38, 2.0, z)], .03, '#7a705e', n=3, cap0=False)
    for y in (1.55, 2.0): P.tube([(1.38, y, -2), (1.4, y-.06, 0), (1.38, y, 2)], .025, '#7a705e', n=3, cap0=False, cap1=False)
    build('pier_rust', P, ao=.6, lo=.4, budget=280, grade=pgrade)
def pier_rust_end():
    P = Part('PierRustEnd')
    for i in range(3):
        for j in range(2): P.box((-1.5+3*j, 1.02+.02*((i+j) % 2), -2+2*i), (3.1, .08, 2.1), steel('#5a4a42', .9), rot=RZ(rnd(-1, 1)))
    for x in (-2.6, 2.6):
        for z in (-2.6, 2.6): P.tube([(x, -5, z), (x, 1.3, z)], .18, RUST, n=6)
        P.box((x, .85, 0), (.2, .26, 5.9), IRON, skip='u')
    # skipsror som pullert, båtkran av en davit
    P.torus((-2.3, 1.75, -2.5), .55, .06, '#6a5234', axis='z', n=10, m=4)
    for i in range(4): a = pi*i/4; P.bar((-2.3-cos(a)*.75, 1.75-sin(a)*.75, -2.5), (-2.3+cos(a)*.75, 1.75+sin(a)*.75, -2.5), .05, .06, '#6a5234', up=ZU)
    P.tube([(-2.5, 1.0, 1.8), (-2.5, 3.2, 1.8), (-2.9, 4.1, 1.8), (-3.8, 4.3, 1.8)], .1, '#7a705e', n=5); P.rope((-3.8, 4.3, 1.8), (-3.8, 1.8, 1.8), .02, '#8c7a55', seg=1); P.lathe((-3.8, 1.5, 1.8), [(.2, 0), (.2, .3)], RUST, n=6)
    f = lamp_geo(P, 2.45, -2.45, 1.05, 2.7, .12, (-.75, 0, -.35), n=5); build('pier_rust_end', P, [('Lamp', f, None)], ao=.7, lo=.4, budget=600, grade=pgrade)

# ------------------------------------------------------------------ Nullkaia: målestasjonen
WH, BK_ = '#b5b8b4', '#22272a'
def hip(P, W, D, ye, yr, c='#33393c', o=.35, ridge=0):
    e = [V((x*(W/2+o), ye, z*(D/2+o))) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; a, b = V((-ridge/2, yr, 0)), V((ridge/2, yr, 0))
    for f, n in (([e[0], e[1], b, a], (0, 1, -1)), ([e[2], e[3], a, b], (0, 1, 1)), ([e[1], e[2], b], (1, 1, 0)), ([e[3], e[0], a], (-1, 1, 0))): P.quad(f if ridge or len(f) == 3 else f[:3], n, [sh(c, .8)]*2+[c]*(len(f if ridge or len(f) == 3 else f[:3])-2), jit=.03)
    P.quad(e, -UP, sh(c, .5)); P.box((0, ye-.06, 0), (W+2*o, .14, D+2*o), '#8d918e', skip='u')
def plain(P, W, D, y0, y1, c=WH, k=3):
    X, Z = W/2, D/2
    for a, b, n in (((-X, 0, -Z), (X, 0, -Z), N_), ((-X, 0, Z), (X, 0, Z), S_), ((X, 0, -Z), (X, 0, Z), E_), ((-X, 0, -Z), (-X, 0, Z), W_)):
        a, b = V(a), V(b); P.grid([[a.lerp(b, i/k)+UP*y for i in range(k+1)] for y in (y0, (y0*3+y1)/4, y1)], c, n, jit=.02)
def sgrade(p, n, c): return mix(c, '#7d827c', .35*max(0, nz((p.x*2, p.y*.2, p.z*2), 1, 6))+.25*smooth(.8, 0, p.y))
def station_main():
    P = Part('StationMain'); W, D, y0, y1 = 11.0, 6.4, .5, 4.2; Z = D/2; P.box((0, -.5, 0), (W+.4, 2.0, D+.4), '#6f7371', skip='d'); plain(P, W, D, y0, y1); hip(P, W, D, y1, 6.6, ridge=5.0)
    for x in (-4.4, -2.8, 2.8, 4.4): win(P, (x, 2.3, -Z), XU, N_, .8, 1.7, '#dfe6d2', nx=2, ny=4, trim=BK_, t=.06, jit=.0); win(P, (x, 2.3, Z), XU, S_, .8, 1.7, None, nx=2, ny=4, trim=BK_, t=.06)
    leaf(P, (0, y0, -Z), XU, N_, 1.3, 2.3, BK_, BK_, lit='#dfe6d2'); steps(P, (0, 0, -Z-.2), XU, N_, 2.4, y0)
    # skiva som viser dybden, ikke klokka
    P.box((0, 5.4, -Z+.4), (2.8, 2.8, .8), WH, skip='d'); q = V((0, 5.4, -Z-.02)); P.quad([q+V((-sin(2*pi*i/16)*1.2, cos(2*pi*i/16)*1.2, 0)) for i in range(16)], N_, '#dfe6d2', mat=1, jit=0)
    for i in range(12): a = 2*pi*i/12; d = V((sin(a), cos(a), 0)); P.bar(q+d*.92-ZU*.02, q+d*1.12-ZU*.02, .06, .02, BK_, up=ZU, ao=False)
    d = V((.3, -.95, 0)); P.bar(q-d*.2-ZU*.05, q+d*.85-ZU*.05, .09, .03, '#7a2a22', up=ZU, ao=False)
    text(P, 'DYBDEKOMPANIET', (0, 3.72, -Z-.03), W_, .42, BK_, N_, w=.15)
    for s in (-1, 1): ruler(P, (s*(W/2-.25), 0, -Z), -XU, N_, .4, .5, 4.0)
    build('station_main', P, ao=1.0, lo=.5, ground=0, var=.04, budget=1100, grade=sgrade)
def station_house():
    P = Part('StationHouse'); W = 6.0; y0, y1 = .5, 3.7; Z = W/2; P.box((0, -.5, 0), (W+.4, 2.0, W+.4), '#6f7371', skip='d'); plain(P, W, W, y0, y1); hip(P, W, W, y1, 6.2)
    leaf(P, (0, y0, -Z), XU, N_, 1.0, 2.1, BK_, BK_); steps(P, (0, 0, -Z-.2), XU, N_, 1.6, y0)
    for x in (-2, 2): win(P, (x, 2.2, -Z), XU, N_, .8, 1.5, '#dfe6d2', nx=2, ny=3, trim=BK_, t=.06, jit=0); win(P, (x, 2.2, Z), XU, S_, .8, 1.5, None, nx=2, ny=3, trim=BK_, t=.06)
    for s in (-1, 1): win(P, (s*Z, 2.2, 0), ZU, (s, 0, 0), .8, 1.5, '#dfe6d2', nx=2, ny=3, trim=BK_, t=.06, jit=0)
    P.box((0, 6.3, 0), (.5, 1.0, .5), '#8d918e'); ruler(P, (-Z+.25, 0, -Z), -XU, N_, .4, .5, 3.5); build('station_house', P, ao=1.0, lo=.5, ground=0, var=.04, budget=600, grade=sgrade)
def tide_tower():
    P = Part('TideTower'); w = 3.0; H = 12.0; P.box((0, -.4, 0), (4.4, 2.0, 4.4), '#6f7371', skip='d'); B = lambda y, k: [V((x*k, y, z*k)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P.loft([B(.6, 1.5), B(4, 1.4), B(8, 1.3), B(H, 1.2)], WH, cap0=False, jit=.02); leaf(P, (0, .6, -1.5), XU, N_, .9, 2.0, BK_, BK_)
    for n, u in ((N_, -XU), (S_, XU), (E_, -ZU), (W_, ZU)):
        for i in range(10):
            y = 1.5+i if n is N_ else .6+i+.9; r = lerp(1.5, 1.2, (y+.25-.6)/(H-.6))+.03; ce = n*r+UP*y; P.quad([ce+u*x+UP*q for x, q in ((-.95, 0), (-.25, 0), (-.25, .5), (-.95, .5))], n, BK_, jit=0, ao=False)
            if n in (N_, S_) and i > 1: text(P, str(11-i), ce+u*.45+UP*.3, u, .62, BK_, n, w=.15)
    P.box((0, H+.1, 0), (3.6, .25, 3.6), '#8d918e'); P.box((0, H+.7, 0), (2.0, 1.0, 2.0), BK_, skip='d')
    P.lathe((0, H+1.9, 0), [(.2, -.7), (.65, 0), (.2, .7)], ['#a9b8a0', '#f2f6e2', '#a9b8a0'], n=8, mat=1, jit=0)
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.bar((x*.95, H+1.1, z*.95), (x*.95, H+2.8, z*.95), .08, .08, BK_, up=ZU); P.tube([(x*1.7, H+.2, z*1.7), (x*1.7, H+1.2, z*1.7)], .03, BK_, n=3)
    for y in (.7, 1.2):
        for a, b in zip(B(H+y, 1.7), B(H+y, 1.7)[1:]+B(H+y, 1.7)[:1]): P.tube([a, b], .025, BK_, n=3, cap0=False, cap1=False)
    a = len(P.v); hip(P, 2.0, 2.0, H+2.9, H+3.9, o=.3); build('tide_tower', P, [('Beam', (0, H+1.9, 0), None)], ao=1.0, lo=.5, ground=0, var=.04, budget=900, grade=sgrade)
def radio_mast():
    P = Part('RadioMast'); H = 24; k = '#5a5f60'; R = lambda y: lerp(.75, .18, y/H); pt = lambda i, y: V((sin(2*pi*i/3)*R(y), y, cos(2*pi*i/3)*R(y)))
    for i in range(3): P.tube([pt(i, -.6), pt(i, H)], .055, k, n=3, cap0=False)
    n = 11
    for j in range(n):
        for i in range(3): P.tube([pt(i, H*j/n), pt((i+1) % 3, H*(j+1)/n)], .03, k, n=3, cap0=False, cap1=False)
    for i in range(3):
        a = 2*pi*i/3+.5
        for y in (H*.6, H*.95): P.rope((0, y, 0), (sin(a)*9, -.3, cos(a)*9), .02, '#3a3f40', seg=1, ao=False)
    P.blob((0, H+.25, 0), .2, '#ff5a3a', seg=6, rings=4, mat=1, jit=0); build('radio_mast', P, ao=.3, lo=.6, ground=0, budget=450)
def survey_post():
    P = Part('SurveyPost'); P.box((0, .45, 0), (.14, 1.5, .14), WH, skip='d'); P.box((0, 1.24, 0), (.17, .16, .17), '#7a2a22'); 
    for y in (.35, .75): P.box((0, y, 0), (.145, .2, .145), BK_, skip='du', jit=0)
    build('survey_post', P, ao=.2, lo=.6, ground=0, var=.04, budget=60)
def quay_white():
    P = Part('QuayWhite'); P.box((0, .55, 0), (3.0, 1.06, 4.0), '#a3a7a2', skip='dnf', jit=.02); P.box((0, -2.5, 0), (2.8, 5, 4), '#6f7371', skip='dunf')
    for s in (-1, 1): ruler(P, (s*1.5, 0, 0), ZU*s, (s, 0, 0), .5, -1.0, 1.0); P.quad([(s*1.35-.05, 1.085, -2), (s*1.35+.05, 1.085, -2), (s*1.35+.05, 1.085, 2), (s*1.35-.05, 1.085, 2)], UP, BK_, jit=0, ao=False)
    for i in range(4): P.quad([(x*(.35 if i else .8), 1.085, -2+i+z) for x, z in ((-1, -.03), (1, -.03), (1, .03), (-1, .03))], UP, BK_, jit=0, ao=False)
    build('quay_white', P, ao=.4, lo=.6, var=.05, budget=80, grade=qgrade)
def quay_white_end():
    P = Part('QuayWhiteEnd'); P.box((0, .55, 0), (6, 1.06, 6), '#a3a7a2', skip='d', jit=.02); P.box((0, -2.5, 0), (5.8, 5, 5.8), '#6f7371', skip='du')
    for n, u in ((N_, -XU), (E_, -ZU), (W_, ZU)):
        for i in range(3): ruler(P, n*3+u*(-1.8+1.8*i), u, n, .6, -1.0, 1.0)
    q = V((0, 1.09, 0))
    for i in range(16): a, b = 2*pi*i/16, 2*pi*(i+1)/16; P.quad([q+V((sin(t)*r, 0, cos(t)*r)) for t, r in ((a, 1.5), (b, 1.5), (b, 1.62), (a, 1.62))], UP, BK_, jit=0, ao=False)
    P.quad([q+V(p) for p in ((-.2, 0, 0), (0, 0, -1.4), (.2, 0, 0))], UP, '#7a2a22', ao=False); P.quad([q+V(p) for p in ((-.2, 0, 0), (0, 0, 1.4), (.2, 0, 0))], UP, BK_, ao=False)
    for x, z in ((-2.6, -2.6), (2.6, 1.6), (-2.6, 1.6)): P.lathe((x, 1.08, z), [(.15, 0), (.15, .45), (.2, .5)], BK_, n=8, cap0=False)
    P.box((-2.3, 2.0, 0), (.5, 1.9, .5), WH, skip='d'); win(P, (-2.05, 2.4, 0), ZU, E_, .3, .5, '#dfe6d2', nx=1, ny=1, trim=BK_, t=.04)
    P.bar((2.6, 1, -2.6), (2.6, 4.4, -2.6), .12, .12, BK_, up=ZU); P.bar((2.6, 4.35, -2.6), (1.9, 4.35, -2.6), .08, .08, BK_); f = V((1.95, 4.0, -2.6)); lantern(P, f, 1.4, glow='#e6efda', frame=BK_)
    build('quay_white_end', P, [('Lamp', f, None)], ao=.5, lo=.55, var=.05, budget=480, grade=qgrade)

# ------------------------------------------------------------------ Vardhamna: røde buer på pæler, hjell
def rorbu():         # står i sjøen, gavl og trapp mot -Z
    P = Part('Rorbu'); P.M = RY(90); W, D, y0, ye, yr = 7.0, 4.6, 1.2, 3.7, 5.7; c = '#84291f'; tr = '#c3beae'; X = W/2; shell(P, W, D, y0, ye, yr, c, .3, nx=14, nz_=10, corner=tr); roof(P, W, D, ye, yr, 'slate', rows=3, segs=5, over=.3, ox=.3, c='#45484a', barge=tr)
    plankfloor(P, W+2.6, D+.6, y0-.08, 10, x0=1.0)
    for x in (-3.2, 0, 3.2, 4.6):
        for z in (-2.1, 2.1): P.tube([(x*1.02, -5, z*1.08), (x, y0-.1, z)], .13, PILE_, n=5, cap0=False, cap1=False)
    leaf(P, (X, y0, .9), ZU, E_, .9, 1.9, '#2f4a44', tr, lit=AMBER); win(P, (X, 2.5, -.9), ZU, E_, .9, .9, AMBER, trim=tr); win(P, (X, 4.5, 0), ZU, E_, .5, .6, sh(AMBER, .8), trim=tr)
    for s in (-1, 1):
        for x in (-1.9, 1.3): win(P, (x, 2.5, s*D/2), XU, (0, 0, s), .8, .9, AMBER if x > 0 else sh(AMBER, .85), trim=tr)
    win(P, (-X, 2.5, 0), ZU, W_, 1.0, .9, AMBER, trim=tr); chimney(P, -1.2, .3, 5.2, 6.7, .5)
    for i in range(4): P.blob((X+.15, 3.2-.28*i, 1.85+.12*(i % 2)), .13, ['#b0894a', '#7d8a86', '#8f4a34', '#a7a08a'][i], seg=5, rings=3)
    crook(P, (.008, .006), .12, 4, .05, 5.6, ax='z'); build('rorbu', P, ao=1.0, lo=.4, budget=1150, grade=lambda p, n, c: pgrade(p, n, c) if p.y < 1 else c)
PILE_ = '#4a4338'
def hjell():         # stor A-hjell full av fisk
    P = Part('Hjell'); k = '#7d7360'; L = 10
    for i in range(5):
        x = -L/2+L*i/4
        for s in (-1, 1): P.tube([(x, -.4, s*2.6), (x+rnd(-.05, .05), 5.0, -s*.25)], [.09, .06], sh(k, rnd(.75, 1.1)), n=4, cap0=False)
        if i < 4: P.tube([(x, .4, -2.3), (x+L/4, 3.9, -.6)], .05, sh(k, .8), n=4, cap0=False, cap1=False)
    for j in range(4):
        y = 1.7+.8*j; z = 2.6*(1-(y+.4)/5.4)*1.08
        for s in ((-1, 1) if j < 3 else (1,)):
            P.tube([(-L/2-.4, y, s*z), (L/2+.4, y+rnd(-.05, .05), s*z)], .045, sh(k, 1.05), n=4)
            for i in range(15):
                if random.random() < .9: fish2(P, (-L/2+.4+i*.66+rnd(-.12, .12), y, s*z), rnd(.65, .9))
    build('hjell', P, ao=.6, lo=.42, ground=0, budget=1050, grade=ggrade(hi=.8))
def fish2(P, p, L):
    p = V(p); a = rnd(-1.1, 1.1); u = V((cos(a), 0, sin(a))); k = sh('#b0a27e', rnd(.7, 1.1)); w = u.cross(UP)
    P.quad([p, p-UP*L*.35+u*.13, p-UP*L, p-UP*L*.35-u*.13], w, [k, sh(k, .85), sh(k, .55), sh(k, .85)], both=sh(k, .7), ao=False)
def flagpole():
    P = Part('Flagpole'); P.tube([(0, -.5, 0), (.05, 9, 0)], [.1, .05], '#c3beae', n=6, cap0=False); P.blob((.05, 9.1, 0), .12, '#9a7f40', seg=5, rings=3)
    G = [[V((.08+.55*i, y+.12*sin(i*1.3), .16*sin(i*1.7+y))) for i in range(5)] for y in (8.7, 8.1, 7.5)]; P.grid(G, lambda p: mix('#7a2a24', '#a9a698', smooth(.0, .3, abs(p.y-8.1)-.1)), N_, both=True); boulder(P, (0, 0, 0), (.5, .3, .5), seg=6, rings=3); build('flagpole', P, ao=.3, lo=.5, ground=0, budget=120)

# ------------------------------------------------------------------ Umåløya: et hus som er bare et hus
def summer_house():
    P = Part('SummerHouse'); W, D, y0, ye, yr = 7.4, 5.4, .5, 3.2, 5.7; Z = D/2; c = '#c9c6b4'; tr = '#7d9a86'
    base(P, W, D, y0); shell(P, W, D, y0, ye, yr, c, .1, 'h', nx=8, corner=tr); roof(P, W, D, ye, yr, 'turf', rows=4, segs=7, over=.45, th=.16, barge=tr, fringe=1.4)
    leaf(P, (0, y0, -Z), XU, N_, 1.0, 2.0, '#4f7a86', tr); steps(P, (0, 0, -Z-.12), XU, N_, 1.8, y0)
    for x in (-2.3, 2.3): win(P, (x, 1.9, -Z), XU, N_, 1.1, 1.2, '#ffd27a', trim=tr, nx=2, ny=3); P.box((x, 1.15, -Z-.2), (1.4, .22, .3), '#6b5138')
    for x in (-2.3, 2.3):
        for i in range(7): q = V((x-.6+.2*i, 1.3+rnd(0, .1), -Z-.2)); P.lathe(q, [(0, -.08), (.09, .03), (0, .1)], random.choice(['#c25a4a', '#d8b24a', '#d6d0c0', '#8a6aa0']), n=4)
    for s in (-1, 1): win(P, (s*W/2, 1.9, 0), ZU, (s, 0, 0), .9, 1.1, '#ffd27a', trim=tr); win(P, (s*W/2, 4.1, 0), ZU, (s, 0, 0), .6, .7, '#ffd27a', trim=tr)
    chimney(P, 1.4, .2, 5.0, 6.8, .6); P.box((2.6, .45, -Z-1.0), (1.8, .08, .4), '#8a7a5c')
    for x in (1.9, 3.3): P.box((x, .2, -Z-1.0), (.08, .5, .36), '#75664c', skip='u')
    build('summer_house', P, ao=1.0, lo=.45, ground=0, budget=1200, sat=1.05)
JOBS = {f.__name__: f for f in (cannery, row_house, tin_shed, quay_rail, quay_rail_end, rail_track, rail_cart, tin_stack, stone_cottage, parsonage, lychgate, bell_frame, short_grave, mole, mole_end,
    stilt_a, stilt_b, stilt_hall, dive_hut, raft, raft_end, walkway, fish_post, kelp_man, half_ship, bow_half, boiler_house, scrap_pile, pier_rust, pier_rust_end,
    station_main, station_house, tide_tower, radio_mast, survey_post, quay_white, quay_white_end, rorbu, hjell, flagpole, summer_house)}
