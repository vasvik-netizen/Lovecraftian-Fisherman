"""Rikere hus og tun. Tre ting ligger her:
1. HUS: påbygg på husene fra pr_buildings, pr_harbors og pr_sites. «stor» bakes inn i huset og er med på alle kvaliteter,
   «smaa» blir en egen modell, rik_<hus>, som bare settes ut på Middels og Høy. Begge bøyes som huset selv.
2. Ett blikkfang per havn.  3. Løsøre til tunene (scripts/world/yards.gd setter det ut)."""
from kit_props import *
import kit_props, pr_buildings, pr_harbors, pr_sites
from pr_buildings import barrel, crate, fish, ggrade, bracket_lamp, N_, S_, E_, W_, XU, ZU
from pr_harbors import tin_roof, win, leaf, fishlamp, ladder, plankfloor, BOG, FISHY, RUST, IRON
from pr_stil import coil, pipe, bow, pot, rust, tarp
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def tin_roof(P, a, b, c, d, n, k, col='#6b6660', th=.08):
    pr_harbors_tin(P, a, b, c, d, n, k, col, th); P.quad([V(q)+V(n).normalized()*.015 for q in (a, b, c, d)], n, sh(col, .55))
pr_harbors_tin = pr_harbors.tin_roof; pr_harbors.tin_roof = tin_roof
TJ, GR, LYS = '#2f2925', '#6b6153', '#a79c84'
U = {'n': (N_, XU), 's': (S_, XU), 'e': (E_, ZU), 'w': (W_, ZU)}

# ---------------------------------------------------------------- påbygg på vegg. o = punkt på veggen, u langs, n ut
def bod(P, o, u, n, w, d, h, c=GR, tak='#55504a', y0=-.6, dor=True):
    """skur med pulttak inntil veggen"""
    o, u, n = V(o), V(u), V(n); a, b = o-u*w/2, o+u*w/2; ua = u.cross(UP); lo_ = h-.32*d
    side = lambda s: lo_+(h-lo_)*s
    wallv(P, a+n*d, b+n*d, y0+.55, lo_, max(4, int(w/.3)), n, c, .7, seg=1)
    wallv(P, a+n*d, a, y0+.55, side, max(3, int(d/.3)), -u, c, .7, seg=1); wallv(P, b+n*d, b, y0+.55, side, max(3, int(d/.3)), u, c, .7, seg=1)
    m = max(5, int(w/.35)); e = .28
    for i in range(m):
        q0, q1 = i/m, (i+1)/m; p = lambda q, k: a.lerp(b, q)+u*((q-.5)*.4)+n*(-.02 if k else d+e)+UP*(h+.05 if k else lo_-.32*e+.02)
        k = weather(tak, .5); f = UP*(.05*(i % 2)+rnd(0, .02)); g = -UP*.07
        P.quad([p(q0, 0)+f, p(q1, 0)+f, p(q1, 1)+f, p(q0, 1)+f], UP*3+n, [sh(k, .75)]*2+[k]*2); P.quad([p(q0, 0)+f, p(q1, 0)+f, p(q1, 0)+g, p(q0, 0)+g], n, sh(k, .5))
    P.quad([a-u*.2+n*(d+e)+UP*(lo_-.32*e-.01), b+u*.2+n*(d+e)+UP*(lo_-.32*e-.01), b+u*.2+UP*(h+.03), a-u*.2+UP*(h+.03)], UP*3+n, sh(tak, .5))
    P.quad([a-u*.2+n*(d+e)+UP*(lo_-.12), b+u*.2+n*(d+e)+UP*(lo_-.12), b+u*.2+UP*(h-.06), a-u*.2+UP*(h-.06)], -UP, '#241f1b')
    if dor: leaf(P, o+n*(d+.02)+u*w*.12+UP*(y0+.55), u, n, .75, min(1.7, lo_-.25), sh(c, .7), GR)
def stokk(P, o, n, h=1.6, r=.09, hat=True, knekk=.35):
    """ovnsrør ut av veggen og opp"""
    o, n = V(o), V(n); p = o+n*knekk; P.tube([o, p-UP*.02, p+UP*.18, p+UP*h*.6+n*.03, p+UP*h], r, ['#3a2a22', '#5a4034', '#6a4632', '#4a3a34', '#241f1d'], n=6)
    if hat: P.lathe(p+UP*(h+.06), [(r*2.3, 0), (0, .16)], '#4a342a', n=6)
def takror(P, p, h=1.3, r=.1, lean=0):
    p = V(p); q = p+V((lean*h, h, 0)); P.tube([p-UP*.4, p.lerp(q, .5), q], r, ['#3a2a22', '#6a4632', '#2a2421'], n=6); P.lathe(q+UP*.05, [(r*2.2, 0), (0, .15)], '#4a342a', n=6)
    P.lathe(p.lerp(q, .45), [(r*1.35, 0), (r*1.35, .08)], '#2f2a28', n=6)
def renne(P, a, b, ned=None, c='#4a4440'):
    a, b = V(a), V(b); P.tube([a, b], .07, c, n=5)
    if ned is not None: ned = V(ned); P.tube([b, V((ned.x, b.y-.35, ned.z)), V((ned.x, .35, ned.z)), V((ned.x, .15, ned.z))+(b-a).normalized()*.12], .05, [c, sh(c, .85), RUST, sh(c, .7)], n=5)
def skodder(P, ce, u, n, w, h, c='#33463f', skjev=0):
    ce, u, n = V(ce), V(u), V(n)
    for s in (-1, 1):
        r = u*cos(skjev*(s > 0))+UP*sin(skjev*(s > 0)); v = UP*cos(skjev*(s > 0))-u*sin(skjev*(s > 0)); m = ce+u*s*(w*.78+.06)+n*.07; k = weather(c, .3)
        P.quad([m-r*w*.24-v*h*.54, m+r*w*.24-v*h*.54, m+r*w*.24+v*h*.54, m-r*w*.24+v*h*.54], n, [sh(k, .7)]*2+[k]*2)
        for y in (-.3, .3): P.bar(m-r*w*.24+v*h*y+n*.02, m+r*w*.24+v*h*y+n*.02, .03, .07, sh(c, .7))
def garn(P, ce, u, n, w, h, c='#3f4a40', seg=6, ut=.25, k=5):
    """garn hengt på veggen, med flottører"""
    ce, u, n = V(ce), V(u), V(n); rows = []
    for j in range(4):
        q = j/3; rows.append([ce+u*((i/seg-.5)*w*(1-.18*q))+UP*(h/2-h*q-(.18*h*(1-q)*sin(pi*((i/seg*2) % 1))))+n*(.06+ut*q*(1.1-q)+rnd(0, .05)) for i in range(seg+1)])
    P.grid(rows, lambda p: sh(c, rnd(.65, 1.25)), n, both=sh(c, .5)); f = ('#a5402a', '#b08a3a', '#5f7a70', '#a7a08a')
    for i in range(k): p = rows[0][int(i*seg/(k-1))] if k > 1 else rows[0][0]; P.blob(p+n*.08+UP*rnd(-.05, .05), .1, sh(random.choice(f), rnd(.7, 1.1)), seg=6, rings=4)
def tau(P, ce, n, r=.2, c='#8a7550'):
    ce, n = V(ce), V(n); ax = 'x' if abs(n.x) > .5 else 'z'
    for i in range(3): P.torus(ce+n*(.06+.05*i)-UP*.03*i, r*(1+.12*i), .03, sh(c, rnd(.75, 1.1)), axis=ax, n=9, m=3)
    P.bar(ce+UP*r, ce+UP*r+n*.24, .05, .05, TJ)
def boye(P, ce, n, r=.3):
    ce, n = V(ce), V(n); ax = 'x' if abs(n.x) > .5 else 'z'; P.torus(ce+n*.1, r, .08, lambda p: '#9a3f2c' if (math.floor(math.atan2(p.y-ce.y, (p.x-ce.x)+(p.z-ce.z))/(pi/2)+.5)) % 2 else '#a79f8a', axis=ax, n=12, m=5)
def aarer(P, o, u, n, k=3, L=2.6):
    o, u, n = V(o), V(u), V(n)
    for i in range(k):
        a = o+u*(.22*i)+n*(.55-.04*i); b = o+u*(.22*i+rnd(-.35, .15))+n*.08+UP*L*rnd(.9, 1.05); P.tube([a, b], .028, sh('#7a6a4c', rnd(.75, 1.15)), n=4); d = (b-a).normalized(); P.bar(b-d*.5, b, .15, .03, sh('#8a3a28', rnd(.7, 1.1)), up=n)
def ved(P, o, u, n, w, h):
    """vedstabel under takskjegget"""
    o, u, n = V(o), V(u), V(n); r = 0; y = .12
    while y < h:
        m = int(w/.25)
        for i in range(m): p = o+u*(-w/2+.25*(i+.5)+.06*(r % 2))+UP*y; P.tube([p+n*.05, p+n*rnd(.42, .52)], .12, ['#4d4136', sh('#96805c', rnd(.65, 1.1))], n=5, jit=.18, cap0=False)
        y += .21; r += 1
    for s in (-1, 1): P.bar(o+u*s*(w/2+.06)+n*.28, o+u*s*(w/2+.06)+n*.28+UP*(h+.2), .08, .08, TJ, up=u)
def stotte(P, o, u, n, h=2.4, ut=1.5, skjev=.3):
    """skråstokk som holder veggen oppe"""
    o, u, n = V(o), V(u), V(n); a, b = o+n*ut+u*skjev-UP*.2, o+n*.02+UP*h; P.tube([a, b], [.12, .09], ['#3a332c', '#6b5f4d'], n=5); P.box(b+n*.04, (.35 if abs(u.x) > .5 else .1, .16, .1 if abs(u.x) > .5 else .35), TJ); P.box((a.x, .05, a.z), (.5, .3, .5), '#5a5a56', wob=.05, skip='d')
def lapp(P, ce, u, n, w, h, k=4, c='#7a6f5c'):
    """bord spikret over et hull, hulter til bulter"""
    ce, u, n = V(ce), V(u), V(n)
    for i in range(k): y = (i+.5)/k-.5; a = rnd(-.09, .09); r = u*cos(a)+UP*sin(a); q = ce+UP*y*h+u*rnd(-.12, .12)+n*(.05+.02*(i % 2)); P.bar(q-r*w*rnd(.42, .55), q+r*w*rnd(.42, .55), .035, h/k*.86, weather(c, .5), up=UP)
def fiskesnor(P, a, b, k, L=.55):
    a, b = V(a), V(b); P.rope(a, b, .015, '#8c7a55', sag=.06)
    for i in range(k): fish(P, a.lerp(b, (i+.5)/k)-UP*.05, rnd(L*.8, L*1.15))
def skilt(P, o, n, txt, w=1.3, h=.4, ut=.9, bg='#2b2622', fg='#c9b27a'):
    """hengende skilt på arm"""
    o, n = V(o), V(n); u = UP.cross(n); P.bar(o, o+n*(ut+w/2), .05, .07, IRON); P.bar(o-UP*.4, o+n*ut*.8, .035, .04, IRON); c = o+n*(ut+.02)-UP*(h/2+.24)
    for s in (-1, 1): P.rope(c+n*s*w*.38+UP*(h/2+.2), c+n*s*w*.38+UP*h/2, .012, IRON, seg=1)
    P.box(c, (w if abs(n.x) > .5 else .07, h, .07 if abs(n.x) > .5 else w), bg, wob=.015)
    for m in (u, -u): text(P, txt, c+m*.045, UP.cross(m), h*.62, fg, m, w=.16)
def stige(P, a, b, n, w=.42, k=None, c=GR):
    a, b, n = V(a), V(b), V(n); d = (b-a); u = d.normalized().cross(n).normalized(); k = k or int(d.length/.38)
    for s in (-1, 1): P.tube([a+u*s*w/2, b+u*s*w/2], .032, sh(c, rnd(.8, 1.1)), n=4)
    for i in range(k): p = a.lerp(b, (i+.6)/k); P.tube([p-u*w/2, p+u*w/2], .022, sh(c, rnd(.7, 1.1)), n=3, cap0=False, cap1=False)
def balkong(P, o, u, n, w, d, y, c=GR):
    """svalgang på skråbånd med rekkverk"""
    o, u, n = V(o), V(u), V(n); o = V((o.x, y, o.z)); m = max(4, int(w/.32))
    for i in range(m): p = o+u*((i+.5)/m-.5)*w; P.bar(p, p+n*(d+rnd(-.05, .08)), w/m*.93, .06, weather('#7d7156', .5))
    for q in (-.5, 0, .5): p = o+u*q*(w-.2); P.bar(p-UP*.08, p+n*d-UP*.08, .11, .13, TJ); P.bar(p-UP*.95, p+n*d*.85-UP*.12, .09, .1, TJ)
    for i in range(4): p = o+u*(i/3-.5)*(w-.1)+n*(d-.06); P.bar(p, p+UP*1.0, .08, .08, sh(c, rnd(.8, 1.1)), up=n)
    for h in (.5, .98): P.bar(o+u*w*.5+n*(d-.06)+UP*h, o-u*w*.5+n*(d-.06)+UP*(h+rnd(-.05, .05)), .05, .08, sh(c, rnd(.8, 1.1)))
    for s in (-1, 1): P.bar(o+u*s*(w/2-.05)+UP*.98, o+u*s*(w/2-.05)+n*(d-.06)+UP*.98, .05, .08, c)
def spir(P, ce, r, h, n=4, over=.35, c='#3d4246', lean=(0, 0), brekk=.28):
    """bratt, knekt hjelm: brei nederst, spiss øverst"""
    ce = V(ce); q = lambda rr, y, k: [ce+V((sin(2*pi*(i+.5)/n)*rr+lean[0]*k, y, cos(2*pi*(i+.5)/n)*rr+lean[1]*k)) for i in range(n)]; f = 1/cos(pi/n)
    R = [q((r+over)*f, -.18, 0), q(r*.78*f, h*brekk, .2), q(r*.42*f, h*.62, .55), [ce+V((lean[0], h, lean[1]))]]
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i+1) % n; F = [a[i], a[j]]+([b[j], b[i]] if len(b) > 1 else [b[0]]); m = sum(F, V((0, 0, 0)))/len(F)-ce; k = weather(c, .35, '#66705f'); P.quad(F, (m.x, .3, m.z), [sh(k, .75)]*2+[k]*(len(F)-2), jit=.12)
    P.quad(R[0], -UP, '#1f1b18'); t = R[-1][0]; P.tube([t-UP*.2, t+UP*.75], .025, IRON, n=3); P.blob(t+UP*.35, .07, '#8a6a34', seg=5, rings=3); return t
def tarn(P, x, z, w, y0, y1, h, c, lit=AMBER, over=.4, tr=LYS, sider='nsew', kn=True, lean=(.15, .1), kl='#3d4246', glugg=None):
    """tårn som krager ut øverst, slik at det ser topptungt ut"""
    a = len(P.v); s = w/2; ym = y1-1.75
    for k in sider:
        n, u = U[k]; o = V((x, 0, z))+n*s; wallv(P, o-u*s, o+u*s, y0, ym, max(4, int(w/.32)), n, c, .5, seg=1)
        o2 = V((x, 0, z))+n*(s+.28); P.quad([o-u*s+UP*(ym-.25), o+u*s+UP*(ym-.25), o2+u*(s+.28)+UP*ym, o2-u*(s+.28)+UP*ym], n-UP*.9, '#2a2420')
        wallv(P, o2-u*(s+.28), o2+u*(s+.28), ym+.02, y1, max(4, int(w/.32)), n, sh(c, 1.12), .5, seg=1); win(P, o2+UP*(ym+.95), u, n, .62 if w < 2.4 else .9, .85, lit if k in (glugg or 'nsew') else None, trim=tr)
        if kn: 
            for q in (-1, 1): P.bar(o+u*q*s*.85+UP*(ym-.75), o2+u*q*s*.95+UP*(ym-.02), .09, .1, TJ)
    for sx in (-1, 1):
        for sz in (-1, 1): P.box((x+sx*(s+.28), (ym+y1)/2, z+sz*(s+.28)), (.13, y1-ym, .13), sh(tr, rnd(.8, 1)), skip='du')
    return spir(P, (x, y1, z), s+.28, h, 4, over, kl, lean)
def kvist(P, ce, n, w=1.4, h=1.3, d=1.6, c=GR, lit=AMBER, tr=LYS, kl='#3d4246'):
    """arkoppbygg på taket, ce = midt i framkant nederst"""
    ce, n = V(ce), V(n); u = UP.cross(n); a, b = ce-u*w/2, ce+u*w/2; P.quad([a, b, b+UP*h, ce+UP*(h+w*.55), a+UP*h], n, sh(c, .9))
    for s, p in ((-1, a), (1, b)):
        P.quad([p, p-n*d, p-n*d+UP*h, p+UP*h], u*s, sh(c, .7)); e = p+u*s*.22+UP*(h-.14); t = ce+UP*(h+w*.55+.08); k = weather(kl, .3); P.quad([e+n*.25, e-n*d, t-n*d, t+n*.25], u*s+UP, [sh(k, .75)]*2+[k]*2); P.bar(e+n*.25, t+n*.25, .05, .16, tr)
    win(P, ce+UP*h*.55, u, n, w*.5, h*.62, lit, trim=tr)
def trapp(P, a, b, w=.95, k=None, c='#7d7156', rekk=1, u=None):
    """utvendig trapp fra a (nede) til b (oppe), med rekkverk"""
    a, b = V(a), V(b); d = b-a; f = V((d.x, 0, d.z)).normalized(); u = UP.cross(f); k = k or max(4, int(d.y/.24))
    for s in (-1, 1): P.bar(a+u*s*w/2, b+u*s*w/2, .07, .22, TJ)
    for i in range(k): p = a.lerp(b, (i+.7)/k); P.box(p, (abs(u.x)*w+abs(f.x)*.3, .06, abs(u.z)*w+abs(f.z)*.3), weather(c, .5), wob=.012)
    if rekk:
        for i in range(4): p = a.lerp(b, i/3)+u*rekk*w/2; P.bar(p, p+UP*.95, .07, .07, GR, up=f)
        P.bar(a+u*rekk*w/2+UP*.95, b+u*rekk*w/2+UP*.95, .06, .08, GR)
def lyktesnor(P, a, b, k=4, sag=.45, s=1.0, glow='#ffc05c'):
    a, b = V(a), V(b); P.rope(a, b, .015, '#3a332b', sag=sag, seg=6)
    for i in range(k): q = (i+.5)/k; lantern(P, a.lerp(b, q)-UP*(sag*4*q*(1-q)+.22), s, glow)
def bark(P, o, u, n, w, k=5):     # mose og stein ved grunnmuren
    o, u, n = V(o), V(u), V(n)
    for i in range(k): q = o+u*rnd(-.5, .5)*w+n*rnd(.1, .4); P.blob((q.x, rnd(-.02, .08), q.z), (rnd(.18, .4), rnd(.12, .26), rnd(.15, .32)), sh(random.choice(('#55584a', '#5a5a55', '#4a4f3a')), rnd(.7, 1.1)), seg=6, rings=3, wob=.18)

# ---------------------------------------------------------------- hvert hus: (stor, smaa)
HUS = {}
def hus(name, stor=None, bend=None):
    def d(f): HUS[name] = (stor, f, bend); return f
    return d
def s_house_a(P):
    z = -2.6; kvist(P, (1.6, 3.35, -2.15), N_, 1.5, 1.05, 1.9, '#74382b', AMBER, kl='#4a4c2f'); bod(P, (1.4, 0, 2.6), XU, S_, 3.4, 1.7, 2.35, '#4f4338'); stokk(P, (3.5, 2.2, .9), E_, 3.2)
    for x in (-3.3, 0.4): P.bar((x, .1, z-1.05), (x, 2.55, z-1.0), .11, .11, TJ, up=ZU)
    tin_roof(P, (-3.5, 2.45, z-1.25), (.65, 2.35, z-1.25), (.65, 2.95, z-.02), (-3.5, 3.0, z-.02), (0, 1, -.4), 8, '#5a5650', .05)
@hus('house_a', s_house_a)
def r_house_a(P):
    z = -2.6; skodder(P, (1.75, 1.95, z), XU, N_, 1.15, 1.05); skodder(P, (-2.35, 1.95, z), XU, N_, .85, 1.05, skjev=.12); ved(P, (-2.35, 0, z), XU, N_, 1.5, 1.0); garn(P, (3.5, 1.75, -2.0), ZU, E_, 1.1, 1.5); aarer(P, (3.5, 0, 1.7), ZU, E_); renne(P, (-3.6, 2.62, z-.5), (3.8, 2.5, z-.45), (3.65, 0, z-.1)); barrel(P, 3.9, 0, z-.3, .95, n=7)
    fiskesnor(P, (-3.3, 2.25, z-.95), (.35, 2.2, z-.95), 6); tau(P, (-1.55, 1.75, z), N_, .17); bark(P, (0, 0, 2.7), XU, S_, 6); stige(P, (2.6, .1, -3.7), (2.6, 4.2, -1.75), N_); bracket_lamp(P, (.45, 2.35, z), N_, .4, 1.2)
def s_house_b(P):
    y = 7.75; P.box((.9, y, 0), (3.0, .14, 2.2), '#4d463d')
    for i in range(4): x = -.5+2.8*i/3; [P.bar((x, y, q*1.0), (x+.05, y+1.0, q*1.02), .09, .09, '#4f6058', up=ZU) for q in (-1, 1)]; [P.bar((x, y-1.9, q*1.55), (x, y, q*.9), .1, .1, TJ) for q in (-1, 1)]
    for q in (-1, 1):
        for h in (.5, .98): P.bar((-.6, y+h, q*1.0), (2.4, y+h+.05, q*1.02), .06, .08, '#4f6058')
    for x in (-.5, 2.3): P.bar((x, y+.98, -1.0), (x, y+.98, 1.0), .06, .08, '#4f6058')
    kvist(P, (1.4, 5.0, -2.3), N_, 1.5, 1.2, 2.0, '#8d8b80', AMBER, tr='#4f6058'); P.tube([(2.0, y, .6), (2.1, y+3.4, .55)], [.07, .04], GR, n=5); lantern(P, (2.1, y+3.5, .55), 2.0); bod(P, (1.6, 0, 2.7), XU, S_, 2.6, 1.5, 2.6, '#6e6a5e'); balkong(P, (0, 0, -2.7), XU, N_, 2.0, .95, 3.05, '#5f7269') if 0 else None
    stokk(P, (3.2, 3.2, 1.4), E_, 4.3)
@hus('house_b', s_house_b)
def r_house_b(P):
    z = -2.7
    for x, y, q in ((-1.95, 1.75, 0), (2.2, 1.75, .1), (-1.95, 3.75, 0), (2.2, 3.75, -.16)): skodder(P, (x, y, z), XU, N_, .75, 1.05, '#3a4a44', skjev=q)
    renne(P, (3.4, 4.45, z-.3), (-3.4, 4.35, z-.32), (-3.3, 0, z-.08)); lapp(P, (3.2, 3.6, -1.3), ZU, E_, 1.1, .9, 4); garn(P, (3.2, 1.55, 1.7), ZU, E_, 1.3, 1.5); ved(P, (3.2, 0, -1.6), ZU, E_, 1.5, .9); boye(P, (1.25, 2.05, z), N_, .24); lapp(P, (-.9, 2.95, z), XU, N_, .9, .5, 3); bark(P, (0, 0, z), XU, N_, 6)
    crate(P, 2.7, 0, z-.55, .6, 14); crate(P, 2.75, .6, z-.5, .45, -20); lyktesnor(P, (-.65, 2.75, z-1.0), (1.1, 2.72, z-1.0), 2, .15, .9); stotte(P, (-3.2, 0, -1.2), ZU, W_, 3.0, 1.6)
def s_house_c(P):
    bod(P, (2.9, 0, 2.4), XU, S_, 3.0, 1.6, 2.2, '#3f3832'); stokk(P, (-4.5, 1.9, -1.4), W_, 3.0); kvist(P, (1.6, 2.85, -2.0), N_, 1.2, .8, 1.6, '#3a342f', AMBER, kl='#3d3f2a', tr='#7d7768')
    for x in (-4.4, -2.2): P.bar((x, .1, -3.5), (x, 2.2, -3.5), .1, .1, TJ, up=ZU)
    tin_roof(P, (-4.7, 2.05, -3.75), (-1.9, 2.1, -3.75), (-1.9, 2.5, -2.42), (-4.7, 2.5, -2.42), (0, 1, -.4), 6, '#57504a', .05)
@hus('house_c', s_house_c)
def r_house_c(P):
    z = -2.4; garn(P, (4.5, 1.4, -1.3), ZU, E_, 1.5, 1.3); boye(P, (.2, 1.6, z), N_, .26); tau(P, (2.35, 1.45, z), N_, .18); aarer(P, (-4.5, 0, 1.0), ZU, W_, 4); ved(P, (-1.5, 0, 2.4), XU, S_, 2.4, 1.2); skodder(P, (3.2, 1.65, z), XU, N_, .8, .8, '#4d3a2c', .14); pot(P, -3.2, 0, z-.7, 1, 12); pot(P, -3.15, .55, z-.7, .95, -8); pot(P, -4.2, 0, z-.6, 1, 60); bark(P, (0, 0, z), XU, N_, 8)
def s_tavern(P):       # +X er framsida
    tarn(P, -2.6, -2.1, 2.3, 0, 9.4, 4.2, '#6d7466', AMBER, sider='nsew', tr='#a89c7a', lean=(.3, -.35)); bod(P, (-1.4, 0, 3.3), XU, S_, 4.6, 1.9, 2.8, '#4f4032'); stokk(P, (.9, 2.4, 3.3), S_, 5.0, .12)
    balkong(P, (4.85, 0, 0), ZU, E_, 3.0, 1.0, 3.42, '#6b5a45') if 0 else None
    trapp(P, (3.4, 0, -4.2), (-.6, 3.1, -4.2), 1.0, rekk=-1); balkong(P, (-1.5, 0, -3.4), XU, N_, 2.2, 1.35, 3.15, '#6b5a45')
@hus('tavern', s_tavern)
def r_tavern(P):
    X = 4.3; F = X+.55
    for z, y, w, h in ((-1.9, 4.1, .8, 1.0), (1.9, 4.1, .8, 1.0)): skodder(P, (F, y, z), ZU, E_, w, h, '#5a2a24', .1 if z > 0 else 0)
    lyktesnor(P, (F+.2, 2.95, -3.2), (F+.2, 2.95, 3.2), 5, .3, 1.1); boye(P, (X, 2.45, -.75), E_, .2); aarer(P, (X, 0, 2.95), ZU, E_, 2, 2.4); garn(P, (F, 5.55, 0), ZU, E_, 2.6, .7, '#4a4a3a', ut=.12); barrel(P, X+.6, .0, 2.45, .95, n=7); barrel(P, X+.55, .85, 2.75, .7, n=7); crate(P, X+.6, 0, -2.45, .55, 20)
    ved(P, (2.6, 0, 3.3), XU, S_, 2.0, 1.3); renne(P, (F+.35, 4.45, 3.6), (F+.35, 4.35, -3.6), (F+.05, 0, -3.45)); lapp(P, (-3.2, 3.8, 3.4), XU, S_, 1.0, 1.0, 5); tau(P, (.2, 1.5, -3.3), N_, .2); bark(P, (-4.4, 0, 0), ZU, W_, 5); stige(P, (-4.9, 0, 1.6), (-4.4, 4.6, 1.6), W_)
def s_shop(P):
    bod(P, (3.5, 0, 1.4), ZU, E_, 2.4, 1.6, 2.5, '#5f5138'); balkong(P, (-3.5, 0, 0), ZU, W_, 2.4, 1.0, 2.85, '#6b5f4a'); [P.bar((1.6+x*.6, 4.0, .8+z*.6), (1.6+x*.45, 6.0, .8+z*.45), .13, .13, TJ, up=ZU) for x in (-1, 1) for z in (-1, 1)]; P.lathe((1.6, 6.0, .8), [(.95, 0), (1.05, .5), (1.0, 1.4), (1.1, 1.45), (.2, 2.1), (0, 2.15)], ['#4a3a2c', '#6b5236', '#5a4630', '#3a3432', '#4a4642', '#4a4642'], n=10, jit=.14)
    for h in (.35, 1.1): P.lathe((1.6, 6.0+h, .8), [(1.06, 0), (1.06, .08)], IRON, n=10, cap0=False, cap1=False)
    stokk(P, (-3.5, 2.0, -1.2), W_, 3.6)
@hus('shop', s_shop)
def r_shop(P):
    z = -2.8; skilt(P, (3.75, 4.3, z-.1), N_, 'TOBAKK', 1.5, .36, .95) if 0 else None
    for x, r in ((-3.1, 0), (-2.55, 8)): crate(P, x, .5, z-1.15, .42, r)
    for i in range(5): P.lathe((-1.5+.42*i, 2.35-.05*(i % 2), z-1.3), [(.03, .12), (.09, .06), (.11, -.02), (.08, -.1)], ['#3a3a3a', '#7d6a4a', '#6d7a78', '#8a4030', '#5a5a52'][i], n=6); P.rope((-1.5+.42*i, 2.62, z-1.3), (-1.5+.42*i, 2.45, z-1.3), .01, IRON, seg=1)
    aarer(P, (2.9, .5, z-.0), XU, N_, 3, 2.0); garn(P, (-3.5, 1.6, .8), ZU, W_, 1.8, 1.7); boye(P, (3.5, 2.0, -1.5), E_, .28); coil(P, 2.1, .5, z-.7, .26); barrel(P, -3.0, .5, z-.45, .8, n=7)
    renne(P, (-3.6, 2.85, 2.95), (3.7, 2.75, 2.95), (3.6, 0, 2.95)); lapp(P, (1.9, 1.9, 2.8), XU, S_, 1.3, 1.2, 5); ved(P, (-2.2, 0, 2.8), XU, S_, 1.8, 1.0); bark(P, (0, 0, 2.8), XU, S_, 6); lyktesnor(P, (-3.4, 2.5, z-1.5), (3.4, 2.5, z-1.5), 4, .12, .8)
def s_boathouse(P):    # +X er framsida
    bod(P, (-1.5, 0, -2.7), XU, N_, 4.0, 1.8, 2.4, '#5a3228'); stokk(P, (-4.0, 2.0, 1.0), W_, 3.4, .12); P.box((-1.6, 5.4, 0), (1.3, 1.5, 1.2), '#6e3a2c', skip='d'); spir(P, (-1.6, 6.2, 0), .7, 1.5, 4, .3, '#6b675e', (.05, .2)); [win(P, (-1.6, 5.75, q*.6), XU, (0, 0, q), .6, .5, AMBER, trim=LYS) for q in (-1, 1)]
    for s in (-1, 1): P.bar((4.0, 3.55, s*.12), (6.6, 4.15, s*.12), .12, .16, TJ)      # talje over døra
@hus('boathouse', s_boathouse)
def r_boathouse(P):
    X = 4.0; P.lathe((6.45, 3.95, 0), [(.16, -.06), (.16, .06)], IRON, n=8, axis='z'); P.rope((6.45, 3.85, 0), (6.45, 2.2, .1), .025, '#97845c', seg=2); P.torus((6.45, 2.1, .1), .1, .03, IRON, axis='z', n=7, m=3)
    garn(P, (1.6, 1.6, 2.7), XU, S_, 1.6, 1.5); aarer(P, (3.2, 0, 2.7), XU, S_, 4, 2.7); boye(P, (X, 2.2, -2.1), E_, .28); tau(P, (X, 1.4, -2.15), E_, .2); lapp(P, (-1.9, 1.5, 2.7), XU, S_, 1.6, 1.3, 5); stige(P, (-3.0, 0, 3.7), (-3.0, 4.4, 1.6), S_); coil(P, 4.8, 0, 2.6, .36, 4); barrel(P, 4.7, 0, -2.6, .95, '#4a3a30', n=7); bark(P, (0, 0, 2.7), XU, S_, 6); ved(P, (-4.0, 0, -1.4), ZU, W_, 1.4, 1.0)
    P.bar((2.4, 3.0, -3.05), (-3.8, 2.95, -3.05), .05, .05, TJ) if 0 else None
def s_church(P):       # verden er rett: fram er -Z
    for s in (-1, 1):
        for z in (-1.4, 1.1, 3.6): P.loft([[V((s*x, y, z+w)) for x, w in ((2.9, -.32), (4.0, -.32), (4.0, .32), (2.9, .32))] if y < .2 else [V((s*x, y, z+w)) for x, w in ((2.9, -.26), (x1, -.26), (x1, .26), (2.9, .26))] for y, x1 in ((-.8, 0), (1.9, 3.7), (3.3, 3.1))], '#5d5e59')
    bod(P, (2.9, 0, -.2), ZU, E_, 0.01, 0.01, .1) if 0 else None
    P.lathe((-2.0, 7.0, 3.4), [(.35, 0), (.3, 1.6)], '#4a4642', n=6); spir(P, (0, 7.3, 1.2), .5, 2.0, 4, .15, '#35393c', (.1, .25))
@hus('church', s_church)
def r_church(P):
    for s in (-1, 1): renne(P, (s*3.2, 3.45, -2.2), (s*3.2, 3.35, 4.6), (s*3.05, 0, 4.55)); bark(P, (s*3.0, 0, 1), ZU, (s, 0, 0), 7, 7)
    for i in range(6): a = V((rnd(-2.4, 2.4), 0, 5.6+rnd(0, 1.2))); P.box((a.x, .35, a.z), (.45, 1.0, .12), sh('#5c5f5a', rnd(.7, 1.1)), rot=RZ(rnd(-14, 14))@RX(rnd(-12, 12)), skip='d')
    for x in (-1.75, 1.75): lantern(P, (x*.65, 2.75, -6.15), 1.5)
def s_row(P):          # +X er framsida. fremdeles helt like
    bod(P, (-3.1, 0, .6), ZU, W_, 2.6, 1.5, 2.3, '#4f4b44'); stokk(P, (.6, 2.6, 2.3), S_, 5.0, .1); P.bar((3.1, 2.75, 1.65), (4.05, 2.55, 1.65), .06, .07, TJ); P.bar((3.1, 2.75, .55), (4.05, 2.55, .55), .06, .07, TJ); tin_roof(P, (4.15, 2.5, 1.85), (4.15, 2.5, .35), (3.05, 2.95, .35), (3.05, 2.95, 1.85), (.4, 1, 0), 4, '#55504a', .04)
    kvist(P, (2.3, 5.05, -1.35), E_, .9, .75, 1.2, '#5f5d55', None, tr='#4a4d4a') if 0 else None
@hus('row_house', s_row, (.022, -.03, .12))
def r_row(P):
    X = 3.1; skodder(P, (X, 1.75, -.8), ZU, E_, 1.0, 1.2, '#3a3d3a'); skodder(P, (X, 3.75, -.8), ZU, E_, .8, 1.05, '#3a3d3a', .1); renne(P, (3.35, 4.55, 2.55), (3.35, 4.5, -2.55), (3.2, 0, -2.45)) if 0 else None
    renne(P, (3.3, 4.62, 2.5), (-3.3, 4.55, 2.5), (-3.2, 0, 2.4)); P.box((X+.45, .3, -.8), (.6, .6, 1.3), '#4d463d', skip='d'); P.box((X+.45, .62, -.8), (.7, .07, 1.4), GR, rot=RZ(-7)); lapp(P, (.2, 1.6, 2.3), XU, S_, 1.1, .9, 4); bow(P, X+.4, -1.95, .24, .7, '#6a3a26'); bark(P, (X, 0, 0), ZU, E_, 4, 4); fiskesnor(P, (X+.15, 3.0, -.2), (X+.15, 2.98, -1.6), 4, .4)
def s_cannery(P):
    X, Z = 8.5, 5.0; tarn(P, -6.6, 2.2, 2.8, 5.0, 11.6, 3.2, '#5a4a40', AMBER, sider='nsew', tr='#6a6458', lean=(.4, -.2), kl='#3a3432')
    # vanntank på bein
    for a in range(4): q = pi/4+a*pi/2; P.bar((2.6+cos(q)*1.7, 5.2, 1.6+sin(q)*1.7), (2.6+cos(q)*1.2, 9.4, 1.6+sin(q)*1.2), .18, .18, '#4a332a', up=ZU)
    for a in range(4): q = pi/4+a*pi/2; r = q+pi/2; P.bar((2.6+cos(q)*1.6, 6.0, 1.6+sin(q)*1.6), (2.6+cos(r)*1.3, 8.8, 1.6+sin(r)*1.3), .08, .08, '#4a332a')
    P.lathe((2.6, 9.4, 1.6), [(1.9, 0), (2.0, .1), (1.9, 1.2), (2.0, 1.25), (1.9, 2.5), (2.05, 2.6), (.3, 3.5), (0, 3.6)], ['#4a2f24', '#6d3f2a', '#7a4a30', '#5a3626', '#7d4c34', '#3a3230', '#4a4440', '#4a4440'], n=11, jit=.12)
    pipe(P, (2.6, 9.4, 1.6), (2.6, 5.0, 1.6), .2); P.tube([(X, 2.4, -3.6), (X+1.0, 2.4, -3.6), (X+1.0, 7.6, -3.4), (X-1.2, 8.4, -2.0), (4.6, 8.6, .4)], .3, ['#6a3a26', '#7a4a30', '#5a4a40', '#7a4a30', '#5a3626'], n=8)
    bod(P, (-X, 0, 0), ZU, W_, 5.0, 2.2, 3.4, '#5a5048', '#5a4a42')
@hus('cannery', s_cannery, (.004, -.006, .1))
def r_cannery(P):
    X, Z = 8.5, 5.0
    for i in range(4): P.tube([(X, 1.2+.55*i, 2.2-.5*i), (X+.35+.1*i, 1.2+.55*i, 2.2-.5*i), (X+.35+.1*i, 5.2+.2*i, 2.0-.5*i), (X-.6, 5.9, 1.8-.5*i)], .09, [RUST, '#4a4440', RUST, '#4a4440'], n=6)
    stige(P, (4.4, 5.2, 1.0), (4.0, 12.0, 1.3), E_, .5); stige(P, (-X-.0, 0, -4.2), (-X+.1, 5.6, -4.2), W_, .5); lyktesnor(P, (-8, 4.7, -Z-.4), (-2.4, 4.6, -Z-.4), 3, .3, 1.3); lyktesnor(P, (2.4, 4.6, -Z-.4), (8, 4.7, -Z-.4), 3, .3, 1.3)
    for i in range(3): bow(P, X+.6, 3.6+.75*i, .32, .95, random.choice(('#7a3f26', '#46504c', '#5a4a30')))
    lapp(P, (X, 3.6, .4), ZU, E_, 1.8, 1.3, 5); lapp(P, (-4.4, 4.6, -Z), XU, N_, 1.4, .8, 3); bark(P, (0, 0, Z), XU, S_, 14, 8); renne(P, (-X, 5.3, Z+.1), (X, 5.2, Z+.1), (X-.1, 0, Z+.1))
    for i in range(7): crate(P, -6.9+rnd(-.1, .1)+.85*(i % 4), .92+.62*(i//4), -Z-.65, .6, rnd(-9, 9)) if i < 4 or 1 else None
def s_tin(P):
    stokk(P, (4.5, 2.0, 1.0), E_, 3.0, .13); bod(P, (-4.5, 0, .8), ZU, W_, 3.0, 1.5, 2.4, '#5a544a'); P.box((0, 4.7, -3.3), (4.6, .8, .1), '#3a2c24'); text(P, 'LAGER', (0, 4.7, -3.36), W_, .5, '#b5a988', N_, w=.17)
    for x in (-1.9, 1.9): P.bar((x, 4.0, -3.2), (x, 5.1, -3.2), .1, .1, TJ, up=ZU)
@hus('tin_shed', s_tin, (.02, .015, .1))
def r_tin(P):
    coil(P, -3.6, 0, -3.3, .4, 4); barrel(P, 3.9, 0, -3.3, 1, n=7); barrel(P, 4.5, 0, -2.6, .9, '#5a4632', n=7); garn(P, (4.5, 1.6, -1.2), ZU, E_, 1.6, 1.4); aarer(P, (-4.5, 0, -2.0), ZU, W_, 3); stige(P, (2.6, 0, 3.9), (2.6, 3.0, 2.9), S_); lapp(P, (-1.5, 1.5, 2.8), XU, S_, 1.5, 1.2, 5); bark(P, (0, 0, 2.8), XU, S_, 8)
def s_stone(P):
    kvist(P, (-1.0, 2.55, -2.2), N_, 1.2, .8, 1.5, '#3c352e', AMBER, tr='#4d463d', kl='#454a30'); bod(P, (3.85, 0, .5), ZU, E_, 2.6, 1.6, 2.1, '#3f3830'); stokk(P, (-3.85, 1.7, -1.0), W_, 3.2)
@hus('stone_cottage', s_stone)
def r_stone(P):
    z = -2.6; garn(P, (-3.0, 1.15, z), XU, N_, 1.2, 1.2, '#4a4a3a'); ved(P, (0, 0, 2.5), XU, S_, 3.0, 1.2); aarer(P, (-3.9, 0, 1.4), ZU, W_, 3); tau(P, (.15, 1.5, z), N_, .16); bark(P, (0, 0, z), XU, N_, 7, 6); fiskesnor(P, (-2.2, 2.05, z-.35), (.6, 2.0, z-.35), 5, .45); lapp(P, (3.8, 2.7, 1.0), ZU, E_, .8, .7, 3); pot(P, 3.4, 0, z-.6, .95, 20)
def s_parson(P):
    tarn(P, 3.9, -2.2, 2.5, 0, 10.2, 5.4, '#26251f', AMBER, sider='nsew', tr='#8a8678', lean=(.45, -.2), kl='#2a2e30', glugg='nw'); bod(P, (-1.8, 0, 2.9), XU, S_, 3.6, 1.7, 2.8, '#24231f'); kvist(P, (-1.7, 5.3, -2.2), N_, 1.4, 1.1, 1.8, '#26251f', AMBER, tr='#8a8678', kl='#2f3436')
@hus('parsonage', s_parson)
def r_parson(P):
    z = -2.9
    for x in (-3.3, -1.7, 1.7): skodder(P, (x, 1.9, z), XU, N_, .75, 1.3, '#4a201c', .12 if x == -3.3 else 0); skodder(P, (x, 3.7, z), XU, N_, .75, .95, '#4a201c')
    renne(P, (-4.7, 4.05, z-.45), (2.3, 4.0, z-.45), None); P.tube([(-4.7, 4.05, z-.45), (-4.6, 3.7, z-.1), (-4.6, .3, z-.1)], .05, '#4a4440', n=5); lantern(P, (-.95, 2.6, z-.3), 1.5); lantern(P, (.95, 2.6, z-.3), 1.5); ved(P, (2.0, 0, 2.9), XU, S_, 2.2, 1.2); bark(P, (0, 0, z), XU, N_, 8, 8); lapp(P, (-4.5, 3.7, -1.2), ZU, W_, 1.0, .9, 4)
def s_stilt_a(P):
    y = 2.3; tarn(P, -1.3, .9, 1.6, 4.0, 8.6, 2.8, '#5a5038', FISHY, sider='nsew', tr=BOG, lean=(-.35, .2), kl='#4d4528'); stokk(P, (2.6, 3.4, .8), E_, 3.0, .1); P.box((3.6, 1.5, .2), (1.9, .1, 2.2), BOG)
    for z in (-.8, 1.2): P.tube([(4.5, -1, z), (4.4, 1.5, z), (4.45, 2.6, z)], .09, BOG, n=5)
def r_stilt(P, W, D, y):
    Z = D/2+1.5; garn(P, (-W/2-.8, y+.35, 0), ZU, W_, 2.6, 1.7, '#4a4a30'); lyktes = [(-W/2-.7, y+2.0, -Z), (W/2+.7, y+2.1, -Z)]
    for p in lyktes: P.tube([(p[0], y, p[2]), (p[0]+rnd(-.1, .1), p[1]+.2, p[2])], .06, BOG, n=4)
    P.rope(lyktes[0], lyktes[1], .015, '#8c7a55', sag=.35, seg=6)
    for i in range(4): q = (i+.5)/4; p = V(lyktes[0]).lerp(V(lyktes[1]), q)-UP*(1.4*q*(1-q)+.12); fish(P, p, .5) if i % 2 else fishlamp(P, p-UP*.25, .9)
    for i in range(10): a = V((rnd(-1, 1)*(W/2+.7), y, random.choice((-1, 1))*(D/2+.9))); P.spike(a, a-UP*rnd(.5, 1.5), .1, [sh('#4d4a28', rnd(.7, 1.2)), '#6b5f30'], ao=False)
    pot(P, W/2+.2, y+.05, -D/2-.8, .9, 20); coil(P, -W/2-.1, y+.05, -D/2-.8, .28, 3); tau(P, (W/2-.25, y+1.3, -D/2), N_, .15)
@hus('stilt_a', s_stilt_a)
def r_stilt_a(P): r_stilt(P, 5.2, 4.4, 2.3)
def s_stilt_b(P):
    trapp(P, (3.9, 0, 2.6), (3.4, 3.0, .6), .8, rekk=0); stokk(P, (-3.3, 2.9, .4), W_, 2.8, .09); tin_roof(P, (-3.9, 2.95, -2.3), (-.2, 3.0, -2.3), (-.2, 3.5, -1.3), (-3.9, 3.5, -1.3), (0, 1, -.4), 7, '#57503c', .05)
@hus('stilt_b', s_stilt_b)
def r_stilt_b(P): r_stilt(P, 6.2, 2.6, 1.7)
def s_stilt_hall(P):
    tarn(P, 3.0, 1.0, 2.0, 5.0, 11.2, 4.0, '#5f5238', FISHY, sider='nsew', tr=BOG, lean=(.5, .2), kl='#4d4528')
    # hvalkjeve over inngangen
    for s in (-1, 1): P.tube([(s*2.6, -.4, -5.4), (s*2.75, 2.4, -5.35), (s*1.9, 4.7, -5.2), (s*.25, 5.9, -5.0)], [.26, .22, .17, .1], ['#6b6450', '#a39a7c', '#b5ab8c', '#a39a7c'], n=6)
@hus('stilt_hall', s_stilt_hall)
def r_stilt_hall(P): r_stilt(P, 10.0, 5.4, 1.5); lyktesnor(P, (-2.7, 2.6, -5.3), (2.7, 2.6, -5.3), 1, .1, .01) if 0 else None
def s_dive(P): stokk(P, (2.5, 2.4, .6), E_, 3.0, .1); kvist(P, (-1.0, 3.35, -1.7), N_, 1.0, .75, 1.2, '#4f5a55', AMBER, tr=BOG, kl='#4d4528')
@hus('dive_hut', s_dive)
def r_dive(P): r_stilt(P, 5.0, 4.2, 1.2)
def s_boiler(P): bod(P, (0, 0, 2.2), XU, S_, 2.4, 1.6, 2.3, '#4a3a32', '#5a4a42')
@hus('boiler_house', s_boiler, (.02, .0, .05))
def r_boiler(P): bow(P, -2.6, -1.4, .33, .95, '#7a3f26'); bow(P, 2.5, -1.2, .33, .95, '#46504c'); coil(P, -2.6, 0, -.4, .35, 4, '#5a4a40')
SKIP = T((0, .25, 0)) @ RZ(-6) @ RX(-2.5) @ T((0, 0, -11))
def i_skipet(f):
    def g(P): a = len(P.v); f(P); P.warp(lambda p: SKIP @ p, a)
    return g
@i_skipet
def s_half(P):         # skurstabel på dekket (før skalering 1,45)
    y = 6.2; o = V((2.0, 0, 13.0))
    tarn(P, -1.2, 19.4, 1.9, y, 11.8, 2.8, '#5a4236', AMBER, sider='nsew', tr='#5a5048', lean=(-.4, .1), kl='#4a3830')
    P.lathe((.18, 11.3, 5.28), [(.3, 0), (.75, .15), (.8, .95), (.72, .95), (.6, .2)], '#5a4634', n=8, cap1=True); trapp(P, (2.0, 6.2, 17.4), (.4, 9.6, 18.4), .8, rekk=0)
@hus('half_ship', s_half, (0, 0, 0))
@i_skipet
def r_half(P):
    lyktesnor(P, (.1, 13.0, 5.4), (0, 12.6, 14), 4, .5, 1.6); garn(P, (3.95, 6.0, 9.0), ZU, E_, 3.6, 2.2, '#3f3f34', ut=.1); garn(P, (-3.95, 6.0, 12.5), ZU, W_, 3.6, 2.2, '#4a4032', ut=.1)
    for i in range(3): bow(P, 2.6-.75*i, 7.0, .33, .95, random.choice(('#7a3f26', '#46504c')), .1)
    stige(P, (-1.6, .1, 7.2), (-1.6, 6.3, 7.8), N_, .5)
def s_tide(P): pass
def s_summer(P): kvist(P, (0, 3.35, -2.0), N_, 1.5, 1.1, 1.7, '#b9b3a0', AMBER, tr='#5f7f8a')
@hus('summer_house', s_summer)
def r_summer(P):
    skodder(P, (-1.9, 1.7, -2.4), XU, N_, .8, .9, '#3f6470') if 0 else None; P.box((-2.6, .35, -2.9), (1.6, .5, .5), '#6a5a48', skip='d')
    for i in range(9): P.spike((-3.2+.15*i, .55, -2.9), (-3.2+.15*i, rnd(.8, 1.05), -2.95), .07, ['#3f5a2a', random.choice(('#c0b04a', '#b0506a', '#d8d0c0'))], ao=False)
    lyktesnor(P, (-3.4, 2.5, -2.9), (3.4, 2.5, -2.9), 5, .25, .9)
def s_rorbu(P): stokk(P, (2.0, 2.4, 1.0), E_, 2.8, .1)
@hus('rorbu', s_rorbu)
def r_rorbu(P): garn(P, (2.1, 2.0, -.8), ZU, E_, 1.4, 1.2); boye(P, (-2.1, 2.1, .6), W_, .27)
def s_signe(P): stokk(P, (1.7, 1.8, .5), E_, 2.4, .09)
@hus('signe_hut', s_signe)
def r_signe(P): ved(P, (0, 0, 1.6), XU, S_, 1.8, .9)

# bakingen går gjennom husets egen funksjon: crook og build fanges underveis
def _koble(name, fn, mod):
    stor, smaa, bend = HUS[name]; st = {'b': [], 'm': None}; oc, ob, orf = mod.crook, mod.build, mod.roof
    def crook_(P, lean=(0, 0), sag=0, hw=4, noise_=.05, h=5, tw=0, a=0, ax='x'):
        if stor and not st['b']: stor(P); st['m'] = P.M.copy()
        A = dict(lean=(max(-.05, min(.05, lean[0]*1.7)), max(-.04, min(.04, lean[1]*1.6))), sag=sag*1.45, hw=hw, noise_=noise_*1.35, h=h, tw=tw*1.6, a=a, ax=ax); st['b'].append(A); oc(P, **A)
    def build_(n, P, *a, **k):
        P0 = P[0] if isinstance(P, list) else P
        if not st['b']:
            l = bend or (0, 0, 0); stor and stor(P0); st['m'] = P0.M.copy(); A = dict(lean=l[:2], sag=l[2], hw=6, noise_=.06, h=7); st['b'].append(A); oc(P0, **A)
        k['budget'] = 9999; ob(n, P, *a, **k)
        if smaa:
            Q = Part('Rik'); Q.M = st['m']; random.seed(zlib.crc32(n.encode())+5); smaa(Q)
            for A in st['b']: oc(Q, **A)
            ob('rik_'+n, Q, ao=.6, lo=.42, ground=0, budget=9999, grade=ggrade(amt=.3), var=.16, vs=3)
    def roof_(P, W, D, ye, yr, *a, **k):
        k = dict(k); k['over'] = k.get('over', .45)+.14; k['ox'] = k.get('ox', .4)+.12; orf(P, W, D, ye, yr, *a, **k); sl = (yr-ye)/(D/2); m = max(3, int(W/1.0))
        for s in (-1, 1):
            for i in range(m+1): x = -W/2+W*i/m; P.bar((x, ye-.08, s*D/2), (x, ye-.10-sl*(k['over']-.04), s*(D/2+k['over']-.04)), .08, .13, '#3a322b')
        for s in (-1, 1): P.bar((s*W/2, yr-1.15, 0), (s*(W/2+k['ox']-.05), yr-.28, 0), .1, .12, '#3a322b')
    def f():
        mod.crook, mod.build, mod.roof = crook_, build_, roof_
        try: fn()
        finally: mod.crook, mod.build, mod.roof = oc, ob, orf
    return f
import zlib
for _m in (pr_buildings, pr_harbors, pr_sites):
    for _n, _f in list(_m.JOBS.items()):
        if _n in HUS: JOBS[_n] = _koble(_n, _f, _m)

# ================================================================ blikkfang, ett per havn
def slutt(n, P, em=(), b=9999, **k): build(n, P, em, **dict(dict(ao=1.2, lo=.38, ground=0, budget=b, grade=ggrade(hi=1.6, amt=.45)), **k))
@job
def losvakta():        # Vardhamna: losens utkikk, stablet opp i tre omganger
    P = Part('Losvakta'); W = 3.4
    for x in (-1, 1):
        for z in (-1, 1): P.tube([(x*2.3, -1.2, z*2.2), (x*1.9, 3.0, z*1.8), (x*1.6, 6.2, z*1.5)], [.24, .22, .19], ['#26221f', '#4a4036', '#6b5f4d'], n=6)
    for y, r in ((1.6, 2.05), (4.2, 1.8)):
        for a, b in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))): P.bar((a[0], y-1.1, a[1]), (b[0], y+1.2, b[1]), .1, .14, TJ); P.bar((a[0], y+1.2, a[1]), (b[0], y+1.25, b[1]), .12, .16, GR)
    plankfloor(P, 5.6, 5.4, 6.2, 11)
    for k in 'nsew': n, u = U[k]; o = n*1.7; wallv(P, o-u*1.7, o+u*1.7, 6.25, 8.7, 11, n, '#64291f', .55, seg=1)
    leaf(P, (.7, 6.28, -1.7), XU, N_, .85, 1.75, '#2f4a44', LYS, lit=AMBER); win(P, (-.7, 7.5, -1.7), XU, N_, .8, .9, AMBER, trim=LYS); [win(P, (s*1.7, 7.5, 0), ZU, (s, 0, 0), 1.1, .9, AMBER, trim=LYS, nx=3) for s in (-1, 1)]
    tarn(P, 0, 0, 2.3, 8.4, 12.6, 3.6, '#8a8274', AMBER, sider='nsew', tr='#64291f', lean=(.7, .3)); P.loft([[V((x*w, y, z*w)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((8.45, 2.35), (8.6, 2.35), (9.7, 1.2))], ['#2f3436', '#3d4246', '#4a5054'])
    for k in 'nsew':
        n, u = U[k]; o = n*2.65
        for i in range(5): p = o+u*(-2.65+5.3*i/4); P.bar(p+UP*6.2, p+UP*7.2, .08, .08, GR, up=n)
        for h in (6.7, 7.18): P.bar(o-u*2.65+UP*h, o+u*2.65+UP*(h+rnd(-.05, .05)), .06, .08, GR)
    trapp(P, (-2.0, 0, 5.6), (-2.0, 3.0, 2.9), 1.0, rekk=1); P.box((-2.0, 3.0, 2.4), (1.4, .1, 1.2), GR); trapp(P, (-2.6, 3.0, 2.2), (2.2, 6.2, 2.2), .9, rekk=1); bod(P, (0, 0, -1.5), XU, N_, 3.0, 1.5, 2.6, '#4f4338')
    P.tube([(2.4, 6.2, -2.4), (2.6, 13.5, -2.5)], [.1, .06], GR, n=5); P.bar((1.5, 11.0, -2.45), (3.7, 11.2, -2.55), .08, .08, GR)
    for i, c in enumerate(('#7d2a22', '#a79c84', '#33463f')): a = V((2.55, 12.9-1.0*i, -2.5)); P.grid([[a+V((.45*j, .12*sin(j*1.7+i)-h, .18*sin(j*1.1))) for j in range(4)] for h in (0, .7)], c, ('ref', (0, 0, -1)), both=sh(c, .7))
    P.lathe((-2.2, 7.25, -2.2), [(.05, 0), (.05, .3)], IRON, n=5); P.tube([(-2.5, 7.65, -2.0), (-1.9, 7.75, -2.6)], [.07, .11], '#8a6536', n=7)      # kikkert
    crook(P, (.028, -.018), .0, 4, .14, 10); slutt('losvakta', P, [('Lys', (0, 11.6, 0), None)])
@job
def fiskekran():       # Skjelvika: løpekran med jernfisk
    P = Part('Fiskekran'); c = '#6a3a26'
    for x in (-1, 1):
        for z in (-1, 1): P.box((x*2.6, .3, z*2.1), (1.0, .9, 1.0), '#5c5d58', wob=.04); P.bar((x*2.6, .5, z*2.1), (x*1.5, 9.0, z*1.2), .3, .3, c, up=ZU)
        for y0, y1 in ((.8, 3.4), (3.4, 6.2), (6.2, 8.8)): f = lambda y: lerp(2.1, 1.2, y/9); g = x*lerp(2.6, 1.5, y0/9), x*lerp(2.6, 1.5, y1/9); P.bar((g[0], y0, -f(y0)), (g[1], y1, f(y1)), .1, .12, '#4a332a'); P.bar((g[0], y0, f(y0)), (g[1], y1, -f(y1)), .1, .12, '#4a332a'); P.bar((g[1], y1, -f(y1)), (g[1], y1, f(y1)), .14, .16, c)
    for z in (-1, 1):
        for y0, y1 in ((3.4, 6.2), (6.2, 8.8)): f = lambda y: lerp(2.6, 1.5, y/9); g = z*lerp(2.1, 1.2, y0/9), z*lerp(2.1, 1.2, y1/9); P.bar((-f(y0), y0, g[0]), (f(y1), y1, g[1]), .1, .12, '#4a332a'); P.bar((f(y0), y0, g[0]), (-f(y1), y1, g[1]), .1, .12, '#4a332a')
    P.box((0, 9.1, 0), (3.6, .25, 3.0), '#4a4440'); tarn(P, .6, 0, 2.0, 9.2, 12.2, 1.5, '#5a4a40', AMBER, sider='nsew', tr='#4a4440', kl='#4a342a', lean=(.1, 0), kn=False)
    # bom
    for s in (-1, 1): P.bar((3.6, 9.9, s*.6), (-9.0, 12.4, s*.25), .16, .22, c); P.bar((1.5, 13.0, s*.5), (-8.6, 12.5, s*.2), .06, .06, IRON)
    for i in range(9): q = i/9; q2 = (i+1)/9; a, b = lerp(3.6, -9, q), lerp(3.6, -9, q2); y, y2 = lerp(9.9, 12.4, q), lerp(9.9, 12.4, q2); P.bar((a, y, -lerp(.6, .25, q)), (b, y2, lerp(.6, .25, q2)), .08, .1, '#4a332a')
    P.box((3.7, 9.6, 0), (1.3, 1.2, 1.6), '#4d4e4a', wob=.03); P.rope((-8.7, 12.3, 0), (-8.7, 9.0, 0), .05, '#8a7550', seg=2)
    P.torus((-8.7, 8.8, 0), .28, .07, RUST, axis='z', n=8, m=4)
    # fisken: klinkede plater
    o = V((-8.7, 6.2, 0)); R = []
    for y, w, d in ((2.3, .06, .05), (1.9, .45, .28), (1.1, .85, .5), (.1, .95, .55), (-.9, .6, .36), (-1.7, .2, .14)): R.append([o+V((sin(2*pi*i/8)*w, y, cos(2*pi*i/8)*d)) for i in range(8)])
    P.loft(R, lambda p: mix('#5a5f5c', RUST, max(0, nz(p, 1.6)+.45)), jit=.2)
    for s in (-1, 1): P.quad([o+V((s*.08, -1.6, 0)), o+V((s*1.0, -2.6, 0)), o+V((s*.35, -2.3, 0))], S_, '#6a3a26', both='#6a3a26')
    P.quad([o+V((.9, .8, 0)), o+V((1.5, .1, 0)), o+V((.9, -.4, 0))], S_, '#6a3a26', both='#6a3a26')
    for s in (-1, 1): P.lathe(o+V((-.35, 1.35, s*.46)), [(.17, -.05), (.17, .05)], '#8a6536', n=8, axis='z'); P.quad([o+V((-.35+sin(-s*2*pi*i/6)*.1, 1.35+cos(2*pi*i/6)*.1, s*.53)) for i in range(6)], (0, 0, s), AMBER, mat=1)
    stige(P, (2.9, .5, 0), (1.75, 9.0, 0), E_, .5); crook(P, (.01, .006), 0, 6, .06, 10); slutt('fiskekran', P, [('Lys', (-8.7, 7.0, 0), None)], vs=1.4)
@job
def stopul():          # Klokkarhamna: støpul, bygd for ei klokke som er for stor
    P = Part('Stopul'); c = '#2a2723'
    for k in 'nsew':
        n, u = U[k]; f = lambda y: lerp(2.6, 1.55, smooth(0, 5.5, y))
        for i in range(10):
            q0, q1 = (i/10-.5)*2, ((i+1)/10-.5)*2; k_ = weather(c, .4, '#5a5a50'); P.grid([[n*f(y)+u*q*f(y)+UP*y+n*(.05*(i % 2)) for q in (q0, q1)] for y in (-.4, 1.4, 3.4, 5.6)], [sh(k_, .6)]*2+[sh(k_, .8)]*2+[k_]*4, n)
    P.loft([[V((x*lerp(2.6, 1.55, smooth(0, 5.5, y))*.99, y, z*lerp(2.6, 1.55, smooth(0, 5.5, y))*.99)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (-.4, 1.4, 3.4, 5.6)], '#1a1815')
    P.loft([[V((x*w, y, z*w)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((5.4, 2.25), (5.55, 2.25), (6.4, 1.5))], ['#1f1d1a', '#35393c', '#3d4246'])
    leaf(P, (0, 0, -2.52), XU, N_, 1.1, 2.0, '#3b2420', GR)
    for x in (-1, 1):
        for z in (-1, 1): P.bar((x*1.4, 6.2, z*1.4), (x*1.5, 9.8, z*1.5), .26, .26, '#4a4036', up=ZU); P.bar((x*1.4, 7.4, z*1.4), (x*.6, 9.7, z*1.45), .12, .14, '#4a4036')
    for s in (-1, 1): P.bar((-1.6, 9.7, s*1.5), (1.6, 9.7, s*1.5), .24, .26, '#4a4036'); P.bar((s*1.5, 9.7, -1.6), (s*1.5, 9.7, 1.6), .24, .26, '#4a4036')
    P.bar((-1.7, 9.5, 0), (1.7, 9.5, 0), .3, .34, '#3a332c')
    P.lathe((0, 6.75, 0), [(1.28, 0), (1.3, .1), (1.02, .5), (.86, 1.3), (.74, 2.0), (.45, 2.4), (.12, 2.5), (.1, 2.75)], ['#3a4a3c', '#5d6b50', '#4d5a44', '#5d5a3c', '#4a4c38', '#5d6b50', '#3a4a3c', '#2f2b22'], n=12, jit=.14, cap0=False); P.lathe((0, 6.77, 0), [(1.29, -.01), (.7, 1.4), (0, 1.8)], '#14120f', n=12, cap0=False, cap1=False, out=lambda p: V((-p.x, -.3, -p.z)))
    P.blob((.15, 6.6, -.1), .26, '#1f1d1a', seg=7, rings=5); P.bar((.15, 6.7, -.1), (0, 8.2, 0), .09, .09, '#1f1d1a')
    P.quad([(.55, 6.9, -1.0), (.62, 6.88, -.99), (.42, 7.9, -.78), (.5, 7.6, -.84)], N_, '#0f0e0c', ao=False)      # sprekken
    t = spir(P, (0, 9.9, 0), 1.65, 6.4, 4, .75, '#33383a', (.9, .5), .22)
    for q in (-1, 1): P.bar(t+UP*.35, t+UP*.35+V((q*.4, 0, q*.05)), .05, .06, IRON)
    P.rope((.15, 6.4, -.1), (.2, 1.2, -3.2), .035, '#8a7550', sag=.2, seg=4, n=4)
    for i in range(9): a = rnd(0, 6.28); lathe_lys(P, (cos(a)*rnd(2.9, 3.6), .0, -abs(sin(a))*rnd(2.9, 3.6)))
    crook(P, (.03, .015), 0, 4, .1, 10); slutt('stopul', P)
def lathe_lys(P, p):
    p = V(p); h = rnd(.12, .3); P.lathe(p, [(.05, 0), (.04, h)], '#c9c0a0', n=5, cap0=False); P.lathe(p+UP*(h+.03), [(0, -.02), (.028, .03), (0, .11)], ['#e08a30', '#ffc860', '#ffe9a8'], n=4, mat=1, jit=0)
@job
def paletarn():        # Flåtehamna: hytter stablet oppå hverandre på påler, som en fugl
    P = Part('Paletarn')
    for x, z in ((-2.2, -1.8), (2.2, -1.8), (-2.2, 1.8), (2.2, 1.8), (0, -2.4), (0, 2.4)): P.tube([(x*1.5+rnd(-.2, .2), -5, z*1.5), (x*.95+rnd(-.3, .3), 2.2, z*.95), (x, 4.4, z)], [.2, .17, .15], [sh(BOG, .5), sh(BOG, .8), BOG], n=5)
    for i in range(6): a = i*1.05; b = a+1.05; P.bar((cos(a)*2.7, 1.0+rnd(0, .6), sin(a)*2.3), (cos(b)*2.4, 3.4, sin(b)*2.1), .09, .1, sh(BOG, .8))
    def hytte(x, y, z, W, D, h, th, r, lit=FISHY):
        o = P.M; P.M = o @ T((x, y, z)) @ RY(r); plankfloor(P, W+1.5, D+1.5, 0, 7)
        for a, b, n in (((-W/2, 0, -D/2), (W/2, 0, -D/2), N_), ((-W/2, 0, D/2), (W/2, 0, D/2), S_), ((W/2, 0, -D/2), (W/2, 0, D/2), E_), ((-W/2, 0, -D/2), (-W/2, 0, D/2), W_)): wallv(P, a, b, .05, h+.25, 6, n, '#5a5038', .6, seg=1)
        pr_harbors.thatch(P, W, D, h, h+th, .65, ny=3, ridge=.15); win(P, (-.6, h*.55, -D/2), XU, N_, .7, .7, lit, trim=BOG); win(P, (W/2, h*.55, 0), ZU, E_, .6, .6, lit, trim=BOG); win(P, (-W/2, h*.55, 0), ZU, W_, .6, .6, lit, trim=BOG); leaf(P, (.6, .05, -D/2), XU, N_, .7, 1.45, '#7a6a44', BOG); P.M = o
    hytte(0, 4.4, 0, 3.8, 3.2, 2.1, 2.2, 6); 
    for x, z in ((-1.2, -1.0), (1.2, -1.0), (-1.2, 1.0), (1.2, 1.0)): P.tube([(x*1.3, 4.6, z*1.3), (x+.35, 8.0, z)], .11, BOG, n=5)
    hytte(.35, 8.0, 0, 2.7, 2.4, 1.9, 2.0, -14); hytte(2.7, 6.6, .3, 1.5, 1.6, 1.6, 1.5, 24)
    for x, z in ((-.7, -.6), (.8, .6)): P.tube([(x*1.4+.35, 8.2, z*1.5), (x+.1, 11.2, z)], .09, BOG, n=5)
    P.lathe((.1, 11.2, 0), [(.9, 0), (1.15, .15), (1.25, .85), (1.15, .85), (.95, .2)], [BOG, sh(BOG, .8), GR, GR, '#2a251c'], n=8, cap1=True); P.tube([(.1, 11.0, .3), (.4, 15.2, .1)], [.1, .05], BOG, n=5)
    for i in range(3): fishlamp(P, (.25+cos(i*2.1)*.55, 14.6-.9*i, sin(i*2.1)*.55), 1.9)
    stige(P, (-.5, -.2, -4.4), (-.4, 4.5, -2.4), N_, .7, c=BOG); stige(P, (1.7, 4.5, -2.0), (1.2, 8.1, -1.6), N_, .55, c=BOG); stige(P, (-.8, 8.1, -1.6), (-.5, 11.4, -.9), N_, .5, c=BOG)
    for a, b in (((-2.9, 6.0, -2.2), (-3.9, .4, -3.4)), ((2.9, 6.2, 2.0), (4.2, .2, 3.2))): garn_ned(P, a, b)
    for i in range(16): a = rnd(0, 6.28); p = V((cos(a)*2.5, 4.4, sin(a)*2.2)); P.spike(p, p-UP*rnd(.6, 2.0), .1, ['#4d4a28', '#6b5f30'], ao=False)
    crook(P, (.03, .01), 0, 4, .16, 10); slutt('paletarn', P, [('Lys', (.25, 14.0, 0), None)])
def garn_ned(P, a, b, w=1.8, c='#4a4a30'):
    a, b = V(a), V(b); d = b-a; u = UP.cross(V((d.x, 0, d.z))).normalized(); rows = [[a.lerp(b, j/4)-UP*.5*sin(pi*j/4)+u*(i/5-.5)*w*(1+.5*j/4)+V((rnd(-.06, .06), rnd(-.06, .06), 0)) for i in range(6)] for j in range(5)]
    P.grid(rows, lambda p: sh(c, rnd(.65, 1.25)), ('ref', (d.x, .4, d.z)), both=sh(c, .55))
    for i in range(6): P.blob(rows[4][i], .1, random.choice(('#a5402a', '#b08a3a', '#a7a08a')), seg=6, rings=3)
@job
def skrueport():       # Kroghs vrak: port av spant, plater og skipsskruen
    P = Part('Skrueport')
    for s in (-1, 1): P.tube([(s*4.2, -.8, 0), (s*4.5, 3.0, .1), (s*3.7, 6.2, 0), (s*2.0, 8.3, -.1), (0, 9.0, 0)], [.36, .32, .28, .24, .22], ['#3b1d14', '#5a3626', '#6a3a26', '#7d4a2c', '#6a3a26'], n=5); P.box((s*4.4, .2, 0), (1.6, 1.1, 1.6), '#4d4a46', wob=.08)
    for i in range(7):
        s = -1 if i % 2 else 1; y = .9+.75*i*.8; P.quad([(s*4.0, y, -.25), (s*rnd(5.4, 6.4), y+rnd(-.2, .2), -.2), (s*rnd(5.0, 6.2), y+1.3, -.15), (s*3.9, y+1.2, -.25)], N_, mix('#4a4440', RUST, rnd(0, 1)), both=mix('#33241d', RUST, rnd(0, .5)))
    o = V((0, 9.6, -.3)); P.lathe(o, [(.62, -.7), (.7, -.3), (.62, .5), (.2, .8)], ['#4a3a26', '#8a6a3a', '#7a5a30', '#4a3a26'], n=9, axis='z')
    for i in range(4):
        a = i*pi/2+.35; d = V((cos(a), sin(a), 0)); w = V((-sin(a), cos(a), 0)); f = lambda r, k: o+d*r+w*k+ZU*(.35*k)
        P.quad([f(.5, -.25), f(1.3, -.75), f(2.3, -.8), f(2.9, -.15), f(2.6, .5), f(1.4, .5), f(.5, .25)], N_, lambda p: mix('#8a6a3a', '#4a6a58', max(0, nz(p, 1.2)+.2)), both='#5a4426')
    for s in (-1, 1): kjede(P, (s*3.6, 6.4, -.2), (s*7.6, .1, -1.6), 20, .27)
    for s in (-1, 1): lantern(P, (s*2.6, 5.6, -.3), 3.0); P.rope((s*2.6, 7.6, 0), (s*2.6, 6.2, -.3), .02, IRON, seg=1)
    P.box((0, 6.6, -.1), (3.6, .8, .12), '#3a2c24', wob=.05); text(P, 'KROGH', (0, 6.6, -.2), W_, .52, '#b5a078', N_, w=.18)
    for x in (-1.5, 1.5): P.rope((x, 8.5, 0), (x, 7.0, -.1), .025, IRON, seg=1)
    crook(P, (.012, .0), 0, 6, .12, 9); slutt('skrueport', P, grade=rust(.5))
def kjede(P, a, b, n, r=.24):
    a, b = V(a), V(b); d = (b-a)/n
    for i in range(n): p = a+d*(i+.5)-UP*1.3*((i+.5)/n)*(1-(i+.5)/n)*2; P.torus(p, r, r*.27, mix('#3a3230', RUST, rnd(0, 1)), axis='x' if i % 2 else 'z', n=7, m=4)
@job
def loddstativ():      # Nullkaia: tre bein, ett lodd, helt i vater. det eneste som er rett i hele verden
    P = Part('Loddstativ'); c = '#a9aca0'; t = V((0, 13.5, 0))
    for i in range(3):
        a = 2*pi*i/3+pi/2; b = V((cos(a)*4.6, -.6, sin(a)*4.6)); d = b-t
        for j in range(9): P.bar(t+d*j/9, t+d*(j+1)/9, .3, .3, '#1f2326' if j % 2 else c, up=ZU, jit=.02)
        P.lathe((b.x, 0, b.z), [(.8, -.6), (.8, .25), (.6, .3)], '#8a8c88', n=12)
    for y, k in ((4.5, .665), (9, .333)):
        q = [V((cos(2*pi*i/3+pi/2)*4.6*k*1.0, y, sin(2*pi*i/3+pi/2)*4.6*k)) for i in range(3)]
        for i in range(3): P.bar(q[i], q[(i+1) % 3], .12, .12, c)
    P.lathe(t, [(.55, -.35), (.6, 0), (.5, .3), (.12, .5), (.1, 1.6), (0, 1.7)], ['#8a7038', '#b0925a', '#8a7038', '#6b5a30', '#6b5a30', '#6b5a30'], n=12); P.rope(t, (0, 3.6, 0), .035, '#d0ccba', seg=1, n=4)
    P.lathe((0, 1.0, 0), [(0, 0), (.16, .35), (.62, 1.7), (.66, 2.0), (.5, 2.3), (.14, 2.45), (.12, 2.7)], ['#5a4a26', '#8a7038', '#b0925a', '#c9aa6a', '#8a7038', '#6b5a30', '#6b5a30'], n=14, jit=.04)
    P.lathe((0, 0, 0), [(1.9, -.4), (1.9, .16), (1.7, .16), (1.7, -.05)], c, n=24, cap0=False, cap1=False, jit=.02); P.lathe((0, 0, 0), [(1.7, .05), (0, .05)], '#0b0c0d', n=24, cap0=False, cap1=False, ao=False)
    for i in range(24): a = 2*pi*i/24; d = V((cos(a), 0, sin(a))); P.bar(d*1.95+UP*.12, d*(2.5 if i % 6 == 0 else 2.2)+UP*.12, .05, .04, '#1f2326')
    slutt('loddstativ', P, ao=.5, grade=None, var=.04, vs=1)
@job
def maistang():        # Umaløya: noen har pyntet, og ingen har danset
    P = Part('Maistang'); P.tube([(0, -.6, 0), (0, 9.5, 0)], [.16, .1], ['#d8d4c4', '#e0dccb'], n=8); G = ('#4f7a35', '#5f8a3f', '#3f6a30')
    def krans(ce, R, ax, k=26):
        for i in range(k):
            a = 2*pi*i/k; d = V((cos(a), 0, sin(a))) if ax == 'y' else V((cos(a), sin(a), 0)); P.blob(V(ce)+d*R, (.17, .15, .17), sh(random.choice(G), rnd(.8, 1.2)), seg=5, rings=3, ao=False)
            if i % 2 == 0: P.blob(V(ce)+d*(R+.13)+UP*.05-ZU*.1, .075, random.choice(('#d8c04a', '#c05a6a', '#e0dccb', '#6a7ab0')), seg=5, rings=3, ao=False)
    krans((0, 7.6, 0), 1.7, 'y', 30); P.bar((-2.0, 8.6, 0), (2.0, 8.6, 0), .09, .09, '#d8d4c4'); krans((-1.6, 7.85, .0), .55, 'z', 14); krans((1.6, 7.85, 0), .55, 'z', 14); krans((0, 9.7, 0), .3, 'z', 9)
    for i in range(12):
        a = 2*pi*i/12; e = V((cos(a)*4.4, .0, sin(a)*4.4)); c = ('#c05a5a', '#d8c04a', '#e0dccb', '#5a7ab0')[i % 4]; u = V((-sin(a), 0, cos(a)))*.07; top = V((cos(a)*1.65, 7.5, sin(a)*1.65)); m = top.lerp(e, .55)-UP*.35
        P.grid([[top-u, top+u], [m-u, m+u], [e-u, e+u]], c, ('ref', (cos(a), .6, sin(a))), both=sh(c, .8)); P.box((e.x, .1, e.z), (.12, .3, .12), '#e0dccb')
    slutt('maistang', P, ao=.4, lo=.55, var=.05, grade=None, sat=1.1)

# ================================================================ løsøre til tunene
def lite(n, P, **k): build(n, P, **dict(dict(ao=.5, lo=.4, ground=0, budget=9999, var=.18, vs=4, grade=ggrade(hi=.6, amt=.4)), **k))
@job
def skigard():         # 4 m langs x
    P = Part('Skigard')
    for i in range(4):
        x = -2+1.33*i; P.bar((x, -.5, -.07), (x+rnd(-.1, .1), 1.35+rnd(-.1, .15), -.1), .07, .07, GR, up=ZU); P.bar((x+.05, -.5, .09), (x+rnd(-.1, .1), 1.3+rnd(-.1, .2), .1), .07, .07, GR, up=ZU)
    for i in range(11): x = -2.5+.38*i; a = V((x, rnd(-.02, .1), rnd(-.05, .05))); P.tube([a, a+V((1.75, rnd(1.0, 1.25), 0))], [.05, .035], weather('#6b5f4d', .6), n=4)
    lite('skigard', P)
@job
def stakitt():
    P = Part('Stakitt'); P.bar((-1.6, .35, .05), (1.6, .3, .05), .05, .09, GR); P.bar((-1.6, .9, .05), (1.6, .86, .05), .05, .09, GR)
    for i in range(13):
        if i in (4, 9): continue
        x = -1.55+.26*i; h = 1.15+rnd(-.12, .08); l = rnd(-.06, .06) if i != 7 else .3; P.box((x, h/2, 0), (.13, h, .03), weather('#8a8274', .7), rot=RZ(math.degrees(l))); 
    lite('stakitt', P)
@job
def garnvegg():        # garn til tørk mellom tre stolper, 6 m
    P = Part('Garnvegg'); X = (-3, 0, 3); H = (2.5, 2.75, 2.4)
    for x, h in zip(X, H): P.tube([(x, -.6, 0), (x+rnd(-.15, .15), h, 0)], [.09, .07], ['#3a332c', GR], n=5); P.tube([(x, 1.5, .02), (x+rnd(-.2, .2), -.1, 1.1)], .05, GR, n=4); P.bar((x-.3, h-.08, 0), (x+.3, h-.05, 0), .06, .06, GR)
    for i in range(2):
        c = ('#3f4a40', '#5a4a34')[i]; R = []
        for j in range(5): R.append([V((lerp(X[i], X[i+1], q/6), lerp(lerp(H[i], H[i+1], q/6)-.12-.28*sin(pi*(q/6)), .1+.25*abs(sin(q*1.3+i)), j/4), -.03+.32*(j/4)*sin(q*.9+i))) for q in range(7)])
        P.grid(R, lambda p: sh(c, rnd(.65, 1.25)), S_, both=sh(c, .8))
        for q in range(7): P.blob(R[0][q]-ZU*.05, .1, sh(random.choice(('#a5402a', '#b08a3a', '#a7a08a', '#5f7a70')), rnd(.7, 1.1)), seg=6, rings=4)
    lite('garnvegg', P)
@job
def lyktesnor_():
    P = Part('Lyktesnor')
    for s in (-1, 1): P.tube([(s*3.5, -.6, 0), (s*3.45, 1.8, .05), (s*3.6, 3.5, 0)], [.1, .08, .06], ['#3a332c', GR, GR], n=5); P.blob((s*3.5, .05, 0), (.4, .22, .4), '#55564f', seg=6, rings=3, wob=.15); P.rope((s*3.58, 3.2, 0), (s*4.5, 0, .3), .015, '#3a332b', seg=1)
    lyktesnor(P, (-3.58, 3.4, 0), (3.58, 3.4, 0), 4, .5, 1.5); lite('lyktesnor', P)
JOBS['lyktesnor'] = JOBS.pop('lyktesnor_')
@job
def plankegang():      # 4 m langs z, ligger i gjørma
    P = Part('Plankegang')
    for s in (-1, 1): P.box((s*.5, .02, 0), (.12, .14, 4.0), TJ, skip='d')
    for i in range(11):
        if i == 7: continue
        P.box((rnd(-.05, .05), .1, -1.82+.365*i), (1.5+rnd(-.15, .2), .05, .3), weather('#6b5f4a', .6), rot=RY(rnd(-4, 4)), wob=.012, skip='d')
    lite('plankegang', P)
@job
def kvelvet():         # halv båt på høykant, brukt som skur
    P = Part('Kvelvet'); H = Hull(6.4, [(0, .05), (.2, .8), (.5, 1.15), (.8, 1.0), (1, .6)], [(0, 1.3), (.5, .95), (1, 1.1)], [(0, .1), (.5, 0), (1, .05)], [(0, .1), (.5, .7), (1, .5)], [(0, .5), (1, 0)])
    H.strakes(P, [.0, .12, .25, .4, .55, .68], [0, .25, .5, .75, 1], lambda j, t, s: weather('#64291f' if j > 2 else '#4a4036', .6), inner='#2a221c'); H.stem(P, 0, [0, .3, .6, 1], .12, .12, GR); P.warp(lambda p: V((p.x*1.35, -p.z-.95, p.y*1.3-.9)))
    P.box((0, 1.15, .15), (2.4, .06, .5), GR); [bow(P, -.55+.6*i, .1, .24, .6, ('#7a3f26', '#46504c')[i % 2]) for i in range(2)]; coil(P, .7, 0, .15, .28, 4); crook(P, (.03, 0), 0, 3, .05, 4); lite('kvelvet', P)
@job
def kassetarn():
    P = Part('Kassetarn')
    for x, z, k in ((0, 0, 5), (.95, .05, 3), (-.95, .1, 4), (.4, -.75, 2)):
        for i in range(k): o = P.M; P.M = o @ T((x+rnd(-.05, .05), .3*i, z+rnd(-.05, .05))) @ RY(rnd(-9, 9)); c = weather('#7d6a50', .5); P.box((0, .15, 0), (.9, .27, .56), [sh(c, .6)]*4+[c]*4, skip='d'); P.box((0, .285, 0), (.82, .02, .48), '#7d8a88' if i == k-1 and x < .3 else '#2a241e', skip='d'); [P.box((0, y, q*.29), (.94, .05, .02), sh(c, 1.2)) for y in (.06, .23) for q in (-1, 1)]; P.M = o
    for i in range(7): P.blob((rnd(-.3, .3), 1.53, rnd(-.1, .2)), (.2, .045, .06), '#8f9ea0', seg=5, rings=3, rot=RY(rnd(-40, 40)).to_3x3(), ao=False)
    lite('kassetarn', P)
@job
def tonnestabel():
    P = Part('Tonnestabel')
    def ligg(x, y, z, c, s=1): P.lathe((x, y, z), [(.25*s, -.46), (.32*s, -.2), (.33*s, 0), (.32*s, .2), (.25*s, .46)], [sh(c, .7), c, sh(c, 1.1), c, sh(c, .8)], n=9, axis='z', jit=.14); [P.lathe((x, y, z), [(.325*s, h-.03), (.325*s, h+.03)], IRON, n=9, axis='z', cap0=False, cap1=False) for h in (-.25, .25)]
    for x, y in ((-.7, .33), (0, .33), (.7, .33), (-.35, .92), (.35, .92), (0, 1.5)): ligg(x, y, rnd(-.06, .06), sh(random.choice(('#6d553a', '#5a4632', '#75603f')), rnd(.8, 1.1)))
    barrel(P, 1.55, 0, .1, 1.05, n=8); barrel(P, 1.35, 0, -.7, .9, '#5a4632', n=8); lite('tonnestabel', P)
@job
def boden():           # liten skjev bod
    P = Part('Boden'); W, D = 2.4, 2.0
    for k, w, d in (('n', W, D/2), ('s', W, D/2), ('e', D, W/2), ('w', D, W/2)): n, u = U[k]; wallv(P, n*d-u*w/2, n*d+u*w/2, -.3, 2.3 if k in 'ns' else gab2(2.3, 3.3), 6, n, '#4f4338', .7, seg=1)
    roof(P, W, D, 2.3, 3.3, 'plank', segs=7, over=.35, ox=.3, c='#5a554a', barge=GR); leaf(P, (.3, .05, -D/2), XU, N_, .8, 1.75, '#33463f', GR); garn(P, (-W/2, 1.3, 0), ZU, W_, 1.2, 1.3); boye(P, (-.7, 1.6, -D/2), N_, .22); stokk(P, (W/2, 1.4, .3), E_, 2.6, .08); aarer(P, (W/2, 0, -.7), ZU, E_, 2, 2.2)
    crook(P, (.06, -.04), .12, 1.4, .07, 3.2); lite('boden', P, ao=.8)
def gab2(a, b): return lambda s: a+(b-a)*(1-abs(2*s-1))
@job
def bronn():
    P = Part('Bronn'); P.lathe((0, 0, 0), [(1.05, -.4), (1.0, .3), (.95, .85), (.7, .88), (.68, .3)], ['#3a3a36', '#55564f', '#6b6c66', '#5a5b55', '#1a1a18'], n=11, jit=.25, cap0=False, cap1=False); P.lathe((0, .3, 0), [(.7, 0), (0, 0)], '#0a0d0e', n=11, cap0=False, cap1=False)
    for s in (-1, 1): P.bar((s*1.0, .3, 0), (s*.95, 2.4, 0), .13, .13, TJ, up=ZU)
    P.tube([(-1.1, 1.75, 0), (1.25, 1.75, 0)], .1, GR, n=6); P.bar((1.25, 1.75, 0), (1.25, 1.35, .15), .04, .04, IRON); P.rope((0, 1.7, 0), (0, 1.05, 0), .02, '#8a7550', seg=1); P.lathe((0, .75, 0), [(.13, 0), (.17, .28)], '#55473a', n=7)
    roof(P, 2.1, 1.5, 2.35, 3.1, 'plank', segs=6, over=.2, ox=.2, c='#5a554a', barge=GR); crook(P, (.03, .03), .08, 1.4, .05, 3); lite('bronn', P)
@job
def veiviser():
    P = Part('Veiviser'); P.tube([(0, -.6, 0), (.1, 2.9, 0)], [.09, .06], ['#3a332c', GR], n=5); P.blob((0, .05, 0), (.4, .25, .38), '#55564f', seg=6, rings=3, wob=.15)
    for y, r, l in ((2.6, 12, 1.3), (2.25, 160, 1.1), (1.9, 75, 1.2), (1.5, -40, .9)): d = RY(r).to_3x3() @ XU; o = V((.08, y, 0)); w = UP.cross(d); k = weather('#7d7058', .6); [P.quad([o-d*.2-UP*.11+m*.03, o+d*l-UP*.11+m*.03, o+d*(l+.18)+m*.03, o+d*l+UP*.11+m*.03, o-d*.2+UP*.11+m*.03], m, k) for m in (w, -w)]; P.bar(o-d*.2+UP*.11, o+d*l+UP*.11, .06, .01, sh(k, 1.2))
    lite('veiviser', P)
@job
def kullhaug():        # Skjelvika
    P = Part('Kullhaug')
    for i in range(3): P.blob((rnd(-1, 1)*.9, .1, rnd(-.5, .5)), (rnd(1.0, 1.6), rnd(.7, 1.2), rnd(.9, 1.3)), lambda p: sh('#201d1e', rnd(.6, 1.5)), seg=9, rings=5, wob=.14)
    for i in range(14): a = rnd(0, 6.28); r = rnd(1.4, 2.2); P.blob((cos(a)*r, .06, sin(a)*r*.75), rnd(.08, .2), sh('#201d1e', rnd(.7, 1.5)), seg=5, rings=3, wob=.2)
    P.box((-2.1, .45, 0), (.12, .9, 2.2), GR); P.tube([(1.0, .7, -.9), (1.9, 1.5, -1.3)], .03, GR, n=4); lite('kullhaug', P, grade=None)
@job
def rorbro():          # rør på bukker, 6 m langs x
    P = Part('Rorbro')
    for x in (-2.4, 0, 2.4):
        for z in (-.55, .55): P.bar((x, -.5, z*1.4), (x, 3.0, z*.7), .13, .13, '#4a332a', up=XU)
        P.bar((x, 3.0, -.7), (x, 3.0, .7), .14, .14, '#4a332a'); P.bar((x, .6, -.72), (x, 2.7, .45), .07, .07, '#4a332a')
    for z, r, c in ((-.3, .24, '#6a3a26'), (.28, .17, '#4a4440')): [P.tube([(-3+2*i, 3.1+r, z), (-1+2*i, 3.1+r, z)], r, mix(c, RUST, rnd(0, .6)), n=8, cap0=i == 0, cap1=i == 2) for i in range(3)]; [P.lathe((x, 3.1+r, z), [(r*1.3, -.06), (r*1.3, .06)], '#3a2a22', n=8, axis='x') for x in (-3, -1, 1, 3)]
    for i in range(5): P.spike((rnd(-2.6, 2.6), 3.05, -.3), (rnd(-2.6, 2.6), 2.4, -.3), .05, '#5a5a50', ao=False) if 0 else None
    P.lathe((1.7, 3.9, -.3), [(.05, -.4), (.05, 0)], IRON, n=5); P.torus((1.7, 3.95, -.3), .22, .035, '#7d2a22', axis='y', n=9, m=4); lite('rorbro', P)
@job
def tarestativ():      # Flåtehamna
    P = Part('Tarestativ')
    for x in (-2, 0, 2):
        for s in (-1, 1): P.tube([(x+rnd(-.1, .1), -.5, s*1.1), (x, 2.5, -s*.12)], .06, BOG, n=4)
    for y, z in ((2.4, 0), (1.5, -.42), (1.5, .42)):
        P.tube([(-2.4, y, z), (2.4, y+rnd(-.08, .08), z)], .05, BOG, n=4)
        for i in range(13): x = -2.2+.36*i; P.quad([(x-.1, y+.03, z-.04), (x+.1, y+.03, z-.04), (x+.13, y-.5, z-.1), (x+rnd(-.1, .1), y-rnd(.8, 1.25), z-.04), (x-.12, y-.45, z)], N_, [sh('#5a4a24', f*rnd(.8, 1.2)) for f in (1.1, 1.1, .8, .55, .8)], both='#3a3a1c')
    lite('tarestativ', P)
@job
def ruser():
    P = Part('Ruser')
    for x, z, r in ((-.7, 0, 10), (.6, .3, 70), (0, -.7, -20)):
        o = P.M; P.M = o @ T((x, 0, z)) @ RY(r); R = [(-.8, .1), (-.5, .34), (0, .4), (.5, .36), (.8, .22)]; [P.torus((q, .4, 0), w, .02, '#7d6a48', axis='x', n=9, m=3) for q, w in R]
        for i in range(9): a = 2*pi*i/9; P.tube([(q, .4+sin(a)*w, cos(a)*w) for q, w in R], .013, sh('#7d6a48', rnd(.7, 1.1)), n=3, cap0=False, cap1=False)
        P.M = o
    lite('ruser', P)
@job
def platevegg():       # Kroghs gjerde av skrogplater, 4 m
    P = Part('Platevegg')
    for x in (-2, -.7, .7, 2): P.bar((x, -.5, .1), (x+rnd(-.1, .1), 2.2+rnd(-.2, .4), .1), .12, .12, '#3a302a', up=ZU)
    for i in range(7): x = -1.8+.6*i; w = rnd(.7, 1.05); h = rnd(1.4, 2.4); c = random.choice(('#4a4440', '#6a3a26', '#5a4a40', '#33463f', '#7d4a2c')); P.box((x, h/2-.05, rnd(-.03, .03)), (w, h, .05), [mix(c, '#2a1a14', .5)]*4+[c]*4, rot=RZ(rnd(-6, 6)), wob=.05); [P.box((x+q*w*.38, h*.85, -.05), (.05, .05, .05), '#8a5a3a') for q in (-1, 1)]
    P.torus((.9, 1.4, -.13), .28, .06, '#3a3230', axis='z', n=9, m=4); lite('platevegg', P, grade=rust(.6))
@job
def kjetting():        # svær ankerkjetting på bakken
    P = Part('Kjetting')
    for i in range(15): a = -.2+.24*i; r = 1.5+.1*i; q = V((cos(a)*r, .2, sin(a)*r*.8)); t = math.atan2(cos(a)*.8, -sin(a)); a0 = len(P.v); P.torus((0, 0, 0), .3, .085, mix('#3a3230', RUST, rnd(0, 1)), axis='z' if i % 2 else 'y', n=8, m=4); m_ = T(q) @ RY(-math.degrees(t)) @ Matrix.Scale(1.25, 4, XU); P.warp(lambda p: m_ @ p, a0)
    P.bar((-.2, .1, 0), (.5, 1.6, .1), .2, .2, '#3f3632'); lite('kjetting', P, grade=rust(.5))
@job
def maalebord():       # Nullkaia
    P = Part('Maalebord'); c = '#a9aca0'; P.box((0, .85, 0), (1.8, .06, .8), c); [P.box((x, .4, z), (.07, .86, .07), '#1f2326', skip='u') for x in (-.8, .8) for z in (-.32, .32)]
    P.lathe((-.5, .88, 0), [(.16, 0), (.13, .06), (.05, .1), (.05, .3)], '#8a7038', n=10); P.tube([(-.75, 1.24, .05), (-.25, 1.28, -.05)], [.05, .07], '#8a7038', n=8); [P.box((.1+.3*i, .9, -.1), (.22, .02, .3), '#d0ccba', rot=RY(0), skip='d') for i in range(3)]; ruler_(P); lite('maalebord', P, grade=None, var=.05)
def ruler_(P): [P.box((-.7+.2*i, .895, .3), (.2, .02, .05), '#1f2326' if i % 2 else '#d0ccba', skip='d') for i in range(8)]
@job
def maalesnor():       # kjede mellom hvite stolper, 6 m langs x
    P = Part('Maalesnor')
    for i in range(3): x = -3+3*i; P.box((x, .55, 0), (.12, 1.3, .12), '#b5b8ae'); [P.box((x, .3+.4*j, 0), (.13, .2, .13), '#1f2326', skip='ud') for j in range(2)]
    for i in range(2): P.rope((-3+3*i, 1.1, 0), (3*i, 1.1, 0), .02, '#3a3e40', sag=.16, seg=6)
    lite('maalesnor', P, grade=None, var=.04)
@job
def kaffebord():       # Umaløya: dekket til seks, kaffen er varm
    P = Part('Kaffebord'); W = '#d8d4c4'; P.box((0, .74, 0), (2.4, .05, 1.1), W); P.grid([[V((-1.25+.5*i, .78-(.35 if j in (0, 3) else 0), (-.6, -.55, .55, .6)[j])) for i in range(6)] for j in range(4)], '#e0dccb', ('ref', (0, 1, 0)), both='#b5b09c'); [P.box((x, .36, z), (.08, .74, .08), '#b5b09c') for x in (-1.0, 1.0) for z in (-.4, .4)]
    for i in range(3):
        for s in (-1, 1): x = -.75+.75*i; P.lathe((x, .79, s*.32), [(.11, 0), (.12, .015)], '#e8e4d6', n=8); P.lathe((x, .8, s*.32), [(.04, 0), (.06, .08)], '#5a7ab0', n=7); P.box((x, .42, s*.95), (.45, .05, .42), '#7a5a3a'); P.box((x, .75, s*1.15), (.45, .6, .04), '#7a5a3a'); [P.box((x+q*.19, .2, s*.95+w*.17), (.04, .42, .04), '#6b4e33', skip='ud') for q in (-1, 1) for w in (-1, 1)]
    P.lathe((0, .8, 0), [(.1, 0), (.12, .1), (.08, .25), (.03, .3)], '#5a7ab0', n=8); P.lathe((.45, .8, 0), [(.16, 0), (.17, .08), (.0, .12)], '#b08a4a', n=9); lite('kaffebord', P, grade=None, sat=1.05)
@job
def tangrygg():        # steinrøys med mose, gir kant til klynger av planter
    P = Part('Royser')
    for i in range(12): a = rnd(0, 6.28); r = rnd(0, 1.2); s = rnd(.2, .62)*(1.25-r*.5); P.blob((cos(a)*r*1.5, s*.28, sin(a)*r), (s, s*rnd(.55, .8), s*rnd(.7, 1)), lambda p: mix(sh('#4a4646', rnd(.7, 1.2)), '#48442a', smooth(.15, .6, p.y)*.6), seg=7, rings=4, wob=.16)
    lite('tangrygg', P, grade=None)
