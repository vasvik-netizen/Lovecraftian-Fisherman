"""Landemerker og funnsteder på øyene og til sjøs. Framsida vender mot -Z. Til sjøs er y = 0 vannflata."""
from kit_props import *
from pr_buildings import barrel, crate, ggrade, base, shell, steps, gab, N_, S_, E_, W_, XU, ZU
from pr_small import pgrade, pile, lamp_geo, boulder
from pr_harbors import win, leaf, tin_roof, steel, ruler, plain, hip, sgrade, fishlamp, plankfloor, RUST, IRON, BONE, WH, BK_, BOG, KELP, KELP2
ROCK = '#5d625f'
def disc(r, n=8, y=0, x=0, z=0): return [V((x-sin(2*pi*i/n)*r, y, z-cos(2*pi*i/n)*r)) for i in range(n)]
def mound(P, rx, h, rz, c=lambda p: mix('#4a4a30', '#5d6240', .5+nz(p, .8)), n=11, m=4, wob=.08):
    R = []
    for j in range(m): q = j/m; R.append([V((cos(2*pi*i/n)*rx*cos(q*pi/2)*(1+rnd(-wob, wob)), -.4+(h+.4)*sin(q*pi/2), sin(2*pi*i/n)*rz*cos(q*pi/2)*(1+rnd(-wob, wob)))) for i in range(n)])
    P.loft(R+[[V((0, h, 0))]], c, cap0=False, jit=.12)
# ---------------------------------------------------------------- Vardholmen
def signe_hut():
    P = Part('SigneHut'); W, D, y0, ye, yr = 4.6, 3.8, .45, 2.6, 4.5; c = '#7f8079'; Z = D/2; base(P, W, D, y0, 4, 3); shell(P, W, D, y0, ye, yr, c, .6, nx=12, nz_=8, corner='#5f7269'); roof(P, W, D, ye, yr, 'plank', segs=9, over=.35, ox=.3, c='#6b6a62', barge='#5f7269')
    leaf(P, (-.7, y0, -Z), XU, N_, .85, 1.8, '#5f7269', '#a9a698'); win(P, (1.1, 1.65, -Z), XU, N_, .9, .8, AMBER, trim='#a9a698'); win(P, (W/2, 1.65, 0), ZU, E_, .7, .7, None, trim='#a9a698')
    for i in range(3): P.box((-.7, y0-.1-.15*i, -Z-.35-.34*i), (1.3, .3, .36), '#8d8c84', skip='d')      # nyfeid trapp
    P.bar((-1.45, .1, -Z-.25), (-1.35, 1.6, -Z-.08), .04, .04, '#8a7a5c'); P.loft([[V((-1.45+x*.05, .35, -Z-.23+z*.05)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [V((-1.47+x*.16, .02, -Z-.27+z*.07)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], '#9a8a55')
    P.bar((W/2+.1, 1.0, -1.2), (W/2+.1, 2.2, 1.2), .05, .06, '#8a7a5c'); chimney(P, .9, .3, 3.6, 5.0, .5); build('signe_hut', P, ao=.9, lo=.4, ground=0, budget=750, grade=ggrade())
def memorial():      # navn på rekke, noen hogd bort igjen
    P = Part('Memorial'); W = 1.15; S = [(-1, -.4), (1, -.4), (1, 2.3), (.75, 2.75), (.2, 2.95), (-.45, 2.85), (-1, 2.5)]; P.loft([[V((x*W, y, .26)) for x, y in S], [V((x*W*.96, y*.99, -.2)) for x, y in S]], lambda p: sh('#676b69', rnd(.85, 1.1)))
    for j in range(8):
        y = 2.3-.24*j
        for x in (-.52, .52):
            if (j*2+(x > 0)) in (3, 6, 9, 12): P.quad([(x-.4, y-.09, -.24), (x+.4, y-.07, -.24), (x+.38, y+.09, -.24), (x-.4, y+.08, -.24)], N_, '#8f918b', ao=False); continue
            u = x-.38
            while u < x+.34: w = rnd(.05, .14); P.quad([(u, y-.045, -.235), (u+w, y-.045, -.235), (u+w, y+.045, -.235), (u, y+.045, -.235)], N_, '#2c3130', ao=False); u += w+.045
    for i in range(7): boulder(P, (cos(pi*i/6)*1.5, .05, -.2-sin(pi*i/6)*1.1), (.22, .16, .2), seg=5, rings=3)
    for x, h in ((-.6, .16), (-.2, .22), (.45, .12)): P.lathe((x, 0, -.6), [(.05, 0), (.045, h)], '#d0c7a4', n=5, cap0=False); P.lathe((x, h+.02, -.6), [(0, -.02), (.025, .02), (0, .1)], '#ffc860', n=4, mat=1, jit=0)
    P.box((.1, .05, -.75), (.3, .04, .4), '#c9c2a6', rot=RY(20)); build('memorial', P, ao=.4, lo=.45, ground=0, budget=420, grade=ggrade(hi=.9))
def smuggler():
    P = Part('Smuggler'); crate(P, -.5, 0, .1, .8, 8); P.box((.45, .35, .1), (.8, .7, .8), '#6b5336', skip='d'); barrel(P, 1.3, 0, .3, .9, n=7)
    G = [[V((x, .02+max(0, .95-.55*abs(z)-.25*max(0, abs(x)-.7))+.06*nz((x*2, z*2, 0)), z*1.0)) for x in (-1.3, -.8, -.2, .4, .9)] for z in (-.05, .3, .8, 1.5)]; P.grid(G, lambda p: mix('#4a4f42', '#2f332c', nz(p, 1.5)+.4), UP, both=True)
    for i in range(8): boulder(P, (rnd(-2, 2), .1, rnd(.9, 1.9)), (rnd(.35, .7), rnd(.3, .55), rnd(.35, .7)), ROCK, seg=6, rings=3)
    build('smuggler', P, ao=.4, lo=.42, ground=0, budget=560, grade=ggrade(hi=.5))
# ---------------------------------------------------------------- Skjelvøya
def flense_deck():   # sortert etter lengde. ved hvert bein ligger det et merke etter en mann.
    P = Part('FlenseDeck')
    for i in range(12): P.box((0, .02, -5.2+.92*i), (11+rnd(-.5, .3), .22, .86), mix(weather('#6b5f4c', .5), '#4a1f1a', rnd(0, .35)), skip='d')
    for i in range(9):
        z = -4.2+i*.95; L = 1.4+i*.42; x = -4.6; k = sh(BONE, rnd(.85, 1.08)); P.tube([(x, .22, z), (x+L*.4, .30, z-.14), (x+L*.75, .28, z-.12), (x+L, .20, z+.06)], [.13, .11, .09, .04], [k, k, k, sh(k, .8)], n=5)
        if i % 2 == 0: P.quad([(x+L+.8+a, .142, z+b) for a, b in ((0, -.16), (1.3, -.2), (1.8, -.1), (1.8, .1), (1.3, .2), (0, .16))], UP, '#251c18', ao=False); P.quad([V((x+L+2.8, .142, z))+q for q in disc(.13, 6)], UP, '#251c18', ao=False)
    for s in (-1, 1): P.bar((4.4, 0, s*.9+3.5), (4.2, 2.0, s*.9+3.5), .3, .3, BOG, up=ZU)
    P.lathe((4.3, 1.3, 2.75), [(.45, 0), (.38, .15), (.38, 1.35), (.45, 1.5)], ['#5a4a38', '#7a6a4c', '#7a6a4c', '#5a4a38'], n=8, axis='z'); P.rope((3.9, 1.2, 3.5), (-1, .2, -4.5), .035, '#8c7a55', sag=.3)
    P.tube([(4.6, 0, -3.5), (4.6, 5.6, -3.5)], [.16, .1], BOG, n=6); P.tube([(4.6, 5.2, -3.5), (2.2, 4.4, -2.6)], .08, BOG, n=5); P.rope((2.3, 4.4, -2.65), (2.3, 1.8, -2.65), .025, '#8c7a55', seg=1); P.tube([(2.3, 1.85, -2.65), (2.3, 1.5, -2.65), (2.5, 1.35, -2.65), (2.65, 1.6, -2.65)], .035, IRON, n=4)
    build('flense_deck', P, ao=.7, lo=.4, ground=0, budget=620, grade=ggrade(hi=.3, amt=.3))
def ice_cellar():
    P = Part('IceCellar'); mound(P, 4.4, 3.0, 4.6); Z = -3.6
    for a, b, n in (((-2.0, 0, Z), (2.0, 0, Z), N_), ((-2.0, 0, Z), (-2.0, 0, Z+2.4), W_), ((2.0, 0, Z), (2.0, 0, Z+2.4), E_)): stones(P, a, b, -.6, 2.7, 5 if n is N_ else 3, 5, n, '#7a7f80', bulge=.05)
    P.quad([(-2.05, 2.7, Z), (2.05, 2.7, Z), (2.05, 2.7, Z+2.4), (-2.05, 2.7, Z+2.4)], UP, '#6f7576'); P.box((0, 1.05, Z-.08), (1.7, 2.3, .16), '#3c3a34', skip='f')
    for i in range(4): P.box((-.6+.4*i, 1.0, Z-.2), (.38, 2.05, .1), weather('#6b6a5c', .4), skip='f')
    for y in (.5, 1.6): P.bar((-.8, y, Z-.27), (.8, y, Z-.27), .04, .16, IRON)
    P.box((.55, 1.05, Z-.3), (.2, .28, .1), '#8d7840')
    for i in range(9): x = -1.0+.25*i; P.spike((x, 2.25, Z-.15), (x, 2.25-rnd(.15, .6), Z-.17), .06, ['#a9c0c6', '#cfe0e2'], n=4, ao=False)
    for x, y, z, s in ((-2.8, .35, -4.6, .8), (-2.7, 1.05, -4.55, .7), (-3.6, .32, -4.2, .75), (2.9, .35, -4.4, .8)): P.box((x, y, z), (s*1.2, s*.85, s), ['#7f9aa2']*4+['#b6ccd0']*4, rot=RY(rnd(-12, 12)), skip='d' if y < 1 else '')
    build('ice_cellar', P, ao=.9, lo=.4, ground=0, budget=480, grade=ggrade(hi=.8, amt=.3))
def barrack():       # tjue senger, likt lys i alle vinduer
    P = Part('Barrack'); W, D, y0, ye, yr = 15, 5.2, .4, 2.8, 4.3; Z = D/2; tr = '#5a5d58'; base(P, W, D, y0, 7, 3); shell(P, W, D, y0, ye, yr, '#6b6a62', .4, nx=20, nz_=7, corner=tr)
    for s in (-1, 1): tin_roof(P, (-W/2-.3, ye-.1, s*(Z+.35)), (W/2+.3, ye-.1, s*(Z+.35)), (W/2+.3, yr+.05, 0), (-W/2-.3, yr+.05, 0), (0, Z, s*(yr-ye)), 14)
    for i in range(8): win(P, (-6.3+1.8*i, 1.75, -Z), XU, N_, .65, .85, AMBER, trim=tr, jit=0) if i != 3 else leaf(P, (-6.3+1.8*i, y0, -Z), XU, N_, .9, 1.9, '#3f4a4c', tr)
    for x in (-4, 0, 4): P.tube([(x, 3.4, 1), (x, 5.2, 1)], .13, IRON, n=6)
    for i in range(10): P.lathe((-6.0+1.1*i, .0, -Z-.5), [(.11, 0), (.1, .25), (.07, .4)], '#26211d', n=5) if i not in (3, 4) else None      # støvlene står ute
    build('barrack', P, ao=1.0, lo=.4, ground=0, budget=950, grade=ggrade(amt=.4))
# ---------------------------------------------------------------- Klokkarøya
def long_grave():    # elleve meter. steinen er blank bortsett fra ett ord.
    P = Part('LongGrave'); R = []
    for i in range(12): z = -5.5+i; w = .75*(.55 if i in (0, 11) else 1); R.append([V((cos(pi*k/5)*w*(1+rnd(-.1, .1)), -.1+sin(pi*k/5)*(.42+rnd(-.05, .08)), z)) for k in range(6)])
    P.loft(R, lambda p: mix('#3a3024', '#4f4430', nz(p, 1.2)+.5), closed=False, out=lambda p: V((p.x, p.y+.2, 0)), jit=.15, cap0=False, cap1=False); P.quad(R[0], N_, '#3a3024'); P.quad(R[-1], S_, '#3a3024')
    for i in range(12):
        for s in (-1, 1): boulder(P, (s*1.0, 0, -5.4+.98*i), (.2, .16, .22), seg=5, rings=2)
    S = [(-1, -.4), (1, -.4), (1, 1.7), (.7, 2.1), (-.7, 2.1), (-1, 1.7)]; P.loft([[V((x*.8, y, 6.3)) for x, y in S], [V((x*.78, y, 6.0)) for x, y in S]], '#2f3436'); text(P, 'RESERVERT', (0, 1.35, 5.96), -XU, .2, '#b9b8ac', N_)
    P.bar((1.5, 0, 2), (1.9, 1.4, 2.1), .05, .05, '#8a7a5c'); P.box((1.48, .05, 1.98), (.28, .4, .06), IRON, rot=RZ(-15)); build('long_grave', P, ao=.5, lo=.42, ground=0, budget=580, grade=ggrade(hi=.4, amt=.3))
def boot_row():
    P = Part('BootRow')
    for i in range(7):
        for s in (-1, 1): x = -3.3+1.1*i+s*.14; P.loft([[V((x+a*.075, y, dz+b*.1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, dz in ((.0, 0), (.42, .02), (.55, .02))], ['#17130f', '#2a221b', '#4a3d30'], cap1=False); P.quad([(x-.07, .53, -.07), (x+.07, .53, -.07), (x+.07, .53, .11), (x-.07, .53, .11)], UP, '#050505', ao=False); P.box((x, .07, -.17), (.15, .13, .26), '#1f1914', taper=.8, skip='d')
    P.box((3.9, .16, .25), (.5, .4, .05), '#5d4a36', rot=RX(-20)); P.quad([(3.7, .02, .15), (4.1, .02, .15), (4.1, .32, .26), (3.7, .32, .26)], (0, .3, -1), '#1d2422', ao=False)
    for y in (.1, .2): P.quad([(3.74, y, .13+y*.35), (4.05, y, .13+y*.35), (4.05, y+.03, .14+y*.35), (3.74, y+.03, .14+y*.35)], (0, .3, -1), '#c9cbbd', ao=False)
    build('boot_row', P, ao=.25, lo=.45, ground=0, budget=400, var=.05)
def tele_well():
    P = Part('TeleWell'); n = 12; p = lambda r, y, i: V((cos(2*pi*i/n)*r, y, sin(2*pi*i/n)*r))
    for a, b, r in ((-.4, .35, 1.25), (.35, .8, 1.25)):
        for i in range(n): k = mix(sh('#6f706a', rnd(.65, 1.15)), '#525a42', rnd(0, .4)); P.quad([p(r, a, i), p(r, a, i+1), p(r, b, i+1), p(r, b, i)], p(1, 0, i+.5), k)
    for i in range(n): P.quad([p(1.25, .8, i), p(1.25, .8, i+1), p(.9, .82, i+1), p(.9, .82, i)], UP, sh('#7d7e76', rnd(.75, 1.1))); P.quad([p(.9, .82, i), p(.9, .82, i+1), p(.9, .2, i+1), p(.9, .2, i)], -p(1, 0, i+.5), '#1f2321')
    P.quad([p(.9, .25, -i) for i in range(n)], UP, '#050708', ao=False); P.quad([V((.1, .27, .05))+q for q in disc(.05, 5)], UP, '#ffe0a0', mat=1, jit=0)      # et lys der nede
    t = V((0, 2.0, -.5))
    for a in (2.4, 3.9, 5.4): P.tube([t, (cos(a)*1.5, .0, sin(a)*1.5-.4)], [.05, .035], '#6b5236', n=4)
    d = V((0, -1, .32)).normalized(); P.tube([t-d*.55, t+d*.1, t+d*.1, t+d*.75], [.065, .065, .1, .1], ['#9a7a3c', '#b08f4a', '#8a6c34', '#c9a75c'], n=7); build('tele_well', P, ao=.5, lo=.38, ground=0, budget=360, grade=ggrade(hi=.9, amt=.6))
def kneel_stone():
    P = Part('KneelStone'); P.loft([disc(3.0, 10, -.4), disc(2.8, 10, .35), disc(2.5, 10, .45)], lambda p: mix(sh(ROCK, rnd(.85, 1.1)), '#565f45', max(0, nz(p, .9)))); P.quad([q for q in disc(.9, 9, .46)], UP, '#161413', ao=False)
    for i in range(9): a = 2*pi*i/9; P.quad([V((cos(a+.09*s)*r, .465, sin(a+.09*s)*r)) for r, s in ((1.5, -1), (1.5, 1), (2.0, .8), (2.0, -.8))], UP, '#23282a', ao=False); 
    for i in range(7): a = i*.9; P.bar((cos(a)*.7, .5, sin(a)*.7), (-cos(a)*.2, .72, -sin(a)*.2), .1, .1, '#1e1a18')
    P.blob((0, .55, 0), (.3, .1, .3), '#c84a1c', seg=6, rings=2, mat=1, jit=0)
    for i in range(5): a = 2*pi*i/5+.3; b = V((cos(a)*3.6, 0, sin(a)*3.6)); P.spike(b-UP*.4, b+V((-cos(a)*.3, 1.5+.5*(i % 2), -sin(a)*.3)), .4, [sh(ROCK, .8), ROCK], n=5)
    build('kneel_stone', P, ao=.5, lo=.45, ground=0, budget=260, grade=ggrade(hi=1.0))
def hands():         # rissinger til å henge på fjellet: en hånd, en bedre hånd, en perfekt hånd
    P = Part('Hands'); boulder(P, (0, 1.2, .5), (2.6, 1.9, .75), ROCK, seg=10, rings=6, wob=.04)
    for k, (x, y, s, e) in enumerate(((-1.35, 1.15, .75, .5), (-.45, 1.45, .85, .25), (.55, 1.2, 1.0, 0))):
        z = -.33; f = lambda a, b: V((x+a*s, y+b*s, z)); c = ['#8d4a34', '#9a5038', '#b85c3c'][k]; P.quad([f(-.16, -.22), f(.16, -.22), f(.18, .08), f(-.18, .08)], N_, c, ao=False)
        for i in range(5):
            a = (-.72+.36*i)*(1+e*rnd(-.6, .6)); L = [.3, .38, .42, .38, .26][i]*(1+e*rnd(-.8, .5)); b = V((sin(a)*.17, .06 if i else -.05, 0)); d = V((sin(a), cos(a), 0)); r = V((d.y, -d.x, 0))*.035; P.quad([V((x, y, z))+q*s for q in (b-r, b+r, b+d*L+r*.7, b+d*L-r*.7)], N_, c, ao=False)
    P.quad([(1.35+q[0], 1.0+q[1], -.33) for q in ((-.05, -.35), (.05, -.35), (.1, -.05), (.02, .02), (-.02, .02), (-.1, -.05))], N_, '#c9b896', ao=False); P.quad([(1.34, 1.0, -.33), (1.36, 1.0, -.33), (1.36, 1.8, -.33), (1.34, 1.8, -.33)], N_, '#c9b896', ao=False)
    build('hands', P, ao=.4, lo=.5, ground=0, budget=220, grade=ggrade(hi=.8))
# ---------------------------------------------------------------- Villskjera
def clay_camp():
    P = Part('ClayCamp'); cv = '#7a7460'; a = [V((-3.0, 0, z)) for z in (-1.6, 1.8)]; m = [V((-1.6, 2.1, z)) for z in (-1.4, 1.6)]; b = [V((-.2, 0, z)) for z in (-1.6, 1.8)]
    for s, e, n in ((a, m, W_), (b, m, E_)): P.grid([[s[0], s[1]], [(s[0]+e[0])/2+UP*(-.15), (s[1]+e[1])/2-UP*.1], [e[0], e[1]]], lambda p: mix(cv, '#4a4a3c', nz(p, 1)+.3), n+UP*.5, both='#3a342b')
    P.quad([a[1], b[1], m[1]], S_, sh(cv, .8), both='#2a2620'); P.quad([a[0], V((-2.2, 0, -1.9)), m[0]], N_, cv, both='#3a342b'); P.tube([(-1.6, 0, -1.4), (-1.6, 2.4, -1.4)], .04, BOG, n=4)
    P.box((1.9, .35, .2), (3.0, .7, 1.5), '#6b5336', skip='d')
    C = lambda: sh('#8a5a40', rnd(.8, 1.15))
    for i in range(10):
        for j in range(5):       # femti små. alle ser samme vei.
            if (i, j) == (9, 0): continue
            x, z = .58+.29*i, -.35+.26*j; h = .24*rnd(.85, 1.1)*(.6 if (i*j) % 11 == 7 else 1); k = C(); P.lathe((x, .7, z), [(.055, 0), (.035, h*.7), (.05, h*.8), (0, h*1.1)], k, n=4, cap0=False, ao=False)
    q = V((3.19, .7, -.35)); k = '#c89a4a'; P.lathe(q, [(.08, 0), (.05, .24), (.065, .28), (.1, .33), (.05, .36), (0, .4)], k, n=6, cap0=False); P.lathe((2.6, .7, -.85), [(.0, 0), (0, 0)], k) if 0 else None
    P.box((1.0, .15, -1.7), (.6, .4, .5), '#6e4a36'); P.lathe((2.3, 0, -1.7), [(.2, 0), (.26, .35)], '#4a4a48', n=7); lantern(P, (.35, .95, .8), 1.4); build('clay_camp', P, ao=.4, lo=.45, ground=0, budget=720, grade=ggrade(hi=.4, amt=.3))
def radio_shack():
    P = Part('RadioShack'); W, D, y0, y1 = 4.4, 3.6, .3, 2.7; Z = D/2; P.box((0, -.3, 0), (W+.2, 1.2, D+.2), '#55595a', skip='d')
    for a, b, n in (((-W/2, 0, -Z), (W/2, 0, -Z), N_), ((-W/2, 0, Z), (W/2, 0, Z), S_), ((W/2, 0, -Z), (W/2, 0, Z), E_), ((-W/2, 0, -Z), (-W/2, 0, Z), W_)): wallv(P, a, b, y0, lambda s, n=n: y1+(.5 if n is N_ else 0 if n is S_ else .5*(1-s)), 7, n, '#4f5552', .7, seg=1)
    tin_roof(P, (-W/2-.3, y1-.1, Z+.3), (W/2+.3, y1-.1, Z+.3), (W/2+.3, y1+.65, -Z-.4), (-W/2-.3, y1+.65, -Z-.4), (0, D, .6), 8)
    leaf(P, (-1.1, y0, -Z), XU, N_, .8, 1.8, '#5a3a2c', '#7a705e'); win(P, (.9, 1.7, -Z), XU, N_, 1.3, .7, SICK, nx=3, ny=1, trim='#7a705e'); P.box((W/2+.25, .8, .3), (.5, 1.0, 1.2), '#4a3a34'); P.rope((1.5, 3.2, -1), (3.2, 7.5, 2.5), .02, IRON, seg=2); P.tube([(3.2, -.4, 2.5), (3.2, 8, 2.5)], [.12, .07], BOG, n=5); P.bar((2.3, 7.4, 2.5), (4.1, 7.4, 2.5), .1, .1, BOG)
    for x in (2.4, 3.9): P.lathe((x, 7.45, 2.5), [(.07, 0), (.05, .16)], '#a9b8b0', n=5)
    build('radio_shack', P, ao=.9, lo=.4, ground=0, budget=520, grade=lambda p, n, c: mix(ggrade()(p, n, c), RUST, .3*max(0, nz(p, 1.2))))
def hulk_ribs():
    P = Part('HulkRibs')
    for i in range(9):
        z = -7+1.7*i; h = 3.6*sin(pi*(i+1.2)/11)+.8; w = 2.6*sin(pi*(i+1.5)/12)+.5
        for s in (-1, 1): 
            if (i, s) in ((4, 1), (6, -1)): h2 = h*.45
            else: h2 = h
            P.tube([(0, -.2, z), (s*w*.8, .1, z), (s*w*1.15, h2*.5, z), (s*w*(1.05 if h2 == h else 1.2), h2, z+.2)], [.18, .17, .14, .07], steel(w=1), n=4)
    P.bar((0, -.1, -8), (0, -.1, 7.5), .4, .5, IRON)
    for i in range(5): s = random.choice((-1, 1)); z = -5+2.4*i; P.quad([(s*2.6, .4, z), (s*2.6, .4, z+1.7), (s*3.0, 1.5, z+1.7), (s*3.0, 1.4, z)], (s, 0, 0), steel(w=1), both=steel(w=1))
    build('hulk_ribs', P, ao=.7, lo=.4, ground=0, budget=560, grade=ggrade(hi=1.0, amt=.5))
# ---------------------------------------------------------------- Nullholmen
def karthall():      # vindusløs hall med flat kuppel. mykt lys rundt kanten.
    P = Part('Karthall'); n = 16; r = 6.6; p = lambda R, y, i: V((sin(2*pi*(i+.5)/n)*R, y, cos(2*pi*(i+.5)/n)*R))
    P.loft([[p(r+.5, -1.2, i) for i in range(n)], [p(r+.5, .5, i) for i in range(n)], [p(r, .5, i) for i in range(n)]], '#6f7371', cap0=False, cap1=False, jit=.03); P.loft([[p(r, .5, i) for i in range(n)], [p(r, 4.0, i) for i in range(n)], [p(r+.35, 4.05, i) for i in range(n)], [p(r+.35, 4.4, i) for i in range(n)], [p(r-.3, 4.4, i) for i in range(n)]], [WH, WH, '#8d918e', '#8d918e', '#8d918e'], cap0=False, cap1=False, jit=.02)
    P.loft([[p(r-.3, 4.4, i) for i in range(n)], [p(r-.3, 4.75, i) for i in range(n)]], '#dfe6d2', mat=1, jit=0, cap0=False, cap1=False); P.loft([[p(r, 4.75, i) for i in range(n)], [p(r*.72, 6.2, i) for i in range(n)], [p(r*.38, 7.0, i) for i in range(n)], [V((0, 7.3, 0))]], ['#3a4043', '#454c4f', '#4d5457', '#4d5457'], jit=.04)
    z = -r*cos(pi/n); P.box((0, 2.0, z-.5), (3.4, 4.0, 1.4), WH, skip='d'); P.box((0, 4.1, z-.55), (3.8, .3, 1.7), '#8d918e'); leaf(P, (0, .5, z-1.2), XU, N_, 1.6, 2.6, BK_, BK_); P.box((.45, 1.7, z-1.32), (.22, .3, .1), '#a08643'); steps(P, (0, 0, z-1.3), XU, N_, 2.6, .5, 3)
    for i in range(n): q = p(r+.02, 0, i); u = V((q.z, 0, -q.x)).normalized(); d = V((q.x, 0, q.z)).normalized(); P.bar(q+UP*.5, q+UP*4.0, .25, .16, '#8d918e', up=d, skip_ends=True)
    text(P, 'KARTHALLEN' if 0 else '0', (0, 3.55, z-1.23), W_, .5, BK_, N_); build('karthall', P, ao=1.2, lo=.5, ground=0, var=.04, budget=700, grade=sgrade)
def letter_door():   # brevene presser seg ut under døra
    P = Part('LetterDoor'); mound(P, 3.6, 2.6, 3.8, lambda p: mix('#5d5d58', '#6b6a62', nz(p, .8)+.5)); Z = -2.9; P.box((0, 1.1, Z+.4), (2.8, 3.2, 1.6), WH, skip='d'); P.box((0, 2.8, Z+.4), (3.2, .25, 2.0), '#8d918e'); P.box((0, 1.15, Z-.42), (1.3, 2.4, .1), BK_, skip='f'); P.quad([(-.5, .1, Z-.5), (-.28, .1, Z-.5), (-.28, 2.2, Z-.5), (-.5, 2.2, Z-.5)], N_, '#ffd89a', mat=1, jit=0); P.box((.16, 1.15, Z-.52), (.86, 2.2, .1), '#4a4f50', skip='f')
    for i in range(46): r = abs(random.gauss(0, 1.1)); a = rnd(-1.2, 1.2); q = V((sin(a)*r*1.4, .03+.22*max(0, 1-r*.7)*rnd(0, 1), Z-.6-cos(a)*r)); P.box(q, (.26, .015, .18), sh('#d3cbb2', rnd(.75, 1.1)), rot=RY(rnd(0, 180)) @ RX(rnd(-12, 12)), skip='d', ao=False)
    build('letter_door', P, ao=.7, lo=.45, ground=0, var=.05, budget=640, grade=sgrade)
def sounding_tower():
    P = Part('SoundingTower'); H = 11.0; w = lambda y: lerp(2.4, .8, y/H)
    c = lambda i, y: V(((-1, 1, 1, -1)[i % 4]*w(y), y, (-1, -1, 1, 1)[i % 4]*w(y)))
    for i in range(4): P.bar(c(i, -.8), c(i, H), .26, .26, '#3d4447', up=ZU)
    for j in range(4):
        a, b = H*j/4, H*(j+1)/4
        for i in range(4): P.bar(c(i, b), c(i+1, b), .14, .16, '#4a5255'); P.bar(c(i, a), c(i+1, b), .08, .1, '#4a5255')
    P.box((0, H+.05, 0), (2.4, .2, 2.4), '#5a6062'); P.lathe((-.9, H+1.1, 0), [(1.0, 0), (.7, .08), (.7, 1.72), (1.0, 1.8)], [IRON, '#a39269', '#a39269', IRON], n=10, axis='x')
    for s in (-1, 1): P.bar((s*1.0, H, 0), (s*1.0, H+1.3, 0), .16, .2, '#3d4447', up=ZU)
    P.tube([(0, H+.4, -.72), (0, .5, -.72), (0, -1, -.72)], .03, '#c9b47a', n=4); P.loft([disc(1.3, 10, -.4, 0, -.72), disc(1.3, 10, .45, 0, -.72), disc(.95, 10, .45, 0, -.72), disc(.95, 10, -.1, 0, -.72)], ['#6f7371', '#8d918e', '#6f7371', '#0a0c0d'], cap0=False, cap1=False); P.quad(disc(.95, 10, -.08, 0, -.72), UP, '#030405', ao=False)
    # telleverket med to plasser limt på
    P.box((0, 1.7, -2.5), (1.9, .6, .3), BK_)
    P.bar((0, .0, -2.45), (0, 1.5, -2.45), .14, .14, BK_, up=ZU)
    for i in range(5): P.quad([(.5-.25*i+a, 1.7+b, -2.66) for a, b in ((-.1, -.18), (.1, -.18), (.1, .18), (-.1, .18))], N_, '#dfe0d2', ao=False); text(P, '9', (.5-.25*i, 1.7, -2.68), -XU, .26, '#1a1a1a', N_)
    for i in (1, 2): P.box((-.5-.32*i-.1, 1.7+.05*i, -2.5), (.26, .42, .2), '#c9b88a', rot=RZ(6*i)); text(P, '9', (-.6-.32*i, 1.7+.05*i, -2.62), -XU, .26, '#7a2a22', N_)
    build('sounding_tower', P, ao=.7, lo=.45, ground=0, var=.05, budget=700, grade=sgrade)
def height_mark():   # streker for et barn som er 132 cm, hvert år
    P = Part('HeightMark'); S = [(-1.6, -.5), (1.6, -.5), (1.75, 1.2), (1.1, 2.7), (.2, 3.1), (-.9, 2.8), (-1.7, 1.5)]; P.loft([[V((x*1.1, y, .9)) for x, y in S], [V((x, y*.98, 0)) for x, y in S]], lambda p: sh('#54585a', rnd(.8, 1.1)), jit=.1); z = -.03
    q = lambda x0, x1, y, h=.018, c='#d8d9cf': P.quad([(x0, y-h, z), (x1, y-h, z), (x1, y+h, z), (x0, y+h, z)], N_, c, ao=False)
    for y in (1.18, 1.24): q(-.5, .3, y); q(-.95, -.65, y, .025)
    for i in range(11): q(-.55+rnd(-.05, .05), .35+rnd(-.05, .05), 1.32+rnd(-.006, .006), .01); 
    q(-.6, .4, 1.32, .03); text(P, '132', (.75, 1.32, z), -XU, .2, '#d8d9cf', N_)
    for i in range(7): q(-.95, -.62, 1.36+.16*i, .025)
    P.quad([(-1.2, .0, z), (-1.17, .0, z), (-1.17, 2.5, z), (-1.2, 2.5, z)], N_, '#d8d9cf', ao=False)
    P.box((-.1, .03, -.7), (.8, .06, .5), '#6f7371'); P.lathe((-.25, .06, -.7), [(.06, 0), (.09, .1), (.03, .16)], '#7a2a22', n=5); P.lathe((.05, .06, -.75), [(.05, 0), (.045, .14)], '#d0c7a4', n=5); P.lathe((.05, .22, -.75), [(0, -.02), (.025, .02), (0, .1)], '#ffc860', n=4, mat=1, jit=0)
    build('height_mark', P, ao=.5, lo=.45, ground=0, budget=260, grade=ggrade(hi=.5, amt=.3))
# ---------------------------------------------------------------- Hvalgrava, Passergrunnen, Taraværet
def rib(P, b, d, H, r, c=BONE):
    """ett ribbein: fot b, lener seg i retning d"""
    b, d = V(b), V(d); k = sh(c, rnd(.85, 1.08)); P.tube([b-UP*.6-d*.05*H, b+UP*H*.3-d*.10*H, b+UP*H*.62-d*.02*H, b+UP*H*.88+d*.14*H, b+UP*H+d*.34*H], [r, r*.95, r*.8, r*.55, r*.15], [sh(k, .55), sh(k, .8), k, sh(k, 1.06), sh(k, 1.1)], n=6)
def rib_ring():
    P = Part('RibRing'); n = 11
    for i in range(n): a = 2*pi*(i+.5)/n; d = V((cos(a), 0, sin(a))); rib(P, d*5.2, -d, 7.2+2.6*((i*7) % n)/n, .3)
    a0, a1 = 2*pi*6.5/n, 2*pi*7.5/n; f = lambda a, y, r: V((cos(a)*r, y, sin(a)*r)); P.rope(f(a0, 2.6, 5.7), f(a1, 3.4, 5.7), .016, '#e6d9a8', seg=1)
    for i in range(6): P.lathe((rnd(-.2, .2), .0, 1.2-.55*i), [(.32-.025*i, 0), (.22, .16), (.3-.02*i, .32)], sh(BONE, rnd(.8, 1)), n=7); 
    P.loft([[V((x*w, y*h+hh, z)) for x, y in ((-1, 0), (-.6, 1), (.6, 1), (1, 0))] for z, w, h, hh in ((-1.9, .7, .8, 0), (-2.8, .95, 1.1, 0), (-3.8, .5, .7, 0), (-5.0, .18, .35, 0))], [sh(BONE, f) for f in (.7, .95, 1.0, 1.05)]); 
    for s in (-1, 1): P.quad([V((s*.86, .5, -2.75))+q for q in [V((0, cos(2*pi*i/6)*.22, sin(2*pi*i/6)*.26)) for i in range(6)]], (s, .3, 0), '#0a0a0a', ao=False)
    build('rib_ring', P, ao=.9, lo=.42, ground=0, budget=950, grade=ggrade(hi=.8, amt=.4))
def rib_row():       # sortert etter lengde
    P = Part('RibRow')
    for i in range(8): rib(P, (0, 0, -7+2*i), (1 if i % 2 else 1, 0, 0), 1.4+1.0*i, .12+.022*i)
    build('rib_row', P, ao=.6, lo=.45, ground=0, budget=500, grade=ggrade(hi=.6, amt=.4))
def lantern_cairn():
    P = Part('LanternCairn')
    for i in range(16): a = i*2.4; r = .25+.12*i; boulder(P, (cos(a)*r, .1+max(0, 1.0-r*.5), sin(a)*r), (.45, .35, .4), sh(BONE, .6), seg=5, rings=3)
    for i in range(3): a = 2*pi*i/3; rib(P, (cos(a)*2.2, 0, sin(a)*2.2), (-cos(a), 0, -sin(a)), 4.2+.5*i, .14)
    for i in range(13): a = i*2.39; r = .5+.14*i; y = .5+max(0, 1.1-r*.45)+(1.6*rnd(.2, 1) if i % 3 == 0 else 0); P.tube([(cos(a)*r*1.15, 0, sin(a)*r*1.15), (cos(a)*r*1.1, y+.45, sin(a)*r*1.1), (cos(a)*r, y+.42, sin(a)*r)], .025, BOG, n=3) if i % 3 == 0 else None; lantern(P, (cos(a)*r, y, sin(a)*r), rnd(1.3, 2.2), glow=random.choice(['#ffc05c', '#ffd88a', '#e8a04a']))
    build('lantern_cairn', P, ao=.5, lo=.42, ground=0, budget=1250, grade=ggrade(hi=.4, amt=.3))
def punch_hole():    # et stikk etter passeren
    P = Part('PunchHole'); n = 9; R = lambda r, y, w=.1: [V((cos(2*pi*i/n)*r*(1+rnd(-w, w)), y+rnd(-.08, .08), sin(2*pi*i/n)*r*(1+rnd(-w, w)))) for i in range(n)]
    P.loft([R(2.6, -.5), R(1.9, .45), R(1.35, .75), R(1.1, .5, .03), R(1.05, .06, .02)], [sh(ROCK, f) for f in (.8, 1.0, 1.15, .7, .25)], cap0=False, cap1=False, jit=.13, out=lambda p: V((p.x, .8, p.z)) if math.hypot(p.x, p.z) > 1.3 else V((-p.x, .2, -p.z))); P.quad(R(1.08, .05, 0)[::-1], UP, '#020304', ao=False)
    for i in range(5): a = 2*pi*i/5+.4; boulder(P, (cos(a)*2.7, .1, sin(a)*2.7), (.35, .3, .3), seg=5, rings=3)
    build('punch_hole', P, ao=.7, lo=.35, ground=0, budget=220)
def divider_leg():   # passerspissen som brakk av
    P = Part('DividerLeg'); d = V((.34, 1, -.12)).normalized(); b = V((0, -1.2, 0)); c = '#8a7440'
    P.tube([b, b+d*3.2, b+d*3.6, b+d*9, b+d*15], [.06, .42, .7, .85, .62], ['#5d6462', '#7d8482', '#6b5a34', c, sh(c, .8)], n=7, up=(0, 0, 1)); P.lathe(b+d*3.4, [(.0, 0), (0, 0)], c) if 0 else None
    q = b+d*15
    for i in range(6): a = i*1.05; P.spike(q+V((cos(a)*.35, -.1, sin(a)*.35)), q+V((cos(a)*.45, rnd(.4, 1.4), sin(a)*.45)), .28, sh('#a08a50', rnd(.8, 1.1)), n=3)
    for i in range(12): y = 4.4+.8*i; e = b+d*y; r = lerp(.84, .66, y/15); P.bar(e+V((-.3 if i % 3 else -.5, 0, -r)), e+V((.3 if i % 3 else .5, 0, -r)), .05, .06, '#2f2a1a', ao=False)
    for i in range(7): a = 2*pi*i/7; boulder(P, (cos(a)*1.4, .1, sin(a)*1.4), (.7, .6, .65), ROCK, seg=6, rings=3)
    build('divider_leg', P, ao=.8, lo=.42, ground=0, budget=420, grade=lambda p, n, c: mix(c, '#4f7a68', .55*max(0, nz((p.x*1.3, p.y*.4, p.z*1.3), 1))*(p.y > 1)))
# ---------------------------------------------------------------- Umåløya
def ribbon_birch():
    P = Part('RibbonBirch'); k = '#cfcabb'; P.tube([(0, -.5, 0), (.1, 1.6, .05), (-.1, 3.4, 0), (.15, 5.4, .1), (.1, 7.2, .1)], [.28, .22, .18, .12, .04], [sh(k, .6), k, sh(k, .9), k, k], n=6)
    for i in range(7): P.box((.05*sin(i), .6+.7*i, -.2+.018*i), (.22, .06, .06), '#26231f', ao=False)
    G = ['#6f8a3a', '#7f9a44', '#8fa64c', '#a3ad52']
    for i in range(9):
        a = i*2.3; h = 3.2+.42*i; L = 2.3-.13*i; e = V((cos(a)*L, h+1.0, sin(a)*L)); P.tube([(0, h, .03), e*.5+V((0, h*.5+.35, 0)), e], [.08, .06, .02], k, n=4, tip=True, cap0=False)
        P.blob(e+UP*.2, (1.25-.05*i, .85, 1.2-.05*i), lambda p: mix(G[i % 4], G[(i+1) % 4], nz(p, 1)+.5), seg=7, rings=4, wob=.16, jit=.16)
        for q in range(2): o = e*(.55+.35*q); o.y = h+.6+.3*q; r = random.choice(['#b8483a', '#d8b24a', '#4f7a96', '#d6d0c0', '#8a6aa0', '#5f9a78']); P.quad([o+V((-.04, 0, 0)), o+V((.04, 0, 0)), o+V((.16, -1.1, .1)), o+V((.06, -1.15, .1))], N_, r, both=r, ao=False)
    build('ribbon_birch', P, ao=.8, lo=.5, ground=0, budget=950, sat=1.05)
def birch_leaf():
    P = Part('BirchLeaf'); k = '#c9c5b6'; P.tube([(0, -.3, 0), (.1, 2.2, 0), (.0, 5.2, .1)], [.14, .1, .03], [sh(k, .7), k, k], n=5, cap0=False)
    for i in range(6): a = i*2.4; h = 2.2+.55*i; P.blob((cos(a)*.7, h, sin(a)*.7), (1.0-.07*i, .75, 1.0-.07*i), lambda p: mix('#6f8a3a', '#9aa64c', nz(p, 1.5)+.5), seg=6, rings=3, wob=.18, jit=.16)
    build('birch_leaf', P, ao=.7, lo=.5, ground=0, budget=200, sat=1.05)
def flower_tuft():
    P = Part('FlowerTuft')
    for i in range(7):
        a = i*2.4; q = V((cos(a)*.12*(i % 3), 0, sin(a)*.12*(i % 3))); h = rnd(.2, .36); t = q+V((cos(a)*.08, h, sin(a)*.08)); r = V((sin(a), 0, -cos(a)))*.012; P.quad([q-r, q+r, t+r, t-r], r.cross(UP), '#5f7a34', ao=False)
        c = ['#d8c04a', '#e0dccb', '#8a78b0', '#c86a5a'][i % 4]; P.quad([t+V((cos(b)*.05, 0, sin(b)*.05)) for b in (0, 2.1, 4.2)], UP, c, ao=False)
    build('flower_tuft', P, ao=.1, lo=.7, ground=0, budget=40, sat=1.1, var=.02)
def verse_stone():
    P = Part('VerseStone'); S = [(-1.1, -.4), (1.1, -.4), (1.0, .7), (.55, 1.25), (-.5, 1.3), (-1.05, .8)]; P.loft([[V((x, y, .35)) for x, y in S], [V((x*.95, y*.97, -.15)) for x, y in S]], '#7a7d74')
    for j in range(5):
        u = -.7
        while u < .62: w = rnd(.07, .2); y = .95-.17*j; P.quad([(u, y-.04, -.18), (u+w, y-.04, -.18), (u+w, y+.04, -.18), (u, y+.04, -.18)], N_, '#e8d9a0', mat=1, jit=0); u += w+.06
    build('verse_stone', P, ao=.3, lo=.5, ground=0, budget=160, grade=ggrade(hi=.9))
def kelp_tall():     # tare som står rett opp, på feil side av flomålet
    P = Part('KelpTall')
    for i in range(5):
        a = i*2.4; q = V((cos(a)*.28, 0, sin(a)*.28)); H = rnd(1.8, 3.3); d = V((cos(a), 0, sin(a))); w = V((-d.z, 0, d.x)); R = [q+d*.25*sin(j*1.3+i)+UP*H*j/4 for j in range(5)]
        P.grid([[p-w*k, p+w*k] for p, k in zip(R, (.05, .13, .16, .12, .02))], lambda p: mix('#3a3d1f', '#7a6a30', p.y/3.2), d)
    build('kelp_tall', P, ao=.2, lo=.6, budget=60, var=.08)
# ---------------------------------------------------------------- til sjøs
def survey_buoy():
    P = Part('SurveyBuoy'); P.lathe((0, 0, 0), [(.3, -.9), (.8, -.3), (.8, .25), (.4, .5)], ['#3d4a35', WH, WH, BK_], n=8); P.tube([(0, .4, 0), (0, 3.4, 0)], .05, BK_, n=5); ruler(P, (0, 0, -.06), XU, N_, .16, .6, 2.2)
    P.quad([(0, 3.3, 0), (0, 2.7, 0), (1.0, 2.75, .1), (1.05, 3.2, .1)], N_, '#7a2a22', both='#7a2a22'); P.quad([(.35, 2.72, -.0), (.6, 2.73, .03), (.6, 3.25, .03), (.35, 3.28, 0)], N_, WH, ao=False); lantern(P, (0, 3.55, 0), 1.0, glow='#e6efda', frame=BK_); build('survey_buoy', P, ao=.3, lo=.5, budget=220, var=.05, grade=lambda p, n, c: mix(c, '#3b4a2c', .7*smooth(.12, -.25, p.y)))
def face_buoy():
    P = Part('FaceBuoy'); P.blob((0, .35, 0), (.75, .85, .75), lambda p: mix('#8a3b2c', '#3b4a2c', smooth(.2, -.3, p.y)), seg=9, rings=6)
    f = lambda x, y: V((x, .35+y, -math.sqrt(max(0, 1-(x/.75)**2-(y/.85)**2))*.75-.09)); 
    P.quad([f(-sin(2*pi*i/10)*.42, .08+cos(2*pi*i/10)*.5) for i in range(10)], N_, '#c9bda0', ao=False)
    for s in (-1, 1): P.quad([f(s*.16-sin(2*pi*i/6)*.075, .2+cos(2*pi*i/6)*.09)-ZU*.035 for i in range(6)], N_, '#070808', ao=False)
    P.quad([f(x, y)-ZU*.035 for x, y in ((-.17, -.16), (0, -.24), (.17, -.16), (.1, -.12), (-.1, -.12))], N_, '#2a1210', ao=False); P.torus((0, 1.25, 0), .14, .04, IRON, axis='x', n=6, m=3); build('face_buoy', P, ao=.2, lo=.6, budget=170, var=.08)
def sunken_house():  # møne, pipe og et loftsvindu over vann. det lyser.
    P = Part('SunkenHouse'); W, D, ye, yr = 7.0, 5.4, -1.2, 1.9; shell(P, W, D, -3.5, ye, yr, '#9a998c', .7, 'h', nx=5, corner='#6d7a70'); roof(P, W, D, ye, yr, 'slate', rows=4, segs=6, over=.35, ox=.35, c='#3f4a4a', barge='#6d7a70')
    for s in (-1, 1): win(P, (s*W/2, .45, 0), ZU, (s, 0, 0), .9, .9, '#ffcf7a', trim='#a9a698'); P.quad([V((s*(W/2+.1), .2, -.15))+q for q in (V((0, 0, -.05)), V((0, 0, .05)), V((0, .28, .1)), V((0, .28, -.1)))], (s, 0, 0), '#120d0a', ao=False)
    chimney(P, 1.4, .2, 1.4, 3.0, .6); P.warp(lambda p: RZ(5) @ RX(-7) @ p)
    for i in range(9): q = V((rnd(-3.4, 3.4), rnd(.3, 1.2), rnd(-1.2, 1.2))); P.spike(q, q+V((0, -rnd(.8, 1.5), rnd(-.4, .4))), .09, ['#3a4526', '#6b5f30'], ao=False)
    build('sunken_house', P, ao=.9, lo=.4, budget=720, grade=lambda p, n, c: mix(c, '#33402a', .75*smooth(.8, -.3, p.y)))
def steel_cabinet():
    P = Part('SteelCabinet'); P.box((0, .5, 0), (1.3, 2.4, 1.0), ['#3d4a4a']*4+['#5d6c6a']*4); P.box((0, .5, -.52), (1.1, 2.1, .06), '#6d7c78'); P.torus((.25, .6, -.6), .16, .03, '#a08643', axis='z', n=8, m=3); P.box((-.2, 1.2, -.56), (.4, .2, .03), '#c9c2a6')
    for y in (-.1, .5, 1.1): P.box((-.58, y, -.55), (.1, .2, .1), IRON)
    P.warp(lambda p: RZ(16) @ RX(12) @ p); build('steel_cabinet', P, ao=.3, lo=.5, budget=160, grade=lambda p, n, c: mix(c, RUST, .5*max(0, nz(p, 2))))
def small_skerry():
    P = Part('SmallSkerry'); n = 7; R = lambda r, y: [V((cos(2*pi*i/n)*r*(1+rnd(-.2, .2)), y+rnd(-.1, .1), sin(2*pi*i/n)*r*(1+rnd(-.2, .2)))) for i in range(n)]; P.loft([R(1.7, -2.5), R(1.3, -.2), R(.8, .9), R(.25, 1.7)], [sh('#454b4b', f) for f in (.5, .6, 1.0, 1.25)], cap0=False, jit=.14); build('small_skerry', P, ao=.6, lo=.5, budget=50, grade=lambda p, n, c: mix(c, '#2f3a24', .6*smooth(.7, 0, p.y)))
def stone_faering():
    P = Part('StoneFaering')
    for j, k in enumerate((5, 4, 3, 2)):
        for i in range(k):
            for z in ((-.24, .24) if j < 2 else (0,)): boulder(P, (z, .1+.24*j, (i-(k-1)/2)*.42), (.2, .14, .2), '#74787a', seg=6, rings=3, wob=.05)
    build('stone_faering', P, ao=.3, lo=.45, budget=560)
def ice_wreck():     # master over vannflata, og isen som ikke smelter
    P = Part('IceWreck'); k = '#5f5a4c'
    for z, h, l in ((-6, 7.5, .5), (0, 9.5, .9), (5.5, 5.5, 1.4)):
        P.tube([(0, -3, z), (l*.4, h*.5, z+.1), (l, h, z+.3)], [.24, .19, .1], [sh(k, .6), k, sh(k, 1.1)], n=6)
        for f, w in ((.55, 2.6), (.85, 1.7)): 
            if h > 6: P.tube([(l*f-w, h*f-.3, z-.2), (l*f+w, h*f+.35, z-.2)], .08, k, n=4)
            if h > 6 and f < .8: P.grid([[V((l*f+x*w*.9, h*f+.12*x-.05-d*(1.3+.5*abs(sin(x*5))), z-.25-.3*d)) for x in (-1, -.5, 0, .4)] for d in (0, 1)], '#8a8c80', N_, both=True)
    P.rope((.9, 9.4, .3), (.5, 7.4, -5.7), .02, IRON, seg=3, sag=.4); P.rope((.9, 9.4, .3), (-2.6, -.3, 3), .02, IRON, seg=1); P.rope((.5, 7.4, -5.7), (2.2, -.3, -9), .02, IRON, seg=1)
    P.loft([[V((x*w, y, z)) for x, y in ((-1, .9), (-.7, -1.5), (.7, -1.5), (1, .9))] for z, w in ((-9.5, .1), (-7, 1.7), (-2, 2.5), (3, 2.4), (7.5, 1.6))], lambda p: mix(sh('#4f4b42', rnd(.7, 1.1)), '#2f3a30', smooth(.6, -.2, p.y)), closed=False, out=lambda p: V((p.x, 0, 0)), cap0=False, cap1=False); P.loft([[V((x*w*.96, y, z)) for x, y in ((-1, .9), (-.7, -1.5), (.7, -1.5), (1, .9))] for z, w in ((-9.4, .1), (-7, 1.7), (-2, 2.5), (3, 2.4), (7.5, 1.6))], '#26221d', closed=False, out=lambda p: V((-p.x, 0, 0)), cap0=False, cap1=False)
    for i in range(11): z = -5.6+rnd(-.3, .3)+1.05*i; x = rnd(-1.1, 1.1); s = rnd(1.0, 1.6); P.box((x, .45+rnd(0, .5), z), (s*1.1, s*.9, s*.9), ['#6f939c']*4+['#bcd3d6']*4, rot=RY(rnd(-15, 15)) @ RZ(rnd(-8, 8)))
    P.quad([V((-.35+x, .62+y, -7.35)) for x, y in ((0, 0), (.7, 0), (.75, .5), (0, .5))], N_, '#35525c', ao=False); build('ice_wreck', P, ao=.9, lo=.42, budget=560)
def timber_barge():
    P = Part('TimberBarge'); L, W = 13, 4.6; P.loft([[V((x*W/2*w, y, z)) for x, y in ((-1, 1.0), (-.92, -1.2), (.92, -1.2), (1, 1.0))] for z, w in ((-L/2, .8), (-L/2+1.5, 1), (L/2-1.5, 1), (L/2, .85))], lambda p: mix(sh('#5a4f40', rnd(.75, 1.1)), '#2f3a30', smooth(.4, -.2, p.y))); P.quad([(-W/2*.96, 1.01, -L/2+.6), (W/2*.96, 1.01, -L/2+.6), (W/2*.96, 1.01, L/2-.6), (-W/2*.96, 1.01, L/2-.6)], UP, '#6b604c')
    for j in range(3):
        for i in range(5-j): P.tube([(-1.5+.72*i+.36*j, 1.35+.6*j, -4.8+rnd(-.4, .4)), (-1.5+.72*i+.36*j, 1.35+.6*j, 2.2+rnd(-.4, .4))], .34, [sh('#6b5a42', rnd(.75, 1.15))]*2, n=7)
    P.box((0, 1.8, 4.4), (2.6, 1.7, 2.0), '#5a3a30', skip='d'); P.box((0, 2.7, 4.4), (3.0, .14, 2.4), IRON); win(P, (0, 1.95, 3.4), XU, N_, .9, .6, AMBER, trim='#a9a698'); win(P, (1.3, 1.95, 4.4), ZU, E_, .6, .6, AMBER, trim='#a9a698', nx=1); P.tube([(.8, 2.7, 4.8), (.8, 3.7, 4.8)], .1, IRON, n=5)
    P.warp(lambda p: RZ(-5) @ RX(3) @ p); build('timber_barge', P, ao=.7, lo=.42, budget=520)
def instruments():
    P = Part('Instruments'); br = '#a08643'
    for i, (x, z, h, r) in enumerate(((-.25, -.9, .5, .16), (.2, -.5, .7, .13), (-.2, .1, .45, .18), (.25, .5, .9, .14), (-.1, 1.0, .6, .16))):
        P.lathe((x, .15, z), [(.12, 0), (.05, .08), (.04, h)], br, n=6); q = V((x, .15+h+r*.7, z)); P.lathe(q, [(r, -.05), (r, .05)], br, n=9, axis='z'); P.quad([q+V((-sin(2*pi*k/9)*r*.85, cos(2*pi*k/9)*r*.85, -.06)) for k in range(9)], N_, '#dfe0d2', ao=False); P.bar(q-ZU*.07, q+V((0, r*.75, -.07)), .02, .01, '#7a2a22', up=ZU, ao=False)
    P.tube([(.0, .2, -1.3), (.0, 2.2, -1.3)], .03, br, n=5)
    for i in range(3): a = 2*pi*i/3; P.tube([(0, 2.2, -1.3), (cos(a)*.35, 2.2, -1.3+sin(a)*.35)], .015, br, n=3); P.blob((cos(a)*.38, 2.2, -1.3+sin(a)*.38), .08, br, seg=5, rings=3)
    build('instruments', P, ao=.15, lo=.55, budget=520, var=.06)
def blind_light():   # svart fyr som sender mørke
    P = Part('BlindLight'); n = 10; r = lambda y: 1.5+1.0*(1-y/11)**1.4; ys = [-2, 0, 2, 4, 6, 8, 10, 11]; P.lathe((0, 0, 0), [(r(max(0, y)), y) for y in ys], [sh('#26292c', f) for f in (.6, .7, 1.1, .8, 1.15, .9, 1.1, .8)], n=n, jit=.14)
    leaf(P, (0, .5, -r(1.4)*cos(pi/n)-.05), XU, N_, .9, 1.9, '#101214', '#3a3f42')
    for y, a in ((4, 0), (7.5, 0), (5.6, 2.2), (8.8, 4.0)): d = V((-sin(a), 0, -cos(a))); win(P, d*(r(y)*cos(pi/n)+.02)+UP*y, V((-d.z, 0, d.x)), d, .5, .8, None, nx=1, trim='#3a3f42')
    P.lathe((0, 11, 0), [(1.4, -.2), (2.3, .2), (2.3, .4), (1.1, .4), (1.1, 1.0)], '#1d2022', n=n, cap0=False, cap1=False)
    for i in range(n): a = 2*pi*(i+.5)/n; d = V((sin(a), 0, cos(a))); P.bar(d*1.08+UP*12, d*1.08+UP*13.8, .06, .07, '#3a3f42', up=d, skip_ends=True); P.tube([d*2.2+UP*11.4, d*2.2+UP*12.3], .025, '#3a3f42', n=3)
    P.lathe((0, 12.9, 0), [(.15, -.8), (.55, -.35), (.7, 0), (.55, .35), (.15, .8)], ['#050407', '#0a0810', '#120e1c', '#0a0810', '#050407'], n=n, mat=1, jit=0); P.lathe((0, 13.8, 0), [(1.4, 0), (1.2, .3), (.3, 1.3), (0, 1.5)], '#17191b', n=n)
    for i in range(10): a = i*.63; P.spike((cos(a)*1.5, 11.0, sin(a)*1.5), (cos(a)*1.75, 11.0-rnd(1, 3.2), sin(a)*1.75), .16, ['#08080a', '#17171a'], n=3, ao=False)
    build('blind_light', P, [('Beam', (0, 12.9, 0), None)], ao=1.0, lo=.4, budget=720)
def oarlock_oars():  # årene ligger for seg selv, så de kan ro uten noen
    P = Part('Oar', (0, 0, 0)); P.tube([(-1.0, .12, 0), (2.4, -.35, 0)], .035, '#a08c66', n=5); P.bar((2.3, -.33, 0), (3.1, -.45, 0), .2, .03, '#b0a07c', up=UP); build('lone_oar', P, ao=.05, lo=.7, budget=40)
def kelp_sea():      # tarestilker som bryter vannflata
    P = Part('KelpSea')
    for i in range(7):
        a = i*2.4; r = .5+.35*i; q = V((cos(a)*r, -1.5, sin(a)*r)); L = rnd(1.6, 3.0); d = V((cos(a*1.7), 0, sin(a*1.7))); k = mix('#7a6a28', '#b08a34', rnd(0, 1)); P.tube([q, q+UP*1.5, q+UP*(1.5+L*.6)+d*.3, q+UP*(1.5+L)+d*1.0], [.05, .06, .045, .02], [sh(k, .4), sh(k, .7), k, k], n=3, cap0=False)
        for j in range(3): b = q+UP*(1.6+L*.28*j)+d*.15*j; e = V((cos(a+j*2), -.1, sin(a+j*2))); w = e.cross(UP)*.14; P.quad([b-w*.3, b+e*.6-w, b+e*1.3-UP*.3, b+e*.6+w], UP, k, both=sh(k, .6), ao=False)
    build('kelp_sea', P, ao=.3, lo=.6, budget=230)
def sea_legs():
    P = Part('SeaLegs')
    for i in range(3):
        for z in (-2.9, 2.4): x = -3.1+3.1*i; P.tube([(x*1.1+rnd(-.2, .2), -7, z*1.1), (x, 1.2, z)], .13, sh(BOG, rnd(.7, 1.1)), n=5, cap0=False, cap1=False)
    build('sea_legs', P, ao=.3, lo=.6, budget=80, grade=pgrade)
def stone_step():
    P = Part('StoneStep'); P.loft([[V((x*1.6+rnd(-.08, .08), y, z*.42+rnd(-.04, .04))) for x, z in ((-1, -1), (-.3, -1.05), (.4, -1), (1, -.95), (1, 1), (0, 1), (-1, 1))] for y in (-.6, .1)], lambda p: sh('#74777a', rnd(.8, 1.1)), cap0=False, jit=.12); build('stone_step', P, ao=.2, lo=.6, ground=-.05, budget=30, grade=ggrade(hi=.3, amt=.4))
JOBS = {f.__name__: f for f in (signe_hut, memorial, smuggler, flense_deck, ice_cellar, barrack, long_grave, boot_row, tele_well, kneel_stone, hands, clay_camp, radio_shack, hulk_ribs, karthall, letter_door,
    sounding_tower, height_mark, rib_ring, rib_row, lantern_cairn, punch_hole, divider_leg, ribbon_birch, birch_leaf, flower_tuft, verse_stone, kelp_tall, survey_buoy, face_buoy, sunken_house, steel_cabinet,
    small_skerry, stone_faering, ice_wreck, timber_barge, instruments, blind_light, kelp_sea, sea_legs, stone_step)}
JOBS['lone_oar'] = oarlock_oars
