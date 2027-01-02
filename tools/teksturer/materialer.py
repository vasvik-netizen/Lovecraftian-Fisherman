"""Alle flatene. Hver funksjon gir (tone, høyde, dekkfarge, dekke, glans, sidemål i meter).
tone rundt 0 er lysere/mørkere enn modellens egen farge. Dekkfarge og dekke er det som ikke tar farge av modellen: rust, mose, bart tre."""
import numpy as np, math
from pensel import *
import pensel as P
FLATER = []   # (navn, grunnfarge, funksjon, meter)
def flate(navn, farge, meter):
    def d(f): FLATER.append((navn, farge, f, meter)); return f
    return d
def tom(): return np.zeros((P.N, P.N), np.float32)
def legg(o, a, farge, m):
    """legg en dekkfarge (bilde eller hex) over det som er der, med maske m"""
    c = farge if isinstance(farge, np.ndarray) else rgb(farge); m = np.clip(m, 0, 1); na = a+m*(1-a)
    t = (m/np.maximum(na, 1e-4))[..., None]; return o*(1-t)+c*t, na
def ny(): return np.zeros((P.N, P.N, 3), np.float32)+.2, tom()
RUST = ('#24120e', '#3f1e14', '#64301e', '#844426', '#a06232')
def rustfarge(s, sx=26): return ramp(poster(fbm(s, sx, o=3)*.7+strokes(s, [(900, 60, 24, .5, 1.2, 0, 1)])*.3, .16, .36, .6, .84, soft=.02), *RUST)
def mosefarge(s): return ramp(poster(fbm(s, 14, o=3), .25, .55, .82, soft=.02), '#191c14', '#2b2f1d', '#44472a', '#615e38')

def aarer(s, n=1, vri=.05, kvist=5):
    """årringer langs x med kvister. gir (åre 0..1, kvistmaske, kvistavstand)"""
    r = rng(s); y = Y+(ns(s, 200, 45)-.5)*vri; kv = tom(); ring = tom()
    for _ in range(kvist):
        cx, cy, R = r.random(), r.random(), r.uniform(.012, .026)
        dx, dy = (X-cx+.5) % 1-.5, (Y-cy+.5) % 1-.5; d = np.sqrt((dx/2.1)**2+dy**2)
        y = y+np.sign(dy)*R*1.5*np.exp(-(d/R/1.7)**2)*(1-np.exp(-np.abs(dy)/.004)); kv = np.maximum(kv, 1-ss(R*.55, R*.7, d)); ring = np.where(d < R*1.25, .5+.5*np.sin(d/R*22), ring)
    a = at(eq(ns(s+3, 170, 2.2)*.55+ns(s+4, 260, 6)*.45), 0, 0); b = nd.map_coordinates(a, [(y*P.N) % P.N, X*P.N], order=1, mode='grid-wrap')
    return np.where(ring > 0, lerp(b, ring, .55), b).astype(np.float32), kv

@flate('treverk', '#766b5b', 1.6)
def treverk():
    g, kv = aarer(11); fin = ns(15, 120, 1.1); st = strokes(12, [(260, 420, 40, 0, .04, 0, 1), (500, 220, 16, 0, .04, 0, 1)])
    sp = cracks(13, 26, 330, 0, .02, 3.2, .03, 0); f = poster(g, .18, .42, .7, .9, soft=.03)
    h = 3.2*g+1.2*fin-7*sp-2.5*kv; t = .30*(f-.5)+.22*(poster(st, .35, .62)-.5)+.10*(fin-.5)-.30*sp-.20*kv
    o, a = ny(); o, a = legg(o, a, '#8f8a7c', .34*ss(.80, .86, st)*ss(.4, .6, g)); o, a = legg(o, a, '#15100e', .85*np.maximum(sp, .55*kv))
    return t, h, o, a, .10+.1*g
@flate('malt_tre', '#64291f', 1.6)
def malt_tre():
    g, kv = aarer(21, kvist=4); fl = eq(fbm(22, 60, 16, o=5)*.7+ns(23, 150, 3)*.3); fl = warp(fl, 24, .01, 12); bar = ss(.775, .785, fl); kant = ss(.735, .745, fl)-bar
    st = strokes(25, [(300, 300, 46, 0, .08, 0, 1), (500, 150, 20, 0, .1, 0, 1)]); sp = cracks(26, 18, 260, 0, .02, 2.4, .03, 0)*(.4+.6*bar)
    kr = cells(27, 900, w=.01)[1]; kr = (1-ss(1.0, 2.2, kr))*ss(.55, .75, fl)*(1-bar)
    h = 4*(1-bar)+1.6*g*(.25+.75*bar)-5*sp-1.6*kr; t = .20*(poster(st, .3, .6, .85)-.5)+.07*(g-.5)-.16*kr+.20*kant
    o, a = ny(); tre = ramp(poster(g, .2, .5, .8, soft=.03), '#1e1a1c', '#39302d', '#5c5044', '#857a68'); o, a = legg(o, a, tre, bar); o, a = legg(o, a, '#120d0c', .8*sp)
    return t, h, o, a, .32*(1-bar)+.08
def bord(s, n, fuge=5, sidel=True):
    """n bord liggende over hverandre: (fugeavstand i px, bordnummer-tall, y i bordet, endeskjøt)"""
    r = rng(s); b = Y*n; i = np.floor(b).astype(int) % n; f = b-np.floor(b); e = np.minimum(f, 1-f)*1024/n; v = r.random(n).astype(np.float32); sk = r.random(n).astype(np.float32)
    dx = np.abs((X-sk[i]+.5) % 1-.5)*1024; j = (X > sk[i]); return e.astype(np.float32), v[i], f.astype(np.float32), dx if sidel else dx+99, i, j, sk
@flate('dekk', '#5a4c3c', 1.6)
def dekk():
    n = 8; e, v, f, dx, i, j, sk = bord(31, n); g, kv = aarer(32, kvist=9); g = np.stack([np.roll(g, int(k*977) % P.N, 1) for k in range(n)])[i, np.arange(P.N)[:, None], np.arange(P.N)[None]]
    kant = np.minimum(e, dx); fu = 1-ss(2.5, 5, kant); fas = 1-ss(4, 13, kant); v2 = np.where(j, v, (v*7.3) % 1); st = strokes(33, [(400, 260, 34, 0, .05, 0, 1)]); sp = cracks(34, 24, 220, 0, .02, 2.6, .03, 0)
    nag = tom(); rl = tom(); src = []
    for k in range(n):
        for ox in (-.022, .022):
            for q in (.25, .75):
                cx, cy = (sk[k]+ox) % 1, (k+q)/n; d = np.hypot(((X-cx+.5) % 1-.5), ((Y-cy+.5) % 1-.5))*1024; nag = np.maximum(nag, 1-ss(5, 6.5, d)); rl = np.maximum(rl, (1-ss(4, 26, d+8*ns(35, 6)))); src.append((cx, cy))
    slit = np.exp(-((f-.5)/.32)**2); h = 5*(1-fu)-3*fas+2.6*g-5*sp-2*kv+1.5*nag-2.2*slit+3*(v2-.5)
    t = .26*(poster(g, .2, .5, .8, soft=.03)-.5)+.34*(poster(v2, .3, .6, .85)-.5)+.16*(poster(st, .35, .65)-.5)-.12*fas+.10*slit*(st-.3)-.15*kv
    o, a = ny(); o, a = legg(o, a, '#4c2214', .6*rl); o, a = legg(o, a, mosefarge(36), .75*ss(.72, .78, fbm(37, 50, o=4))*(1-ss(6, 26, kant+12*(ns(38, 9)-.5)))); o, a = legg(o, a, '#0c0a0a', np.maximum(fu, .8*sp)); o, a = legg(o, a, '#2a2524', nag)
    return t, h, o, a, .16+.25*slit*(1-fu)
@flate('panel', '#4a3f34', 1.6)
def panel():
    """stående bord med over- og underligger"""
    n = 9; e, v, f, dx, i, j, sk = bord(41, n, sidel=False); g, kv = aarer(42, kvist=8); g = np.stack([np.roll(g, int(k*613) % P.N, 1) for k in range(n)])[i, np.arange(P.N)[:, None], np.arange(P.N)[None]]
    fu = 1-ss(2, 5, e); fl = fbm(43, 70, 14, o=5); bar = ss(.70, .71, fl); st = strokes(44, [(350, 330, 44, 0, .06, 0, 1), (400, 160, 18, 0, .05, 0, 1)]); sp = cracks(45, 26, 260, 0, .02, 2.6, .03, 0)
    h = 6*(1-fu)-3*(1-ss(3, 12, e))+2.4*g*(.4+.6*bar)-5*sp-2*kv; t = .16*(g-.5)+.30*(poster(v, .3, .7)-.5)+.2*(poster(st, .35, .65)-.5)-.10*(1-ss(4, 14, e))-.12*kv
    o, a = ny(); o, a = legg(o, a, ramp(poster(g, .25, .55, .85, soft=.03), '#1e1a1c', '#39302d', '#5a4e43', '#7d715f'), bar*.9); o, a = legg(o, a, '#0b0909', np.maximum(fu, .8*sp))
    return [np.rot90(q, -1).copy() for q in (t, h, o, a, .22*(1-bar)*(1-fu)+.08)]
@flate('skifer', '#33393d', 2.0)
def skifer():
    r = rng(51); R = 10; C = 11; hb = tom(); it = []; ids = []
    for j in range(R-1, -1, -1):   # underste rad tegnes først, raden over dekker overkanten
        for i in range(C):
            w = 1024/C; H = 1024/R; x0 = (i+.5*(j % 2))*w+r.uniform(-4, 4); y0 = j*H; y1 = y0+H*1.0+r.uniform(-7, 9); s = 1.6; hk = [r.uniform(0, 14) for _ in range(4)]
            if r.random() < .10: y1 -= r.uniform(16, 40)
            it.append(([(x0+s, y0-20), (x0+w-s, y0-20), (x0+w-s, y1-hk[0]), (x0+w-s-hk[1], y1), (x0+w*.5, y1+r.uniform(-4, 4)), (x0+s+hk[2], y1), (x0+s, y1-hk[3])], j, i, r.random()))
    # y går nedover taket. Hver stein er tykkest nederst og kaster skygge på neste rad.
    it.sort(key=lambda q: -q[1]); val = polys([(p, .02+v*.96+0) for p, j, i, v in it], 0); inne = polys([(p, 1) for p, *_ in it], 0)
    kn = 1-ss(0, 1, inne); ed = np.abs(val-blur(val, 1.6)); ed = ss(.01, .05, ed)
    fy = (Y*R) % 1; skygge = np.exp(-((fy-.02) % 1)/.13); st = strokes(52, [(500, 150, 40, .3, .5, 0, 1), (700, 70, 16, .2, .6, 0, 1)]); lag = ns(53, 60, 5); mo = fbm(54, 26, o=4); gr = fbm(55, 8, o=3)
    h = 11*fy+5*(val-.5)+2.2*lag+1.6*poster(st, .4, .7)-7*ed; t = .46*(poster(val, .22, .5, .8)-.5)+.20*(poster(st, .3, .62)-.5)-.40*skygge-.22*ed+.08*(lag-.5)
    o, a = ny(); o, a = legg(o, a, mosefarge(56), ss(.80, .815, mo*.75+.25*skygge+.10*ed)); o, a = legg(o, a, ramp(gr, '#6d6a58', '#8f8a72'), .7*ss(.955, .965, fbm(57, 12, o=4))); o, a = legg(o, a, '#4c2214', .45*ss(.93, .97, ns(58, 14, 60))); o, a = legg(o, a, '#0a0a0c', .75*ss(.35, .9, ed)+kn)
    return t, h, o, a, .34*(1-ss(.78, .82, mo))
@flate('torv', '#48442a', 2.0)
def torv():
    st = strokes(61, [(5200, 58, 7, 1.45, .35, 0, 1), (3200, 36, 5, 1.3, .6, 0, 1)]); kl = fbm(62, 44, o=4); fl = strokes(63, [(700, 80, 46, 1, 1.5, 0, 1)])
    h = 7*kl+5*st; t = .42*(poster(st, .3, .6, .86)-.5)+.28*(poster(kl, .3, .7)-.5)+.12*(poster(fl, .4, .7)-.5)
    o, a = ny(); o, a = legg(o, a, ramp(st, '#3a2f1c', '#6e6238', '#9a8a50'), .8*ss(.70, .73, kl+.12*(st-.5))); o, a = legg(o, a, mosefarge(64), .75*(1-ss(.2, .24, kl))); o, a = legg(o, a, '#5a2f22', .8*ss(.92, .93, fl)*ss(.3, .5, st)); o, a = legg(o, a, '#14110d', .75*(1-ss(.10, .16, st)))
    return t, h, o, a, tom()+.03
@flate('blikk', '#4b4f4e', 1.6)
def blikk():
    n = 16; b = .5+.5*np.cos(2*np.pi*X*n); r = rng(71); pl = np.floor(X*2+.0001).astype(int) % 2; sk = np.minimum(Y % 1, 1-Y % 1)*1024; sk2 = np.abs(((Y+.5*pl) % 1)-.5)*1024; sj = ss(0, 5, sk2); xj = np.minimum((X*2) % 1, 1-(X*2) % 1)*512
    src = [((k+.5+.0)/n+.5/n, q) for k in range(n) for q in (.02, .52)]; ru = runs(72, 150, 60, 520, 4, 24, src)+0; ru = np.maximum(ru, runs(73, 70, 60, 400, 3, 16)); m = fbm(74, 46, 80, o=5); fl = eq(m*.72+.28*ru+.10*(1-b)); ru1 = ss(.60, .62, fl); ru2 = ss(.84, .85, fl)
    st = strokes(75, [(420, 220, 26, 1.57, .07, 0, 1)]); bul = ns(76, 70); nag = tom()
    for (cx, cy) in src: d = np.hypot((X-cx+.5) % 1-.5, (Y-cy+.5) % 1-.5)*1024; nag = np.maximum(nag, 1-ss(6, 8, d))
    h = 15*b+4*bul+4*ss(3, 4, sk2)*0+3*nag+1.5*ns(77, 3)*ru1; t = .50*(poster(b, .22, .55, .85, soft=.05)-.5)+.18*(poster(st, .3, .65)-.5)-.32*(1-ss(1, 7, sk2))-.10*(1-ss(1, 5, xj))+.05*(bul-.5)
    o, a = ny(); o, a = legg(o, a, rustfarge(78)*(.62+.55*b[..., None]), ru1*(.80)); o, a = legg(o, a, '#1a0d0a', ru2*.75); o, a = legg(o, a, '#2f2622', .9*nag); o, a = legg(o, a, '#0d0b0b', .8*(1-ss(0, 3.5, sk2)))
    return t, h, o, a, .42*(1-ru1)+.06
def nagler(cx, cy, R):
    d = tom()+99
    for x, y in zip(cx, cy): d = np.minimum(d, np.hypot((X-x+.5) % 1-.5, (Y-y+.5) % 1-.5)*1024)
    return np.sqrt(np.clip(1-(d/R)**2, 0, 1)).astype(np.float32), d
@flate('jern', '#3a3d3c', 2.0)
def jern():
    ry = [0, .5]; lx = []; ly = []
    for q in ry:
        for k in range(16):
            for o_ in (-.028, .028): lx.append((k+.5)/16); ly.append(q+o_)
    for q, y0 in ((.0, .25), (.5, .75)):
        for k in range(-3, 4):
            for o_ in (-.028, .028): lx.append(q+o_); ly.append(y0+k/16)
    na, d = nagler(np.array(lx) % 1, np.array(ly) % 1, 9); hx = (np.floor(Y*2) % 2)*.5; sy = np.abs((Y*2+.5) % 1-.5)*512; sx = np.where(np.abs(((X-hx+.5) % 1)-.5) < .5, np.abs(((X-hx+.5) % 1)-.5)*1024, 99); s = np.minimum(sy, sx)
    src = list(zip(np.array(lx) % 1, np.array(ly) % 1)); ru = np.maximum(runs(81, 130, 50, 420, 4, 18, src), runs(82, 40, 80, 500, 3, 14)); fl = eq(fbm(83, 50, o=5)*.70+.30*ru+.12*np.exp(-d/12)+.10*np.exp(-s/10)); r1, r2 = ss(.70, .71, fl), ss(.90, .91, fl); kant = ss(.665, .675, fl)-r1
    st = strokes(84, [(260, 260, 70, .2, .4, 0, 1), (300, 120, 26, .1, .6, 0, 1)]); bul = ns(85, 90)
    h = 6*bul+9*na+4*(1-r1)+2.5*r1*ns(86, 3)-9*(1-ss(0, 3.5, s))+2*ss(26, 30, s)*-1; t = .24*(poster(st, .3, .62, .88)-.5)+.12*(bul-.5)+.14*kant-.35*(1-ss(0, 4, s))+.10*na-.22*(np.exp(-np.clip(d-9, 0, 99)/5)*(1-(na > 0)))
    o, a = ny(); o, a = legg(o, a, rustfarge(87), r1); o, a = legg(o, a, '#190c09', .8*r2); o, a = legg(o, a, '#5a2a18', .55*ss(.25, .8, ru)*(1-r1)); o, a = legg(o, a, '#0a0909', .85*(1-ss(0, 3, s)))
    return t, h, o, a, .45*(1-r1)+.05
@flate('rust', '#5c2e1e', 1.2)
def rust():
    m = fbm(91, 60, o=6); fl = warp(eq(fbm(92, 34, 22, o=5)), 93, .03, 30); st = strokes(94, [(900, 70, 30, .4, 1.2, 0, 1), (1200, 30, 12, .4, 1.4, 0, 1)]); hu = 1-ss(.06, .075, fl); kr = 1-ss(1, 3, cells(95, 260, w=.05)[1])
    k = poster(fl, .2, .4, .62, .82, soft=.01); h = 9*k+2.5*ns(96, 2.5)-6*hu-2*kr; t = .40*(k-.5)+.24*(poster(st, .35, .68)-.5)+.12*(m-.5)-.18*kr*ss(.4, .7, m)
    o, a = ny(); o, a = legg(o, a, rustfarge(97, 40), .72*ss(.42, .46, m)); o, a = legg(o, a, '#c98a48', .65*ss(.94, .95, st*.5+fl*.5)); o, a = legg(o, a, '#120a08', hu)
    return t, h, o, a, tom()+.05
@flate('mur', '#4d4a48', 2.4)
def mur():
    r = rng(101); p = []; R = 8
    for j in range(R):
        c = r.integers(5, 8); o_ = r.random()
        for i in range(c): p.append(((i+o_+r.uniform(-.17, .17))/c, (j+.5+r.uniform(-.12, .12))/R))
    f1, e, k, v = cells(102, 0, asp=1.55, w=.018, ws=26, pts=p); f = ss(5, 13, e); st = strokes(103, [(700, 130, 46, .3, .7, 0, 1), (900, 56, 20, .4, .9, 0, 1)]); fac = cells(104, 420, w=.02)[3]; sp = cracks(105, 26, 90, .4, 1, 2.2, .3, .3)*f; b = np.sqrt(np.clip(e/60, 0, 1))
    h = 26*b*f+5*fac*f+2*ns(106, 4)-5*sp; t = .40*(poster(v, .2, .5, .8)-.5)+.26*(poster(st, .3, .62, .88)-.5)+.14*(fac-.5)-.25*sp-.10*(1-ss(10, 34, e))
    mo = fbm(107, 40, o=5); o, a = ny(); fu = ramp(fbm(108, 7, o=2), '#1d1a19', '#37312d'); o, a = legg(o, a, fu, 1-f); o, a = legg(o, a, mosefarge(109), ss(.76, .77, mo*.8+.2*np.exp(-e/14))); o, a = legg(o, a, ramp(ns(110, 5), '#7d7a68', '#9a947c'), .75*ss(.955, .96, fbm(111, 16, o=5))*f)
    return t, h, o, a, .10*f
@flate('berg', '#2f2a2b', 5.0)
def berg():
    y = Y+(ns(121, 150, 90)-.5)*.20+.0; lag = nd.map_coordinates(eq(ns(122, 400, 11)*.6+ns(123, 300, 26)*.4), [(y*P.N) % P.N, X*P.N], order=1, mode='grid-wrap'); f1, e, k, v = cells(124, 70, asp=1.7, w=.10, ws=60); f2, e2, k2, v2 = cells(125, 420, asp=1.6, w=.05, ws=36)
    st = strokes(126, [(420, 220, 60, .25, .35, 0, 1), (900, 100, 26, .3, .45, 0, 1), (900, 46, 12, .3, .6, 0, 1)]); sp = np.maximum(1-ss(1.5, 5, e), cracks(127, 22, 260, 1.3, .5, 4, .25, .4)); lp = poster(lag, .15, .35, .55, .78, soft=.02)
    h = 16*lp+20*v+9*v2+2*ns(128, 5)-14*sp; t = .30*(lp-.5)+.28*(poster(v, .3, .6)-.5)+.22*(v2-.5)+.28*(poster(st, .3, .6, .86)-.5)-.34*sp-.10*(1-ss(1, 4, e2))
    mo = fbm(129, 50, 40, o=5); o, a = ny(); o, a = legg(o, a, mosefarge(130), .9*ss(.84, .85, mo*.8+.2*lag)); o, a = legg(o, a, ramp(ns(131, 5), '#76705f', '#968f78'), .7*ss(.965, .97, fbm(132, 14, o=5))); o, a = legg(o, a, '#5a2d1c', .5*ss(.80, .95, runs(133, 60, 120, 600, 8, 34))); o, a = legg(o, a, '#0c0a0b', .8*sp)
    return t, h, o, a, .14*(1-sp)
@flate('puss', '#7d7a72', 2.4)
def puss():
    st = strokes(141, [(300, 260, 90, .1, .6, 0, 1), (500, 110, 36, .1, .8, 0, 1)]); m = fbm(142, 80, o=6); av = ss(.86, .865, m); kant = ss(.835, .84, m)-av; sp = cracks(143, 12, 380, 1.2, .9, 3, .28, .5); ru = runs(144, 70, 100, 700, 5, 30); f1, e, k, v = cells(145, 90, asp=1.6, w=.02); pr = 1-ss(.02, .03, ns(146, 5))
    h = 5*(1-av)+2*ns(147, 4)+2*st-7*sp+7*av*ss(3, 10, e)-3*pr; t = .22*(poster(st, .3, .62, .88)-.5)+.12*(m-.5)-.30*sp+.14*kant-.20*poster(ru, .35, .7)-.2*pr
    o, a = ny(); o, a = legg(o, a, ramp(v*.6+.4*st, '#2a2524', '#4d4643', '#6a615a')*(.35+.65*ss(3, 9, e))[..., None], av); o, a = legg(o, a, '#4c2a1c', .45*ss(.6, .9, ru)); o, a = legg(o, a, mosefarge(148), .7*ss(.93, .935, fbm(149, 50, o=5))); o, a = legg(o, a, '#100d0d', .8*sp)
    return t, h, o, a, .08+.1*ss(.4, .8, ru)
@flate('tau', '#7a6748', .32)
def tau():
    n = 4; r = X*n-Y*2; k = np.floor(r).astype(int) % n; f = r-np.floor(r); prof = np.sqrt(np.clip(1-(2*f-1)**2, 0, 1)); fib = nd.map_coordinates(ns(151, 90, 2.4), [((Y+.9*f*.25+X*2.0*0+f*.10) % 1)*P.N, ((X*1+.0) % 1)*P.N], order=1, mode='grid-wrap')
    tr = .5+.5*np.sin(2*np.pi*(f*3+Y*10)); st = strokes(152, [(700, 110, 14, 1.0, .25, 0, 1)]); lo = strokes(153, [(420, 46, 2.6, .4, 1.2, .5, 1)], 0)
    h = 60*prof+5*tr+4*fib; t = .52*(poster(prof, .35, .62, .85, soft=.04)-.62)+.16*(poster(tr, .4, .75, soft=.06)-.5)+.18*(poster(st, .35, .65)-.5)+.12*(fib-.5)
    o, a = ny(); o, a = legg(o, a, '#0d0a08', .9*(1-ss(.10, .34, prof))); o, a = legg(o, a, '#a8946c', .55*ss(.4, .6, lo)); o, a = legg(o, a, '#2a2a22', .5*ss(.85, .9, fbm(154, 60, o=4)))
    return t, h/2, o, a, tom()+.05
@flate('not', '#4a4a3c', .8)
def notgarn():
    n = 10; u, v = (X+Y)*n, (X-Y)*n; u = u+(ns(161, 40)-.5)*.5; v = v+(ns(162, 40)-.5)*.5; du, dv = np.abs(u-np.round(u)), np.abs(v-np.round(v)); w = .10; tr = np.maximum(1-(du/w)**2, 1-(dv/w)**2); knu = np.clip(1.25-np.hypot(du, dv)/.19, 0, 1); hh = np.clip(np.maximum(np.clip(tr, 0, 1)**.5, 1.2*knu), 0, 1.2)
    vri = .5+.5*np.sin((u-v)*np.pi*5); m = ss(.15, .4, hh); st = strokes(163, [(500, 90, 24, .7, 1, 0, 1)]); under = at(hh, .037, .021)
    h = 16*hh+2*vri*m; t = .30*(poster(hh, .5, .85, soft=.05)-.4)+.14*(vri-.5)*m+.2*(poster(st, .35, .65)-.5)
    o, a = ny(); o, a = legg(o, a, '#0c0b0b', .80*(1-m)); o, a = legg(o, a, '#241f1a', .9*(1-m)*ss(.15, .4, under)); o, a = legg(o, a, mosefarge(164), .8*m*ss(.80, .82, fbm(165, 40, o=4)))
    return t, h, o, a, .15*m
def vev(n, s=0):
    a, b = np.sin(np.pi*X*n), np.sin(np.pi*Y*n); c = (np.floor(X*n)+np.floor(Y*n)) % 2; return np.where(c > 0, np.abs(a)**.5*(.6+.4*np.abs(b)), np.abs(b)**.5*(.6+.4*np.abs(a)))
@flate('seilduk', '#8a7a5a', 2.0)
def seilduk():
    w = vev(200); fold = fbm(171, 60, 200, o=3); st = strokes(172, [(260, 340, 80, 1.5, .3, 0, 1), (500, 130, 30, 1.4, .6, 0, 1)]); s = np.minimum((X*3) % 1, 1-(X*3) % 1)*1024/3; som = 1-ss(8, 10, s); sting = ((Y*64) % 1 < .55)*(1-ss(1.2, 2.2, np.abs(s-6))); fl = fbm(173, 70, 90, o=5)
    lap = tom(); r = rng(174)
    for _ in range(3): cx, cy, a, b = r.random(), r.random(), r.uniform(.05, .09), r.uniform(.05, .10); d = np.maximum(np.abs((X-cx+.5) % 1-.5)/a, np.abs((Y-cy+.5) % 1-.5)/b); lap = np.maximum(lap, 1-ss(.98, 1, d)); sting = np.maximum(sting, (np.abs(d-.9) < .02)*(((X+Y)*48) % 1 < .5))
    h = 1.2*w+16*fold+3*som+3*lap; t = .34*(poster(fold, .25, .5, .78, soft=.03)-.5)+.20*(poster(st, .32, .66)-.5)+.09*(w-.6)-.10*((s > 8) & (s < 13))+.10*lap
    o, a = ny(); o, a = legg(o, a, '#3a2d20', .6*poster(fl, .72, .88)); o, a = legg(o, a, '#1d1713', .8*sting); o, a = legg(o, a, '#5c3a26', .55*poster(runs(175, 60, 100, 700, 6, 30), .4, .75))
    return t, h, o, a, tom()+.05
@flate('ull', '#39302d', .5)
def ull():
    n = 26; c = X*n; k = np.floor(c); f = c-k; m = 26; y = (Y*m+np.abs(f-.5)*1.5) % 1; d = np.sqrt(np.clip(1-((y-.5)/.5)**2, 0, 1))*np.clip(np.sin(np.pi*np.minimum(f, 1-f)*2.0+.35), 0, 1); r = rng(181).random((m, n*2)).astype(np.float32); v = r[(np.floor(Y*m+np.abs(f-.5)*1.5).astype(int)) % m, (np.floor(c*2).astype(int)) % (2*n)]; st = strokes(182, [(300, 240, 80, 1.3, .5, 0, 1), (700, 60, 18, 1.2, .8, 0, 1)]); lo = strokes(183, [(1500, 30, 2.2, 0, 3, .5, 1)], 0)
    h = 13*d+2*ns(184, 2); t = .40*(poster(d, .35, .7, soft=.08)-.55)+.14*(v-.5)+.30*(poster(st, .28, .55, .82)-.5)+.12*ss(.4, .6, lo)
    o, a = ny(); o, a = legg(o, a, '#0d0b0b', .6*(1-ss(.08, .30, d)))
    return t, h, o, a, tom()+.02
def vadmel():
    """tungt vevd tøy med folder, slitte kanter og sting"""
    n = 64; d = .5+.5*np.sin(2*np.pi*(X*n+Y*n)); g = .5+.5*np.sin(2*np.pi*Y*n*2); st = strokes(401, [(260, 300, 90, 1.35, .35, 0, 1), (500, 120, 30, 1.3, .5, 0, 1)]); fo = fbm(402, 46, 220, o=3); sl = fbm(403, 60, o=5); w = d*.7+g*.3; lo = strokes(404, [(500, 22, 2, 1, 3, .5, 1)], 0)
    h = 1.6*w+20*fo+2*st; t = .40*(poster(st, .28, .55, .82)-.5)+.26*(poster(fo, .25, .5, .78, soft=.03)-.5)+.10*(w-.5)+.14*ss(.86, .88, sl)+.08*lo
    o, a = ny(); o, a = legg(o, a, '#1a1412', .35*ss(.90, .94, 1-sl)); return t, h, o, a, tom()+.02
@flate('laer', '#3b2a20', .8)
def laer():
    f1, e, k, v = cells(191, 1500, w=.02, ws=20); sp = 1-ss(.6, 3, e); fold = cracks(192, 40, 260, .2, .9, 5, .25, .5); st = strokes(193, [(260, 260, 90, .3, .7, 0, 1), (500, 90, 26, .4, .9, 0, 1)]); sl = fbm(194, 60, o=5); bf = blur(fold, 5)
    h = 3*(1-sp)+2*v-14*bf-4*fold; t = .15*(poster(st, .28, .58, .86)-.5)-.10*sp+.08*(v-.5)-.35*bf+.24*ss(.80, .83, sl)*(1-sp)
    o, a = ny(); o, a = legg(o, a, '#6a5038', .22*ss(.90, .91, sl)); o, a = legg(o, a, '#0c0908', .7*fold)
    return t, h, o, a, .42*(1-ss(.8, .83, sl))
@flate('bein', '#a89a7a', 1.0)
def bein():
    g = ns(201, 140, 5); st = strokes(202, [(260, 300, 60, 0, .2, 0, 1), (500, 110, 22, 0, .3, 0, 1)]); po = cells(203, 2600, w=.0)[0]; m = fbm(204, 50, 30, o=4); pr = (1-ss(2.2, 4, po))*ss(.6, .7, m); sp = cracks(205, 18, 320, 0, .12, 2.6, .10, .3); s = fbm(206, 90, 50, o=5)
    h = 3*g+2*st-4*pr-6*sp; t = .22*(poster(st, .3, .62, .88)-.5)+.12*(poster(g, .3, .7)-.5)-.30*pr
    o, a = ny(); o, a = legg(o, a, '#3d2f22', .55*poster(s, .68, .86)); o, a = legg(o, a, '#33361f', .5*ss(.92, .94, fbm(207, 40, o=5))); o, a = legg(o, a, '#17100c', .85*np.maximum(sp, .6*pr))
    return t, h, o, a, .22
@flate('slimhud', '#3e4a4a', 1.4)
def slimhud():
    f1, e, k, v = cells(211, 900, w=.03, ws=30); f2, e2, k2, v2 = cells(212, 150, asp=.7, w=.09, ws=40); aare = cracks(213, 16, 420, .5, 1.0, 7, .28, .6); va = blur(aare, 2.5); st = strokes(214, [(420, 200, 50, .6, .5, 0, 1), (800, 80, 20, .5, .7, 0, 1)]); r = rng(215); kop = tom(); kr = tom()
    for _ in range(26):
        cx, cy, R = r.random(), r.random(), r.uniform(7, 26); d = np.hypot((X-cx+.5) % 1-.5, (Y-cy+.5) % 1-.5)*1024/R; kop = np.maximum(kop, np.exp(-((d-.8)/.22)**2)); kr = np.maximum(kr, 1-ss(.5, .7, d))
    b = np.clip(e2/40, 0, 1)**.6; h = 10*b+3*np.clip(e/8, 0, 1)+7*va+7*kop-6*kr; t = .28*(poster(st, .28, .55, .82)-.5)+.20*(poster(v2, .4, .75)-.5)+.12*(v-.5)-.18*(1-ss(1, 7, e2))+.16*kop-.25*kr
    o, a = ny(); o, a = legg(o, a, '#4a2730', .55*ss(.2, .6, va)); o, a = legg(o, a, '#7d8a72', .45*ss(.88, .89, fbm(216, 40, o=5))); o, a = legg(o, a, '#0a0d0f', .7*np.maximum(kr, .7*(1-ss(.5, 3, e2))))
    return t, h, o, a, .75-.3*(1-ss(1, 7, e2))
@flate('rur', '#4b4a44', 1.0)
def rur():
    r = rng(221); h = 3*fbm(222, 20, o=4); t = .25*(poster(strokes(223, [(700, 90, 34, .4, 1, 0, 1)]), .35, .65)-.5); o, a = ny(); o, a = legg(o, a, mosefarge(224), .8*ss(.55, .57, fbm(225, 60, o=4)))
    kl = ns(226, 90)
    for i in range(520):
        cx, cy = r.random(2); R = r.uniform(9, 26)*(1 if kl[int(cy*P.N), int(cx*P.N)] > .38 else .35); k0 = P.N/1024; W = int(R*1.5*k0)+2; ix = (int(cx*P.N)+np.arange(-W, W+1)) % P.N; iy = (int(cy*P.N)+np.arange(-W, W+1)) % P.N; g = np.ix_(iy, ix); u, v = np.meshgrid(np.arange(-W, W+1)/k0/R, np.arange(-W, W+1)/k0/R); an = np.arctan2(v, u); q = r.integers(5, 8); ph = r.random()*6; d = np.hypot(u, v)*(1+.13*np.cos(an*q+ph)); m = 1-ss(.95, 1.05, d); hu = 1-ss(.30, .38, d); ri = .5+.5*np.cos(an*q*3+ph)
        c = ramp(poster(np.clip(.35+.45*(1-d)+.35*ri*.6-.3*(u+v)*.5+r.uniform(-.15, .1), 0, 1), .3, .5, .72, soft=.04), '#3d382f', '#6f6858', '#9a917a', '#c2b89c'); c = c*(1-hu)[..., None]+rgb('#0d0b0c')*hu[..., None]
        o[g] = o[g]*(1-m)[..., None]+c*m[..., None]; a[g] = np.maximum(a[g], m); h[g] = h[g]*(1-m)+m*(6+18*np.clip(1.1-d, 0, 1)-16*hu+1.5*ri)
        s = np.exp(-np.clip(d-1, 0, 9)/.18)*(d > 1); t[g] = t[g]-.22*s*(1-a[g])
    return t, h, o, a, .18+.1*(1-a)
@flate('messing', '#8a6a34', .8)
def messing():
    st = strokes(231, [(320, 260, 50, .15, .25, 0, 1), (600, 110, 16, .1, .3, 0, 1), (700, 160, 3, .1, .5, 0, 1)]); m = fbm(232, 60, o=6); ir = ss(.70, .71, m); ir2 = ss(.86, .87, m); bul = ns(233, 60)
    h = 5*bul+1.2*st+2*ir*ns(234, 3); t = .42*(poster(st, .22, .48, .72, .9)-.45)+.12*(bul-.5)
    o, a = ny(); o, a = legg(o, a, '#2b1d12', .6*ss(.52, .60, m)*(1-ir)); o, a = legg(o, a, ramp(poster(fbm(235, 12, o=3), .3, .7), '#23372f', '#3f5a4b', '#6a8570'), .85*ir); o, a = legg(o, a, '#14201c', .6*ir2)
    return t, h, o, a, .75*(1-ir)+.08
@flate('tegl', '#6b3a2c', 1.6)
def tegl():
    R, C = 20, 7; j = np.floor(Y*R).astype(int) % R; x = X*C+.5*(j % 2)+(ns(241, 30)-.5)*.10; y = Y*R+(ns(242, 30)-.5)*.16; j = np.floor(y).astype(int) % R; x = X*C+.5*(j % 2)+(ns(241, 30)-.5)*.08; i = np.floor(x).astype(int) % C; fx, fy = x-np.floor(x), y-np.floor(y); e = np.minimum(np.minimum(fx, 1-fx)*1024/C, np.minimum(fy, 1-fy)*1024/R)+3*(ns(243, 6)-.5); v = rng(244).random((R, C)).astype(np.float32)[j, i]; f = ss(3.5, 6.5, e); st = strokes(245, [(900, 90, 26, .1, .5, 0, 1), (900, 40, 12, .1, .8, 0, 1)]); av = ss(.93, .935, fbm(246, 26, o=5))
    h = 9*f+3*st+2*ns(247, 3)-5*av*f; t = .48*(poster(v, .2, .5, .8)-.5)+.24*(poster(st, .3, .65)-.5)-.10*(1-ss(6, 13, e))
    o, a = ny(); so = fbm(248, 90, 120, o=4); o, a = legg(o, a, ramp(ns(249, 5), '#2f2a27', '#5a5249'), 1-f); o, a = legg(o, a, '#14100f', .6*poster(so, .66, .86)); o, a = legg(o, a, mosefarge(250), .8*ss(.90, .91, fbm(251, 40, o=5))); o, a = legg(o, a, '#8f8472', .5*ss(.96, .97, fbm(252, 20, o=4)))
    return t, h, o, a, .06*f
@flate('bark', '#2b2320', 1.2)
def bark():
    f1, e, k, v = cells(261, 110, asp=.28, w=.05, ws=40); f = ss(3, 15, e); g = ns(262, 5, 110); st = strokes(263, [(700, 130, 24, 1.57, .2, 0, 1), (900, 50, 12, 1.5, .4, 0, 1)]); tv = cracks(264, 60, 60, 0, .2, 4, .2, .1)
    h = 20*np.clip(e/45, 0, 1)**.6+4*g+4*st-6*tv; t = .30*(poster(v, .3, .65)-.5)+.36*(poster(st, .28, .55, .82)-.5)+.10*(g-.5)-.2*tv
    o, a = ny(); o, a = legg(o, a, '#0c0908', .85*(1-f)); o, a = legg(o, a, mosefarge(265), .9*ss(.80, .81, fbm(266, 40, 60, o=5))*f); o, a = legg(o, a, ramp(ns(267, 6), '#7a7866', '#a09b84'), .8*ss(.955, .96, fbm(268, 16, o=5)))
    return t, h, o, a, tom()+.05
@flate('menneskehud', '#9a6a50', .6)
def hud():
    st = strokes(271, [(300, 170, 60, .8, .9, 0, 1), (600, 70, 22, .7, 1, 0, 1)]); po = 1-ss(2, 4, cells(272, 2600)[0]); r = fbm(273, 60, o=4); ry = cracks(274, 26, 130, .1, .5, 2.2, .15, .2)
    h = 2*st-1.2*po-3*ry; t = .20*(poster(st, .3, .62, .88)-.5)-.05*po-.14*ry
    o, a = ny(); o, a = legg(o, a, '#6e3128', .22*poster(r, .7, .88)); return t, h, o, a, tom()+.14
@flate('malt_flate', '#6f6a60', 2.0)
def malt_flate():
    st = strokes(281, [(260, 340, 100, .15, .4, 0, 1), (500, 160, 40, .1, .5, 0, 1), (600, 90, 10, .1, .5, 0, 1)]); m = fbm(282, 80, o=5); ri = cracks(283, 24, 180, .2, .5, 1.6, .05, 0); av = ss(.92, .925, m)
    h = 2*st+3*ns(284, 60)-3*av-2*ri; t = .26*(poster(st, .25, .5, .75, .92)-.5)+.10*(m-.5)+.12*ri*(1-av)
    o, a = ny(); o, a = legg(o, a, '#2f2824', .7*av); return t, h, o, a, tom()+.16
@flate('lyng', '#52332f', 4.0)
def lyng():
    kl = fbm(291, 50, o=5); f1, e, k, v = cells(292, 240, w=.06, ws=30); st = strokes(293, [(5200, 34, 9, 1.2, .9, 0, 1), (6000, 18, 6, .8, 1.4, 0, 1)]); b = np.clip(1-f1/46, 0, 1); hh = b*.7+.3*kl
    h = 22*hh+7*st; t = .40*(poster(st, .3, .58, .85)-.5)+.34*(poster(hh, .30, .5, .7, soft=.03)-.45)+.14*(v-.5)
    o, a = ny(); o, a = legg(o, a, ramp(poster(st, .4, .75), '#26241a', '#3a3722', '#514a2c'), .7*(1-ss(.26, .30, hh+.1*(st-.5)))); o, a = legg(o, a, ramp(st, '#5a2a26', '#6e3a36', '#7c4a44'), .75*ss(.70, .72, st)*ss(.62, .66, v)*ss(.3, .4, b)); o, a = legg(o, a, '#120d0c', .75*(1-ss(.14, .2, st))*(1-ss(.45, .6, hh)))
    return t, h, o, a, tom()+.02
@flate('gress', '#48442a', 3.0)
def gress():
    fl = ns(301, 90); st = strokes(302, [(4200, 80, 7, 1.35, .30, 0, 1), (4200, 54, 5, 1.1, .5, 0, 1)]); kl = fbm(303, 44, o=5); h = 9*st+12*kl; t = .46*(poster(st, .25, .5, .75, .92)-.5)+.26*(poster(kl, .3, .65)-.5)
    o, a = ny(); o, a = legg(o, a, ramp(st, '#3e321f', '#5e5232', '#776a42'), .6*ss(.66, .69, fl+.2*(st-.5))); o, a = legg(o, a, ramp(kl, '#1d1714', '#3a2c22'), .85*(1-ss(.13, .15, kl))); o, a = legg(o, a, '#12100c', .7*(1-ss(.08, .14, st)))
    return t, h, o, a, tom()+.03
@flate('grus', '#4a3b30', 2.4)
def grus():
    f1, e, k, v = cells(311, 900, w=.02, ws=20); st1 = ss(.42, .44, v); f2, e2, k2, v2 = cells(312, 3600); m = fbm(313, 70, o=5); s1 = st1*ss(2, 7, e)*ss(.30, .34, m+.2*(v-.5)); s2 = ss(1, 4, e2)*ss(.5, .52, v2)*(1-s1); st = strokes(314, [(400, 200, 60, .1, .5, 0, 1), (800, 60, 18, .3, 1, 0, 1)]); q = np.clip(e/22, 0, 1)**.6; q2 = np.clip(e2/9, 0, 1)**.6
    h = 16*q*s1+6*q2*s2+4*m+2*st; t = .22*(poster(st, .3, .65)-.5)+.44*s1*(v-.55)+.24*s2*(v2-.6)+.14*(poster(m, .35, .7)-.5)-.30*np.exp(-np.abs(e-1)/2)*st1*ss(.30, .34, m+.2*(v-.5))
    sk = at(s1, -.006, -.008)*(1-s1); t = t-.28*sk; o, a = ny(); o, a = legg(o, a, ramp(poster(v*.6+.4*st, .4, .6, .8), '#2f2b2a', '#4d4744', '#6b6359', '#8a8070'), .8*s1); o, a = legg(o, a, '#14100e', .55*(1-ss(.10, .14, m))*(1-s1))
    return t, h, o, a, .10+.35*(1-ss(.08, .12, m))
@flate('strand', '#37332f', 3.0)
def strand():
    f1, e, k, v = cells(321, 260, asp=1.3, w=.02, ws=30); s1 = ss(3, 9, e); st = strokes(322, [(700, 110, 34, .2, .7, 0, 1), (900, 40, 14, .3, 1, 0, 1)]); m = fbm(323, 70, o=4); q = np.clip(e/44, 0, 1)**.55; ta = strokes(324, [(1100, 150, 13, .3, .55, .2, 1)], 0)*ss(.60, .64, m); tm = ss(.12, .2, ta)
    h = 26*q*s1*(1-.5*tm)+10*ta+2*ns(325, 4); t = .44*(poster(v, .25, .5, .8)-.5)+.24*(poster(st, .3, .62)-.5)-.12*(1-ss(8, 22, e))
    o, a = ny(); o, a = legg(o, a, '#100e0e', .9*(1-s1)); o, a = legg(o, a, ramp(poster(ta, .35, .6, .85), '#14120c', '#25210f', '#3c331a', '#574a26'), tm); o, a = legg(o, a, '#b5ab98', .7*ss(.975, .98, ns(326, 5))*(1-tm))
    return t, h, o, a, .55*s1+.2*tm
flate('vadmel', '#3a3534', .7)(vadmel)   # sist, så numrene over ikke flyttes
# Fotografier i foto/ går foran den malte flata med samme navn. Plassen i lista er den samme.
import foto
FLATER[:] = [(nv, fa, (lambda nv=nv, g=g, fa=fa: foto.flate(nv, g, fa)) if foto.har(nv) else f, m) for nv, fa, f, m in FLATER for g in [dict(strand=.3, berg=.1, grus=.15).get(nv, .03)]]
