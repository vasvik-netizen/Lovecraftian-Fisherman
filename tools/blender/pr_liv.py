"""Dyr, folk på avstand, andre båter, pynt ute, hender og båtens oppgraderinger.
Dyr og fjerne folk er én del hver. shaders/dyr.gdshader beveger dem ut fra hvor punktene ligger, så mål som benhøyde og kroppsbredde er de samme her og i scripts/world/wildlife.gd."""
from kit_props import *
from pr_boats import terna_hull, paint
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def done(name, P, b=300, **k): build(name, P, budget=b, **dict(dict(ao=.12, lo=.6, var=.10, vs=5), **k))
def ell(P, z, rx, ry, cy, c, n=7, **k):
    """kropp langs z: lister med stasjoner"""
    P.loft([[V((sin(2*pi*(i+.5)/n)*a, y+cos(2*pi*(i+.5)/n)*b, q)) for i in range(n)] for q, a, b, y in zip(z, rx, ry, cy)], c, **k)

# ---------------------------------------------------------------- fugler: vingene ligger ut til siden (x), skulderen er ved |x| = w0
def bird(name, L, body, back, wing, tipc, beak, span, w0, neck=0.0, tail=.10, ry=1.0, legs=None, belly=None):
    P = Part('Bird'); z = [-L*.52, -L*.42, -L*.27, 0, L*.22, L*.42]; r = [.022, .042, .05, .085, .062, .02]
    k = L/.6; R = [q*k for q in r]; cy = [neck+.035*k, neck+.03*k, neck*.45+.01*k, 0, .005*k, .02*k]
    ell(P, z, R, [q*ry for q in R], cy, lambda p: mix(belly or body, back, smooth(-.02*k, .04*k, p.y-(neck*smooth(0, -L*.4, p.z)))), n=6)
    P.spike((0, neck+.035*k, z[0]+.01), (0, neck+.02*k, z[0]-.10*k), .02*k, beak, n=4)
    P.quad([(-.03*k, .02*k, L*.36), (.03*k, .02*k, L*.36), (tail*.6*k, .02*k, L*.36+tail*1.5*k), (-tail*.6*k, .02*k, L*.36+tail*1.5*k)], UP, tipc, both=True)
    for s in (-1, 1):
        a = [V((s*w0*.6, .03*k, -L*.20)), V((s*w0*.6, .03*k, L*.18)), V((s*span*.45, .05*k, -L*.27)), V((s*span*.45, .05*k, L*.10)), V((s*span, .02*k, L*.04))]
        F = [(0, 1, 3, 2), (2, 3, 4)]
        for up in (1, -1): P.add([p+UP*.006*up for p in a], [f for f in F], [wing, wing, wing, wing, tipc] if up > 0 else [sh(belly or body, .8)]*4+[tipc], out=UP*up, jit=.08)
        P.blob((s*.028*k, neck+.045*k, -L*.44), .008*k, '#0d0d0d', seg=3, rings=2, ao=False)
        if legs: P.tube([(s*.025*k, -.05*k, .03*k), (s*.03*k, -.17*k, .02*k)], .007*k, legs, n=3, cap0=False)
    done(name, P, 220)
JOBS['maake'] = lambda: bird('maake', .56, '#d9d8d0', '#8f969a', '#8b9297', '#1c1d20', '#c9a04a', .68, .06, legs='#b08a5a')
JOBS['kraake'] = lambda: bird('kraake', .48, '#6d6c69', '#75736f', '#1d1d20', '#121214', '#17171a', .46, .06, legs='#1a1a1c')
JOBS['skarv'] = lambda: bird('skarv', .82, '#1f2624', '#26302c', '#1b2220', '#121615', '#8a7a4a', .62, .075, neck=.20, legs='#15181a')
@job
def aerfugl():
    """Svømmende ærfugl. Vannlinja er y = 0."""
    P = Part('Duck'); W, B, O = '#d6d2c4', '#17181a', '#8d8a62'
    ell(P, [-.17, -.06, .10, .24, .33], [.05, .11, .13, .09, .02], [.05, .09, .10, .06, .02], [.05, .05, .05, .07, .10], lambda p: B if p.y < .055 else W, n=7)
    ell(P, [-.31, -.25, -.18, -.12], [.018, .042, .05, .03], [.018, .045, .055, .03], [.20, .22, .225, .20], lambda p: B if p.y > .235 else mix(W, O, .5*(p.z > -.17)), n=6)
    P.spike((0, .205, -.29), (0, .17, -.39), .024, '#8f9a5a', n=4); P.tube([(0, .20, -.17), (0, .10, -.12)], [.04, .06], W, n=5)
    done('aerfugl', P, 200)

# ---------------------------------------------------------------- dyr på land: beina er alt under «ben», hodet alt foran «hode»
def beast(name, z, rx, ry, cy, c, legs, legc, lh, head, n=8, b=300):
    P = Part('Beast'); ell(P, z, rx, ry, cy, c, n=n)
    for x, q in legs:
        for s in (-1, 1): P.tube([(s*x, lh+.05, q), (s*x, lh*.45, q+.01), (s*x, 0, q-.01)], [lh*.16, lh*.10, lh*.10], [legc, legc, sh(legc, .5)], n=4, cap0=False)
    head(P); done(name, P, b, ground=0)
@job
def sau():
    wool = lambda p: sh('#b3a88e', .72+.5*(nz(p, 9)+.4))
    def head(P):
        ell(P, [-.72, -.66, -.55, -.42], [.035, .055, .07, .06], [.04, .06, .085, .08], [.60, .63, .70, .70], '#3a3230', n=6)
        for s in (-1, 1): P.quad([(s*.06, .74, -.50), (s*.17, .72, -.47), (s*.06, .70, -.45)], UP, '#3a3230', both=True)
    beast('sau', [-.46, -.36, -.12, .16, .38, .47], [.09, .19, .235, .24, .19, .07], [.10, .18, .22, .23, .19, .08], [.68, .62, .60, .59, .60, .62], wool, [(.12, -.27), (.12, .28)], '#2f2926', .36, head)
@job
def hund():
    B = lambda p: '#c8c0aa' if p.y < .33 or nz(p, 5, 2) > .22 else '#3a2c22'
    def head(P):
        ell(P, [-.56, -.50, -.42, -.36, -.28], [.022, .03, .055, .06, .04], [.02, .03, .06, .065, .05], [.52, .53, .57, .58, .54], lambda p: '#c8c0aa' if abs(p.x) < .02 or p.z < -.48 else '#3a2c22', n=6)
        for s in (-1, 1): P.spike((s*.04, .62, -.36), (s*.075, .70, -.34), .03, '#2a201a', n=3)
        P.tube([(0, .46, .29), (0, .58, .42), (0, .66, .44)], [.03, .035, .01], ['#3a2c22', '#3a2c22', '#c8c0aa'], n=5)
    beast('hund', [-.30, -.20, 0, .20, .31], [.06, .10, .095, .085, .05], [.09, .13, .11, .10, .06], [.45, .42, .42, .44, .45], B, [(.065, -.19), (.065, .21)], '#a89f8a', .30, head)
@job
def katt():
    B = lambda p: '#17161a' if nz(p, 8) < .25 else '#8a8478'
    def head(P):
        P.blob((0, .30, -.24), (.05, .045, .05), '#1a191d', seg=6, rings=4)
        for s in (-1, 1): P.spike((s*.028, .33, -.24), (s*.036, .385, -.235), .02, '#1a191d', n=3); P.blob((s*.02, .307, -.287), .008, '#c9b04a', seg=3, rings=2, ao=False)
        P.tube([(0, .25, .17), (0, .34, .26), (.02, .46, .27), (.03, .50, .23)], [.018, .018, .016, .010], '#17161a', n=4)
    beast('katt', [-.21, -.14, .02, .14, .20], [.03, .052, .055, .055, .03], [.04, .06, .06, .06, .035], [.27, .24, .23, .24, .25], B, [(.035, -.13), (.035, .13)], '#17161a', .17, head)
@job
def hone():
    def head(P):
        ell(P, [-.17, -.13, -.08, -.03], [.015, .03, .035, .05], [.02, .03, .05, .07], [.31, .32, .28, .20], '#7a4326', n=5)
        P.spike((0, .31, -.16), (0, .295, -.205), .014, '#c9a04a', n=3); P.box((0, .36, -.125), (.012, .045, .055), '#8f2620'); P.box((0, .275, -.155), (.012, .035, .02), '#8f2620')
        P.quad([(0, .20, .12), (0, .36, .24), (0, .30, .28), (0, .16, .16)], (1, 0, 0), '#2a211c', both=True)
    beast('hone', [-.10, -.05, .04, .12, .17], [.03, .075, .09, .065, .02], [.04, .08, .085, .06, .03], [.20, .18, .17, .19, .22], lambda p: sh('#7a4326', .7+.6*(nz(p, 14)+.4)), [(.035, .01)], '#b08a4a', .11, head)

# ---------------------------------------------------------------- dyr i sjøen
@job
def sel():
    """Sel på berg, buken på y = 0. Hodet løftes foran z = -0,45."""
    P = Part('Seal'); c = lambda p: mix('#6b6860', '#2a2a2a', smooth(-.05, .3, nz(p, 5))+.35*smooth(.1, .4, p.y))
    ell(P, [-.86, -.80, -.70, -.56, -.30, .10, .50, .80, .95], [.05, .085, .11, .12, .22, .27, .20, .09, .05], [.05, .075, .10, .12, .20, .23, .17, .07, .03], [.38, .40, .42, .36, .24, .20, .15, .08, .07], c, n=9)
    for s in (-1, 1):
        P.quad([(s*.17, .12, -.30), (s*.20, .10, -.12), (s*.40, .02, -.08), (s*.38, .02, -.20)], UP, '#2a2a2a', both=True)
        P.quad([(s*.02, .07, .88), (s*.05, .08, .80), (s*.17, .06, 1.14), (s*.04, .06, 1.12)], UP, '#2a2a2a', both=True)
        P.blob((s*.062, .435, -.80), .020, '#08080a', seg=4, rings=3, ao=False)
    P.blob((0, .395, -.905), .02, '#0b0b0c', seg=4, rings=2, ao=False)
    done('sel', P, 330, ground=0)
@job
def nise():
    """Nise. Ryggen ligger i vannlinja når modellen står på y = 0."""
    P = Part('Porpoise'); c = lambda p: mix('#8c908c', '#22282c', smooth(-.12, .02, p.y))
    ell(P, [-.86, -.80, -.62, -.25, .15, .55, .82], [.02, .10, .17, .21, .18, .08, .03], [.02, .10, .18, .22, .19, .10, .05], [0, .01, .02, 0, 0, .01, .02], c, n=8)
    P.quad([(0, .17, -.02), (0, .40, .22), (0, .37, .27), (0, .15, .30)], (1, 0, 0), '#1d2327', both=True)
    for s in (-1, 1):
        P.quad([(0, .02, .74), (s*.28, .02, .98), (s*.22, .02, 1.02), (0, .02, .90)], UP, '#1d2327', both=True); P.quad([(s*.16, -.08, -.42), (s*.34, -.18, -.18), (s*.16, -.08, -.26)], UP, '#1d2327', both=True)
    done('nise', P, 220)
@job
def hval():
    """Vågehval, 9 m. Ryggen er ca. 0,9 over midten."""
    P = Part('Whale'); c = lambda p: mix('#9a9c94', '#1c2327', smooth(-.55, .05, p.y+.12*nz(p, .8)))
    ell(P, [-4.6, -4.2, -3.2, -1.6, .4, 2.2, 3.6, 4.2], [.06, .42, .82, 1.05, 1.0, .58, .22, .10], [.05, .30, .66, .95, .95, .62, .34, .22], [.05, .05, .02, 0, 0, .06, .12, .14], c, n=10)
    P.quad([(0, .72, 1.3), (0, 1.22, 2.0), (0, 1.15, 2.15), (0, .62, 2.3)], (1, 0, 0), '#171d20', both=True)
    for s in (-1, 1):
        P.quad([(0, .14, 3.9), (s*1.25, .16, 4.75), (s*1.05, .16, 4.95), (0, .14, 4.5)], UP, '#171d20', both=True); P.quad([(s*.75, -.45, -2.2), (s*1.7, -.8, -1.3), (s*.8, -.45, -1.6)], UP, '#8f918a', both=True)
        P.blob((s*.72, -.02, -3.3), .05, '#060607', seg=4, rings=2, ao=False)
    done('hval', P, 330, ao=.6)

# ---------------------------------------------------------------- folk på avstand, 1 m = 1 m, føttene på 0, armene utenfor |x| = 0,19
def person(name, coat, legs, hat, skin='#a97a5c', skirt=None, carry=None, beard=None):
    P = Part('Person')
    if skirt: P.lathe((0, 0, 0), [(.25, .10), (.21, .5), (.155, .96)], [sh(skirt, .6), sh(skirt, .85), skirt], n=8, cap1=False)
    for s in (-1, 1):
        if not skirt: P.tube([(s*.09, .90, 0), (s*.095, .48, -.01), (s*.095, .09, .01)], [.085, .068, .06], [legs, legs, sh(legs, .7)], n=5, cap0=False)
        P.box((s*.095, .05, -.04), (.10, .10, .25), '#1a1715')
        P.tube([(s*.20, 1.36, 0), (s*.245, 1.10, .01), (s*.235, .86, -.05)], [.058, .05, .042], [coat, sh(coat, .85), sh(coat, .9)], n=5); P.blob((s*.235, .81, -.06), .042, skin, seg=5, rings=3)
    P.loft([[V((sin(2*pi*(i+.5)/8)*a, y, -cos(2*pi*(i+.5)/8)*b)) for i in range(8)] for y, a, b in ((.80, .175, .13), (.98, .165, .12), (1.22, .19, .13), (1.38, .185, .11), (1.45, .07, .06))], [sh(coat, .7), coat, sh(coat, 1.05), sh(coat, 1.12), coat])
    P.lathe((0, 0, 0), [(.05, 1.42), (.055, 1.49)], skin, n=6, cap0=False, cap1=False); P.blob((0, 1.59, -.01), (.082, .115, .098), skin, seg=7, rings=5); P.spike((0, 1.60, -.095), (0, 1.565, -.135), .02, sh(skin, 1.1), n=3)
    if beard: P.blob((0, 1.53, -.055), (.07, .07, .06), beard, seg=6, rings=3)
    if hat == 'sydvest': P.lathe((0, 1.64, .0), [(.15, -.03), (.10, .01), (.085, .07), (0, .10)], '#8a6a2c', n=8); P.quad([(-.10, 1.63, .06), (.10, 1.63, .06), (.09, 1.52, .16), (-.09, 1.52, .16)], (0, .3, 1), '#7a5c26', both=True)
    elif hat == 'skaut': P.blob((0, 1.61, .015), (.098, .118, .108), '#7a2f2a', seg=7, rings=4, rot=RX(-14)); P.spike((0, 1.52, .08), (0, 1.40, .15), .05, '#5f2420', n=4)
    else: P.lathe((0, 1.66, .0), [(.088, -.02), (.10, .02), (.085, .05), (0, .065)], '#2b2f33', n=8); P.box((0, 1.655, -.105), (.13, .012, .07), '#1c1f22')
    if carry == 'boette':
        for s in (-1, 1): P.lathe((s*.27, .34, -.06), [(.085, 0), (.115, .22)], '#6d5a40', n=7); P.rope((s*.27, .80, -.06), (s*.27, .56, -.06), .006, '#33322f', seg=1)
        P.bar((-.33, 1.43, .02), (.33, 1.43, .02), .05, .04, '#7a6a4c')
    if carry == 'kasse': P.box((0, 1.10, -.32), (.46, .22, .32), '#77664a'); P.blob((0, 1.22, -.32), (.19, .05, .12), '#8d999b', seg=6, rings=3, wob=.2)
    done(name, P, 560, ground=0, ao=.3, lo=.5)
JOBS['folk_a'] = lambda: person('folk_a', '#3d4a4c', '#2f2b2a', 'sydvest', carry='kasse', beard='#5c4a38')
JOBS['folk_b'] = lambda: person('folk_b', '#54423a', None, 'skaut', skirt='#33383f', carry='boette')
JOBS['folk_c'] = lambda: person('folk_c', '#4b3a2c', '#26282b', 'lue')

# ---------------------------------------------------------------- andre båter, vannlinja er y = 0
def wood_hull(P, L, B, sh0, shm, sh1, dr, cols, TS=None, rake=1.0, vs=(0, .35, .55, .72, .88, 1), full=None):
    TS = TS or [0, .04, .12, .25, .42, .6, .78, .92, 1]
    H = Hull(L, [(0, .04*B), (.04, .22*B), (.12, .50*B), (.25, .80*B), (.42, .98*B), (.6, B), (.78, .94*B), (.92, .74*B), (1, .5*B)], [(0, sh0), (.12, lerp(sh0, shm, .45)), (.3, lerp(sh0, shm, .85)), (.55, shm), (.8, lerp(shm, sh1, .4)), (1, sh1)],
             [(0, -.3*dr), (.12, -.8*dr), (.4, -dr), (.85, -dr), (1, -.5*dr)], full or [(0, 0), (.2, .25), (.5, .75), (.8, .6), (1, .4)], [(0, rake), (.15, rake*.45), (.3, 0), (.8, 0), (1, -rake*.6)])
    H.strakes(P, TS, list(vs), lambda j, t, s: paint(cols[min(j, len(cols)-1)], .4), lap=.015, lip0=2)
    q = [H.pt(1, v, s) for s, v in ((-1, 0), (-1, .55), (-1, 1), (1, 1), (1, .55), (1, 0))]; P.quad(q, (0, 0, 1), cols[-2]); H.stem(P, 0, [0, .5, 1.06], .10, .08, sh(cols[1], 1.1)); H.keel(P, TS, .12, .15, sh(cols[0], .8))
    return H, TS
def deck(P, H, TS, d, c='#75684f', bul='#6d6a5c', i0=1):
    for a, b in zip(TS[i0:], TS[i0+1:]):
        P.quad([H.edge(a, d, -1, .03), H.edge(a, d, 1, .03), H.edge(b, d, 1, .03), H.edge(b, d, -1, .03)], UP, weather(c, .5))
        for s in (-1, 1):
            q = [H.edge(a, d, s, .03), H.edge(b, d, s, .03), H.pt(b, 1, s), H.pt(a, 1, s)]
            for z in q[2:]: z.x -= s*.05
            P.quad(q, (-s, .1, 0), sh(bul, rnd(.7, 1)))
def house(P, c0, sz, wall, roofc, lit=True, over=.12, front=True):
    x, y, z = c0; w, h, d = sz
    P.box((x, y+h/2, z), (w, h, d), paint(wall, .4), skip='d', wob=.01); P.box((x, y+h+.05, z), (w+over*2, .09, d+over*2), roofc, taper=.94)
    g = AMBER if lit else None; wy = y+h*.66
    for s in (-1, 1): pane(P, (x+s*(w/2+.012), wy, z), (0, 0, 1), (s, 0, 0), d*.42, h*.28, g)
    if front:
        for s in (-1, 1): pane(P, (x+s*w*.24, wy, z-d/2-.012), (1, 0, 0), (0, 0, -1), w*.32, h*.28, g)
@job
def skoyte():
    """Fiskeskøyte, 12 m, med mesanseil og lanterne."""
    P = Part('Cutter'); H, TS = wood_hull(P, 12.4, 1.9, 2.5, 1.35, 1.75, 1.1, ['#3a2620', '#1f2022', '#1f2022', '#8f8a78', '#8f8a78', '#2a4048']); deck(P, H, TS, .85)
    for s in (-1, 1): H.strip(P, TS, 1, .06, .10, .09, '#5a4a38', s, .02)
    house(P, (0, .85, 2.7), (1.75, 1.95, 2.0), '#8f8a78', '#5a2a22'); P.tube([(-.55, 2.8, 3.4), (-.55, 3.8, 3.4)], .10, '#2a2624', n=6)
    P.box((0, 1.05, -.6), (1.5, .42, 1.9), '#6e6047'); P.box((0, 1.30, -.6), (1.6, .07, 2.0), '#7c7460')
    P.tube([(0, .85, -2.2), (0, 4.6, -2.15), (.02, 7.6, -2.0)], [.11, .09, .05], ['#6b5a42', '#7d6a4c', '#8b7a5c'], n=6); P.tube([(0, 2.0, -2.1), (0, 3.6, 1.2)], .05, '#7d6a4c', n=5)
    P.tube([(0, .85, 4.3), (0, 5.3, 4.4)], [.08, .04], '#7d6a4c', n=5); P.tube([(0, 2.1, 4.4), (0, 2.25, 6.6)], .04, '#7d6a4c', n=4)
    r = [[V((.05*sin(i+j), y+(.1*i if j == 0 else 0), 4.45+w*i/3)) for i in range(4)] for j, (y, w) in enumerate(((2.2, 2.0), (3.4, 1.35), (4.9, .25)))]
    P.grid(r, lambda p: sh('#6d3d2c', rnd(.75, 1.2)), ('ref', (1, 0, 0)), both='#4a2a20')
    lantern(P, (0, 5.2, -2.45), 2.0); lantern(P, (.72, 3.05, 1.75), 1.4)
    for a, b in (((0, 7.4, -2), (0, 2.6, -6)), ((0, 7.4, -2), (0, 5.2, 4.4)), ((0, 6.8, -2), (1.75, 1.4, -.4)), ((0, 6.8, -2), (-1.75, 1.4, -.4))): P.rope(a, b, .014, '#3a342a', seg=1, ao=False)
    for x, z in ((-1.1, 1.0), (1.15, .3), (.9, 5.2)): P.torus((x, .98, z), .28, .07, '#8c7a55', axis='y', n=8, m=3)
    P.blob((-.8, 1.0, 5.1), (.6, .35, .7), '#4a5a50', seg=7, rings=3, wob=.15)
    for s, z in ((1, -1), (-1, 2)): q = H.pt((z+6.2)/12.4, .7, s); P.torus(q+V((s*.1, 0, 0)), .3, .1, '#202123', axis='x', n=8, m=4)
    done('skoyte', P, 1300, ao=.5, lo=.45, vs=2)
@job
def ruteskip():
    """D/S Magna, lokalruta. 25 m, svart skrog, hvit overbygning, høy skorstein."""
    P = Part('Steamer'); TS = [0, .03, .08, .16, .28, .42, .58, .74, .87, .95, 1]
    H, TS = wood_hull(P, 25, 2.9, 3.6, 2.2, 2.9, 1.9, ['#4a2620', '#17181a', '#17181a', '#17181a', '#1c1d20', '#8f8a78'], TS=TS, rake=1.4, full=[(0, .1), (.15, .45), (.5, .95), (.8, .85), (1, .5)]); deck(P, H, TS, 1.7, bul='#8a8474')
    house(P, (0, 1.7, 3.6), (3.6, 2.1, 9.0), '#9c9684', '#4a4640', front=False)
    for s in (-1, 1):
        for i in range(7): pane(P, (s*1.815, 3.05, -.2+i*1.15), (0, 0, 1), (s, 0, 0), .42, .52, AMBER if i % 3 else None)
        P.box((s*1.0, 4.4, 5.2), (.7, .5, 2.6), '#8f8a78', taper=.8)
        for z in (-.8, 1.0, 2.8, 4.6, 6.4, 8.0): P.tube([(s*1.75, 3.9, z), (s*1.75, 4.65, z)], .02, '#77736a', n=3)
        P.tube([(s*1.75, 4.65, -.8), (s*1.75, 4.65, 8)], .025, '#77736a', n=3)
    house(P, (0, 3.9, -.1), (2.7, 1.9, 1.9), '#6e4a30', '#4a4640'); P.tube([(0, 3.8, 2.3), (0, 6.2, 2.5), (0, 8.6, 2.7)], [.52, .50, .50], ['#17181a', '#8c3324', '#17181a'], n=9)
    P.lathe((0, 6.3, 2.5), [(.53, 0), (.53, .7)], '#a89f8a', n=9)
    for z, h in ((-5.6, 9.2), (9.6, 7.6)): P.tube([(0, 1.7, z), (0, h, z+.35)], [.13, .05], ['#6b5a42', '#8b7a5c'], n=6); P.rope((0, h-.3, z+.3), (0, 3.5, -12) if z < 0 else (0, 3.0, 12), .02, '#3a342a', seg=1, ao=False)
    P.rope((0, 8.9, -5.3), (0, 7.4, 9.9), .02, '#3a342a', seg=2, sag=.3, ao=False); P.tube([(0, 2.6, -5.5), (0, 5.6, -2.6)], .08, '#7d6a4c', n=5)
    P.box((0, 1.95, -5.0), (2.0, .5, 2.6), '#6e6047'); P.box((0, 2.24, -5), (2.1, .08, 2.7), '#55524a')
    lantern(P, (0, 7.6, -5.65), 3.2); lantern(P, (1.5, 5.4, -.9), 2.0, glow='#7fd08a'); lantern(P, (-1.5, 5.4, -.9), 2.0, glow='#e0503a')
    for s in (-1, 1): text(P, 'MAGNA', H.pt(.20, .80, s, .16), (0, 0, -s), .42, '#b8b09a', (s, 0, -.25), w=.18)
    for x, z in ((-1.2, -7.6), (1.0, -8.2), (.9, -7.2)): P.box((x, 1.95, z), (.6, .5, .6), weather('#8f8064', .4))
    done('ruteskip', P, 2100, ao=.7, lo=.45, vs=1.2)
@job
def jekt():
    """Jekt med råseil. Går bare når det er dag og ikke storm."""
    P = Part('Sloop'); H, TS = wood_hull(P, 13.5, 2.2, 3.0, 1.3, 2.4, 1.0, ['#2f2620', '#3a2c22', '#4a3828', '#5a4530', '#5a4530', '#2f3a34'], rake=1.2); deck(P, H, TS, .8)
    P.tube([(0, .8, -.4), (0, 6, -.35), (0, 10.4, -.2)], [.16, .13, .06], ['#6b5a42', '#7d6a4c', '#8b7a5c'], n=6); P.tube([(-3.0, 8.8, -.55), (0, 9.0, -.5), (3.0, 8.8, -.55)], [.05, .09, .05], '#7d6a4c', n=5)
    r = [[V((x*w, y+.12*abs(x)**2, -.65-.75*sin(pi*(9-y)/7.8)*(1-abs(x)**2*.6))) for x in (-1, -.5, 0, .5, 1)] for y, w in ((8.75, 2.9), (6.6, 3.0), (4.4, 3.0), (2.3, 2.7))]
    P.grid(r, lambda p: mix(sh('#a08a68', rnd(.8, 1.12)), '#5f4a38', .6*smooth(3.6, 2.0, p.y)), ('ref', (0, 0, -1)), both='#7a6a50')
    house(P, (0, .8, 4.6), (2.1, 1.25, 2.2), '#6b5a42', '#3f3a34')
    P.box((0, 1.05, 1.4), (1.9, .5, 2.4), '#6e6047'); lantern(P, (0, 2.6, 6.4), 1.8); P.tube([(0, 1.6, 6.3), (0, 3.0, 6.4)], .04, '#6b5a42', n=4)
    for s in (-1, 1): P.rope((0, 9.6, -.3), (s*2.05, 1.35, 1.6), .018, '#3a342a', seg=1, ao=False); P.rope((s*2.7, 2.35, -.7), (s*1.9, 1.5, 3), .014, '#3a342a', seg=1, ao=False)
    P.rope((0, 10.1, -.2), (0, 3.1, -6.6), .018, '#3a342a', seg=1, ao=False)
    done('jekt', P, 1000, ao=.5, lo=.45, vs=1.6)
@job
def sjark():
    """Åpen motorbåt, 7 m. Brukes både i trafikken og fortøyd i havnene."""
    P = Part('Smack'); H, TS = wood_hull(P, 7.2, 1.25, 1.45, .75, .95, .55, ['#33302a', '#1f2022', '#5a6a62', '#5a6a62', '#8f8a78', '#3a4a44'], rake=.7); deck(P, H, TS, .38)
    for s in (-1, 1): H.strip(P, TS, 1, .04, .07, .06, '#5a4a38', s, .01)
    house(P, (0, .38, -.9), (1.35, 1.45, 1.2), '#77705c', '#3a4a44'); P.box((0, .62, 1.0), (.7, .5, .8), '#4a4a44'); P.tube([(.2, .8, 1.0), (.2, 1.9, 1.0)], .05, '#2a2624', n=5)
    P.tube([(0, 1.8, -1.3), (0, 3.4, -1.25)], .035, '#7d6a4c', n=4); lantern(P, (0, 3.3, -1.45), 1.4)
    P.blob((-.4, .5, 2.4), (.45, .25, .5), '#5a5a4a', seg=6, rings=3, wob=.15); P.torus((.5, .46, 2.3), .2, .05, '#8c7a55', axis='y', n=7, m=3)
    done('sjark', P, 640, ao=.4, lo=.45, vs=2.4)

# ---------------------------------------------------------------- pynt ute
@job
def sjomerke():
    """Stake med kost, varder leia inn til havnene."""
    P = Part('Stake'); P.tube([(0, -4, 0), (.05, 1.6, 0), (.12, 3.3, .04)], [.09, .075, .055], ['#26302a', '#5a4a38', '#8c3c2a'], n=5)
    for i in range(7): a = i*.9; P.spike((.12, 3.2, .04), (.12+cos(a)*.34, 3.85, .04+sin(a)*.34), .035, sh('#4a3a2a', rnd(.8, 1.2)))
    P.lathe((.06, 2.05, .02), [(.085, 0), (.08, .35)], '#b5ab98', n=5); done('sjomerke', P, 110)
@job
def varde():
    P = Part('Cairn'); y = 0
    for i in range(7):
        r = .62*(1-i/8.5); h = .26
        for k in range(3 if i < 4 else 1): a = k*2.1+i; o = r*.42 if i < 4 else 0; P.blob((cos(a)*o, y+h*.4, sin(a)*o), (r*.62 if i < 4 else r, h*.72, r*.55 if i < 4 else r*.9), sh('#4d4a4a', rnd(.7, 1.25)), seg=5, rings=3, wob=.12)
        y += h
    done('varde', P, 420, ground=0, ao=.5)
@job
def klessnor():
    """To stolper og klær i vinden. Tegnes med planteshaderen, så tøyet rører seg."""
    P = Part('Line')
    for s in (-1, 1): P.tube([(s*2.4, -.2, 0), (s*2.4, 2.05, 0)], .05, '#5a4a38', n=4); P.bar((s*2.4, 1.95, -.3), (s*2.4, 1.95, .3), .05, .05, '#5a4a38')
    P.rope((-2.4, 1.98, 0), (2.4, 1.98, 0), .010, '#8a7a5a', seg=4, sag=.10)
    x = -2.0
    for w, h, c in ((.7, .95, '#b5ab98'), (.45, .75, '#5f2f2a'), (.5, .8, '#8a8a80'), (.32, .55, '#b5ab98'), (.65, 1.0, '#39464c'), (.4, .5, '#8f7a4c')):
        y = 1.90-.02*(2.4-abs(x)); P.grid([[V((x+w*i/2, y-h*j/2+rnd(-.02, .02), rnd(-.03, .03))) for i in range(3)] for j in range(3)], lambda p: sh(c, rnd(.8, 1.1)), ('ref', (0, 0, 1)), both=sh(c, .8)); x += w+.08
    done('klessnor', P, 260)
@job
def vedstabel():
    P = Part('Wood'); 
    for i in range(3):
        for k in range(9-i%2): P.lathe((-1.1+.27*k+.13*(i % 2), .14+.23*i, -.25), [(.125*rnd(.8, 1.05), 0), (.125, .5)], ['#8f7a58', '#4a3a2c'], n=5, axis='z', ph=rnd(0, 1))
    for s in (-1, 1): P.tube([(s*1.28, 0, 0), (s*1.30, 1.0, 0)], .045, '#4a3f33', n=4)
    P.bar((-1.35, .86, 0), (1.35, .92, 0), .75, .04, '#5a5048'); done('vedstabel', P, 420, ground=0, ao=.3, lo=.4)
@job
def utedo():
    P = Part('Privy'); P.box((0, 1.0, 0), (1.05, 2.0, 1.1), lambda p: sh('#5a2a20', rnd(.7, 1.1)), wob=.03); P.box((0, 2.12, .02), (1.4, .10, 1.5), '#3f3a34', rot=RX(-9))
    door(P, (0, .08, -.56), (1, 0, 0), (0, 0, -1), .62, 1.62, '#6b4a34', trim='#8a8274', nb=3); P.blob((0, 1.45, -.66), .05, '#0c0b0b', seg=5, rings=2); done('utedo', P, 220, ground=0, ao=.4)
@job
def steingard():
    """4 m steingjerde langs x."""
    P = Part('Wall')
    for i in range(15): x = -1.95+.28*i; y = .2; P.blob((x, y, rnd(-.05, .05)), (rnd(.17, .25), rnd(.2, .28), rnd(.22, .3)), sh('#4d4a4a', rnd(.65, 1.25)), seg=5, rings=3, wob=.12)
    for i in range(12): P.blob((-1.8+.32*i, .52, rnd(-.05, .05)), (rnd(.16, .23), rnd(.13, .2), rnd(.16, .22)), sh('#565250', rnd(.65, 1.25)), seg=5, rings=3, wob=.12)
    done('steingard', P, 640, ground=0, ao=.4)
@job
def garnkasser():
    """Balje, årer og garnhaug inntil en vegg."""
    P = Part('Tub'); P.lathe((0, 0, 0), [(.38, 0), (.46, .42)], ['#4a3f33', '#6b5a42'], n=9, cap1=False); P.blob((0, .38, 0), (.40, .14, .40), '#55604f', seg=8, rings=3, wob=.1)
    for i in range(3): z = -.10+.13*i; P.tube([(-1.25+.1*i, .44, z), (.55+.1*i, .50, z*.6)], .022, '#8a7a5a', n=4); P.bar((.55+.1*i, .50, z*.6), (1.15+.1*i, .52, z*.4), .12, .025, '#8a7a5a')
    P.box((-.8, .2, .1), (.7, .4, .5), weather('#7a6a50', .4), wob=.02); done('garnkasser', P, 300, ground=0, ao=.3)
@job
def honsehus():
    P = Part('Coop'); 
    for x in (-.5, .5):
        for z in (-.35, .35): P.box((x, .2, z), (.08, .4, .08), '#3f352b')
    P.box((0, .75, 0), (1.3, .75, .95), '#5a4a38', wob=.02); P.quad([(-.75, 1.12, -.6), (.75, 1.12, -.6), (.75, 1.42, .55), (-.75, 1.42, .55)], UP, '#4a4640', both=True)
    P.quad([(-.16, .45, -.487), (.16, .45, -.487), (.16, .85, -.487), (-.16, .85, -.487)], (0, 0, -1), '#0d0b0a'); P.bar((0, .42, -.5), (0, .02, -1.25), .28, .03, '#6b5a42'); done('honsehus', P, 140, ground=0, ao=.3)

# ---------------------------------------------------------------- hender og stang i førsteperson
def grip(P, s, r=.028, skin='#8f6f5e'):
    """Knyttet hånd rundt en stang langs x gjennom (0,0,0). Underarmen kommer fra +z og nedenfra. s = -1 venstre, 1 høyre."""
    for i in range(4):
        x = (-.030+.021*i)*1.0; q = 1-.10*abs(i-1.2)
        P.tube([(x, -.018, .042), (x, .024, .030), (x, .036*q, -.004), (x, .018, -.036*q), (x, -.014, -.036), (x, -.030, -.012)], [.0125, .0125, .0115, .0105, .010, .008], [sh(skin, .9), skin, sh(skin, 1.08), skin, sh(skin, .85), sh(skin, .7)], n=5)
    P.tube([(-s*.045, -.030, .040), (-s*.060, -.004, .018), (-s*.052, .020, -.012), (-s*.036, .026, -.030)], [.017, .015, .0125, .009], [skin, skin, sh(skin, 1.06), sh(skin, 1.1)], n=5)
    P.box((.001, -.028, .056), (.088, .034, .060), sh(skin, .92), rot=RX(38), taper=.88)
    el = V((s*.05, -.30, .34)); a = V((0, -.045, .080))
    P.tube([a, a.lerp(el, .12)], [.030, .032], sh(skin, .95), n=7, cap0=False)
    P.tube([a.lerp(el, .10), a.lerp(el, .16), a.lerp(el, .5), el], [.046, .050, .056, .070], ['#2b3437', '#46535a', '#3d4a50', '#333f45'], n=8, up=(1, 0, 0)); P.torus(a.lerp(el, .13), .047, .009, '#6d5a3f', axis='z', n=8, m=3)
@job
def hender():
    A = Part('HandL'); grip(A, -1); B = Part('HandR', parent='HandL'); grip(B, 1); build('hender', [A, B], ao=.03, lo=.55, var=.08, vs=20, budget=760)
@job
def haandstang():
    """Fiskestang langs -z, grepet i origo. shaders/stang.gdshader bøyer den."""
    P = Part('Pole'); zs = [.32, .1, -.25, -.7, -1.2, -1.7, -2.15, -2.5]; P.tube([(0, 0, z) for z in zs], [.017, .016, .014, .012, .010, .008, .006, .004], ['#4a3423', '#4a3423', '#8a6a3c', '#a5834a', '#a5834a', '#b08a4c', '#b08a4c', '#c8a868'], n=5)
    P.tube([(0, 0, .34), (0, 0, .02)], .022, '#6b4a30', n=7); P.tube([(0, 0, -.16), (0, 0, -.36)], .021, '#6b4a30', n=7)
    P.lathe((-.028, -.065, -.10), [(.052, 0), (.022, .010), (.022, .046), (.052, .056)], ['#8a6a34', '#a88a48', '#a88a48', '#8a6a34'], n=10, axis='x'); P.box((0, -.025, -.10), (.012, .05, .05), '#3a3634')
    for z in (-.7, -1.2, -1.7, -2.15, -2.5): P.torus((0, -.022, z), .013, .003, '#3a3a3a', axis='z', n=6, m=3)
    C_ = Part('Crank', (.03, -.065, -.10), 'Pole'); C_.bar((.034, -.065, -.10), (.034, -.020, -.10), .010, .008, '#3a3634'); C_.tube([(.034, -.022, -.10), (.075, -.022, -.10)], .010, '#6b4a30', n=6)
    build('haandstang', [P, C_], ao=.05, lo=.6, var=.06, vs=12, budget=420)

# ---------------------------------------------------------------- båtens oppgraderinger, i båtens egne mål. Navnet er <plass>_<trinn>
SICKL = '#9fce9a'
@job
def baatdeler():
    H = terna_hull(); L = []; TS = [0, .035, .09, .17, .27, .38, .5, .62, .74, .87, 1]
    def part(n): p = Part(n, parent=None if not L else L[0].name); L.append(p); return p
    def rivets(P, t, s, vs):
        for v in vs: P.blob(H.pt(t, v, s, .06), .016, '#4a3a30', seg=4, rings=2, ao=False)
    root = part('Deler'); root.box((0, 0, 0), (.001, .001, .001), '#000000')
    # maskin: kasse ved akterveggen på styrbord side
    P = part('engine_1'); P.box((.62, .98, 2.66), (.55, .56, .62), '#33403c', wob=.01); P.box((.62, 1.28, 2.66), (.6, .05, .67), '#4a4640'); P.lathe((.90, .98, 2.66), [(.20, 0), (.20, .05), (.05, .07)], '#7d3b22', n=10, axis='x'); P.tube([(.45, 1.28, 2.6), (.45, 1.75, 2.6), (.45, 1.85, 2.68)], .04, '#2a2624', n=5)
    P = part('engine_2'); P.box((.62, 1.0, 2.70), (.6, .6, .8), '#33403c', wob=.01)
    for z in (2.5, 2.88): P.lathe((.62, 1.3, z), [(.15, 0), (.15, .20), (.10, .25)], ['#4a4640', '#5a5650', '#7d3b22'], n=8); P.tube([(.45, 1.35, z), (.38, 1.7, z), (.38, 3.3, 2.45+.12*(z > 2.6))], .035, '#5a2f20', n=5)
    P.lathe((.93, 1.0, 2.7), [(.24, 0), (.24, .06), (.05, .09)], '#7d3b22', n=10, axis='x')
    P = part('engine_3'); P.box((.62, 1.0, 2.70), (.62, .62, .86), '#26282a', wob=.01); P.box((.62, 1.36, 2.70), (.5, .12, .7), '#8a7440')
    P.lathe((.70, 3.0, 2.0), [(.20, 0), (.18, .10), (.18, .62), (.18, .82), (.19, 1.12), (.21, 1.15)], ['#26201e', '#26201e', '#8c3324', '#8c3324', '#1d1a19', '#1d1a19'], n=9); P.lathe((.70, 4.12, 2.0), [(.17, 0), (0, .02)], '#080707', n=9, ao=False)
    P = part('engine_4'); P.box((.62, 1.02, 2.70), (.64, .66, .88), '#a7a899', taper=.94); P.box((.62, 1.37, 2.70), (.40, .05, .6), '#8a7440')
    P.quad([(.945, 1.10, 2.42), (.945, 1.10, 2.98), (.945, 1.16, 2.98), (.945, 1.16, 2.42)], (1, 0, 0), SICKL, mat=1); P.lathe((.70, 3.0, 2.0), [(.19, 0), (.16, .10), (.16, .9), (.19, .95)], '#a7a899', n=10); P.lathe((.70, 3.95, 2.0), [(.14, 0), (0, .01)], SICKL, n=8, mat=1)
    # skrog
    def belt(P, ts, v, h, off, c, both=(-1, 1)):
        for s in both:
            for a, b in zip(ts, ts[1:]):
                q = [H.pt(a, v, s, off), H.pt(b, v, s, off), H.pt(b, v+h, s, off), H.pt(a, v+h, s, off)]; P.quad(q, H.nrm((a+b)/2, v, s), c() if callable(c) else c); P.quad([q[3], q[2], H.pt(b, v+h, s), H.pt(a, v+h, s)], UP, '#2a2220', ao=False); P.quad([q[0], q[1], H.pt(b, v, s), H.pt(a, v, s)], -UP, '#1a1614', ao=False)
    fresh = lambda: sh('#a58a5c', rnd(.8, 1.15))
    P = part('hull_1')
    for v in (.50, .60, .70, .80): belt(P, [.02, .06, .11, .17], v, .085, .035, fresh)
    for s in (-1, 1): rivets(P, .10, s, (.54, .64, .74, .84))
    P = part('hull_2')
    for v in (.50, .60): belt(P, [.02, .09, .2, .34, .5, .66, .82, .98], v, .09, .045, lambda: sh('#7a6444', rnd(.75, 1.15)))
    for s in (-1, 1):
        for t in (.14, .27, .42, .58, .74, .9): rivets(P, t, s, (.545, .645))
    P = part('hull_3')
    for v, c in ((.40, '#4a3a32'), (.55, '#5a4336'), (.70, '#50392c')): belt(P, [.01, .05, .11, .19, .29, .40], v, .145, .05, lambda: mix(sh(c, rnd(.8, 1.1)), '#7d3b22', rnd(0, .5)))
    belt(P, [.40, .55, .7, .85, .98], .50, .12, .045, lambda: sh('#4a3a32', rnd(.8, 1.1)))
    for s in (-1, 1):
        for t in (.05, .11, .19, .29, .39): rivets(P, t, s, (.45, .60, .75, .82))
    H.stem(P, 0, [.2, .5, .8, 1.08], .22, .13, '#4a3a32')
    P = part('hull_4'); bone = lambda k=1: sh('#b0a486', rnd(.8, 1.1)*k)
    for s in (-1, 1):
        for t in (.20, .30, .40, .50, .60, .70, .80, .90): P.tube([H.pt(t, v, s, .05) for v in (.42, .6, .8, .98)]+[H.pt(t, 1, s, .0)+V((-s*.02, .16, 0))], [.03, .05, .055, .045, .02], [bone(.6), bone(.8), bone(), bone(), bone(1.1)], n=5, up=(0, 0, 1))
        P.tube([H.pt(.16, .72, s, .04), H.pt(.08, .86, s, .05), H.pt(.02, 1, s, .06)+V((0, .02, 0)), V((s*.10, 2.02, -4.75)), V((s*.05, 2.30, -4.85))], [.05, .08, .08, .06, .015], [bone(.8), bone(), bone(), bone(1.1), bone(1.1)], n=6)
    # snøre: ved stanga på styrbord rekke
    P = part('rod_1'); P.box((1.30, 1.20, -.95), (.10, .06, .5), '#6b5a42'); 
    for z in (-1.12, -.95, -.78): P.lathe((1.30, 1.23, z), [(.045, 0), (.045, .07), (.02, .08)], ['#a88a48', '#c2b58a', '#a88a48'], n=7)
    P = part('rod_2'); P.lathe((.98, .70, -1.05), [(.25, 0), (.30, .34)], ['#4a3f33', '#6b5a42'], n=9, cap1=False); P.blob((.98, 1.0, -1.05), (.26, .08, .26), '#a08c62', seg=8, rings=3, wob=.12); P.tube([(1.30, 1.15, -1.25), (1.85, 2.5, -1.95), (2.1, 3.0, -2.3)], [.022, .012, .005], ['#4a3423', '#a5834a', '#c8a868'], n=5)
    for i in range(7): a = i*.9; P.spike((.98+cos(a)*.29, 1.04, -1.05+sin(a)*.29), (.98+cos(a)*.34, .95, -1.05+sin(a)*.34), .010, '#8f9a94')
    def winch(P, c, wire, g=None):
        for z in (-1.32, -.86): P.box((1.10, 1.0, z), (.34, .60, .06), c, taper=.7)
        P.lathe((1.10, 1.12, -1.29), [(.22, 0), (.22, .03), (.13, .04), (.13, .36), (.22, .37), (.22, .40)], [c, c, wire, wire, c, c], n=10, axis='z'); P.torus((1.10, 1.12, -.78), .13, .016, '#a88a48', axis='z', n=8, m=3)
        P.bar((1.10, 1.30, -1.10), (1.62, 1.75, -1.10), .07, .06, c); P.torus((1.62, 1.68, -1.10), .07, .02, '#3a3634', axis='z', n=8, m=3); P.rope((1.10, 1.25, -1.10), (1.62, 1.75, -1.10), .007, wire, seg=1); P.rope((1.69, 1.68, -1.10), (1.72, -.5, -1.10), .006, wire, seg=1, ao=False)
    P = part('rod_3'); winch(P, '#3f4a4a', '#8f9a94')
    P = part('rod_4'); winch(P, '#b0a486', '#1a1a1c')
    for z in (-1.33, -.85): P.lathe((1.10, 1.12, z), [(.05, -.01), (.05, .01)], SICKL, n=6, axis='z', mat=1)
    # lys
    P = part('light_1'); P.box((-.55, 3.10, .30), (.2, .06, .2), '#3a3634'); P.lathe((-.55, 3.26, .36), [(.11, 0), (.15, -.16), (.15, -.18)], '#8a7440', n=9, axis='z', cap1=False); P.lathe((-.55, 3.26, .19), [(.13, 0), (.10, -.03)], '#ffdc9a', n=9, axis='z', mat=1, jit=0)
    P = part('light_2')
    for s in (-1, 1): P.tube([(s*.30, 1.08, -3.0), (s*.30, 1.42, -3.0)], .03, '#3a3634', n=5); P.lathe((s*.30, 1.52, -2.9), [(.10, 0), (.15, -.18), (.16, -.20)], '#4a4640', n=9, axis='z', cap1=False); P.lathe((s*.30, 1.52, -3.09), [(.14, 0), (.10, -.03)], '#ffdc9a', n=9, axis='z', mat=1, jit=0)
    P = part('light_3'); P.lathe((-.62, 3.05, .55), [(.20, 0), (.18, .08), (.18, .13)], '#8a7440', n=10)
    for i, r in enumerate((.12, .16, .18, .16, .12)): P.lathe((-.62, 3.18+.075*i, .55), [(r*.85, 0), (r, .035), (r*.85, .07)], ['#d8b06a', '#ffe2a8', '#d8b06a'], n=10, mat=1, jit=0)
    P.lathe((-.62, 3.56, .55), [(.19, 0), (.15, .07), (.03, .17), (0, .22)], '#8a7440', n=10)
    for a in range(5): q = a*1.257; P.tube([(-.62+sin(q)*.19, 3.16, .55+cos(q)*.19), (-.62+sin(q)*.19, 3.57, .55+cos(q)*.19)], .009, '#6d5a30', n=3)
    P = part('light_4'); P.bar((-.55, 4.27, 1.10), (-.62, 4.24, .55), .03, .03, '#26302a'); lantern(P, (-.62, 3.92, .55), 2.3, glow='#c4f0a8', frame='#26302a')
    for i in range(7): a = i*.9; P.tube([(-.62+cos(a)*.10, 4.22, .55+sin(a)*.10), (-.62+cos(a)*.24, 3.9, .55+sin(a)*.24), (-.62+cos(a)*.20+rnd(-.05, .05), 3.35+rnd(-.15, .2), .55+sin(a)*.20)], [.025, .03, .006], ['#26352a', '#33462f', '#26352a'], n=3)
    # last, rundt og over luka på fordekket
    crate = lambda P, x, z, y=.72, r=0, c='#8f8064', s=1: (P.box((x, y+.15*s, z), (.5*s, .30*s, .40*s), weather(c, .4), rot=RY(r), wob=.008), P.blob((x, y+.30*s, z), (.19*s, .05, .14*s), '#8d999b', seg=6, rings=3, wob=.2))
    P = part('hold_1'); crate(P, -.88, -1.95, r=4); crate(P, .90, -1.90, r=-5); crate(P, -.88, -1.50, r=-3)
    P = part('hold_2'); P.box((0, 1.10, -1.75), (1.30, .22, 1.22), '#6e6047', skip='d')
    for i in range(5): P.box((-.52+.26*i, 1.235, -1.75), (.25, .05, 1.26), weather('#7a8574', .6), wob=.006)
    crate(P, -.92, -1.95, r=4); crate(P, .94, -1.90, r=-5)
    P = part('hold_3'); P.box((0, 1.14, -1.75), (1.36, .30, 1.28), '#6a7274', skip='d', taper=.97); P.box((0, 1.31, -1.75), (1.40, .06, 1.32), '#8a9294'); P.bar((-.3, 1.37, -1.3), (.3, 1.37, -1.3), .04, .04, '#3a3634')
    for z in (-2.2, -1.75): P.box((-.68, 1.22, z), (.10, .10, .16), '#3a3634')
    for i in range(6): P.box((rnd(-.95, -.8)*(1 if i % 2 else -1), .80, -2.0+.16*i), (.16, .14, .16), '#a9b8ba', rot=RY(rnd(0, 90)), wob=.02)
    P = part('hold_4'); P.box((0, 1.12, -1.75), (1.36, .26, 1.28), '#26231f', skip='du')
    for x, z, w, d in ((-.60, -1.75, .16, 1.28), (.60, -1.75, .16, 1.28), (0, -2.31, 1.36, .16), (0, -1.19, 1.36, .16)): P.box((x, 1.27, z), (w, .06, d), '#3a3029')
    P.quad([(-.52, 1.12, -2.23), (.52, 1.12, -2.23), (.52, 1.12, -1.27), (-.52, 1.12, -1.27)], UP, '#020203', ao=False)
    for s in (-1, 1): P.bar((s*.17, 1.12, -1.36), (s*.17, 1.62, -1.25), .05, .05, '#5a4a38')
    P.bar((-.17, 1.42, -1.29), (.17, 1.42, -1.29), .04, .04, '#5a4a38'); P.box((.98, 1.0, -1.75), (.06, .6, 1.1), '#3a3029', rot=RZ(-14))
    # lodd, på babord side ved rekka
    P = part('sonar_1'); P.torus((-1.22, 1.32, -1.30), .13, .03, '#a39269', axis='x', n=8, m=3); P.rope((-1.26, 1.24, -1.30), (-1.34, .75, -1.30), .010, '#a39269', seg=1); P.lathe((-1.34, .50, -1.30), [(.05, 0), (.035, .24)], '#5a5f62', n=6)
    P = part('sonar_2'); P.box((-1.02, .98, -1.30), (.26, .50, .30), '#4a4640', taper=.8); P.lathe((-1.20, 1.28, -1.30), [(.17, 0), (.17, .03), (.09, .04), (.09, .24), (.17, .25), (.17, .28)], ['#8a7440', '#8a7440', '#c2b58a', '#c2b58a', '#8a7440', '#8a7440'], n=10, axis='x'); P.rope((-1.12, 1.24, -1.42), (-1.52, 1.30, -1.55), .006, '#c2b58a', seg=1); P.rope((-1.52, 1.30, -1.55), (-1.52, -.4, -1.55), .006, '#c2b58a', seg=1)
    P.lathe((-1.02, 1.48, -1.30), [(.08, 0), (.08, .03)], ['#8a7440', '#d9d4c2'], n=9)
    P = part('sonar_3'); P.box((-.72, 1.78, .52), (.30, .26, .20), '#5d452d', wob=.004); P.lathe((-.72, 1.79, .625), [(.095, 0), (.10, .015)], '#a88a48', n=12, axis='z'); P.lathe((-.72, 1.79, .643), [(.08, 0), (.075, .003)], '#7fae78', n=12, axis='z', mat=1, jit=0)
    P.box((-1.10, .86, -1.30), (.3, .3, .5), '#33403c'); P.tube([(-1.25, .9, -1.3), (-1.50, .8, -1.3), (-1.50, -.6, -1.3)], .04, '#3a3634', n=5)
    P = part('sonar_4'); P.tube([(-1.02, .72, -1.30), (-1.04, 1.35, -1.30), (-1.30, 1.72, -1.30), (-1.72, 1.62, -1.32), (-1.95, 1.20, -1.36)], [.05, .06, .10, .22, .42], ['#8a7440', '#a88a48', '#a88a48', '#8a7440', '#6d5a30'], n=10, up=(0, 0, 1), cap1=False)
    P.tube([(-1.72, 1.62, -1.32), (-1.95, 1.20, -1.36)], [.10, .39], ['#050505', '#1a1512'], n=10, up=(0, 0, 1), cap0=False); P.torus((-1.04, 1.25, -1.30), .10, .02, '#8a7440', axis='y', n=8, m=3)
    # skade, vises når skroget er dårlig
    P = part('skade')
    for t, v, s in ((.22, .62, 1), (.55, .56, 1), (.40, .66, -1), (.80, .58, -1)):
        q = [H.pt(t-.045, v, s, .05), H.pt(t+.045, v+.02, s, .05), H.pt(t+.040, v+.16, s, .05), H.pt(t-.05, v+.13, s, .05)]; n = H.nrm(t, v, s); P.quad(q, n, '#0a0908', ao=False)
        for k in (.03, .10): a, b = H.pt(t-.075, v+k-.03, s, .075), H.pt(t+.075, v+k+.03, s, .075); P.bar(a, b, .03, .11, weather('#9a8256', .4), up=H.pt(t, v+.2, s)-H.pt(t, v, s))
    # fangst i kassene på akterdekket
    for lvl, spots in (('fangst_1', [(-.70, 1.10, 3.57)]), ('fangst_2', [(-.70, 1.10, 3.57), (-.78, .74, 2.95)]), ('fangst_3', [(-.70, 1.10, 3.57), (-.78, .74, 2.95), (.10, .74, 3.95)])):
        P = part(lvl)
        for x, y, z in spots:
            if y < 1: P.box((x, y+.10, z), (.42, .24, .52), weather('#8f8064', .5)); y += .22
            for i in range(6): a = rnd(-.5, .5); c = random.choice(['#8d999b', '#6d7a80', '#97a3a5', '#8f7a5c']); q = V((x+rnd(-.11, .11), y+rnd(0, .07), z+rnd(-.1, .1))); d = V((sin(a), rnd(-.1, .15), cos(a)))*.2; P.tube([q-d, q-d*.4, q+d*.5, q+d*.85, q+d*1.15], [.01, .04, .032, .010, .034], [c, sh(c, 1.1), c, sh(c, .8), sh(c, .7)], n=5)
    # inne i styrhuset, bare i førsteperson
    P = part('inne'); TR = '#3f6b50'; IN = '#8a6f4c'

    P.lathe((.62, 1.645, .44), [(.11, 0), (.075, .03), (.045, .06), (.045, .28)], ['#8a7440', '#a88a48', '#a88a48', '#a88a48'], n=10); P.lathe((.62, 1.97, .40), [(.115, 0), (.115, .09)], '#a88a48', n=14, axis='z'); P.lathe((.62, 1.97, .492), [(.10, 0), (.098, .004)], '#cbbf9d', n=14, axis='z', ao=False)      # maskintelegraf
    for i in range(5): a = math.radians(-70+35*i); P.box((.62+sin(a)*.082, 1.97+cos(a)*.082, .498), (.012, .026, .004), '#7a2a20' if i in (0, 4) else '#23211f', rot=RZ(-math.degrees(a)), ao=False)
    P.box((0, 2.86, .42), (1.7, .05, .16), IN); P.box((0, 2.755, .42), (.80, .17, .05), IN)
    for x, r in ((-.29, .062), (.0, .078), (.29, .062)): P.lathe((x, 2.64, .43), [(r+.012, 0), (r+.012, .04)], '#a88a48', n=12, axis='z'); P.lathe((x, 2.64, .471), [(r, 0), (r-.002, .003)], '#cbbf9d', n=12, axis='z', ao=False)     # fart, klokke, diesel
    for x in (-.29, .29):
        for i in range(7): a = math.radians(-90+30*i); P.box((x+sin(a)*.051, 2.64+cos(a)*.051, .476), (.005, .013, .003), '#23211f', rot=RZ(-math.degrees(a)), ao=False)
    for i in range(12): a = math.radians(30*i); P.box((sin(a)*.064, 2.64+cos(a)*.064, .476), (.005, .013 if i % 3 else .021, .003), '#23211f', rot=RZ(-math.degrees(a)), ao=False)
    P.box((.29, 2.607, .478), (.024, .015, .003), '#8c3324', ao=False)
    P.box((.895, 2.12, .95), (.02, .34, .26), '#5d452d'); P.quad([(.882, 1.98, .85), (.882, 1.98, 1.05), (.882, 2.26, 1.05), (.882, 2.26, .85)], (-1, 0, 0), ['#6d6456', '#7a705f', '#a39a84', '#8f866f'], ao=False); P.blob((.880, 2.15, .95), (.004, .045, .035), '#4a3f36', seg=6, rings=3, ao=False); P.blob((.880, 2.05, .95), (.004, .07, .06), '#2f2a28', seg=6, rings=3, ao=False)   # bildet av Signe
    P.tube([(.86, 2.62, 1.55), (.80, 2.60, 1.55)], .012, '#8a7440', n=4); P.loft([[V((.80+a*cos(2*pi*i/8), y, 1.55+b*sin(2*pi*i/8))) for i in range(8)] for y, a, b in ((2.58, .03, .05), (2.45, .07, .17), (2.0, .08, .19), (1.62, .10, .23))], ['#8a6a2c', '#7d6028', '#6b5222', '#544018']); P.lathe((.78, 2.60, 1.80), [(.15, -.05), (.09, .0), (.07, .07), (0, .09)], '#8a6a2c', n=8)      # oljehyre og sydvest
    P.box((-.80, 1.10, 1.95), (.26, .72, .30), '#2a2624'); P.box((-.80, 1.48, 1.95), (.30, .04, .34), '#3a3634'); P.quad([(-.665, .95, 1.87), (-.665, .95, 2.03), (-.665, 1.10, 2.03), (-.665, 1.10, 1.87)], (1, 0, 0), '#d8702c', mat=1); P.tube([(-.80, 1.5, 1.95), (-.80, 2.4, 1.95), (-.64, 2.9, 1.95)], .045, '#2a2624', n=6)
    P.lathe((-.78, 1.50, 1.88), [(.07, 0), (.08, .05), (.055, .13), (.02, .15)], '#3f5a6a', n=8); P.tube([(-.72, 1.56, 1.84), (-.66, 1.62, 1.80)], .012, '#3f5a6a', n=4)        # ovn og kjel
    for i, z in enumerate((.95, 1.08, 1.21)): P.tube([(-.90, 2.62-.03*i, z), (-.90, 2.60, z+.42)], .03, sh('#c2b58a', rnd(.8, 1)), n=6)          # sjøkart i hylla
    P.box((-.90, 2.55, 1.28), (.05, .03, .75), IN); P.lathe((-.62, 1.65, .62), [(.035, 0), (.038, .07)], '#b5ab98', n=8, cap1=False); P.torus((-.575, 1.685, .62), .018, .005, '#b5ab98', axis='z', n=6, m=3); P.lathe((-.62, 1.70, .62), [(.033, 0), (0, .001)], '#1a100a', n=8, ao=False)
    P.rope((.10, 2.84, .60), (.10, 2.52, .60), .006, '#a39269', seg=1); P.box((.10, 2.48, .60), (.035, .06, .035), '#7a3a2e')       # snora til hornet
    n = part('viser'); n.dm = 0; n.quad([(-.006, -.012, 0), (.006, -.012, 0), (.003, .075, 0), (-.003, .075, 0)], (0, 0, 1), '#17120f', ao=False)
    n = part('spak'); n.box((0, .055, .012), (.018, .16, .012), '#8a7440'); n.blob((0, .15, .02), .022, '#7a2a20', seg=6, rings=4)
    build('baatdeler', L, ao=.25, lo=.5, var=.12, vs=3, budget=9000)
