"""Redskap til havs og ting som hentes opp av vrak (teiner, trål, dregg, materialer, gjenferd av pynt)."""
from kit_props import *
from pr_buildings import N_, S_, E_, W_, XU, ZU
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def rust(a=.6, s=5, c='#8a4a2c'): return lambda p, n, k: mix(k, c, a*max(0, nz(p, s)+.15))
def done(name, P, b=260, **k): build(name, P, budget=b, ground=k.pop('ground', None), **dict(dict(ao=.2, lo=.5, var=.18, vs=5), **k))

# ---------------------------------------------------------------- redskap
@job
def pot_float():
    """Blåse med stang og filleflagg. Flagget peker mot +X."""
    P = Part('Float'); r = '#a5402a'; w = '#cfc7ad'
    P.lathe((0, 0, 0), [(.10, -.34), (.30, -.16), (.36, .06), (.28, .26), (.10, .36)], [sh('#3d4a35', .8), '#5a4a36', r, w, w], n=9)
    P.tube([(0, -.9, 0), (.02, .8, 0), (.07, 2.05, .02)], [.035, .03, .022], '#77694f', n=4)
    P.blob((0, -.92, 0), .09, '#2f3230', seg=5, rings=3)
    a = [[V((.07+x, y+.05*sin(x*9), .05*sin(x*8+1))) for x in (0, .22, .44, .62)] for y in (1.98, 1.72, 1.48)]
    a[1][3] += V((-.14, 0, 0))
    P.grid(a, lambda p: mix(r, w, .9 if 1.60 < p.y < 1.86 else .05), ('ref', (0, 0, 1)), both='#7a3324')
    P.torus((0, .10, 0), .37, .025, '#97845c', axis='y', n=9, m=3)
    done('pot_float', P, 260)
@job
def cod_end():
    """Trålposen, full. Henger etter opphenget i (0,0,0) og peker nedover."""
    P = Part('CodEnd'); prof = [(.10, 0), (.16, -.25), (.40, -.60), (.62, -1.05), (.66, -1.45), (.48, -1.82), (.14, -2.02)]
    fk = ['#8f9ea0', '#6f8178', '#a08c6c', '#5d6a6c', '#b3aa92']
    rings = []
    for r, y in prof: rings.append([V((sin(2*pi*i/11)*r*(1+rnd(-.09, .09)), y+rnd(-.03, .03), cos(2*pi*i/11)*r*(1+rnd(-.09, .09)))) for i in range(11)])
    P.loft(rings, [[mix(random.choice(fk), '#39443f', .35+.3*(j < 2)) for _ in range(11)] for j in range(len(prof))], jit=.18)
    for i in range(0, 11): P.tube([rings[j][(i+j//2) % 11]*1.02 for j in range(1, 6)], .012, '#6d5f45', n=3, cap0=False, cap1=False)
    for y, r in ((-.80, .53), (-1.25, .665), (-1.66, .60)): P.torus((0, y, 0), r, .016, '#6d5f45', axis='y', n=11, m=3)
    P.torus((0, -.12, 0), .14, .04, '#97845c', axis='y', n=8, m=4); P.rope((0, .3, 0), (0, -.1, 0), .03, '#97845c', seg=1)
    for i in range(7):   # fisk og kanskje noe annet som stikker ut
        a = rnd(0, 2*pi); y = rnd(-1.6, -.9); q = V((sin(a)*.6, y, cos(a)*.6)); d = V((sin(a), rnd(-.4, .3), cos(a))); P.spike(q, q+d*rnd(.12, .24), .06, random.choice(fk), n=4)
    done('cod_end', P, 520, vs=4)
@job
def trawl_door():
    P = Part('Door'); 
    for i in range(4): P.box((0, .18+.25*i, 0), (.07, .24, 1.35), weather('#6b5a44', .4))
    for z in (-.5, .5): P.box((.05, .55, z), (.04, 1.02, .10), '#3a3634')
    P.box((0, .03, 0), (.12, .08, 1.42), '#4a3f38')
    P.torus((.12, .62, .18), .12, .022, '#3a3634', axis='z', n=7, m=3); P.torus((.12, .62, -.12), .12, .022, '#3a3634', axis='z', n=7, m=3)
    done('trawl_door', P, 200, grade=rust(.5))
@job
def dregg():
    """Dregg med fire klør, opphenget i (0,0,0)."""
    P = Part('Dregg'); c = '#4a423c'
    P.torus((0, -.10, 0), .10, .025, c, axis='z', n=8, m=4); P.tube([(0, -.18, 0), (0, -1.0, 0)], [.045, .07], c, n=6)
    for i in range(4):
        a = i*pi/2+.4; d = V((sin(a), 0, cos(a))); q = V((0, -1.0, 0))
        P.tube([q, q+d*.22-UP*.10, q+d*.44+UP*.02, q+d*.52+UP*.26], [.05, .045, .035, .02], c, n=4); P.spike(q+d*.50+UP*.20, q+d*.44+UP*.42, .05, sh(c, 1.2), n=4)
    P.blob((0, -.98, 0), .11, sh(c, .9), seg=6, rings=3)
    done('dregg', P, 260, grade=rust(.55))
@job
def boat_winch():
    """Spill på akterdekket."""
    P = Part('Winch'); c = '#4b4a46'
    for x in (-.34, .34): P.box((x, .28, 0), (.07, .56, .46), c, taper=.75)
    P.lathe((-.30, .42, 0), [(.19, 0), (.19, .03), (.11, .05), (.11, .55), (.19, .57), (.19, .60)], [c, c, '#97845c', '#97845c', c, c], n=9, axis='x')
    P.torus((.42, .42, 0), .15, .02, '#77694f', axis='x', n=8, m=3); P.box((0, .03, 0), (.86, .06, .56), '#5f5646')
    done('boat_winch', P, 260, grade=rust(.4))

# ---------------------------------------------------------------- ting. Ligger langs z, så de vises fra sida på bildene.
@job
def it_planke():
    P = Part('Item')
    for y, z, x, r in ((0, 0, 0, 0), (.09, .06, .12, 3), (.18, -.07, -.05, -4)): P.box((x, y, z), (.30, .075, 1.75), weather('#94714a', .5), rot=RY(r), wob=.012)
    done('it_planke', P)
@job
def it_skrapjern():
    P = Part('Item'); c = '#54443a'
    P.box((0, .10, 0), (.5, .05, .62), c, rot=RX(14), wob=.06); P.tube([(-.1, .16, -.42), (.05, .30, .05), (0, .24, .45)], .06, sh(c, .8), n=6); P.torus((.05, .36, -.14), .20, .045, '#6b4a34', axis='x', n=8, m=4)
    P.bar((.1, .06, .48), (0, .55, .12), .07, .03, '#5f4a3c'); P.box((.05, .20, .30), (.2, .18, .2), sh(c, 1.1), rot=RY(24), wob=.03)
    done('it_skrapjern', P, 360, grade=rust(.9, 4, '#a05a30'))
@job
def it_messing():
    P = Part('Item'); c = '#b8923f'
    P.lathe((0, .22, -.15), [(.30, -.04), (.32, 0), (.32, .04), (.26, .06)], c, n=12, axis='x'); P.torus((.05, .22, -.15), .20, .025, '#e0c070', axis='x', n=12, m=4)
    P.lathe((0, .10, .34), [(.10, -.2), (.10, .1), (.16, .12), (.16, .2)], sh(c, .85), n=8, axis='x'); P.tube([(.05, .05, -.4), (.1, .10, .1), (.05, .42, .46)], .035, '#cda74f', n=6)
    for i in range(8): a = i*pi/4; P.box((.09, .22+cos(a)*.27, -.15+sin(a)*.27), (.05, .05, .05), '#8a6a2c')
    done('it_messing', P, 420, grade=rust(.4, 5, '#4c7a62'))
@job
def it_seilduk():
    P = Part('Item'); c = '#b9ab88'
    for i in range(5): P.box((rnd(-.02, .02), .05+.085*i, rnd(-.02, .02)), (.55, .08, .80-.03*i), sh(c, rnd(.82, 1.1)), wob=.02)
    for z in (-.2, .2): P.torus((0, .24, z), .30, .018, '#6d5f45', axis='z', n=8, m=3)
    done('it_seilduk', P)
@job
def it_kobbertraad():
    P = Part('Item'); 
    for i in range(6): P.torus((rnd(-.03, .03)+.03*i-.08, .34+rnd(-.015, .015), 0), .30-.012*(i % 3), .026, sh('#b86a3c', rnd(.8, 1.2)), axis='x', n=16, m=3)
    P.tube([(.1, .06, .1), (.12, .02, .42), (.1, .10, .62)], .024, '#c87a48', n=4)
    done('it_kobbertraad', P, 660, grade=rust(.5, 6, '#4f8a76'))
@job
def it_linse():
    P = Part('Item'); g = '#8fb5ad'
    for r0, r1, x, k in ((.0, .13, .10, 1.5), (.14, .22, .07, 1.25), (.23, .31, .05, 1.0), (.32, .40, .03, .8)):
        P.lathe((0, .46, 0), [(max(r0, .001), x), (r1, x-.03)] if r0 else [(0, x+.03), (r1, x)], sh(g, k), n=16, axis='x', cap0=False, cap1=False, out=(1, 0, 0), ao=False)
    P.lathe((0, .46, 0), [(.40, -.04), (.45, -.02), (.45, .05), (.40, .06)], '#a5823c', n=16, axis='x', cap1=False); P.box((0, .03, 0), (.24, .06, .5), '#7d6230')
    done('it_linse', P, 420)
@job
def it_hvalbein():
    P = Part('Item'); c = '#cfc6ad'
    P.tube([(0, .10, -.95), (.03, .22, -.4), (0, .24, .1), (0, .16, .6), (0, .05, .95)], [.09, .075, .07, .075, .05], c, n=6); P.blob((0, .11, -.98), (.12, .11, .10), c, seg=7, rings=4, wob=.1)
    P.blob((.12, .10, .15), (.14, .10, .16), sh(c, .9), seg=7, rings=4, wob=.1); P.box((.12, .14, .15), (.05, .16, .42), sh(c, .95), wob=.03)
    done('it_hvalbein', P)
@job
def it_dypblyet():
    P = Part('Item'); c = '#444b52'
    P.blob((0, .20, 0), (.30, .21, .42), c, seg=9, rings=5, wob=.10); P.torus((0, .42, 0), .09, .025, '#2a2e33', axis='x', n=8, m=4)
    for i in range(5): P.box((.27, .20, -.24+.12*i), (.03, .10 if i % 2 else .16, .015), '#8f9aa3')
    done('it_dypblyet', P)
@job
def it_ambra():
    P = Part('Item'); P.blob((0, .18, 0), (.26, .20, .36), '#8f8674', seg=9, rings=5, wob=.16); P.blob((.08, .10, .34), (.14, .11, .16), '#6b6353', seg=7, rings=4, wob=.18); done('it_ambra', P)
@job
def it_lommeur():
    P = Part('Item'); c = '#c0a04e'; P.lathe((0, .32, 0), [(.30, -.05), (.32, 0), (.30, .05)], c, n=16, axis='x'); P.lathe((.055, .32, 0), [(.25, 0), (.0, .005)], '#e6ddc2', n=16, axis='x', cap0=False, out=(1, 0, 0), ao=False)
    P.bar((.07, .32, 0), (.07, .50, .06), .02, .01, '#241f1c', up=XU); P.bar((.07, .32, 0), (.07, .26, -.13), .02, .01, '#241f1c', up=XU); P.torus((0, .70, 0), .07, .018, c, axis='x', n=8, m=4)
    P.tube([(0, .74, 0), (.05, .55, .42), (.05, .10, .45), (.05, .04, .1)], .015, sh(c, .8), n=3); done('it_lommeur', P, 320)
@job
def it_solvskilling():
    P = Part('Item'); c = '#a9adab'
    for x, y, z, r in ((0, .27, -.10, 0), (-.08, .2, .22, 20)):
        P.M = T((x, y, z)) @ RY(r); P.lathe((0, 0, 0), [(.25, -.025), (.27, 0), (.25, .025)], c, n=14, axis='x'); P.torus((.03, 0, 0), .21, .012, '#d5d8d4', axis='x', n=14, m=3); P.blob((.03, .02, 0), (.03, .12, .08), '#c9ccc8', seg=6, rings=4); P.bar((.05, .04, -.05), (.05, .04, .01), .02, .012, '#5a5e5e', up=XU)
    P.M = Matrix.Identity(4); done('it_solvskilling', P, 420)
@job
def it_tinnknapp():
    P = Part('Item'); c = '#8c9191'; P.lathe((0, .26, 0), [(.24, -.03), (.26, 0), (.20, .05), (.0, .08)], c, n=14, axis='x'); P.torus((.06, .26, 0), .16, .015, '#b8bcba', axis='x', n=12, m=3)
    P.tube([(.09, .16, 0), (.09, .37, 0)], .016, '#b8bcba', n=4); P.torus((.09, .20, 0), .06, .014, '#b8bcba', axis='x', n=8, m=3); done('it_tinnknapp', P)
@job
def it_skipsklokke():
    P = Part('Item'); c = '#a8853a'; P.lathe((0, 0, 0), [(.36, 0), (.35, .05), (.26, .20), (.21, .42), (.12, .52), (.05, .56)], [sh(c, 1.2), c, c, sh(c, .9), c, c], n=14); P.torus((0, .62, 0), .07, .025, c, axis='x', n=8, m=4)
    P.blob((0, -.02, 0), .07, '#3a3634', seg=6, rings=3); done('it_skipsklokke', P, 260, grade=rust(.5, 5, '#4c7a62'))
@job
def it_sekstant():
    P = Part('Item'); c = '#b8923f'
    A = [V((0, .60-.52*cos(t), .52*sin(t))) for t in [math.radians(-38+76*i/8) for i in range(9)]]; P.tube(A, .028, c, n=4); 
    for e in (A[0], A[-1]): P.tube([(0, .62, 0), e], .024, c, n=4)
    P.bar((.03, .64, 0), (.05, .06, .20), .05, .02, '#d8b560', up=XU); P.tube([(.06, .42, -.30), (.08, .44, .06)], [.045, .06], '#5a4a34', n=7); P.box((.04, .62, 0), (.03, .10, .12), '#8fb5ad'); done('it_sekstant', P, 320, grade=rust(.35, 5, '#4c7a62'))
@job
def it_glasskule():
    P = Part('Item'); P.blob((0, .30, 0), .28, lambda p: mix('#3f7a62', '#a6d6b8', smooth(.1, .55, p.y)), seg=12, rings=8, ao=False)
    for ax in 'xyz': P.torus((0, .30, 0), .285, .016, '#7d6b4a', axis=ax, n=12, m=3)
    P.blob((.15, .32, .05), (.10, .06, .12), '#d9e8df', seg=6, rings=3); done('it_glasskule', P, 460)
@job
def it_blyfigur():
    P = Part('Item'); c = '#5a6066'; P.loft([[V((0, .16, -.52))], [V((-.10, .22, -.25)), V((0, .02, -.25)), V((.10, .22, -.25))], [V((-.13, .20, .1)), V((0, 0, .1)), V((.13, .20, .1))], [V((-.09, .24, .42)), V((0, .06, .42)), V((.09, .24, .42))]], c)
    P.lathe((0, .18, .02), [(.08, 0), (.09, .14), (.05, .25)], sh(c, 1.15), n=6); P.blob((0, .49, .02), .065, sh(c, 1.25), seg=7, rings=4); P.tube([(0, .36, .02), (.08, .26, -.16)], .025, c, n=4); done('it_blyfigur', P)
@job
def it_kompass_syd():
    P = Part('Item'); c = '#a8853a'; P.M = T((0, .30, 0)) @ RZ(-28); P.lathe((0, 0, 0), [(.30, -.06), (.33, 0), (.33, .05), (.28, .06)], c, n=14, axis='x'); P.lathe((.05, 0, 0), [(.27, 0), (.0, .004)], '#ded4b8', n=14, axis='x', cap0=False, out=(1, 0, 0), ao=False)
    for i in range(7): a = 2*pi*(i+.5)/7; P.bar((.07, 0, 0), (.07, .22*cos(a), .22*sin(a)), .03, .008, '#a5351c' if i == 3 else '#241f1c', up=XU, w2=.005)
    P.M = Matrix.Identity(4); done('it_kompass_syd', P, 320)
