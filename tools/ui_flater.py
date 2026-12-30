"""Malte flater til menyene (nidelte bilder). Kjør: python3 tools/ui_flater.py"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'ui')
S = 3
def rough(w, h, m, j, n=26):
    """Ujevn firkant, som malt med kost."""
    p = []
    for a, b in (((m, m), (w-m, m)), ((w-m, m), (w-m, h-m)), ((w-m, h-m), (m, h-m)), ((m, h-m), (m, m))):
        for i in range(n):
            t = i/n; p.append((a[0]+(b[0]-a[0])*t+random.uniform(-j, j), a[1]+(b[1]-a[1])*t+random.uniform(-j, j)))
    return p
def plate(name, w, h, seed, base, spread, alpha, line=None, line2=None, strokes=160, m=5, j=1.2):
    random.seed(seed); W, H = w*S, h*S; col = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(col)
    for _ in range(strokes):
        x, y, l, t, a = random.random()*W, random.random()*H, random.uniform(.15, .6)*W, random.uniform(3, 12)*S, random.gauss(0, .10); k = random.uniform(-spread, spread)
        c, s = math.cos(a), math.sin(a); q = [(-l/2, -t/3), (l/2, -t/2), (l/2+t, 0), (l/2, t/2), (-l/2, t/3)]
        d.polygon([(x+c*u-s*v, y+s*u+c*v) for u, v in q], fill=tuple(max(0, min(255, int(b*(1+k)))) for b in base))
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon(rough(W, H, m*S, j*S), fill=int(255*alpha))
    im = col.convert('RGBA'); im.putalpha(mask); dl = ImageDraw.Draw(im)
    for spec, off in ((line, 0), (line2, 5)):
        if not spec: continue
        c, wd = spec; p = rough(W, H, (m+off)*S, j*S*.7)
        for a, b in zip(p, p[1:]+p[:1]):
            if random.random() < .06: continue      # slitte hull i streken
            dl.line([a, b], fill=c+(255,), width=max(1, int(wd*S*random.uniform(.6, 1.35))))
    im.resize((w, h), Image.LANCZOS).save(f'{OUT}/{name}.png')
os.makedirs(OUT, exist_ok=True)
BONE, DARK, WINE = (150, 138, 112), (17, 15, 17), (74, 24, 29)
plate('panel', 256, 256, 1, DARK, .38, .955, ((112, 100, 80), 1.8), ((58, 50, 44), .9), 260)
plate('hud', 160, 128, 2, (15, 14, 16), .5, .80, ((96, 88, 72), 1.3), None, 90, m=3)
plate('tittel', 256, 64, 3, WINE, .30, 1.0, (BONE, 1.6), None, 120, m=4)
plate('knapp', 192, 64, 4, (30, 26, 27), .35, .95, ((70, 62, 54), 1.2), None, 90, m=3)
plate('knapp_paa', 192, 64, 5, (92, 30, 33), .28, 1.0, ((214, 200, 166), 2.0), None, 90, m=3)
plate('knapp_ned', 192, 64, 6, (52, 18, 21), .28, 1.0, ((190, 110, 70), 1.8), None, 90, m=3)
plate('knapp_av', 192, 64, 7, (20, 18, 19), .30, .85, ((44, 40, 37), 1.0), None, 80, m=3)
