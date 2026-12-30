"""Ting som står ute i landskapet, mellom husene og funnstedene: knauser, veltede trær, ruiner, vrak og spor etter folk.
scripts/world/landskap.gd setter dem ut langs stiene etter listene i data/places.json (islands.<øy>.langs)."""
from kit_props import *
from pr_buildings import barrel, crate, ggrade, N_, S_, E_, W_, XU, ZU
from pr_small import boulder
from pr_stil import column, coil, tarp, pot
from pr_harbors import RUST, IRON, BONE, WH, BK_
from pr_sites import rib
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
GR, TJ, MOSE = '#6b6153', '#2f2925', '#48442a'
def ut(n, P, b=2000, **k): build(n, P, **dict(dict(ao=.6, lo=.38, ground=0, budget=b, var=.18, vs=3, grade=ggrade(hi=.9, amt=.5)), **k))
def stein(P, x, y, z, s, f=.7, c='#4f4b4b', seg=6): P.blob((x, y, z), (s, s*f, s*rnd(.75, 1)), lambda p, k=sh(c, rnd(.75, 1.2)): mix(k, MOSE, .6*smooth(.2, .9, p.y)), seg=seg, rings=3, wob=.15)
def rekke(P, pts, h, w=.5, hull=None):
    """tørrmur gjennom punktene, h = høyde som funksjon av andel"""
    tot = sum((V(b)-V(a)).length for a, b in zip(pts, pts[1:])); go = 0
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); L = (b-a).length; n = max(1, int(L/.62)); r = Matrix.Rotation(math.atan2(-(b-a).z, (b-a).x), 4, 'Y')
        for i in range(n):
            t = (go+L*(i+.5)/n)/tot
            if hull and hull(t): continue
            H = h(t)*rnd(.85, 1.1); k = max(1, round(H/.36))
            for j in range(k):
                p = a.lerp(b, (i+.5+(.22 if j % 2 else -.1))/n); P.box((p.x+rnd(-.05, .05), H*(j+.5)/k-.05, p.z+rnd(-.05, .05)), (L/n*rnd(.9, 1.12), H/k*1.04, w*rnd(.8, 1.15)*(1-.12*j)), mix(sh('#5c5854', rnd(.65, 1.2)), MOSE, rnd(0, .5) if j == k-1 else 0), rot=r, wob=.045, skip='d')
        go += L
def poly(n, r, a0=0, a1=2*pi, el=1): return [V((cos(a0+(a1-a0)*i/n)*r, 0, sin(a0+(a1-a0)*i/n)*r*el)) for i in range(n+1)]

# ---------------------------------------------------------------- natur
def knaus(name, seed, L, D, n, hmax):
    def f():
        random.seed(seed); P = Part('Knaus')
        for i in range(n): a = rnd(0, 6.28); q = rnd(0, 1); column(P, cos(a)*L*q, sin(a)*D*q, rnd(1.0, 1.9), hmax*(1-.65*q)*rnd(.7, 1.1), lean=(.05, .02), n=6, cut=.3, y0=-2.2, top='#4b472e')
        for i in range(9): a = rnd(0, 6.28); stein(P, cos(a)*(L+1.1), .05, sin(a)*(D+1.0), rnd(.25, .6))
        ut(name, P, 900, ao=1.2, lo=.36)
    JOBS[name] = f
knaus('knaus_a', 5, 2.6, 1.5, 9, 2.1); knaus('knaus_b', 8, 1.5, 1.2, 6, 3.1); knaus('knaus_c', 17, 3.6, 1.7, 9, 1.1)
@job
def stokk():             # veltet stamme med kjuker, og rota i været
    P = Part('Stokk'); c = '#4a4038'
    P.tube([(-2.9, .45, 0), (-1, .42, .1), (1, .34, .02), (2.9, .22, -.15)], [.42, .36, .29, .2], lambda p: mix(sh(c, rnd(.8, 1.1)), MOSE, .8*smooth(.3, .75, p.y)), n=8)
    for i in range(9): a = i*.72; P.tube([(-2.8, .5, 0), (-3.1, .5+sin(a)*.6, cos(a)*.6), (-3.0+rnd(-.3, .1), .5+sin(a)*rnd(1.0, 1.5), cos(a)*rnd(1.0, 1.4))], [.16, .1, .03], sh(c, .8), n=4)
    for x, l in ((-.2, 1.2), (1.1, .9), (2.0, 1.1)): P.tube([(x, .4, 0), (x+.3, .4+l*.6, .3*(-1)**int(x*3)), (x+.7, .4+l, .4*(-1)**int(x*3))], [.09, .06, .02], sh(c, .9), n=4)
    for i in range(6): P.lathe((-1.6+i*.55, .38+rnd(0, .15), -.34), [(rnd(.12, .2), 0), (.02, .07)], '#8a6a44', n=6)
    ut('stokk', P, 700)
@job
def trerot():            # stubbe med røtter over bakken
    P = Part('Rot'); c = '#4a4038'
    P.lathe((0, -.3, 0), [(.75, 0), (.5, .35), (.4, .8), (.36, 1.15)], lambda p: mix(sh(c, rnd(.8, 1.1)), MOSE, .5*max(0, nz(p, 2))), n=9); P.lathe((0, .8, 0), [(.33, .06), (0, .03)], '#8a7452', n=9)
    for i in range(5): P.spike((cos(i*1.3)*.3, .75, sin(i*1.3)*.3), (cos(i*1.3)*.34, rnd(1.0, 1.5), sin(i*1.3)*.34), .09, '#6d5a42')
    for i in range(7): a = i*.9; r = rnd(1.3, 2.0); P.tube([(cos(a)*.4, .35, sin(a)*.4), (cos(a)*r*.6, .16, sin(a+.15)*r*.6), (cos(a+.2)*r, -.12, sin(a+.2)*r)], [.17, .1, .05], sh(c, rnd(.75, 1.1)), n=4)
    ut('trerot', P, 500)
@job
def myrstokker():        # døde, svarte stammer i myra, på rekke
    P = Part('Stokker')
    for i in range(7): x = -3+i*1.0+rnd(-.2, .2); z = rnd(-.8, .8); h = rnd(1.0, 3.0); l = rnd(-.2, .2); P.tube([(x, -.6, z), (x+l*.4, h*.5, z+.05), (x+l, h, z)], [.17, .13, .05], ['#1c1815', '#3a322b', '#57504a'], n=5, tip=True); (P.spike((x+l*.5, h*.55, z), (x+l*.5+.5, h*.8, z+.2), .05, '#3a322b') if i % 2 else None)
    ut('myrstokker', P, 400)

# ---------------------------------------------------------------- folk har vært her
@job
def tuft():              # grunnmur etter et brent hus. pipa står, og dørkarmen
    P = Part('Tuft'); h = lambda t: .45+.55*abs(sin(t*9))+.5*(t > .8)
    rekke(P, [(-.7, 0, -2.4), (-3.1, 0, -2.4), (-3.1, 0, 2.4), (3.1, 0, 2.4), (3.1, 0, -2.4), (.7, 0, -2.4)], h)
    P.loft([[V((1.5+x*w, y, 1.4+z*w)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((-.1, .75), (1.3, .7), (1.6, .42), (3.6, .38), (3.75, .46), (3.95, .44))], ['#4a4442', '#5c5450', '#4e4744', '#5f544c', '#6a5f56', '#1c1917'], jit=.15); P.box((1.5, .5, .68), (.7, .75, .1), '#0d0b0a')
    for x in (-.62, .62): P.bar((x, -.1, -2.4), (x+.06, 2.1, -2.42), .15, .15, '#241f1b')
    P.bar((-.8, 2.1, -2.4), (.9, 2.18, -2.44), .16, .15, '#241f1b')
    for i in range(6): a = rnd(0, 3.1); x, z = rnd(-2.3, .6), rnd(-1.4, 1.6); P.bar((x, .05, z), (x+cos(a)*rnd(1, 2), rnd(.05, .6), z+sin(a)*rnd(1, 1.6)), .13, .13, '#1e1a17')
    P.lathe((-1.8, 0, 1.4), [(.34, .02), (.38, .35), (.36, .37)], '#2b2a2a', n=8); ut('tuft', P, 1300)
@job
def sauekve():           # rund steinkve med grind på gløtt
    P = Part('Kve'); p = poly(12, 3.4, -1.25, 4.4); rekke(P, p, lambda t: 1.0-.45*(abs(t-.6) < .08), .55)
    for s in (0, -1): q = p[s]; P.bar((q.x, -.3, q.z), (q.x, 1.5, q.z), .16, .16, GR)
    a = p[0]; b = a+V((1.1, 0, -1.4))
    for y in (.3, .65, 1.0): P.bar(a+UP*y, b+UP*(y-.12), .05, .12, GR)
    P.bar(a+UP*.15, b+UP*.95, .05, .1, GR); P.bar(b+UP*.05, b+UP*1.05, .08, .08, GR); ut('sauekve', P, 1200)
@job
def torvstabel():        # torv stablet til tørk, og spaden
    P = Part('Torv')
    for k, (x, z, n) in enumerate(((-1.2, 0, 5), (1.0, .3, 4), (.2, -1.6, 3))):
        for j in range(n):
            r = .75-.12*j; m = max(3, 6-j)
            for i in range(m): a = 2*pi*i/m+j*.5; P.box((x+cos(a)*r, .13+.23*j, z+sin(a)*r), (.5, .2, .26), sh('#3a2a1e', rnd(.7, 1.3)), rot=RY(-math.degrees(a)+90), wob=.03, skip='d')
    P.tube([(2.0, 0, -.7), (2.25, 1.35, -.75)], .03, GR, n=4); P.box((1.96, .1, -.7), (.24, .4, .03), IRON); ut('torvstabel', P, 900)
@job
def baatrib():           # spantene etter en båt som ble satt på land og aldri henta
    P = Part('Rib'); c = '#6a6052'
    P.tube([(0, .9, -4.0), (0, .1, -3.0), (0, -.05, 0), (0, .05, 2.6), (0, .9, 3.4)], [.1, .13, .13, .13, .1], sh(c, .7), n=5)
    for i in range(9):
        z = -2.9+.7*i; w = 1.35*sin(pi*(i+1.3)/10.8)+.12
        for s in (-1, 1):
            if (i, s) in ((3, 1), (6, -1)): continue
            h = rnd(.75, 1.2); P.tube([(0, 0, z), (s*w*.7, .15, z), (s*w, .55, z), (s*(w+.08), h, z)], [.07, .07, .06, .045], weather(c, .6), n=4)
    for s, ys in ((-1, (.25, .5, .78)), (1, (.25, .48))):
        for y in ys: P.tube([(s*(1.35*sin(pi*(q+1.3)/10.8)+.16)*(.78+.25*y), y, -2.9+.7*q) for q in range(0 if s < 0 else 4, 9, 2)], .075, weather('#3f4a48' if y > .4 else c, .6), n=4)
    P.box((0, .3, .4), (2.0, .06, .3), GR); stein(P, 1.7, .05, 1.0, .35); stein(P, -1.8, .05, -1.2, .3); ut('baatrib', P, 900, )
@job
def gapahuk():           # leskur av seil, bålplass, og én krakk for mye
    P = Part('Gapahuk')
    for x in (-1.5, 1.5): P.bar((x, -.3, 0), (x*.96, 1.9, .05), .1, .1, GR); P.bar((x*.96, 1.85, .05), (x*1.1, -.1, 2.1), .08, .08, GR)
    P.bar((-1.8, 1.9, .05), (1.8, 1.86, .05), .1, .1, GR)
    P.grid([[V((-1.6+.64*i, lerp(1.94, .05, j/4)-.09*sin(pi*j/4)*(i % 2), lerp(0, 2.15, j/4))) for i in range(6)] for j in range(5)], lambda p: sh('#6a6450', rnd(.7, 1.1)), ('ref', (0, 1, .6)), both='#2b2922')
    P.box((-.4, .12, 1.0), (1.7, .16, .8), '#57503e', wob=.05); boulder
    for i in range(8): a = i*pi/4; stein(P, cos(a)*.55, .06, -1.7+sin(a)*.55, .17)
    P.quad([V((cos(-i*pi/4)*.45, .04, -1.7+sin(-i*pi/4)*.45)) for i in range(8)], UP, '#100e0d')
    for i in range(3): a = i*2.1; P.bar((cos(a)*.4, .05, -1.7+sin(a)*.4), (cos(a)*-.1, .3, -1.7-sin(a)*.1), .08, .08, '#191513')
    for x, z in ((-1.1, -1.5), (1.1, -1.7), (.3, -2.8)): P.lathe((x, 0, z), [(.19, -.05), (.17, .36), (0, .37)], '#5a4a38', n=7)
    P.lathe((.75, 0, .5), [(.13, .02), (.15, .22), (.1, .25)], '#33383a', n=6); ut('gapahuk', P, 800)
@job
def minnekors():         # tre kors av drivved for folk som ikke kom i land
    P = Part('Kors')
    for x, h, l in ((-1.2, 1.5, .06), (0, 1.9, -.05), (1.15, 1.35, .12)):
        P.bar((x, -.4, 0), (x+l*h, h, 0), .11, .09, weather(GR, .7)); P.bar((x+l*h*.75-.42, h*.76, -.02), (x+l*h*.75+.42, h*.74+l*.4, -.02), .1, .07, weather(GR, .7))
        for i in range(5): stein(P, x+rnd(-.4, .4), .03, rnd(-.3, .3), rnd(.14, .24), seg=5)
    P.blob((-.1, 1.95, 0), (.17, .11, .17), '#2b2f33', seg=8, rings=4); P.torus((-.1, 1.9, 0), .2, .04, '#2b2f33', axis='y', n=9, m=3); P.blob((1.0, .62, -.12), .13, '#3f6058', seg=7, rings=4); P.rope((1.25, 1.0, -.06), (1.0, .74, -.12), .012, '#97845c', seg=1); ut('minnekors', P, 700)
@job
def hesje():             # 6 m hesje med gammelt høy
    P = Part('Hesje')
    for i in range(5): x = -3+1.5*i; P.bar((x, -.4, 0), (x+rnd(-.08, .08), 1.75, rnd(-.06, .06)), .07, .07, GR)
    for y in (.5, .95, 1.4):
        P.rope((-3.05, y, 0), (3.05, y, 0), .012, IRON, sag=.03, seg=4)
        for i in range(8):
            if rnd(0, 1) < .8: x = -2.7+.77*i; P.blob((x, y-.08, 0), (.5, .27, .2), lambda p: sh('#6d5f3a', rnd(.6, 1.2)), seg=6, rings=3, wob=.18)
    P.bar((-3.9, -.1, 0), (-3.0, 1.5, 0), .06, .06, GR); ut('hesje', P, 1100)
@job
def grind():             # port over stien: to stolper, grinda på gløtt, og en lykt som er slukket
    P = Part('Grind')
    for s in (-1, 1): P.bar((s*2.1, -.6, 0), (s*2.0, 2.5, .05*s), .2, .2, TJ); [P.bar((s*(2.2+.95*i), -.5, rnd(-.05, .05)), (s*(2.2+.95*i), 1.15, 0), .09, .09, GR) for i in range(1, 4)]; [P.bar((s*2.1, y, 0), (s*5.1, y-.1, 0), .05, .12, weather(GR, .6)) for y in (.45, .85)]
    P.bar((-2.5, 2.45, 0), (2.5, 2.6, 0), .16, .2, TJ); a = V((-1.95, 0, 0)); b = V((-1.1, 0, -1.8))
    for y in (.25, .6, .95): P.bar(a+UP*y, b+UP*(y-.08), .05, .11, GR)
    P.bar(a+UP*.2, b+UP*.95, .05, .09, GR); P.bar(b, b+UP*1.05, .07, .07, GR)
    P.rope((.9, 2.55, 0), (.9, 2.2, 0), .015, IRON, seg=1); P.lathe((.9, 1.85, 0), [(.11, 0), (.13, .05), (.1, .25), (.03, .36)], '#2a2927', n=6)
    for i in range(3): P.rope((-1.2+i*.35, 2.5, -.06), (-1.2+i*.35, 2.1-.12*i, -.08), .012, '#97845c', seg=1); P.blob((-1.2+i*.35, 2.0-.12*i, -.08), (.07, .1, .03), '#b9ad94', seg=6, rings=3)
    ut('grind', P, 700)
@job
def klopp():             # 7,5 m buet bru langs z. endene går ned i bakken
    P = Part('Klopp'); y = lambda z: .30-.6*(abs(z)/3.75)**2
    for i in range(15): z = -3.6+.514*i; P.box((rnd(-.05, .05), y(z), z), (rnd(1.75, 2.0), .1, .47), weather('#6b5f4d', rnd(.4, .9)), rot=RX(math.degrees(math.atan(1.2*z/14.06))), wob=.012)
    for s in (-1, 1):
        P.tube([(s*.72, y(z)-.16, z) for z in (-3.4, -1.7, 0, 1.7, 3.4)], .13, '#3f3529', n=5)
        for z in (-2.2, 0, 2.2): P.bar((s*.98, y(z)-.7, z), (s*1.02, y(z)+.95, z), .09, .09, GR)
        if s > 0: [P.rope((s*1.02, y(p)+.85, p), (s*1.02, y(p+2.2)+.85, p+2.2), .025, '#8a7850', sag=.1, seg=4) for p in (-2.2, 0)]
    ut('klopp', P, 900)
@job
def vrakgods():          # det sjøen la fra seg: kasse, tønne, ror, tauverk
    P = Part('Gods'); crate(P, -.7, -.12, 0, .8, 14); barrel(P, .7, 0, .5, .95, n=8); P.box((.4, .2, -.9), (1.9, .07, .5), GR, rot=RY(25) @ RZ(9)); P.box((-1.7, .35, .8), (.1, 1.5, .8), '#4f463a', rot=RZ(62)); coil(P, 1.6, 0, -.3); P.tube([(-2.2, .1, -.6), (0, .16, -1.2), (2.0, .08, -1.5)], .11, '#7a6e5c', n=5); P.blob((1.9, .15, .7), .19, '#3f6058', seg=8, rings=4); stein(P, -1.3, 0, 1.2, .35); ut('vrakgods', P, 900)

# ---------------------------------------------------------------- hver øy sitt
@job
def maalerad():          # fem staver i vater. den siste er høyere enn den burde være
    P = Part('Rad')
    for i in range(5):
        x = -6+3*i; H = 2.0 if i < 4 else 3.0
        for j in range(int(H/.25)): P.box((x, .125+.25*j, 0), (.09, .25, .09), WH if j % 2 else BK_, skip='' if j == int(H/.25)-1 else 'ud')
        P.box((x, -.1, 0), (.5, .3, .5), '#8a8a86')
    P.rope((-6, 1.75, 0), (6, 1.75, 0), .012, '#b0563a', seg=1); ut('maalerad', P, 700, grade=None)
@job
def kloss():             # betongklosser, hver nøyaktig halvparten av den forrige
    P = Part('Kloss'); x = -3.0; s = 2.0
    for i in range(6): P.box((x+s/2, s/2-.03, 0), (s, s, s), sh('#8f8f8a', rnd(.9, 1.05)), skip='d'); text(P, 'IIIIII'[:i+1], (x+s/2, s*.55, -s/2-.01), W_, s*.22, '#2b2b2b', N_, w=.12); x += s+.5; s /= 2
    ut('kloss', P, 700, grade=None)
@job
def virvler():           # ryggvirvler på rekke ut av sanda
    P = Part('Virvler')
    for i in range(8):
        x = -4+1.1*i; s = .55*sin(pi*(i+2)/12)+.12; y = s*.35+.12*sin(i); P.lathe((x-.2*s, y, 0), [(s*.75, 0), (s*.6, s*.35), (s*.75, s*.7)], sh(BONE, rnd(.8, 1.05)), n=8, axis='x')
        P.spike((x, y+s*.4, 0), (x+.15, y+s*2.1, 0), s*.28, BONE, n=4); [P.spike((x, y, q*s*.5), (x+.1, y+.15, q*s*1.9), s*.22, sh(BONE, .9), n=4) for q in (-1, 1)]
    ut('virvler', P, 700)
@job
def hullstein():         # stein med et nøyaktig rundt hull. det blåser gjennom den, også når det er stille
    P = Part('Hullstein'); P.torus((0, 1.25, 0), 1.0, .42, lambda p: mix(sh('#57585a', rnd(.8, 1.1)), MOSE, .4*smooth(1.6, 2.4, p.y)), axis='z', n=12, m=6, squash=.8); P.loft([[V((x*w, y, z*w*.5)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((-.6, 1.2), (.35, .8))], '#4a4a4c')
    for i in range(6): a = i*1.05; stein(P, cos(a)*1.7, 0, sin(a)*1.2, rnd(.2, .35))
    ut('hullstein', P, 700)
@job
def skipsplate():        # skrogside på høykant, halvt nede i jorda. lys i ett av koøyene
    P = Part('Plate'); f = lambda x, y: V((x, y, .35*(x/3)**2-.12*y))
    P.grid([[f(-3+.75*i, y) for i in range(9)] for y in (-.6, .5, 1.5, 2.4+.0)], lambda p: mix(sh('#4a3a34', rnd(.7, 1.2)), RUST, max(0, nz(p, 2)+.3)), ('ref', (0, 0, -1))); P.grid([[f(-3+.75*i, y)+ZU*.03 for i in range(9)] for y in (-.6, 2.4)], '#2a201c', ('ref', (0, 0, 1)))
    for i in range(9): x = -3+.75*i; P.bar(f(x, -.5)+ZU*.06, f(x, 2.3+rnd(0, .5))+ZU*.06, .1, .1, sh(RUST, .7))
    for i in range(3): c = f(-1.7+1.6*i, 1.35); P.torus((c.x, c.y, c.z-.04), .26, .06, '#5f4a38', axis='z', n=9, m=4); P.quad([V((c.x+cos(a*pi/4)*.24, c.y+sin(a*pi/4)*.24, c.z-.05)) for a in range(8)], N_, '#ffb45c' if i == 1 else '#0c0c0e', mat=1 if i == 1 else 0)
    ut('skipsplate', P, 900, grade=rust_(.5))
@job
def mastevrak():         # knekt mast med rigg og rå
    P = Part('Mast'); P.tube([(0, -.6, 0), (.15, 2.2, .1)], [.24, .2], '#5a4a3a', n=7); [P.spike((.15+cos(i)*.1, 2.1, .1+sin(i)*.1), (.2+cos(i)*.15, rnd(2.5, 3.0), .1), .08, '#7a6850') for i in range(4)]
    P.tube([(.4, 2.0, .3), (3.4, .9, 1.2), (6.0, .1, 2.0)], [.19, .16, .1], '#5a4a3a', n=7); P.tube([(2.2, .3, -.6), (3.2, 1.05, 1.1), (4.0, 1.6, 2.7)], .09, '#4a3e32', n=5)
    for a, b in (((.15, 2.1, .1), (-2.6, 0, -1.3)), ((.15, 2.1, .1), (-1.9, 0, 1.9)), ((3.4, .9, 1.2), (1.2, 0, 3.0))): P.rope(a, b, .025, '#7d6c48', sag=.12, seg=3)
    P.grid([[V((3.0+.5*i, 1.0+.12*i-.42*j, .9+.42*i+.22*j)) for i in range(4)] for j in range(3)], lambda p: sh('#6a6450', rnd(.6, 1.1)), ('ref', (1, 0, -1)), both='#3a372c'); ut('mastevrak', P, 700)
@job
def kjelevrak():         # dampkjel som rullet av
    P = Part('Kjele'); g = lambda p: mix(sh('#4a3a34', rnd(.8, 1.15)), RUST, max(0, nz(p, 1.5)+.3)); P.lathe((-1.9, .75, 0), [(0, -.1), (.95, 0), (1.05, .12), (1.05, 3.6), (.95, 3.75), (0, 3.85)], g, n=12, axis='x')
    for x in (-1.2, 0, 1.2): P.torus((x, .75, 0), 1.06, .06, sh(RUST, .8), axis='x', n=12, m=4)
    P.lathe((.4, 1.7, 0), [(.34, 0), (.34, .5), (.4, .5), (.4, .6), (0, .62)], RUST, n=8); P.torus((-2.02, .75, 0), .42, .07, '#6a4a3a', axis='x', n=9, m=4); P.tube([(1.95, 1.0, .4), (2.8, .8, .8), (3.2, .1, 1.0)], .13, RUST, n=6); ut('kjelevrak', P, 800, grade=rust_(.4))
def rust_(a): return lambda p, n, k: mix(k, RUST, a*max(0, nz(p, 3)+.2))
@job
def flettverk():         # 5 m flettet skjerm av vier. noen har flettet inn sko
    P = Part('Flett')
    for i in range(9): x = -2.4+.6*i; P.tube([(x, -.4, 0), (x+rnd(-.08, .08), rnd(1.3, 1.9), rnd(-.05, .05))], .04, '#4a3f30', n=4)
    for j in range(7): y = .12+.19*j; P.tube([(-2.5+.6*i, y+rnd(-.03, .03), .07*(-1)**(i+j)) for i in range(9)], .06, sh('#6b5a40', rnd(.6, 1.15)), n=3)
    for x, y in ((-1.3, .8), (.7, .55), (1.6, 1.0)): P.box((x, y, -.14), (.27, .1, .12), '#241d19'); P.box((x+.08, y+.12, -.14), (.1, .2, .11), '#2b231e')
    ut('flettverk', P, 700)
@job
def bikuber():           # tre kuber på benk. det summer
    P = Part('Kuber'); P.bar((-1.5, .4, 0), (1.5, .4, 0), .5, .08, '#8a7c66'); [P.bar((x, -.2, z), (x, .4, z), .08, .08, '#8a7c66') for x in (-1.3, 1.3) for z in (-.18, .18)]
    for i in range(3): P.lathe((-1+i, .44, 0), [(.34, 0), (.37, .15), (.34, .33), (.25, .5), (.1, .62), (0, .64)], ['#8d7440', '#a88a4c', '#8d7440', '#a88a4c', '#8d7440'], n=9); P.quad([V((-1.07+i, .47, -.37)), V((-.93+i, .47, -.37)), V((-.93+i, .56, -.37)), V((-1.07+i, .56, -.37))], N_, '#0d0b08')
    ut('bikuber', P, 400)
@job
def huske():             # huske i en ramme. setet er slitt
    P = Part('Huske'); [P.bar((s*1.5, -.3, z), (s*1.3, 2.7, 0), .12, .12, '#8a8272') for s in (-1, 1) for z in (-.9, .9)]; P.bar((-1.7, 2.7, 0), (1.7, 2.7, 0), .13, .13, '#8a8272')
    [P.rope((s*.35, 2.7, 0), (s*.33, .62, .55), .02, '#a08a58', seg=1) for s in (-1, 1)]; P.box((0, .6, .56), (.85, .05, .3), '#8c4a38'); ut('huske', P, 300)
@job
def ribbein():           # ett ribbein som lener seg inn over stien. settes parvis
    P = Part('Bein'); P.tube([(0, -.6, -.2), (0, .5, .22), (0, 1.5, .28), (0, 2.5, -.15), (0, 3.2, -1.0), (0, 3.45, -1.7)], [.17, .16, .14, .12, .08, .03], lambda p: sh(BONE, .55+.14*p.y), n=6); stein(P, .3, 0, .4, .25); stein(P, -.35, 0, .1, .2); ut('ribbein', P, 200)
@job
def spant():             # rustent skipsspant, halvt nede i jorda. settes parvis
    P = Part('Spant'); K = [(0, -.6, .1), (0, .8, .45), (0, 1.9, .4), (0, 2.8, .0), (.1, 3.3, -.55)]
    for a, b in zip(K, K[1:]): P.bar(a, b, .09, .3, sh(RUST, rnd(.6, 1)), up=ZU); P.bar(a, b, .26, .05, sh('#4a3a34', rnd(.8, 1.1)), up=ZU)
    P.quad([V((-.05, 1.2, .55)), V((.9, 1.3, .6)), V((1.0, 2.1, .5)), V((-.05, 2.3, .4))], S_, RUST, both='#2a201c'); stein(P, .3, 0, .3, .28); ut('spant', P, 300, grade=rust_(.5))
if __name__ == '__main__':
    for n in (sys.argv[1:] or JOBS): JOBS[n]()
