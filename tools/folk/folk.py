"""Alle folk i Nattværet. Hver funksjon beskriver én person fra hode til støvler."""
from kropp import *
ALLE = {}; UTEN_PORTRETT = set(); SEN = {}
class Person:
    def __init__(s, id): s.id = id; s.layers = []; s.view = {}; s.pivots = {}; s.lod = {}
    def add(s, *ls):
        for l in ls:
            if isinstance(l, (list, tuple)): s.add(*l)
            else: s.layers.append(l)
        return ls[0] if len(ls) == 1 else ls
def folk(f): ALLE[f.__name__] = f; return f
def lag(id):
    p = Person(id); ALLE[id](p); y = [l.hatt for l in p.layers if hasattr(l, 'hatt')]
    if y:   # håret stikker ikke opp gjennom hatten
        for l in p.layers:
            if l.kind == 'haar' and l.M is not None and l.res == .7: l.keep(half((0, y[0], 0), (0, 1, 0)), .004)
    return p

# --- felles byggeklosser ---------------------------------------------------------
def prof(nk=1.39, sh=.19, chest=.125, belly=.13, waist=.165, hip=.185, hem=None, hemw=.27, lean=0, x=0):
    """kroppsform fra fald til hals; sh = halv skulderbredde"""
    z = lambda y: -lean * np.clip((y / nk - .58) / .42, 0, 1)**1.5; S = []
    if hem is not None:
        S.append((hem, hemw, hemw * .90, hemw * .98))
        if hem < nk * .3: S.append((nk * .32, hip + (hemw - hip) * .55, (hip + (hemw - hip) * .5) * .9, hip + (hemw - hip) * .5))
    S += [(nk * .60, hip, hip * .82 + max(0, belly - .13) * .5, hip * .92), (nk * .71, waist, belly, waist * .84), (nk * .83, sh * .97, chest, chest * 1.08), (nk * .905, sh * .90, chest * .86, chest * .98), (nk * .965, sh * .56, .086, .094), (nk * 1.01, .060, .060, .062)]
    return [(y, a, b, c, z(y), x) for y, a, b, c in S]
def ut(S, d, y0=None, y1=None):
    """samme form, d meter utenpå, mellom to høyder"""
    S = [(y, a + d, b + d, c + d, *r) for y, a, b, c, *r in S]
    if y0 is None and y1 is None: return S
    A = np.array(S); I = PchipInterpolator(A[:, 0], A[:, 1:], axis=0); y0 = A[0, 0] if y0 is None else y0; y1 = A[-1, 0] if y1 is None else y1
    J = lambda y: I(y) if y >= A[0, 0] else A[0, 1:] + np.array([.16, .13, .13] + [0] * (A.shape[1] - 4)) * (A[0, 0] - y)     # under kanten: litt utsving, ikke vinger
    return [(y, *J(y)) for y in [y0] + [q for q in A[:, 0] if y0 + .01 < q < y1 - .01] + [y1]]
def zf(S, d=0): L = loft(ut(S, d)); return lambda x, y: surf(L, x, y)
def ved(S, y):
    A = np.array(S); return PchipInterpolator(A[:, 0], A[:, 1:], axis=0)(y)
def hode(p, nk, R=None, scale=1.10, up=.155, fwd=-.035, lean=0, **kw):
    R = rot() if R is None else R; n = np.array((0, nk, -.012 - lean), float); t = n + R @ np.array((0, up, fwd)); ls, M = head(R, t, scale, n, **kw); p.add(ls); p.pivots['Head'] = tuple(n); p.nk = nk; p.M = M; return M
POSE = {   # albue, håndledd, retning, håndflate, krøll. x er ganger side, y er ganger halshøyde
    'ned': ((.05, .705, .015), (.055, .555, -.05), (0, -1, -.15), (-1, 0, -.2), .45),
    'kryss': ((.085, .735, -.04), (-.115, .742, -.255), (-1, .03, -.02), (0, -.2, 1), .5),
    'kryss2': ((.09, .73, -.05), (-.11, .708, -.275), (-1, .06, 0), (0, -.1, 1), .45),
    'hofte': ((.155, .735, .035), (.015, .665, -.075), (-.55, -.45, -.55), (-.5, .1, .6), .5),
    'hold': ((.055, .715, .005), (.0, .725, -.245), (-.1, .18, -1), (-1, 0, 0), 1.25),
    'holdned': ((.055, .71, .02), (.075, .565, -.07), (0, -1, -.1), (-1, 0, 0), 1.35),
    'bryst': ((.075, .74, -.03), (-.085, .835, -.215), (-.75, .5, -.1), (0, -.1, 1), .6),
    'opp': ((.075, .75, -.09), (.0, .885, -.235), (-.15, 1, -.15), (-1, .0, .15), 1.1),
    'fram': ((.05, .72, -.03), (-.03, .755, -.27), (-.15, .15, -1), (0, 1, .1), .30),
    'lomme': ((.085, .72, .02), (.0, .615, -.115), (-.3, -1, -.2), (0, 0, 1), .3),
    'rygg': ((.08, .725, .07), (-.12, .62, .20), (-1, -.2, 0), (0, 0, 1), .5),
    'fold': ((.07, .72, -.02), (-.150, .655, -.225), (-.8, -.45, -.1), (0, 0, 1), .7)}
def armer(p, S, c, skin, L='ned', R='ned', sh=None, size=1.0, tyk=1.0, **kw):
    """setter begge armer; gir grep-punkt og akser for det hendene holder"""
    A = ved(S, p.nk * .905); sx = A[0] * .86 if sh is None else sh; cz = A[3]; cx = A[4]; g = {}; kr = kw.pop('kr', {}); g0 = kw.pop('hud', {}); uten = kw.pop('uten', '')
    for s, q in ((-1, L), (1, R)):
        q = POSE[q] if isinstance(q, str) else q; e, w, d, pa, cu = q; k = 'L' if s < 0 else 'R'; n = p.nk
        P3 = lambda v: np.array((s * (A[0] + v[0]) + cx, v[1] * n, v[2] * (n / 1.39)**.6 + cz * (1 if v[1] > .6 else .6)))
        sho = np.array((s * sx + cx, .912 * n, cz + .005)); el, wr = P3(e), P3(w); d = np.array((s * d[0], d[1], d[2]), float); pa = np.array((s * pa[0], pa[1], pa[2]), float); d /= np.linalg.norm(d); pa -= d * (pa @ d); pa /= np.linalg.norm(pa)
        pt = 'Arm' + k; p.pivots[pt] = tuple(sho); a = dict(kw); r = np.array(a.pop('r', (.056, .049, .040))) * tyk; ls = sleeve(pt, a.pop('c' + k, c), sho, el, wr, r=r, bare=skin if a.pop('bare', 0) else None, seed=5 + s, **{x: y for x, y in a.items() if x not in ('cL', 'cR')}); p.add(ls)
        for l in ls if isinstance(ls, list) else [ls]: l.ledd = 'arm'
        p.albue = {**getattr(p, 'albue', {}), k: (el, wr)}
        if k not in uten: h = hand(pt, wr, d, pa, s, g0.get('glove', skin), size, kr.get(k, cu), **g0); p.add(h)
        g[k] = (wr + (d * .062 + pa * .024) * size, d, pa, np.cross(d, pa) * s); g['w' + k] = wr
    return g
def frakk(p, S, c, d=.018, y0=None, y1=None, apen=0, a=.008, n=9, wetto=None, **kw):
    """frakk, kjole eller jakke utenpå formen S. apen: halv bredde på åpning foran"""
    l = cloth('Torso', c, k=.018, **kw); l.add(loft(ut(S, d, y0, y1)))
    if apen: l.sub(opening(apen if callable(apen) else (lambda y: apen + 0 * y)), k=.008)
    folds(l, a, n, p.nk * .68, len(c) + n)
    if wetto: wet(l, wetto[0], wetto[1])
    return p.add(l)
def slag(p, S, c, d=.028, y0=.80, y1=.97, w=.10, gap=.012):
    """jakkeslag i V"""
    n = p.nk; l = cloth('Torso', c, k=.006, res=.8); l.add(loft(ut(S, d, n * y0, n * y1)).cut(cond(lambda P: smax(np.abs(P[..., 0]) - gap - w * smooth(n * y0, n * (y1 - .02), P[..., 1]), P[..., 2] + .02, .01)), .004))
    l.sub(opening(lambda y: gap + (w * .52) * smooth(n * y0, n * y1, y)), k=.004); drape(l, .003); return p.add(l)
def skjorte(p, S, c, d=.004, y0=None, stripe=None, knapp=None):
    l = cloth('Torso', c, k=.015, vf=30); l.add(loft(ut(S, d, y0, None))); drape(l, .007, 3); 
    if stripe: l.kind = 'monster'; l.tone(lambda P, C: np.where((np.sin(P[:, 0] * 260) > .35)[:, None], hexc(stripe), C))
    p.add(l); z = zf(S, d)
    if knapp: placket(l, z, p.nk * .72, p.nk * .96); p.add(buttons(knapp, [(0, y * p.nk, z(0, y * p.nk) - .004) for y in (.74, .80, .86, .92)], .007))
    return l
def genser(p, S, c, d=.012, y0=None, ribbe=70, monster=None, hals=True):
    l = cloth('Torso', c, k=.015, vf=30, var=.16); l.add(loft(ut(S, d, y0 or p.nk * .57, None))); ribs(l, ribbe, .0022, tone=.10); drape(l, .007, 5)
    if monster: l.kind = 'monster'; n = p.nk; l.tone(lambda P, C: np.where(((np.abs(P[:, 1] / n - .875) < .045) & ((np.sin(P[:, 1] * 170) * np.sin(ang(P) * 26)) > .12))[:, None], hexc(monster), C))
    p.add(l)
    if hals: h = cloth('Torso', sh(c, .92), k=.01, res=.8); cz = ved(S, p.nk)[3]; h.add(loft([(p.nk * .965, .092, .092, .092, cz), (p.nk * 1.0, .076, .082, .080, cz - .004), (p.nk * 1.032, .078, .084, .080, cz - .008)], 2.0, .012)); ribs(h, 34, .003, cz=cz); p.add(h)
    return l
def forkle(p, S, c, d=.03, y0=.25, top=.90, w=(.13, .19), midje=.70, **kw):
    n = p.nk; l = cloth('Torso', c, k=.012, var=.2, **kw); l.add(loft(ut(S, d, y0, n * top)).cut(front(lambda y: np.where(y > n * midje, w[0], w[1] + .1 * (n * midje - y))), .006)); folds(l, .010, 13, n * .75, 3)
    l.tone(lambda P, C: C * (1 - .5 * smooth(.12, .5, noise(P, 7, 12)))[:, None]); p.add(l); return l
def reim(p, c, pts, r=.012, part='Torso', **kw): l = cloth(part, c, k=.004, res=.7, spec=.4, rough=.5, **kw).add(tube([tuple(q) for q in pts], r)); return p.add(l)
def metall(part, c='#8d7440', **kw): return cloth(part, c, k=kw.pop('k', .003), res=kw.pop('res', .6), spec=.9, rough=.3, **kw)
def tre(part, c='#5a4029', **kw): l = cloth(part, c, k=kw.pop('k', .004), res=kw.pop('res', .7), spec=.3, var=.25, **kw); l.tone(lambda P, C: C * (1 + .22 * np.sin(P[:, 0] * 90 + P[:, 1] * 30 + 6 * noise(P, 8)))[:, None]); return l
def lykt(part, at, k=1.0, c='#2c2620', gl='#ffc46b'):
    x, y, z = at; f = metall(part, c, k=.0); f.add(torus((x, y - .012 * k, z), (0, 0, 1), .022 * k, .003 * k), cyl((x, y - .055 * k, z), (x, y - .035 * k, z), .040 * k, .012 * k), cyl((x, y - .165 * k, z), (x, y - .140 * k, z), .044 * k, .036 * k))
    for a in range(4): u = np.pi / 2 * a + .78; f.add(cap((x + .034 * k * np.sin(u), y - .05 * k, z + .034 * k * np.cos(u)), (x + .036 * k * np.sin(u), y - .145 * k, z + .036 * k * np.cos(u)), .0032 * k))
    return [f, Layer(part, gl, k=0, res=.7, glow=True, var=0).add(ell((x, y - .098 * k, z), (.022 * k, .036 * k, .022 * k)))]
def sting(l, pts, c, r=.0022): return l.paint(tube(pts, r), c, 1, .0012)
def lapp(l, S, d, x, y, w, h, c):
    """påsydd lapp med sting"""
    z = zf(S, d)(x, y); l.kind = 'monster'; l.paint(box((x, y, z), (w, h, .06), .004), c, 1, .001)
    for i in np.linspace(-1, 1, 6): l.paint(box((x + w * i, y + h, z), (.0018, .007, .06)), '#15110e', .8, .001).paint(box((x + w * i, y - h, z), (.0018, .007, .06)), '#15110e', .8, .001)
    return l
BEIN = dict(r=.064)
def bein(p, stovel='#241f1d', bukse='#33312e', H=.36, x=.095, r=.062, anim=False, **kw):
    n0 = len(p.layers)
    p.add(boots(stovel, p.nk * .60, x, r, H * p.nk / 1.39, legc=bukse, part=('LegL', 'LegR') if anim else 'Torso', **kw))
    for l in p.layers[n0:]: l.ledd = 'bein'
    p.kne = (x, H * p.nk / 1.39)
    if anim: p.pivots['LegL'] = (-x * .85, p.nk * .60, 0); p.pivots['LegR'] = (x * .85, p.nk * .60, 0)
def sko(p, c='#1d1a19', x=.08):
    for s in (-1, 1): p.add(cloth('Torso', c, k=.01, res=1).add(ell((s * x, .035, -.20), (.045, .04, .10))).keep(half((0, 0, 0), (0, -1, 0)))); p.layers[-1].ledd = 'bein'
import sys as _s; _s.modules.setdefault("folk", _s.modules[__name__]); import navn
import vesener
