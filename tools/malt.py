"""Lager penselteksturen assets/textures/malt.png (flislagt). Kjør: python3 tools/malt.py
R = brede strøk, G = renn og rust nedover, B = små strøk, A = kantete flekker."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
N = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'textures', 'malt.png')
random.seed(1926)

def stroke(d, x, y, l, w, a, v, taper=.7):
    """Ett kantet strøk, tegnet også over kanten så bildet kan flislegges."""
    c, s = math.cos(a), math.sin(a)
    j = lambda k: random.uniform(-k, k)
    p = [(-l/2, -w/2*taper+j(w*.2)), (-l*.2+j(l*.1), -w/2+j(w*.12)), (l/2+j(w*.5), -w/2*taper+j(w*.2)), (l/2+j(w*.9), j(w*.2)),
         (l/2+j(w*.5), w/2*taper+j(w*.2)), (-l*.1+j(l*.1), w/2+j(w*.12)), (-l/2+j(w*.5), w/2*taper)]
    q = [(x+c*u-s*z, y+s*u+c*z) for u, z in p]
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            if -l < x+ox < N+l and -l < y+oy < N+l: d.polygon([(u+ox, z+oy) for u, z in q], fill=int(max(0, min(255, v))))

def layer(base, sets):
    im = Image.new('L', (N, N), base); d = ImageDraw.Draw(im)
    for n, l, w, ang, spread, lo, hi in sets:
        for _ in range(n): stroke(d, random.random()*N, random.random()*N, l*random.uniform(.5, 1.4), w*random.uniform(.5, 1.4), ang+random.gauss(0, spread), random.uniform(lo, hi))
    return im

R = layer(128, [(420, 300, 90, .15, .5, 40, 215), (700, 190, 44, .1, .45, 50, 215), (700, 110, 20, .05, .5, 60, 235), (260, 150, 6, .1, .4, 20, 250)])
B = layer(128, [(2600, 60, 22, .6, .9, 30, 225), (2600, 34, 11, .5, 1.1, 40, 245)])
A = layer(110, [(260, 190, 120, 0, 3, 10, 245), (500, 80, 50, 0, 3, 10, 245), (700, 28, 18, 0, 3, 0, 255)])
# Renn: starter bredt og mørkt oppe, tynnes ut nedover.
g = np.zeros((N, N), np.float32); yy = np.arange(N)
for _ in range(330):
    x0, y0, L, w, k = random.random()*N, random.randrange(N), random.uniform(90, 620), random.uniform(3, 20), random.uniform(.35, 1)
    ph = random.random()*9
    for t in range(int(L)):
        f = t/L; ww = w*(1-f)**.6*(1+.35*math.sin(t*.05+ph)); cx = x0+3*math.sin(t*.013+ph)
        for x in range(int(cx-ww/2), int(cx+ww/2)+1): g[(y0+t) % N, x % N] = max(g[(y0+t) % N, x % N], k*(1-f*.75))
G = Image.fromarray((g*255).astype('uint8'))
im = Image.merge('RGBA', [c.resize((512, 512), Image.LANCZOS) for c in (R, G, B, A)])
# Alfa må ikke slette fargen i importen, derfor lagres alt som vanlige kanaler.
im.save(OUT)
a = np.array(im); print([(round(float(a[..., i].mean())), round(float(a[..., i].std()))) for i in range(4)])
