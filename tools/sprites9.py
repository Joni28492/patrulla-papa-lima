"""Action / effect animations (pixel art): splashes, explosion, smoke, fire, electrocution, sparks...
Output: sprites/efectos.png (one row per effect) + sprites/efectos.json {name:[y,size,frames,fps,loop]}"""
from PIL import Image, ImageDraw
import json, math, random

OUT = (24, 22, 36, 255)


def outline(img, col=OUT):
    w, h = img.size; px = img.load(); o = img.copy(); po = o.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 160 and px[nx, ny][:3] != col[:3]:
                        po[x, y] = col; break
    return o


def C(t, a=255): return tuple(int(v) for v in t[:3]) + (int(a),)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def new(S): im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def blob(d, x, y, r, col): d.ellipse([x - r, y - r, x + r, y + r], fill=col)

FX = {}


# ---------- splashes (liquid hits ground / something steps in it) ----------
def splash(base, hi, n=6, seed=1, shiny=False):
    rnd = random.Random(seed); drops = [(rnd.uniform(-1, 1), rnd.uniform(.6, 1.1), rnd.uniform(1.1, 1.8)) for _ in range(8)]
    frames = []
    for f in range(n):
        S = 32; im, d = new(S); t = f / (n - 1); cx, cy = 16, 25
        pr = 3 + 9 * min(1, t * 1.5); fade = 1 if f < n - 1 else .6
        d.ellipse([cx - pr, cy - pr * .3, cx + pr, cy + pr * .3], fill=C(base, 235 * fade))
        d.ellipse([cx - pr * .7, cy - pr * .25, cx - pr * .05, cy - pr * .05], fill=C(hi, 190 * fade))
        if f >= 3: d.ellipse([cx - pr - 2, cy - pr * .3 - 1, cx + pr + 2, cy + pr * .3 + 1], outline=C(hi, 150))
        if shiny:
            for k, c in enumerate([(220, 90, 220), (80, 200, 220), (230, 220, 90)]):
                d.arc([cx - pr * .8 + k, cy - pr * .25 + k * .4, cx + pr * .5, cy + pr * .2], 200, 330, fill=C(c, 210))
        if f == 0:   # impact column
            d.rectangle([cx - 1, cy - 7, cx + 1, cy - 1], fill=C(base)); blob(d, cx, cy - 8, 1.6, C(hi))
        if 1 <= f <= 3:  # crown of thin spikes
            ch = [7, 9, 5][f - 1]; w = 4 + f * 3
            for k in (-2, -1, 0, 1, 2):
                x0 = cx + k * w / 2.4; x1 = x0 + k * (1 + f * .6); h = ch - abs(k) * 1.2
                d.line([x0, cy - 1, x1, cy - h], fill=C(base), width=1); blob(d, x1, cy - h - 1, 1.1, C(hi))
        if 1 <= f <= n - 2:
            tt = f / (n - 2)
            for vx, vy, r in drops:
                x = cx + vx * 15 * tt; y = cy - 2 - (vy * 24 * tt - 22 * tt * tt)
                rr = r * (1 - tt * .35); blob(d, x, y, rr, C(base)); d.point((x - .4, y - .6), fill=C(hi))
        frames.append(outline(im))
    return frames

FX['salpicadura_agua'] = (splash((70, 150, 220), (200, 236, 255), seed=2), 14, 0)
FX['salpicadura_barro'] = (splash((120, 84, 50), (176, 138, 96), seed=5), 14, 0)
FX['salpicadura_sangre'] = (splash((170, 20, 30), (240, 80, 80), seed=7), 14, 0)
FX['salpicadura_gasolina'] = (splash((52, 46, 60), (120, 110, 130), seed=9, shiny=True), 14, 0)


# ---------- explosion 48px ----------
def explosion():
    rnd = random.Random(11); S = 48; frames = []; debris = [(rnd.uniform(0, 6.28), rnd.uniform(.6, 1)) for _ in range(10)]
    puffs = [(rnd.uniform(0, 6.28), rnd.uniform(.3, 1), rnd.uniform(.7, 1.2)) for _ in range(9)]
    for f in range(8):
        im, d = new(S); cx, cy = 24, 30; t = f / 7
        if f == 0:
            blob(d, cx, cy, 6, C((255, 255, 220))); blob(d, cx, cy, 3, C((255, 255, 255)))
            for a in range(8):
                ang = a * math.pi / 4; d.line([cx, cy, cx + math.cos(ang) * 11, cy + math.sin(ang) * 11], fill=C((255, 240, 150)), width=2)
        else:
            R = 6 + 15 * min(1, t * 1.7)
            # smoke ring (grows later)
            if f >= 3:
                for ang, rr, s in puffs:
                    x = cx + math.cos(ang) * R * rr; y = cy + math.sin(ang) * R * rr * .7 - t * 8
                    g = int(110 - t * 40); blob(d, x, y, 4 + 5 * s * t, C((g, g - 6, g - 10), 255 if f < 7 else 170))
            # fire ball
            if f <= 5:
                k = 1 - max(0, (f - 3)) / 3
                blob(d, cx, cy - t * 6, R * .95 * k + 2, C((210, 60, 20)))
                blob(d, cx, cy - t * 6 - 1, R * .75 * k + 1, C((248, 140, 30)))
                blob(d, cx - 1, cy - t * 6 - 2, R * .5 * k, C((255, 220, 70)))
                if f <= 3: blob(d, cx - 1, cy - t * 6 - 2, R * .25, C((255, 255, 210)))
                for ang, rr, _s in puffs[:6]:
                    x = cx + math.cos(ang) * R * .8; y = cy - t * 6 + math.sin(ang) * R * .6
                    blob(d, x, y, 3 + 3 * k, C((248, 120 + 60 * (rr > .6), 30)))
            # debris
            if f <= 5:
                for ang, sp in debris:
                    r = 6 + 20 * t * sp; x = cx + math.cos(ang) * r; y = cy + math.sin(ang) * r * .7 - 10 * t + 14 * t * t
                    d.rectangle([x, y, x + 1, y + 1], fill=C((40, 36, 40)))
            # scorch on ground
            if f >= 4: d.ellipse([cx - 14, cy + 4, cx + 14, cy + 12], fill=C((30, 26, 28), 150))
        frames.append(outline(im) if 0 < f < 6 else im)
    return frames

FX['explosion'] = (explosion(), 12, 0)


# ---------- smoke (loop) ----------
def smoke(col=(120, 120, 126), seed=3, n=6):
    frames = []
    for f in range(n):
        im, d = new(32)
        for k in range(4):
            p = ((f / n) + k / 4) % 1; x = 16 + math.sin(p * 6 + k) * 3 + p * 4; y = 28 - p * 26; r = 3 + p * 6
            c = mix(col, (205, 205, 210), p * .6); blob(d, x, y, r, C(c, 235 - p * 160)); blob(d, x - r * .3, y - r * .3, r * .45, C(mix(c, (255, 255, 255), .3), 200 - p * 150))
        frames.append(im)
    return frames

FX['humo'] = (smoke(), 8, 1)
FX['humo_negro'] = (smoke((46, 44, 48)), 8, 1)


# ---------- fire (loop) ----------
def fire(n=4):
    frames = []; rnd = random.Random(4)
    for f in range(n):
        im, d = new(32); cx, by = 16, 27
        for layer, (col, sc) in enumerate([((200, 50, 20), 1), ((246, 130, 30), .72), ((255, 214, 70), .45), ((255, 250, 210), .22)]):
            pts = []
            for i in range(9):
                a = i / 8; x = cx - 10 * sc + 20 * sc * a
                h = (18 * sc + 6) * math.sin(a * math.pi) ** .7 * (1 + .25 * math.sin(f * 1.7 + i * 2.1 + layer))
                if i % 2: h *= .55 + .1 * ((f + i) % 3)
                pts.append((x, by - h))
            d.polygon([(cx - 10 * sc, by)] + pts + [(cx + 10 * sc, by)], fill=C(col))
        for k in range(3):
            y = 6 + ((f * 5 + k * 7) % 14); x = cx - 6 + ((k * 9 + f * 3) % 12)
            d.rectangle([x, y, x, y + 1], fill=C((255, 200, 60)))
        frames.append(outline(im, (90, 20, 10, 255)))
    return frames

FX['fuego'] = (fire(), 10, 1)


# ---------- electrocution: overlay drawn on top of a person (loop) ----------
def bolt(d, x0, y0, x1, y1, rnd, col, w=1):
    pts = [(x0, y0)]
    for i in range(1, 5):
        t = i / 5; pts.append((x0 + (x1 - x0) * t + rnd.uniform(-3, 3), y0 + (y1 - y0) * t + rnd.uniform(-3, 3)))
    pts.append((x1, y1)); d.line(pts, fill=col, width=w)


def electro(n=4):
    frames = []
    for f in range(n):
        rnd = random.Random(20 + f); im, d = new(32)
        if f % 2 == 0:  # flash silhouette tint
            d.ellipse([9, 4, 23, 30], fill=C((140, 220, 255), 70))
        for k in range(4):
            a0 = rnd.uniform(0, 6.28); a1 = a0 + rnd.uniform(1.2, 2.6)
            x0, y0 = 16 + math.cos(a0) * 11, 17 + math.sin(a0) * 13; x1, y1 = 16 + math.cos(a1) * 11, 17 + math.sin(a1) * 13
            bolt(d, x0, y0, x1, y1, rnd, C((80, 170, 255)), 2); bolt(d, x0, y0, x1, y1, random.Random(rnd.random()), C((235, 250, 255)), 1)
        for k in range(5):
            x, y = rnd.uniform(4, 28), rnd.uniform(3, 30); d.point((x, y), fill=C((255, 255, 160))); d.point((x + 1, y), fill=C((255, 255, 160)))
        frames.append(im)
    return frames

FX['electrocucion'] = (electro(), 14, 1)


def taser(n=3):  # projected darts' arc at impact point
    frames = []
    for f in range(n):
        rnd = random.Random(40 + f); im, d = new(32)
        for k in range(3):
            bolt(d, 6, 16, 26, 16 + rnd.uniform(-6, 6), rnd, C((90, 180, 255)), 2); bolt(d, 6, 16, 26, 16 + rnd.uniform(-4, 4), rnd, C((240, 250, 255)), 1)
        blob(d, 6, 16, 3, C((255, 255, 200))); blob(d, 26, 16, 2 + f % 2, C((200, 240, 255)))
        frames.append(im)
    return frames

FX['descarga_taser'] = (taser(), 16, 1)


# ---------- sparks, bullet impact, muzzle flash, hit ----------
def sparks(n=5, seed=8):
    rnd = random.Random(seed); P = [(rnd.uniform(0, 6.28), rnd.uniform(.5, 1)) for _ in range(12)]; frames = []
    for f in range(n):
        im, d = new(32); t = (f + 1) / n
        if f == 0: blob(d, 16, 18, 4, C((255, 250, 210))); blob(d, 16, 18, 2, C((255, 255, 255)))
        for a, s in P:
            r0 = 18 * s * (t - .25 if t > .25 else 0); r1 = 18 * s * t
            gy = 10 * t * t
            x0, y0 = 16 + math.cos(a) * r0, 18 + math.sin(a) * r0 * .7 + gy * .6; x1, y1 = 16 + math.cos(a) * r1, 18 + math.sin(a) * r1 * .7 + gy
            d.line([x0, y0, x1, y1], fill=C(mix((255, 250, 180), (240, 120, 30), t)), width=1)
        frames.append(im)
    return frames

FX['chispas'] = (sparks(), 16, 0)


def impact(n=4):
    frames = []
    for f in range(n):
        im, d = new(32); cx, cy = 16, 16
        if f == 0:
            for a in range(6): ang = a * math.pi / 3; d.line([cx, cy, cx + math.cos(ang) * 8, cy + math.sin(ang) * 8], fill=C((255, 240, 160)), width=2)
            blob(d, cx, cy, 2, C((255, 255, 255)))
        else:
            r = 2 + f * 3; blob(d, cx, cy - f, r, C((170, 164, 150), 230 - f * 55))
            for k in range(5):
                ang = k * 1.25 + f; d.rectangle([cx + math.cos(ang) * (4 + f * 4), cy + math.sin(ang) * (3 + f * 3) + f * f, cx + math.cos(ang) * (4 + f * 4) + 1, cy + math.sin(ang) * (3 + f * 3) + f * f + 1], fill=C((90, 86, 80)))
        # hole stays
        blob(d, cx, cy + 1, 1.6, C((20, 18, 22))); d.point((cx - 1, cy), fill=C((70, 66, 70)))
        frames.append(im)
    return frames

FX['impacto_bala'] = (impact(), 14, 0)


def muzzle(n=3):
    frames = []
    for f in range(n):
        im, d = new(32); cx, cy = 8, 16; L = [14, 18, 9][f]
        if f < 2:
            d.polygon([(cx, cy - 4), (cx + L, cy), (cx, cy + 4)], fill=C((250, 150, 40)))
            d.polygon([(cx, cy - 2.5), (cx + L * .75, cy), (cx, cy + 2.5)], fill=C((255, 230, 100)))
            d.polygon([(cx + 2, cy - 7), (cx + 7, cy), (cx + 2, cy + 7)], fill=C((250, 170, 50)))
            blob(d, cx + 1, cy, 2, C((255, 255, 230)))
        else:
            blob(d, cx + 8, cy - 1, 4, C((180, 180, 186), 180)); blob(d, cx + 13, cy - 3, 3, C((200, 200, 204), 130))
        frames.append(im)
    return frames

FX['fogonazo'] = (muzzle(), 20, 0)


def hit(n=4):
    frames = []
    for f in range(n):
        im, d = new(32); cx, cy = 16, 16; r = [6, 11, 13, 13][f]; ri = r * .45
        pts = []
        for k in range(16):
            a = k * math.pi / 8 + (.2 if f % 2 else 0); rr = r if k % 2 == 0 else ri; pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        if f < 3:
            d.polygon(pts, fill=C((255, 236, 90))); d.polygon([(cx + (p[0] - cx) * .55, cy + (p[1] - cy) * .55) for p in pts], fill=C((255, 255, 230)))
            frames.append(outline(im))
        else:
            for k in range(5):
                a = k * 1.26; x, y = cx + math.cos(a) * 12, cy + math.sin(a) * 10
                d.polygon([(x, y - 2), (x + 1, y), (x, y + 2), (x - 1, y)], fill=C((255, 236, 90)))
            frames.append(im)
    return frames

FX['golpe'] = (hit(), 14, 0)


# ---------- dust, pepper spray, extinguisher, broken glass, dizzy ----------
def puff(col, n=5, seed=6, dirx=0, size=1.0, a0=240):
    rnd = random.Random(seed); P = [(rnd.uniform(-1, 1), rnd.uniform(-1, .2), rnd.uniform(.7, 1.3)) for _ in range(7)]; frames = []
    for f in range(n):
        im, d = new(32); t = (f + 1) / n
        for vx, vy, s in P:
            x = 16 + (vx * 9 + dirx * 14) * t - dirx * 8; y = 22 + vy * 8 * t; r = (2 + 5 * t * s) * size
            blob(d, x, y, r, C(col, a0 * (1 - t * .75)))
            blob(d, x - r * .3, y - r * .35, r * .4, C(mix(col, (255, 255, 255), .45), a0 * (1 - t * .8)))
        frames.append(im)
    return frames

FX['polvo'] = (puff((196, 176, 140)), 12, 0)
FX['spray_pimienta'] = (puff((236, 120, 50), 6, 12, dirx=1, size=.85, a0=220), 12, 0)
FX['extintor'] = (puff((236, 240, 246), 6, 14, dirx=1, size=1.1), 12, 0)
FX['gas_lacrimogeno'] = (puff((214, 220, 196), 6, 16, size=1.25, a0=200), 8, 0)


def glass(n=5):
    rnd = random.Random(30); P = [(rnd.uniform(0, 6.28), rnd.uniform(.4, 1), rnd.randint(0, 2)) for _ in range(11)]; frames = []
    for f in range(n):
        im, d = new(32); t = (f + 1) / n
        for a, s, kind in P:
            r = 14 * s * min(1, t * 1.3); x = 16 + math.cos(a) * r; y = 18 + math.sin(a) * r * .6 - 8 * t + 12 * t * t * (f < n - 1)
            if f == n - 1: y = 22 + math.sin(a) * r * .4
            pts = [(x, y - 2), (x + 2, y + 1), (x - 1, y + 2)] if kind == 0 else [(x - 1, y - 1), (x + 1, y - 1), (x, y + 2)] if kind == 1 else [(x, y - 1), (x + 3, y), (x, y + 1)]
            d.polygon(pts, fill=C((190, 230, 245))); d.point((x, y), fill=C((255, 255, 255)))
        if f == 0:
            for k in range(6): ang = k * 1.05; d.line([16, 18, 16 + math.cos(ang) * 9, 18 + math.sin(ang) * 7], fill=C((230, 250, 255)), width=1)
        frames.append(outline(im, (60, 90, 110, 255)))
    return frames

FX['cristales_rotos'] = (glass(), 12, 0)


def dizzy(n=4):
    frames = []
    for f in range(n):
        im, d = new(32)
        for k in range(3):
            a = f * math.pi / 2 / 1.5 + k * 2.09; x = 16 + math.cos(a) * 9; y = 8 + math.sin(a) * 3
            s = 2.5 if math.sin(a) > 0 else 1.8
            pts = [(x + math.cos(j * math.pi / 5 - math.pi / 2) * (s if j % 2 == 0 else s * .45), y + math.sin(j * math.pi / 5 - math.pi / 2) * (s if j % 2 == 0 else s * .45)) for j in range(10)]
            d.polygon(pts, fill=C((255, 226, 60)))
        frames.append(outline(im))
    return frames

FX['mareo'] = (dizzy(), 8, 1)


def water_jet(n=4):  # leaking hydrant / burst pipe (loop)
    frames = []
    for f in range(n):
        im, d = new(32); cx, by = 16, 27
        d.rectangle([13, 22, 19, 28], fill=C((200, 40, 40))); d.rectangle([12, 21, 20, 22], fill=C((150, 30, 30)))
        for k in range(7):
            p = ((f / n) + k / 7) % 1; x = cx + (k - 3) * 1.4 * p * 3; y = 20 - 18 * p + 22 * p * p
            blob(d, x, y, 1.6 - p * .6, C((90, 170, 235))); d.point((x, y - 1), fill=C((220, 245, 255)))
        d.ellipse([4, 26, 28, 31], fill=C((80, 150, 220), 150))
        frames.append(outline(im))
    return frames

FX['fuga_agua'] = (water_jet(), 10, 1)

# ---------- pack ----------
order = list(FX)
maxw = max(len(fr) * fr[0].size[0] for fr, _, _ in FX.values()); H = sum(fr[0].size[1] for fr, _, _ in FX.values())
sheet = Image.new('RGBA', (maxw, H), (0, 0, 0, 0)); meta = {}; y = 0
for k in order:
    fr, fps, loop = FX[k]; S = fr[0].size[0]
    for i, im in enumerate(fr): sheet.paste(im, (i * S, y))
    meta[k] = [y, S, len(fr), fps, loop]; y += S
sheet.save('sprites/efectos.png'); json.dump(meta, open('sprites/efectos.json', 'w'))
print(sheet.size, len(meta))

# preview
LAB = {'salpicadura_agua': 'Salpicadura agua', 'salpicadura_barro': 'Salpicadura barro', 'salpicadura_sangre': 'Salpicadura sangre', 'salpicadura_gasolina': 'Salpicadura gasolina',
       'explosion': 'Explosión', 'humo': 'Humo', 'humo_negro': 'Humo negro', 'fuego': 'Fuego', 'electrocucion': 'Electrocución', 'descarga_taser': 'Descarga táser',
       'chispas': 'Chispas', 'impacto_bala': 'Impacto de bala', 'fogonazo': 'Fogonazo', 'golpe': 'Golpe', 'polvo': 'Polvo', 'spray_pimienta': 'Spray pimienta',
       'extintor': 'Extintor', 'gas_lacrimogeno': 'Gas lacrimógeno', 'cristales_rotos': 'Cristales rotos', 'mareo': 'Mareo', 'fuga_agua': 'Fuga de agua'}
from PIL import ImageFont
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: font = ImageFont.load_default()
Z = 3; rowh = []; W = 210 + maxw * Z // 1
for k in order: rowh.append(meta[k][1] * Z + 10)
pv = Image.new('RGBA', (210 + 8 * 48 * Z // 1 if False else 210 + max(m[1] * m[2] for m in meta.values()) * Z + 20, sum(rowh) + 10), (58, 92, 70, 255))
dd = ImageDraw.Draw(pv); yy = 5
for k, h in zip(order, rowh):
    y0, S, n, _, _ = meta[k]
    dd.rectangle([0, yy - 3, pv.size[0], yy + h - 7], fill=(66, 102, 78, 255) if order.index(k) % 2 else (58, 92, 70, 255))
    dd.text((10, yy + h // 2 - 12), LAB[k], fill=(255, 255, 255), font=font)
    for i in range(n):
        fr = sheet.crop((i * S, y0, i * S + S, y0 + S)).resize((S * Z, S * Z), Image.NEAREST); pv.alpha_composite(fr, (210 + i * S * Z, yy))
    yy += h
pv.save('build/efectos_preview.png'); print(pv.size)
