from kit_props import *
N_, S_, E_, W_, XU, ZU = V((0, 0, -1)), V((0, 0, 1)), V((1, 0, 0)), V((-1, 0, 0)), V((1, 0, 0)), V((0, 0, 1))
TRIM = '#b9b5a6'
def gab(ye, yr): return lambda s: ye+(yr-ye)*(1-abs(2*s-1))-.03
def clipg(ye, yr):
    def f(y): k = max(0, (y-ye)/(yr-ye))/2; return (min(.5, k), max(.5, 1-k))
    return f
def base(P, W, D, y1, nx=5, nz_=4, c='#6c6d6a', y0=-1.5, o=.12, only='nsew', cap=True):
    x, z = W/2+o, D/2+o; q = dict(n=((-x, 0, -z), (x, 0, -z), N_, nx), s=((-x, 0, z), (x, 0, z), S_, nx), e=((x, 0, -z), (x, 0, z), E_, nz_), w=((-x, 0, -z), (-x, 0, z), W_, nz_))
    for k in only: a, b, n, m = q[k]; stones(P, a, b, -.05, y1, m, 2, n, c); P.quad([(a[0], y0, a[2]), (b[0], y0, b[2]), (b[0], -.05, b[2]), (a[0], -.05, a[2])], n, sh(c, .6))
    if cap: P.quad([(-x, y1, -z), (x, y1, -z), (x, y1, z), (-x, y1, z)], UP, sh(c, .8))
def shell(P, W, D, y0, ye, yr, c, amt=.4, style='v', nx=16, nz_=12, only='nsew', corner=TRIM, x0=0):
    """walls of a gabled volume with the ridge along X"""
    x, z = W/2, D/2; q = dict(n=((x0-x, 0, -z), (x0+x, 0, -z), N_), s=((x0-x, 0, z), (x0+x, 0, z), S_), e=((x0+x, 0, -z), (x0+x, 0, z), E_), w=((x0-x, 0, -z), (x0-x, 0, z), W_))
    for k in only:
        a, b, n = q[k]
        if style == 'v': wallv(P, a, b, y0, ye if k in 'ns' else gab(ye, yr), nx if k in 'ns' else nz_, n, c, amt)
        elif k in 'ns': wallh(P, a, b, y0, ye, nx, n, c, amt)
        else: r = max(1, round(nx*(yr-ye)/(ye-y0)*.8)); wallh(P, a, b, y0, ye, nx, n, c, amt); wallh(P, a, b, ye, yr-.03, r, n, c, amt, clip=clipg(ye, yr), split=False)
    if corner:
        for sx in (-1, 1):
            for sz in (-1, 1): P.box((x0+sx*x, (y0+ye)/2, sz*z), (.17, ye-y0, .17), sh(corner, rnd(.8, 1.05)), skip='du')
def steps(P, ce, u, n, w, y, k=2):
    ce, u, n = V(ce), V(u), V(n)
    for i in range(k): h = y*(k-i)/(k+.0); c = ce+n*(.22+.34*i); P.box((c.x, h/2-.15, c.z), (abs(u.x)*w*(1+.12*i)+abs(n.x)*.40, h+.3-.02, abs(u.z)*w*(1+.12*i)+abs(n.z)*.40), sh('#74746f', rnd(.75, 1.05)), skip='d', wob=.03)
def ggrade(moss='#4f5a3c', hi=1.2, amt=.45, lichen=0):
    def g(p, n, c):
        c = mix(c, moss, amt*smooth(hi, 0, p.y)*max(0, .65+1.2*nz(p, 1.4)))
        if abs(n.y) < .4: c = sh(c, 1-.22*max(0, nz((p.x*2.5, p.y*.25, p.z*2.5), 1, 6)))
        elif n.y > .5 and lichen: c = mix(c, moss, lichen*max(0, .3+1.6*nz(p, .8, 2)))
        return c
    return g
def barrel(P, x, y, z, s=1, c='#6d553a', n=8, lid='#54432f'):
    pr = [(.24, 0), (.31, .25), (.32, .45), (.31, .65), (.24, .88)]; P.lathe((x, y, z), [(r*s, h*s) for r, h in pr], [sh(c, .7), c, sh(c, 1.08), c, sh(c, .85)], n=n, cap0=False, cap1=False, jit=.12)
    P.quad([V((x+sin(2*pi*i/n)*.2395*s, y+.8795*s, z+cos(2*pi*i/n)*.2395*s)) for i in range(n)], UP, lid, ao=False)
    R = lambda h: next(lerp(a[0], b[0], (h-a[1])/(b[1]-a[1])) for a, b in zip(pr, pr[1:]) if h <= b[1])+.005
    for h in (.19, .69): P.lathe((x, y, z), [(R(h-.035)*s, (h-.035)*s), (R(h+.035)*s, (h+.035)*s)], '#3b3937', n=n, cap0=False, cap1=False, out=lambda p: V((p.x-x, 0, p.z-z)))
def crate(P, x, y, z, s=.6, r=0, c='#80694a', h=None):
    o = P.M; P.M = o @ T((x, y, z)) @ RY(r); h = h or s
    P.box((0, h/2, 0), (s*.94, h*.98, s*.94), [sh(c, .5)]*4+[sh(c, .82)]*4, skip='d', ao=False)
    for q in (-1, 1):
        for e in (0, 1):
            y_ = h*(.09+.82*e); P.box((0, y_, q*s*.48), (s, h*.17, .035), weather(c, .4), skip='f' if q < 0 else 'n'); P.box((q*s*.48, y_, 0), (.035, h*.17, s), weather(c, .4), skip='w' if q > 0 else 'e')
    for n in (N_, S_, E_, W_):
        u = UP.cross(n)*s*.40; d = (u*2+UP*h*.62).normalized(); r = n.cross(d)*s*.065; ce = V((0, h/2, 0))+n*(s*.484); P.quad([ce-u-UP*h*.31-r, ce+u+UP*h*.31-r, ce+u+UP*h*.31+r, ce-u-UP*h*.31+r], n, weather(c, .4), ao=False)
    P.M = o
def bracket_lamp(P, a, n, L=.45, s=1.1):
    """wall lantern"""
    a, n = V(a), V(n); b = a+n*L; P.bar(a, b, .035, .04, '#2c2b2a'); P.bar(a-UP*.28, a+n*L*.7, .025, .03, '#2c2b2a'); lantern(P, b-UP*.26*s, s)

def house_a():      # ochre red, turf roof
    P = Part('HouseA'); W, D, y0, ye, yr = 7.0, 5.2, .55, 3.05, 5.7; c = '#7f3a2c'
    base(P, W, D, y0); shell(P, W, D, y0, ye, yr, c, .30); roof(P, W, D, ye, yr, 'turf', rows=3, segs=7, over=.42, th=.16, fringe=.9)
    z = -D/2; door(P, (-.55, y0, z), XU, N_, .95, 1.95, '#3f5a50', TRIM, light=AMBER); steps(P, (-.55, 0, z-.12), XU, N_, 1.3, y0)
    window(P, (-2.35, 1.95, z), XU, N_, .85, 1.05, None); window(P, (1.75, 1.95, z), XU, N_, 1.15, 1.05, AMBER, nx=3)
    window(P, (W/2, 1.9, -.9), ZU, E_, .85, 1.0, AMBER); window(P, (W/2, 4.0, .05), ZU, E_, .65, .75, sh(AMBER, .8)); window(P, (-W/2, 4.0, 0), ZU, W_, .65, .75, None)
    window(P, (.9, 1.95, D/2), XU, S_, .85, 1.0, None)
    chimney(P, .7, .3, 4.9, 6.75, .62, lean=.10)
    # lean-to on the west gable
    x = -W/2; wallv(P, (x-1.7, 0, -1.4), (x, 0, -1.4), .1, lambda s: 1.75+.75*s, 5, N_, '#6a5b4c', .7, seg=1); wallv(P, (x-1.7, 0, 1.6), (x, 0, 1.6), .1, lambda s: 1.75+.75*s, 5, S_, '#6a5b4c', .7, seg=1); wallv(P, (x-1.7, 0, -1.4), (x-1.7, 0, 1.6), .1, 1.75, 8, W_, '#6a5b4c', .7, seg=1)
    P.quad([(x-1.62, -1.4, -1.32), (x, -1.4, -1.32), (x, .12, -1.32), (x-1.62, .12, -1.32)], N_, '#4f4f4c'); P.quad([(x-1.62, -1.4, 1.52), (x, -1.4, 1.52), (x, .12, 1.52), (x-1.62, .12, 1.52)], S_, '#4f4f4c'); P.quad([(x-1.62, -1.4, 1.52), (x-1.62, -1.4, -1.32), (x-1.62, .12, -1.32), (x-1.62, .12, 1.52)], W_, '#4f4f4c')
    for i in range(5): a = -1.65+3.5*i/5; P.bar((x-2.0, 1.66, a+.35), (x+.02, 2.60, a+.35), .70, .06, weather('#7a7568', .5), up=(-.4, 1, 0), wob=0) if 0 else P.bar((x-2.0, 1.68, a+.35), (x+.02, 2.62, a+.35), .71, .06, weather('#7a7568', .5), up=(-.4, 1, 0))
    crook(P, (.022, -.012), .28, 4, .07, 5.5); build('house_a', P, ao=1.0, lo=.40, ground=0, budget=1500, grade=ggrade(lichen=0))

def house_b():      # tall faded white, slate
    P = Part('HouseB'); W, D, y0, ye, yr = 6.4, 5.4, .5, 4.7, 7.5; c = '#aeaca0'; tr = '#5f7269'
    base(P, W, D, y0); shell(P, W, D, y0, ye, yr, c, .75, 'h', nx=11, corner=tr); roof(P, W, D, ye, yr, 'slate', rows=4, segs=6, over=.35, ox=.35, barge=tr, c='#4a5157')
    z = -D/2; door(P, (.2, y0, z), XU, N_, 1.0, 2.0, '#4a3b30', tr); steps(P, (.2, 0, z-.12), XU, N_, 1.5, y0)
    # crooked gabled porch hood
    for s in (-1, 1): P.bar((.2+s*.85, .1, z-1.0), (.2+s*.82, 2.72, z-.98), .10, .10, sh(tr, rnd(.8, 1)), up=ZU); P.bar((.2+s*1.12, 2.62, z-.60), (.2-s*.02, 3.18, z-.60), 1.25, .07, sh('#4a5157', rnd(.8, 1.1)), up=(s*.4, 1, 0))
    P.add([(-.80, 2.66, z-1.05), (1.2, 2.66, z-1.05), (.2, 3.12, z-1.05)], [(0, 1, 2)], c, out=N_)
    for x, y, l in ((-1.95, 1.75, None), (2.2, 1.75, AMBER), (-1.95, 3.75, AMBER), (.2, 3.95, None), (2.2, 3.75, None)): window(P, (x, y, z), XU, N_, .75, 1.05, l, trim=tr, ny=2)
    window(P, (W/2, 1.75, 0), ZU, E_, .8, 1.05, None, trim=tr); window(P, (W/2, 5.4, 0), ZU, E_, .7, .9, sh(AMBER, .75), trim=tr); window(P, (-W/2, 3.7, .6), ZU, W_, .8, 1.05, None, trim=tr, boarded=2); window(P, (-1, 1.8, D/2), XU, S_, .8, 1.05, AMBER, trim=tr)
    chimney(P, -1.3, .1, 6.9, 8.7, .60, lean=-.14); barrel(P, -2.9, 0, z-.45, 1.0, n=7)
    crook(P, (-.020, .015), .16, 3.6, .08, 7.5, tw=.03); build('house_b', P, ao=1.0, lo=.40, ground=0, budget=1500, grade=ggrade(amt=.5, lichen=.25))

def house_c():      # low tarred longhouse, plank + turf, net shed end
    P = Part('HouseC'); W, D, y0, ye, yr = 9.0, 4.8, .45, 2.55, 4.7; c = '#38332f'
    base(P, W, D, y0, 6, 3); shell(P, W, D, y0, ye, yr, c, .45, nx=16, nz_=10, corner='#4d463d'); roof(P, W, D, ye, yr, 'turf', rows=3, segs=7, over=.5, th=.16, barge='#4d463d', fringe=.55)
    z = -D/2; door(P, (1.3, y0, z), XU, N_, .95, 1.8, '#6a4a2e', '#7d7768'); steps(P, (1.3, 0, z-.12), XU, N_, 1.4, y0, 1)
    for x, l, b in ((-3.0, None, 3), (-1.0, AMBER, None), (3.2, sh(AMBER, .85), None)): window(P, (x, 1.65, z), XU, N_, .8, .8, l, trim='#7d7768', boarded=b)
    window(P, (W/2, 1.65, .5), ZU, E_, .7, .8, None, trim='#7d7768'); window(P, (-W/2, 3.3, 0), ZU, W_, .55, .6, sh(AMBER, .7), trim='#7d7768'); window(P, (-1.5, 1.65, D/2), XU, S_, .8, .8, None, trim='#7d7768')
    chimney(P, -.8, 0, 4.0, 5.9, .75, '#6a6761', lean=.16)
    # drying pole with stockfish under the eave, driftwood prop, chopping pile
    P.tube([(-4.2, 2.18, z-.33), (.3, 2.24, z-.33)], .03, '#7a6c55', n=4)
    for i in range(6): fish(P, (-3.9+i*.78+rnd(-.1, .1), 2.2, z-.33), rnd(.5, .7))
    P.tube([(4.9, -.3, z-.9), (4.55, 2.5, z+.05)], [.12, .08], '#6b6354', n=5)
    for i in range(5): y = .10+.2*(i > 2); x = 3.0+.28*(i % 3)+(.14 if i > 2 else 0); P.tube([(x, y, z-.95), (x+rnd(-.05, .05), y, z-.35)], .12, sh('#7d6b50', rnd(.7, 1.1)), n=5, cap1=False)
    crook(P, (.03, -.02), .42, 5, .09, 4.6); build('house_c', P, ao=1.0, lo=.42, ground=0, budget=1500, grade=ggrade(amt=.6))
def fish(P, p, L=.6, c='#a89a78', M=None):
    """split stockfish hanging by the tail"""
    p = V(p); a = rnd(0, 6.28); u = V((cos(a), 0, sin(a))); w = u.cross(UP); k = sh(c, rnd(.75, 1.1))
    r = lambda h, x, y: [p-UP*h*L+u*x, p-UP*h*L+w*y, p-UP*h*L-u*x, p-UP*h*L-w*y]
    P.loft([r(-.08, .07, .008), r(.10, .02, .015), r(.55, .085, .035), r(.85, .07, .035), r(1.0, .02, .02)], [sh(k, .7), sh(k, .8), k, sh(k, 1.05), sh(k, .6)])

def tavern():
    P = Part('Tavern'); P.M = RY(90); W, D = 8.6, 6.6; lo_, up_ = '#4a3a2c', '#77806f'; tr = '#c0b48f'   # local +X = front
    base(P, W, D, .5, 5, 5); shell(P, W, D, .5, 3.2, 3.3, lo_, .35, nx=14, nz_=11, corner='#5a4a38')
    # jettied upper floor
    J = .55; W2 = W+J; x0 = J/2; P.quad([(W/2-.05, 3.1, -D/2-.1), (W/2+J, 3.1, -D/2-.1), (W/2+J, 3.1, D/2+.1), (W/2-.05, 3.1, D/2+.1)], -UP, '#2f2823')
    for i in range(6): z = -D/2+.2+i*(D-.4)/5; P.bar((W/2-.1, 3.0, z), (W/2+J+.08, 3.0, z), .16, .20, '#4d3f30'); P.bar((W/2+.02, 2.45, z), (W/2+J-.08, 2.92, z), .10, .10, '#4d3f30') if i in (0, 5) else None
    shell(P, W2, D+.2, 3.1, 4.7, 7.6, up_, .55, 'h', nx=5, x0=x0, corner=tr); a = len(P.v); roof(P, W2, D+.2, 4.7, 7.6, 'slate', rows=5, segs=6, over=.4, ox=.45, barge=tr, c='#454a4c'); P.warp(lambda p: p+V((0, 0, -x0)), a)
    X = W/2; F = X+J
    door(P, (X, .5, .2), ZU, E_, 1.15, 2.1, '#6b2f26', tr, light=AMBER); steps(P, (X+.12, 0, .2), ZU, E_, 1.8, .5)
    window(P, (X, 1.75, -1.95), ZU, E_, 1.5, 1.25, AMBER, trim=tr, nx=4, ny=3); window(P, (X, 1.75, 2.15), ZU, E_, 1.2, 1.25, AMBER, trim=tr, nx=3, ny=3)
    for z in (-1.9, 1.9): window(P, (F, 4.1, z), ZU, E_, .8, 1.0, AMBER if z > 0 else None, trim=tr)
    window(P, (F, 6.0, 0), ZU, E_, .7, .85, DIMW, trim=tr)
    for s in (-1, 1): window(P, (1.6, 1.8, s*D/2), XU, S_*s, 1.1, 1.1, AMBER, trim=tr, nx=3); window(P, (-1.6, 4.0, s*(D/2+.1)), XU, S_*s, .75, .9, AMBER if s < 0 else None, trim=tr)
    chimney(P, -1.6, .8, 6.4, 8.9, .8, lean=.12)
    # name board and hanging fish sign
    P.box((F+.05, 3.42, 0), (.08, .46, 2.3), '#2b2622', skip='w'); text(P, 'KRO', (F+.17, 3.42, 0), -ZU, .30, '#d6b765', E_)
    sg = V((F+1.0, 3.55, D/2-.2)); P.bar((F, 4.35, sg.z), (F+1.65, 4.42, sg.z), .06, .07, '#2c2b2a'); P.bar((F, 3.85, sg.z), (F+.9, 4.36, sg.z), .04, .05, '#2c2b2a')
    for x in (-.4, .4): P.rope(sg+V((x, .82, 0)), sg+V((x, .42, 0)), .012, '#2c2b2a', seg=1)
    P.lathe(sg, [(.62, -.035), (.62, .035)], '#4b2f22', n=10, axis='z')
    for s in (-1, 1):
        n = S_*s; q = lambda x, y: sg+V((x*s, y, .05*s)); P.quad([q(-.42, 0), q(-.15, .16), q(.12, .13), q(.28, .02), q(.12, -.12), q(-.15, -.15)], n, '#c9b071', ao=False); P.quad([q(.24, .02), q(.46, .17), q(.40, 0), q(.46, -.15)], n, '#c9b071', ao=False); P.quad([q(-.30, .03), q(-.24, .08), q(-.20, .03), q(-.24, -.01)], n+V((0, 0, 0)), '#241d1a', ao=False)
    bracket_lamp(P, (X, 2.75, 1.05), E_, .45, 1.3); barrel(P, X+.5, 0, -3.0, 1.0, n=6); barrel(P, X+.55, 0, 3.05, .9, n=6)
    P.box((X+.55, .46, -1.9), (.38, .06, 1.5), '#75654c')
    for z in (-2.5, -1.3): P.box((X+.55, .2, z), (.3, .5, .08), '#5d503d', skip='u')
    crook(P, (.015, -.012), .20, 5, .08, 7.5, tw=-.02, ax='z'); build('tavern', P, ao=1.1, lo=.40, ground=0, budget=2200, grade=ggrade(lichen=.2))

def shop():
    P = Part('Shop'); W, D, y0, ye, yr = 7.0, 5.6, .5, 3.1, 5.1; c = '#8b7440'; tr = '#c4bda6'
    base(P, W, D, y0, 5, 3); shell(P, W, D, y0, ye, yr, c, .5, nx=12, nz_=8, corner=tr, only='sew'); wallv(P, (-W/2, 0, -D/2), (W/2, 0, -D/2), y0, 3.1, 12, N_, c, .5, seg=1)
    roof(P, W, D, ye, yr, 'slate', rows=3, segs=4, over=.10, ox=.35, barge=tr, c='#51504b')
    z = -D/2-.10; wallh(P, (-W/2-.15, 0, z), (W/2+.15, 0, z), 3.0, 4.72, 4, N_, c, .6, split=False); P.quad([(-W/2-.15, 3.0, z+.1), (W/2+.15, 3.0, z+.1), (W/2+.15, 4.75, z+.1), (-W/2-.15, 4.75, z+.1)], S_, '#5d5548')
    for s in (-1, 1): P.bar((s*(W/2+.15), 2.95, z+.05), (s*(W/2+.15), 4.8, z+.05), .16, .2, tr, up=ZU)
    P.bar((-W/2-.35, 4.82, z), (W/2+.35, 4.90, z), .34, .14, tr); P.box((0, 4.0, z-.10), (4.6, .85, .10), '#26343a', skip='f'); text(P, 'KRAMBU', (0, 4.0, z-.20), W_, .52, '#cfc39c', N_, w=.17)
    z = -D/2; door(P, (0, y0, z), XU, N_, 1.05, 2.05, '#33525a', tr, light=AMBER)
    for s in (-1, 1): window(P, (s*2.05, 1.85, z), XU, N_, 1.7, 1.35, AMBER, trim=tr, nx=3, ny=2)
    # porch, striped awning
    P.box((0, .20, z-.85), (W+.2, .5, 1.6), '#6f6550', skip='d')
    for i in range(6): P.box((-W/2+.58*2*i+.55, .475, z-.85), (1.13, .06, 1.68), weather('#8a7d64', .5), skip='d', wob=.01)
    P.box((0, .1, z-1.85), (1.7, .3, .45), '#77705f', skip='d', wob=.02)
    for i in range(8): a, b = -W/2+W*i/8, -W/2+W*(i+1)/8; k = '#8a857a' if i % 2 else '#5a3a34'; dr = rnd(0, .05); P.quad([(a, 2.92, z-.05), (b, 2.92, z-.05), (b, 2.50-dr, z-1.45), (a, 2.50-dr, z-1.45)], (0, 1, -.3), sh(k, rnd(.85, 1.1)), both=sh(k, .5)); P.quad([(a, 2.50-dr, z-1.45), (b, 2.50-dr, z-1.45), ((a+b)/2, 2.28-dr, z-1.47)], N_, sh(k, .9), both=sh(k, .5))
    for x in (-W/2+.05, W/2-.05): P.bar((x, .4, z-1.42), (x, 2.5, z-1.42), .09, .09, '#6b5f4a', up=ZU)
    window(P, (W/2, 1.9, .3), ZU, E_, .9, 1.0, None, trim=tr); window(P, (-W/2, 3.8, 0), ZU, W_, .7, .7, DIMW, trim=tr); window(P, (0, 1.9, D/2), XU, S_, .9, 1.0, None, trim=tr)
    P.bar((W/2-.3, 4.55, 0), (W/2+1.1, 4.62, 0), .14, .16, '#4d4335'); P.rope((W/2+1.0, 4.6, 0), (W/2+1.0, 3.2, 0), .015, '#a39269', seg=1); door(P, (W/2, 2.95, 0), ZU, E_, .8, 1.15, '#4a4030', tr, nb=3)
    chimney(P, -2.2, .5, 4.6, 6.3, .55, lean=-.08)
    crate(P, -2.9, .5, z-.85, .55, 12); barrel(P, 2.95, .5, z-.6, .85, n=6)
    crook(P, (-.018, .010), .14, 4, .06, 5.2); build('shop', P, ao=1.0, lo=.40, ground=0, budget=1500, grade=ggrade(lichen=.2))

def boathouse():
    P = Part('Boathouse'); P.M = RY(90); W, D, y0, ye, yr = 8.0, 5.4, .40, 2.75, 5.2; c = '#78362a'
    base(P, W, D, y0, 6, 3, o=.10, only='nsw', cap=False); shell(P, W, D, y0, ye, yr, c, .5, nx=16, nz_=12, only='nsw', corner='#a8a392')
    X = W/2; z1 = 1.45; g = gab(ye, yr); Z = D/2
    for s in (-1, 1): wallv(P, (X, 0, s*Z), (X, 0, s*z1), .0, lambda q: g((1-q)*0+q*(Z-z1)/D), 3, E_, c, .5)
    wallv(P, (X, 0, -z1), (X, 0, z1), 2.95, lambda q: g((Z-z1)/D+q*2*z1/D), 7, E_, c, .5, seg=1)
    # dark hollow interior with a boat bow in it
    I = '#2a221d'; B = X-3.2; P.quad([(B, 0, -z1-.5), (B, 0, z1+.5), (B, 3.0, z1+.5), (B, 3.0, -z1-.5)], E_, sh(I, .6)); P.quad([(B, .02, -z1-.5), (X, .02, -z1-.5), (X, .02, z1+.5), (B, .02, z1+.5)], UP, '#4a4338'); P.quad([(B, 3.0, -z1-.5), (X, 3.0, -z1-.5), (X, 3.0, z1+.5), (B, 3.0, z1+.5)], -UP, sh(I, .7))
    for s in (-1, 1): P.quad([(B, 0, s*(z1+.5)), (X, 0, s*(z1+.5)), (X, 3.0, s*(z1+.5)), (B, 3.0, s*(z1+.5))], (0, 0, -s), I); P.quad([(X-.02, 0, s*(z1+.5)), (X-.02, 0, s*z1), (X-.02, 3.0, s*z1), (X-.02, 3, s*(z1+.5))], W_, I); P.bar((X+.02, 0, s*z1), (X+.02, 2.98, s*z1), .16, .14, '#a8a392', up=ZU); P.quad([(X+.1, -1.5, s*(Z+.1)), (X+.1, -1.5, 0), (X+.1, .02, 0), (X+.1, .02, s*(Z+.1))], E_, '#4b4c4a')
    P.quad([(X-.1, .02, -Z-.1), (X+.1, .02, -Z-.1), (X+.1, .02, Z+.1), (X-.1, .02, Z+.1)], UP, '#5a5b57')
    P.bar((X+.02, 2.98, -z1-.1), (X+.02, 2.98, z1+.1), .16, .16, '#a8a392')
    for s in (-1, 1): P.box((X+.04, .18, s*(Z+.03)), (.16, .50, .18), '#5a5b57', skip='d')
    # doors: one shut, one swung out on tired hinges
    def leaf(o, d, n):
        o, d, n = V(o), V(d), V(n)
        for i in range(5):
            a, b = o+d*(i/5*1.45), o+d*((i+1)/5*1.45); k = weather('#6e3428', .6); L = -rnd(0, .08); P.bar((a+b)/2+UP*(.12+L), (a+b)/2+UP*2.86, .29, .05, [sh(k, .6)]*4+[k]*4, up=n)
        for y in (.6, 2.3): P.bar(o+n*.05+UP*y, o+n*.05+d*1.4+UP*(y+.02), .05, .14, '#5a4a3a')
        P.bar(o+n*.05+UP*.65, o+n*.05+d*1.38+UP*2.25, .05, .12, '#5a4a3a')
    leaf((X+.08, 0, -z1), (0, 0, 1), E_); q = math.radians(28); leaf((X+.1, -.06, z1), (cos(q), 0, sin(q)), (-sin(q), 0, cos(q)))
    a = len(P.v); roof(P, W, D, ye, yr, 'plank', segs=13, over=.38, ox=.35, c='#7a776d', amt=.7, barge='#a8a392')
    window(P, (X, 3.95, 0), ZU, E_, .55, .6, None, trim='#a8a392'); window(P, (-1, 1.7, -Z), XU, N_, .8, .7, None, trim='#a8a392'); window(P, (1, 1.7, Z), XU, S_, .8, .7, AMBER, trim='#a8a392')
    # slipway with log rollers
    for s in (-1, 1): P.bar((X-.4, .06, s*.75), (X+4.4, -.55, s*.8), .16, .2, '#6b6252')
    for i in range(5): x = X+.5+i*.72; P.tube([(x, .10-.127*(x-X), -1.15), (x+rnd(-.08, .08), .10-.127*(x-X), 1.15)], .075, weather('#857860', .4), n=4)
    # floats and coiled rope on the front wall, oars on the flank
    for i, (y, z) in enumerate(((2.3, 2.05), (2.05, 2.2), (1.8, 2.02), (1.55, 2.2))): P.blob((X+.12, y, z), .13, ['#b0894a', '#7d8a86', '#8f4a34', '#a7a08a'][i], seg=5, rings=3)
    for i in range(2): P.bar((-2.8, 1.2+.25*i, Z+.12), (.4-i*.3, 1.35+.25*i, Z+.12), .04, .05, '#8b7a5c')
    crook(P, (-.02, .012), .30, 4.4, .07, 5.2, ax='z'); build('boathouse', P, ao=1.0, lo=.36, ground=None, budget=1500, grade=ggrade(lichen=.45, amt=.65))

def lancet(P, ce, u, n, w, h, lit, trim='#8d8c80'):
    """pointed church window"""
    ce, u, n = V(ce), V(u), V(n); sh_ = lambda k, d: [ce+u*x*(w/2+k)+UP*y+n*d for x, y in ((-1, -h/2-k), (1, -h/2-k), (1, h*.22), (.62, h*.42+k*.7), (0, h/2+k*1.6), (-.62, h*.42+k*.7), (-1, h*.22))]
    o0, o1, i1 = sh_(.12, 0), sh_(.12, .12), sh_(0, .12); m = 7
    for j in range(m): q = (j+1) % m; P.quad([o0[j], o0[q], o1[q], o1[j]], (o0[j]+o0[q])/2-ce, sh(trim, .7)); P.quad([o1[j], o1[q], i1[q], i1[j]], n, sh(trim, rnd(.85, 1.1)))
    g = sh_(0, .065); k = [sh(lit, f) for f in (.95, .95, .75, .6, .5, .6, .75)] if lit else [sh('#2b363d', f) for f in (.7, .8, 1.2, 1.5, 1.1, 1, .9)]; P.quad(g, n, k, mat=1 if lit else 0, jit=0, ao=False)
    P.quad([ce+u*x*.025+UP*y+n*.075 for x, y in ((-1, -h/2), (1, -h/2), (1, h/2), (-1, h/2))], n, trim)
    for y in (-.2, .15): P.quad([ce+u*x*w/2+UP*(y*h+e*.025)+n*.075 for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, trim)
def church():
    P = Part('Church'); P.M = RY(90); W, D, y0, ye, yr = 9.0, 5.8, .5, 3.7, 7.4; c = '#a9a79b'; tr = '#7d7d72'; GL = '#d9a24a'
    P.M = P.M @ T((-1.0, 0, 0)); base(P, W, D, y0, 6, 4); shell(P, W, D, y0, ye, yr, c, .8, 'h', nx=9, corner=tr); roof(P, W, D, ye, yr, 'slate', rows=5, segs=7, over=.35, ox=.25, c='#3b4146', barge=tr)
    for s in (-1, 1):
        for i, x in enumerate((-2.9, -.4, 2.1)): lancet(P, (x, 2.2, s*D/2), XU, S_*s, .75, 1.9, GL if (i+s) % 3 else None)
    # chancel
    o = P.M; P.M = o @ T((-W/2-1.1, 0, 0)); base(P, 2.3, 3.6, y0, 2, 3, only='nsw'); shell(P, 2.3, 3.6, y0, 2.9, 5.0, c, .8, 'h', nx=7, only='nsw', corner=tr); roof(P, 2.3, 3.6, 2.9, 5.0, 'slate', rows=3, segs=2, over=.25, ox=.22, c='#3b4146', barge=tr); lancet(P, (-1.15, 2.2, 0), ZU, W_, .7, 1.6, SICK); P.M = o
    # west tower at the front
    a = len(P.v); P.M = o @ T((W/2+1.0, 0, 0)); t = 1.45; base(P, 2*t, 2*t, y0, 3, 3, only='nse'); Hh = 7.7
    for a_, b_, n in (((-t, 0, -t), (t, 0, -t), N_), ((-t, 0, t), (t, 0, t), S_), ((t, 0, -t), (t, 0, t), E_), ((-t, 0, -t), (-t, 0, t), W_)):
        if n is W_: wallh(P, a_, b_, 4.6, Hh, 5, n, c, .8, split=False)
        else: wallh(P, a_, b_, y0, Hh, 13, n, c, .8, split=False)
    for sx in (-1, 1):
        for sz in (-1, 1): P.box((sx*t, (y0+Hh)/2, sz*t), (.18, Hh-y0, .18), sh(tr, rnd(.85, 1.05)), skip='du')
    P.box((0, Hh+.05, 0), (2*t+.5, .18, 2*t+.5), tr); door(P, (t, y0, 0), ZU, E_, 1.3, 2.2, '#3b2a22', tr, nb=5); steps(P, (t+.12, 0, 0), ZU, E_, 2.0, y0)
    P.add([(t+.10, 2.85, -.95), (t+.10, 2.85, .95), (t+.10, 3.7, 0), (t, 2.85, -.95), (t, 2.85, .95), (t, 3.7, 0)], [(0, 1, 2), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], tr); lancet(P, (t, 4.7, 0), ZU, E_, .55, 1.2, GL)
    # open belfry
    b0, b1 = Hh+.14, Hh+1.7; s_ = 1.2
    for sx in (-1, 1):
        for sz in (-1, 1): P.box((sx*s_, (b0+b1)/2, sz*s_), (.24, b1-b0, .24), sh(c, rnd(.75, .95)), skip='du')
    P.box((0, b0+.2, 0), (2*s_+.1, .4, 2*s_+.1), sh(c, .8), skip='d'); P.lathe((0, b0+.62, 0), [(.42, 0), (.33, .15), (.24, .5), (.10, .62), (0, .66)], ['#5d5a3c', '#6f6a44', '#7d774c', '#6f6a44', '#5d5a3c'], n=8); P.bar((-s_, b1-.12, 0), (s_, b1-.12, 0), .14, .14, '#4d463d')
    P.quad([(-s_, b1, -s_), (s_, b1, -s_), (s_, b1, s_), (-s_, b1, s_)], -UP, '#2a2622')
    # leaning broach spire
    R = lambda y, r, k, dx, dz: [V((sin(2*pi*(i+.5)/8)*r*(1 if k > .5 else 1), y, cos(2*pi*(i+.5)/8)*r))+V((dx, 0, dz)) for i in range(8)]
    sq = 1.55; r0 = [V((x*sq, b1, z*sq)) for x, z in ((.8, 1), (1, .8), (1, -.8), (.8, -1), (-.8, -1), (-1, -.8), (-1, .8), (-.8, 1))]
    rg = [r0, R(b1+.9, 1.02, 1, .02, .03), R(b1+2.2, .72, 1, .06, .12), R(b1+3.5, .44, 1, .15, .28), R(b1+4.7, .20, 1, .30, .50), [V((.45, b1+5.7, .72))]]
    for j, (r1, r2) in enumerate(zip(rg, rg[1:])):
        for i in range(8):
            q = (i+1) % 8; f = [r1[i], r1[q]]+([r2[q], r2[i]] if len(r2) > 1 else [r2[0]]); ce = sum(f, V((0, 0, 0)))/len(f); ax = sum(r1, V((0, 0, 0)))/8; k = weather('#3b4146', .35, '#66705f'); P.quad(f, V((ce.x-ax.x, .3, ce.z-ax.z)), [sh(k, .85)]*2+[k]*(len(f)-2), jit=.12)
    P.quad(r0, -UP, '#2a2622'); tp = rg[-1][0]; P.bar(tp-UP*.25, tp+V((.10, 1.15, .14)), .07, .07, '#2c2b2a'); m = tp+V((.065, .72, .09)); P.bar(m-V((.02, .10, .32)), m+V((0, .10, .32)), .06, .07, '#2c2b2a')
    P.M = Matrix.Identity(4)
    crook(P, (.012, .008), .18, 5, .07, 8, ax='z'); build('church', P, ao=1.3, lo=.40, ground=0, budget=2500, grade=ggrade(amt=.55, lichen=.2))

def lighthouse():
    P = Part('Lighthouse'); n = 10; wh, rd = '#b4b1a5', '#7a3a30'
    P.lathe((0, 0, 0), [(3.3, -1.5), (3.15, 0), (2.85, .55), (2.75, .6)], ['#4d4e4c', '#62635f', '#787973', '#6c6d68'], n=n, jit=.15, cap0=False)
    ys = [.55, 1.6, 2.9, 4.2, 5.5, 6.8, 8.1, 9.4, 10.6, 11.6]; r = lambda y: 1.42+1.05*(1-y/11.6)**1.35
    pt = lambda y, i, k=0: V((sin(2*pi*(i+.5)/n)*(r(y)+k), y, cos(2*pi*(i+.5)/n)*(r(y)+k)))
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        for i in range(n): ce = (pt(a, i)+pt(b, i+1))/2; k = weather(rd if j in (3, 4) else wh, .55, '#7f7d72'); P.quad([pt(a, i), pt(a, i+1), pt(b, i+1), pt(b, i)], (ce.x, 0, ce.z), [sh(k, .9)]*2+[k]*2, jit=.06)
    fc = lambda y, k=0.0: r(y)*cos(pi/n)+k
    door(P, (0, .6, -fc(1.6, .10)), XU, N_, .95, 1.95, '#3f5a50', '#6f6f68', light=AMBER); steps(P, (0, 0, -2.85), XU, N_, 1.5, .55)
    P.box((0, 1.6, -fc(1.6, -.05)), (1.35, 2.3, .28), '#8a897e', skip='f')
    for y, a, l in ((4.9, 0, AMBER), (8.7, 0, None), (6.2, 144, AMBER), (9.8, 216, None)):
        q = math.radians(a); nn = V((sin(q)*-1, 0, -cos(q))); u = V((-nn.z, 0, nn.x)); window(P, nn*fc(y, .03)+UP*y, u, nn, .5, .8, l, trim='#6f6f68', nx=1)
    # gallery
    P.lathe((0, 11.5, 0), [(1.45, -.35), (2.25, .15), (2.35, .15), (2.35, .33), (1.2, .33)], ['#6f6f68', '#5d5e5a', '#4f504d', '#5d5e5a', '#77776f'], n=n, cap0=False, cap1=False)
    rp = [V((sin(2*pi*(i+.5)/n)*2.25, 11.83, cos(2*pi*(i+.5)/n)*2.25)) for i in range(n)]
    for i in range(n):
        a, b = rp[i], rp[(i+1) % n]; P.tube([a, a+UP*1.0], .025, '#33383a', n=3, cap0=False, cap1=False)
        for h in (.55, 1.0): P.tube([a+UP*h, b+UP*h], .022, '#33383a', n=3, cap0=False, cap1=False)
    # lamp room: murette, glazing bars, lens
    P.lathe((0, 11.83, 0), [(1.18, 0), (1.18, .75), (1.0, .75)], [sh(rd, .9), rd, sh(rd, .6)], n=n, cap0=False)
    for i in range(n):
        a = 2*pi*(i+.5)/n; d = V((sin(a), 0, cos(a))); a1 = 2*pi*(i+1.5)/n; e = V((sin(a1), 0, cos(a1))); P.bar(d*1.12+UP*12.55, d*1.12+UP*14.32, .055, .06, '#33383a', up=d, skip_ends=True); P.tube([d*1.12+UP*13.45, e*1.12+UP*13.45], .022, '#33383a', n=3, cap0=False, cap1=False)
    P.lathe((0, 13.42, 0), [(.12, -.72), (.40, -.42), (.52, 0), (.40, .42), (.12, .72)], ['#c98a3a', '#ffc766', '#fff0c0', '#ffc766', '#c98a3a'], n=n, mat=1, jit=0); P.lathe((0, 12.56, 0), [(.30, 0), (.16, .16)], '#5a4a30', n=6, cap0=False)
    P.lathe((0, 14.30, 0), [(1.05, .0), (1.38, 0), (1.32, .16), (.85, .72), (.28, 1.02), (.20, 1.05), (.22, 1.22), (0, 1.35)], [sh(rd, .4), sh(rd, .6), sh(rd, .8), rd, sh(rd, 1.1), '#33383a', '#33383a', '#33383a'], n=n, jit=.10)
    P.quad([V((sin(2*pi*i/6), 0, cos(2*pi*i/6)))*1.06+UP*14.31 for i in range(6)], -UP, '#8a6a3a')
    P.tube([(0, 15.5, 0), (0, 16.35, 0)], .025, '#33383a', n=3); P.quad([(0, 16.05, -.05), (0, 15.98, .5), (0, 16.32, .55), (0, 16.2, -.05)], E_, '#33383a', both=True)
    # keeper's annexe
    a = len(P.v); o = P.M; P.M = T((3.6, 0, .9)) @ RY(6); w, d, y0, ye, yr = 3.6, 3.4, .4, 2.35, 3.9
    base(P, w, d, y0, 3, 3); shell(P, w, d, y0, ye, yr, wh, .7, nx=8, nz_=8, corner='#7a3a30'); roof(P, w, d, ye, yr, 'slate', rows=3, segs=4, over=.3, ox=.25, barge=rd, c='#4a5054')
    window(P, (.2, 1.45, -d/2), XU, N_, .8, .85, AMBER, trim='#7a3a30'); window(P, (w/2, 1.45, 0), ZU, E_, .7, .8, None, trim='#7a3a30'); chimney(P, .9, .2, 3.3, 4.6, .45, lean=.05); P.M = o
    build('lighthouse', P, [('Beam', (0, 13.42, 0), None)], ao=1.1, lo=.42, ground=0, budget=2000, grade=lambda p, n, c: mix(ggrade(amt=.55)(p, n, c), '#6b4a34', .4*max(0, nz((p.x*2.2, p.y*.18, p.z*2.2), 1, 8))*(p.y > 1)))
JOBS = dict(house_a=house_a, house_b=house_b, house_c=house_c, tavern=tavern, shop=shop, boathouse=boathouse, church=church, lighthouse=lighthouse)
