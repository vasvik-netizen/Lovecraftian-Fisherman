"""python3 tools/teksturer/merk.py [modell ...] [--tall]
Gir modellene i assets/models teksturkoordinater og materiale. Trygt å kjøre om igjen, også på nye modeller.
Materialnummeret ligger i alfa i hjørnefargen: (nr * 8 + 4) / 255. Umerkede modeller har alfa 1 og får det gamle, malte utseendet.
Hva som er tre, stein, jern osv. bestemmes av modellens gruppe under, og av farge og form på hver del."""
import json, struct, sys, os, glob, collections
import numpy as np
from multiprocessing import Pool
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'models'))
NAVN = 'treverk malt_tre dekk panel skifer torv blikk jern rust mur berg puss tau not seilduk ull laer bein slimhud rur messing tegl bark menneskehud malt_flate lyng gress grus strand vadmel'.split()
METER = dict(treverk=1.6, malt_tre=1.6, dekk=1.6, panel=1.6, skifer=2.0, torv=2.0, blikk=1.6, jern=2.0, rust=1.2, mur=2.4, berg=5.0, puss=2.4, tau=.32, seilduk=2.0, ull=.5, laer=.8, bein=1.0, slimhud=1.4, rur=1.0, messing=.8, tegl=1.6, bark=1.2, menneskehud=.6, malt_flate=2.0, lyng=4., gress=3., grus=2.4, strand=3.)
METER['not'] = .8; METER['ull'] = .34; METER['vadmel'] = .7
ID = {n: i for i, n in enumerate(NAVN)}
AAR = {ID[n] for n in ('treverk', 'malt_tre', 'dekk', 'tau', 'bein', 'messing')}   # følger delens lengderetning
w = lambda s: s.split()
G = {}
for g, l in dict(
    hus='house_a house_b house_c tavern shop boathouse church row_house parsonage rorbu signe_hut barrack summer_house radio_shack stilt_a stilt_b stilt_hall dive_hut sunken_house lychgate shrine honsehus utedo losvakta stopul paletarn boden bronn gapahuk minnekors hesje grind klopp flettverk huske mastevrak vrakgods torvstabel',
    steinhus='stone_cottage ruin well tele_well ice_cellar rom_iskjeller', rom='rom_kro rom_butikk rom_kirke rom_fyr rom_bu rom_brev', fyr='lighthouse sounding_tower tide_tower', blikkhus='cannery tin_shed',
    betong='quay_rail quay_rail_end quay_white quay_white_end mole mole_end station_house station_main karthall punch_hole letter_door height_mark steel_cabinet loddstativ maalebord maalesnor maalerad kloss',
    baat='boat rowboat ghost_ship wreck timber_barge ice_wreck raft raft_end jekt baatrib baatdeler sjark skoyte', skip='half_ship bow_half pier_rust pier_rust_end hulk_ribs ruteskip rom_fremad',
    metall='anchor boiler_house rail_cart rail_track scrap_pile tin_stack fiskekran skrueport platevegg kjetting rorbro skipsplate kjelevrak spant boat_winch radio_mast buoy survey_buoy it_skrapjern dregg',
    berg='cave klippe_a klippe_b klippe_c rock_a rock_b rock_c skerry small_skerry sea_stack kneel_stone lantern_cairn stone_step steingard varde rom_hule tangrygg kullhaug knaus_a knaus_b knaus_c hullstein tuft sauekve',
    hogd='memorial standing_stone verse_stone short_grave long_grave grave merkestein stone_faering sea_idol',
    monster='leviathan lokker sluk tentacle follower blindhval eye_thing whale_carcass sea_legs klynger agn drowned draug haand gast blind_light landmaaler robed',
    bein='ribbein virvler rib_ring rib_row it_hvalbein hvalkjeve', messing='instruments it_kompass_syd it_linse it_lommeur it_messing it_sekstant it_skipsklokke it_kobbertraad divider_leg',
    tre='stokk trerot myrstokker pine_a pine_b tree_twisted', dyr='aerfugl hone hund hval katt kraake maake nise sau sel skarv gull', bjork='birch_dead birch_leaf ribbon_birch', tau='rope_coil', seil='it_seilduk', folk='fisher hands').items():
    for m in w(l): G[m] = g
KORT = set('grass_tuft heather reed flower_tuft kelp_tall kelp_pile pine_a pine_b birch_leaf bregne kjeks vier einer kratt storgress bjork_ung'.split())   # lages av planter.py, som setter alt selv
HOPP = ('fish_t', 'fish_s', 'fish_a', 'fish_b', 'fish_d', 'fish_f', 'fish_h', 'fish_k', 'fish_rokke')   # fisk har egen shader

def hsv(c):
    mx, mn = c.max(-1), c.min(-1); d = mx-mn+1e-9; r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, ((g-b)/d) % 6, np.where(mx == g, (b-r)/d+2, (r-g)/d+4))*60
    return h, (mx-mn)/(mx+1e-9), mx
srgb = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055)
TYP = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}; ANT = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)

def velg(g, navn, d, hoy):
    """materiale for én del. d: L, W, T (mål), n (snittretning), flat, y0, y1, yc, areal, h, s, v, ny (andel skrå flater), tri"""
    L, W, T, h, s, v = d['L'], d['W'], d['T'], d['h'], d['s'], d['v']; lang = L > 2.6*max(W, 1e-3); stang = W < .11 and T > .45*W and L > 5*W; graa = s < .13; skraa = d['skraa'] > .7; bla = 160 < h < 260 and s > .12
    if g == 'folk': return 'vadmel'
    if g == 'monster':
        if v > .62 and 25 < h < 75: return 'bein'
        return 'slimhud'
    if g == 'bein': return 'bein'
    if g == 'messing': return 'messing' if 20 < h < 62 and s > .3 else ('tau' if stang and graa and v > .5 else 'jern')
    if g == 'tau': return 'tau'
    if g == 'seil': return 'seilduk'
    if g == 'berg': return 'berg' if d['areal'] > .5 or graa else ('treverk' if lang else 'berg')
    if g == 'hogd': return 'treverk' if lang and 20 < h < 50 and s > .25 else 'berg'
    if g == 'tre': return 'bark' if h < 60 or graa else None
    if g == 'bjork': return 'malt_flate' if s < .2 else None
    if g == 'dyr': return None
    if g == 'rom' and not lang and d['areal'] > 2.5 and d['T'] < .6:
        if abs(d['stor'][1]) > .7: return 'dekk'
        return 'puss' if graa and v > .4 else 'panel'
    if v > .6 and s < .4 and not lang and d['areal'] < .2 and g in ('baat', 'ting', 'metall'): return None   # skiver og skilt som skal kunne leses
    if stang:   # tau, vaiere, rør
        if 22 < h < 58 and s > .14 and v > .33 and W < .075: return 'tau'
        if h <= 22 and s > .3: return 'rust'
        if graa and v > .62: return 'malt_tre'
        if g in ('metall', 'skip', 'betong', 'blikkhus', 'fyr') or (graa and v < .3): return 'jern'
        return 'treverk'
    if navn == 'rail_track' and h < 32 and s > .3: return 'rust'
    if g == 'metall': return 'treverk' if lang and 24 < h < 50 and .1 < s < .45 else ('rust' if h < 32 and s > .3 else 'jern')
    if g == 'skip':
        if 24 < h < 60 and .1 < s < .5 and d['flat']: return 'dekk' if d['areal'] > 3 else 'treverk'
        return 'rust' if h < 30 and s > .4 and d['areal'] < 3 else 'jern'
    if g == 'betong':
        if navn == 'steel_cabinet': return 'jern'
        if h < 32 and s > .3: return 'rust'
        if skraa and d['y1'] > .6*hoy and d['areal'] > 2 and navn.startswith(('station', 'karthall')): return 'skifer'
        if navn.startswith('mole') : return 'mur' if d['areal'] > 1.5 else 'berg'
        if lang and 20 < h < 60 and s > .12: return 'treverk'
        return 'puss'
    if g == 'fyr':
        if navn == 'lighthouse': return 'berg' if d['y1'] < 2 and graa and v < .5 else ('puss' if d['areal'] > 4 else 'jern')
        return 'puss' if d['areal'] > 3 else 'jern'
    pipe = .35 < W < 1.3 and T > .3 and L < 1.6 and d['yc'] > .62*hoy and not lang and (h < 40 or graa)
    maling = v > .55 or (h < 20 and s > .38) or (70 < h < 260 and s > .2)
    if g in ('hus', 'steinhus', 'blikkhus'):
        if pipe: return 'tegl' if g != 'blikkhus' else 'rust'
        if skraa and d['yc'] > .35*hoy and d['areal'] > .12:
            if 45 < h < 120 and s > .2: return 'torv'
            return 'blikk' if g == 'blikkhus' else 'skifer'
        if skraa and d['yc'] > .5*hoy and d['areal'] > .5: return 'torv' if 45 < h < 120 and s > .2 else ('blikk' if g == 'blikkhus' else 'skifer')
        if bla and v < .45 and d['areal'] < 1.2: return 'malt_flate'   # glass
        lav = d['y1'] < 1.25
        if g == 'steinhus' and not lang: return 'mur' if d['areal'] < 1e9 and (graa or 40 < h < 110) else ('treverk' if d['areal'] < 2 else 'mur')
        if g == 'blikkhus' and d['areal'] > 1 and not lang: return 'blikk' if d['y1'] > 1.3 else 'puss'
        if g == 'blikkhus' and lang and d['areal'] > .8: return 'blikk'
        if lav and not lang and (s < .17 or 50 < h < 110) and abs(d['n'][1]) < .5: return 'mur'
        if not lang and d['areal'] > 5: return 'panel'
        return 'malt_tre' if maling else 'treverk'
    if g == 'baat':
        if s > .12 and v > .5 and 30 < h < 62 and d['areal'] > 5 and L > 2 and not d['lukket'] and navn in ('jekt', 'ice_wreck', 'ghost_ship') and d['yc'] > .4*hoy: return 'seilduk'
        if not lang and d['areal'] > 6: return 'dekk'
        if h < 20 and s > .4 and v < .5 and d['areal'] < .4: return 'rust'
        if graa and v < .35 and d['areal'] < .6: return 'jern'
        return 'malt_tre' if maling else 'treverk'
    # løse ting
    if (navn.startswith('rik_') or navn == 'garnvegg') and d['flat'] is False and d['T'] > .05 and d['areal'] > 1.2 and L < 4.2 and not lang and d['lukket'] is False: return 'not'
    if navn in ('net_rack', 'cod_end', 'crab_pot') and not lang and d['areal'] > .4: return 'not'
    if navn == 'boot_row': return 'laer'
    if navn in ('camp', 'clay_camp', 'klessnor', 'smuggler') and d['areal'] > 1.5 and not lang: return 'seilduk'
    if navn in ('kelp_pile', 'kelp_man', 'kelp_tall', 'kelp_sea', 'reed', 'heather', 'grass_tuft', 'flower_tuft'): return None
    if h < 22 and s > .36 and v < .62: return 'rust' if not lang or W < .1 else 'malt_tre'
    if graa: return 'jern' if v < .42 and d['areal'] < 1.5 else ('berg' if d['areal'] > 3 and not lang else ('malt_tre' if lang else 'malt_flate'))
    if navn.startswith('klynge') and 90 < h < 200 and d['areal'] > .5: return 'seilduk'
    if bla or 110 < h < 200: return 'jern' if v < .5 else 'malt_flate'
    if 20 <= h < 66: return 'messing' if s > .58 and v > .4 and d['areal'] < .4 else 'treverk'
    return 'malt_tre'

def deler(P, I, C):
    """hver sammenhengende del med mål og farge"""
    q = np.unique(np.round(P*2000).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); n = q.max()+1; J = q[I]
    lab = connected_components(coo_matrix((np.ones(len(J)*2), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), (n, n)), False)[1][J[:, 0]]
    lab = np.unique(lab, return_inverse=True)[1].ravel(); kr = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); a = np.linalg.norm(kr, axis=1)/2; nn = kr/np.maximum(a*2, 1e-12)[:, None]; cc = C[I].mean(1); o = np.argsort(lab, kind='stable'); gr = np.split(o, np.cumsum(np.bincount(lab))[:-1]); ut = []
    for t in gr:
        p = np.unique(P[I[t]].reshape(-1, 3), axis=0); ar = a[t]; A = ar.sum()+1e-12; m = (nn[t]*ar[:, None]).sum(0)/A; fl = np.linalg.norm(m) > .97; k = nn[t][np.argmax(ar)]; e = p-p.mean(0)
        if len(p) > 3: ak = np.linalg.eigh(e.T@e)[1][:, 2]
        else: i = max(range(3), key=lambda i: np.linalg.norm(p[i]-p[i-1])) if len(p) == 3 else 0; ak = p[i]-p[i-1]
        # firkanter: følg en ekte kant, ikke diagonalen
        ed = P[I[t]]; ed = np.concatenate([ed[:, 1]-ed[:, 0], ed[:, 2]-ed[:, 1], ed[:, 0]-ed[:, 2]]); le = np.linalg.norm(ed, axis=1)+1e-9; al = np.abs(ed@ak)/le/(np.linalg.norm(ak)+1e-9); g = (al > .9)
        if g.any(): b = ed[np.argmax(np.where(g, le*al**6, 0))]; ak = b
        ak = ak/(np.linalg.norm(ak)+1e-9); b = k-ak*(k@ak); b = b/(np.linalg.norm(b)+1e-9) if np.linalg.norm(b) > .05 else np.cross(ak, [.31, .8, .52]); b = b/np.linalg.norm(b); c = np.cross(ak, b); pr = np.stack([e@ak, e@c, e@b], 1); mål = np.sort(np.ptp(pr, axis=0))[::-1]
        if np.ptp(e@c) > np.ptp(e@ak)*1.15 and fl: ak, c = c, -ak
        fv = (cc[t]*ar[:, None]).sum(0)/A; h, s, v = hsv(fv); ny_ = np.abs(nn[t][:, 1])
        ut.append(dict(t=t, L=mål[0], W=mål[1], T=mål[2], n=m, flat=fl, y0=p[:, 1].min(), y1=p[:, 1].max(), yc=p[:, 1].mean(), areal=A, h=float(h), s=float(s), v=float(v), skraa=float((ar*((nn[t][:, 1] > .3) & (nn[t][:, 1] < .95))).sum()/A), stor=k, lukket=np.linalg.norm(m) < .1, akse=ak, b=b, c=c, mid=p.mean(0)))
    return ut, nn, cc

def uv(m, d, P, tri, nn, r):
    """koordinater i fliser for hjørnene (n, 3, 2)"""
    me = METER[NAVN[m]]; Q = P[tri]; k = nn[d['t']]
    if NAVN[m] == 'tau':
        e = Q-d['mid']; R = max(d['W'], d['T'])/2+1e-4; an = np.arctan2(e@d['c'], e@d['b'])/(2*np.pi); mi = Q.mean(1)-d['mid']; am = np.arctan2(mi@d['c'], mi@d['b'])[:, None]/(2*np.pi); an = am+((an-am+.5) % 1-.5)
        if d['W'] > .3: return np.stack([(e@d['akse'])/me, (e@d['b'])/me], -1)
        return np.stack([(Q@d['akse'])/(2*np.pi*R*1.6)/1, an], -1)
    if m in AAR:
        o = r.random(2); c = np.abs(k@d['c'])[:, None] > np.abs(k@d['b'])[:, None]; a = np.abs(k@d['akse'])[:, None] > .8; u = np.where(a, Q@d['c'], Q@d['akse']); v = np.where(a, Q@d['b'], np.where(c, Q@d['b'], Q@d['c'])); return np.stack([u, v], -1)/me+o
    if NAVN[m] in ('skifer', 'blikk', 'torv') and d['skraa'] > .7: d = dict(d, flat=True, n=d['stor'])
    if d['flat']: k = np.broadcast_to(d['n']/np.linalg.norm(d['n']), k.shape)
    vegg = np.abs(k[:, 1]) < (.985 if d['flat'] and NAVN[m] in ('skifer', 'blikk', 'torv') else .72)
    hz = np.stack([k[:, 2], 0*k[:, 0], -k[:, 0]], -1)
    if not d['flat']: an = np.round(np.arctan2(hz[:, 0], hz[:, 2])/(np.pi/2))*np.pi/2; hz = np.stack([np.sin(an), 0*an, np.cos(an)], -1)
    hz = hz/(np.linalg.norm(hz, axis=1, keepdims=True)+1e-9); ned = np.cross(k, hz) if d['flat'] else np.broadcast_to([0., -1, 0], k.shape); ned = np.where(ned[:, 1:2] > 0, -ned, ned)
    u = np.where(vegg[:, None], np.einsum('ijk,ik->ij', Q, hz), Q[..., 0]); v = np.where(vegg[:, None], np.einsum('ijk,ik->ij', Q, ned), Q[..., 2]); return np.stack([u, v], -1)/me

def folk(C, hode, y, navn):
    """farge avgjør på folk: hud, ull eller lær"""
    h, s, v = hsv(C); hud = (h > 6) & (h < 34) & (s > .2) & (s < .62) & (v > .55); m = np.full(len(C), ID['ull' if hode else 'vadmel']); m[(y < .32) & (v < .4)] = ID['laer']; m[(h > 34) & (h < 62) & (s > .42)] = ID['laer']; m[hud] = ID['menneskehud']; return m

def modell(f):
    navn = os.path.basename(f)[:-4]; b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); 
    if j.get('skins'): return   # figurene har egen tekstur, se tools/folk/spill.py
    bn = b[28+n:]; r = np.random.default_rng(sum(map(ord, navn)))
    def les(i):
        A = j['accessors'][i]; V = j['bufferViews'][A['bufferView']]; t = TYP[A['componentType']]; k = ANT[A['type']]; o = V.get('byteOffset', 0)+A.get('byteOffset', 0); st = V.get('byteStride') or np.dtype(t).itemsize*k
        return np.ndarray((A['count'], k), t, bn, o, (st, np.dtype(t).itemsize)).copy()
    pr = [(m, p) for m in j['meshes'] for p in m['primitives']]; tell = collections.Counter(); g = G.get(navn) or ('folk' if navn.startswith(('npc_', 'folk_', 'hender')) else ('bein' if 'kjeve' in navn else 'ting'))
    hoy = max(j['accessors'][p['attributes']['POSITION']]['max'][1] for _, p in pr); nye = []; hod = {q['mesh']: q.get('name', '') for q in j['nodes'] if 'mesh' in q}
    for mi, m in enumerate(j['meshes']):
        for p in m['primitives']:
            at = p['attributes']; D = {k: les(i) for k, i in at.items() if k != 'TEXCOORD_0'}; I = les(p['indices']).astype(np.int64).reshape(-1, 3); glo = 'Glow' in j['materials'][p.get('material', 0)]['name']
            if glo or 'COLOR_0' not in D: nye.append((p, D, I)); continue
            P = D['POSITION'].astype(np.float64); C = srgb(D['COLOR_0'][:, :3]/(65535. if D['COLOR_0'].dtype == np.uint16 else 255. if D['COLOR_0'].dtype == np.uint8 else 1.)); ds, nn, cc = deler(P, I, C); M = np.full(len(I), 31); U = np.zeros((len(I), 3, 2))
            for d in ds:
                t = d['t']
                if g == 'folk':
                    hd = hod.get(mi, '').startswith('Head'); k = folk(cc[t], hd, P[I[t]].mean(1)[:, 1], navn)
                    if hd: k = np.where(cc[t].max(1) > .47, ID['menneskehud'], ID['ull'])
                    M[t] = k
                    for q in np.unique(k): e = k == q; d2 = dict(d, t=t[e]); U[t[e]] = uv(q, d2, P, I[t[e]], nn, r)
                    continue
                q = velg(g, navn, d, hoy)
                if q is None: continue
                M[t] = ID[q]; U[t] = uv(ID[q], d, P, I[t], nn, r)
            # flytt hele fliser bort så tallene holder seg små
            U -= np.floor(U.mean(1, keepdims=True)) if False else np.floor(U.min((0, 1)))
            for q, x in zip(*np.unique(M, return_counts=True)): tell[NAVN[q] if q < 30 else '-'] += int(x)
            cor = I.ravel(); mm = np.repeat(M, 3); uu = U.reshape(-1, 2).astype(np.float32); key = np.column_stack([cor, mm, np.round(uu*4096).astype(np.int64)]); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            D = {k: v[cor[fi]] for k, v in D.items()}; full = 65535 if D['COLOR_0'].dtype == np.uint16 else 255
            if D['COLOR_0'].shape[1] == 3: D['COLOR_0'] = np.column_stack([D['COLOR_0'], np.full(len(fi), full, D['COLOR_0'].dtype)])
            D['COLOR_0'][:, 3] = np.where(mm[fi] < 30, np.round((mm[fi]*8+4)/255*full), full); D['TEXCOORD_0'] = uu[fi]; nye.append((p, D, inv.reshape(-1, 3)))
    buf = bytearray(); bv = []; ac = []
    def ny_(a, typ, ct, mål, mm=False):
        while len(buf) % 4: buf.append(0)
        bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=mål)); q = dict(bufferView=len(bv)-1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=typ)
        if mm: q['min'], q['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        if ct in (5121, 5123) and mål == 34962: q['normalized'] = True
        buf.extend(a.tobytes()); ac.append(q); return len(ac)-1
    CT = {np.dtype(v): k for k, v in TYP.items()}; kj = {a.get('bufferView') for i, a in enumerate(j['accessors'])}; assert not j.get('skins') and not j.get('animations') and not j.get('images'), navn
    for p, D, I in nye:
        p['attributes'] = {k: ny_(v, f'VEC{v.shape[1]}', CT[v.dtype], 34962, k == 'POSITION') for k, v in D.items()}; big = len(D['POSITION']) > 65535; p['indices'] = ny_(I.astype(np.uint32 if big else np.uint16).ravel(), 'SCALAR', 5125 if big else 5123, 34963)
    j['bufferViews'], j['accessors'], j['buffers'] = bv, ac, [dict(byteLength=len(buf))]
    while len(buf) % 4: buf.append(0)
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4); ut = struct.pack('<4sII', b'glTF', 2, 28+len(s)+len(buf))+struct.pack('<I4s', len(s), b'JSON')+s+struct.pack('<I4s', len(buf), b'BIN\0')+bytes(buf)
    if ut != b: open(f, 'wb').write(ut)
    return navn, g, dict(tell.most_common())
if __name__ == '__main__':
    v = [a for a in sys.argv[1:] if not a.startswith('-')]; F = [f for f in sorted(glob.glob(ROT+'/*.glb')) if (os.path.basename(f)[:-4] in v if v else not os.path.basename(f).startswith(HOPP) or 'fish_post' in f or 'fish_rack' in f)]
    F = [f for f in F if os.path.basename(f)[:-4] not in KORT]
    with Pool() as p:
        for q in p.imap(modell, F): print(*q) if '--tall' in sys.argv or v else None
    print('merket', len(F), 'modeller')
