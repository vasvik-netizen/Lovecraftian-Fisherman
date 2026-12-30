"""Gjør bilder av fiskene om til tegninger i fangstboka: penn og blekk over tynn vannfarge. Bruk: python3 tools/bok.py <mappe>"""
import glob, json, os, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); INK = np.array([38, 30, 27])/255
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), 'float32')/255
def smooth(al):    # runder av kantene i modellen, men lar tynne ting som tenner og snorer stå
    im = Image.fromarray((al*255).astype('uint8')); thick = im.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(9)); thin = np.clip(al-np.asarray(thick, 'float32')/255, 0, 1)
    return np.maximum(np.clip((blur(al, 3.2)-.5)*4+.5, 0, 1), thin)
def noise(h, w, s, rng): return np.asarray(Image.fromarray((rng.random((max(2, h//s), max(2, w//s)))*255).astype('uint8')).resize((w, h), Image.BICUBIC), 'float32')/255
def draw(src, dst):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getbbox()); k = 640/max(im.width, im.height*1.6); im = im.resize((int(im.width*k), int(im.height*k)), Image.LANCZOS)
    p = 14; q = Image.new('RGBA', (im.width+2*p, im.height+2*p)); q.paste(im, (p, p)); a = np.asarray(q, 'float32')/255; h, w = a.shape[:2]; c = a[..., :3]; al = smooth(a[..., 3])
    lum = c@[.3, .59, .11]; ok = (a[..., 3] > .9) & (lum < np.percentile(lum[a[..., 3] > .5], 72)); w_ = blur(ok.astype('float32'), 16)    # blanke flater får fargen fra det rundt
    soft = np.dstack([blur(c[..., i]*ok, 16)/np.maximum(w_, .02) for i in range(3)]); f = np.clip((1-ok)*1.0, 0, 1)[..., None]; c = c*(1-f)+soft*1.12*f
    rng = np.random.default_rng(zlib.crc32(os.path.basename(src).encode())); L = c@[.3, .59, .11]; m = al > .5
    lo, hi = np.percentile(L[m], [3, 97]); T = np.clip((L-lo)/(hi-lo+1e-4), 0, 1); T = .5*blur(np.where(m, T, .72), 6)+.5*blur(np.where(m, T, .72), 1.2); T = np.clip(T+.22*(noise(h, w, 90, rng)-.5), 0, 1)
    y, x = np.mgrid[0:h, 0:w].astype('float32'); wob = noise(h, w, 40, rng)*9
    def hatch(ang, gap, lim, wd):    # strekene blir tykkere jo mørkere det er
        d = (x*np.cos(ang)+y*np.sin(ang)+wob) % gap; t = np.clip((lim-T)/lim, 0, 1)*wd; return np.clip(t-np.abs(d-gap/2)+.6, 0, 1)*(noise(h, w, 7, rng) > .16)
    ink = np.maximum.reduce([hatch(1.1, 7.5, .62, 2.1), hatch(-.55, 8.5, .36, 1.9), hatch(.2, 6.0, .16, 2.0)])*m
    K = np.minimum(lum, np.percentile(lum[m], 70)); K = K/(K.max()+1e-4); gy, gx = np.gradient(blur(np.where(m, K, 1), .8)); ink = np.maximum(ink, np.clip(np.hypot(gx, gy)*7-.55, 0, 1)*(blur(al, 3) > .93))
    s = blur(al, 1.4+1.3*0); gy, gx = np.gradient(s); line = np.clip(np.hypot(gx, gy)*(4.2+3.2*noise(h, w, 60, rng))-.18, 0, 1); ink = np.maximum(ink, line)*.94
    g = L[..., None]; wash = np.clip((g+(c-g)*1.25)*1.35+.10, 0, 1); wa = blur(al, 5)*(.30+.34*noise(h, w, 55, rng))*np.clip(1.25-T*.55, .4, 1); wa = wa*(blur(al, 2) > .35+.25*noise(h, w, 25, rng))
    A = ink+wa*(1-ink); rgb = (INK*ink[..., None]+wash*(wa*(1-ink))[..., None])/np.maximum(A, 1e-4)[..., None]
    Image.fromarray((np.dstack([np.clip(rgb, 0, 1), A])*255).astype('uint8')).save(dst, quality=74, alpha_quality=80, method=6)
def dish(src, dst):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getbbox()); k = 300/max(im.size); im.resize((int(im.width*k), int(im.height*k)), Image.LANCZOS).save(dst)
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(f'{ROOT}/assets/bok', exist_ok=True); fish = {f['id'] for f in json.load(open(f'{ROOT}/data/fish.json'))}
    with ProcessPoolExecutor() as ex:
        for f in glob.glob(d+'/*.png'):
            n = os.path.basename(f)[:-4]; ex.submit(draw, f, f'{ROOT}/assets/bok/{n}.webp') if n in fish else ex.submit(dish, f, f'{ROOT}/assets/icons/{n}.png')
