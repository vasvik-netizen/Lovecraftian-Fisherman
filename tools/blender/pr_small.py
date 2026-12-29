from kit_props import *
from pr_buildings import barrel, crate, fish, ggrade, N_, S_, E_, W_, XU, ZU
PL = '#847a66'; PILE = '#4a4338'
def pgrade(p, n, c):     # tide marks on piles: weed, barnacle band, black below
    if p.y < 1.0:
        c = mix(c, '#c0bba8', .35*max(0, 1-abs(p.y-.35)/.35)*max(0, nz(p, 6)+.4)); c = mix(c, '#3b4a2c', .75*smooth(.35, -.3, p.y)); c = mix(c, '#1d2524', .6*smooth(-1, -4, p.y))
    elif n.y > .6: c = mix(c, '#aeb0a4', .22*max(0, nz(p, 1.2, 3)+.2))
    return c
def pile(P, x, z, top=1.0, r=.13, lean=(0, 0), n=6):
    P.tube([(x+lean[0], -5, z+lean[1]), (x+lean[0]*.4, -1.2, z+lean[1]*.4), (x, .2, z), (x, top, z)], [r*1.15, r*1.1, r, r*.95], [sh(PILE, rnd(.8, 1.1)) for _ in range(4)], n=n, cap0=False)
def deck(P, W, L, k):
    for i in range(k):
        w = L/k; z = -L/2+w*(i+.5); c = weather(PL, .6, '#9a988c'); d = rnd(0, .025); P.box((rnd(-.05, .05), 1.065-d*.5, z), (W+rnd(-.10, .06), .07, w-.02), c)
def pier_section():
    P = Part('PierSection'); deck(P, 2.6, 4, 14)
    for x in (-.95, .95): P.box((x, .92, 0), (.16, .22, 4.0), '#5f5646', skip='u')
    for z in (-1.0, 1.0):
        P.box((0, .72, z), (2.5, .20, .20), sh('#5f5646', rnd(.8, 1.05)))
        for s in (-1, 1): pile(P, s*1.08, z, 1.0, lean=(s*rnd(.05, .25), rnd(-.1, .1)))
    P.bar((-1.05, .55, 1.12), (1.1, -1.2, 1.12), .06, .16, '#574e40'); P.bar((1.05, .55, -1.12), (-1.1, -1.2, -1.12), .06, .16, '#574e40')
    q = V((1.37, .55, .1)); P.torus(q, .24, .09, '#26272a', axis='x', n=8, m=4); P.rope(q+UP*.24, q+V((-.05, .56, 0)), .014, '#a39269', seg=1)
    build('pier_section', P, ao=.7, lo=.40, grade=pgrade, budget=500)
def lamp_geo(P, x, z, y0, h, lean=.06, arm=(0, 0, -1), n=6, s=1.25):
    a = V(arm); t = V((x+lean, y0+h, z)); P.tube([(x, y0-.05, z), (x+lean*.3, y0+h*.5, z), t], [.085, .065, .055], [sh('#4d463b', .8), '#5f574a', '#6b6354'], n=n, cap0=False)
    e = t+a*.55+UP*(-.10); P.bar(t+V((0, -.16, 0))-a*.08, e+UP*.03, .045, .05, '#33312f'); P.bar(t-UP*.55, t+a*.36-UP*.13, .03, .035, '#33312f'); f = e-UP*.26*s; lantern(P, f, s); return f
def pier_end():
    P = Part('PierEnd'); deck(P, 6, 6, 13)
    for x in (-2.4, 0, 2.4): P.box((x, .92, 0), (.18, .22, 5.95), '#5f5646', skip='u')
    for x in (-2.7, 2.7):
        for z in (-2.7, 2.7): pile(P, x, z, 1.02, .16, lean=(x*.08, z*.05), n=5)
    for z in (-2.7, 2.7): P.box((0, .72, z), (5.9, .22, .22), sh('#5f5646', rnd(.8, 1.05)))
    for x, z in ((-2.55, -2.6), (2.55, 1.2)): P.lathe((x, 1.08, z), [(.12, 0), (.10, .30), (.17, .36), (.15, .46)], ['#33322f', '#3f3d39', '#4a4641', '#5a5148'], n=6, cap0=False)
    c = V((-1.9, 1.08, -1.5)); P.box(c+UP*.08, (.62, .18, .62), '#574e40', skip='d'); P.bar(c+UP*.1, c+UP*2.5, .17, .17, '#6d6250', up=ZU); tip = c+V((-.35, 3.25, -2.2)); P.bar(c+UP*2.2+V((0, 0, .15)), tip, .11, .14, '#6d6250', w2=.08); P.bar(c+UP*1.3, (c+UP*2.2).lerp(tip, .5), .07, .08, '#574e40')
    P.rope(tip, tip-UP*1.7, .014, '#a39269', seg=1); P.box(tip-UP*1.75, (.10, .18, .08), '#3b3a38'); P.lathe(c+V((-.17, .85, 0)), [(.14, 0), (.07, .04), (.07, .30), (.14, .34)], '#3b3a38', n=6, axis='x'); P.bar(c+V((.2, .85, 0)), c+V((.2, 1.12, .12)), .03, .03, '#3b3a38')
    f = lamp_geo(P, 2.45, -2.45, 1.1, 2.9, -.10, (-.75, 0, -.35), n=5)
    build('pier_end', P, [('Lamp', f, None)], ao=.7, lo=.40, grade=pgrade, budget=700)
def lamp_post():
    P = Part('LampPost'); f = lamp_geo(P, 0, 0, 0, 3.0, .09, s=1.4); P.box((0, .06, 0), (.34, .30, .34), '#66665f', skip='d', wob=.03, taper=.8); build('lamp_post', P, [('Lamp', f, None)], ao=.3, lo=.5, ground=0, budget=200, grade=ggrade(hi=.8))
def o_crate(): P = Part('Crate'); crate(P, 0, 0, 0, .7, 0, h=.62); P.quad([(x*.3, .625, z*.3) for x, z in ((-1, -1), (0, -1), (0, 1), (-1, 1))], UP, '#8c7552'); P.quad([(x*.3, .605, z*.3) for x, z in ((.1, -1), (1, -1), (1, 1), (.1, 1))], UP, '#75614a'); build('crate', P, ao=.25, lo=.4, ground=0, var=.2, vs=6, budget=250, grade=ggrade(hi=.3))
def o_barrel(): P = Part('Barrel'); barrel(P, 0, 0, 0, 1.02, n=11); build('barrel', P, ao=.25, lo=.45, ground=0, var=.15, vs=5, budget=250, grade=ggrade(hi=.4))
def net_rack():
    P = Part('NetRack')
    for s in (-1, 1): P.tube([(s*1.4, -.2, -.42), (s*1.38, 1.85, .06)], .05, sh('#6b6252', rnd(.8, 1.1)), n=4); P.tube([(s*1.4, -.2, .42), (s*1.38, 1.85, -.06)], .05, sh('#6b6252', rnd(.8, 1.1)), n=4)
    P.tube([(-1.65, 1.76, 0), (1.62, 1.72, 0)], .045, '#7a6f5a', n=5)
    r = [[V((x, y-(.22*(1-(((x+i*.0)*1.4) % 1)*.6) if y < 1 else 0)+(.10*nz((x, y, 0), 2)), z+.10*nz((x, y, 3), 1.7))) for i, x in enumerate((-1.3, -.9, -.45, 0, .45, .9, 1.3))] for y, z in ((.55, -.42), (1.25, -.16), (1.79, 0), (1.15, .18), (.75, .40))]
    P.grid(r, lambda p: mix('#56665f', '#6d5f45', .5+1.2*nz(p, 2.2)), ('ref', (0, .2, -1)), both='#333b38')
    for i in range(6): P.blob((-1.2+.48*i, 1.80+.02*(i % 2), -.02), .06, '#b0894a' if i % 2 else '#8a4a35', seg=4, rings=2)
    build('net_rack', P, ao=.4, lo=.5, ground=0, budget=250, grade=ggrade(hi=.5))
def fish_rack():
    P = Part('FishRack')
    for x in (-1.5, 1.5):
        for s in (-1, 1): P.tube([(x+rnd(-.05, .05), -.2, s*.75), (x, 2.75, -s*.14)], .05, sh('#746a58', rnd(.75, 1.1)), n=3)
    for y, z in ((2.45, 0), (1.75, .31), (1.75, -.31)): P.tube([(-1.85, y+rnd(-.04, .04), z), (1.85, y+rnd(-.04, .04), z)], .035, '#857a65', n=3)
    n = 0
    def f2(p, L):
        a = rnd(-.5, .5); u = V((cos(a), 0, sin(a))); w = u.cross(UP); k = sh('#b0a180', rnd(.7, 1.1)); q = [p+UP*.05, p-UP*L*.5+u*.09, p-UP*L, p-UP*L*.5-u*.09]; P.add([q[0], q[1], q[2], q[3], p-UP*L*.5+w*.04, p-UP*L*.5-w*.04], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 0, 5)], [sh(k, .6), k, sh(k, .55), k, sh(k, 1.05), sh(k, .9)])
    for y, z, m in ((2.42, 0, 8), (1.72, .31, 7), (1.72, -.31, 7)):
        for i in range(m): f2(V((-1.45+2.9*(i+.5)/m+rnd(-.08, .08), y, z)), rnd(.5, .68))
    build('fish_rack', P, ao=.35, lo=.5, ground=0, budget=250, grade=ggrade(hi=.5))
def rope_coil():
    P = Part('RopeCoil'); pts = []; 
    for i in range(27): a = i*2*pi/9; k = i/9; pts.append(V((cos(a)*(.30-.035*(k > 2)+rnd(-.012, .012)), .05+.075*k, sin(a)*(.30-.035*(k > 2)+rnd(-.012, .012)))))
    pts += [V((.42, .10, .12)), V((.62, .03, .20)), V((.80, .03, .05))]; P.tube(pts, .042, [sh('#97845c', rnd(.8, 1.12)) for _ in pts], n=4); build('rope_coil', P, ao=.12, lo=.4, ground=0, var=.25, vs=9, budget=250)
def crab_pot():
    P = Part('CrabPot'); w = '#8a7b60'
    for x in (-.42, 0, .42):
        a = [V((x, .32*sin(pi*i/4)*1.35+.05, -.30*cos(pi*i/4))) for i in range(5)]; P.tube(a, .02, w, n=3, cap0=False, cap1=False)
    for z in (-.28, 0, .28): P.box((0, .03, z), (.92, .04, .05), sh(w, rnd(.7, 1.0)))
    for i in range(1, 4): q = V((0, .43*sin(pi*i/4)+.06, -.31*cos(pi*i/4))); P.tube([q-XU*.45, q+XU*.45], .014, sh(w, .85), n=3)
    c = lambda x: [V((x, .05, -.29)), V((x, .34, -.21)), V((x, .47, 0)), V((x, .34, .21)), V((x, .05, .29))]
    P.quad([(-.40, .06, 0), (.40, .06, 0), (.40, .42, 0), (-.40, .42, 0)], N_, '#3c4844', both=True)     # net funnel, seen between the hoops
    for s in (-1, 1):
        r = c(s*.42); m = V((s*.18, .22, 0))
        for i in range(4): P.quad([r[i], r[i+1], m], V((s, 0, 0)), '#4c5a54', both='#39443f')
    P.blob((.30, .10, -.36), .08, '#a5633c', seg=5, rings=3); P.rope((.30, .1, -.36), (.3, .44, -.05), .012, '#97845c', seg=1)
    build('crab_pot', P, ao=.2, lo=.5, ground=0, budget=250)
def buoy():
    P = Part('Buoy'); r, d = '#8a3b2c', '#2f3230'
    P.lathe((0, 0, 0), [(.25, -.75), (.62, -.35), (.72, .02), (.66, .30), (.30, .42)], [d, '#3d4a35', '#6d4032', r, sh(r, .8)], n=7, jit=.1)
    for i in range(4): a = 2*pi*(i+.5)/4; P.tube([(sin(a)*.46, .30, cos(a)*.46), (sin(a)*.17, 1.75, cos(a)*.17)], .028, d, n=3, cap0=False)
    P.torus((0, 1.05, 0), .31, .02, d, axis='y', n=4, m=3); P.lathe((0, 1.05, 0), [(.17, 0), (.12, .10), (.07, .28)], '#8d7a44', n=5); P.box((0, 1.76, 0), (.34, .05, .34), d)
    lantern(P, (0, 1.93, 0), 1.2, glow='#ffb35c'); P.M = Matrix.Identity(4); P.warp(lambda p: V((p.x+.05*p.y, p.y, p.z+.02*p.y)))
    build('buoy', P, [('Lamp', (.10, 1.93, .04), None)], ao=.4, lo=.45, budget=250, var=.2, vs=5, grade=lambda p, n, c: mix(mix(c, '#7a5a40', .5*max(0, nz((p.x*4, p.y, p.z*4), 1))), '#3b4a2c', .7*smooth(.12, -.25, p.y)))
def anchor():
    P = Part('Anchor'); P.M = T((0, .11, .05)) @ RX(-83) @ RZ(6); c = '#4a3f38'
    P.tube([(0, -.55, 0), (0, .80, 0)], [.075, .05], c, n=5); P.tube([(-.55, .62, 0), (0, .66, 0), (.55, .62, 0)], [.03, .045, .03], sh('#6b5a44', 1), n=5); P.torus((0, .90, 0), .11, .025, c, axis='z', n=7, m=3)
    for s in (-1, 1): P.tube([(0, -.58, 0), (s*.30, -.50, 0), (s*.52, -.18, 0)], [.075, .06, .04], sh(c, rnd(.9, 1.2)), n=5); P.add([(s*.38, -.30, -.10), (s*.38, -.30, .10), (s*.60, .02, 0), (s*.47, -.22, .0), (s*.52, -.26, 0)], [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)] if 0 else [(0, 1, 3), (0, 3, 2), (1, 2, 3), (0, 4, 1), (0, 2, 4), (1, 4, 2)], '#5a4a3e')
    P.M = Matrix.Identity(4); P.torus((-.10, .14, -1.03), .09, .02, '#5a4a3e', axis='y', n=6, m=3); P.torus((-.18, .05, -1.16), .09, .02, '#4a3f38', axis='y', n=6, m=3)
    build('anchor', P, ao=.25, lo=.45, ground=0, var=.3, vs=6, budget=250, grade=lambda p, n, c: mix(c, '#8a4a2c', .6*max(0, nz(p, 5)+.1)))
def bench():
    P = Part('Bench')
    for z in (-.14, .06): P.box((0, .46+.01*(z > 0), z), (1.7, .06, .18), weather('#82745c', .5), wob=.012)
    for s in (-1, 1): P.box((s*.62, .21, -.04), (.09, .46, .36), '#5f5646', skip='u', taper=.85); P.bar((s*.66, .1, .10), (s*.66, .98, .24), .07, .07, '#5f5646', up=ZU)
    for y in (.68, .86): P.bar((-.85, y, .13+.15*(y-.5)), (.85, y+.02, .13+.15*(y-.5)), .04, .13, weather('#82745c', .5))
    build('bench', P, ao=.25, lo=.45, ground=0, budget=250, grade=ggrade(hi=.4))
def cart():
    P = Part('Cart'); P.M = T((0, .0, 0)) @ RX(4)
    for i in range(4): P.box((-.42+.28*i, .62, 0), (.285, .05, 1.5), weather('#7d6d54', .5), skip='ew' if 0 < i < 3 else 'e' if i == 0 else 'w')
    for s in (-1, 1): P.bar((s*.57, .80, -.75), (s*.57, .80, .75), .04, .26, weather('#6f6049', .5)); P.bar((s*.48, .56, -.7), (s*.36, .60, 1.95), .06, .07, '#5f5240')
    P.box((0, .80, -.75), (1.1, .26, .04), weather('#6f6049', .5)); P.tube([(-.72, .42, -.05), (.72, .42, -.05)], .035, '#3b3937', n=3)
    for s in (-1, 1):
        c = V((s*.68, .42, -.05)); P.torus(c, .39, .04, '#5a4a38', axis='x', n=8, m=3)
        for i in range(3): a = pi*i/3+.3*s; d = V((0, sin(a), cos(a)))*.38; P.bar(c-d, c+d, .035, .045, '#6b5a44', up=XU, skip_ends=True)
    build('cart', P, ao=.35, lo=.45, ground=0, budget=250, grade=ggrade(hi=.4))
def fence():
    P = Part('Fence')
    for i, x in enumerate((-1.48, 0, 1.40)): P.bar((x+rnd(-.05, .05), -.4, 0), (x+rnd(-.08, .08), 1.12+rnd(-.1, .1), rnd(-.05, .05)), .10, .10, sh('#6b6252', rnd(.8, 1.1)), up=ZU)
    for y in (.42, .86):
        a = V((-1.5, y, -.07)); m = V((.02, y+rnd(-.05, .05), -.07)); b = V((1.5, y, -.07)); P.bar(a, m, .035, .12, weather('#7d7462', .6)); P.bar(m, b, .035, .12, weather('#7d7462', .6))
    for i in range(7): x = -1.3+.42*i; h = rnd(.85, 1.15); P.bar((x, .12+rnd(0, .1), -.11), (x+rnd(-.05, .05), h, -.11), .025, .11, weather('#8a806c', .6), up=N_)
    build('fence', P, ao=.25, lo=.5, ground=0, budget=250, grade=ggrade(hi=.6))
def boulder(P, ce, r, c='#666862', seg=7, rings=4, wob=.16):
    P.blob(ce, r, lambda p: mix(sh(c, rnd(.75, 1.15)), '#565f45', max(0, nz(p, 2)*.8)), seg=seg, rings=rings, wob=wob, jit=.12)
def shrine():
    P = Part('Shrine'); B = '#c2bba2'; W = '#7d7566'
    P.loft([[V((cos(2*pi*i/9)*r*(1+rnd(-.08, .08)), y, sin(2*pi*i/9)*r*.8*(1+rnd(-.08, .08)))) for i in range(9)] for r, y in ((1.75, -.4), (1.6, .10), (1.35, .20))], lambda p: sh('#5f625c', rnd(.8, 1.1)), cap0=False)
    # two whale ribs leaning together over the slab
    for s in (-1, 1):
        P.tube([(s*1.05, .0, .25), (s*1.30, .9, .22), (s*1.12, 1.8, .15), (s*.62, 2.55, .05), (s*(.02-.10*(s > 0)), 2.95+.08*s, -.02+.04*s)], [.13, .115, .10, .08, .03], [sh(B, .6), sh(B, .85), B, sh(B, 1.05), B], n=5)
        P.tube([(s*.72, .0, .60), (s*.95, .8, .62), (s*.72, 1.55, .55), (s*.35, 1.95, .45)], [.09, .08, .065, .02], [sh(B, .55), sh(B, .8), sh(B, .95), B], n=4)
    # driftwood trunk, altar slab on vertebrae
    P.tube([(-.12, .1, .52), (.08, .9, .50), (-.10, 1.6, .46), (.12, 2.25, .40), (.05, 2.6, .36)], [.17, .14, .12, .08, .04], [sh(W, .7), W, sh(W, 1.1), W, sh(W, 1.1)], n=5)
    for a, b, c in (((-.02, 1.35, .48), (-.42, 1.72, .30), (-.60, 2.12, .32)), ((.05, 1.8, .44), (.45, 2.0, .26), (.52, 2.34, .16)), ((-.05, 1.5, .47), (.35, 1.42, .22), (.62, 1.62, .10))): P.tube([a, b, c], [.07, .05, .015], W, n=4, cap0=False)
    P.box((0, .68, -.05), (1.35, .13, .72), '#4d463d', wob=.03)
    for s in (-1, 1): P.lathe((s*.42, .16, -.05), [(.20, 0), (.14, .22), (.21, .46)], [sh(B, .6), sh(B, .8), B], n=6); P.spike((s*.55, .40, -.05), (s*.92, .50, -.12), .08, sh(B, .85), n=3)
    # seal-like skull with a third socket
    sk = V((0, .92, -.10)); P.loft([[sk+V((cos(2*pi*(i+.5)/6)*rx, sin(2*pi*(i+.5)/6)*ry+dy, z)) for i in range(6)] for z, rx, ry, dy in ((.18, .10, .09, 0), (.06, .19, .17, .02), (-.10, .16, .13, 0), (-.28, .09, .07, -.05), (-.36, .05, .04, -.06))], [sh(B, .8), B, B, sh(B, .95), sh(B, .7)])
    for x, y, r in ((-.095, .07, .042), (.095, .07, .042), (0, .125, .034)): P.quad([sk+V((x+cos(2*pi*i/5)*r, y+sin(2*pi*i/5)*r, -.185+.1*(.10-y)*0-(.0 if y > .1 else .035))) for i in range(5)], N_, '#0d0e10', ao=False)
    for s in (-1, 1): P.tube([sk+V((s*.13, .12, .08)), sk+V((s*.34, .30, .10)), sk+V((s*.32, .55, .02))], [.045, .035, 0], '#8d826a', n=4, tip=True, cap0=False)
    # candles
    for x, z, h in ((-.52, -.22, .20), (-.40, -.30, .11), (.45, -.25, .24), (.57, -.12, .13), (.30, -.32, .08), (-.95, -.70, .13), (.9, -.75, .17)):
        y = .745 if abs(x) < .7 else .18; P.lathe((x, y, z), [(.045, 0), (.035, h)], ['#a89c80', '#d8cca8'], n=5, cap0=False); P.lathe((x, y+h+.02, z), [(0, -.02), (.022, .02), (0, .10)], ['#e08a30', '#ffc860', '#ffe9a8'], n=4, mat=1, jit=0)
    # hung charms, eye-spiral on the trunk stone
    for x, y, z, L in ((-.60, 2.10, .32, .5), (.52, 2.32, .16, .7), (.0, 2.90, 0, .55)): P.rope((x, y, z), (x, y-L, z), .010, '#8c7a55', seg=1); P.lathe((x, y-L-.06, z), [(0, -.08), (.05, 0), (0, .07)], sh(B, .9), n=4)
    P.quad([(-.14, .20, -1.12), (.14, .20, -1.12), (.10, .215, -.86), (-.10, .215, -.86)], UP, '#5a1f1c', ao=False)
    build('shrine', P, ao=.6, lo=.36, ground=0, budget=800, grade=ggrade(hi=.9, amt=.6))
def ruin():
    P = Part('Ruin'); c = '#74746d'
    def wall(a, b, hs, th=.55, gap=None):
        a, b = V(a), V(b); d = (b-a); L = d.length; d.normalize(); n = V((d.z, 0, -d.x)); k = len(hs)
        for i, h in enumerate(hs):
            rows = max(1, round(h/.55)); w = L/k
            for j in range(rows):
                if gap and gap(i, j): continue
                hh = h/rows; ce = a+d*w*(i+.5+(.16 if j % 2 else -.16))+UP*(hh*(j+.5)-.0); r = Matrix.Rotation(math.atan2(-d.z, d.x)+rnd(-.05, .05), 4, 'Y')
                P.box(ce, (w*rnd(.96, 1.06), hh*1.02, th*rnd(.85, 1.1)), mix(sh(c, rnd(.65, 1.15)), '#7a705c', rnd(0, .4)), rot=r, wob=.035, skip='d' if j == 0 else ('d' if not gap else ''))
    wall((-3, 0, 2.4), (3, 0, 2.4), [2.9, 3.3, 3.0, 2.2, 1.7, 1.0, .6], gap=lambda i, j: i in (1, 2) and j in (2, 3)); wall((-3, 0, -2.4), (-3, 0, 2.1), [.6, 1.1, 1.7, 2.4, 2.9]); wall((3, 0, -2.2), (3, 0, 2.1), [1.5, .6, .5, .55]); wall((-3, 0, -2.4), (-1.2, 0, -2.4), [.5, .9]); wall((1.1, 0, -2.4), (3, 0, -2.4), [2.2, 1.4])
    for i in range(9): boulder(P, (rnd(-3.6, 3.6), .08, rnd(-3.6, 2)), (rnd(.2, .42), rnd(.15, .28), rnd(.2, .4)), seg=5, rings=3)
    P.bar((-2.7, 2.55, 2.0), (.9, .15, -.6), .20, .20, '#4a4036'); P.bar((-2.4, .15, .2), (.6, .30, 1.6), .16, .16, '#4a4036')
    build('ruin', P, ao=.8, lo=.38, ground=0, budget=900, grade=ggrade(hi=1.8, amt=.7, lichen=.5))
def camp():
    P = Part('Camp'); cv = '#8f8468'; x0 = -.9
    R = lambda z, w, h, s=0: [V((x0-w, 0, z)), V((x0-w*.5, h*.52-s, z)), V((x0, h, z)), V((x0+w*.5, h*.52-s, z)), V((x0+w, 0, z))]
    g = [R(-1.2, .95, 1.45), R(-.3, .98, 1.32, .06), R(.6, .98, 1.36, .05), R(1.3, .90, 1.2)]; tc = lambda p: mix(sh(cv, rnd(.85, 1.1)), '#5d5f4a', .5*max(0, nz(p, 2)+.2))
    P.grid(g, tc, lambda p: V((p.x-x0, .5, 0)), both='#4a4336'); P.quad(g[3], S_, sh(cv, .8), both='#3a342b'); P.quad([g[0][0], g[0][1], g[0][2], V((x0-.22, .02, -1.32))], N_, sh(cv, .95), both='#4a4336'); P.quad([g[0][4], g[0][3], g[0][2], V((x0+.72, .5, -1.42))], N_, sh(cv, 1.05), both='#4a4336')
    P.tube([(x0, -.1, -1.22), (x0+.03, 1.62, -1.24)], .03, '#5f5240', n=4); P.rope((x0, 1.45, -1.2), (x0, 0, -2.2), .01, '#97845c', seg=1); P.rope((x0, 1.2, 1.3), (x0, 0, 2.2), .01, '#97845c', seg=1); P.box((x0, .05, .1), (.7, .10, 1.7), '#5d4a42', skip='d')
    f = V((1.15, 0, -.7)); P.quad([f+V((cos(-i*pi/4)*.46, .02, sin(-i*pi/4)*.46)) for i in range(8)], UP, '#1c1a19')
    for i in range(8): a = 2*pi*i/8; boulder(P, f+V((cos(a)*.5, .06, sin(a)*.5)), (.14, .12, .13), seg=4, rings=2)
    for i in range(4): a = i*1.7; P.bar(f+V((cos(a)*.38, .05, sin(a)*.38)), f+V((-cos(a)*.10, .20, -sin(a)*.10)), .07, .07, '#25211f')
    P.lathe((1.75, 0, .15), [(.13, .02), (.14, .20), (.10, .24)], '#33383a', n=6); P.tube([(.5, .12, .55), (1.9, .12, .9)], .14, ['#6b5d49', '#77684f'], n=6)
    build('camp', P, ao=.5, lo=.4, ground=0, budget=400, grade=ggrade(hi=.5))
def standing_stone():
    P = Part('StandingStone'); lv = [(-.5, .62, .36), (0, .60, .34), (.9, .54, .30), (1.8, .50, .27), (2.5, .36, .22), (2.85, .14, .12)]; R = []
    for y, a, b in lv: R.append([V((x*a*(1+rnd(-.08, .08))+.05*y, y+(.12*x if y > 2 else 0), z*b*(1 if z < 0 else 1+rnd(-.1, .1)))) for x, z in ((-.7, -1), (.7, -1), (1, -.2), (.7, 1), (-.7, 1), (-1, .1))])
    P.loft(R, lambda p: mix(sh('#5d625f', rnd(.8, 1.15)), '#3a4144', smooth(2.6, 0, p.y)*.5), cap0=False, jit=.1)
    # glyphs ride on the front face
    def zf(y):
        for (y0, r0), (y1, r1) in zip([(l[0], r) for l, r in zip(lv, R)], [(l[0], r) for l, r in zip(lv, R)][1:]):
            if y <= y1: k = (y-y0)/(y1-y0); return lerp((r0[0].z+r0[1].z)/2, (r1[0].z+r1[1].z)/2, k)
        return 0
    G = '#5fc79a'
    def st(a, b, w=.024, f=.8):
        a, b = [V((p[0]+.05*p[1], p[1], zf(p[1])-.018)) for p in (a, b)]; d = (b-a).normalized()*w; r = V((d.y, -d.x, 0)); P.quad([a-d-r, b+d-r, b+d+r, a-d+r], N_, sh(G, f), mat=1, jit=0)
    for a, b in (((0, .75), (0, 1.12)), ((0, 1.12), (-.17, 1.30)), ((0, 1.12), (.17, 1.30)), ((-.13, .88), (.13, .88))): st(a, b)
    pts = [(cos(2*pi*i/6)*.16, 1.66+sin(2*pi*i/6)*.13) for i in range(7)]
    for a, b in zip(pts, pts[1:]): st(a, b)
    st((0, 1.60), (0, 1.72), .034, 1.0); st((-.2, 2.05), (0, 2.22), f=.6); st((0, 2.22), (.18, 2.02), f=.6); st((0, 2.0), (0, 2.12), f=.6)
    for i in range(5): a = i*1.25+.4; boulder(P, (cos(a)*.62, .02, sin(a)*.46), (.2, .14, .17), seg=4, rings=2)
    build('standing_stone', P, ao=.5, lo=.45, ground=0, budget=200, grade=ggrade(hi=1.4, amt=.75))
def bottle():
    P = Part('Bottle'); g = '#3f6252'; P.M = T((0, .058, 0)) @ RX(90) @ RZ(0); P.lathe((0, -.16, 0), [(.05, 0), (.058, .02), (.058, .17), (.022, .235), (.020, .30)], [sh(g, .6), g, sh(g, 1.2), sh(g, 1.35), g], n=7, cap1=False); P.lathe((0, .135, 0), [(.021, -.0), (.019, .045)], '#9a7a52', n=5)
    P.lathe((0, -.08, 0), [(.0595, 0), (.0595, .07)], '#cbbd94', n=7, cap0=False, cap1=False); build('bottle', P, ao=.05, lo=.55, ground=0, var=.1, vs=20, budget=100)
def chest():
    P = Part('Chest'); w, d = .92, .54; I = '#3a3836'
    for i in range(3): P.box((0, .075+.14*i, 0), (w, .146, d), weather('#6b4f35', .35), skip='u' if i == 2 else ('d' if i == 0 else 'ud'))
    n = 5; arc = lambda x, k=1.0: [V((x, .43+.21*k*sin(pi*i/n), -d/2*k*cos(pi*i/n)-.012)) for i in range(n+1)]
    for q in range(3):
        a, b = arc(-w/2-.01+(w+.02)*q/3), arc(-w/2-.01+(w+.02)*(q+1)/3)
        for i in range(n): k = weather('#755639', .3); P.quad([a[i], b[i], b[i+1], a[i+1]], (a[i]+a[i+1])/2-V((a[i].x, .42, 0)), k)
    for s in (-1, 1): P.quad(arc(s*(w/2+.01)), (s, 0, 0), '#5f4630')
    for x in (-.31, .31):
        a, b = arc(x-.035, 1.05), arc(x+.035, 1.05); P.grid([a, b], I, lambda p: V((0, p.y-.42, p.z))); P.quad([(x-.035, .0, -d/2-.012), (x+.035, .0, -d/2-.012), (x+.035, .44, -d/2-.012), (x-.035, .44, -d/2-.012)], N_, I); P.quad([(x-.035, .0, d/2+.012), (x+.035, .0, d/2+.012), (x+.035, .44, d/2+.012), (x-.035, .44, d/2+.012)], S_, I)
    P.box((0, .42, -d/2-.03), (.16, .18, .05), '#a08643', skip='f'); P.quad([(-.018, .37, -d/2-.057), (.018, .37, -d/2-.057), (.018, .42, -d/2-.057), (-.018, .42, -d/2-.057)], N_, '#0d0c0c', ao=False)
    for s in (-1, 1): P.torus((s*(w/2+.035), .27, 0), .075, .014, I, axis='x', n=6, m=3)
    for x in (-1, 1):
        for z in (-1, 1): P.box((x*(w/2-.03), .05, z*(d/2-.03)), (.09, .12, .09), I)
    build('chest', P, ao=.2, lo=.45, ground=0, var=.2, vs=6, budget=300)
def well():
    P = Part('Well'); n = 10; r1, r0 = .82, .58; p = lambda r, y, i, o=0: V((cos(2*pi*(i+o)/n)*r, y, sin(2*pi*(i+o)/n)*r))
    for j, (a, b) in enumerate(((-.4, .30), (.30, .58), (.58, .84))):
        for i in range(n): ce = p(1, 0, i+.5); k = mix(sh('#6f706a', rnd(.65, 1.15)), '#525a42', rnd(0, .4)); P.quad([p(r1*(1.05-.03*j), a, i), p(r1*(1.05-.03*j), a, i+1), p(r1*(1.02-.03*j), b, i+1), p(r1*(1.02-.03*j), b, i)], ce, k)
    for i in range(n): P.quad([p(r1*.96, .84, i), p(r1*.96, .84, i+1), p(r0, .84+rnd(0, .02), i+1), p(r0, .84, i)], UP, sh('#7d7e76', rnd(.75, 1.1))); P.quad([p(r0, .845, i), p(r0, .845, i+1), p(r0, .25, i+1), p(r0, .25, i)], -p(1, 0, i+.5), '#2a2c2a')
    P.quad([p(r0, .28, -i) for i in range(n)], UP, '#07090a', ao=False)
    for s in (-1, 1): P.bar((s*.78, .1, 0), (s*.74+.03, 2.05, .02), .11, .11, '#5f5646', up=ZU)
    for s in (-1, 1):
        for i in range(3): x = -.70+.7*i; P.bar((x, 1.86, s*.72), (x, 2.42, -s*.01), .68, .045, weather('#6f675a', .5), up=(0, 1, s*.8))
    P.tube([(-.82, 1.55, .01), (.95, 1.55, .01)], .055, '#6b5d49', n=5); P.lathe((-.16, 1.55, .01), [(.10, 0), (.10, .3)], '#97845c', n=6, axis='x'); P.bar((.95, 1.55, .01), (.97, 1.27, .08), .04, .04, '#3b3937'); P.bar((.95, 1.28, .08), (1.18, 1.28, .08), .035, .035, '#5f5240')
    P.rope((0, 1.46, .05), (.02, 1.02, .05), .012, '#97845c', seg=1); P.lathe((.02, .74, .05), [(.11, 0), (.14, .22)], ['#5d4c38', '#7a654a'], n=6); P.rope((-.11, .95, .05), (.02, 1.04, .05), .010, '#3b3937', seg=1); P.rope((.15, .95, .05), (.02, 1.04, .05), .010, '#3b3937', seg=1)
    build('well', P, ao=.5, lo=.36, ground=0, budget=400, grade=ggrade(hi=.9, amt=.6))
def grave():
    P = Part('Grave'); P.M = T((0, -.1, 0)) @ RZ(-7) @ RX(5); P.bar((0, -.2, .0), (0, 1.25, 0), .11, .06, '#8a8678', up=N_); P.bar((-.36, .86, -.005), (.36, .90, -.005), .05, .11, '#969284'); P.M = P.M @ T((0, 0, 0))
    for s in (-1, 1): P.bar((s*.42, .72, 0), (0, 1.36, 0), .13, .035, '#5f5b50', up=(s*.8, .5, 0))
    P.quad([(-.16, .56, -.04), (.16, .56, -.04), (.16, .72, -.04), (-.16, .72, -.04)], N_, '#3a3630'); P.M = Matrix.Identity(4)
    P.blob((0, -.02, -.95), (.44, .22, .92), lambda p: mix('#4a4634', '#5d6240', .5+nz(p, 3)), seg=8, rings=4, wob=.08)
    for i in range(5): boulder(P, ((-1)**i*.42, .02, -.3-.32*i), (.12, .10, .11), seg=4, rings=2)
    build('grave', P, ao=.35, lo=.45, ground=0, budget=150, grade=ggrade(hi=.5))
def cave():
    P = Part('Cave'); n = 18; Rk = '#5a5f60'
    def ph(i): return 2*pi*i/n
    def mouth(i, k, z, j=0):    # irregular arch, flat floor
        a = ph(i); x, y = sin(a), cos(a); return V((x*1.75*k*(1+.16*nz((x*2, y*2, 0), 1.3, 4)), max(-.02, 1.35+y*1.75*k*(1+.14*nz((x*2, y*2, 5), 1.3, 2))) if y > -.75 else -.02, z+.22*nz((x*2, y*2, z), 1.1)))
    tun = [[V((sin(ph(i))*.25+.3, .8+cos(ph(i))*.3, -.2)) for i in range(n)], [mouth(i, .62, -1.0)+V((.15, 0, 0)) for i in range(n)], [mouth(i, .82, -2.4) for i in range(n)], [mouth(i, .97, -3.7) for i in range(n)]]
    dome = []
    for t in (.58, .76, 1.0, 1.28, 1.6, 1.92, 2.25, 2.6, 2.92):
        r = []
        for i in range(n):
            a = ph(i); d = V((sin(t)*sin(a), sin(t)*cos(a), -cos(t))); p = V((d.x*5.0, d.y*5.0, d.z*4.6)); p *= 1+.30*nz(d, 1.6, 3)+.16*nz(d, 4.2, 8)
            y = p.y+1.1; p.y = y*.95 if y > 0 else max(-1.4, y*.8); r.append(p)
        dome.append(r)
    lip = [mouth(i, 1.10, -4.25) for i in range(n)]
    rc = lambda p: mix(mix(sh(Rk, 1+.5*nz(p, 1.1)), '#464c4e', max(0, nz(p, .7, 4))), '#5b6440', 0)
    P.loft(tun+[lip], [sh('#030404', 1), '#0a0c0d', '#1c2022', '#363c3e', '#565c5d'], cap0=True, cap1=False, fix=False, jit=.1, ao=False, out=lambda p: V((-p.x+.1, 1.35-p.y, -.6)))
    P.loft([lip]+dome, rc, cap0=False, cap1=True, jit=.13, out=lambda p: V((p.x, p.y-.3, p.z-.2)) if p.z > -4.0 else V((p.x*.4, .4, -2)))
    # stone teeth, fallen blocks, kelp-ish roots, bones
    for a, L in ((-.62, .75), (-.30, 1.1), (.02, .6), (.30, .95), (.62, .7)): b = V((sin(a)*1.68, 1.35+cos(a)*1.72, -4.0)); P.spike(b+V((0, .12, .05)), b-UP*L+V((rnd(-.08, .08), 0, 0)), .20, [sh(Rk, .8), sh(Rk, .55)], n=4)
    for s in (-1, 1): b = V((s*1.35, -.15, -4.3)); P.spike(b, b+V((-s*.12, .85+.25*s, 0)), .26, [sh(Rk, .65), sh(Rk, 1.0)], n=5)
    for x, z, r in ((-2.9, -4.5, .8), (2.8, -4.7, .65), (3.9, -3.6, .95), (-4.2, -3.0, 1.0), (-2.1, -5.5, .35), (2.0, -5.7, .3)): boulder(P, (x, r*.25, z), (r, r*.75, r*.85), Rk, seg=7, rings=4)
    for i in range(5): x = -1.2+.55*i; q = V((x, .03, -5.0-.3*(i % 3))); P.bar(q, q+V((rnd(-.3, .3), .05, rnd(-.3, .3))).normalized()*.45, .05, .05, '#a39c86')
    build('cave', P, ao=1.6, lo=.34, ground=0, vs=1.1, var=.14, budget=1200, grade=lambda p, n, c: mix(mix(c, '#56603f', .75*smooth(.45, .85, n.y)*max(0, .55+1.3*nz(p, .8))*(abs(p.x) > 1.8 or p.y > 2.6)), '#2c3533', .45*smooth(1.0, 0, p.y)))
JOBS = dict(pier_section=pier_section, pier_end=pier_end, lamp_post=lamp_post, crate=o_crate, barrel=o_barrel, net_rack=net_rack, fish_rack=fish_rack, rope_coil=rope_coil, crab_pot=crab_pot, buoy=buoy, anchor=anchor, bench=bench, cart=cart, fence=fence,
            shrine=shrine, ruin=ruin, camp=camp, standing_stone=standing_stone, bottle=bottle, chest=chest, well=well, grave=grave, cave=cave)
