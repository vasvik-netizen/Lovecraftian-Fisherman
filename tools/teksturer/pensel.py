"""Verktøykasse for flislagte, malte teksturer. Alt her går i ring, så kantene alltid møtes.
Bilder er float32 med form (N, N). x går bortover, y nedover, begge 0..1."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree

N = 1024
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)/N

def size(n):
    global N, X, Y
    N = n; Y, X = np.mgrid[0:n, 0:n].astype(np.float32)/n
def rng(s): return np.random.default_rng(s)
def ss(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def lerp(a, b, t): return a+(b-a)*t
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], np.float32)
def blur(a, s, sy=None):
    s = s*N/1024; sy = s if sy is None else sy*N/1024
    return nd.gaussian_filter(a, (sy, s)+(0,)*(a.ndim-2), mode='wrap')
def eq(a):
    """gjør fordelingen jevn 0..1, så terskler blir andeler av flata"""
    r = np.empty(a.size, np.float32); r[np.argsort(a, axis=None, kind='stable')] = np.linspace(0, 1, a.size, dtype=np.float32); return r.reshape(a.shape)
def ns(seed, sx, sy=None):
    """støy med kornstørrelse sx, sy i piksler (av 1024), jevnt fordelt 0..1"""
    return eq(blur(rng(seed).standard_normal((N, N)).astype(np.float32), sx, sy))
def fbm(seed, sx, sy=None, o=4, g=.55):
    sy = sx if sy is None else sy; a = 0; w = 1
    for i in range(o):
        b = blur(rng(seed*31+i).standard_normal((N, N)).astype(np.float32), max(.6, sx/2**i), max(.6, sy/2**i)); a = a+w*b/b.std(); w *= g
    return eq(a)
def at(a, dx, dy):
    """les bildet forskjøvet, dx og dy i andel av bildet"""
    c = [((Y+dy)*N) % N, ((X+dx)*N) % N]
    if a.ndim == 2: return nd.map_coordinates(a, c, order=1, mode='grid-wrap').astype(np.float32)
    return np.stack([nd.map_coordinates(a[..., i], c, order=1, mode='grid-wrap') for i in range(a.shape[2])], -1).astype(np.float32)
def warp(a, seed, amt, s=60, sy=None): return at(a, (ns(seed, s, sy)-.5)*amt, (ns(seed+1, s, sy)-.5)*amt)
def cells(seed, n, jx=0, jy=0, asp=1.0, w=0, ws=50, pts=None):
    """voronoi: (f1, f2-f1 i piksler, celle-id, tilfeldig tall per celle). asp > 1 gir liggende celler."""
    r = rng(seed); p = r.random((n, 2)) if pts is None else np.asarray(pts) % 1
    px, py = X, Y
    if w: px = X+(ns(seed+7, ws)-.5)*w; py = Y+(ns(seed+8, ws)-.5)*w
    box = np.array([1.0, asp]); q = p*box
    t = cKDTree(q % box, boxsize=box); d, i = t.query(np.stack([(px % 1).ravel(), ((py % 1)*asp).ravel()], 1).clip(0, None) % box, k=2, workers=-1)
    f1, e = d[:, 0].reshape(N, N)*N, (d[:, 1]-d[:, 0]).reshape(N, N)*N; k = i[:, 0].reshape(N, N)
    return f1.astype(np.float32)*1024/N, e.astype(np.float32)*1024/N, k, r.random(len(p)).astype(np.float32)[k]
def polys(items, base=0.0):
    """tegn flater [(punkter i piksler av 1024, verdi)] med kantutjevning og ring. Siste ligger øverst."""
    M = 2 if N <= 1024 else 1; S = N*M; k = S/1024; im = Image.new('F', (S, S), base); d = ImageDraw.Draw(im)
    for p, v in items:
        p = np.asarray(p, float)*k; x0, y0 = p.min(0); x1, y1 = p.max(0)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if x1+ox >= 0 and x0+ox < S and y1+oy >= 0 and y0+oy < S: d.polygon([(a+ox, b+oy) for a, b in p], fill=float(v))
    return np.asarray(im.resize((N, N), Image.BOX), np.float32)
def strokes(seed, sets, base=.5):
    """kantete penselstrøk: sets = (antall, lengde, bredde, vinkel, spredning, lav, høy)"""
    r = rng(seed); it = []
    for n, l, w, ang, sp, lo, hi in sets:
        for _ in range(n):
            L, W = l*r.uniform(.5, 1.4), w*r.uniform(.5, 1.4); a = ang+r.normal(0, sp); c, s = math.cos(a), math.sin(a); j = lambda k: r.uniform(-k, k)
            p = [(-L/2, -W*.35+j(W*.2)), (-L*.2+j(L*.1), -W/2+j(W*.12)), (L/2+j(W*.5), -W*.35+j(W*.2)), (L/2+j(W*.9), j(W*.2)), (L/2+j(W*.5), W*.35+j(W*.2)), (-L*.1+j(L*.1), W/2+j(W*.12)), (-L/2+j(W*.5), W*.35)]
            x, y = r.random(2)*1024; it.append(([(x+c*u-s*z, y+s*u+c*z) for u, z in p], r.uniform(lo, hi)))
    return polys(it, base)
def runs(seed, n, lmin=90, lmax=600, wmin=3, wmax=18, src=None):
    """renn nedover: brede og sterke øverst, tynnes ut. src = liste (x, y) i 0..1 de starter fra"""
    r = rng(seed); g = np.zeros((N, N), np.float32); k0 = N/1024
    for i in range(n):
        x, y = (r.random(2) if src is None else np.array(src[r.integers(len(src))])+r.normal(0, .006, 2))*N
        L = int(r.uniform(lmin, lmax)*k0); t = np.arange(L); f = t/L; w = r.uniform(wmin, wmax)*k0; ph = r.random()*9
        ww = w*(1-f)**.6*(1+.35*np.sin(t*.05/k0+ph)); cx = x+3*k0*np.sin(t*.013/k0+ph); v = r.uniform(.35, 1)*(1-f*.75); W = int(w*1.5)+2
        o = np.arange(-W, W+1); ix = (np.floor(cx)[:, None]+o).astype(int); d = np.abs(ix-cx[:, None]); m = np.clip(ww[:, None]/2-d+.5, 0, 1)*v[:, None]
        np.maximum.at(g, ((int(y)+t)[:, None].repeat(2*W+1, 1) % N, ix % N), m.astype(np.float32))
    return g
def cracks(seed, n, l=260, ang=0, sp=.3, w=2.2, wig=.35, branch=.35):
    """sprekker med forgreining, 0..1"""
    r = rng(seed); it = []
    def go(x, y, a, L, w):
        p = [(x, y)]; ws = [w]; s = 14
        for i in range(max(2, int(L/s))):
            a += r.normal(0, wig); x += math.cos(a)*s; y += math.sin(a)*s; p.append((x, y)); ws.append(w*(1-(i+1)/(L/s))+.25)
            if r.random() < branch*s/60 and w > .8: go(x, y, a+r.choice([-1, 1])*r.uniform(.4, 1.1), L*.4, w*.6)
        p = np.array(p); d = np.gradient(p, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1)/(np.linalg.norm(d, axis=1)[:, None]+1e-6); ws = np.array(ws)[:, None]/2
        it.append((np.concatenate([p+nn*ws, (p-nn*ws)[::-1]]), 1.0))
    for _ in range(n): go(*(r.random(2)*1024), ang+r.normal(0, sp)+(math.pi if r.random() < .5 else 0), l*r.uniform(.4, 1.5), w*r.uniform(.6, 1.4))
    return polys(it)
def grad(h):
    return (np.roll(h, -1, 1)-np.roll(h, 1, 1))/2, (np.roll(h, -1, 0)-np.roll(h, 1, 0))/2
def normal(h, k=1.0):
    """h i piksler høyde (av 1024). Gir enhetsvektor, OpenGL-retning (grønn opp)."""
    gx, gy = grad(h); n = np.stack([-gx*k, gy*k, np.ones_like(h)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)
def shade(h, k=1.0):
    """malt lys fra øvre venstre, 0 = flatt"""
    n = normal(h, k); l = np.array([-.45, .62, .64], np.float32); return n@l-.64
def cav(h, s=6):
    """søkk < 0 < kanter"""
    return h-blur(h, s)
def poster(a, *lv, soft=.012):
    """del opp i tydelige toner med smal, malt overgang: lv = (terskel, ...)"""
    o = np.zeros_like(a)
    for t in lv: o += ss(t-soft, t+soft, a)
    return o/len(lv)
def kuwahara(img, r=3):
    """penselfilter: glatter flatene, holder kantene"""
    r = max(1, round(r*N/1024)); a = img if img.ndim == 3 else img[..., None]; lum = a.mean(-1); s = r+1; best = None
    f = lambda q: nd.uniform_filter(q, (s, s)+(0,)*(q.ndim-2) if q.ndim == 2 else (s, s, 1), mode='wrap')
    m, m1 = f(a), f(lum); v = f(lum*lum)-m1*m1; h = s//2
    lo = None
    for dx in (-h, h):
        for dy in (-h, h):
            vv, mm = np.roll(v, (dy, dx), (0, 1)), np.roll(m, (dy, dx), (0, 1))
            if lo is None: lo, best = vv.copy(), mm.copy()
            else: k = vv < lo; lo[k] = vv[k]; best[k] = mm[k]
    return best if img.ndim == 3 else best[..., 0]
def ramp(t, *cs):
    """fargetrapp mellom hex-farger"""
    c = np.stack([rgb(q) for q in cs]); t = np.clip(t, 0, 1)*(len(cs)-1); i = np.clip(t.astype(int), 0, len(cs)-2); f = (t-i)[..., None]; return c[i]*(1-f)+c[i+1]*f
