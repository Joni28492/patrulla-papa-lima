"""Traffic signs, works signalling and street furniture sprites (32x32)."""
from PIL import Image, ImageDraw, ImageFont
import json, math

S = 32
OUT = (24, 22, 36, 255)
RED = (214, 36, 40, 255); WHITE = (248, 248, 248, 255); YEL = (250, 206, 30, 255); BLUE = (32, 84, 176, 255)
BLK = (26, 26, 30, 255); POST = (150, 154, 164, 255); POSTD = (104, 108, 118, 255); ORANGE = (244, 110, 24, 255)
AMB = (255, 176, 20, 255); AMB_ON = (255, 236, 120, 255); AMB_OFF = (110, 80, 30, 255); GRN = (40, 200, 90, 255); GRN_OFF = (30, 70, 40, 255); RED_OFF = (90, 30, 30, 255)

FONT = {'0': ['111', '101', '101', '101', '111'], '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '111', '001', '111'],
        '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'], 'S': ['111', '100', '111', '001', '111'],
        'T': ['111', '010', '010', '010', '010'], 'O': ['111', '101', '101', '101', '111'], 'P': ['111', '101', '111', '100', '100']}


def outline(img):
    w, h = img.size; px = img.load(); o = img.copy(); po = o.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] and px[nx, ny][:3] != OUT[:3]:
                        po[x, y] = OUT; break
    return o


def text(d, s, x, y, c, gap=1):
    for ch in s:
        for j, row in enumerate(FONT[ch]):
            for i, b in enumerate(row):
                if b == '1': d.point((x + i, y + j), fill=c)
        x += 3 + gap


def new():
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)


def post(d, top):
    d.rectangle([15, top, 16, 28], fill=POST); d.point((16, top), fill=POSTD)
    d.rectangle([13, 28, 18, 29], fill=POSTD)


def tri(bg, icon):
    im, d = new(); post(d, 18)
    d.polygon([(16, 2), (3, 20), (29, 20)], fill=RED); d.polygon([(16, 7), (7, 18), (25, 18)], fill=bg)
    icon(d); return outline(im)


def circ(border, fill, icon=None):
    im, d = new(); post(d, 19)
    d.ellipse([6, 2, 26, 22], fill=border); d.ellipse([9, 5, 23, 19], fill=fill)
    if icon: icon(d)
    return outline(im)


def worker(d):
    d.point((17, 10), fill=BLK); d.rectangle([16, 11, 17, 14], fill=BLK); d.line([(16, 12), (13, 15)], fill=BLK)
    d.line([(16, 14), (15, 16)], fill=BLK); d.line([(17, 14), (19, 16)], fill=BLK); d.rectangle([11, 15, 14, 16], fill=BLK); d.line([(18, 12), (20, 15)], fill=BLK)


def narrow(d):
    d.line([(13, 17), (14, 13), (14, 10)], fill=BLK); d.line([(19, 17), (18, 13), (18, 10)], fill=BLK)


def excl(d): d.rectangle([15, 9, 16, 14], fill=BLK); d.rectangle([15, 16, 16, 16], fill=BLK)


def lights(d):
    d.rectangle([14, 8, 17, 17], fill=BLK); d.point((15, 9), fill=RED); d.point((16, 9), fill=RED); d.point((15, 12), fill=AMB); d.point((16, 12), fill=AMB); d.point((15, 15), fill=GRN); d.point((16, 15), fill=GRN)


def peds_tri(d):
    d.point((16, 9), fill=BLK); d.rectangle([15, 10, 16, 13], fill=BLK); d.line([(15, 13), (13, 16)], fill=BLK); d.line([(16, 13), (18, 16)], fill=BLK)


sprites = {}
def add(name, frames): sprites[name] = frames if isinstance(frames, list) else [frames]

# ---------------- works / circumstantial (yellow background)
add('obras', tri(YEL, worker))
add('estrechamiento', tri(YEL, narrow))
add('peligro_obra', tri(YEL, excl))
add('semaforo_aviso', tri(YEL, lights))
add('vel40_obra', circ(RED, YEL, lambda d: text(d, '40', 12, 10, BLK)))
add('vel20_obra', circ(RED, YEL, lambda d: text(d, '20', 12, 10, BLK)))
im, d = new(); d.rectangle([8, 20, 9, 28], fill=POST); d.rectangle([22, 20, 23, 28], fill=POST)
d.rectangle([3, 6, 28, 20], fill=YEL); d.rectangle([5, 8, 26, 18], outline=BLK)
d.polygon([(9, 12), (19, 12), (19, 10), (24, 13), (19, 16), (19, 14), (9, 14)], fill=BLK); add('desvio', outline(im))
im, d = new(); d.rectangle([7, 18, 8, 28], fill=POST); d.rectangle([23, 18, 24, 28], fill=POST); d.rectangle([3, 8, 28, 19], fill=RED)
for k in range(3):
    x = 6 + k * 8; d.line([(x, 9), (x + 4, 13), (x, 18)], fill=WHITE, width=2)
add('panel_direccional', outline(im))
# cone
im, d = new(); d.rectangle([9, 26, 22, 28], fill=(60, 60, 66, 255)); d.polygon([(16, 7), (11, 26), (21, 26)], fill=ORANGE)
d.rectangle([14, 13, 18, 14], fill=WHITE); d.rectangle([13, 19, 19, 20], fill=WHITE); d.point((15, 9), fill=(255, 170, 100, 255)); add('cono', outline(im))
# bollard
im, d = new(); d.rectangle([13, 27, 19, 28], fill=POSTD); d.rectangle([13, 9, 19, 27], fill=WHITE); d.rectangle([13, 9, 14, 27], fill=(220, 220, 224, 255))
d.rectangle([13, 12, 19, 14], fill=RED); d.rectangle([13, 19, 19, 21], fill=RED); d.ellipse([13, 7, 19, 11], fill=WHITE); add('hito', outline(im))
# works barrier
def barrier(light=None):
    im, d = new()
    for lx in (5, 25): d.rectangle([lx, 15, lx + 1, 28], fill=WHITE); d.rectangle([lx - 2, 28, lx + 3, 29], fill=RED)
    d.rectangle([2, 10, 29, 17], fill=WHITE)
    for x in range(-6, 30, 6): d.polygon([(x, 17), (x + 3, 17), (x + 10, 10), (x + 7, 10)], fill=RED)
    d.rectangle([2, 10, 29, 17], outline=(170, 20, 24, 255))
    if light is not None:
        d.rectangle([14, 6, 17, 9], fill=(60, 60, 66, 255)); d.ellipse([13, 2, 18, 7], fill=AMB_ON if light else AMB_OFF)
        if light: d.point((14, 3), fill=WHITE)
    return outline(im)
add('valla_obra', barrier()); add('baliza_luminosa', [barrier(True), barrier(False)])
# yellow pedestrian fence
im, d = new()
for lx in (4, 26): d.rectangle([lx - 2, 27, lx + 3, 28], fill=(70, 70, 76, 255))
d.rectangle([3, 9, 28, 26], outline=YEL, width=2)
for x in range(6, 27, 3): d.line([(x, 11), (x, 24)], fill=(222, 176, 20, 255))
d.line([(5, 17), (26, 17)], fill=(222, 176, 20, 255)); add('valla_peatonal', outline(im))
# arrow board with lights (2 frames)
def arrowboard(f):
    im, d = new(); d.rectangle([8, 22, 9, 28], fill=POST); d.rectangle([22, 22, 23, 28], fill=POST); d.rectangle([4, 5, 27, 22], fill=(34, 34, 40, 255))
    pts = [(8, 13), (11, 13), (14, 13), (17, 13), (20, 13), (17, 10), (18, 11), (17, 16), (18, 15), (22, 13), (20, 11), (20, 15)]
    for i, (x, y) in enumerate(pts):
        on = (f == 0 and x < 15) or (f == 1)
        d.rectangle([x, y, x + 1, y + 1], fill=AMB_ON if on else AMB_OFF)
    return outline(im)
add('flecha_luminosa', [arrowboard(0), arrowboard(1)])
# portable traffic light
def porttl(state):
    im, d = new(); d.line([(16, 20), (9, 29)], fill=POSTD, width=2); d.line([(16, 20), (23, 29)], fill=POSTD, width=2); d.rectangle([15, 18, 16, 28], fill=POST)
    d.rectangle([11, 2, 21, 19], fill=YEL); d.rectangle([13, 4, 19, 17], fill=BLK)
    d.ellipse([14, 5, 18, 9], fill=RED if state == 0 else RED_OFF); d.ellipse([14, 12, 18, 16], fill=GRN if state == 1 else GRN_OFF)
    return outline(im)
add('semaforo_portatil', [porttl(0), porttl(1)])
# fixed traffic light
def fixtl(state):
    im, d = new(); d.rectangle([15, 18, 16, 28], fill=POST); d.rectangle([13, 28, 18, 29], fill=POSTD); d.rectangle([12, 1, 19, 19], fill=(40, 40, 46, 255))
    d.ellipse([13, 2, 18, 7], fill=RED if state == 0 else RED_OFF); d.ellipse([13, 8, 18, 13], fill=AMB if state == 2 else AMB_OFF); d.ellipse([13, 14, 18, 19], fill=GRN if state == 1 else GRN_OFF)
    return outline(im)
add('semaforo', [fixtl(0), fixtl(1)])
# hand paddles
im, d = new(); d.rectangle([15, 19, 16, 29], fill=(120, 80, 50, 255)); d.regular_polygon((16, 11, 10), 8, rotation=22.5, fill=WHITE); d.regular_polygon((16, 11, 9), 8, rotation=22.5, fill=RED)
text(d, 'STOP', 9, 9, WHITE, gap=1); add('paleta_stop', outline(im))
im, d = new(); d.rectangle([15, 19, 16, 29], fill=(120, 80, 50, 255)); d.ellipse([6, 1, 26, 21], fill=WHITE); d.ellipse([7, 2, 25, 20], fill=GRN); add('paleta_verde', outline(im))

# ---------------- permanent signs
im, d = new(); post(d, 19); d.regular_polygon((16, 11, 10), 8, rotation=22.5, fill=WHITE); d.regular_polygon((16, 11, 9), 8, rotation=22.5, fill=RED)
text(d, 'STOP', 9, 9, WHITE, gap=1); add('stop', outline(im))
im, d = new(); post(d, 18); d.polygon([(3, 3), (29, 3), (16, 21)], fill=RED); d.polygon([(8, 6), (24, 6), (16, 17)], fill=WHITE); add('ceda_paso', outline(im))
add('direccion_prohibida', circ(RED, RED, lambda d: d.rectangle([10, 11, 22, 13], fill=WHITE)))
add('prohibido_paso', circ(RED, WHITE))
add('prohibido_estacionar', circ(RED, BLUE, lambda d: d.line([(11, 7), (21, 17)], fill=RED, width=2)))
add('prohibido_parar', circ(RED, BLUE, lambda d: (d.line([(11, 7), (21, 17)], fill=RED, width=2), d.line([(21, 7), (11, 17)], fill=RED, width=2))))
add('velocidad_30', circ(RED, WHITE, lambda d: text(d, '30', 12, 10, BLK)))
add('velocidad_50', circ(RED, WHITE, lambda d: text(d, '50', 12, 10, BLK)))
add('sentido_obligatorio', circ(BLUE, BLUE, lambda d: d.polygon([(10, 11), (17, 11), (17, 8), (22, 12), (17, 16), (17, 13), (10, 13)], fill=WHITE)))
im, d = new(); post(d, 21); d.rectangle([5, 2, 27, 22], fill=BLUE); d.polygon([(16, 5), (7, 19), (25, 19)], fill=WHITE); peds_tri(d)
d.rectangle([11, 17, 21, 17], fill=BLK); add('paso_peatones', outline(im))
im, d = new(); post(d, 21); d.rectangle([5, 2, 27, 22], fill=BLUE); d.rectangle([7, 4, 25, 20], outline=WHITE)
text(d, 'P', 13, 7, WHITE); d.rectangle([13, 7, 15, 17], fill=WHITE); d.rectangle([13, 7, 19, 8], fill=WHITE); d.rectangle([18, 7, 19, 12], fill=WHITE); d.rectangle([13, 11, 19, 12], fill=WHITE)
add('aparcamiento', outline(im))

# ---------------- sheet + meta
cells = []
for name, frs in sprites.items():
    cells.append((name, frs))
COLS = 8; idx = 0; meta = {}
total = sum(len(f) for _, f in cells); rows = math.ceil(total / COLS)
sheet = Image.new('RGBA', (COLS * S, rows * S), (0, 0, 0, 0))
for name, frs in cells:
    if idx % COLS + len(frs) > COLS: idx += COLS - idx % COLS
    meta[name] = [idx % COLS, idx // COLS, len(frs)]
    for k, f in enumerate(frs): sheet.paste(f, ((idx % COLS + k) * S, (idx // COLS) * S));
    idx += len(frs)
rows = idx // COLS + (1 if idx % COLS else 0); sheet = sheet.crop((0, 0, COLS * S, rows * S))
sheet.save('sprites/senales.png'); json.dump(meta, open('sprites/senales.json', 'w'))

# preview with labels
LAB = {'obras': 'Obras', 'estrechamiento': 'Estrechamiento', 'peligro_obra': 'Peligro', 'semaforo_aviso': 'Semáforo (aviso)', 'vel40_obra': 'Vel. 40 obra',
       'vel20_obra': 'Vel. 20 obra', 'desvio': 'Desvío', 'panel_direccional': 'Panel direcc.', 'cono': 'Cono', 'hito': 'Hito', 'valla_obra': 'Valla obra',
       'baliza_luminosa': 'Baliza lumin.', 'valla_peatonal': 'Valla peatonal', 'flecha_luminosa': 'Flecha luminosa', 'semaforo_portatil': 'Semáf. portátil',
       'semaforo': 'Semáforo', 'paleta_stop': 'Paleta STOP', 'paleta_verde': 'Paleta verde', 'stop': 'STOP', 'ceda_paso': 'Ceda el paso',
       'direccion_prohibida': 'Dirección prohib.', 'prohibido_paso': 'Circul. prohib.', 'prohibido_estacionar': 'Prohib. estacionar',
       'prohibido_parar': 'Prohib. parar', 'velocidad_30': 'Velocidad 30', 'velocidad_50': 'Velocidad 50', 'sentido_obligatorio': 'Sentido oblig.',
       'paso_peatones': 'Paso peatones', 'aparcamiento': 'Aparcamiento'}
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception:
    F = FB = ImageFont.load_default()
Z = 3; cw = 126; chh = 124
groups = [('Obras y circunstanciales', [k for k in sprites if k in list(sprites)[:18]]), ('Permanentes', [k for k in sprites if k in list(sprites)[18:]])]
H_ = 0; perrow = 8
for _, ks in groups: H_ += 34 + math.ceil(len(ks) / perrow) * chh
prev = Image.new('RGB', (perrow * cw + 20, H_ + 16), (226, 230, 216)); d = ImageDraw.Draw(prev); y = 8
for title, ks in groups:
    d.text((12, y), title, fill=(30, 30, 50), font=FB); y += 30
    for i, k in enumerate(ks):
        x = 10 + (i % perrow) * cw; yy = y + (i // perrow) * chh
        frs = sprites[k]
        big = frs[0].resize((S * Z, S * Z), Image.NEAREST); prev.paste(big, (x + 15, yy), big)
        lab = LAB[k] + (' *' if len(frs) > 1 else '')
        tw = d.textlength(lab, font=F); d.text((x + (cw - tw) / 2, yy + S * Z + 4), lab, fill=(40, 40, 60), font=F)
    y += math.ceil(len(ks) / perrow) * chh + 4
d.text((12, H_ - 6), '* animada (luces)', fill=(60, 60, 80), font=F)
prev = prev.crop((0, 0, prev.width, H_ + 12)) if False else prev
prev.save('build/senales_preview.png'); print('ok', len(sprites), sheet.size)
