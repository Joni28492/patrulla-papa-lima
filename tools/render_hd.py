"""High-detail renderer: draws the RPG map at 2x resolution (4 px per metre) with bold pixel-art outlines.
Reads build/layout.pkl (written by build_rpg.py), writes osm/map_rpg.png and build/render_out.json."""
import pickle, json, math, random, gc, time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
T0 = time.time()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
L = pickle.load(open('build/layout.pkl', 'rb'))
C = L['C']; W = L['W']; H = L['H']
GROUND, GRASS, WATER, PITCH, PARK, PLAZA, ROAD, PATH, BUILD, RAIL, COURT, HARD, STAND = range(13)
SS = 2; H2, W2 = H * SS, W * SS
OUT = (38, 32, 44)          # main outline colour


def up(a): return np.repeat(np.repeat(a, SS, 0), SS, 1)
def erode(m, n=1):
    for _ in range(n):
        e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]; m = e
    return m
def dilate(m, n=1):
    for _ in range(n):
        e = m.copy(); e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]; m = e
    return m
def shift(m, dy, dx, fill=False):
    o = np.full_like(m, fill)
    ys = slice(max(0, dy), H2 + min(0, dy)); yd = slice(max(0, -dy), H2 + min(0, -dy))
    xs = slice(max(0, dx), W2 + min(0, dx)); xd = slice(max(0, -dx), W2 + min(0, -dx))
    o[ys, xs] = m[yd, xd]; return o


C2 = up(C)
Y = np.arange(H2, dtype=np.int32)[:, None]; X = np.arange(W2, dtype=np.int32)[None, :]
hsh = (((X.astype(np.uint32) * np.uint32(73856093)) ^ (Y.astype(np.uint32) * np.uint32(19349663))) >> np.uint32(5)).astype(np.uint16)
img = np.zeros((H2, W2, 3), np.uint8)
def put(m, c): img[m] = c
def tint(m, f):
    v = img[m].astype(np.uint16) * int(f * 256) >> 8; img[m] = np.minimum(255, v).astype(np.uint8)
log('setup')

# ------------------------------------------------------------------ ground
_urb = (C != GROUND); _sm = _urb[::4, ::4]
_far = ndimage.distance_transform_edt(~_sm) > 9
field = up(np.repeat(np.repeat(_far, 4, 0), 4, 1)[:H, :W]) & (C2 == GROUND)
gm = (C2 == GROUND) & ~field
TS = 16; off = ((Y // TS) % 2) * (TS // 2)
tv = (((Y // TS) * 7919 + ((X + off) // TS) * 104729) % 5).astype(np.uint8)
for k, c in enumerate([(220, 216, 202), (224, 220, 207), (215, 211, 197), (222, 218, 205), (218, 213, 199)]): put(gm & (tv == k), c)
gx = (X + off) % TS; gy = Y % TS
put(gm & ((gy == 1) | (gx == 1)), (233, 230, 219))
put(gm & ((gy == 0) | (gx == 0)), (192, 186, 172))
put(gm & (hsh % 97 == 0), (204, 199, 186))
del tv, gx, gy
# meadow / grass with tufts
def grassfill(m, base, dark, light, flowers=False):
    put(m, base)
    o = ((Y // 12) % 2) * 8; tx = (X + o) % 16; ty = Y % 12
    tuft = ((ty == 7) & ((tx == 4) | (tx == 6) | (tx == 8))) | ((ty == 6) & ((tx == 5) | (tx == 7))) | ((ty == 5) & (tx == 6))
    put(m & tuft, dark)
    put(m & (hsh % 61 == 0), light)
    if flowers: put(m & (hsh % 509 == 0), (240, 226, 110))
put(field, (132, 196, 100)); grassfill(field, (132, 196, 100), (104, 166, 82), (160, 218, 126), True)
gr = C2 == GRASS
grassfill(gr, (124, 200, 100), (90, 162, 76), (158, 222, 130))
inner = erode(gr, 6); hedge = gr & ~inner
put(hedge, (62, 144, 72)); put(hedge & (hsh % 5 == 0), (50, 124, 60)); put(hedge & (hsh % 7 == 1), (92, 174, 86))
put(hedge & ~shift(hedge, 2, 0), (112, 192, 100))
put(hedge & ~erode(gr, 1), (30, 72, 42))
log('ground/grass')
# plazas
pm = C2 == PLAZA; TS = 12; off = ((Y // TS) % 2) * 6
tv = (((Y // TS) * 7919 + ((X + off) // TS) * 104729) % 4).astype(np.uint8)
for k, c in enumerate([(238, 220, 168), (242, 225, 174), (233, 214, 160), (240, 222, 171)]): put(pm & (tv == k), c)
put(pm & (((X + off) % TS == 1) | (Y % TS == 1)), (248, 234, 190))
put(pm & (((X + off) % TS == 0) | (Y % TS == 0)), (212, 190, 136))
del tv
pa = C2 == PATH
put(pa, (234, 210, 140)); put(pa & (hsh % 23 == 0), (210, 184, 116)); put(pa & (hsh % 29 == 3), (248, 230, 172))
put(pa & ~erode(pa, 1) & ~shift(pa, 1, 0), (196, 168, 104))
# pitch
pi = C2 == PITCH
put(pi, (98, 182, 92)); put(pi & ((X // 24) % 2 == 0), (110, 194, 102))
put(pi & ~erode(pi, 3), (246, 246, 240))
# sports esplanade / hard courts
_m = Image.new('L', (W2, H2), 0); _d = ImageDraw.Draw(_m)
for t_, outs_, ins_ in L['areas']:
    if t_.get('name') == 'Aparcamiento La Exposición':
        for o_ in outs_:
            if len(o_) > 2: _d.polygon([(x * SS, y * SS) for x, y in o_], fill=1)
expo = np.array(_m) > 0; del _m, _d
co = (C2 == COURT) | ((C2 == HARD) & expo)
put(co, (204, 116, 104)); put(co & (hsh % 29 == 0), (188, 102, 92)); put(co & (hsh % 31 == 0), (216, 130, 118))
hd = (C2 == HARD) & ~expo
put(hd, (84, 130, 150)); put(hd & (hsh % 29 == 0), (74, 118, 138)); put(hd & ~erode(hd, 1), (52, 84, 100))
# water
wa = C2 == WATER
put(wa, (86, 152, 230)); put(wa & ((X + (Y // 8) * 10) % 28 < 6) & (Y % 8 == 0), (178, 216, 250)); put(wa & ((X + (Y // 8) * 10 + 14) % 28 < 3) & (Y % 8 == 4), (126, 186, 244))
put(wa & ~erode(wa, 2), (64, 122, 204)); put(wa & ~erode(wa, 1), OUT)
# stadium stands
if L['STAD_Q']:
    stm = C2 == STAND; sd = up(np.floor(L['sdist'] * SS).astype(np.int16))
    put(stm, (150, 152, 162))
    put(stm & (sd <= 4), (96, 98, 110))
    seat = stm & (sd > 4) & (sd <= 23)
    put(seat & ((sd % 4) == 0), (168, 170, 180)); put(seat & ((sd % 4) == 1), (40, 82, 176)); put(seat & ((sd % 4) == 2), (62, 112, 206)); put(seat & ((sd % 4) == 3), (32, 64, 140))
    put(stm & (sd > 23), (244, 244, 238)); put(stm & (sd > 23) & ((X // 12) % 3 == 0), (214, 60, 60))
    put(stm & ~erode(stm, 1), OUT); del sd
# rail
rl = C2 == RAIL
put(rl, (170, 158, 140)); put(rl & (Y % 8 < 2), (120, 96, 74)); put(rl & (hsh % 13 == 0), (140, 130, 116))
log('plazas/pitch/water')
# parking
pkl = Image.new('L', (W2, H2), 0); _dd = ImageDraw.Draw(pkl)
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
for t_, outs_, ins_ in L['areas']:
    if t_.get('amenity') == 'parking' and t_.get('parking', 'surface') == 'surface':
        for o_ in outs_:
            if len(o_) < 3: continue
            (ax_, ay_), (bx_, by_), (cx2, cy2), (dx_, dy_) = mrect(o_)
            if math.hypot(bx_ - ax_, by_ - ay_) < math.hypot(dx_ - ax_, dy_ - ay_): (ax_, ay_), (bx_, by_), (cx2, cy2), (dx_, dy_) = (bx_, by_), (cx2, cy2), (dx_, dy_), (ax_, ay_)
            L_ = math.hypot(bx_ - ax_, by_ - ay_); ux_, uy_ = (bx_ - ax_) / L_, (by_ - ay_) / L_; k = 0.0
            while k < L_:
                px0, py0 = ax_ + ux_ * k, ay_ + uy_ * k
                _dd.line([(px0 * SS, py0 * SS), ((px0 + (dx_ - ax_) * .45) * SS, (py0 + (dy_ - ay_) * .45) * SS)], fill=1, width=2)
                _dd.line([((px0 + (dx_ - ax_) * .55) * SS, (py0 + (dy_ - ay_) * .55) * SS), ((px0 + (dx_ - ax_)) * SS, (py0 + (dy_ - ay_)) * SS)], fill=1, width=2)
                k += 5.5
pk = C2 == PARK
put(pk, (124, 126, 136)); put(pk & (hsh % 37 == 0), (134, 136, 146)); put(pk & (np.array(pkl) > 0), (236, 236, 232))
put(pk & ~erode(pk, 1), (70, 72, 82)); del pkl, _dd
# roads: asphalt, outline, curb, gutter, centre dashes
ro = up(L['ro'])
put(ro, (112, 114, 124)); put(ro & (hsh % 37 == 0), (124, 126, 136)); put(ro & (hsh % 41 == 0), (100, 102, 112)); put(ro & (hsh % 151 == 0), (134, 136, 146))
e1 = erode(ro, 1); e3 = erode(e1, 2); e4 = erode(e3, 1)
put(ro & ~e1, (58, 58, 68)); put(e1 & ~e3, (224, 222, 214)); put(e3 & ~e4, (88, 90, 100))
dl = Image.new('L', (W2, H2), 0); _dd = ImageDraw.Draw(dl)
for wpx, h, t, pts in L['roads']:
    if h in ('trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified') and wpx >= 20:
        acc = 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            Lg = math.hypot(x1 - x0, y1 - y0); s = 0
            while s < Lg:
                ph = (acc + s) % 14
                if ph < 7:
                    e = min(Lg, s + 7 - ph)
                    _dd.line([((x0 + (x1 - x0) * s / Lg) * SS, (y0 + (y1 - y0) * s / Lg) * SS), ((x0 + (x1 - x0) * e / Lg) * SS, (y0 + (y1 - y0) * e / Lg) * SS)], fill=255, width=2)
                    s = e
                else: s = min(Lg, s + 14 - ph)
            acc += Lg
put((np.array(dl) > 0) & e4, (246, 242, 220)); del dl, _dd, e1, e3, e4
# sidewalk side of the curb gets a soft shadow line
side = dilate(ro, 1) & ~ro & ((C2 == GROUND) | (C2 == PLAZA))
put(side, (178, 172, 158)); del side
log('roads')

# ------------------------------------------------------------------ buildings
B = up(L['B']); O = up(L['OWN']); bm = C2 == BUILD
dd = np.zeros((H2, W2), np.int16); du = np.zeros((H2, W2), np.int16)
sb = np.zeros((H2, W2), bool); sb[:-1] = (B[:-1] == B[1:]) & bm[1:]
for y in range(H2 - 1, -1, -1):
    nxt = dd[y + 1] if y + 1 < H2 else np.zeros(W2, np.int16)
    dd[y] = np.where(bm[y], np.where(sb[y], nxt + 1, 1), 0)
sb[:] = False; sb[1:] = (B[1:] == B[:-1]) & bm[:-1]
for y in range(H2):
    prv = du[y - 1] if y > 0 else np.zeros(W2, np.int16)
    du[y] = np.where(bm[y], np.where(sb[y], prv + 1, 1), 0)
del sb
tall = dd + du - 1
WALLH = 28
wallh = np.minimum(WALLH, np.maximum(10, tall // 2)).astype(np.int16); del tall
wall = bm & (dd <= wallh); roof = bm & ~wall
log('building distances')
ROOFS = np.array([(206, 82, 66), (82, 120, 196), (64, 150, 142), (220, 136, 66), (170, 106, 80), (128, 132, 148), (88, 150, 88), (188, 66, 92)], np.uint8)
WALLS = np.array([(244, 236, 214), (236, 228, 220), (250, 242, 230), (226, 220, 206), (240, 224, 200), (232, 214, 196)], np.uint8)
oL = np.arange(int(O.max()) + 1, dtype=np.int64)
rlut = (oL * 2654435761 % 8).astype(np.uint8); wlut = (oL * 40503 % 6).astype(np.uint8); flut = (oL * 97 % 5) == 0; shut = (oL * 131 % 3) == 0
bL = np.arange(int(B.max()) + 1, dtype=np.int64); blut = (232 + (bL * 2246822519 % 7) * 8).astype(np.uint16)   # 232..280 /256 brightness
# roofs
ys, xs = np.nonzero(roof); o_ = O[ys, xs]; b_ = B[ys, xs]; du_ = du[ys, xs].astype(np.int32); dd_ = dd[ys, xs].astype(np.int32); wh_ = wallh[ys, xs].astype(np.int32)
col = ROOFS[rlut[o_]].astype(np.int32) * blut[b_][:, None] >> 8
flat = flut[o_]
col[flat] = (170, 172, 180)
f = np.full(len(ys), 256, np.int32)
crs = du_ % 6; course = du_ // 6
f = np.where(crs == 0, 200, f); f = np.where(crs == 1, 276, f)
joint = ((xs + (course % 2) * 5) % 10 == 0) & (crs >= 2); f = np.where(joint, 226, f)
f = np.where(du_ <= 2, 300, f); f = np.where(du_ == 3, 190, f)        # ridge highlight + line
f = np.where((dd_ - wh_) <= 2, 150, f)                                # eave shadow
# flat roofs: grid, parapet, skylights / AC boxes
ff = np.full(len(ys), 256, np.int32)
ff = np.where((xs % 20 == 0) | (du_ % 20 == 0), 228, ff); ff = np.where(du_ <= 2, 286, ff); ff = np.where((dd_ - wh_) <= 2, 170, ff)
f = np.where(flat, ff, f)
col = np.clip(col * f[:, None] >> 8, 0, 255).astype(np.uint8)
img[ys, xs] = col
del ys, xs, o_, b_, du_, dd_, wh_, col, f, ff, flat, crs, course, joint
# facades
ys, xs = np.nonzero(wall); o_ = O[ys, xs]; wy = dd[ys, xs].astype(np.int32); wh = wallh[ys, xs].astype(np.int32)
wc = WALLS[wlut[o_]].astype(np.int32)
col = wc.copy()
def setc(m, c): col[m] = c
def mul(m, k): col[m] = (wc[m] * k).astype(np.int32)
cx16 = xs % 16
# ashlar / brick hint
mul((wy % 6 == 0) & (wy > 4), .93)
# plinth + cornice
mul(wy <= 3, .78); setc(wy == 4, (186, 178, 164)); setc(wy == wh, (214, 204, 184)); mul(wy == wh - 1, .84)
def windows(lo, hi, m):
    inw = m & (wy >= lo) & (wy <= hi) & (cx16 >= 4) & (cx16 <= 11)
    setc(inw, (244, 244, 240))                                             # frame
    gl = inw & (wy > lo) & (wy < hi) & (cx16 >= 5) & (cx16 <= 10)
    setc(gl & (wy > (lo + hi) // 2), (78, 104, 150)); setc(gl & (wy <= (lo + hi) // 2), (128, 178, 226))
    setc(gl & (cx16 == 7), (244, 244, 240))                               # mullion
    setc(gl & (wy == (lo + hi) // 2), (244, 244, 240))                     # transom
    setc(gl & ((cx16 + wy) % 7 == 0), (226, 244, 255))                    # reflection
    setc(inw & ((cx16 == 4) | (cx16 == 11) | (wy == lo) | (wy == hi)) & ~gl, (70, 66, 74))   # outline
    sill = m & (wy == lo - 1) & (cx16 >= 3) & (cx16 <= 12); setc(sill, (206, 200, 186)); mul(m & (wy == lo - 2) & (cx16 >= 3) & (cx16 <= 12), .8)
    sh = shut[o_] & m & (wy > lo) & (wy < hi) & ((cx16 == 2) | (cx16 == 3) | (cx16 == 12) | (cx16 == 13))
    setc(sh, (74, 126, 86)); setc(sh & (wy % 2 == 0), (58, 104, 70))
tallw = wh >= 22
for hh in range(22, 29):
    windows(14, hh - 4, tallw & (wh == hh))   # upper floor
windows(6, 11, tallw)           # ground floor
windows(6, 12, ~tallw & (wh >= 14))
# vertical shading at the building sides
lft = np.zeros(len(ys), bool); rgt = np.zeros(len(ys), bool)
lft = (xs == 0) | (B[ys, np.maximum(0, xs - 1)] != B[ys, xs]); rgt = (xs == W2 - 1) | (B[ys, np.minimum(W2 - 1, xs + 1)] != B[ys, xs])
lft2 = lft | (B[ys, np.maximum(0, xs - 2)] != B[ys, xs]); rgt2 = rgt | (B[ys, np.minimum(W2 - 1, xs + 2)] != B[ys, xs])
col[lft2] = np.minimum(255, col[lft2] * 1.06).astype(np.int32); col[rgt2] = (col[rgt2] * .8).astype(np.int32)
img[ys, xs] = np.clip(col, 0, 255).astype(np.uint8)
del ys, xs, o_, wy, wh, wc, col, cx16, lft, rgt, lft2, rgt2, tallw
log('roofs/facades')
# bold outline + roof/wall separation
pb = np.pad(B, 1)
ol = bm & ((pb[:-2, 1:-1] != B) | (pb[2:, 1:-1] != B) | (pb[1:-1, :-2] != B) | (pb[1:-1, 2:] != B)); del pb
put(ol, OUT)
put(wall & (dd == wallh) & ~ol, (96, 80, 76))
# drop shadow to the south-east
sh = np.zeros((H2, W2), bool)
for d in range(1, 7): sh[d:, d // 2 + 1:] |= bm[:-d, :-(d // 2 + 1)]
sh &= ~bm & ~wa
tint(sh, .74); del sh
log('outline/shadow')

# polideportivo: metal roof + glass facade
POLI2 = up(L['POLI'])
if POLI2.any():
    pr = POLI2 & roof; pw = POLI2 & wall
    put(pr, (188, 192, 202)); put(pr & ((X + Y // 3) % 10 < 2), (160, 164, 176)); put(pr & (du <= 4), (222, 226, 234))
    put(pw, (96, 140, 182)); put(pw & ((X % 14) < 2), (58, 66, 84)); put(pw & ((X % 14) == 5) & (dd > 6), (176, 214, 242)); put(pw & ((X % 14) == 6) & (dd > 6), (150, 196, 232))
    put(pw & (dd <= 2), (70, 74, 86)); put(pw & (dd >= wallh - 1), (210, 214, 222)); put(POLI2 & ol, OUT)
    del pr, pw
del POLI2
TH_RING = L['TH_RING']
if TH_RING:
    _rm = Image.new('L', (W2, H2), 0); ImageDraw.Draw(_rm).polygon([(x * SS, y * SS) for x, y in TH_RING], fill=1); rmask = np.array(_rm) > 0; del _rm
    put(rmask, (196, 84, 62)); put(rmask & (Y % 8 == 0), (166, 62, 48)); put(rmask & (Y % 8 == 1), (222, 112, 86)); put(rmask & (Y % 8 > 1) & ((X + (Y // 8 % 2) * 5) % 10 == 0), (176, 70, 54))
    put(rmask & ~erode(rmask, 2), OUT); del rmask
im = Image.fromarray(img); del img; gc.collect()
di = ImageDraw.Draw(im)


class SD:
    """ImageDraw that takes 1x map coordinates and draws at SS scale."""
    def __init__(s, d): s.d = d
    def _p(s, xy):
        if isinstance(xy[0], (tuple, list)): return [(x * SS, y * SS) for x, y in xy]
        return [v * SS for v in xy]
    def _r(s, b): x0, y0, x1, y1 = b; return [x0 * SS, y0 * SS, x1 * SS + SS - 1, y1 * SS + SS - 1]
    def line(s, xy, fill=None, width=1, **k): s.d.line(s._p(xy), fill=fill, width=width * SS)
    def rectangle(s, b, fill=None, outline=None): s.d.rectangle(s._r(b), fill=fill, outline=outline, width=SS)
    def point(s, p, fill=None): x, y = p; s.d.rectangle([x * SS, y * SS, x * SS + SS - 1, y * SS + SS - 1], fill=fill)
    def polygon(s, xy, fill=None, outline=None): s.d.polygon(s._p(xy), fill=fill, outline=outline, width=SS if outline else 1)
    def ellipse(s, b, fill=None, outline=None): s.d.ellipse(s._r(b), fill=fill, outline=outline, width=SS)
    def pieslice(s, b, a0, a1, fill=None): s.d.pieslice(s._r(b), a0, a1, fill=fill)
sd = SD(di)

# --- shop doors + awnings (2x native)
SHC = {'ph': (60, 170, 90), 'bk': (60, 100, 200), 'cf': (150, 96, 60), 'br': (226, 160, 40), 'rs': (210, 70, 60), 'sh': (150, 90, 190)}
by_, bx_ = np.nonzero(wall & (dd == 1))
from scipy.spatial import cKDTree as KD
tree = KD(np.c_[bx_, by_]); used = []
for s in L['shops']:
    dist, k = tree.query((s['x'] * SS, s['y'] * SS))
    if dist > 90: continue
    bx, by = int(bx_[k]), int(by_[k])
    if any(abs(bx - ux) < 22 and abs(by - uy) < 12 for ux, uy in used): continue
    if wallh[by, bx] < 24: continue
    if not all(wall[by, x] and dd[by, x] == 1 for x in range(bx - 10, bx + 11) if 0 <= x < W2): continue
    used.append((bx, by)); c = SHC.get(s['i'], (150, 90, 190)); dk = tuple(int(v * .6) for v in c)
    # shop windows either side
    for sx in (-10, 6):
        di.rectangle([bx + sx, by - 11, bx + sx + 4, by - 3], fill=OUT); di.rectangle([bx + sx + 1, by - 10, bx + sx + 3, by - 4], fill=(150, 200, 236)); di.point((bx + sx + 1, by - 10), fill=(236, 248, 255))
    # door
    di.rectangle([bx - 4, by - 13, bx + 4, by], fill=OUT); di.rectangle([bx - 3, by - 12, bx + 3, by], fill=(120, 80, 56)); di.rectangle([bx - 2, by - 11, bx + 2, by - 7], fill=(150, 200, 236)); di.point((bx + 2, by - 5), fill=(250, 210, 90))
    # striped scalloped awning
    ay = by - 18
    di.rectangle([bx - 12, ay - 1, bx + 12, ay + 3], fill=OUT)
    for i, x in enumerate(range(bx - 11, bx + 12)):
        cc = c if (i // 3) % 2 == 0 else (250, 248, 240)
        di.line([(x, ay), (x, ay + 2)], fill=cc)
        if i % 3 == 1: di.point((x, ay + 3), fill=cc); di.point((x, ay + 4), fill=OUT)
    di.line([(bx - 11, ay), (bx + 11, ay)], fill=tuple(min(255, int(v * 1.25)) for v in c))
    di.line([(bx - 12, ay + 5), (bx + 12, ay + 5)], fill=dk)
del bx_, by_, tree
log('shops', len(used))

# --- painted court lines on hard pitches (1x geometry, 2px lines)
LINE = (246, 244, 236)
def court_lines(ring, sport):
    a, b, c_, d_ = mrect(ring)
    if math.hypot(b[0] - a[0], b[1] - a[1]) < math.hypot(d_[0] - a[0], d_[1] - a[1]): a, b, c_, d_ = b, c_, d_, a
    Lpx = math.hypot(b[0] - a[0], b[1] - a[1]); Wpx = math.hypot(d_[0] - a[0], d_[1] - a[1])
    def M(sv, tv): return ((a[0] + (b[0] - a[0]) * sv + (d_[0] - a[0]) * tv) * SS, (a[1] + (b[1] - a[1]) * sv + (d_[1] - a[1]) * tv) * SS)
    ins = 0.03
    def poly(pts, closed=True): di.line([M(*q) for q in (pts + [pts[0]] if closed else pts)], fill=LINE, width=2)
    def circ(cs, ct, rm, a0=0, a1=360, n=28):
        rs, rt = rm * 2 / Lpx, rm * 2 / Wpx
        di.line([M(cs + rs * math.cos(math.radians(a0 + (a1 - a0) * k / n)), ct + rt * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)], fill=LINE, width=2)
    poly([(ins, ins), (1 - ins, ins), (1 - ins, 1 - ins), (ins, 1 - ins)]); poly([(.5, ins), (.5, 1 - ins)], False)
    Lm, Wm = Lpx / 2, Wpx / 2
    if sport == 'football':
        circ(.5, .5, 3)
        for side in (0, 1):
            s0 = ins if side == 0 else 1 - ins; dep = 6 / Lm * (1 if side == 0 else -1)
            poly([(s0, .5 - 7.5 / Wm), (s0 + dep, .5 - 7.5 / Wm), (s0 + dep, .5 + 7.5 / Wm), (s0, .5 + 7.5 / Wm)], False)
            g0 = s0 - (1.2 / Lm) * (1 if side == 0 else -1)
            poly([(s0, .5 - 1.5 / Wm), (g0, .5 - 1.5 / Wm), (g0, .5 + 1.5 / Wm), (s0, .5 + 1.5 / Wm)], False)
    else:
        circ(.5, .5, 1.8)
        for side in (0, 1):
            s0 = ins if side == 0 else 1 - ins; sg = 1 if side == 0 else -1; ft = s0 + sg * 5.8 / Lm
            poly([(s0, .5 - 2.45 / Wm), (ft, .5 - 2.45 / Wm), (ft, .5 + 2.45 / Wm), (s0, .5 + 2.45 / Wm)], False)
            circ(ft, .5, 1.8, -90 if side == 0 else 90, 90 if side == 0 else 270, 14)
            hs = s0 + sg * 1.6 / Lm
            circ(hs, .5, 6.75, -70 if side == 0 else 110, 70 if side == 0 else 250, 22)
            hx, hy = M(hs, .5); di.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=(236, 120, 40), outline=OUT)
            bx0, by0 = M(s0 + sg * 1.2 / Lm, .5 - .9 / Wm); bx1, by1 = M(s0 + sg * 1.2 / Lm, .5 + .9 / Wm); di.line([(bx0, by0), (bx1, by1)], fill=(250, 250, 250), width=3)
for t_, outs_, ins_ in L['areas']:
    if t_.get('leisure') == 'pitch' and t_.get('surface') in ('concrete', 'asphalt', 'paving_stones', 'tartan', 'acrylic'):
        for o_ in outs_:
            if len(o_) >= 4:
                q_ = mrect(o_); Lp = max(math.hypot(q_[1][0] - q_[0][0], q_[1][1] - q_[0][1]), math.hypot(q_[2][0] - q_[1][0], q_[2][1] - q_[1][1]))
                court_lines(o_, 'football' if (t_.get('sport') in ('soccer', 'futsal') or Lp > 70) else 'basketball')
STAD_Q = L['STAD_Q']; GATES = L['GATES']; cxs, cys = L['cxs'], L['cys']
if STAD_Q:
    a, b, c_, d_ = STAD_Q
    if math.hypot(b[0] - a[0], b[1] - a[1]) < math.hypot(d_[0] - a[0], d_[1] - a[1]): a, b, c_, d_ = b, c_, d_, a
    Lpx = math.hypot(b[0] - a[0], b[1] - a[1]); Wpx = math.hypot(d_[0] - a[0], d_[1] - a[1])
    def M(sv, tv): return ((a[0] + (b[0] - a[0]) * sv + (d_[0] - a[0]) * tv) * SS, (a[1] + (b[1] - a[1]) * sv + (d_[1] - a[1]) * tv) * SS)
    ms, mt = 17 / Lpx, 17 / Wpx; s0, s1, t0, t1 = ms, 1 - ms, mt, 1 - mt
    Lm, Wm = (s1 - s0) * Lpx / 2, (t1 - t0) * Wpx / 2
    def T(m): return t0 + m / Wm * (t1 - t0)
    def pl(pts, closed=False): di.line([M(*q) for q in (pts + [pts[0]] if closed else pts)], fill=LINE, width=2)
    pl([(s0, t0), (s1, t0), (s1, t1), (s0, t1)], True); pl([(.5, t0), (.5, t1)])
    cm = Wm / 2; rr = 9.15
    di.line([M(.5 + rr * math.cos(2 * math.pi * k / 36) / Lm * (s1 - s0), T(cm) + rr * math.sin(2 * math.pi * k / 36) / Wm * (t1 - t0)) for k in range(37)], fill=LINE, width=2)
    for side in (0, 1):
        sg = 1 if side == 0 else -1; e = s0 if side == 0 else s1
        pa_ = min(16.5, Lm * .2); pw = min(40.3, Wm * .7) / 2; ga = min(5.5, Lm * .07); gw = min(18.3, Wm * .35) / 2
        pl([(e, T(cm - pw)), (e + sg * pa_ / Lm * (s1 - s0), T(cm - pw)), (e + sg * pa_ / Lm * (s1 - s0), T(cm + pw)), (e, T(cm + pw))])
        pl([(e, T(cm - gw)), (e + sg * ga / Lm * (s1 - s0), T(cm - gw)), (e + sg * ga / Lm * (s1 - s0), T(cm + gw)), (e, T(cm + gw))])
        di.line([M(e, T(cm - 3.66)), M(e - sg * 2 / Lm * (s1 - s0), T(cm - 3.66)), M(e - sg * 2 / Lm * (s1 - s0), T(cm + 3.66)), M(e, T(cm + 3.66))], fill=(250, 250, 250), width=3)
        px_, py_ = M(e + sg * 11 / Lm * (s1 - s0), T(cm)); di.ellipse([px_ - 2, py_ - 2, px_ + 2, py_ + 2], fill=LINE)
    for name_, (gx, gy, _i) in GATES:
        vx, vy = cxs - gx, cys - gy; L_ = math.hypot(vx, vy); vx, vy = vx / L_, vy / L_; nx_, ny_ = -vy, vx
        for sgn in (-1, 1):
            px_, py_ = gx + nx_ * 9 * sgn, gy + ny_ * 9 * sgn
            sd.rectangle([px_ - 2, py_ - 2, px_ + 2, py_ + 2], fill=(60, 62, 72), outline=OUT)
            sd.line([(px_, py_), (px_ + vx * 7 - nx_ * 2 * sgn, py_ + vy * 7 - ny_ * 2 * sgn)], fill=(40, 120, 70), width=2)
# --- underground car park ramp / vehicle pound access
depot = None
for q_ in L['pk_entr']:
    if depot is None or math.hypot(q_[0] - 942, q_[1] - 410) < math.hypot(depot[0] - 942, depot[1] - 410): depot = q_
if depot:
    x0, y0 = int(depot[0]), int(depot[1])
    sd.rectangle([x0 - 12, y0 - 8, x0 + 12, y0 + 6], fill=(46, 46, 54), outline=OUT); sd.rectangle([x0 - 10, y0 - 6, x0 + 10, y0 + 6], fill=(24, 24, 30))
    for i in range(-12, 13, 2): sd.point((x0 + i, y0 - 10), fill=(240, 200, 40) if (i // 2) % 2 == 0 else (30, 30, 34))
    for k in range(3): sd.line([(x0 - 8, y0 - 3 + k * 3), (x0 + 8, y0 - 3 + k * 3)], fill=(60, 60, 70))
    sd.rectangle([x0 + 14, y0 - 16, x0 + 22, y0 - 8], fill=(40, 84, 180), outline=OUT)
    di.text(((x0 + 15.5) * SS, (y0 - 15.5) * SS), 'P', fill=(250, 250, 250))
    sd.rectangle([x0 + 17, y0 - 8, x0 + 18, y0 + 2], fill=(150, 154, 164))
    sd.rectangle([x0 - 24, y0 + 8, x0 + 24, y0 + 30], outline=(240, 200, 40))
    for i in range(-24, 25, 6): sd.line([(x0 + i, y0 + 30), (min(x0 + 24, x0 + i + 6), y0 + 24)], fill=(240, 200, 40))
log('lines/depot')

# ------------------------------------------------------------------ Ayuntamiento facade (1x geometry drawn at 2x + outlines)
if TH_RING:
    X0, X1, Y1 = 2084, 2196, 893; Y0 = Y1 - 22
    S1 = (218, 184, 116); S2 = (196, 160, 96); S3 = (160, 126, 74); S4 = (236, 206, 146); DOOR = (66, 50, 40); GL_ = (84, 74, 70); IRON = (34, 34, 40)
    sd.rectangle([X0, Y0, X1, Y1], fill=S1)
    for y in range(Y0 + 3, Y1, 4): di.line([(X0 * 2, y * 2 + 1), (X1 * 2 + 1, y * 2 + 1)], fill=S2)
    for y in range(Y0 + 3, Y1, 4):
        for x in range(X0 + (0 if (y // 4) % 2 else 3), X1, 6): di.line([(x * 2, y * 2 + 2), (x * 2, y * 2 + 8)], fill=S2)
    sd.rectangle([X0, Y0 - 2, X1, Y0], fill=(176, 70, 52)); sd.line([(X0, Y0 + 1), (X1, Y0 + 1)], fill=S3)
    sd.line([(X0, Y0 + 11), (X1, Y0 + 11)], fill=S4); sd.line([(X0, Y0 + 12), (X1, Y0 + 12)], fill=S3)
    TCX = (X0 + X1) // 2
    for ax in range(X0 + 2, X1 - 9, 12):
        cxa = ax + 5
        if abs(cxa - TCX) < 12: continue
        di.rectangle([(ax + 1) * 2, (Y0 + 16) * 2, (ax + 9) * 2 + 1, Y1 * 2], fill=DOOR)
        di.pieslice([(ax + 1) * 2, (Y0 + 12) * 2, (ax + 9) * 2 + 1, (Y0 + 20) * 2], 180, 360, fill=DOOR)
        di.arc([(ax + 1) * 2 - 1, (Y0 + 12) * 2 - 1, (ax + 9) * 2 + 2, (Y0 + 20) * 2 + 1], 180, 360, fill=S4, width=2)
        di.ellipse([cxa * 2 - 1, (Y0 + 17) * 2 - 1, cxa * 2 + 2, (Y0 + 17) * 2 + 2], fill=(255, 226, 130))
        sd.rectangle([ax - 1, Y0 + 14, ax, Y1 - 1], fill=S2)
        di.rectangle([(cxa - 2) * 2, (Y0 + 4) * 2, (cxa + 2) * 2 + 1, (Y0 + 9) * 2 + 1], fill=GL_, outline=OUT)
        di.line([(cxa * 2, (Y0 + 4) * 2 + 1), (cxa * 2, (Y0 + 9) * 2)], fill=S4); di.point(((cxa - 1) * 2, (Y0 + 5) * 2), fill=(170, 190, 210))
        sd.rectangle([cxa - 3, Y0 + 3, cxa + 3, Y0 + 3], fill=S4)
        sd.line([(cxa - 4, Y0 + 9), (cxa + 4, Y0 + 9)], fill=IRON); sd.line([(cxa - 4, Y0 + 10), (cxa + 4, Y0 + 10)], fill=S3)
        for bx in range(cxa * 2 - 8, cxa * 2 + 9, 2): di.line([(bx, (Y0 + 8) * 2 - 2), (bx, (Y0 + 9) * 2)], fill=IRON)
    TX0, TX1, TT = TCX - 10, TCX + 10, Y0 - 24
    sd.rectangle([TX0, TT, TX1, Y1], fill=S1); sd.line([(TX0, TT), (TX0, Y1)], fill=S4); sd.line([(TX1, TT), (TX1, Y1)], fill=S3)
    for y in range(TT + 3, Y1, 4): di.line([((TX0 + 1) * 2, y * 2 + 1), ((TX1 - 1) * 2, y * 2 + 1)], fill=S2)
    di.rectangle([(TCX - 5) * 2, (Y0 + 14) * 2, (TCX + 5) * 2 + 1, Y1 * 2], fill=DOOR); di.pieslice([(TCX - 5) * 2, (Y0 + 9) * 2, (TCX + 5) * 2 + 1, (Y0 + 19) * 2], 180, 360, fill=DOOR)
    di.line([(TCX * 2, (Y0 + 14) * 2), (TCX * 2, Y1 * 2)], fill=(110, 80, 60))
    di.rectangle([(TCX - 4) * 2, (Y0 + 3) * 2, (TCX + 4) * 2 + 1, (Y0 + 9) * 2 + 1], fill=GL_, outline=OUT)
    sd.line([(TCX - 7, Y0 + 9), (TCX + 7, Y0 + 9)], fill=IRON); sd.line([(TCX - 7, Y0 + 10), (TCX + 7, Y0 + 10)], fill=S3)
    for k, col in enumerate([(40, 70, 200), (214, 40, 40), (40, 110, 210)]):
        fx_ = TCX - 6 + k * 5; di.line([(fx_ * 2, (Y0 + 8) * 2), ((fx_ + 2) * 2, (Y0 + 2) * 2)], fill=(110, 110, 116), width=1)
        di.rectangle([(fx_ + 2) * 2, (Y0 + 2) * 2, (fx_ + 5) * 2, (Y0 + 5) * 2], fill=col, outline=OUT)
        if k == 1: di.rectangle([(fx_ + 2) * 2 + 1, (Y0 + 3) * 2, (fx_ + 5) * 2 - 1, (Y0 + 4) * 2], fill=(250, 210, 40))
        if k == 2: di.point(((fx_ + 4) * 2, (Y0 + 3) * 2), fill=(250, 210, 40))
    di.rectangle([(TCX - 3) * 2, (TT + 8) * 2, (TCX + 3) * 2 + 1, (TT + 13) * 2 + 1], fill=GL_, outline=OUT)
    di.ellipse([(TCX - 5) * 2, (TT + 14) * 2, (TCX + 5) * 2 + 1, (TT + 24) * 2 + 1], fill=(246, 244, 236), outline=OUT, width=2)
    for k in range(12):
        a = k * math.pi / 6; di.point((TCX * 2 + math.cos(a) * 8, (TT + 19) * 2 + math.sin(a) * 8), fill=S3)
    di.line([(TCX * 2, (TT + 19) * 2), (TCX * 2, (TT + 19) * 2 - 7)], fill=IRON, width=2); di.line([(TCX * 2, (TT + 19) * 2), (TCX * 2 + 5, (TT + 19) * 2 + 2)], fill=IRON, width=2)
    di.polygon([((TX0 - 2) * 2, TT * 2), ((TX1 + 2) * 2, TT * 2), (TCX * 2, (TT - 7) * 2)], fill=(196, 84, 62), outline=OUT)
    by_ = TT - 7
    di.rectangle([(TCX - 5) * 2, (by_ - 11) * 2, (TCX + 5) * 2, by_ * 2], outline=IRON, width=2)
    di.line([((TCX - 5) * 2, (by_ - 11) * 2), ((TCX + 5) * 2, by_ * 2)], fill=IRON, width=2); di.line([((TCX + 5) * 2, (by_ - 11) * 2), ((TCX - 5) * 2, by_ * 2)], fill=IRON, width=2)
    di.polygon([((TCX - 6) * 2, (by_ - 11) * 2), ((TCX + 6) * 2, (by_ - 11) * 2), (TCX * 2, (by_ - 16) * 2)], fill=(56, 56, 64), outline=OUT)
    di.ellipse([(TCX - 2) * 2, (by_ - 8) * 2, (TCX + 2) * 2, (by_ - 4) * 2], fill=(200, 160, 70), outline=OUT); di.line([(TCX * 2, (by_ - 19) * 2), (TCX * 2, (by_ - 16) * 2)], fill=IRON, width=2)
    # outlines of the facade block and tower
    for xa, xb in ((X0 * 2 - 1, TX0 * 2), (TX1 * 2 + 1, X1 * 2 + 2)): di.rectangle([xa, (Y0 - 2) * 2 - 1, xb, Y1 * 2 + 2], outline=OUT, width=2)
    di.rectangle([TX0 * 2 - 1, TT * 2, TX1 * 2 + 2, Y1 * 2 + 2], outline=OUT, width=2)
    for k, x in enumerate(range(X0 + 6, X1 - 4, 16)):
        if abs(x - TCX) < 14: continue
        y = Y1 + 7
        if k % 2 == 0:
            sd.rectangle([x - 4, y - 1, x + 4, y + 1], fill=(130, 84, 50), outline=OUT); sd.line([(x - 4, y - 2), (x + 4, y - 2)], fill=(104, 66, 40))
        else:
            sd.rectangle([x - 3, y - 1, x + 3, y + 2], fill=(150, 120, 90), outline=OUT); sd.ellipse([x - 3, y - 5, x + 3, y], fill=(60, 140, 70), outline=OUT)
            sd.point((x - 1, y - 3), fill=(220, 60, 80)); sd.point((x + 1, y - 4), fill=(240, 120, 140))
log('town hall')

# ------------------------------------------------------------------ Iglesia de Santo Tomás de Canterbury (native 2x, outlined + shaded)
CH_ID = L['CH_ID']
if CH_ID > 0:
    ST = (206, 204, 198); STL = (230, 228, 222); STD = (170, 168, 164); STDD = (128, 126, 126)
    SLL = (118, 128, 152); SLD = (84, 92, 116); SLN = (62, 68, 90); SLH = (164, 174, 198)
    GLB = (52, 66, 152); GLR = (178, 44, 62); GLP = (112, 62, 152); GLG = (236, 196, 92)
    def R(b, fill, ol=True): di.rectangle(b, fill=fill, outline=OUT if ol else None)
    def ashlar(x0, y0, x1, y1, base=ST, lit=True):
        di.rectangle([x0, y0, x1, y1], fill=base)
        for y in range(y0 + 5, y1, 6):
            di.line([(x0, y), (x1, y)], fill=STD)
            k = (y // 6) % 2
            for x in range(x0 + 3 + k * 5, x1, 10): di.line([(x, y - 5), (x, y - 1)], fill=STD)
        if lit: di.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], fill=STL); di.line([(x1 - 1, y0 + 1), (x1 - 1, y1 - 1)], fill=STDD)
        di.rectangle([x0, y0, x1, y1], outline=OUT)
    def slate(x0, y0, x1, y1, base, vertical_rows=False):
        di.rectangle([x0, y0, x1, y1], fill=base)
        dk = tuple(int(v * .78) for v in base); lt = tuple(min(255, int(v * 1.12)) for v in base)
        if not vertical_rows:
            for y in range(y0 + 4, y1, 6):
                di.line([(x0, y), (x1, y)], fill=dk); di.line([(x0, y + 1), (x1, y + 1)], fill=lt)
                for x in range(x0 + 2 + ((y // 6) % 2) * 3, x1, 6): di.point((x, y + 3), fill=dk)
        else:
            for x in range(x0 + 4, x1, 6):
                di.line([(x, y0), (x, y1)], fill=dk); di.line([(x + 1, y0), (x + 1, y1)], fill=lt)
                for y in range(y0 + 2 + ((x // 6) % 2) * 3, y1, 6): di.point((x + 3, y), fill=dk)
    def lancet(cx, y0, y1, w, glass=GLB):
        di.rectangle([cx - w, y0 + w, cx + w, y1], fill=OUT); di.pieslice([cx - w, y0, cx + w, y0 + 2 * w], 180, 360, fill=OUT)
        if w >= 2:
            di.rectangle([cx - w + 1, y0 + w, cx + w - 1, y1 - 1], fill=glass); di.pieslice([cx - w + 1, y0 + 1, cx + w - 1, y0 + 2 * w - 1], 180, 360, fill=glass)
            di.point((cx - w + 1, y0 + w + 1), fill=(200, 220, 255))
    # whole footprint as a slate base
    for t_, outs_, ins_ in L['areas']:
        if 'Canterbury' in t_.get('name', ''):
            for o_ in outs_: di.polygon([(x * SS, y * SS) for x, y in o_], fill=SLD, outline=OUT)
    # nave roof (ridge N-S): lit west slope, shaded east slope
    NX0, NX1, NY0, NY1 = 3370, 3457, 342, 525; RX = 3413
    slate(NX0, NY0, RX, NY1, SLL); slate(RX + 1, NY0, NX1, NY1, SLD)
    di.rectangle([RX - 1, NY0, RX + 1, NY1], fill=SLH)
    for y in range(NY0 + 4, NY1, 8): di.point((RX, y), fill=(60, 60, 70)); di.point((RX, y - 1), fill=(90, 90, 100))
    di.rectangle([NX0, NY0, NX1, NY1], outline=OUT)
    # apse (half-dome of slate with ribs)
    ACX, ACY, AR = 3418, 342, 28
    di.pieslice([ACX - AR, ACY - AR, ACX + AR, ACY + AR], 180, 360, fill=SLL, outline=OUT)
    for k, a in enumerate(range(180, 361, 20)):
        if k % 2: di.pieslice([ACX - AR + 1, ACY - AR + 1, ACX + AR - 1, ACY + AR - 1], a - 20, a, fill=SLD)
    for a in range(180, 361, 20): di.line([(ACX, ACY), (ACX + AR * math.cos(math.radians(a)), ACY + AR * math.sin(math.radians(a)))], fill=SLN, width=1)
    di.arc([ACX - AR, ACY - AR, ACX + AR, ACY + AR], 180, 360, fill=OUT, width=2)
    di.rectangle([ACX - AR, ACY - 1, ACX + AR, ACY + 2], fill=SLH, outline=OUT)
    # apse buttresses
    for a in (200, 240, 300, 340):
        bx = ACX + (AR + 2) * math.cos(math.radians(a)); by = ACY + (AR + 2) * math.sin(math.radians(a))
        R([bx - 3, by - 3, bx + 3, by + 3], ST); di.polygon([(bx - 3, by - 3), (bx + 3, by - 3), (bx, by - 9)], fill=STL, outline=OUT)
    # transept roof (ridge E-W)
    TXa, TXb, TYa, TYb, RY = 3354, 3485, 390, 441, 415
    slate(TXa, TYa, TXb, RY, SLL, True); slate(TXa, RY + 1, TXb, TYb, SLD, True)
    di.rectangle([TXa, RY - 1, TXb, RY + 1], fill=SLH); di.rectangle([TXa, TYa, TXb, TYb], outline=OUT)
    # transept south gable ends (visible faces)
    for x0 in (3354, 3458):
        ashlar(x0, 432, x0 + 26, 448); di.polygon([(x0, 433), (x0 + 26, 433), (x0 + 13, 424)], fill=ST, outline=OUT)
        lancet(x0 + 13, 434, 447, 3, GLR); di.ellipse([x0 + 10, 425, x0 + 16, 431], fill=GLP, outline=OUT)
    # nave buttresses with pinnacles
    for yb in list(range(352, 392, 14)) + list(range(452, 494, 14)):
        for xb in (NX0 - 6, NX1 + 1):
            R([xb, yb, xb + 5, yb + 8], ST); di.line([(xb + 1, yb + 1), (xb + 1, yb + 7)], fill=STL)
            di.polygon([(xb, yb), (xb + 5, yb), (xb + 2.5, yb - 7)], fill=STL, outline=OUT)
    # crossing flèche
    FX = RX; di.rectangle([FX - 10, 404, FX + 10, 428], fill=ST, outline=OUT)
    for x in range(FX - 8, FX + 9, 4): lancet(x, 410, 426, 1)
    di.polygon([(FX - 9, 404), (FX + 9, 404), (FX, 358)], fill=STD, outline=OUT); di.polygon([(FX - 9, 404), (FX, 404), (FX, 358)], fill=ST)
    for y in range(398, 360, -8): w = (y - 358) * 9 / 46; di.line([(FX - w, y), (FX + w, y)], fill=STDD)
    di.line([(FX, 346), (FX, 358)], fill=OUT, width=2); di.line([(FX - 4, 350), (FX + 4, 350)], fill=OUT, width=2)
    # ---- west front (facing south, towards the viewer)
    FY0, FY1 = 482, 554
    ashlar(3388, FY0 + 12, 3440, FY1)
    di.polygon([(3388, FY0 + 14), (3440, FY0 + 14), (3414, FY0 - 12)], fill=ST, outline=OUT)
    di.polygon([(3414, FY0 - 12), (3440, FY0 + 14), (3414, FY0 + 14)], fill=STD)
    for k in range(1, 6):                                  # crockets along the gable
        for sgn in (-1, 1):
            x = 3414 + sgn * k * 4.5; y = FY0 - 12 + k * 4.5; di.rectangle([x - 1, y - 2, x, y - 1], fill=STL); di.point((x, y - 3), fill=OUT)
    di.rectangle([3412, FY0 - 26, 3415, FY0 - 12], fill=OUT); di.rectangle([3408, FY0 - 22, 3419, FY0 - 20], fill=OUT)
    for x in (3390, 3437):                                 # flanking pinnacles
        R([x - 2, FY0 - 2, x + 2, FY0 + 16], STL); di.polygon([(x - 2, FY0 - 2), (x + 2, FY0 - 2), (x, FY0 - 10)], fill=STL, outline=OUT)
    # rose window
    RCX, RCY, RR = 3414, 510, 13
    di.ellipse([RCX - RR - 3, RCY - RR - 3, RCX + RR + 3, RCY + RR + 3], fill=STL, outline=OUT)
    di.ellipse([RCX - RR, RCY - RR, RCX + RR, RCY + RR], fill=OUT)
    for k in range(8):
        a0 = k * 45 - 90; c = [GLB, GLR, GLP, GLB, GLR, GLP, GLB, GLR][k]
        di.pieslice([RCX - RR + 1, RCY - RR + 1, RCX + RR - 1, RCY + RR - 1], a0 + 3, a0 + 42, fill=c)
    for k in range(8):
        a = math.radians(k * 45 - 90 + 22.5); di.line([(RCX, RCY), (RCX + RR * math.cos(a), RCY + RR * math.sin(a))], fill=STL, width=1)
    di.ellipse([RCX - 4, RCY - 4, RCX + 4, RCY + 4], fill=GLG, outline=STL)
    di.point((RCX - 7, RCY - 6), fill=(220, 230, 255))
    # gallery of little arches
    di.rectangle([3392, 526, 3436, 533], fill=STD, outline=OUT)
    for x in range(3394, 3436, 6): lancet(x + 2, 527, 532, 2, OUT)
    # pointed portals with archivolts and wooden doors
    def portal(x0, x1, top):
        cx = (x0 + x1) / 2; w = (x1 - x0) / 2
        for k, c in enumerate((STL, STD, ST)):
            di.rectangle([x0 - 3 + k, top + w - 3 + k, x1 + 3 - k, FY1], fill=c); di.pieslice([x0 - 3 + k, top - 3 + k, x1 + 3 - k, top + 2 * w + 3 - k], 180, 360, fill=c)
        di.rectangle([x0, top + w, x1, FY1], fill=(112, 72, 46)); di.pieslice([x0, top, x1, top + 2 * w], 180, 360, fill=(70, 66, 80))
        di.line([(x0, top + w), (x1, top + w)], fill=OUT)
        for x in range(int(x0) + 2, int(x1), 3): di.line([(x, top + w + 1), (x, FY1 - 1)], fill=(92, 58, 38))
        for y in range(int(top + w) + 4, FY1, 5): di.point((x0 + 2, y), fill=(40, 36, 40)); di.point((x1 - 2, y), fill=(40, 36, 40))
        di.line([(cx, top + w + 1), (cx, FY1)], fill=OUT)
        di.arc([x0 - 3, top - 3, x1 + 3, top + 2 * w + 3], 180, 360, fill=OUT); di.rectangle([x0 - 3, top + w - 3, x1 + 3, FY1], outline=OUT)
    portal(3405, 3423, 536); portal(3394, 3402, 542); portal(3426, 3434, 542)
    # towers: ashlar shaft, lancets, clock, belfry with louvres, spire with crockets
    for tx0 in (3362, 3440):
        tx1 = tx0 + 26; cxt = (tx0 + tx1) / 2
        ashlar(tx0, FY0 - 12, tx1, FY1)
        for yb in (FY0 + 20, FY0 + 46):
            di.rectangle([tx0, yb, tx1, yb + 2], fill=STL); di.line([(tx0, yb + 3), (tx1, yb + 3)], fill=STDD); di.rectangle([tx0, yb, tx1, yb + 3], outline=OUT)
        lancet(cxt - 4, FY0 + 25, FY0 + 42, 2); lancet(cxt + 4, FY0 + 25, FY0 + 42, 2)
        lancet(cxt, FY0 + 51, FY1 - 4, 3, GLR)
        di.ellipse([cxt - 7, FY0 + 1, cxt + 7, FY0 + 15], fill=(246, 244, 236), outline=OUT, width=2)
        for k in range(4): a = k * math.pi / 2; di.point((cxt + math.cos(a) * 5, FY0 + 8 + math.sin(a) * 5), fill=STDD)
        di.line([(cxt, FY0 + 8), (cxt, FY0 + 4)], fill=OUT, width=1); di.line([(cxt, FY0 + 8), (cxt + 3, FY0 + 9)], fill=OUT, width=1)
        # belfry
        bx0, bx1 = tx0 + 3, tx1 - 3
        ashlar(bx0, FY0 - 34, bx1, FY0 - 12)
        for ox in (cxt - 5, cxt + 5):
            di.rectangle([ox - 3, FY0 - 30, ox + 3, FY0 - 15], fill=OUT); di.pieslice([ox - 3, FY0 - 33, ox + 3, FY0 - 27], 180, 360, fill=OUT)
            for y in range(FY0 - 28, FY0 - 15, 3): di.line([(ox - 2, y), (ox + 2, y)], fill=(120, 92, 70))
        for x in (tx0 + 1, tx1 - 1):
            R([x - 2, FY0 - 40, x + 2, FY0 - 12], STL); di.polygon([(x - 2, FY0 - 40), (x + 2, FY0 - 40), (x, FY0 - 48)], fill=STL, outline=OUT)
        # spire
        sy0, sy1 = FY0 - 34, FY0 - 100
        di.polygon([(bx0, sy0), (bx1, sy0), (cxt, sy1)], fill=STD, outline=OUT); di.polygon([(bx0 + 1, sy0 - 1), (cxt, sy0 - 1), (cxt, sy1 + 2)], fill=ST)
        for y in range(sy0 - 10, sy1 + 4, -10):
            w = (y - sy1) * (bx1 - bx0) / 2 / (sy0 - sy1); di.line([(cxt - w + 1, y), (cxt + w - 1, y)], fill=STDD)
            di.point((cxt - w - 1, y), fill=STL); di.point((cxt + w + 1, y), fill=STD); di.point((cxt - w - 2, y), fill=OUT); di.point((cxt + w + 2, y), fill=OUT)
        lancet(cxt, sy0 - 20, sy0 - 8, 2)
        di.ellipse([cxt - 3, sy1 - 3, cxt + 3, sy1 + 3], fill=GLG, outline=OUT)
        di.line([(cxt, sy1 - 14), (cxt, sy1 - 3)], fill=OUT, width=2); di.line([(cxt - 4, sy1 - 10), (cxt + 4, sy1 - 10)], fill=OUT, width=2)
    # front steps
    for k in range(5):
        y = FY1 + 1 + k * 4
        di.rectangle([3366 - 2 * k, y, 3462 + 2 * k, y + 3], fill=(226, 226, 228) if k % 2 == 0 else (204, 204, 208))
        di.line([(3366 - 2 * k, y + 3), (3462 + 2 * k, y + 3)], fill=(150, 150, 156)); di.line([(3366 - 2 * k, y), (3366 - 2 * k, y + 3)], fill=OUT); di.line([(3462 + 2 * k, y), (3462 + 2 * k, y + 3)], fill=OUT)
    di.line([(3358, FY1 + 21), (3470, FY1 + 21)], fill=OUT)
    # gardens + path
    for gx0, gx1 in ((3344, 3396), (3432, 3484)):
        di.rectangle([gx0, 580, gx1, 600], fill=(60, 140, 70), outline=OUT); di.line([(gx0 + 1, 581), (gx1 - 1, 581)], fill=(112, 190, 98))
        for x in range(gx0 + 3, gx1 - 2, 5):
            for y in (586, 594):
                c = (226, 44, 56) if (x // 5) % 2 else (250, 214, 70)
                di.point((x, y - 1), fill=c); di.point((x - 1, y), fill=c); di.point((x + 1, y), fill=c); di.point((x, y + 1), fill=c); di.point((x, y), fill=(250, 240, 200))
    di.rectangle([3400, 572, 3428, 608], fill=(214, 206, 192))
    for y in range(574, 608, 6):
        di.line([(3400, y), (3428, y)], fill=(190, 182, 168))
        for x in range(3402 + ((y // 6) % 2) * 4, 3428, 8): di.line([(x, y - 5), (x, y)], fill=(190, 182, 168))
    di.rectangle([3400, 572, 3428, 608], outline=(150, 142, 128))
log('church')

# ------------------------------------------------------------------ polideportivo entrance (stairs + ramp)
POLI = L['POLI']
if POLI.any():
    tgx, tgy = 225 * SS, 750 * SS
    ys_, xs_ = np.nonzero(up(POLI) & wall & (dd == 1))
    if len(xs_):
        k = int(np.argmin((xs_ - tgx) ** 2 + (ys_ - tgy) ** 2)); ex, ey = int(xs_[k]), int(ys_[k])
        di.rectangle([ex - 13, ey - 15, ex + 13, ey], fill=(40, 52, 70), outline=OUT)
        di.rectangle([ex - 11, ey - 13, ex - 1, ey], fill=(140, 190, 230)); di.rectangle([ex + 1, ey - 13, ex + 11, ey], fill=(140, 190, 230))
        di.line([(ex - 9, ey - 11), (ex - 5, ey - 7)], fill=(220, 240, 255)); di.line([(ex + 3, ey - 11), (ex + 7, ey - 7)], fill=(220, 240, 255))
        di.rectangle([ex - 17, ey - 21, ex + 17, ey - 16], fill=(220, 224, 232), outline=OUT)
        for i in range(5):
            y0 = ey + 1 + i * 4; di.rectangle([ex - 16 - 2 * i, y0, ex + 16 + 2 * i, y0 + 3], fill=(228, 228, 232) if i % 2 == 0 else (196, 196, 204))
            di.line([(ex - 16 - 2 * i, y0 + 3), (ex + 16 + 2 * i, y0 + 3)], fill=(150, 150, 158))
        rx1 = ex + 68
        di.polygon([(ex + 18, ey + 2), (rx1, ey + 2), (rx1, ey + 12), (ex + 18, ey + 12)], fill=(206, 200, 188), outline=OUT)
        for x in range(ex + 20, rx1, 6): di.line([(x, ey + 4), (x + 2, ey + 10)], fill=(184, 178, 166))
        di.line([(ex + 18, ey), (rx1, ey)], fill=(110, 114, 126), width=2); di.line([(ex + 18, ey + 14), (rx1, ey + 14)], fill=(110, 114, 126), width=2)
        for x in range(ex + 18, rx1 + 1, 10): di.rectangle([x, ey - 2, x + 1, ey + 1], fill=OUT); di.rectangle([x, ey + 13, x + 1, ey + 16], fill=OUT)
        di.rectangle([rx1 - 13, ey - 17, rx1, ey - 4], fill=(40, 84, 180), outline=OUT)
        di.ellipse([rx1 - 8, ey - 15, rx1 - 5, ey - 12], fill=(250, 250, 250)); di.line([(rx1 - 7, ey - 11), (rx1 - 7, ey - 8)], fill=(250, 250, 250), width=2)
        di.arc([rx1 - 11, ey - 11, rx1 - 3, ey - 5], 0, 180, fill=(250, 250, 250))
log('poli')

# ------------------------------------------------------------------ flowers + trees
rng = random.Random(11)
FLC = [(236, 72, 80), (250, 220, 80), (250, 250, 250), (230, 130, 200)]
inner1 = inner[::SS, ::SS]
for _ in range(9000):
    x, y = rng.randrange(3, W - 3), rng.randrange(3, H - 3)
    if inner1[y, x] and C[y, x] == GRASS and inner1[y - 2:y + 3, x - 2:x + 3].all():
        c = rng.choice(FLC); X_, Y_ = x * SS, y * SS
        di.point((X_, Y_ - 1), fill=c); di.point((X_ - 1, Y_), fill=c); di.point((X_ + 1, Y_), fill=c); di.point((X_, Y_ + 1), fill=c); di.point((X_, Y_), fill=(250, 214, 80))
        di.point((X_ + 1, Y_ + 2), fill=(70, 140, 70))
for x, y in sorted(L['treepos'], key=lambda p: p[1]):
    X_, Y_ = x * SS, y * SS
    di.ellipse([X_ - 13, Y_ + 2, X_ + 16, Y_ + 13], fill=(70, 124, 68))
    di.rectangle([X_ - 3, Y_ - 4, X_ + 3, Y_ + 8], fill=(118, 78, 50), outline=OUT); di.line([(X_ - 1, Y_ - 3), (X_ - 1, Y_ + 7)], fill=(150, 104, 70))
    di.ellipse([X_ - 18, Y_ - 30, X_ + 18, Y_ + 3], fill=OUT)
    for bx, by, r in ((-12, -10, 7), (12, -10, 7), (0, -22, 8), (-9, -21, 7), (9, -21, 7), (0, -4, 8)):
        di.ellipse([X_ + bx - r - 1, Y_ + by - r - 1, X_ + bx + r + 1, Y_ + by + r + 1], fill=OUT)
    di.ellipse([X_ - 17, Y_ - 29, X_ + 17, Y_ + 2], fill=(44, 104, 58))
    for bx, by, r in ((-12, -10, 7), (12, -10, 7), (0, -22, 8), (-9, -21, 7), (9, -21, 7), (0, -4, 8)):
        di.ellipse([X_ + bx - r, Y_ + by - r, X_ + bx + r, Y_ + by + r], fill=(44, 104, 58))
    di.ellipse([X_ - 15, Y_ - 28, X_ + 11, Y_ - 4], fill=(64, 144, 76))
    di.ellipse([X_ - 12, Y_ - 26, X_ + 3, Y_ - 13], fill=(98, 178, 96))
    di.ellipse([X_ - 9, Y_ - 24, X_ - 3, Y_ - 18], fill=(150, 214, 124))
    for dx_, dy_ in ((6, -8), (-4, -6), (10, -18), (-14, -14), (2, -12)): di.point((X_ + dx_, Y_ + dy_), fill=(36, 88, 50))
log('trees')

# ------------------------------------------------------------------ output
q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
q.save('osm/map_rpg.png')
json.dump({'depot': [float(depot[0]), float(depot[1])] if depot else None, 'used': len(used)}, open('build/render_out.json', 'w'))
log('saved', q.size)
