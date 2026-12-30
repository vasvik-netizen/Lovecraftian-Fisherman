"""Pynt til båten (data/pynt.json). Origo er plassen den settes på, se BoatDecor.SPOT. x styrbord, y opp, -z framover."""
from kit_props import *
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def done(name, P, b=420, **k): build(name, P, budget=b, ground=None, **dict(dict(ao=.12, lo=.5, var=.16, vs=7), **k))
def cloth(P, w, h, nx, ny, c, y0, amp=.05, taper=0):
    """Tøy som henger bakover (+z) fra ei stang i origo."""
    R = [[V((amp*sin(i*1.5+j*.5)*(i/nx), y0-h*j/ny-(taper*(i/nx)*(.5-j/ny))*h*-1-.05*(i/nx), w*i/nx)) for i in range(nx+1)] for j in range(ny+1)]
    P.grid(R, c, ('ref', (1, 0, 0)), both='#4a2620')
@job
def pynt_vimpel():
    P = Part('Pynt'); P.tube([(0, 0, 0), (0, .62, 0)], [.018, .012], '#7d6a4c', n=5); P.blob((0, .63, 0), .03, '#c9a552', seg=6, rings=4)
    cloth(P, 1.35, .30, 7, 2, lambda p: mix('#97382c', '#5a1f1c', .5+nz(p, 6)), .58, taper=.92); done('pynt_vimpel', P)
@job
def pynt_flagg():
    P = Part('Pynt'); P.tube([(0, 0, 0), (0, 1.05, .30)], [.022, .014], '#8a7352', n=5); P.blob((0, 1.07, .305), .03, '#c9a552', seg=6, rings=4)
    r, w, b = '#8f3a30', '#b9ae98', '#2f3d55'
    def c(p):
        z, y = p.z-.27, 1.02-p.y-.05*(p.z-.27)
        if .29 < z < .37 or .21 < y < .28: return b
        return r
    nz_ = [0, .25, .295, .365, .41, .62, .85]; ny = [0, .16, .205, .275, .32, .49]
    for i in range(len(nz_)-1):
        for j in range(len(ny)-1):
            k = b if i == 2 or j == 2 else (w if i in (1, 3) or j in (1, 3) else r)
            f = lambda a, y: V((.05*sin(a*9), 1.02-y-.10*a*a, .28+a))
            P.quad([f(nz_[i], ny[j]), f(nz_[i+1], ny[j]), f(nz_[i+1], ny[j+1]), f(nz_[i], ny[j+1])], (1, 0, 0), sh(k, rnd(.82, 1.1)), both=True)
    done('pynt_flagg', P)
@job
def pynt_verhane():
    P = Part('Pynt'); g = '#5f8676'; k = '#8a6a3c'; P.tube([(0, 0, 0), (0, .42, 0)], .014, '#3b3a38', n=5)
    for a, b in (((-.2, .2, 0), (.2, .2, 0)), ((0, .2, -.2), (0, .2, .2))): P.bar(a, b, .018, .018, '#3b3a38')
    P.blob((0, .30, 0), .04, k, seg=6, rings=4)
    pts = [(-.34, .52), (-.40, .58), (-.33, .62), (-.30, .70), (-.24, .72), (-.17, .62), (-.05, .53), (.08, .56), (.16, .72), (.30, .80), (.38, .70), (.30, .66), (.34, .56), (.22, .56), (.18, .46), (.05, .42), (-.12, .42), (-.24, .48)]
    for s in (-1, 1): P.add([V((s*.012, y, z)) for z, y in pts], [tuple(range(len(pts)))], lambda p: mix(g, k, .3+nz(p, 6)), out=(s, 0, 0))
    for i in range(3): P.spike((0, .70, -.27+.035*i), (0, .77, -.29+.045*i), .016, '#8f3a30', n=4)
    done('pynt_verhane', P)
def fisk(P, o, l, c, up=0):
    P.loft([[o+V((sin(2*pi*i/6)*l*.055*f, cos(2*pi*i/6)*l*.13*f+up*z, l*z)) for i in range(6)] for z, f in ((-.5, .15), (-.38, .7), (-.15, 1), (.12, .8), (.34, .3), (.40, .2))], c)
    for s in (-1, 1): P.quad([o+V((0, up*.38, l*.38)), o+V((0, s*l*.17+up*.55, l*.56)), o+V((0, s*l*.02+up*.5, l*.47))], (1, .3, .4), c, both=True)
@job
def pynt_gullsild():
    P = Part('Pynt'); P.tube([(0, 0, 0), (0, .30, 0)], .014, '#3b3a38', n=5); fisk(P, V((0, .40, 0)), .62, lambda p: mix('#d3a648', '#8f6a26', .5+nz(p, 14)))
    P.quad([V((0, .47, -.02)), V((0, .56, .08)), V((0, .46, .12))], (1, .3, .4), '#b8862f', both=True); done('pynt_gullsild', P)
@job
def pynt_havfrue():
    P = Part('Pynt'); w = '#a08a66'; tail = '#4c6b5f'; h = '#7d5a34'
    ax = [(0, -.62, .30), (0, -.42, .06), (0, -.18, -.10), (0, .06, -.18), (0, .24, -.22), (0, .33, -.23)]; rd = [.04, .10, .15, .115, .15, .055]
    P.tube(ax, rd, [sh(tail, .7), tail, sh(tail, 1.15), mix(tail, w, .5), w, w], n=8)
    P.blob((0, .45, -.26), (.085, .115, .095), w, seg=8, rings=6); P.blob((0, .46, -.215), (.105, .125, .095), h, seg=8, rings=5)
    P.tube([(0, .45, -.17), (.03, .28, -.06), (-.02, .05, .02), (.02, -.12, .06)], [.09, .085, .06, .02], h, n=6)
    for s in (-1, 1):
        P.tube([(s*.14, .24, -.21), (s*.24, .06, -.12), (s*.20, -.14, .02)], [.045, .038, .028], w, n=5)
        P.quad([V((0, -.58, .28)), V((s*.24, -.78, .34)), V((s*.10, -.62, .40))], (1, .3, .4), tail, both=True)
        P.blob((s*.055, .20, -.33), .05, w, seg=6, rings=4)
    P.bar((0, -.2, .02), (0, .2, .06), .10, .12, '#4a3b2c'); done('pynt_havfrue', P, 700, grade=lambda p, n, c: mix(c, '#4a4038', max(0, nz(p, 9)+.1)))
@job
def pynt_hvalkjeve():
    P = Part('Pynt'); b = '#b9ad90'
    for s in (-1, 1):
        q = [V((s*(.10+.52*t), -.06-.30*t*t, -.02+1.18*t)) for t in (0, .2, .4, .6, .8, 1)]; P.tube(q, [.03, .05, .055, .055, .045, .03], [sh(b, rnd(.75, 1)) for _ in q], n=6)
        for i in range(10):
            t = .06+i*.09; o = V((s*(.10+.52*t), -.03-.30*t*t, -.02+1.18*t)); P.spike(o, o+V((s*.05, .13, -.02)), .026, sh('#cfc5a8', rnd(.85, 1.05)), n=5)
    done('pynt_hvalkjeve', P, 700)
@job
def pynt_haikjeft():
    P = Part('Pynt'); b = '#b4a78a'; g = '#7a4a40'
    for k, y0, h in ((1, .30, .20), (-1, .16, -.17)):
        q = [V((.36*cos(a), y0+h*sin(a), -.10*sin(a))) for a in [pi*i/9 for i in range(10)]]; P.tube(q, [.022]+[.04]*8+[.022], [sh(b, rnd(.8, 1.05)) for _ in q], n=5); P.tube([p*.94+V((0, y0*.06, -.02)) for p in q], .022, g, n=4)
        for i in range(1, 18):
            a = pi*i/18; o = V((.33*cos(a), y0+h*.86*sin(a), -.10*sin(a)-.015)); P.spike(o, o+V((-.035*cos(a), -k*.085, -.01)), .018, '#d8d0b8', n=4)
    for s in (-1, 1): P.rope((s*.36, .23, 0), (s*.42, 0, .05), .01, '#6d5a3f', seg=2)
    done('pynt_haikjeft', P, 900)
@job
def pynt_garnkuler():
    P = Part('Pynt'); n_ = '#7a6a4c'
    for x, y, z, r, c in ((-.42, .13, .02, .13, '#4f7a62'), (-.14, .15, -.02, .15, '#3f6b66'), (.17, .125, .03, .125, '#6f8a56'), (.42, .11, -.01, .11, '#46727a'), (.02, .33, .02, .10, '#557f66')):
        P.blob((x, y, z), r, lambda p, c=c, y=y: mix(c, '#b9d0b0', .55*smooth(.03, .14, p.y-y)), seg=9, rings=6)
        for a in range(3): P.torus((x, y, z), r*1.03, .008, n_, axis='xyz'[a], n=10, m=3)
    P.rope((-.6, .02, 0), (.58, .02, 0), .014, n_, sag=.02); done('pynt_garnkuler', P, 1000)
@job
def pynt_gevir():
    P = Part('Pynt'); b = '#8f7a5a'; P.box((.02, .02, 0), (.04, .20, .15), '#4a3424'); P.blob((.06, .05, 0), (.05, .07, .05), '#a89a7c', seg=7, rings=4)
    for s in (-1, 1):
        q = [V((.08, .09, s*.03)), V((.13, .13, s*.16)), V((.15, .24, s*.29)), V((.13, .40, s*.34)), V((.10, .54, s*.29))]; P.tube(q, [.024, .022, .019, .015, .006], [sh(b, f) for f in (.7, .85, 1, 1.15, 1.3)], n=6)
        for i, d in ((1, (.10, .11, s*-.01)), (2, (.05, .02, s*.14)), (3, (.03, .08, s*.13)), (3, (.03, .13, s*-.09))): P.spike(q[i], q[i]+V(d), .013, sh(b, 1.15), n=5)
    done('pynt_gevir', P)
@job
def pynt_hestesko():
    P = Part('Pynt'); q = [(.02, .02+.10*cos(a)*-1, .085*sin(a)) for a in [-2.45+4.9*i/11 for i in range(12)]]
    P.tube(q, .019, [sh('#5a4338', rnd(.7, 1.3)) for _ in q], n=5)
    for i in (1, 3, 5, 7, 9): P.blob(V(q[i])+V((.018, 0, 0)), .008, '#2a2523', seg=4, rings=3)
    done('pynt_hestesko', P)
@job
def pynt_madonna():
    P = Part('Pynt'); b, w = '#3f5870', '#b9ae98'; P.lathe((0, 0, 0), [(.045, 0), (.048, .015), (.036, .02), (.040, .05), (.030, .12), (.026, .15), (.012, .165)], ['#7a6a4c', '#7a6a4c', b, sh(b, .8), b, b, w], n=8)
    P.blob((0, .185, -.002), (.018, .022, .018), '#c9a98a', seg=7, rings=5); P.blob((0, .19, .008), (.026, .032, .022), b, seg=7, rings=5)
    P.tube([(-.028, .13, -.012), (0, .11, -.036), (.028, .13, -.012)], .009, b, n=4); P.torus((0, .20, .012), .036, .003, '#c9a552', axis='z', n=10, m=3); done('pynt_madonna', P)
@job
def pynt_uggle():
    P = Part('Pynt'); c = '#6d4f34'; P.lathe((0, 0, 0), [(.04, 0), (.042, .02), (.034, .025), (.052, .07), (.050, .11), (.044, .13), (.050, .16), (.036, .19)], [sh(c, f) for f in (.6, .7, .9, 1.1, 1, .8, 1.15, 1)], n=8)
    for s in (-1, 1): P.spike((s*.03, .175, 0), (s*.038, .225, 0), .014, c, n=4); P.blob((s*.02, .155, -.043), (.017, .017, .008), '#c9a552', seg=8, rings=3); P.blob((s*.02, .155, -.050), .007, '#141110', seg=6, rings=3)
    P.spike((0, .145, -.045), (0, .125, -.06), .008, '#2e2620', n=4)
    for j in range(3):
        for i in range(-1, 2): P.blob((i*.022, .06+.022*j, -.050), (.011, .013, .006), sh(c, 1.45), seg=5, rings=3)
    done('pynt_uggle', P, 600)
@job
def pynt_kopp():
    P = Part('Pynt'); w = '#aeb0a0'; P.lathe((0, 0, 0), [(.036, 0), (.040, .01), (.042, .07), (.044, .075), (.038, .072), (.036, .058), (0, .058)], [w, w, w, '#2f4a63', '#2f4a63', '#2a1a12', '#1e120c'], n=10)
    P.torus((.052, .04, 0), .020, .006, '#2f4a63', axis='z', n=8, m=4); P.blob((-.03, .03, -.028), (.012, .010, .006), '#26211f', seg=5, rings=3); done('pynt_kopp', P)
@job
def pynt_lysestake():
    P = Part('Pynt'); m = '#8a6a34'; P.lathe((0, 0, 0), [(.050, 0), (.052, .012), (.014, .02), (.012, .05), (.022, .06), (.012, .07), (.020, .085), (.020, .095)], [sh(m, f) for f in (.7, 1.1, .8, 1, 1.3, .9, 1.2, .8)], n=9)
    P.lathe((0, .09, 0), [(.013, 0), (.014, .03), (.012, .062), (0, .06)], '#c9bd9c', n=7); P.blob((0, .172, 0), (.007, .018, .007), '#ffc46b', mat=1, seg=6, rings=4); done('pynt_lysestake', P)
@job
def pynt_glass():
    P = Part('Pynt'); g = '#3f5a50'; P.lathe((0, 0, 0), [(.045, 0), (.050, .01), (.050, .115), (.036, .13)], [sh(g, .7), g, mix(g, '#8aa58c', .4), '#8aa58c'], n=9); P.lathe((0, .128, 0), [(.040, 0), (.040, .022), (.030, .028)], '#6d5a34', n=9)
    P.blob((0, .062, -.036), (.026, .026, .019), '#b9c8a4', seg=9, rings=6); P.blob((0, .062, -.054), (.012, .013, .005), '#9fce9a', mat=1, seg=7, rings=3); P.blob((0, .062, -.0585), (.003, .009, .003), '#0c100c', seg=5, rings=3); done('pynt_glass', P)
@job
def pynt_lanterne():
    P = Part('Pynt'); P.tube([(0, 0, 0), (0, .42, .04), (0, .52, .16)], [.022, .018, .014], '#3b3a38', n=5); lantern(P, V((0, .26, .18)), 1.1); done('pynt_lanterne', P)
