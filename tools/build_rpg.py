"""Render the OSM map in an original top-down RPG style with building facades."""
import sys, json, random, math
sys.argv = ['tools/build_map.py', 'osm/map.osm']
import os; os.makedirs('build', exist_ok=True)
NS = {'__name__': 'bm', 'SKIP_RENDER': True}
exec(open('tools/build_map.py').read(), NS)
np = NS['np']; Image = NS['Image']; ImageDraw = NS['ImageDraw']
C = NS['C']; B = NS['B']; W = NS['W']; H = NS['H']
GROUND, GRASS, WATER, PITCH, PARK, PLAZA, ROAD, PATH, BUILD, RAIL, COURT, HARD, STAND = range(13)
ro = NS['ro']; edge = NS['edge']; dash = np.array(NS['dash']) > 0; treepos = NS['treepos']; shops = NS['shops']
for _k in ('img', 'spk', 'yy', 'xx', 'im', 'di', 'cls', 'bid'):
    NS.pop(_k, None)
import gc; gc.collect()
yy, xx = np.indices((H, W), dtype=np.int32)
def _mrect0(pts):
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
    back = lambda u, v: (u * ca - v * sa, u * sa + v * ca)
    return [back(u0, v0), back(u1, v0), back(u1, v1), back(u0, v1)]

def mrect(pts):
    q = _mrect0(pts); (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
    L1 = math.hypot(bx - ax, by - ay); L2 = math.hypot(dx - ax, dy - ay); ang = math.atan2(by - ay, bx - ax)
    w, h = (L1, L2) if abs(math.cos(ang)) >= abs(math.sin(ang)) else (L2, L1)
    mx, my = (ax + cx_) / 2, (ay + cy_) / 2
    return [(mx - w / 2, my - h / 2), (mx + w / 2, my - h / 2), (mx + w / 2, my + h / 2), (mx - w / 2, my + h / 2)]
# ---- stadium: stands ring with two gates, grass pitch inside
from scipy import ndimage
STAD_Q = None
for t_, outs_, ins_ in NS['areas']:
    if t_.get('leisure') == 'stadium' and 'Román' in t_.get('name', ''):
        STAD_Q = mrect(outs_[0])
GATES = []
if STAD_Q:
    _m = Image.new('L', (W, H), 0); ImageDraw.Draw(_m).polygon(STAD_Q, fill=1); stad = np.array(_m) > 0
    sdist = ndimage.distance_transform_edt(stad)
    band = stad & (sdist <= 13) & (C != BUILD)
    def ring_point_towards(tx, ty, avoid_north=False):
        best = None; bd = 1e18
        q = STAD_Q + [STAD_Q[0]]
        for i in range(4):
            (x0, y0), (x1, y1) = q[i], q[i + 1]
            for k in range(9, 32):
                u = k / 40; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
                if C[int(min(H - 1, y + 3)), int(x)] == BUILD: continue
                d = (x - tx) ** 2 + (y - ty) ** 2
                if d < bd: bd = d; best = (x, y, i)
        return best
    names_ = NS['names']; NGa = NS['NG']; TL = NS['TILE']
    jc = names_.index('Calle José Cueto') if 'Calle José Cueto' in names_ else -1
    cxs, cys = sum(p[0] for p in STAD_Q) / 4, sum(p[1] for p in STAD_Q) / 4
    # José Cueto gate: ring point nearest to a José Cueto tile that is not behind the north roof
    jj, ii = np.nonzero(NGa == jc)
    cand = [((i + .5) * TL, (j + .5) * TL) for j, i in zip(jj, ii)]
    bestg = None; bd = 1e18
    for (tx, ty) in cand:
        rp = ring_point_towards(tx, ty)
        if rp and rp[2] != 0:
            d = (rp[0] - tx) ** 2 + (rp[1] - ty) ** 2
            if d < bd: bd = d; bestg = rp
    bestg = ring_point_towards(812, 400)   # keep the José Cueto gate on the Comisaría side
    if bestg: GATES.append(('José Cueto', bestg))
    rp = ring_point_towards(1055, 517)
    if rp: GATES.append(('Las Meanas', rp))
    gate_clear = np.zeros((H, W), bool)
    for _, (gx, gy, _i) in GATES:
        vx, vy = cxs - gx, cys - gy; L_ = math.hypot(vx, vy); vx, vy = vx / L_, vy / L_
        for k in range(-2, 18):
            px_, py_ = gx + vx * k, gy + vy * k
            gate_clear[max(0, int(py_ - 8)):int(py_ + 9), max(0, int(px_ - 8)):int(px_ + 9)] = True
    band &= ~gate_clear
    C = np.where(band, STAND, C)
    C = np.where(stad & gate_clear & (sdist <= 13) & (C != BUILD), GROUND, C)
# ---- replace footprints by axis-aligned stepped houses on a global grid
CW_, CH_ = 16, 26
ncx, ncy = W // CW_ + 1, H // CH_ + 1; NC = ncx * ncy
Bo = B.astype(np.int64)
bmo = C == BUILD
CH_ID = int(Bo[230, 1707]) if C[230, 1707] == BUILD else -1
church = bmo & (Bo == CH_ID)
POLI = np.zeros((H, W), bool); POLI_RING = None
for t_, outs_, ins_ in NS['areas']:
    if t_.get('name') == 'Complejo Deportivo Avilés' and 'building' in t_:
        POLI_RING = NS['axrect'](outs_[0]); _m = Image.new('L', (W, H), 0); ImageDraw.Draw(_m).polygon(POLI_RING, fill=1); POLI = (np.array(_m) > 0) & (C != ROAD)
        C = np.where(POLI, BUILD, C); bmo = C == BUILD
TH = np.zeros((H, W), bool); TH_RING = None
for t_, outs_, ins_ in NS['areas']:
    if t_.get('name') == 'Ayuntamiento de Avilés' and 'building' in t_:
        _m = Image.new('L', (W, H), 0); ImageDraw.Draw(_m).polygon(outs_[0], fill=1); old_th = (np.array(_m) > 0) & bmo
        TH_RING = [(2084, 850), (2196, 850), (2196, 893), (2084, 893)]   # straight, axis-aligned version
        TH = np.zeros((H, W), bool); TH[850:894, 2084:2197] = True
        C = np.where(old_th & ~TH, PLAZA, C); C = np.where(TH, BUILD, C)
        bmo = C == BUILD
landmark = church | POLI | TH
bmg = bmo & ~landmark
cell = (yy // CH_) * ncx + (xx // CW_)
ids = Bo[bmg]; cl = cell[bmg]
keys, cnt = np.unique(ids * NC + cl, return_counts=True)
kid, kcl = keys // NC, keys % NC
hard = (C == ROAD) | (C == PLAZA) | (C == WATER) | (C == PATH) | (C == PITCH) | (C == RAIL) | (C == COURT) | (C == HARD) | (C == STAND)
hardc = np.bincount(cell[hard], minlength=NC)
A = CW_ * CH_
owner = np.zeros(NC, np.int64); best = np.zeros(NC)
order_ = np.argsort(cnt)
for k in order_:                       # larger counts overwrite smaller
    c = kcl[k]
    if cnt[k] > best[c]: best[c] = cnt[k]; owner[c] = kid[k]
# tidy blocks: houses line every street frontage inside built-up areas
_rd = (C == ROAD) | (C == PLAZA)
_dist = ndimage.distance_transform_edt(~_rd[::2, ::2]) * 2
_ccx = (np.arange(ncx) * CW_ + CW_ // 2).clip(0, W - 1); _ccy = (np.arange(ncy) * CH_ + CH_ // 2).clip(0, H - 1)
_front = (_dist[(_ccy // 2)[:, None].clip(0, _dist.shape[0] - 1), (_ccx // 2)[None, :].clip(0, _dist.shape[1] - 1)] <= 34).ravel()
_bfrac = np.bincount(cell[bmo], minlength=NC) / A
_bg = ndimage.uniform_filter(_bfrac.reshape(ncy, ncx), size=(3, 5), mode='constant').ravel()
_built = _bg > 0.16
occ = _front & _built & (hardc < 0.06 * A)
_lm = np.bincount(cell[landmark], minlength=NC) > 0
occ &= ~_lm
# colour owner: building that covers most of the cell, else a stable id per cell
owner = np.where(best > 0, owner, (np.arange(NC) % 997) + 1)
# make sure every building of some size keeps at least one house
have = set(owner[occ].tolist())
bestcell = {}
for k in range(len(kid)):
    i = kid[k]
    if i not in have and cnt[k] > 120 and hardc[kcl[k]] < 0.06 * A:
        if i not in bestcell or cnt[k] > bestcell[i][1]: bestcell[i] = (kcl[k], cnt[k])
grid = np.where(occ, owner, 0).reshape(ncy, ncx)
B2 = np.zeros((H, W), np.int64); OWN = np.zeros((H, W), np.int64); hid = 0
for r in range(ncy):
    c = 0
    while c < ncx:
        o = grid[r, c]
        if not o: c += 1; continue
        c1 = c
        while c1 + 1 < ncx and grid[r, c1 + 1] == o: c1 += 1
        # split the run into houses of 2-3 cells
        a = c
        while a <= c1:
            ln = 2 + int((o * 31 + r * 7 + a) % 2)
            b_ = min(c1, a + ln - 1)
            if c1 - b_ == 1 and ln == 2: b_ = c1     # avoid single leftover cell
            hid += 1
            x0, x1 = a * CW_ + 1, min(W - 1, (b_ + 1) * CW_ - 2)
            y0, y1 = r * CH_ + 1, min(H - 1, (r + 1) * CH_ - 2)
            B2[y0:y1 + 1, x0:x1 + 1] = hid; OWN[y0:y1 + 1, x0:x1 + 1] = o
            a = b_ + 1
        c = c1 + 1
B2[church] = 999999; OWN[church] = CH_ID; B2[POLI] = 999998; OWN[POLI] = 777; B2[TH] = 999997; OWN[TH] = 778
newb = B2 > 0
C = np.where(bmo & ~newb, GROUND, C); C = np.where(newb, BUILD, C)
B = B2
# collision from the new layout
CELL = NS['CELL']; cw_, ch_ = W // CELL, H // CELL
Cc = C[:ch_ * CELL, :cw_ * CELL].reshape(ch_, CELL, cw_, CELL)
blocked = ((Cc == BUILD) | (Cc == WATER) | (Cc == STAND)).mean(axis=(1, 3)) > 0.3
for x, y in treepos: blocked[min(ch_ - 1, y // CELL), min(cw_ - 1, x // CELL)] = True
_d = json.load(open('osm/data.json')); _d['col'] = NS['rle'](blocked.astype(int)); json.dump(_d, open('osm/data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('houses', hid)
import pickle, subprocess, gc
_pk=[NS['nodes'][n] for n,t in NS['ntags'].items() if t.get('amenity')=='parking_entrance' and t.get('name')=='Aparcamiento La Exposición']
pickle.dump(dict(C=C.astype(np.uint8),B=B.astype(np.int32),OWN=OWN.astype(np.int32),ro=ro,edge=edge,dash=dash,treepos=treepos,shops=shops,
  STAD_Q=STAD_Q,GATES=GATES,cxs=(cxs if STAD_Q else 0),cys=(cys if STAD_Q else 0),sdist=(sdist.astype(np.float32) if STAD_Q else None),
  TH_RING=TH_RING,CH_ID=CH_ID,POLI=POLI,areas=NS['areas'],pk_entr=_pk,roads=NS['roads'],W=W,H=H),open('build/layout.pkl','wb'),protocol=4)
del Bo, cell, B2, OWN; gc.collect()
subprocess.run([sys.executable,'tools/render_hd.py'],check=True)
_ro=json.load(open('build/render_out.json')); depot=_ro['depot']; used=[0]*_ro['used']

# --- export road graph for traffic
CAR = {'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street'}
rw = []
for wpx, h, t, pts in NS['roads']:
    if h in CAR and len(pts) > 1:
        q = [[round(x, 1), round(y, 1)] for x, y in pts]
        rw.append({'p': q, 'o': 1 if t.get('oneway') in ('yes', '1') or t.get('junction') == 'roundabout' else (-1 if t.get('oneway') == '-1' else 0), 'w': round(wpx / 2, 1)})
json.dump(rw, open('osm/roads.json', 'w'), separators=(',', ':'))
CELLS = NS['CELL']; cw, ch = W // CELLS, H // CELLS
Cc = C[:ch * CELLS, :cw * CELLS].reshape(ch, CELLS, cw, CELLS)
road = ((Cc == ROAD) | (Cc == PARK)).mean(axis=(1, 3)) > 0.4
soft = ((Cc == GRASS) | (Cc == PLAZA) | (Cc == PATH) | (Cc == COURT)).mean(axis=(1, 3)) > 0.6
d2 = json.load(open('osm/data.json')); d2['rd'] = NS['rle'](road.astype(int)); d2['sf'] = NS['rle'](soft.astype(int))
json.dump(d2, open('osm/data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
d2['depot'] = [round(depot[0]), round(depot[1])] if depot else None
json.dump(d2, open('osm/data.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(rw), len(used), depot, GATES)
