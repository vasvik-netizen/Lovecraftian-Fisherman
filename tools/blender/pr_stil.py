"""Kantete klipper og tette klynger av slitt utstyr (se design/stil.md)."""
from kit_props import *
from pr_buildings import N_, S_, E_, W_, XU, ZU, barrel, crate, fish
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
RUST_ = '#8f4524'
def rust(a=.7, s=3): return lambda p, n, k: mix(k, RUST_, a*max(0, nz(p, s)+.2))

# ---------------------------------------------------------------- klipper
def column(P, x, z, r, h, lean=(0, 0), n=5, cut=.35, y0=-2.5, c='#4d474b', top='#6d6259'):
    """Kantet søyle med skrått kutt på toppen, i to-tre ledd som er litt forskjøvet."""
    ph = rnd(0, 6); w = [rnd(.8, 1.2) for _ in range(n)]; sl = (rnd(-cut, cut), rnd(-cut, cut)); k = sh(c, rnd(.7, 1.2)); R = []; C_ = []
    ring = lambda y, f, ox=0, oz=0, t=0: [V((x+ox+lean[0]*(y-y0)+sin(ph+2*pi*i/n)*r*f*w[i], y+t*(sl[0]*sin(ph+2*pi*i/n)+sl[1]*cos(ph+2*pi*i/n))*r, z+oz+lean[1]*(y-y0)+cos(ph+2*pi*i/n)*r*f*w[i])) for i in range(n)]
    ym = lerp(0, h, rnd(.35, .65)); o = (rnd(-.1, .1)*r, rnd(-.1, .1)*r)
    P.loft([ring(y0, 1.15), ring(.35, 1.1), ring(ym, 1.04, t=.5)], [sh('#23211f', 1), sh(k, .55), k], cap0=False, jit=.16)
    P.loft([ring(ym-.02, .93, *o, t=.5), ring(h, .86, *o, t=1)], [sh(k, .8), sh(k, 1.12)], cap0=False, cap1=False, jit=.16)
    t = ring(h, .86, *o, t=1); P.quad(t[::-1] if False else t, UP, sh(top, rnd(.85, 1.1)), jit=.08)
def klippe(name, seed, items, **k):
    def f():
        random.seed(seed); P = Part('Klippe')
        for a in items(): column(P, *a[:4], **(a[4] if len(a) > 4 else {}))
        build(name, P, ao=1.6, lo=.34, ground=0, var=.16, vs=.9, budget=600, **k)
    JOBS[name] = f
def it_a():     # høy klynge
    out = [(0, 0, 1.6, 4.3, dict(lean=(.05, .02), n=6)), (1.9, .5, 1.35, 3.1, dict(lean=(.09, 0))), (-1.8, .3, 1.45, 3.5, dict(lean=(-.03, .03)))]
    for i in range(7): a = i*.9+.3; out.append((sin(a)*rnd(2.2, 3.4), cos(a)*rnd(1.6, 2.7), rnd(.7, 1.25), rnd(.7, 2.3), dict(lean=(sin(a)*.08, cos(a)*.08))))
    return out
def it_b():     # lave hyller
    return [(rnd(-4.2, 4.2), rnd(-2, 2), rnd(1.0, 1.9), rnd(.7, 2.3), dict(cut=.2, n=random.choice([5, 6]))) for _ in range(11)]
def it_c():     # skrå tavler
    return [(-1.4, 0, 1.6, 5.4, dict(lean=(.20, .03), n=4, cut=.6)), (.9, .7, 1.35, 3.9, dict(lean=(.24, 0), n=4, cut=.7)), (2.5, -.4, 1.15, 2.6, dict(lean=(.26, .05), n=4, cut=.6)), (-2.9, .6, .9, 2.4, dict(n=5)), (.4, -1.6, .9, 1.7, dict(n=5)), (3.6, .8, .8, 1.3, dict(n=5))]
klippe('klippe_a', 11, it_a); klippe('klippe_b', 23, it_b); klippe('klippe_c', 35, it_c)

# ---------------------------------------------------------------- klynger
def coil(P, x, y, z, r=.34, k=3, c='#9a8557'):
    for i in range(k): P.torus((x+rnd(-.03, .03), y+.05+.075*i, z+rnd(-.03, .03)), r*(1-.06*i), .042, sh(c, rnd(.7, 1.1)), axis='y', n=9, m=3)
def tarp(P, x, z, w, d, h, c='#4d5a4c'):
    R = [[V((x+(i/5-.5)*w*(1.16 if j in (0, 4) else 1), (0.02 if j in (0, 4) else h*(1 if j == 2 else .93))+(rnd(-.08, .06) if j not in (0, 4) else 0), z+(j/4-.5)*d*(1.25 if j in (0, 4) else .9)+rnd(-.05, .05))) for i in range(6)] for j in range(5)]
    P.grid(R, lambda p: sh(c, rnd(.65, 1.15)), ('ref', (0, 1, .4)), both=sh(c, .4), jit=.14)
def pipe(P, a, b, r, c='#5a4338', fl=True):
    P.tube([a, b], r, [sh(c, .8), c], n=8, cap0=True, cap1=True)
    if fl:
        a, b = V(a), V(b); d = (b-a).normalized()
        for q in (a, b-d*.09): P.tube([q, q+d*.09], r*1.35, sh(c, .75), n=8)
def bow(P, x, z, r, h, c, y=0):         # fat av jern, bulkete
    P.lathe((x, y, z), [(r, 0), (r*1.04, .03), (r*.98, h*.33), (r*1.05, h*.36), (r*.98, h*.66), (r*1.05, h*.69), (r, h-.03), (r*.9, h)], [sh(c, f) for f in (.6, .7, .9, 1.1, .85, 1.1, .95, .7)], n=9, jit=.14)
def pot(P, x, y, z, s=1, r=0):
    o = P.M; P.M = o @ T((x, y, z)) @ RY(r); c = '#6d5a3f'
    P.box((0, .04*s, 0), (.95*s, .07*s, .62*s), c, wob=.01)
    for q in (-.44, 0, .44): P.tube([(q*s, .05*s, -.29*s), (q*s, .36*s, -.24*s), (q*s, .52*s, 0), (q*s, .36*s, .24*s), (q*s, .05*s, .29*s)], .025*s, sh(c, rnd(.8, 1.2)), n=3, cap0=False, cap1=False)
    for y_, z_ in ((.36, -.24), (.52, 0), (.36, .24), (.2, -.27), (.2, .27)): P.bar((-.46*s, y_*s, z_*s), (.46*s, y_*s, z_*s), .03*s, .03*s, sh(c, rnd(.7, 1.1)))
    P.box((0, .24*s, 0), (.86*s, .34*s, .44*s), '#26231d', ao=False); P.M = o
def out(name, P, b=1100, **k): build(name, P, ao=.5, lo=.36, ground=0, budget=b, **dict(dict(var=.18, vs=4), **k))
@job
def klynge_a():         # last under presenning
    P = Part('Klynge'); crate(P, -.95, 0, .1, .85, 8); crate(P, -.9, .85, .15, .62, -20); crate(P, .1, 0, .35, .8, -6, '#6b553c'); barrel(P, 1.0, 0, .1, 1.05, n=8); barrel(P, 1.55, 0, .62, .95, '#5a4632', n=8); barrel(P, 1.25, 0, -.65, .8, n=7)
    tarp(P, -.35, -.75, 1.9, .9, .62); coil(P, -1.7, 0, -.35); coil(P, .15, .8, .35, .26, 2, '#7d8a80'); P.bar((.7, 0, .9), (.2, 1.9, .55), .05, .16, '#6b5b45'); out('klynge_a', P)
@job
def klynge_b():         # fiskekasser, garn og blåser
    P = Part('Klynge')
    for i, (x, y, z, r) in enumerate(((-.9, 0, 0, 3), (-.85, .3, .05, -6), (-.92, .6, -.02, 9), (-.86, .9, .04, 2), (.05, 0, .12, -8), (.08, .3, .1, 5))):
        o = P.M; P.M = o @ T((x, y, z)) @ RY(r); c = sh(random.choice(('#7d6a50', '#6b5f50', '#8a7352')), rnd(.8, 1.1))
        P.box((0, .03, 0), (.86, .05, .52), sh(c, .5))
        for q in (-1, 1):
            for h in (.09, .21): P.box((0, h, q*.26), (.9, .105, .035), weather(c, .4)); P.box((q*.44, h, 0), (.035, .105, .5), weather(c, .4))
        if y in (.9, .3) and i != 1:
            for m in range(6): P.blob((rnd(-.3, .3), .22, rnd(-.13, .13)), (.20, .045, .055), random.choice(('#8f9ea0', '#6f8178', '#a3a08c')), seg=5, rings=3, rot=RY(rnd(-30, 30)).to_3x3(), ao=False)
        P.M = o
    for i in range(5): P.blob((1.1+rnd(-.35, .35), .16+.1*(i % 2), rnd(-.45, .45)), (rnd(.35, .55), rnd(.14, .24), rnd(.3, .45)), sh('#4a5247', rnd(.7, 1.2)), seg=7, rings=3, wob=.2)
    for x, y, z, c in ((.8, .42, .1, '#a5402a'), (1.25, .46, -.2, '#b08a3a'), (1.5, .3, .35, '#a5402a'), (.95, .16, .62, '#5f7a70')): P.blob((x, y, z), .17, sh(c, rnd(.8, 1.1)), seg=7, rings=5)
    P.rope((.6, .5, .2), (1.7, .2, .5), .02, '#97845c', sag=-.05); out('klynge_b', P)
@job
def klynge_c():         # rustent skrap
    P = Part('Klynge'); pipe(P, (-1.5, .22, -.4), (.9, .22, -.55), .22); pipe(P, (-1.2, .60, -.48), (1.3, .56, -.42), .17, '#6b3f2a'); pipe(P, (-1.4, .20, .1), (.2, .24, .25), .18, '#4a4340'); bow(P, 1.25, .35, .33, .92, '#7a3f26'); bow(P, .55, .6, .32, .9, '#46504c')
    c = '#4d4541'; P.torus((-.75, .52, .62), .46, .07, c, axis='z', n=12, m=4)
    for i in range(6): a = i*pi/3; P.bar((-.75, .52, .62), (-.75+cos(a)*.46, .52+sin(a)*.46, .62), .05, .05, c)
    for i in range(12): a = i*pi/6; P.box((-.75+cos(a)*.55, .52+sin(a)*.55, .62), (.11, .11, .10), c, rot=RZ(math.degrees(a)))
    for i in range(3): a = i*2.1+.4; d = V((cos(a), sin(a)*.92, .2)); o = V((1.9, .52, -.2)); w = V((-sin(a), cos(a), .5)); P.quad([o, o+d*.3-w*.16, o+d*.55-w*.05, o+d*.5+w*.2], (0, 0, 1), '#8a7038', both='#5a4a2a')
    P.blob((1.9, .52, -.2), .11, '#6b5a30', seg=6, rings=4)
    for i in range(3): P.grid([[V((-1.9+.1*i+q*.12, .02, .5+.12*i+(.03 if q % 2 else 0))), V((-2.0+.1*i+q*.12, 1.25-.1*i, .0+.12*i+(.03 if q % 2 else 0)))] for q in range(6)], sh('#7d4a30', rnd(.7, 1.1)), ('ref', (0, .3, 1)), both='#4a2f22')
    out('klynge_c', P, grade=rust(.75))
@job
def klynge_d():         # teiner, årer og stenger
    P = Part('Klynge'); pot(P, -.7, 0, 0, 1, 4); pot(P, -.65, .55, .03, 1, -8); pot(P, .35, 0, .1, 1, 14); pot(P, -.2, 1.1, .02, .95, 20) if 0 else None
    for x, h in ((1.1, 2.6), (1.25, 2.3), (1.45, 2.8)): P.tube([(x, 0, .45), (x+rnd(-.25, .1), h, -.35)], [.03, .035], sh('#7a6a4c', rnd(.75, 1.15)), n=4); P.box((x-.08, h*.985, -.34), (.15, .55, .03), sh('#8a3a28', rnd(.7, 1.1)), wob=.02)
    P.bar((.9, 1.5, -.05), (1.7, 1.55, -.05), .09, .09, '#5a4c3a'); P.bar((.95, 0, -.1), (.95, 1.6, -.1), .10, .10, '#5a4c3a'); P.bar((1.65, 0, -.1), (1.65, 1.6, -.1), .10, .10, '#5a4c3a')
    coil(P, .4, .55, .12, .3, 3); coil(P, -1.55, 0, .3, .36, 4, '#7d6b48')
    for x, z, c in ((-1.5, -.35, '#a5402a'), (.95, .75, '#b5ab98')): P.lathe((x, 0, z), [(.05, 0), (.2, .12), (.22, .32), (.08, .52), (.03, .62)], [c, c, sh(c, 1.1), sh('#2f3230', 1), '#2f3230'], n=7)
    out('klynge_d', P)
@job
def klynge_e():         # ved, hoggestabbe og bøtte
    P = Part('Klynge')
    for r in range(4):
        for i in range(6-r % 2): x = -1.3+.25*i+.12*(r % 2); P.tube([(x+rnd(-.02, .02), .13+.215*r, -.32), (x, .13+.215*r, .32+rnd(-.05, .08))], .12, ['#4d4136', sh('#96805c', rnd(.75, 1.1))], n=5, jit=.18)
    for x in (-1.5, .2): P.bar((x, 0, 0), (x, 1.2, 0), .08, .08, '#4a3f33')
    P.lathe((1.1, 0, .1), [(.36, 0), (.31, .1), (.29, .5), (.27, .52)], ['#4a3d30', '#55473a', '#5a4a3a', '#97815c'], n=8); P.tube([(1.12, .52, .1), (1.45, .98, .2)], .025, '#8a7550', n=4); P.box((1.10, .55, .09), (.06, .16, .22), '#6a6e70')
    P.lathe((.62, 0, .55), [(.13, 0), (.18, .32), (.16, .32), (.12, .06)], ['#4a4f50', '#6d7270', '#3a3d3d', '#1f2222'], n=8, cap1=True); out('klynge_e', P)
@job
def palebukk():         # fortøyningspåler i sjøen, bundet sammen
    P = Part('Bukk')
    for a, h in ((0, 3.4), (2.1, 2.9), (4.2, 2.6)): b = V((sin(a)*.75, -5, cos(a)*.75)); t = V((sin(a)*.17, h, cos(a)*.17)); P.tube([b, b.lerp(t, .6), t], [.20, .18, .16], ['#1f2320', '#3a3a30', '#6a5b48'], n=6)
    for y in (1.75, 1.85, 1.95): P.torus((0, y, 0), .36, .04, '#8a7550', axis='y', n=8, m=3)
    P.torus((.34, .75, .12), .33, .11, '#1f1e1d', axis='x', n=9, m=5); P.lathe((0, 2.55, 0), [(.3, 0), (.32, .1), (.05, .2)], '#5a3a2a', n=6); out('palebukk', P, 500)

# ---------------------------------------------------------------- vissent gress og lyng, tynnere og tettere enn før
def tuft(name, n, h, spread, cols, tip, w=.016, twig=0):
    def f():
        P = Part('Tuft')
        for i in range(n):
            a = 2*pi*i/n+rnd(-.4, .4); r = rnd(.02, spread*.45); L = h*rnd(.55, 1.15); o = V((sin(a)*r, -.05, cos(a)*r)); d = V((sin(a), 0, cos(a))); lean = rnd(.12, .55); s = V((cos(a), 0, -sin(a)))*w*rnd(.7, 1.3)
            m = o+UP*L*.62+d*L*lean*.35; e = o+UP*L+d*L*lean+V((.10*L, 0, 0)); c = random.choice(cols)
            P.add([o-s, o+s, m+s*.7, m-s*.7, e], [(0, 1, 2, 3), (3, 2, 4)], [sh(c, .45), sh(c, .45), c, c, sh(tip, rnd(.8, 1.15))], fix=False, ao=False)
        for i in range(twig):
            a = rnd(0, 6.3); r = rnd(.05, spread*.5); b = V((sin(a)*r, h*rnd(.35, 1.0), cos(a)*r)); P.blob(b, (rnd(.035, .06), rnd(.05, .10), rnd(.035, .06)), sh(random.choice(cols), rnd(.8, 1.3)), seg=4, rings=2, ao=False)
        build(name, P, ao=.2, lo=.5, ground=0, var=.12, vs=5, budget=140)
    JOBS[name] = f
tuft('grass_tuft', 17, .62, .55, ['#7d7040', '#6b6238', '#8a7a4a'], '#c0ad74')
tuft('heather', 9, .34, .75, ['#6d4a3a', '#7d4a3c', '#5a4a34'], '#8f5a44', w=.013, twig=9)
