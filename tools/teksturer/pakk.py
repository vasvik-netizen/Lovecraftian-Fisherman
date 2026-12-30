"""python3 tools/teksturer/pakk.py [mappe]   Pakker flatene fra lag.py til spillets teksturlag (6 x 5 ruter, i samme rekkefølge som materialer.FLATER).
flater: rgb og dekke. Der dekket er 0 er rgb lys/mørk i forhold til modellens farge (0,5 = lik), der det er 1 er rgb fargen selv. relieff: normal x, y og glans."""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materialer import FLATER
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/teksturer'; UT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'textures'))
IMP = '[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/lossy_quality=0.7\ncompress/hdr_compression=1\ncompress/channel_pack=%d\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=6\nslices/vertical=5\n'
for navn, n in (('', 1024), ('_lav', 512)):
    A = np.zeros((5*n, 6*n, 4), np.uint8)+128; B = np.zeros((5*n, 6*n, 3), np.uint8)+128
    for i, (nv, *_) in enumerate(FLATER):
        y, x = i//6*n, i % 6*n; a = Image.open(f'{D}/{nv}/{nv}_spill.png'); b = Image.fromarray(np.load(f'{D}/{nv}/r.npy'))
        if a.size[0] != n:
            a = Image.merge('RGBA', [c.resize((n, n), Image.BOX) for c in a.split()]); b = b.resize((n, n), Image.BOX)
        A[y:y+n, x:x+n] = np.array(a); B[y:y+n, x:x+n] = np.array(b)
    for f, q, ql, cp in ((f'flater{navn}', A, 92, 0), (f'relieff{navn}', B, 90, 1)):
        Image.fromarray(q).save(f'{UT}/{f}.webp', quality=ql, method=4, exact=True, alpha_quality=100)
        if not os.path.exists(f'{UT}/{f}.webp.import'): open(f'{UT}/{f}.webp.import', 'w').write(IMP % cp)
        print(f, os.path.getsize(f'{UT}/{f}.webp')//1024, 'kB')
