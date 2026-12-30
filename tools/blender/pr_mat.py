"""Rettene og råvarene i data/mat.json. Brukes bare til å lage bilder (tools/bilder_bok.sh), modellene følger ikke med spillet."""
from kit_props import *
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def done(P, **k): build(sys_name[0], P, ground=None, **dict(dict(ao=.15, lo=.45, var=.16, vs=5), **k))
sys_name = ['']
E_, BL = '#a9a793', '#2f4a63'
def bowl(P, soup, x=0, z=0, s=1):
    P.lathe((x, 0, z), [(.32*s, 0), (.36*s, .03), (.62*s, .22), (.74*s, .40), (.77*s, .42), (.73*s, .41), (.66*s, .32)], [E_, E_, E_, E_, BL, BL, sh(E_, .8)], n=22, cap1=False); P.lathe((x, .30, z), [(.66*s, 0), (.66*s, .015), (0, .02)], [sh(soup, .8), soup, sh(soup, 1.1)], n=22)
def plate(P, c=E_): P.lathe((0, 0, 0), [(.45, 0), (.55, .02), (.92, .09), (.95, .10), (.90, .10), (.62, .05), (0, .045)], [c, c, c, BL, BL, c, sh(c, 1.05)], n=26)
def board(P): P.box((0, .04, 0), (1.9, .08, 1.05), '#6d4f34'); [P.box((0, .083, z), (1.86, .004, .012), '#4a3423') for z in (-.25, .05, .3)]
def pot(P, x, z, y=.12, r=.13, c='#b09a5c'): P.blob((x, y, z), (r*1.2, r*.85, r), lambda p: mix(c, '#7d6636', .5+nz(p, 9)), seg=9, rings=6, wob=.05)
def whole(P, x, z, y, l, c, c2='#b5ab90', a=0, w=.16):
    o = P.M; P.M = o @ T((x, y, z)) @ RY(a); R = [[V((l*t, w*f*(cos(2*pi*i/9)), w*f*.62*sin(2*pi*i/9))) for i in range(9)] for t, f in ((-.5, .2), (-.42, .7), (-.25, 1), (0, .95), (.25, .55), (.38, .22), (.42, .2))]
    q = lambda p: mix(c2, c, smooth(-.3, .5, (P.M.inverted() @ p).z*-6+nz(p, 6)*.6)) if False else mix(c, c2, .35+.6*nz(p, 5)); P.loft(R, q); P.quad([V((l*.40, 0, 0)), V((l*.56, .02, -.6*w*1.6)), V((l*.52, .02, 0)), V((l*.56, .02, .6*w*1.6))], UP, c, both=True); P.blob((-l*.40, w*.42, w*.28), .022, '#d8d0b8', seg=6, rings=4); P.blob((-l*.40, w*.47, w*.30), .012, '#141110', seg=5, rings=3)
    for i in range(4): P.bar((l*(-.2+.12*i), w*.93-.028*i, -.04), (l*(-.17+.12*i), w*.9-.028*i, .05), .012, .012, '#3a2a1e')
    P.M = o
def chunk(P, x, y, z, s=.13, c='#c9c0a6'): P.box((x, y, z), (s*1.5, s*.7, s), lambda p: mix(c, '#8f7a58', max(0, nz(p, 12))), rot=RY(rnd(0, 180)), wob=s*.12)
def dots(P, y, r, c, n=14, s=.018):
    for _ in range(n): a, q = rnd(0, 6.28), r*rnd(0, 1)**.5; P.blob((cos(a)*q, y, sin(a)*q), (s*1.4, s*.5, s), c, seg=5, rings=3)
@job
def mat_fiskesuppe():
    P = Part('M'); bowl(P, '#b8a676'); [chunk(P, *q) for q in ((-.2, .34, .1), (.2, .34, -.15), (.05, .34, .3))]; [pot(P, x, z, .33, .10) for x, z in ((-.3, -.25), (.35, .15), (0, -.02))]; dots(P, .335, .55, '#48552f', 22); done(P)
@job
def mat_torsk_potet():
    P = Part('M'); plate(P); [chunk(P, x, .13, z, .2) for x, z in ((-.35, .1), (-.15, -.15), (-.12, .28))]; [pot(P, x, z, .15, .15) for x, z in ((.3, -.2), (.45, .12), (.18, .2), (.36, .38))]; dots(P, .07, .7, '#48552f', 10); done(P)
@job
def mat_fiskekaker():
    P = Part('M'); plate(P); [P.lathe((x, y, z), [(.17, 0), (.22, .04), (.20, .09), (.08, .11)], ['#5a3a22', '#8a5c34', '#9c6f40', '#7a4d2a'], n=11) for x, y, z in ((-.35, .06, .05), (.08, .06, -.28), (.12, .06, .26), (.48, .06, .02), (.05, .17, .0))]; done(P)
@job
def mat_stekt_sild():
    P = Part('M'); plate(P); [whole(P, 0, z, .14, 1.15, '#8a6236', '#b08a52', a, .13) for z, a in ((-.28, 6), (.02, -4), (.32, 3))]; done(P)
@job
def mat_makrell():
    P = Part('M'); P.lathe((0, 0, 0), [(.70, 0), (.80, .14), (.77, .14), (.68, .03), (0, .03)], ['#262322', '#3a3533', '#1a1817', '#1a1817', '#23201e'], n=24); P.bar((.78, .12, 0), (1.55, .2, 0), .12, .05, '#2c2826'); [whole(P, 0, z, .13, 1.2, '#3d5a5c', '#a99c74', a, .14) for z, a in ((-.22, 5), (.2, -5))]; P.blob((.2, .1, .45), (.14, .05, .1), '#c9a545', seg=8, rings=4); done(P)
@job
def mat_orret():
    P = Part('M'); plate(P); whole(P, 0, -.05, .17, 1.5, '#9a6a56', '#c2a184', 4, .22); P.box((-.05, .36, -.03), (.16, .07, .12), '#d0ae54', rot=RY(20)); pot(P, -.2, .5, .13, .12); pot(P, .15, .55, .13, .12); done(P)
def claw(P, a, b, r, c): P.tube([a, V(a).lerp(V(b), .5)+UP*.06, b], [r*.6, r, r*.7], c, n=6); d = (V(b)-V(a)).normalized(); e = V((-d.z, 0, d.x)); [P.spike(V(b)+e*s*r*.5, V(b)+d*r*2.2+e*s*r*.15, r*.5, sh(c, .7), n=5) for s in (-1, 1)]
@job
def mat_krabbe():
    P = Part('M'); plate(P); c = '#a5502e'; P.blob((0, .17, 0), (.42, .14, .28), lambda p: mix(c, '#7a3520', .5+nz(p, 6)), seg=13, rings=6)
    for s in (-1, 1):
        claw(P, (s*.34, .16, .16), (s*.52, .16, .46), .12, c); [P.tube([(s*.36, .15, .05-.12*i), (s*.62, .24, -.02-.17*i), (s*.78, .09, -.05-.2*i)], [.035, .03, .012], c, n=5) for i in range(3)]
    done(P)
@job
def mat_rokt_aal():
    P = Part('M'); board(P); [P.tube([(-.8, .14, z), (-.3, .14, z+.10*s), (.2, .14, z-.08*s), (.75, .13, z+.04)], [.05, .10, .09, .015], lambda p: mix('#4a2f1a', '#96682f', .5+nz(p, 7)), n=8) for z, s in ((-.25, 1), (.02, -1))]; [P.lathe((-.5+.22*i, .09, .36), [(.09, 0), (.09, .05), (.05, .055)], ['#4a2f1a', '#4a2f1a', '#c2a07a'], n=10) for i in range(5)]; done(P)
@job
def mat_blekksprut():
    P = Part('M'); bowl(P, '#141216')
    for i in range(7): a = i*.9; P.tube([(cos(a)*.1, .34, sin(a)*.1), (cos(a+.3)*.3, .40, sin(a+.3)*.3), (cos(a+.7)*.46, .36, sin(a+.7)*.46), (cos(a+1.0)*.40, .35, sin(a+1)*.40)], [.07, .055, .035, .012], lambda p: mix('#6d3f4a', '#2a1a22', .5+nz(p, 8)), n=6)
    done(P)
@job
def mat_tran():
    P = Part('M'); P.lathe((0, 0, 0), [(.26, 0), (.28, .03), (.28, .62), (.24, .72), (.10, .82), (.10, .98), (.12, .99), (.12, 1.04)], ['#7d6a26', '#7d6a26', '#a5862c', '#a5862c', '#54603f', '#54603f', '#6d5a34', '#6d5a34'], n=16); P.box((0, .36, .275), (.30, .26, .02), '#b9ab86'); P.bar((.55, .05, .5), (1.0, .07, .1), .05, .02, '#8f8f88'); P.blob((.50, .05, .55), (.15, .035, .11), '#8f8f88', seg=10, rings=4); P.blob((.50, .075, .55), (.12, .02, .085), '#c2982e', seg=10, rings=3); done(P)
@job
def mat_hummer():
    P = Part('M'); plate(P); c = lambda p: mix('#a33b26', '#6d2318', .5+nz(p, 7)); P.tube([(0, .16, .15), (0, .2, -.05), (0, .18, -.25)], [.13, .15, .06], c, n=8); [P.lathe((0, .16-.006*i, .2+.1*i), [(.14-.012*i, 0), (.12-.012*i, .09)], c, n=8, axis='z') for i in range(5)]
    for i in range(-2, 3): P.quad([V((0, .10, .70)), V((i*.09-.05, .09, .92)), V((i*.09+.05, .09, .92))], UP, '#8f3322', both=True)
    for s in (-1, 1): claw(P, (s*.12, .16, -.15), (s*.42, .16, -.5), .13, '#a33b26'); P.tube([(s*.05, .2, -.28), (s*.3, .34, -.75), (s*.6, .2, -.95)], .008, '#8f3322', n=3)
    P.box((.55, .11, .35), (.18, .08, .13), '#d0ae54', rot=RY(15)); done(P)
@job
def mat_kveite():
    P = Part('M'); P.box((0, .10, 0), (1.9, .06, 1.1), '#2c2826'); [P.bar(a, b, .05, .14, '#3a3533') for a, b in (((-.95, .16, -.55), (.95, .16, -.55)), ((-.95, .16, .55), (.95, .16, .55)), ((-.95, .16, -.55), (-.95, .16, .55)), ((.95, .16, -.55), (.95, .16, .55)))]; [P.box((x, .22, z), (.42, .16, .36), lambda p: mix('#d3c9ac', '#a5763c', max(0, smooth(.22, .32, p.y)+nz(p, 8))), rot=RY(rnd(-8, 8)), wob=.03) for x in (-.5, .02, .52) for z in (-.24, .22)]; [P.torus((rnd(-.8, .8), .32, rnd(-.4, .4)), .07, .014, '#c9b98a', axis='y', n=10, m=3) for _ in range(9)]; done(P)
@job
def mat_ulkesuppe():
    P = Part('M'); bowl(P, '#6d6a3f'); whole(P, -.05, 0, .36, .8, '#4a4630', '#7a6c46', 20, .17); [pot(P, x, z, .33, .09) for x, z in ((-.35, .3), (.4, -.2), (.3, .32))]; dots(P, .335, .55, '#2f3a22', 16); done(P)
@job
def mat_oynesuppe():
    P = Part('M'); bowl(P, '#5f7a58')
    for x, z, r in ((-.25, .1, .12), (.12, -.2, .15), (.28, .2, .10), (-.08, .36, .08), (-.32, -.25, .08), (.45, -.08, .07)): P.blob((x, .34, z), r, '#c4c4a6', seg=12, rings=8); d = V((-x*.3+.35, .75, .25-z*.3)).normalized(); P.blob(V((x, .34, z))+d*r*.80, r*.48, '#7fae7a', seg=9, rings=5); P.blob(V((x, .34, z))+d*r*1.08, r*.26, '#0c100c', seg=7, rings=4)
    done(P)
@job
def mat_talltorsk():
    P = Part('M'); plate(P)
    for i in range(7): a = -.9+i*.42; P.lathe((sin(a)*.5, .06, -cos(a)*.42+.12), [(.15-.012*i, 0), (.15-.012*i, .09), (.13-.012*i, .10)], ['#6d6a50', '#6d6a50', '#c9c0a6'], n=11); [P.bar((sin(a)*.5-.07+.035*j, .163, -cos(a)*.42+.06), (sin(a)*.5-.07+.035*j, .163, -cos(a)*.42+.15), .012, .008, '#4a1c18') for j in range(i % 5+1)]
    pot(P, -.1, .3, .15, .13); pot(P, .22, .32, .15, .12); done(P)
@job
def mat_ingenting():
    P = Part('M'); P.lathe((0, 0, 0), [(.70, 0), (.80, .14), (.77, .14), (.68, .03), (0, .03)], ['#262322', '#3a3533', '#1a1817', '#1a1817', '#0a090a'], n=24); P.bar((.78, .12, 0), (1.55, .2, 0), .12, .05, '#2c2826'); P.lathe((0, .032, 0), [(.42, 0), (.40, .008), (0, .008)], ['#b08a32', '#c9a545', '#c9a545'], n=17); P.lathe((-.03, .042, .02), [(.27, 0), (.26, .004), (0, .004)], '#050406', n=13); done(P)
@job
def potet(): P = Part('M'); [pot(P, x, z, y, r) for x, y, z, r in ((-.3, .2, 0, .26), (.28, .18, .1, .23), (0, .45, 0, .22))]; done(P)
@job
def lok():
    P = Part('M')
    for x, z, s in ((-.25, 0, 1), (.3, .12, .85)): P.lathe((x, 0, z), [(.05*s, 0), (.22*s, .06*s), (.29*s, .2*s), (.22*s, .36*s), (.07*s, .46*s), (.03*s, .62*s)], ['#7a5a34', '#9c6a32', '#b07a38', '#9c6a32', '#8a6a42', '#6d5a3a'], n=11, jit=.14)
    done(P)
@job
def smor(): P = Part('M'); P.box((0, .04, 0), (1.1, .03, .75), '#a89c80', rot=RY(8)); P.box((0, .20, 0), (.72, .30, .42), '#cdac58'); P.box((.42, .13, .05), (.05, .15, .40), '#dcc27a', rot=RZ(-30)); done(P)
@job
def mel(): P = Part('M'); P.loft([[V((sin(2*pi*i/9)*r*1.15, y, cos(2*pi*i/9)*r)) for i in range(9)] for r, y in ((.30, 0), (.36, .12), (.34, .5), (.24, .68), (.10, .74), (.17, .88))], lambda p: mix('#a8987a', '#7d6c50', .5+nz(p, 6))); P.torus((0, .74, 0), .11, .025, '#4a3a28', axis='y', n=9, m=4); P.blob((.45, .02, .3), (.25, .05, .18), '#c9bfa6', seg=9, rings=4); done(P)
