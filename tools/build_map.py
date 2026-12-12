import xml.etree.ElementTree as ET, math, json, random, sys
import numpy as np
from PIL import Image, ImageDraw

SRC = sys.argv[1]
r = ET.parse(SRC).getroot()
b = r.find('bounds').attrib
minlat, minlon, maxlat, maxlon = (float(b[k]) for k in ('minlat', 'minlon', 'maxlat', 'maxlon'))
PPM = 2.0  # map pixels per metre
kx = math.cos(math.radians((minlat + maxlat) / 2)) * 111320 * PPM
ky = 110540 * PPM
W = int((maxlon - minlon) * kx); H = int((maxlat - minlat) * ky)
CELL = 4  # collision cell px (2 m)
TILE = 8  # name tile px (4 m)


def P(lat, lon):
    return ((lon - minlon) * kx, (maxlat - lat) * ky)

nodes = {}; ntags = {}
for n in r.findall('node'):
    nodes[n.get('id')] = P(float(n.get('lat')), float(n.get('lon')))
    t = {x.get('k'): x.get('v') for x in n.findall('tag')}
    if t: ntags[n.get('id')] = t
ways = {}; wtags = {}
for w in r.findall('way'):
    pts = [nodes[nd.get('ref')] for nd in w.findall('nd') if nd.get('ref') in nodes]
    ways[w.get('id')] = pts
    wtags[w.get('id')] = {x.get('k'): x.get('v') for x in w.findall('tag')}
# local corrections: streets that are pedestrian in reality
PEDESTRIAN_FIX = {'290326698',                                            # Calle Cuba
                  '23652773', '499703229', '607991156', '209997505', '209997518'}  # Calle La Cámara (tramos marcados como calzada)
for _wid in PEDESTRIAN_FIX:
    if _wid in wtags: wtags[_wid]['highway'] = 'pedestrian'; wtags[_wid].pop('oneway', None)


def join_rings(segs):
    segs = [list(s) for s in segs if len(s) > 1]; rings = []
    while segs:
        cur = segs.pop(0)
        changed = True
        while cur[0] != cur[-1] and changed:
            changed = False
            for i, s in enumerate(segs):
                if s[0] == cur[-1]: cur += s[1:]
                elif s[-1] == cur[-1]: cur += s[::-1][1:]
                elif s[-1] == cur[0]: cur = s[:-1] + cur
                elif s[0] == cur[0]: cur = s[::-1][:-1] + cur
                else: continue
                segs.pop(i); changed = True; break
        rings.append(cur)
    return rings

areas = []  # (tags, outer_rings, inner_rings)
used_in_mp = set()
for rel in r.findall('relation'):
    t = {x.get('k'): x.get('v') for x in rel.findall('tag')}
    if t.get('type') != 'multipolygon': continue
    outer = [ways[m.get('ref')] for m in rel.findall('member') if m.get('type') == 'way' and m.get('role') == 'outer' and m.get('ref') in ways]
    inner = [ways[m.get('ref')] for m in rel.findall('member') if m.get('type') == 'way' and m.get('role') == 'inner' and m.get('ref') in ways]
    if outer: areas.append((t, join_rings(outer), join_rings(inner)))
for wid, pts in ways.items():
    t = wtags[wid]
    if len(pts) > 3 and pts[0] == pts[-1] and 'highway' not in t or (t.get('area') == 'yes' and len(pts) > 3):
        areas.append((t, [pts], []))

# class ids
GROUND, GRASS, WATER, PITCH, PARK, PLAZA, ROAD, PATH, BUILD, RAIL, COURT, HARD = range(12)
cls = Image.new('L', (W, H), GROUND); dc = ImageDraw.Draw(cls)
bid = Image.new('I', (W, H), 0); db = ImageDraw.Draw(bid)


def area_class(t):
    if 'building' in t or t.get('amenity') == 'place_of_worship' and 'building' in t: return BUILD
    if t.get('natural') == 'water' or 'waterway' in t: return WATER
    if t.get('leisure') == 'pitch' and t.get('surface') in ('concrete', 'asphalt', 'paving_stones', 'tartan', 'acrylic'): return HARD
    if t.get('leisure') == 'sports_centre' and 'building' not in t: return None
    if t.get('leisure') in ('pitch', 'track', 'stadium'): return PITCH
    if t.get('leisure') in ('park', 'garden', 'playground') or t.get('landuse') in ('grass', 'village_green', 'meadow'): return GRASS
    if t.get('amenity') == 'parking':
        if t.get('name') == 'Aparcamiento La Exposición': return COURT
        if t.get('parking') == 'underground' or str(t.get('layer', '0')).startswith('-'): return PLAZA
        return PARK
    if t.get('highway') in ('pedestrian', 'footway') or t.get('place') == 'square': return PLAZA
    if t.get('landuse') == 'railway': return RAIL
    return None

def axrect(pts):
    """minimum-area rectangle of a polygon, turned axis-aligned (same centre and sides)"""
    pts = [tuple(p) for p in pts]
    if len(pts) > 1 and pts[0] == pts[-1]: pts = pts[:-1]
    best = None
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        ang = math.atan2(y1 - y0, x1 - x0); ca, sa = math.cos(ang), math.sin(ang)
        us = [x * ca + y * sa for x, y in pts]; vs = [-x * sa + y * ca for x, y in pts]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]: best = (area, ang, min(us), max(us), min(vs), max(vs))
    _, ang, u0, u1, v0, v1 = best; ca, sa = math.cos(ang), math.sin(ang)
    mu, mv = (u0 + u1) / 2, (v0 + v1) / 2; mx, my = mu * ca - mv * sa, mu * sa + mv * ca
    w, h = (u1 - u0, v1 - v0) if abs(ca) >= abs(sa) else (v1 - v0, u1 - u0)
    return [(mx - w / 2, my - h / 2), (mx + w / 2, my - h / 2), (mx + w / 2, my + h / 2), (mx - w / 2, my + h / 2)]
AXIS_CLASSES = {PITCH, HARD, PARK}
order = [RAIL, PLAZA, PARK, COURT, GRASS, PITCH, HARD, WATER]
for c in order:
    for t, outs, ins in areas:
        if area_class(t) == c:
            for o in outs:
                if len(o) > 2: dc.polygon(axrect(o) if c in AXIS_CLASSES else o, fill=c)
            for i in ins:
                if len(i) > 2: dc.polygon(i, fill=GROUND)

# roads
RW = {'trunk': 20, 'primary': 20, 'secondary': 17, 'tertiary': 15, 'residential': 12, 'unclassified': 12,
      'living_street': 10, 'service': 7, 'pedestrian': 6, 'footway': 2.5, 'path': 2.5, 'cycleway': 2.5, 'steps': 2.5}
CAR = {'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service'}
roads = []
for wid, pts in ways.items():
    t = wtags[wid]; h = t.get('highway')
    if h in RW and len(pts) > 1 and t.get('area') != 'yes':
        roads.append((RW[h] * PPM, h, t, pts))
roads.sort(key=lambda x: x[0])
exec(open('tools/schematize.py').read())
roads = schematize(roads)
roads.sort(key=lambda x: x[0])
# tidy, tile-aligned areas: majority class per 8x8 px block (4 m)
_a = np.array(cls); _Q = 8; _h, _w = H // _Q, W // _Q
_blk = _a[:_h * _Q, :_w * _Q].reshape(_h, _Q, _w, _Q)
_cnt = np.stack([(_blk == k).sum(axis=(1, 3)) for k in range(12)])
_cnt[GROUND] = _cnt[GROUND] * 0.8          # ties go to the mapped feature
_mode = _cnt.argmax(0).astype(np.uint8)
_a[:_h * _Q, :_w * _Q] = np.repeat(np.repeat(_mode, _Q, 0), _Q, 1)
cls = Image.fromarray(_a); dc = ImageDraw.Draw(cls)
# buildings
k = 0
for t, outs, ins in areas:
    if area_class(t) == BUILD:
        k += 1
        for o in outs:
            if len(o) > 2: dc.polygon(o, fill=BUILD); db.polygon(o, fill=k)
        for i in ins:
            if len(i) > 2: dc.polygon(i, fill=GROUND); db.polygon(i, fill=0)

# roads (drawn over the buildings: they cut through)
def _seg_rect(d, a, b, w, fill):
    x0, y0 = a; x1, y1 = b; hw = w / 2
    d.rectangle([min(x0, x1) - hw, min(y0, y1) - hw, max(x0, x1) + hw - 1, max(y0, y1) + hw - 1], fill=fill)
for wpx, h, t, pts in roads:
    if h in CAR: continue
    for a_, b_ in zip(pts, pts[1:]): _seg_rect(dc, a_, b_, wpx, PLAZA)
for wpx, h, t, pts in roads:
    if h not in CAR: continue
    for a_, b_ in zip(pts, pts[1:]): _seg_rect(dc, a_, b_, wpx, ROAD)
C = np.array(cls); B = np.array(bid)
SKIP = globals().get('SKIP_RENDER', False)
yy, xx = np.indices((H, W), dtype=np.int32)
rng = np.random.default_rng(7)
img = np.zeros((1, 1, 3), np.uint8) if SKIP else np.zeros((H, W, 3), np.uint8)
spk = np.ones((1, 1))


def put(mask, col):
    if not SKIP: img[mask] = col

if not SKIP:
    # ground: sidewalk slabs
    gm = C == GROUND
    put(gm, (196, 192, 182)); put(gm & ((xx % 8 == 0) | (yy % 8 == 0)), (180, 176, 166))
    # plaza paving
    pm = C == PLAZA
    put(pm, (222, 206, 168)); put(pm & (((xx + (yy // 6) * 3) % 6 == 0) | (yy % 6 == 0)), (204, 186, 148))
    # path
    put(C == PATH, (210, 196, 160))
    # rail
    rm = C == RAIL; put(rm, (150, 140, 128)); put(rm & (yy % 5 == 0), (110, 96, 84))
    # grass
    grm = C == GRASS
    put(grm, (104, 168, 72))
    spk = rng.random((H, W))
    put(grm & (spk < 0.06), (86, 146, 58)); put(grm & (spk > 0.97), (130, 190, 90))
    # pitch
    pim = C == PITCH
    put(pim, (82, 160, 84)); put(pim & ((xx // 10) % 2 == 0), (92, 172, 92))
    # water
    wm = C == WATER
    put(wm, (72, 132, 196)); put(wm & ((xx + yy * 3) % 17 == 0), (140, 190, 235))
    # parking
    pk = C == PARK
    put(pk, (128, 128, 134)); put(pk & (xx % 10 == 0) & (yy % 12 < 7), (220, 220, 220))
    # road
    pass
ro = C == ROAD
put(ro, (84, 86, 96)); put(ro & (spk < 0.04), (96, 98, 108))
# road edge (curb)
pad = np.pad(ro, 1)
edge = ro & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
put(edge, (150, 150, 158))
# centre dashes on wide roads
cd = ImageDraw.Draw(Image.new('L', (1, 1)))
dash = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(dash)
for wpx, h, t, pts in roads:
    if h in ('trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified') and wpx >= 16:
        acc = 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); s = 0
            while s < L:
                ph = (acc + s) % 12
                if ph < 6:
                    e = min(L, s + 6 - ph)
                    dd.line([(x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L), (x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L)], fill=255, width=1)
                    s = e
                else:
                    s = min(L, s + 12 - ph)
            acc += L
put((np.array(dash) > 0) & ro, (236, 232, 210))

if not SKIP:
    # buildings: roof colours, south wall band, outline
    ROOFS = [(176, 84, 64), (160, 74, 58), (190, 104, 78), (122, 124, 138), (140, 96, 80), (168, 120, 92), (110, 112, 126)]
    bm = C == BUILD
    pal = np.array(ROOFS, np.uint8)
    idx = ((B.astype(np.int64) * 2654435761) % 7).astype(int)
    roof = pal[idx]
    shade = ((yy % 4) == 0)[..., None]
    roof = np.where(shade, (roof * 0.88).astype(np.uint8), roof)
    img[bm] = roof[bm]
    WALL = 6
    below = np.zeros_like(bm)
    for d in range(1, WALL + 1):
        sh = np.zeros_like(bm); sh[:-d] = ~bm[d:] | (B[d:] != B[:-d]); below |= sh
    wall = bm & below
    put(wall, (226, 214, 190))
    put(wall & (xx % 5 < 2) & (yy % 6 >= 2) & (yy % 6 <= 3), (70, 90, 120))
    padb = np.pad(B, 1)
    ol = bm & ((padb[:-2, 1:-1] != B) | (padb[2:, 1:-1] != B) | (padb[1:-1, :-2] != B) | (padb[1:-1, 2:] != B))
    put(ol, (52, 40, 44))
    
    pass
# trees in parks
im = Image.new('RGB', (W, H)) if not SKIP else Image.new('RGB', (8, 8)); di = ImageDraw.Draw(im)
if not SKIP: im = Image.fromarray(img); di = ImageDraw.Draw(im)
trng = random.Random(3)
treepos = []
TREE_GAP = 28
tgrid = {}
for _ in range(9000):
    x = trng.randrange(9, W - 9); y = trng.randrange(9, H - 9)
    if C[y, x] != GRASS or C[y - 8:y + 9, x - 8:x + 9].min() != GRASS: continue
    gx, gy = x // TREE_GAP, y // TREE_GAP
    if any(abs(x - a) ** 2 + abs(y - b) ** 2 < TREE_GAP ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in tgrid.get((gx + i, gy + j), [])): continue
    tgrid.setdefault((gx, gy), []).append((x, y)); treepos.append((x, y))
for x, y in treepos:
    di.ellipse([x - 5, y - 4, x + 5, y + 6], fill=(40, 70, 40))
    di.ellipse([x - 5, y - 5, x + 5, y + 4], fill=(46, 112, 52))
    di.ellipse([x - 3, y - 4, x + 1, y - 1], fill=(84, 150, 70))
if not SKIP:
    im = im.convert('P', palette=Image.ADAPTIVE, colors=96)
    im.save('osm/map_pixel.png', optimize=True)

# collision grid (2 m cells)
cw, ch = W // CELL, H // CELL
Cc = C[:ch * CELL, :cw * CELL].reshape(ch, CELL, cw, CELL)
blocked = ((Cc == BUILD) | (Cc == WATER)).mean(axis=(1, 3)) > 0.5
for x, y in treepos:
    blocked[min(ch - 1, y // CELL), min(cw - 1, x // CELL)] = True


def rle(a):
    a = a.ravel().tolist(); out = []; prev = a[0]; n = 0
    for v in a:
        if v == prev: n += 1
        else: out += [prev, n]; prev = v; n = 1
    out += [prev, n]; return out

# street name grid (4 m tiles)
def clean(n):
    if ' / ' in n: n = n.split(' / ')[-1]
    return n.replace('"', '').replace(', El Españolito', ' El Españolito').strip()
tw, th = W // TILE, H // TILE
ng = Image.new('L', (tw, th), 0); dn = ImageDraw.Draw(ng)
names = ['']; nid = {}
def gid(n):
    if n not in nid: nid[n] = len(names); names.append(n)
    return nid[n]
for t, outs, ins in areas:
    if t.get('name') and (t.get('place') == 'square' or t.get('highway') in ('pedestrian', 'footway')):
        for o in outs: dn.polygon([(x / TILE, y / TILE) for x, y in o], fill=gid(clean(t['name'])))
for wpx, h, t, pts in roads:
    if t.get('name') and h not in ('steps',):
        n = gid(clean(t['name']))
        wt = max(1, int(round((wpx / PPM + 6) / (TILE / PPM))))
        dn.line([(x / TILE, y / TILE) for x, y in pts], fill=n, width=wt, joint='curve')
NG = np.array(ng)
counts = np.bincount(NG.ravel(), minlength=len(names))

# POIs
POI_AMEN = {'police': 'Comisaría', 'townhall': '', 'hospital': '', 'clinic': '', 'library': '', 'school': '', 'marketplace': '',
            'place_of_worship': '', 'post_office': '', 'courthouse': '', 'theatre': ''}
pois = []
def add_poi(t, poly):
    n = t.get('name')
    if not n: return
    if not (t.get('amenity') in POI_AMEN or t.get('tourism') in ('museum', 'artwork', 'attraction') or t.get('historic') in ('monument', 'building')): return
    if n in ('Hispa Post', 'Suite 1907'): return
    pois.append({'n': n, 'p': [[round(x), round(y)] for x, y in poly]})
for nid_, t in ntags.items():
    add_poi(t, [nodes[nid_]])
for wid, t in wtags.items():
    pts = ways[wid]
    if len(pts) > 2: add_poi(t, pts[::max(1, len(pts) // 24)])
for rel in r.findall('relation'):
    t = {x.get('k'): x.get('v') for x in rel.findall('tag')}
    outs = [ways[m.get('ref')] for m in rel.findall('member') if m.get('type') == 'way' and m.get('role') == 'outer' and m.get('ref') in ways]
    if outs and t.get('name'):
        ring = join_rings(outs)[0]
        if t.get('place') == 'square' or t.get('highway') == 'pedestrian':
            pass
        else: add_poi(t, ring[::max(1, len(ring) // 24)])
seen = set(); pois2 = []
for p in pois:
    if p['n'] not in seen: seen.add(p['n']); pois2.append(p)
streets = [n for i, n in enumerate(names) if i and counts[i] >= 12 and not n.startswith('Accesos')]
spawn = next(p['p'][0] for p in pois2 if 'Policía Local' in p['n'])
data = {'W': W, 'H': H, 'cell': CELL, 'tile': TILE, 'cw': cw, 'ch': ch, 'tw': tw, 'th': th,
        'col': rle(blocked.astype(int)), 'ng': rle(NG), 'names': names, 'streets': streets, 'pois': pois2, 'spawn': spawn}
json.dump(data, open('osm/data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(W, H, len(streets), len(pois2), len(treepos))
print([p['n'] for p in pois2]); print(streets)

# ---------- ortho pixel-art base ----------
import os
if os.path.exists('osm/ortho.png'):
    from PIL import ImageEnhance, ImageFilter
    o = Image.open('osm/ortho.png').convert('RGB').resize((W, H), Image.LANCZOS)
    arr = np.asarray(o).astype(np.float32) / 255
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * np.array([1.02, 1.0, 0.93]); lum = arr.mean(axis=2, keepdims=True)
    shadow = np.clip((0.5 - lum) / 0.3, 0, 1)
    warm = np.array([1.0, 1.0, 0.96])
    gray = arr.mean(axis=2, keepdims=True)
    arr = arr * (1 - shadow * 0.75) + gray * warm * (shadow * 0.75)
    arr = arr ** 0.85
    o = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8))
    o = ImageEnhance.Color(o).enhance(1.3); o = ImageEnhance.Contrast(o).enhance(1.12)
    small = o.resize((W // 2, H // 2), Image.BOX).filter(ImageFilter.MedianFilter(3))
    small = small.quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    base = np.array(small.resize((W, H), Image.NEAREST))
    # roads from OSM over the photo, semi-opaque, with curbs and dashes
    a = 0.62
    base[ro] = (base[ro] * (1 - a) + np.array([84, 86, 96]) * a).astype(np.uint8)
    base[edge] = (170, 170, 176)
    base[(np.array(dash) > 0) & ro] = (236, 232, 210)
    # building outlines (collision edges)
    base[ol] = (base[ol] * 0.35).astype(np.uint8)
    im2 = Image.fromarray(base).convert('P', palette=Image.ADAPTIVE, colors=128)
    im2.save('osm/map_ortho.png', optimize=True)

# ---------- shops ----------
CAT = {'pharmacy': 'farmacia', 'bank': 'banco', 'cafe': 'cafetería', 'bar': 'bar', 'pub': 'pub', 'restaurant': 'restaurante',
       'fast_food': 'comida rápida', 'ice_cream': 'heladería', 'dentist': 'dentista', 'driving_school': 'autoescuela',
       'clothes': 'tienda de ropa', 'hairdresser': 'peluquería', 'beauty': 'estética', 'shoes': 'zapatería', 'jewelry': 'joyería',
       'optician': 'óptica', 'butcher': 'carnicería', 'bakery': 'panadería', 'travel_agency': 'agencia de viajes', 'greengrocer': 'frutería',
       'perfumery': 'perfumería', 'supermarket': 'supermercado', 'convenience': 'tienda de alimentación', 'variety_store': 'bazar',
       'houseware': 'menaje', 'gift': 'tienda de regalos', 'seafood': 'pescadería', 'florist': 'floristería', 'deli': 'charcutería',
       'pawnbroker': 'compro oro', 'stationery': 'papelería', 'books': 'librería', 'pastry': 'pastelería', 'cosmetics': 'cosmética',
       'tobacco': 'estanco', 'mobile_phone': 'telefonía', 'toys': 'juguetería', 'sports': 'tienda de deportes', 'confectionery': 'confitería',
       'hearing_aids': 'audífonos', 'tailor': 'sastrería', 'art': 'galería de arte', 'bed': 'tienda de descanso', 'household_linen': 'textil hogar'}
ICON = {'farmacia': 'ph', 'banco': 'bk', 'cafetería': 'cf', 'bar': 'br', 'pub': 'br', 'restaurante': 'rs', 'comida rápida': 'rs', 'heladería': 'cf'}
shops = []
def addshop(t, x, y):
    k = t.get('shop') or t.get('amenity'); n = t.get('name')
    if not n or k not in CAT: return
    shops.append({'n': n, 'c': CAT[k], 'i': ICON.get(CAT[k], 'sh'), 'x': round(x), 'y': round(y)})
for nid_, t in ntags.items(): addshop(t, *nodes[nid_])
for wid, t in wtags.items():
    if len(ways[wid]) > 2: cx_, cy_ = centroid_ = (sum(p[0] for p in ways[wid]) / len(ways[wid]), sum(p[1] for p in ways[wid]) / len(ways[wid])); addshop(t, cx_, cy_)
shops = [s for s in shops if 0 < s['x'] < W and 0 < s['y'] < H]
from collections import Counter
dup = Counter(s['n'] for s in shops)
for s in shops: s['u'] = 1 if dup[s['n']] == 1 else 0
# street of each shop = nearest named tile
def street_near(x, y):
    i0, j0 = int(x // TILE), int(y // TILE)
    for rr in range(0, 6):
        for j in range(j0 - rr, j0 + rr + 1):
            for i in range(i0 - rr, i0 + rr + 1):
                if 0 <= i < tw and 0 <= j < th and NG[j, i]: return names[NG[j, i]]
    return ''
for s in shops: s['s'] = street_near(s['x'], s['y'])
d2 = json.load(open('osm/data.json')); d2['shops'] = shops
json.dump(d2, open('osm/data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('shops', len(shops), sum(s['u'] for s in shops), sum(1 for s in shops if s['s']))
