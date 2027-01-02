"""Bakkeflater fra fotografier. Bildene ligger i tools/teksturer/foto/<flate>.jpg, og kilde og fotograf i foto/kilder.json.
Fotoet gjøres om til det samme som de malte flatene gir (se lag.py): jevnt lys, kanter som møtes, og noen få toner i stedet for fotokorn."""
import os, json
import numpy as np
from PIL import Image, ImageOps
import pensel as P
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foto')

def sti(navn): return f'{D}/{navn}.jpg'
def har(navn): return os.path.exists(sti(navn))

def les(navn):
    k = json.load(open(f'{D}/kilder.json')).get(navn, {}); b = ImageOps.exif_transpose(Image.open(sti(navn))).convert('RGB')
    s = int(min(b.size)*k.get('utsnitt', 1)); x = int((b.size[0]-s)*k.get('x', .5)); y = int((b.size[1]-s)*k.get('y', .5))
    return np.asarray(b.crop((x, y, x+s, y+s)).resize((P.N, P.N), Image.LANCZOS), np.float32)/255, k

def ring(a):
    """Kantene møtes: bildet blandes med seg selv, flyttet en halv bredde, der kanten er. Skjøten følger lyse og mørke felt."""
    b = np.roll(a, (P.N//2, P.N//2), (0, 1)); kant = np.minimum(np.minimum(P.X, 1-P.X), np.minimum(P.Y, 1-P.Y))
    m = P.ss(.10, .16, kant+(P.ns(901, 26)-.5)*.10)[..., None]; m = m*(kant > .004)[..., None]
    return a*m+b*(1-m)

def flate(navn, glans, farge):
    a, k = les(navn); lys = a.mean(-1)
    a = a*(lys.mean()/np.maximum(P.nd.gaussian_filter(lys, P.N*.12, mode='reflect'), .05))[..., None]   # bort med skygge på tvers av bildet
    a = P.kuwahara(ring(np.clip(a, 0, 1)), 3); v = P.eq(a.mean(-1)); fin = P.blur(a.mean(-1), 1.2); fin = (fin-P.blur(fin, 40)); fin = fin/(fin.std()+1e-6)
    t = k.get('kraft', 1)*(.46*(P.poster(v, .18, .42, .68, .9, soft=.04)-.5)+.07*np.clip(fin, -2, 2)); h = 7*np.clip(fin, -2.5, 2.5)+6*P.blur(v, 6)
    o = P.ramp(v, *k['farger']) if 'farger' in k else .35*a+.65*a.mean(-1)[..., None]
    if 'farger' not in k: o = np.clip(o*P.rgb(farge)/o.mean((0, 1)), 0, 1)   # fotoets egne fargeskift, men i spillets palett
    return t, h, o, P.ss(.35, .75, P.fbm(902, 50))*k.get('dekke', .35), np.zeros((P.N, P.N), np.float32)+glans
