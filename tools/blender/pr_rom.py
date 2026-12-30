"""Rommene man kan gå inn i. Hvert rom er én modell: rom_<id>.glb.
Origo er golvet ved inngangen, og rommet går innover mot -Z.
Deler: Rom (synlig og med kollisjon), Pynt (bare synlig), Vindu (lys utenfra, farges etter klokka),
Koll (bare kollisjon: ramper og sperrer), og løse deler som spillet flytter eller skjuler."""
from kit_props import *
from pr_buildings import N_, S_, E_, W_, XU, ZU, barrel, crate, fish
from contextlib import contextmanager
JOBS = {}
def job(f): JOBS['rom_'+f.__name__] = f; return f
W1, W2, W3 = '#6b5540', '#8a7050', '#54412f'      # treverk
IRON, BRASS, PAPER, WAX = '#3a3838', '#a8843c', '#cbbd97', '#d9cda4'

@contextmanager
def ved(P, x, y, z, r=0, s=1):
    o = P.M; P.M = o @ T((x, y, z)) @ RY(r) @ Matrix.Scale(s, 4); yield; P.M = o
def ut(name, parts, tak=14000, **k):
    build('rom_'+name, parts, **dict(dict(ao=1.1, lo=.26, rays=26, var=.16, vs=2.5, budget=tak), **k))
def ny(): return Part('Rom'), Part('Pynt'), Part('Vindu')

# ---------------------------------------------------------------- skall
def golv(P, x0, x1, z0, z1, c=W1, w=.24, y=0, amt=.35):
    n = max(1, round((x1-x0)/w)); m = max(1, round((z1-z0)/1.1))
    for i in range(n):
        a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n); k = weather(c, amt); d = rnd(0, 1)
        for j in range(m):
            q = sh(k, .82) if (j+int(d*3)) % 3 == 0 else k; za, zb = lerp(z0, z1, j/m), lerp(z0, z1, (j+1)/m)
            P.quad([(a, y, za), (b, y, za), (b, y, zb), (a, y, zb)], UP, q, jit=.07)
        P.quad([(a, y+.004, z0), (a+.018, y+.004, z0), (a+.018, y+.004, z1), (a, y+.004, z1)], UP, sh(c, .28), ao=False)
def heller(P, x0, x1, z0, z1, c='#6a6660', s=.9, y=0):
    n, m = max(1, round((x1-x0)/s)), max(1, round((z1-z0)/s))
    for i in range(n):
        for j in range(m):
            a, b, e, f = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n), lerp(z0, z1, j/m), lerp(z0, z1, (j+1)/m)
            P.quad([(a, y, e), (b, y, e), (b, y, f), (a, y, f)], UP, sh(c, .35), ao=False); g = .022
            P.quad([(a+g, y+.006, e+g), (b-g, y+.006, e+g), (b-g, y+.006, f-g), (a+g, y+.006, f-g)], UP, sh(c, rnd(.7, 1.12)))
def himling(P, x0, x1, z0, z1, h, c=W3, bj=1.6, bh=.24, langs=False):
    n = max(1, round((x1-x0)/.45)); m = max(1, round((z1-z0)/1.6))
    for i in range(n):
        k = weather(c, .3); a, b = lerp(x0, x1, i/n), lerp(x0, x1, (i+1)/n)
        for j in range(m): P.quad([(a, h, lerp(z0, z1, j/m)), (b, h, lerp(z0, z1, j/m)), (b, h, lerp(z0, z1, (j+1)/m)), (a, h, lerp(z0, z1, (j+1)/m))], -UP, k, jit=.1)
    if bj and not langs:
        q = max(1, round((z1-z0)/bj))
        for j in range(q): z = lerp(z0, z1, (j+.5)/q); P.bar((x0, h-bh/2+rnd(-.02, .02), z), (x1, h-bh/2+rnd(-.02, .02), z), .2, bh, sh(c, rnd(.6, .85)), skip_ends=True)
def panel(P, a, b, y0, top, nrm, c, amt=.35):
    """stående bord med list over skjøten, uten overlapp (overlapp blir svarte striper når skyggen bakes inne)"""
    a, b, nrm = V(a), V(b), V(nrm); L = (b-a).length; n = max(1, round(L/.3)); t = top if callable(top) else (lambda s: top); u = (b-a)/L
    for i in range(n):
        s0, s1 = i/n, (i+1)/n; k = sh(weather(c, amt), rnd(.78, 1.12)); p, q = a.lerp(b, s0), a.lerp(b, s1); m = 3 if t(s0)-y0 > 1.2 else 1
        for j in range(m): P.quad([p+UP*(lerp(y0, t(s0), j/m)-p.y), q+UP*(lerp(y0, t(s1), j/m)-q.y), q+UP*(lerp(y0, t(s1), (j+1)/m)-q.y), p+UP*(lerp(y0, t(s0), (j+1)/m)-p.y)], nrm, k, jit=.06)
        if i:
            for w, o, f in ((.034, .008, .34), (.019, .016, .92)):
                g = [p+u*x+nrm*o for x in (-w, w)]; P.quad([V((g[0].x, y0, g[0].z)), V((g[1].x, y0, g[1].z)), V((g[1].x, t(s0), g[1].z)), V((g[0].x, t(s0), g[0].z))], nrm, sh(k, f), ao=f > .5)
def vegg(P, a, b, h, nrm, c, kind='v', y0=0, amt=.35, list_=True):
    a, b = V(a), V(b); L = (b-a).length
    if L < .05: return
    if kind == 'v': panel(P, a, b, y0, h, nrm, c, amt)
    elif kind == 'h': wallh(P, a, b, y0, h, max(1, round((h-y0)/.24)), nrm, c, amt, split=L > 2.5)
    elif kind == 's': stones(P, a, b, y0, h, max(1, round(L/.62)), max(1, round((h-y0)/.42)), nrm, c, bulge=.06)
    elif kind == 'p':      # pusset mur eller malt plate
        n, m = max(1, round(L/.9)), max(1, round((h-y0)/.8))
        for i in range(n):
            for j in range(m): P.quad([a.lerp(b, u/n)+UP*lerp(y0, h, v/m) for u, v in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))], nrm, sh(c, rnd(.9, 1.05)))
    if list_: P.bar(a+V(nrm)*.03+UP*(y0+.09), b+V(nrm)*.03+UP*(y0+.09), .05, .18, sh(c, .5), skip_ends=True)
def rom4(P, x0, x1, z0, z1, h, c, kind='v', only='nsew', **k):
    q = dict(n=((x0, 0, z0), (x1, 0, z0), S_), s=((x0, 0, z1), (x1, 0, z1), N_), e=((x1, 0, z0), (x1, 0, z1), W_), w=((x0, 0, z0), (x0, 0, z1), E_))
    for o in only: vegg(P, q[o][0], q[o][1], h, q[o][2], c, kind, **k)
def vindu(P, G, ce, n, w=.9, h=1.0, trim='#8a8272', nx=2, ny=2):
    n = V(n); u = V((abs(n.z), 0, abs(n.x))); window(P, ce, u, n, w, h, None, trim=trim, nx=nx, ny=ny); ce = V(ce)+n*.076
    G.quad([ce+u*x*w/2+UP*y*h/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, [(.55,)*3, (.6,)*3, (1,)*3, (.92,)*3], mat=1, jit=0)
    for i in range(1, nx): c0 = ce+u*(i/nx-.5)*w+n*.012; P.bar(c0-UP*h/2, c0+UP*h/2, .045, .02, trim, up=n)
    for j in range(1, ny): c0 = ce+UP*(j/ny-.5)*h+n*.012; P.bar(c0-u*w/2, c0+u*w/2, .045, .02, trim, up=n)
def gardin(P, ce, n, w, h, c):
    n = V(n); u = V((abs(n.z), 0, abs(n.x))); ce = V(ce)+n*.16; P.bar(ce-u*(w/2+.25)+UP*(h/2+.1), ce+u*(w/2+.25)+UP*(h/2+.1), .03, .03, BRASS)
    for s in (-1, 1):
        r = [[ce+u*s*(w/2+.2-.09*i)+UP*y+n*(.05 if i % 2 else -.02) for i in range(5)] for y in (h/2+.1, 0, -h/2-.12)]
        P.grid(r, lambda p: sh(c, rnd(.7, 1.1)), ('ref', tuple(n)), both=sh(c, .5))
def dor(P, x, z, n, w=1.0, h=2.05, c='#4a3b30', y=0, trim='#6e6352'):
    n = V(n); door(P, (x, y, z), V((abs(n.z), 0, abs(n.x))), n, w, h, c, trim)

# ---------------------------------------------------------------- løsøre
def bord(P, w=1.4, d=.8, h=.76, c=W2, rund=False):
    if rund:
        P.lathe((0, h-.05, 0), [(w/2, 0), (w/2, .05)], c, n=10); P.lathe((0, 0, 0), [(.26, 0), (.08, .1), (.07, h-.05)], sh(c, .7), n=7, cap0=False, cap1=False); return
    n = max(2, round(d/.22))
    for i in range(n): P.box((0, h-.03, (i+.5)/n*d-d/2), (w, .055, d/n-.012), weather(c, .3))
    for x in (-1, 1):
        for z in (-1, 1): P.box((x*(w/2-.1), (h-.06)/2, z*(d/2-.09)), (.08, h-.06, .08), sh(c, .7), skip='du')
    P.box((0, h-.12, 0), (w-.2, .1, d-.2), sh(c, .6), skip='du')
def stol(P, c=W1, h=.45):
    P.box((0, h, 0), (.42, .05, .42), c)
    for x in (-1, 1):
        P.bar((x*.17, 0, -.17), (x*.17, h, -.17), .045, .045, sh(c, .7)); P.bar((x*.17, 0, .19), (x*.18, 1.0, .25), .045, .045, sh(c, .8))
    for y in (.68, .9): P.bar((-.18, y, .23), (.18, y, .23), .03, .1, sh(c, 1.1), up=UP)
def krakk(P, c=W1, h=.46):
    P.lathe((0, h-.05, 0), [(.19, 0), (.2, .05)], c, n=8)
    for i in range(3): a = 2*pi*i/3; P.tube([(sin(a)*.2, 0, cos(a)*.2), (sin(a)*.1, h-.05, cos(a)*.1)], .024, sh(c, .7), n=4, cap0=False, cap1=False)
def benk(P, w=1.6, c=W1, rygg=False, h=.45):
    P.box((0, h, 0), (w, .055, .32), weather(c, .3))
    for x in (-1, 1): P.box((x*(w/2-.14), h/2, 0), (.06, h, .28), sh(c, .7), skip='du')
    if rygg: P.box((0, h+.32, .17), (w, .3, .04), weather(c, .3)); [P.box((x*(w/2-.14), h/2+.24, .17), (.06, h+.45, .05), sh(c, .7), skip='d') for x in (-1, 1)]
def flaske(P, x, y, z, s=1, c=None):
    c = c or random.choice(['#38483a', '#5a3d20', '#2f3b40', '#6a6a50', '#4a2a22']); P.lathe((x, y, z), [(.036*s, 0), (.038*s, .15*s), (.013*s, .20*s), (.015*s, .27*s)], [sh(c, .7), c, sh(c, 1.3), sh(c, 1.6)], n=5, cap0=False, ao=False)
def boks(P, x, y, z, r=.045, h=.11, c=None):
    c = c or random.choice(['#7a3a28', '#8c8262', '#39524a', '#a0803c', '#5c5a54']); P.lathe((x, y, z), [(r, 0), (r, h)], [sh(c, .8), c], n=6, cap0=False)
def krus(P, x, y, z, c='#8c8470'): P.lathe((x, y, z), [(.035, 0), (.042, .1)], [sh(c, .7), c], n=6, cap0=False, ao=False); P.quad([(x+sin(a*pi/3)*.034, y+.09, z+cos(a*pi/3)*.034) for a in range(6)], UP, '#2a1c12', ao=False)
def tallerken(P, x, y, z, c='#b5ab98', r=.12): P.lathe((x, y, z), [(r*.6, 0), (r, .02), (r*.55, .012), (0, .01)], [sh(c, .6), c, sh(c, .85), sh(c, .8)], n=9, cap0=False, ao=False)
def bok(P, x, y, z, r=0, w=.16, d=.22, h=.04, c=None):
    c = c or random.choice(['#4a2420', '#2c3a3a', '#4a3c22', '#2d2a35']); 
    with ved(P, x, y, z, r): P.box((0, h/2, 0), (w, h, d), c, skip='d'); P.box((.012, h/2, 0), (w, h*.7, d*.93), PAPER, skip='du')
def oppslag(P, x, y, z, r=0, s=1):          # åpen bok
    with ved(P, x, y, z, r, s):
        for q in (-1, 1):
            P.quad([(0, .025, -.15), (q*.11, .045, -.15), (q*.22, .025, -.15), (q*.22, .025, .15), (q*.11, .045, .15), (0, .025, .15)], UP, PAPER, tri=True, ao=False)
            for i in range(6): P.quad([(q*.03, .047, -.12+i*.042), (q*.19, .047, -.12+i*.042), (q*.19, .047, -.112+i*.042), (q*.03, .047, -.112+i*.042)], UP, '#4a4030', ao=False)
        P.box((0, .01, 0), (.47, .02, .33), '#4a2420', skip='d')
def papir(P, x, y, z, r=0, w=.15, d=.21, c=PAPER, linjer=5):
    with ved(P, x, y, z, r):
        P.quad([(-w/2, .004, -d/2), (w/2, .004, -d/2), (w/2, .004, d/2), (-w/2, .004, d/2)], UP, sh(c, rnd(.85, 1.05)), ao=False)
        for i in range(linjer): q = -d*.38+i*d*.76/max(1, linjer-1); P.quad([(-w*.38, .007, q-.003), (w*rnd(.1, .4), .007, q-.003), (w*rnd(.1, .4), .007, q+.003), (-w*.38, .007, q+.003)], UP, '#3a3228', ao=False)
def lys(P, x, y, z, h=.14, holder=True):
    if holder: P.lathe((x, y, z), [(.05, 0), (.055, .015), (.02, .02)], BRASS, n=7, cap0=False, ao=False)
    P.lathe((x, y+.015, z), [(.016, 0), (.015, h)], [sh(WAX, .8), WAX], n=5, cap0=False, ao=False); P.lathe((x, y+h+.02, z), [(.004, 0), (.013, .02), (0, .06)], ['#ff9030', '#ffe0a0', '#ffb050'], n=4, mat=1, jit=0)
def henglampe(P, x, y, z, tak, s=1.5):
    lantern(P, (x, y, z), s); P.rope((x, y+.2*s, z), (x, tak, z), .01, '#5a4c38', seg=1)
def ramme(P, ce, n, w, h, c=W3, motiv='#4a5450'):
    n = V(n); u = V((abs(n.z), 0, abs(n.x))); ce = V(ce); g = lambda o, w, h, c: P.quad([ce+n*o+u*x*w/2+UP*y*h/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, c, ao=False)
    P.box(ce+n*.015, (abs(u.x)*(w+.09)+abs(n.x)*.03, h+.09, abs(u.z)*(w+.09)+abs(n.z)*.03), c); g(.034, w, h, [sh(motiv, .5), sh(motiv, .6), sh(motiv, 1.3), sh(motiv, 1.1)])
def hylle(P, w, h, d=.3, n=4, fyll=None, c=W1, rygg=True, Q=None):
    """fyll(Q, x0, x1, y, dybde, rad) setter varer på hver hylle"""
    for x in (-1, 1): P.box((x*(w/2-.02), h/2, 0), (.045, h, d), sh(c, .8), skip='d')
    if rygg: P.quad([(-w/2, 0, -d/2+.01), (w/2, 0, -d/2+.01), (w/2, h, -d/2+.01), (-w/2, h, -d/2+.01)], S_, sh(c, .7))
    Q = Q or P; M0 = Q.M; Q.M = P.M           # varene følger hylla
    for i in range(n+1):
        y = .06+(h-.1)*i/n; P.box((0, y, 0), (w-.05, .035, d-.01), weather(c, .3))
        if fyll and i < n: fyll(Q, -w/2+.08, w/2-.08, y+.018, d, i)
    Q.M = M0
def f_flasker(Q, a, b, y, d, i):
    x = a
    while x < b:
        if rnd(0, 1) > .15: flaske(Q, x, y, rnd(-.05, .06), rnd(.8, 1.1))
        x += rnd(.09, .16)
def f_bokser(Q, a, b, y, d, i):
    x = a; c = random.choice(['#7a3a28', '#8c8262', '#39524a', '#a0803c'])
    while x < b:
        for j in range(random.choice([1, 1, 2, 3])): boks(Q, x, y+.112*j, 0, c=sh(c, rnd(.8, 1.1)))
        x += .105
        if rnd(0, 1) < .12: x += .15; c = random.choice(['#7a3a28', '#8c8262', '#39524a', '#a0803c', '#5c5a54'])
def f_boker(Q, a, b, y, d, i):
    x = a
    while x < b:
        w, h = rnd(.03, .06), rnd(.17, .25); c = random.choice(['#4a2420', '#2c3a3a', '#5a4626', '#2d2a35', '#6b5c44']); Q.box((x, y+h/2, .02), (w*.92, h, .17), sh(c, rnd(.7, 1.2)), skip='dn', ao=False); x += w
        if rnd(0, 1) < .06: x += .12
def f_blandet(Q, a, b, y, d, i): random.choice([f_flasker, f_bokser, f_bokser, f_esker, f_krukker])(Q, a, b, y, d, i)
def f_esker(Q, a, b, y, d, i):
    x = a
    while x < b-.1: w, h = rnd(.15, .32), rnd(.1, .24); Q.box((x+w/2, y+h/2, 0), (w*.94, h, d*.7), sh(random.choice(['#7a6a4c', '#5b4a38', '#6b4030', '#8a7f68']), rnd(.8, 1.1)), skip='d'); x += w+.02
def f_krukker(Q, a, b, y, d, i):
    x = a+.06
    while x < b: c = random.choice(['#8a7a62', '#5a5f5a', '#6b4a34']); r = rnd(.05, .085); Q.lathe((x, y, 0), [(r*.7, 0), (r, r), (r*.9, r*2), (r*.6, r*2.3)], [sh(c, .7), c, c, sh(c, .5)], n=7, cap0=False); x += r*2+.04
def f_brev(Q, a, b, y, d, i, tett=1, c=PAPER):
    x = a
    while x < b-.05:
        w, h = rnd(.12, .3), rnd(.08, .3)*tett; k = mix(sh(c, rnd(.6, 1.05)), '#8a7a5a', rnd(0, .4)); Q.box((x+w/2, y+h/2, rnd(-.02, .05)), (w*.95, h, d*.75), [sh(k, .75)]*4+[k]*4, skip='dn', jit=.1)
        if h > .14: Q.quad([(x+w*.03, y+h*.45, d*.43), (x+w*.97, y+h*.45, d*.43), (x+w*.97, y+h*.53, d*.43), (x+w*.03, y+h*.53, d*.43)], S_, '#5a1f24', ao=False)
        x += w+(.02 if rnd(0, 1) > .1 else .12)
def ovn(P, Q, h=1.0, tak=2.6, glo=True):          # vedovn med rør
    for x in (-1, 1):
        for z in (-1, 1): P.box((x*.2, .08, z*.16), (.05, .16, .05), IRON, skip='du')
    P.box((0, .16+h*.4, 0), (.52, h*.8, .44), ['#262526']*4+['#3b3836']*4); P.box((0, .17+h*.8, 0), (.6, .05, .52), '#2c2a2a')
    P.tube([(0, h, -.1), (0, tak, -.1)], .075, '#2f2c2b', n=7, cap0=False, cap1=False)
    z = .225; P.quad([(-.17, .3, z), (.17, .3, z), (.17, .62, z), (-.17, .62, z)], S_, '#1a1818', ao=False)
    if glo: [P.quad([(x-.05, .34, z+.006), (x+.05, .34, z+.006), (x+.05, .42, z+.006), (x-.05, .42, z+.006)], S_, ['#ff8a30', '#ff7a20', '#c84010', '#d05018'], mat=1, jit=0) for x in (-.1, .02, .12)]
    Q.lathe((.1, .2+h*.8, .05), [(.1, 0), (.13, .08), (.07, .17), (0, .19)], ['#4a4644', '#5a5450', '#3c3a38', '#6a6058'], n=8, cap0=False); Q.tube([(.2, .28+h*.8, .05), (.3, .36+h*.8, .05)], [.025, .012], '#4a4644', n=4)
def seng(P, w=.95, l=1.95, c=W1, teppe='#5a3230', pute=True, lag=1):
    for z in (-1, 1): P.box((0, .42 if z > 0 else .34, z*l/2), (w, .84 if z > 0 else .68, .06), c)
    for x in (-1, 1): P.box((x*w/2, .33, 0), (.05, .22, l), sh(c, .8))
    P.box((0, .42, 0), (w-.08, .18, l-.06), '#a59a80', skip='d')
    r = [[V((x*(w/2+.03), .53+(.04 if abs(x) < .9 else -.16)+rnd(-.012, .012), z)) for x in (-1, -.85, 0, .85, 1)] for z in (-l/2+.05, -l/4, 0, l*.18)]; P.grid(r, lambda p: sh(teppe, rnd(.75, 1.15)), ('ref', (0, 1, .1)))
    if pute: P.blob((0, .58, l/2-.27), (w*.36, .08, .17), '#b8ad94', seg=8, rings=4)
def kiste(P, w=.9, c='#5a4632'):
    P.box((0, .22, 0), (w, .44, .5), [sh(c, .6)]*4+[c]*4); P.loft([[V((x, .44, -.26)), V((x, .55, -.17)), V((x, .6, 0)), V((x, .55, .17)), V((x, .44, .26))] for x in (-w/2-.01, w/2+.01)], sh(c, 1.1))
    for x in (-w*.36, w*.36): P.box((x, .27, 0), (.05, .56, .53), IRON)
    P.box((0, .42, .265), (.1, .13, .02), BRASS)
def frakk(P, x, y, z, n, c='#2f3436', vaat=0):
    n = V(n); u = V((abs(n.z), 0, abs(n.x))); ce = V((x, y, z)); P.bar(ce, ce+n*.1, .025, .025, IRON)
    r = [[ce+n*(o+.05)*(1 if abs(s) < .9 else .15)+u*s*w+UP*q for s in (-1, -.5, 0, .5, 1)] for q, w, o in ((-.02, .05, .05), (-.12, .2, .07), (-.55, .19, .09), (-1.15, .25, .07))]
    P.grid(r, lambda p: sh(c, rnd(.7, 1.25)), ('ref', tuple(n))); [P.tube([ce+u*s*.19+n*.07-UP*.14, ce+u*s*.25+n*.08-UP*.42, ce+u*s*.23+n*.1-UP*.7], [.055, .05, .045], sh(c, rnd(.8, 1.1)), n=4) for s in (-1, 1)]
    if vaat: g = V((x, .012, z))+n*.25; P.quad([g+V((sin(a*pi/4)*rnd(.2, .34), 0, cos(a*pi/4)*rnd(.2, .34))) for a in range(8)], UP, '#1a2022', ao=False)
def pytt(P, x, z, r=.4, y=.012, c='#141b1e'): P.quad([(x+sin(a*pi/5)*r*rnd(.7, 1.1), y, z+cos(a*pi/5)*r*rnd(.7, 1.1)) for a in range(10)], UP, c, ao=False)
def fot(P, x, z, r, y=.013, s=1):         # vått fotspor
    with ved(P, x, y, z, r, s): P.quad([(-.045, 0, -.13), (.04, 0, -.14), (.05, 0, -.02), (.03, 0, .13), (-.03, 0, .13), (-.04, 0, 0)], UP, '#12181b', ao=False)
def teppe(P, x, z, w, d, c='#5a1f24', c2='#8a6a3c', r=0):
    with ved(P, x, .008, z, r):
        P.quad([(-w/2, 0, -d/2), (w/2, 0, -d/2), (w/2, 0, d/2), (-w/2, 0, d/2)], UP, c2); P.quad([(-w/2+.08, .003, -d/2+.08), (w/2-.08, .003, -d/2+.08), (w/2-.08, .003, d/2-.08), (-w/2+.08, .003, d/2-.08)], UP, c)
def tau(P, x, y, z, r=.22, k=4, c='#9a8557'): [P.torus((x, y+.04+.06*i, z), r*(1-.05*i), .034, sh(c, rnd(.7, 1.1)), axis='y', n=9, m=3) for i in range(k)]
def lodd(P, x, y, z, s=1): P.lathe((x, y, z), [(.045*s, 0), (.05*s, .02*s), (.028*s, .2*s), (.014*s, .22*s)], ['#3a3d40', '#4b4f52', '#565a5c', '#3a3d40'], n=6, cap0=False)
def klokke(P, x, y, z, n):
    n = V(n); u = V((abs(n.z), 0, abs(n.x))); ce = V((x, y, z)); P.box(ce+n*.08, (abs(u.x)*.36+abs(n.x)*.16, .8, abs(u.z)*.36+abs(n.z)*.16), W3); f = ce+n*.165+UP*.18
    P.quad([f+u*sin(a*pi/6)*.13+UP*cos(a*pi/6)*.13 for a in range(12)], n, '#c9bd9c', ao=False); [P.bar(f+n*.006, f+n*.006+u*a+UP*b, .012, .008, '#1a1614', up=n) for a, b in ((.05, .05), (-.02, .1))]
    P.quad([f-UP*.32+u*sin(a*pi/4)*.05+UP*cos(a*pi/4)*.05 for a in range(8)], n, BRASS, ao=False)
def strek(P, pts, n, w=.018, c='#c8b898', o=.03):
    n = V(n)
    for a, b in zip(pts, pts[1:]):
        a, b = V(a)+n*o, V(b)+n*o; d = (b-a).normalized(); r = n.cross(d)*w/2; P.quad([a-r, b-r, b+r, a+r], n, sh(c, rnd(.8, 1.1)), ao=False)

# ================================================================ kroa i Vardhamna (10,4 x 8,4 m)
@job
def kro():
    P, Q, G = ny(); H = 2.75; x0, x1, z0, z1 = -5.2, 5.2, -8.4, .0
    golv(P, x0, x1, z0, z1, '#5f4a36'); rom4(P, x0, x1, z0, z1, H, '#5b4634', 'v'); himling(P, x0, x1, z0, z1, H, '#4c3a2b')
    for x in (x0+.06, x1-.06): P.bar((x, 1.0, z0), (x, 1.0, z1), .06, .07, '#3a2b20', skip_ends=True)
    dor(P, 0, z1, N_, 1.05, 2.05, '#64291f')
    for x in (-3.2, 3.2): vindu(P, G, (x, 1.5, z1), N_, 1.4, 1.0, nx=3); gardin(Q, (x, 1.5, z1), N_, 1.4, 1.0, '#6b2f2a')
    vindu(P, G, (x1, 1.5, -2.6), W_, 1.0, 1.0); gardin(Q, (x1, 1.5, -2.6), W_, 1.0, 1.0, '#6b2f2a')
    # disk langs vestveggen
    P.box((-3.35, .52, -4.3), (.62, 1.04, 4.0), [sh('#5a3a26', .55)]*4+['#6a452c']*4, skip='d'); P.box((-3.3, 1.07, -4.3), (.8, .06, 4.2), '#8a6238')
    for i in range(7): P.box((-3.03, .55, -6.05+i*.58), (.03, .72, .46), sh('#7a5234', rnd(.8, 1.1)), skip='w')
    P.tube([(-2.93, .18, -6.2), (-2.93, .18, -2.4)], .025, BRASS, n=5)
    for i, s in enumerate((-5.6, -4.3, -3.0)):
        with ved(P, x0+.17, .95, s, 90): hylle(P, 1.25, 1.55, .26, 3, f_flasker, '#5a4430', Q=Q)
        with ved(P, x0+.27, 0, s, 90): P.box((0, .44, 0), (1.25, .88, .46), '#54402c', skip='d')
    for z in (-5.7, -5.1, -4.0, -3.2, -2.7): krus(Q, -3.2+rnd(-.12, .12), 1.1, z)
    oppslag(Q, -3.25, 1.1, -4.55, 82, 1.1); flaske(Q, -3.45, 1.1, -3.5, 1.3, '#38483a'); lys(Q, -3.4, 1.1, -5.4); P.lathe((-3.4, 1.1, -2.55), [(.07, 0), (.08, .02), (.06, .06), (0, .08)], BRASS, n=8)     # bjella
    barrel(P, -4.75, 0, -1.7, 1.0); barrel(P, -4.72, 0, -.95, .9, '#5a4632'); [barrel(P, -4.85+.0*i, .0, -7.0-.0*i, 1.05) for i in range(1)]
    with ved(P, -2.55, 0, -7.95): ovn(P, Q, 1.0, H)
    # peis i nord
    P.box((1.4, 1.38, z0+.32), (2.5, 2.75, .64), '#5e5752', skip='dun'); stones(P, (.15, 0, z0+.65), (2.65, 0, z0+.65), 1.35, 2.7, 5, 4, S_, '#716a62'); stones(P, (.15, 0, z0+.65), (.65, 0, z0+.65), 0, 1.35, 1, 4, S_, '#716a62'); stones(P, (2.15, 0, z0+.65), (2.65, 0, z0+.65), 0, 1.35, 1, 4, S_, '#716a62')
    P.quad([(.65, 0, z0+.66), (2.15, 0, z0+.66), (2.15, 1.35, z0+.66), (.65, 1.35, z0+.66)], S_, '#100d0c', ao=False); P.box((1.4, 1.42, z0+.75), (2.8, .12, .4), '#4a3626'); heller(P, .3, 2.5, z0+.66, z0+1.35, '#5c5852', .5)
    for i in range(4): P.tube([(1.0+rnd(-.1, .1), .1+.1*(i // 2), z0+.8+.1*(i % 2)), (1.8+rnd(-.1, .1), .12+.1*(i // 2), z0+.82+.09*(i % 2))], .065, ['#2a1c14', '#3a2418'], n=5)
    for i in range(9): a = 1.0+i*.1; P.spike((a, .16, z0+.86), (a+rnd(-.07, .07), rnd(.4, .85), z0+.84), rnd(.05, .09), ['#ff9a30', '#ffcf70'] if i % 2 else ['#e05a18', '#ffa040'], n=4, mat=1, jit=0)
    for i, x in enumerate((.4, .8, 1.3, 1.75, 2.3)): [lodd, lambda q, *a: boks(q, *a, .05, .2, BRASS), lambda q, *a: flaske(q, *a, 1), lodd, lambda q, *a: lys(q, *a)][i](Q, x, 1.48, z0+.78)
    # bord med folk og ting
    for x, z, r, rund in ((1.7, -2.0, 8, 0), (3.7, -4.6, 90, 0), (.4, -4.7, -5, 1), (3.6, -1.2, 0, 1), (-.9, -1.9, 0, 1)):
        with ved(P, x, 0, z, r):
            bord(P, 1.0 if rund else 1.6, .8, .74, sh(W2, rnd(.75, .95)), rund)
            if not rund: [(benk.__call__(P, 1.5, sh(W1, .9)) if False else None)]
        if not rund:
            for s in (-1, 1):
                with ved(P, x, 0, z, r):
                    with ved(P, 0, 0, s*.68): benk(P, 1.5)
        else:
            for a in (40, 160, 285):
                with ved(P, x+sin(math.radians(a))*.82, 0, z+cos(math.radians(a))*.82, a): stol(P)
        for i in range(3): krus(Q, x+rnd(-.3, .3), .745, z+rnd(-.25, .25))
        lys(Q, x+.05, .745, z+.02, rnd(.07, .15))
    for i in range(5): papir(Q, .3+rnd(-.2, .2), .748, -4.75+rnd(-.2, .2), rnd(0, 180), .06, .09, '#c9bd9c', 0)     # kort
    tallerken(Q, 1.35, .745, -2.1); tallerken(Q, 3.6, .745, -4.2)
    # det femte setet, dekket på, med et rep over
    tallerken(Q, 3.7, .745, -5.1, '#d0c8b4'); krus(Q, 3.85, .745, -5.25, '#c8c0a8'); P.rope((3.0, .75, -5.15), (3.0, .75, -5.15+.01), .01, '#9a8557')
    # vegger: garnkuler, åre, bilder, klokke, hestesko over døra
    P.bar((x1-.08, 1.95, -7.6), (x1-.08, 2.25, -4.6), .05, .06, '#7a6a50'); P.box((x1-.08, 1.98, -7.35), (.03, .16, .7), '#7a6a50')
    for i, (z, c) in enumerate(((-3.7, '#4a5a56'), (-6.4, '#6a5038'), (-7.4, '#43504a'))): ramme(Q, (x1, 1.45, z), W_, .55, .42 if i else .7, motiv=c)
    ramme(Q, (-1.0, 1.75, z0), S_, .9, .6, motiv='#3d4c50'); klokke(Q, 3.6, 1.9, z0, S_)
    for i in range(6): Q.blob((3.3+.24*i, 2.35-.05*(i % 2), z1-.25), .09, random.choice(['#4c6b5f', '#6a5a3a', '#3d5458']), seg=7, rings=5); 
    Q.rope((3.1, 2.55, z1-.25), (4.8, 2.55, z1-.25), .012, '#9a8557', sag=.05)
    Q.torus((0, 2.36, z1-.09), .1, .022, '#4a4644', axis='z', n=9, m=4)
    dor(P, 4.0, z0, S_, .85, 1.95, '#3f3128'); P.box((4.0, .08, z0+.3), (1.1, .16, .5), '#54412f', skip='d')      # trappedør
    teppe(P, 0, -.9, 1.5, .9, '#4a2a26'); [henglampe(Q, x, 2.12, z, H) for x, z in ((.3, -3.2), (3.4, -3.0), (-3.35, -4.3))]
    with ved(P, 4.6, 0, -.75, -90): kiste(P, .8)
    fele(Q, (-1.75, 1.7, z0+.06)); ut('kro', [P, Q, G], 16000)
def fele(P, c):
    c = V(c); k = '#7a3c1e'
    P.lathe(c+V((0, -.12, 0)), [(.11, 0), (.11, .05)], k, n=9, axis='z'); P.lathe(c+V((0, .06, 0)), [(.085, 0), (.085, .05)], k, n=9, axis='z'); P.bar(c+V((0, .1, .04)), c+V((0, .42, .04)), .03, .03, '#2a1c14', up=ZU); P.bar(c+V((.2, -.25, .03)), c+V((.26, .45, .03)), .012, .015, '#8a7050', up=ZU)

# ================================================================ Torvik Landhandel (8 x 6,4 m og bakrom)
@job
def butikk():
    P, Q, G = ny(); L = Part('Hylle'); H = 2.9; x0, x1, z0, z1 = -4, 4, -6.4, 0
    golv(P, x0, x1, z0, z1, '#6b5842'); himling(P, x0, x1, z0, z1, H, '#574837'); rom4(P, x0, x1, z0, z1, H, '#6d6a56', 'h', 'sew')
    # nordvegg med åpning til bakrommet
    for a, b in ((x0, 1.9), (2.95, x1)): vegg(P, (a, 0, z0), (b, 0, z0), H, S_, '#6d6a56', 'h')
    vegg(P, (1.9, 0, z0), (2.95, 0, z0), H, S_, '#6d6a56', 'h', y0=2.05, list_=False); P.box((1.86, 1.03, z0-.06), (.1, 2.1, .24), '#8a8272'); P.box((2.99, 1.03, z0-.06), (.1, 2.1, .24), '#8a8272'); P.box((2.42, 2.1, z0-.06), (1.25, .1, .24), '#8a8272')
    dor(P, 0, z1, N_, 1.05, 2.1, '#3f5a50'); lantern(Q, (0, 2.32, z1-.18), .5); 
    for x in (-2.4, 2.4): vindu(P, G, (x, 1.55, z1), N_, 1.5, 1.15, nx=3, ny=2); P.box((x, .85, z1-.22), (1.7, .05, .42), '#7a6a50')
    for x in (-2.9, -2.4, -1.9): boks(Q, x, .88, z1-.22, .08, .2)
    for x in (2.0, 2.5, 2.9): flaske(Q, x, .88, z1-.2, 1.2)
    # disk
    P.box((-.9, .5, -4.15), (4.4, 1.0, .6), [sh('#5a4630', .55)]*4+['#7a6040']*4, skip='d'); P.box((-.9, 1.02, -4.13), (4.6, .05, .75), '#94754a')
    for i in range(8): P.box((-2.83+i*.55, .52, -3.84), (.45, .7, .03), sh('#7f6442', rnd(.8, 1.1)), skip='n')
    # kassaapparat, vekt, glasskrukker, konto­bok
    P.box((-.1, 1.16, -4.2), (.42, .24, .36), '#7a5a2a'); P.box((-.1, 1.38, -4.28), (.4, .22, .18), '#94702f'); [Q.lathe((-.22+.08*i, 1.29, -4.06+.05*j), [(.018, 0), (.018, .02)], '#d0c8b4', n=5, cap0=False, ao=False) for i in range(4) for j in range(2)]
    P.box((-2.3, 1.08, -4.15), (.42, .07, .22), IRON); P.bar((-2.3, 1.1, -4.15), (-2.3, 1.42, -4.15), .03, .03, BRASS); P.bar((-2.55, 1.42, -4.15), (-2.05, 1.42, -4.15), .02, .03, BRASS); [Q.lathe((x, y, -4.15), [(.04, 0), (.11, .035)], BRASS, n=8, cap1=False) for x, y in ((-2.55, 1.2), (-2.05, 1.24))]
    for x in (.6, .85, 1.1): Q.lathe((x, 1.045, -4.2), [(.09, 0), (.1, .16), (.07, .2), (.075, .23), (0, .25)], [random.choice(['#8a3a2a', '#a08040', '#5a6a4a']), '#7a7a6a', '#5a5a52', '#3a3a38', '#3a3a38'], n=8, cap0=False)
    oppslag(Q, -1.2, 1.047, -4.1, 4, 1.15); P.lathe((-.62, 1.045, -4.0), [(.05, 0), (.06, .02), (.04, .05), (0, .06)], BRASS, n=8); papir(Q, -1.65, 1.047, -4.05, 12)
    # hyller bak disken og langs veggene
    for x in (-3.1, -1.6, -.1): 
        with ved(P, x, 0, z0+.2): hylle(P, 1.45, 2.65, .34, 6, f_blandet, '#6b5640', Q=Q)
    with ved(P, 1.25, 0, z0+.2): hylle(P, 1.1, 2.65, .34, 6, f_bokser, '#6b5640', Q=Q)
    for z in (-1.7, -3.2):
        with ved(P, x1-.2, 0, z, -90): hylle(P, 1.4, 2.3, .34, 5, f_blandet, '#6b5640', Q=Q)
    # midt på golvet: tønner, sekker, tau, stiger, garn i taket
    barrel(P, 1.5, 0, -2.1, 1.0); barrel(P, 2.15, 0, -2.35, .95, '#5a4632'); [fish(Q, (1.5+rnd(-.15, .15), 1.15, -2.1+rnd(-.15, .15)), .5) for _ in range(3)]
    for x, z in ((-3.5, -1.0), (-3.0, -.8), (-3.45, -1.55)): P.blob((x, .3, z), (.3, .34, .26), '#8a7c5e', seg=8, rings=5, wob=.05)
    crate(P, -2.1, 0, -1.6, .62, 14); [Q.blob((-2.1+rnd(-.2, .2), .66, -1.6+rnd(-.2, .2)), .07, random.choice(['#7a5a38', '#8a6a40']), seg=6, rings=4) for _ in range(9)]
    tau(P, .5, 0, -1.2, .28, 5); tau(P, 3.4, 0, -.5, .24, 4)
    for i in range(7): x = -3.4+i*1.0; Q.rope((x, H-.2, -2.4), (x, 2.2+rnd(-.1, .1), -2.4), .008, '#5a4c38', seg=1); [lambda x: Q.lathe((x, 2.0, -2.4), [(.11, 0), (.13, .16), (.12, .18)], '#6a6a66', n=8, cap1=False), lambda x: lantern(Q, (x, 2.0, -2.4), .001), lambda x: boots(Q, x, 1.85, -2.4), lambda x: Q.blob((x, 2.05, -2.4), .13, '#4c6b5f', seg=8, rings=5)][[0, 2, 3, 0, 2, 0, 3][i]](x)
    henglampe(Q, -.6, 2.15, -3.1, H, 1.7); henglampe(Q, 2.2, 2.2, -1.2, H, 1.3)
    with ved(P, -3.65, 0, -3.0, 90): benk(P, 1.0, rygg=True)
    ramme(Q, (x0, 1.75, -2.2), E_, .6, .8, motiv='#7a6a48'); klokke(Q, x0, 1.9, -3.6, E_)
    # postkasse
    P.box((3.72, 1.15, -4.6), (.34, .5, .4), '#7a2a20'); P.box((3.54, 1.28, -4.6), (.02, .03, .26), '#141010')
    # våte spor fra døra til disken
    for i in range(6): fot(Q, .35+(.11 if i % 2 else -.11), -.6-i*.5, 4)
    pytt(Q, .3, -3.62, .3)
    # bakrommet
    a0, a1, b0, b1 = -.6, 4, -10.4, z0-.12; golv(P, a0, a1, b0, b1, '#54432f'); golv(P, 1.9, 2.95, b1, z0, '#54432f'); himling(P, a0, a1, b0, b1, 2.5, '#40352a', 1.3); rom4(P, a0, a1, b0, b1, 2.5, '#4c4236', 'v', 'ew'); vegg(P, (a0, 0, b1), (1.9, 0, b1), 2.5, N_, '#4c4236'); vegg(P, (2.95, 0, b1), (a1, 0, b1), 2.5, N_, '#4c4236')
    vegg(P, (a0, 0, b0), (.2, 0, b0), 2.5, S_, '#4c4236'); vegg(P, (1.5, 0, b0), (a1, 0, b0), 2.5, S_, '#4c4236'); vegg(P, (.2, 0, b0), (1.5, 0, b0), 2.5, S_, '#4c4236', y0=2.0, list_=False)
    with ved(L, .85, 0, b0+.2): hylle(L, 1.45, 2.3, .34, 5, f_krukker, '#5b4a38')
    # nisjen bak hylla
    golv(P, .2, 1.5, b0-1.5, b0, '#3c3128'); vegg(P, (.2, 0, b0-1.5), (1.5, 0, b0-1.5), 2.0, S_, '#5a5450', 's'); vegg(P, (.2, 0, b0-1.5), (.2, 0, b0), 2.0, E_, '#5a5450', 's'); vegg(P, (1.5, 0, b0-1.5), (1.5, 0, b0), 2.0, W_, '#5a5450', 's'); himling(P, .2, 1.5, b0-1.5, b0, 2.0, '#2c2620', 0)
    with ved(P, .85, 0, b0-1.15): kiste(P, .7, '#4a4a4c')
    lys(Q, .4, .0, b0-1.2, .1); [flaske(Q, .35+.1*i, 0, b0-.7-.05*(i % 2), 1.1, '#38483a') for i in range(3)]
    crate(P, 3.4, 0, -9.7, .8, 5); crate(P, 3.45, .8, -9.7, .6, -14); crate(P, 2.5, 0, -9.85, .7, -8); barrel(P, -.1, 0, -7.2, 1.0); barrel(P, -.05, 0, -7.95, 1.0, '#5a4632')
    with ved(P, 3.8, 0, -7.9, -90): hylle(P, 1.6, 2.2, .34, 4, f_esker, '#5b4a38', Q=Q)
    for i in range(4): P.blob((2.2+.45*(i % 2), .26+.36*(i // 2), -9.0+.2*(i % 2)), (.32, .24, .24), '#7d7056', seg=8, rings=5, wob=.05)
    henglampe(Q, 1.6, 1.95, -8.3, 2.5, 1.2); ut('butikk', [P, Q, G, L], 24000)
def boots(P, x, y, z):
    for s in (-.07, .07): P.tube([(x+s, y+.34, z), (x+s, y+.08, z)], [.06, .05], '#2c2420', n=5); P.box((x+s, y+.04, z-.06), (.09, .09, .24), '#231c19')

# ================================================================ kirka i Klokkarhamna (9 x 20 m)
@job
def kirke():
    P, Q, G = ny(); x0, x1, z0, z1 = -4.5, 4.5, -20, 0; H, R = 4.2, 7.6; vh = '#8a857a'
    heller(P, -1.0, 1.0, z0, z1, '#6a6862', .95); golv(P, x0, -1.0, z0, z1, '#5c5042', .3); golv(P, 1.0, x1, z0, z1, '#5c5042', .3)
    for x, n in ((x0, E_), (x1, W_)): vegg(P, (x, 0, z0), (x, 0, z1), H, n, vh, 'h', amt=.6)
    for z, n in ((z0, S_), (z1, N_)):
        vegg(P, (x0, 0, z), (x1, 0, z), H, n, vh, 'h', amt=.6); wallh(P, (x0, 0, z), (x1, 0, z), H, R, 13, n, vh, .6, clip=lambda y: ((y-H)/(R-H)/2, 1-(y-H)/(R-H)/2), split=False)
    for s in (-1, 1):          # skråtak innvendig
        m = 13
        for i in range(m):
            for j in range(3): k = weather('#4a5450', .3); za, zb = lerp(z0, z1, i/m), lerp(z0, z1, (i+1)/m); q0, q1 = j/3, (j+1)/3; P.quad([(s*4.5*(1-q0), lerp(H, R, q0), za), (s*4.5*(1-q0), lerp(H, R, q0), zb), (s*4.5*(1-q1), lerp(H, R, q1), zb), (s*4.5*(1-q1), lerp(H, R, q1), za)], (-s*.6, -.8, 0), sh(k, .95 if (i+j) % 2 else .8))
    for z in (-2.5, -6, -9.5, -13, -16.5):
        P.bar((x0, H-.1, z), (x1, H-.1, z), .24, .28, '#4a3d30', skip_ends=True); P.bar((0, H, z), (0, R-.2, z), .16, .16, '#4a3d30', up=ZU); [P.bar((s*4.4, H, z), (0, R-.15, z), .16, .2, '#4a3d30', up=ZU) for s in (-1, 1)]; [P.bar((s*4.44, 0, z), (s*4.44, H, z), .14, .2, '#4a3d30', up=ZU) for s in (-1, 1)]
    for z in (-4.2, -7.7, -11.2, -14.8):
        for x, n in ((x0, E_), (x1, W_)): vindu(P, G, (x, 2.35, z), n, .8, 1.9, nx=2, ny=4)
    dor(P, 0, z1, N_, 1.6, 2.5, '#3a2c22')
    # benker
    for i in range(8):
        z = -4.0-i*1.35
        for s in (-1, 1):
            c = s*2.7; P.box((c, .45, z), (3.1, .05, .38), weather('#5a4a3a', .3)); P.box((c, .72, z+.22), (3.1, .62, .045), weather('#5a4a3a', .3)); P.box((c, .92, z+.30), (3.1, .04, .16), '#4a3c2e')
            for x in (c-1.52, c+1.52): P.box((x, .52, z+.04), (.07, 1.04, .52), '#4a3c2e', skip='d'); 
            if i % 2 == 0: bok(Q, c+rnd(-1, 1), .94, z+.30, rnd(-10, 10))
            Q.quad([(s*1.17, .8, z-.0), (s*1.17, .8, z+.09), (s*1.17, .9, z+.09), (s*1.17, .9, z)], (-s, 0, 0), '#b5ab98', ao=False)
    # kor, alterring, alter og tavle
    P.box((0, .09, -17.9), (8.9, .18, 4.1), '#5f5a52', skip='d'); P.box((0, .06, -15.75), (8.9, .12, .3), '#54504a', skip='d')
    for i in range(15): a = lerp(-pi*.42, pi*.42, i/14); q = V((sin(a)*2.5, .18, -18.8+cos(a)*2.3)); P.tube([q, q+UP*.6], .025, '#8a8272', n=4, cap0=False, cap1=False)
    ps = [V((sin(lerp(-pi*.42, pi*.42, i/14))*2.5, .81, -18.8+cos(lerp(-pi*.42, pi*.42, i/14))*2.3)) for i in range(15)]; ps1 = [p for p in ps if p.x < -.4]; ps2 = [p for p in ps if p.x > .4]; [P.tube(p, .045, '#5a1f24', n=5) for p in (ps1, ps2)]
    P.box((0, .65, -19.15), (2.1, .95, .8), '#bdb39c', skip='d'); P.box((0, 1.14, -19.15), (2.25, .05, .9), '#d0c8b4'); P.quad([(-.35, .3, -18.74), (.35, .3, -18.74), (.35, 1.12, -18.74), (-.35, 1.12, -18.74)], S_, '#5a1f24', ao=False)
    P.box((0, 2.6, z0+.2), (2.3, 2.7, .16), '#5a4426'); P.quad([(-.95, 1.5, z0+.29), (.95, 1.5, z0+.29), (.95, 3.7, z0+.29), (-.95, 3.7, z0+.29)], S_, ['#0c1518', '#10191b', '#3f5a5a', '#38504f'], ao=False)
    for s in (-1, 1): P.lathe((s*1.25, 1.2, z0+.3), [(.1, 0), (.08, .1), (.075, 2.5), (.12, 2.6)], '#7a6030', n=7)
    P.add([(-1.5, 3.95, z0+.3), (1.5, 3.95, z0+.3), (0, 4.75, z0+.3)], [(0, 1, 2)], '#6a4e28', out=S_)
    # tavla: Jesus stiller stormen, men båten er tom og hånda kommer nedenfra
    strek(Q, [(-.8, 2.1, z0+.29), (-.4, 2.25, z0+.29), (0, 2.08, z0+.29), (.4, 2.26, z0+.29), (.85, 2.1, z0+.29)], S_, .06, '#8a9a8c', .01); strek(Q, [(-.35, 2.5, z0+.29), (-.2, 2.32, z0+.29), (.25, 2.3, z0+.29), (.45, 2.55, z0+.29)], S_, .05, '#7a5a34', .012); strek(Q, [(.02, 2.35, z0+.29), (.05, 3.1, z0+.29), (-.25, 2.55, z0+.29)], S_, .03, '#a89a78', .012)
    for i in range(5): strek(Q, [(-.05+.02*i, 1.75, z0+.29), (-.16+i*.08, 1.98+.05*(2-abs(i-2)), z0+.29)], S_, .035, '#c8b49a', .014)
    lys(Q, -.75, 1.165, -19.1, .32); lys(Q, .75, 1.165, -19.1, .32); lys(Q, -.95, 1.165, -19.0, .2); P.lathe((.12, 1.165, -18.95), [(.05, 0), (.02, .03), (.015, .1), (.06, .16), (.065, .22)], '#a89a60', n=8, cap1=False); Q.quad([(.12+sin(a*pi/4)*.058, 1.365, -18.95+cos(a*pi/4)*.058) for a in range(8)], UP, '#16232a', ao=False); oppslag(Q, -.25, 1.165, -19.0, 0, 1.2)
    # prekestol
    P.lathe((-3.2, .18, -16.9), [(.18, 0), (.2, .8), (.62, 1.05)], '#54402c', n=8, cap1=False); P.lathe((-3.2, 1.2, -16.9), [(.62, 0), (.66, .95), (.72, 1.0)], ['#6a4e34', '#7a5a3a', '#4a3626'], n=8, cap0=True, cap1=False); [Q.quad([V((-3.2+sin(a)*.665, 1.35, -16.9+cos(a)*.665)) for a in ()] or [V((-3.2+sin(2*pi*(i+.25)/8)*.6, 1.4, -16.9+cos(2*pi*(i+.25)/8)*.6)), V((-3.2+sin(2*pi*(i+.75)/8)*.6, 1.4, -16.9+cos(2*pi*(i+.75)/8)*.6)), V((-3.2+sin(2*pi*(i+.75)/8)*.62, 2.0, -16.9+cos(2*pi*(i+.75)/8)*.62)), V((-3.2+sin(2*pi*(i+.25)/8)*.62, 2.0, -16.9+cos(2*pi*(i+.25)/8)*.62))], (sin(2*pi*(i+.5)/8), 0, cos(2*pi*(i+.5)/8)), '#39524a', ao=False) for i in range(8)]
    P.lathe((-3.2, 3.2, -16.9), [(.8, 0), (.82, .08), (.2, .5), (0, .75)], '#5a4426', n=8)
    # døpefont med sjøvann, orgel, salmetavle
    P.lathe((2.9, .18, -16.7), [(.3, 0), (.16, .15), (.13, .6), (.38, .85), (.4, .95)], '#77736a', n=8, cap1=False); Q.quad([(2.9+sin(a*pi/5)*.36, 1.06, -16.7+cos(a*pi/5)*.36) for a in range(10)], UP, '#14262c', ao=False)
    P.box((3.6, .7, -14.35), (1.4, 1.4, .6), '#5a4430', skip='d'); P.box((3.6, .78, -13.95), (1.2, .06, .3), '#4a3626'); Q.box((3.6, .83, -13.92), (1.1, .04, .16), '#b5ab98')
    for i in range(9): h = 1.0+.5*abs(4-i)/4; Q.lathe((3.02+i*.145, 1.4, -14.4), [(.05, 0), (.05, h), (.03, h+.04)], '#8a8a80', n=6, cap0=False)
    P.box((-4.4, 2.6, -13.2), (.06, 1.1, .7), '#2c241c'); [text(Q, 'NO'[0:0] or 'IIII'[:n], (-4.36, 2.95-i*.25, -13.2), (0, 0, -1), .14, '#c8bfa6', E_) for i, n in enumerate((3, 4, 2, 4))]
    # knagger med frakker bak ved døra: én mer enn det er folk
    P.bar((x0+.04, 1.75, -3.3), (x0+.04, 1.75, -.3), .05, .12, '#4a3c2e'); P.bar((x1-.04, 1.75, -3.3), (x1-.04, 1.75, -.3), .05, .12, '#4a3c2e')
    for i in range(6): frakk(Q, x0+.06, 1.75, -.6-i*.5, E_, random.choice(['#2f3436', '#3a3028', '#28302c']), 1); frakk(Q, x1-.06, 1.75, -.6-i*.5, W_, random.choice(['#2f3436', '#3a3028', '#28302c']), 1)
    P.tube([(1.6, R-1.5, -1.2), (1.6, 1.15, -1.2)], .02, '#a39269', n=4); P.blob((1.6, 1.1, -1.2), .06, '#8a7a50', seg=6, rings=4)       # klokketauet
    # lysekroner
    for z in (-6, -13):
        P.rope((0, H-.2, z), (0, 3.2, z), .014, IRON, seg=1); P.torus((0, 3.15, z), .55, .03, BRASS, axis='y', n=12, m=4); [lys(Q, sin(a)*.55, 3.17, z+cos(a)*.55, .12) for a in [2*pi*i/6 for i in range(6)]]; [P.rope((0, 3.5, z), (sin(a)*.55, 3.17, z+cos(a)*.55), .008, IRON, seg=1) for a in (0, 2.1, 4.2)]
    for z in (-9.5,): P.rope((0, H-.2, z), (0, 3.5, z), .008, '#5a4c38', seg=1)
    # tang og vann som har kommet inn midtgangen
    for i in range(5): pytt(Q, rnd(-.6, .6), -1.5-i*2.6, rnd(.25, .5))
    for i in range(12): fot(Q, .2+(.12 if i % 2 else -.12), -1.2-i*.55, 2)
    for i in range(14): a, z = rnd(-.9, .9), rnd(-8, -1); Q.tube([(a, .02, z), (a+rnd(-.2, .2), .04, z+rnd(.1, .3)), (a+rnd(-.2, .2), .02, z+rnd(.3, .6))], .018, '#2a3322', n=3)
    ut('kirke', [P, Q, G], 26000, ao=1.4)

# ================================================================ fyret på Vardholmen (rundt, R 3,6 m, to etasjer)
@job
def fyr():
    P, Q, G = ny(); K = Part('Koll'); R, r0, H, H2 = 3.6, 2.4, 3.1, 6.0; N = 24
    A = lambda i: 2*pi*i/N                       # 0 = mot døra (+z), øker mot øst
    pt = lambda a, r, y: V((sin(a)*r, y, cos(a)*r-R))
    for i in range(N):
        a, b = A(i), A(i+1); n = V((-sin((a+b)/2), 0, -cos((a+b)/2)))
        for j in range(12):
            y0_, y1_ = j*.5, (j+1)*.5; rr = R; P.quad([pt(a, rr, y0_), pt(b, rr, y0_), pt(b, rr, y1_), pt(a, rr, y1_)], n, sh('#8f887a' if y0_ > 3 else '#77726a', rnd(.82, 1.08)))
        P.quad([pt(a, 0, 0), pt(a, 1.8, 0), pt(b, 1.8, 0)], UP, sh('#5f5b55', rnd(.8, 1.1))); P.quad([pt(a, 1.8, 0), pt(a, R, 0), pt(b, R, 0), pt(b, 1.8, 0)], UP, sh('#5f5b55', rnd(.8, 1.1)))
        P.quad([pt(a, 0, H2), pt(a, R, H2), pt(b, R, H2)], -UP, sh('#54463a', rnd(.8, 1.1)))
    # trapp langs veggen: fra vinkel 40° til 240°
    t0, t1, n = math.radians(45), math.radians(240), 17
    for i in range(n):
        a, b = lerp(t0, t1, i/n), lerp(t0, t1, (i+1)/n); y = H*(i+1)/n; c = weather('#6b5a44', .3)
        Q.quad([pt(a, r0, y), pt(a, R, y), pt(b, R, y), pt(b, r0, y)], UP, c); Q.quad([pt(a, r0, y-.19), pt(a, R, y-.19), pt(a, R, y), pt(a, r0, y)], V((-cos(a), 0, sin(a))), sh(c, .55)); Q.quad([pt(a, r0, y-.24), pt(b, r0, y-.24), pt(b, r0, y), pt(a, r0, y)], (-sin(a), 0, -cos(a)), sh(c, .7)); Q.quad([pt(a, r0, y-.24), pt(a, R, y-.24), pt(b, R, y-.24), pt(b, r0, y-.24)], -UP, sh(c, .5))
        if i % 2 == 0: Q.tube([pt(a, r0+.05, y), pt(a, r0+.05, y+.9)], .02, IRON, n=4, cap0=False, cap1=False)
        K.quad([pt(a, r0, H*i/n), pt(a, R, H*i/n), pt(b, R, H*(i+1)/n), pt(b, r0, H*(i+1)/n)], UP, IRON); K.quad([pt(a, r0, H*i/n-.3), pt(b, r0, H*i/n-.3), pt(b, r0, H*(i+1)/n+1.0), pt(a, r0, H*(i+1)/n+1.0)], (-sin(a), 0, -cos(a)), IRON); K.quad([pt(a, r0+.02, H*i/n-.3), pt(b, r0+.02, H*i/n-.3), pt(b, r0+.02, H*(i+1)/n+1.0), pt(a, r0+.02, H*(i+1)/n+1.0)], (sin(a), 0, cos(a)), IRON)
    P.tube([pt(lerp(t0, t1, i/16), r0+.05, H*(i+.5)/16.5+.92) for i in range(17)], .025, '#7a5a34', n=5)
    # andre golv med åpning over trappa (vinkel 115°-245°)
    oa, ob = math.radians(112), t1
    for i in range(N):
        a, b = A(i), A(i+1); m = (a+b)/2; c = weather('#6b5a44', .3)
        for ra, rb in ((0, 1.2), (1.2, r0)) if oa < m < ob else ((0, 1.2), (1.2, r0), (r0, R)):
            f = [pt(a, ra, H), pt(a, rb, H), pt(b, rb, H), pt(b, ra, H)] if ra else [pt(a, 0, H), pt(a, rb, H), pt(b, rb, H)]
            P.quad(f, UP, sh(c, rnd(.85, 1.1))); P.quad([p-UP*.14 for p in f], -UP, sh(c, .5))
        if oa < m < ob: P.quad([pt(a, r0, H-.14), pt(b, r0, H-.14), pt(b, r0, H), pt(a, r0, H)], (sin(m), 0, cos(m)), sh(c, .6))
    for k in range(9): a = lerp(oa, ob-.12, k/8); P.tube([pt(a, r0-.06, H), pt(a, r0-.06, H+.95)], .02, IRON, n=4, cap0=False)
    P.tube([pt(lerp(oa, ob-.12, k/12), r0-.06, H+.95) for k in range(13)], .028, '#7a5a34', n=5); K.grid([[pt(lerp(oa, ob-.1, k/12), r0-.06, y) for k in range(13)] for y in (H, H+1)], IRON, lambda p: V((p.x, 0, p.z+R)), both=True)
    P.quad([pt(oa, r0, H-.14), pt(oa, R, H-.14), pt(oa, R, H), pt(oa, r0, H)], (cos(oa), 0, -sin(oa)), '#4a3c2e'); K.grid([[pt(oa, r, y) for r in (r0-.06, R)] for y in (H, H+1)], IRON, (cos(oa), 0, -sin(oa)), both=True); P.tube([pt(oa, r0-.06, H+.95), pt(oa, R, H+.95)], .028, '#7a5a34', n=5)
    dor(P, 0, -.06, N_, 1.0, 2.0, '#64291f')
    # nede: olje, tau, verktøy
    for a, s, c in ((300, 1, '#4a4a44'), (318, .95, '#6d553a'), (336, 1, '#4a4a44')): q = pt(math.radians(a), 3.1, 0); barrel(P, q.x, 0, q.z, s, c)
    q = pt(math.radians(270), 3.0, 0); crate(P, q.x, 0, q.z, .7, 12); [boks(Q, q.x+rnd(-.2, .2), .7, q.z+rnd(-.2, .2), .05, .14, BRASS) for _ in range(4)]; tau(P, -1.1, 0, -5.2, .3, 5); tau(P, -1.8, 0, -4.7, .24, 3)
    with ved(P, -.9, 0, -6.45, 15): bord(P, 1.3, .6, .85, W1); oppslag(Q, 0, .85, 0, 0, 1.1); lys(Q, 0, 0, 0) if 0 else None
    with ved(Q, -.9, .85, -6.45, 15): oppslag(Q, 0, 0, 0, 0, 1.1); lys(Q, .45, 0, -.1); boks(Q, -.45, 0, -.1, .06, .16, BRASS)
    P.tube([(0, 0, -R), (0, H2, -R)], .13, '#54504a', n=8, cap0=False, cap1=False); P.tube([(.25, 1.2, -R), (.25, H2, -R)], .008, IRON, n=3)       # loddsjakt til urverket
    P.lathe((.25, .7, -R), [(.09, 0), (.09, .5)], '#4b4f52', n=8)
    # oppe: seng, pult, vindu, urverk, stige
    with ved(P, -2.35, H, -2.9, -8): seng(P, .85, 1.85, teppe='#39524a')
    with ved(P, 1.15, H, -1.25, 200): bord(P, 1.2, .6, .76, W2)
    with ved(P, .9, H, -1.95, 170): stol(P)
    with ved(Q, 1.15, H+.76, -1.25, 200): oppslag(Q, 0, 0, 0, 0, 1.2); papir(Q, .4, 0, .05, 20); papir(Q, .42, .003, .02, 50); lys(Q, -.45, 0, .1, .16); krus(Q, -.3, 0, .2)
    with ved(P, -1.65, H, -1.2, 145): ovn(P, Q, .9, H2-H)
    with ved(P, -.4, H, -.32, 180): hylle(P, 1.2, 1.9, .28, 4, f_boker, W1, Q=Q)
    P.box((-.05, H+.6, -5.25), (.9, 1.2, .55), '#4a4a48', skip='d'); [Q.torus((-.05+x, H+y, -4.96), r, .025, BRASS, axis='z', n=12, m=4) for x, y, r in ((-.15, .7, .2), (.17, .85, .13), (.12, .5, .1))]
    for s in (-.2, .2): P.bar((1.5+s*.9, H, -4.95-s*.4), (1.5+s*.9, H2+.1, -4.55-s*.4), .05, .07, '#5a4a38', up=ZU)
    for i in range(10): y = H+.28*(i+.6); q = (y-H)/2.9*.4; P.bar((1.32, y, -4.87+q), (1.68, y, -5.03+q), .03, .04, '#6b5a44')
    P.quad([(1.1, H2-.01, -5.0), (1.9, H2-.01, -5.0), (1.9, H2-.01, -4.2), (1.1, H2-.01, -4.2)], -UP, '#1c2224', ao=False)
    for a in (90, 270, 20): n = V((-sin(math.radians(a)), 0, -cos(math.radians(a)))); 
    vindu(P, G, (-3.5, H+1.5, -R), E_, .6, .9); vindu(P, G, (3.5, 1.7, -R), W_, .5, .8) if 0 else None
    henglampe(Q, -1.2, H+2.15, -3.4, H2, 1.5); henglampe(Q, -1.3, 2.3, -3.2, H-.14, 1.3)
    for i in range(5): strek(Q, [(-.35+.1*i, H+1.7, -.03), (-.35+.1*i, H+1.95, -.03)], N_, .02, '#5a1f24', .01) if 0 else None
    ut('fyr', [P, Q, G, K], 15000)

# ================================================================ Signes bu (4,4 x 5,2 m)
@job
def bu():
    P, Q, G = ny(); L = Part('Planke'); S = Part('Stol'); H = 2.3; x0, x1, z0, z1 = -2.2, 2.2, -5.2, 0; R = 3.4
    golv(P, x0, x1, z0, z1, '#7a664c', .22, amt=.5); rom4(P, x0, x1, z0, z1, H, '#6f6350', 'v', 'ew'); 
    for z, n in ((z0, S_), (z1, N_)): panel(P, (x0, 0, z), (x1, 0, z), 0, gable(H, R), n, '#6f6350', .35)
    for s in (-1, 1):
        for j in range(6): za, zb = lerp(z0, z1, j/6), lerp(z0, z1, (j+1)/6); k = weather('#54473a', .3); P.quad([(s*2.2, H, za), (s*2.2, H, zb), (0, R, zb), (0, R, za)], (-s*.45, -.9, 0), k)
    for z in (-1.4, -3.8): P.bar((x0, H-.04, z), (x1, H-.04, z), .14, .16, '#4a3c2e', skip_ends=True)
    dor(P, 0, z1, N_, .9, 1.9, '#39524a'); vindu(P, G, (0, 1.45, z0), S_, 1.2, .95, nx=3); vindu(P, G, (x1, 1.45, -1.6), W_, .7, .8); gardin(Q, (0, 1.45, z0), S_, 1.2, .95, '#8a8068')
    with ved(P, 0, 0, z0+.42): bord(P, 1.5, .7, .76, W2)
    with ved(S, .1, 0, z0+1.15, 6): stol(S)
    papir(Q, -.1, .762, z0+.45, 4, .3, .22, linjer=4); papir(Q, .32, .762, z0+.38, -14); papir(Q, .36, .765, z0+.42, 9); lys(Q, -.55, .76, z0+.3, .15); boks(Q, .6, .76, z0+.25, .045, .1, '#39524a')
    for i in range(6): a = 2*pi*i/6; Q.tube([(.6+sin(a)*.02, .8, z0+.25+cos(a)*.02), (.6+sin(a)*.05, .96, z0+.25+cos(a)*.05)], .006, '#a07830', n=3)
    Q.tube([(.05, .775, z0+.5), (.2, .775, z0+.46)], .007, '#a07830', n=4)
    with ved(P, -1.65, 0, -3.95): seng(P, .85, 1.85, teppe='#48505a')
    with ved(P, -1.72, 0, -1.7, 90): kiste(P, .95, '#4c5a52')
    with ved(P, 1.75, 0, -3.3, -90): ovn(P, Q, .85, 2.7)
    with ved(P, 2.02, 1.35, -2.5, -90) if 0 else ved(P, -2.06, 1.3, -2.55, 90): hylle(P, 1.3, .8, .22, 2, f_boker, W1, Q=Q)
    # kart på veggen, loddsnorer på knagger, støvler
    ramme(Q, (x1, 1.5, -.75), W_, .8, .6, motiv='#b8ab86'); ramme(Q, (-1.3, 1.55, z1), N_, .4, .5, motiv='#6a5c48')
    Q.quad([(x0+.03, 1.0, -1.15), (x0+.03, 1.0, -.25), (x0+.03, 1.75, -.25), (x0+.03, 1.75, -1.15)], E_, '#bfb08a', ao=False)
    for i in range(9): z, y = rnd(-1.05, -.35), rnd(1.08, 1.68); r = rnd(.03, .08); strek(Q, [(x0+.03, y+cos(a*pi/3)*r, z+sin(a*pi/3)*r*1.3) for a in range(7)], E_, .008, '#3a3228', .008)
    for i, z in enumerate((-4.6, -4.35, -4.1)): Q.torus((x1-.1, 1.4, z), .13, .025, '#9a8557', axis='x', n=9, m=4); lodd(Q, x1-.12, 1.0, z, 1)
    boots(Q, .75, 0, -.35); teppe(P, .1, -2.4, 1.3, 1.9, '#48505a', '#8a7a5a'); henglampe(Q, .1, 1.78, -2.5, H, 1.3)
    frakk(Q, 1.2, 1.7, z1-.03, N_, '#4a4030'); krus(Q, -.35, .76, z0+.6); tallerken(Q, 1.35, .0, -4.6)
    # løs planke med hulrom under
    L.box((1.35, .012, -1.9), (.24, .03, .85), '#8a7454'); P.quad([(1.23, .006, -2.33), (1.47, .006, -2.33), (1.47, .006, -1.47), (1.23, .006, -1.47)], UP, '#0c0a08', ao=False); lodd(Q, 1.35, -.02, -1.95, .3)
    ut('bu', [P, Q, G, L, S], 9000)
def gable(H, R): return lambda s: H+(R-H)*(1-abs(2*s-1))-.02

# ================================================================ Klokkerhola: gang, tre kammer
@job
def hule():
    P, Q, _ = ny(); H_ = Part('Haand'); c0 = '#59524e'
    # (x, z, halv bredde, høyde)
    sti = [(0, 1.0, 1.0, 2.2), (0, 0, 1.1, 2.3), (.1, -1.5, 1.0, 2.1), (.4, -3, .95, 2.0), (.9, -4.5, 1.3, 2.3), (1.3, -6, 2.6, 3.2), (1.5, -7.6, 3.5, 4.0), (1.4, -9.4, 3.6, 4.2), (1.1, -11, 2.7, 3.4), (.5, -12.4, 1.45, 2.7), (-.4, -13.8, 1.1, 2.4), (-1.5, -15.2, 1.05, 2.35), (-2.7, -16.4, 1.2, 2.5), (-4.0, -17.8, 2.4, 3.0), (-5.0, -19.6, 3.8, 4.6), (-5.4, -21.6, 4.2, 5.2), (-5.2, -23.6, 3.6, 4.5), (-4.6, -25.2, 2.0, 3.0), (-3.8, -26.6, 1.1, 2.4), (-3.4, -28.2, 1.05, 2.35), (-3.2, -29.8, 1.1, 2.4), (-3.2, -31.2, 2.1, 3.0), (-3.2, -32.8, 2.7, 3.6), (-3.2, -34.4, 2.2, 3.0), (-3.2, -35.4, 1.0, 1.8)]
    n = 16; rows = []; cen = []
    for i, (x, z, w, h) in enumerate(sti):
        a, b = V((sti[max(0, i-1)][0], 0, sti[max(0, i-1)][1])), V((sti[min(len(sti)-1, i+1)][0], 0, sti[min(len(sti)-1, i+1)][1])); d = (b-a).normalized(); s = V((-d.z, 0, d.x)); r = []
        for j in range(n):
            t = 2*pi*(j+.5)/n; u, v = sin(t), -cos(t); wob = 1+.13*nz((x*3+j, z*.9, j*1.7), .6)+rnd(-.05, .05)
            y = h*.42+v*h*.58*wob; q = V((x, 0, z))+s*u*w*wob*1.06; q.y = max(y, .03*nz((q.x, 0, q.z), 2)) if v < .1 else y; r.append(q)
        rows.append(r); cen.append(V((x, h*.4, z)))
    for i in range(len(rows)-1):
        for j in range(n):
            k = (j+1) % n; f = [rows[i][j], rows[i][k], rows[i+1][k], rows[i+1][j]]; ce = sum(f, V((0, 0, 0)))/4; m = (cen[i]+cen[i+1])/2; col_ = sh(mix(c0, '#6e6250', max(0, nz(ce, .8))), rnd(.7, 1.15))
            if ce.y < .15: col_ = sh('#4a433c', rnd(.75, 1.1))
            P.quad([f[0], f[1], f[2]], m-ce, col_); P.quad([f[0], f[2], f[3]], m-ce, sh(col_, rnd(.88, 1.1)))
    P.quad(rows[-1], S_, sh(c0, .5), tri=True); P.quad(rows[0], N_, '#9aa8ac', tri=True, mat=1)          # dagslys i inngangen
    # berghyller med rissinger
    def helle(x, z, r, w, h, y=.5):
        with ved(P, x, y, z, r): P.box((0, h/2, -.14), (w, h, .28), '#6a625a', wob=.03, taper=.93); 
    def riss(x, z, r, y, fig, s=1, c='#b9a684'):
        with ved(Q, x, y, z, r): 
            for l in fig: strek(Q, [(a*s, b*s, .0) for a, b in l], S_, .026*s, c, .035)
    baat = [[(-.3, .05), (-.2, -.06), (.2, -.06), (.32, .08)], [(-.15, -.05), (-.15, .12)], [(0, -.05), (0, .12)], [(.15, -.05), (.15, .12)]]; sol = [[(sin(a*pi/4)*.12, cos(a*pi/4)*.12) for a in range(9)]]+[[(sin(a*pi/3)*.15, cos(a*pi/3)*.15), (sin(a*pi/3)*.24, cos(a*pi/3)*.24)] for a in range(6)]
    hval = [[(-.45, 0), (-.25, .13), (.1, .14), (.35, .02), (.5, .14)], [(.35, .02), (.52, -.08)], [(-.45, 0), (-.2, -.1), (.1, -.08), (.35, .02)], [(-.3, .03), (-.27, .03)]]
    def hand(g=1.0): o = lambda: rnd(-.05, .05)*g; return [[(-.09, -.2), (-.1+o(), 0), (-.16+o(), .14)], [(.09, -.2), (.1+o(), 0), (.2+o(), .06)]]+[[(-.09+.06*i+o(), .02), (-.12+.08*i+o(), .22+.05*(1-abs(i-1.5)/1.5)+o())] for i in range(4)]+[[(-.1, 0), (.1, 0)]]
    lodd_ = [[(0, .4), (0, .05)], [(-.05, .05), (.05, .05), (.08, -.15), (-.08, -.15), (-.05, .05)]]
    helle(-1.55, -8.6, 78, 2.3, 1.9); helle(4.5, -8.9, -80, 2.4, 1.9); helle(3.2, -10.9, -35, 1.3, 1.4, .3)
    riss(-1.55, -8.2, 78, 1.7, sol); riss(-1.6, -9.1, 78, 1.2, baat); riss(-1.6, -8.3, 78, 1.1, baat, .8); riss(4.5, -9.4, -80, 1.6, hval, 1.1); riss(4.5, -8.4, -80, 1.15, baat, .9); riss(4.5, -8.3, -80, 1.85, sol, .7)
    # kammer to: tjern, hender som blir bedre
    P.quad([(-6.3+sin(a*pi/7)*2.0*rnd(.85, 1.1), .06, -21.4+cos(a*pi/7)*1.9*rnd(.85, 1.1)) for a in range(14)], UP, '#0d1618', ao=False); [P.blob((-6.3+sin(a*pi/7)*2.05, .03, -21.4+cos(a*pi/7)*1.95), (rnd(.15, .32), rnd(.08, .2), rnd(.15, .3)), '#4f4843', seg=6, rings=3, wob=.15) for a in range(14)]
    helle(-1.55, -20.6, -75, 1.7, 2.0, .3); helle(-1.7, -22.6, -100, 1.7, 2.0, .3); helle(-4.4, -25.0, 8, 1.4, 1.6, .5) if 0 else None
    for i in range(3): riss(-1.6-.03*i, -20.1-.5*i, -75, 1.35+.12*(i % 2), hand(1.6-.5*i), .8)
    for i in range(3): riss(-1.75+.02*i, -22.1-.5*i, -100, 1.4+.1*(i % 2), hand(.5-.2*i), .85)
    # innerst: den perfekte hånda i en slipt flate, og loddet
    helle(-3.2, -35.0, 0, 2.0, 2.2, .3); riss(-3.2, -34.99, 0, 1.55, hand(0), 1.25, '#d8c8a4'); riss(-3.85, -34.99, 0, 1.4, lodd_, .8)
    P.lathe((-3.2, 0, -33.6), [(.5, 0), (.42, .5), (.48, .62)], '#6a625a', n=7, jit=.12); [lys(Q, -3.2+sin(a)*.3, .62, -33.6+cos(a)*.3, rnd(.03, .09), False) for a in (0, 1.4, 2.7, 4.1, 5.2)]
    for q in ((-2.0, -32.2), (-4.4, -32.0)): [Q.bar((q[0], .02, q[1]), (q[0]+rnd(-.3, .3), .06, q[1]+rnd(-.3, .3)), .03, .03, '#b8ad92') for _ in range(4)]
    # drypstein og steiner
    for x, z, h in ((3.2, -7, 3.5), (.2, -9.8, 4.0), (2.4, -10.2, 3.6), (-7.2, -19.8, 4), (-4.2, -22.4, 4.9), (-6.6, -23.6, 4.2), (-3.3, -20.4, 4.3), (-5.6, -20.6, 5.0)): L_ = rnd(.5, 1.3); Q.spike((x, h, z), (x+rnd(-.06, .06), h-L_, z), rnd(.09, .2), [sh(c0, .7), '#8a8070'], n=5)
    for x, z in ((3.6, -7.0), (-.9, -7.2), (3.3, -10.6), (-2.6, -19.2), (-7.8, -20.0), (-2.6, -24.2), (-1.5, -32.0), (-5.0, -33.4)): P.blob((x, .1, z), (rnd(.3, .6), rnd(.25, .5), rnd(.3, .6)), sh(c0, rnd(.8, 1.1)), seg=6, rings=4, wob=.18)
    for k in (.0,): strek(H_, [(0, 0, 0), (0, .01, 0)], S_, .01)
    H_.v, H_.f, H_.c, H_.m, H_.j, H_.ao = [], [], [], [], [], []
    for l in hand(0): strek(H_, [(a*1.25, b*1.25, 0) for a, b in l], S_, .032, '#e2d4b0', .0)
    ut('hule', [P, Q, H_], 9000, ao=1.6, lo=.3)

# ================================================================ Iskjelleren (7,6 x 15 m, tønnehvelv)
def isblokk(P, x, y, z, w=1.05, h=.95, d=1.05):
    k = mix('#7f9aa0', '#a9bfc0', rnd(0, 1)); P.box((x, y+h/2, z), (w, h, d), [sh(k, .6)]*4+[k]*4, wob=.025)
@job
def iskjeller():
    P, Q, _ = ny(); x0, x1, z0, z1 = -3.8, 3.8, -15, 0; c = '#5c6062'; hv = 1.9; top = 3.5
    heller(P, x0, x1, z0, z1, '#54575a', 1.0); 
    for x, n in ((x0, E_), (x1, W_)): vegg(P, (x, 0, z0), (x, 0, z1), hv, n, c, 's')
    ar = [V((x0+(x1-x0)*i/8, hv+(top-hv)*sin(pi*i/8)**.8, 0)) for i in range(9)]
    for i in range(8):
        for j in range(11): za, zb = lerp(z0, z1, j/11), lerp(z0, z1, (j+1)/11); P.quad([ar[i]+ZU*za, ar[i+1]+ZU*za, ar[i+1]+ZU*zb, ar[i]+ZU*zb], V((0, 1.2, 0))-(ar[i]+ar[i+1])/2, sh(c, rnd(.6, 1.05)))
    for z, n in ((z0, S_), (z1, N_)): vegg(P, (x0, 0, z), (x1, 0, z), hv, n, c, 's'); [P.quad([ar[i]+ZU*z, ar[i+1]+ZU*z, V((ar[i+1].x, hv, z)), V((ar[i].x, hv, z))], n, sh(c, rnd(.7, 1))) for i in range(8)]
    dor(P, 0, z1, N_, 1.3, 2.1, '#4a4f50', trim='#3a3c3e'); [P.bar((-.7, y, z1-.12), (.7, y, z1-.12), .05, .1, IRON) for y in (.5, 1.5)]
    # sagflis på golvet, isstabler langs sidene med gang i midten
    for i in range(26): pytt(Q, rnd(-3.2, 3.2), rnd(-14, -1), rnd(.25, .6), .012+.0005*i, sh('#8a7752', rnd(.6, .95)))
    aapne = {(-1, 3), (1, 5), (-1, 6)}
    for j in range(9):
        z = -2.4-j*1.32
        for s in (-1, 1):
            if (s, j) in aapne: continue
            for lag in range(2 if j % 3 else 3):
                for q in range(2):
                    if lag == 2 and q == 1: continue
                    isblokk(P, s*(3.25-q*1.08), lag*.96, z, 1.0+rnd(-.05, .05), .94, 1.1)
    for s, j in aapne: P.box((s*2.7, .04, -2.4-j*1.32), (1.4, .08, 1.25), '#4a3c2c', skip='d')      # paller for de store blokkene
    # frakker, støvler og nummer mellom stablene
    P.bar((x0+.05, 1.72, -1.7), (x0+.05, 1.72, -.3), .05, .1, '#4a3c2e'); [frakk(Q, x0+.08, 1.7, -.45-i*.4, E_, random.choice(['#2f3436', '#3a3028', '#28302c'])) for i in range(4)]; [boots(Q, x0+.35, 0, -.5-i*.4) for i in range(3)]
    for i in range(4): papir(Q, x0+.42+.0, 1.15, -.45-i*.4, 90, .07, .1, linjer=1) if 0 else Q.quad([(x0+.2, 1.0, -.5-i*.4), (x0+.2, 1.0, -.4-i*.4), (x0+.2, 1.1, -.4-i*.4), (x0+.2, 1.1, -.5-i*.4)], E_, PAPER, ao=False)
    # pult med register innerst
    with ved(P, 0, 0, -13.7): bord(P, 1.7, .75, .8, '#54483a')
    with ved(P, 0, 0, -14.4, 180): stol(P, '#4a4036')
    oppslag(Q, -.1, .8, -13.65, 180, 1.4); lys(Q, .6, .8, -13.8, .12); papir(Q, .45, .802, -13.5, 170); boks(Q, -.65, .8, -13.8, .05, .12, IRON); [bok(Q, -.6, .8+.04*i, -13.5, rnd(-20, 20)) for i in range(3)]
    # den tomme kassa med navnet ditt
    with ved(P, 1.9, 0, -13.2, -25): P.box((0, .03, 0), (.8, .06, 2.0), '#6b5a40'); [P.box((x, .25, 0), (.05, .5, 2.0), weather('#80694a', .3)) for x in (-.4, .4)]; [P.box((0, .25, z), (.8, .5, .05), weather('#80694a', .3)) for z in (-1, 1)]; text(P, 'AARVIK', (-.43, .27, 0), (0, 0, 1), .14, '#241a12', W_)
    # kroker i taket og issag
    for z in (-3.5, -7.5, -11): Q.rope((0, top, z), (0, 2.5, z), .012, IRON, seg=1); Q.tube([(0, 2.5, z), (.08, 2.38, z), (0, 2.28, z), (-.07, 2.36, z)], .014, IRON, n=4)
    P.bar((x1-.12, .2, -.6), (x1-.12, 1.6, -1.0), .02, .16, '#6a6e70', up=XU); henglampe(Q, 0, 2.35, -1.6, top-.2, 1.3); henglampe(Q, 0, 2.35, -13.6, top-.2, 1.3)
    for i in range(16): x = rnd(-3, 3); Q.spike((x, top-.02-abs(x)*.35, -rnd(1, 14)), (x, top-.3-abs(x)*.35-rnd(.1, .4), -rnd(1, 14)), .04, '#a9c4c8', n=4) if 0 else None
    for i in range(18): z = -rnd(1, 14); x = rnd(-3.2, 3.2); y = hv+(top-hv)*max(0, 1-(x/3.8)**2)**.5; Q.spike((x, y, z), (x, y-rnd(.2, .6), z), rnd(.03, .06), ['#7f9aa0', '#c0d4d4'], n=4)
    for i in range(9): fot(Q, .25+(.12 if i % 2 else -.12), -8.2+i*.62, 180)
    ut('iskjeller', [P, Q], 14000)

# ================================================================ Brevrommet (4,6 x 17 m, 5 m høyt)
@job
def brev():
    P, Q, _ = ny(); x0, x1, z0, z1 = -2.3, 2.3, -17, 0; H = 5.0
    heller(P, x0, x1, z0, z1, '#4d5155', 1.15); himling(P, x0, x1, z0, z1, H, '#2c2824', 2.1); rom4(P, x0, x1, z0, z1, H, '#4a443c', 'p', 'ns'); rom4(P, x0, x1, z0, z1, H, '#2c2824', 'p', 'ew')
    dor(P, 0, z1, N_, 1.0, 2.1, '#4b4f52', trim='#6a6e70')
    # hyller fra golv til tak. De eldste nærmest døra er strek på rått papir, de nyeste er pene bunter
    for s in (-1, 1):
        for i in range(8):
            z = -1.35-i*1.95; t = i/7
            with ved(P, s*(x1-.2), 0, z, -90*s): hylle(P, 1.92, 4.75, .36, 11, lambda Q_, a, b, y, d, r, t=t: f_brev(Q_, a, b, y, d, r, .6+.5*t, mix('#8f8468', '#d6caa6', t)), '#54463a', rygg=False, Q=Q)
    # haug på golvet som vokser innover
    for i in range(130): t = rnd(0, 1)**.7; z = -1.5-t*13.5; x = rnd(-1.5, 1.5)*(.55+.45*t); x = x if abs(x) > .45 else x+(.6 if x > 0 else -.6); papir(Q, x, .004+rnd(0, .02), z, rnd(0, 360), linjer=random.choice([2, 4, 5]))
    for i in range(16): z = -rnd(4, 15); s = random.choice([-1, 1]); Q.box((s*rnd(1.0, 1.5), rnd(.06, .16), z), (.2, rnd(.12, .3), .28), sh(PAPER, rnd(.6, .95)), rot=RY(rnd(-40, 40)), skip='d')
    # stige på skinne
    for q in (-.2, .2): P.bar((1.15, 0, -6.5+q), (1.85, 4.2, -6.5+q), .05, .06, '#6b5640', up=ZU)
    for i in range(12): t = (i+.8)/13; P.bar((1.15+.7*t, 4.2*t, -6.7), (1.15+.7*t, 4.2*t, -6.3), .03, .04, '#7a6448')
    # skrivebordet innerst, med lampe og brevet som er under arbeid
    with ved(P, 0, 0, -15.5): bord(P, 1.9, .85, .78, '#5a4028'); P.box((-.7, .4, 0), (.42, .72, .7), '#4a3420'); P.box((.7, .4, 0), (.42, .72, .7), '#4a3420')
    with ved(P, 0, 0, -16.3, 180): stol(P, '#4a3626')
    papir(Q, 0, .785, -15.45, 180, .22, .3, '#d8cca8', 7); [papir(Q, .45+rnd(-.1, .1), .785+.003*i, -15.5+rnd(-.08, .08), 170+rnd(-15, 15)) for i in range(6)]; lys(Q, -.65, .78, -15.6, .2); lys(Q, .8, .78, -15.7, .1); P.lathe((.22, .78, -15.7), [(.04, 0), (.045, .05), (.02, .07)], '#1c1a20', n=7); Q.tube([(.13, .79, -15.42), (.24, .92, -15.5)], .006, '#a07830', n=4)
    ramme(Q, (0, 2.3, z0), S_, 1.5, 1.1, motiv='#b8ab86'); [strek(Q, [(-.6+.2*i, 2.0+rnd(0, .1), z0+.035), (-.5+.2*i, 2.5+rnd(-.1, .1), z0+.035)], S_, .01, '#3a3228', .01) for i in range(7)]
    henglampe(Q, 0, 2.6, -4, H, 1.6); henglampe(Q, 0, 2.6, -10, H, 1.6)
    ut('brev', [P, Q], 34000, ao=.9)

# ================================================================ D/S «Fremad»: gang, tre like lugarer, messa
SEG = 10.0
@job
def fremad():
    P, Q, _ = ny(); S1, S2, S3 = Part('Sover1'), Part('Sover2'), Part('Sover3'); D = Part('Doer'); H = 2.35; w = 2.3; hv = '#7f8274'; dekk = '#4a3a30'
    def plate(x0, x1, z0, z1):
        n = max(1, round((z1-z0)/.95))
        for i in range(max(2, round((x1-x0)/.5))):
            m = max(2, round((x1-x0)/.5)); [P.quad([(lerp(x0, x1, i/m), 0, lerp(z0, z1, j/n)), (lerp(x0, x1, (i+1)/m), 0, lerp(z0, z1, j/n)), (lerp(x0, x1, (i+1)/m), 0, lerp(z0, z1, (j+1)/n)), (lerp(x0, x1, i/m), 0, lerp(z0, z1, (j+1)/n))], UP, sh(dekk, .8 if (i+j) % 2 else 1.0)) for j in range(n)]
        for j in range(n): [P.quad([(lerp(x0, x1, i/3), H, lerp(z0, z1, j/n)), (lerp(x0, x1, (i+1)/3), H, lerp(z0, z1, j/n)), (lerp(x0, x1, (i+1)/3), H, lerp(z0, z1, (j+1)/n)), (lerp(x0, x1, i/3), H, lerp(z0, z1, (j+1)/n))], -UP, sh(hv, rnd(.6, .85))) for i in range(3)]
        for s in (-1, 1):
            x = x1 if s > 0 else x0
            for j in range(n):
                for a, b in ((0, 1.1), (1.1, H)): P.quad([(x, a, lerp(z0, z1, j/n)), (x, a, lerp(z0, z1, (j+1)/n)), (x, b, lerp(z0, z1, (j+1)/n)), (x, b, lerp(z0, z1, j/n))], (-s, 0, 0), sh('#39463f' if a == 0 else hv, rnd(.8, 1.08)))
        for j in range(n+1): z = lerp(z0, z1, j/n); P.bar((x0, H-.06, z), (x1, H-.06, z), .07, .12, sh(hv, .6), skip_ends=True)
    def skott(z, x0, x1, dw=.45, dh=1.95):         # tverrskott med åpning
        for n, o in ((S_, .05), (N_, -.05)):
            for a, b, c, d in ((x0, -dw, 0, H), (dw, x1, 0, H), (-dw, dw, dh, H)):
                P.quad([(a, c, z+o), (b, c, z+o), (b, d, z+o), (a, d, z+o)], n, sh(hv, rnd(.75, .95)))
        for s in (-1, 1): P.box((s*(dw+.03), dh/2, z), (.08, dh, .18), '#5a5048', skip='d')
        P.box((0, dh+.03, z), (dw*2+.16, .08, .18), '#5a5048'); [P.blob((s*(dw+.2), y, z+.06), .022, '#4a4038', seg=5, rings=2) for s in (-1, 1) for y in (.3, .8, 1.3, 1.8)]
    # inngang under leideren
    plate(-w, w, -4, 0); vegg(P, (-w, 0, 0), (w, 0, 0), H, N_, hv, 'p'); skott(-4, -w, w)
    for s in (-.28, .28): P.bar((s, 0, -.7), (s, H, -.1), .05, .1, '#5a5048', up=ZU)
    for i in range(8): t = (i+.7)/8.5; P.box((0, H*t, -.7+.6*t), (.56, .03, .16), '#6a5a4a')
    P.quad([(-.5, H-.005, -.9), (.5, H-.005, -.9), (.5, H-.005, 0), (-.5, H-.005, 0)], -UP, '#3a4850', mat=1, ao=False); [frakk(Q, -w+.05, 1.75, -1.0-i*.5, E_, '#2a2e30', 1) for i in range(5)]; tau(P, 1.7, 0, -.8, .3, 5); crate(P, 1.7, 0, -2.4, .7, 10)
    ramme(Q, (w, 1.5, -1.6), W_, .5, .7, motiv='#b8ab86'); P.box((w-.05, 1.0, -3.0), (.06, .5, .8), '#4a3c2c')
    # tre helt like lugarer. Frøet settes likt, så de er like til siste flekk
    for k in range(3):
        random.seed(1911); z = -4-SEG*k; plate(-w, w, z-SEG, z); skott(z-SEG, -w, w)
        for s in (-1, 1):
            for kol in range(4):
                zc = z-1.35-kol*2.42
                for e in (-1.0, 1.0): P.tube([(s*(w-.82), 0, zc+e), (s*(w-.82), H, zc+e)], .025, '#4a4a46', n=5, cap0=False, cap1=False)
                for et in range(3):
                    y = .28+et*.68; P.box((s*(w-.42), y, zc), (.8, .05, 2.0), '#5a4a38'); P.box((s*(w-.42), y+.08, zc), (.74, .11, 1.94), '#8f8468', skip='d'); P.box((s*(w-.81), y+.07, zc), (.025, .16, 1.98), '#6a5842', skip='')
                    c = random.choice(['#3f4a4c', '#4c4440', '#3a4640']); r = [[V((s*(w-.42)+x*.38, y+.15+(.035 if abs(x) < .9 else -.02)+rnd(-.01, .01), zc+q)) for x in (-1, -.5, .5, 1)] for q in (-.95, -.3, .5)]; Q.grid(r, lambda p: sh(c, rnd(.8, 1.15)), ('ref', (0, 1, 0))); Q.blob((s*(w-.42), y+.18, zc+.76), (.25, .06, .15), '#a59a80', seg=6, rings=3)
                    lag = (S1, S2, S3)[(kol*5+et*3+(s > 0)*2) % 3]; q = V((s*(w-.42), y+.2, zc))      # den som ligger der
                    lag.blob(q+V((0, .0, -.15)), (.27, .17, .8), c, seg=7, rings=5); lag.blob(q+V((0, .06, .76)), (.1, .1, .13), '#5a5f58', seg=6, rings=4); lag.blob(q+V((0, .10, .82)), (.105, .09, .11), '#1c1a18', seg=6, rings=3)
                    if et == 0 and rnd(0, 1) < .6: boots(Q, s*(w-1.0), 0, zc+rnd(-.6, .6))
                    if rnd(0, 1) < .5: Q.quad([(s*(w-.02), y+.32, zc-.1), (s*(w-.02), y+.32, zc+.05), (s*(w-.02), y+.5, zc+.05), (s*(w-.02), y+.5, zc-.1)], (-s, 0, 0), PAPER, ao=False)
        henglampe(Q, 0, 1.93, z-SEG/2, H, 1.2); benk_z = z-SEG/2
    # messa
    random.seed(70); z = -4-SEG*3; X = 3.4; plate(-X, X, z-7.5, z-.05); vegg(P, (-X, 0, z-.06), (-.5, 0, z-.06), H, N_, hv, 'p', list_=False); vegg(P, (.5, 0, z-.06), (X, 0, z-.06), H, N_, hv, 'p', list_=False); vegg(P, (-X, 0, z-7.5), (X, 0, z-7.5), H, S_, hv, 'p', list_=False)
    with ved(P, 0, 0, z-3.7, 90): bord(P, 4.6, 1.0, .76, '#6a5238')
    for s in (-1, 1):
        with ved(P, s*.95, 0, z-3.7, 90): benk(P, 4.4)
    with ved(P, 0, 0, z-6.45, 180): stol(P, '#5a4430')
    zt = z-5.7; tallerken(Q, 0, .765, zt, '#d0c8b4', .15); krus(Q, .25, .765, zt+.05, '#c8c0a8'); [Q.box((x, .77, zt), (.015, .008, .2), '#9a9a90', ao=False) for x in (-.2, .19)]; papir(Q, 0, .765, zt+.27, 0, .12, .07, linjer=1); lys(Q, -.3, .765, zt+.3, .2); lys(Q, .32, .765, zt+.3, .2); Q.blob((0, .8, zt), (.08, .03, .06), '#7a5a40', seg=6, rings=3)
    for s in (-1, 1):
        for i in range(3): zz = z-1.6-i*2.1; P.lathe((s*(X-.04), 1.5, zz), [(.2, 0), (.2, .06), (.15, .07)], BRASS, n=12, axis='x') if 0 else P.torus((s*(X-.03), 1.5, zz), .2, .035, BRASS, axis='x', n=12, m=4); Q.quad([(s*(X-.02), 1.5+cos(a*pi/6)*.18, zz+sin(a*pi/6)*.18) for a in range(12)], (-s, 0, 0), '#22343a', mat=1, jit=0)
    ramme(Q, (0, 1.55, z-7.5), S_, 1.2, .8, motiv='#43504a'); P.box((-2.6, .5, z-7.0), (1.3, 1.0, .7), '#4a4640', skip='d'); [tallerken(Q, -2.8+.0*i, 1.0+.015*i, z-7.0) for i in range(8)]; Q.lathe((-2.3, 1.0, z-7.0), [(.16, 0), (.18, .25)], '#5a5650', n=9)
    P.box((2.7, .9, z-7.15), (.9, 1.8, .5), '#4a4a48', skip='d'); henglampe(Q, 0, 1.95, z-3.7, H, 1.4)
    for s in (-.28, .28): P.bar((2.7+s, 0, z-1.1), (2.7+s, H, z-.5), .05, .1, '#5a5048', up=ZU)
    for i in range(8): t = (i+.7)/8.5; P.box((2.7, H*t, z-1.1+.6*t), (.56, .03, .16), '#6a5a4a')
    D.box((0, .97, z), (.86, 1.9, .06), '#54584c'); D.torus((0, 1.05, z+.07), .14, .02, BRASS, axis='z', n=10, m=4)       # vanntett dør til messa
    ut('fremad', [P, Q, S1, S2, S3, D], 34000, ao=.8)
