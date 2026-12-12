"""Police van (atestados), municipal tow truck, ground decals."""
from PIL import Image, ImageDraw, ImageFont
import random, math

OUT = (24, 22, 36, 255)


def outline(img):
    w, h = img.size; px = img.load(); o = img.copy(); po = o.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 255 and px[nx, ny][:3] != OUT[:3]:
                        po[x, y] = OUT; break
    return o


def C(t, a=255): return tuple(t[:3]) + (a,)
def dk(c, f=.78): return tuple(int(v * f) for v in c[:3]) + (255,)
def lt(c, f=1.1): return tuple(min(255, int(v * f + 14)) for v in c[:3]) + (255,)


class Pen:
    def __init__(s, img): s.d = ImageDraw.Draw(img)
    def r(s, x0, y0, x1, y1, c):
        if x1 >= x0 and y1 >= y0: s.d.rectangle([x0, y0, x1, y1], fill=c)
    def p(s, x, y, c): s.d.point((x, y), fill=c)

WHITE = C((244, 244, 248)); SHADE = C((200, 202, 212)); BLUE = C((40, 78, 196)); BLUE_ON = C((175, 228, 255))
GLASS = C((92, 140, 186)); GL2 = C((170, 210, 236)); TYRE = C((30, 30, 34)); HUB = C((150, 150, 160))
AMBER = C((220, 130, 20)); AMBER_ON = C((255, 214, 90)); GREY = C((120, 124, 134)); DGREY = C((76, 78, 88))
V = 64
LM = 'b'
def LON(): return C((255, 72, 72)) if LM == 'ra' else BLUE_ON
def LOFF(): return C((176, 28, 32)) if LM == 'ra' else BLUE


def checker_v(g, x, y0, y1):
    for y in range(y0, y1 + 1): g.p(x, y, BLUE if (y // 2) % 2 == 0 else WHITE)


def van(view, f):
    img = Image.new('RGBA', (V, V), (0, 0, 0, 0)); g = Pen(img)
    if view in ('down', 'up'):
        x0, x1 = 21, 42
        for wy in (12, 44): g.r(x0 - 1, wy, x0, wy + 6, TYRE); g.r(x1, wy, x1 + 1, wy + 6, TYRE)
        g.r(x0, 4, x1, 59, WHITE); g.r(x0 + 1, 3, x1 - 1, 60, WHITE)
        checker_v(g, x0, 6, 56); checker_v(g, x1, 6, 56)
        if view == 'down':      # front at the bottom
            g.r(x0 + 2, 5, x1 - 2, 42, lt(WHITE)); g.r(x0 + 3, 8, x1 - 3, 9, SHADE); g.r(x0 + 3, 20, x1 - 3, 21, SHADE); g.r(x0 + 3, 32, x1 - 3, 33, SHADE)
            g.r(x0 + 6, 13, x1 - 6, 16, SHADE)                             # roof vent
            g.r(x0 + 2, 39, x1 - 2, 41, C((60, 60, 70)))                  # lightbar
            g.r(x0 + 3, 39, x0 + 9, 40, LON() if f == 0 else LOFF()); g.r(x1 - 9, 39, x1 - 3, 40, BLUE_ON if f == 1 else BLUE)
            g.r(x0 + 2, 43, x1 - 2, 50, GLASS); g.r(x0 + 4, 44, x0 + 9, 44, GL2); g.r(x0 + 4, 45, x0 + 6, 45, GL2)
            g.r(x0 + 1, 51, x1 - 1, 54, WHITE); g.r(x0 + 4, 52, x1 - 4, 52, BLUE)
            g.r(x0, 55, x1, 60, SHADE); g.r(x0 + 2, 56, x0 + 5, 57, C((255, 246, 190))); g.r(x1 - 5, 56, x1 - 2, 57, C((255, 246, 190)))
            g.r(x0 + 8, 57, x1 - 8, 58, DGREY); g.r(x0 + 1, 60, x1 - 1, 61, GREY)
            g.r(x0 - 2, 44, x0 - 1, 45, WHITE); g.r(x1 + 1, 44, x1 + 2, 45, WHITE)
        else:
            g.r(x0 + 1, 4, x1 - 1, 8, WHITE); g.r(x0 + 4, 6, x1 - 4, 6, BLUE)
            g.r(x0 + 2, 9, x1 - 2, 15, GLASS); g.r(x0 + 4, 10, x0 + 9, 10, GL2)
            g.r(x0 + 2, 16, x1 - 2, 18, C((60, 60, 70)))
            g.r(x0 + 3, 16, x0 + 9, 17, LON() if f == 0 else LOFF()); g.r(x1 - 9, 16, x1 - 3, 17, BLUE_ON if f == 1 else BLUE)
            g.r(x0 + 2, 19, x1 - 2, 53, lt(WHITE)); g.r(x0 + 3, 28, x1 - 3, 29, SHADE); g.r(x0 + 3, 40, x1 - 3, 41, SHADE)
            g.r(x0 + 6, 32, x1 - 6, 36, SHADE)
            g.r(x0, 54, x1, 60, SHADE); g.r(31, 54, 32, 60, DGREY)                 # rear doors
            g.r(x0 + 1, 55, x0 + 3, 58, C((220, 40, 40))); g.r(x1 - 3, 55, x1 - 1, 58, C((220, 40, 40)))
            g.r(x0 + 5, 56, x0 + 9, 57, GLASS); g.r(x1 - 9, 56, x1 - 5, 57, GLASS)
            g.r(x0 + 1, 61, x1 - 1, 61, GREY)
            g.r(x0 - 2, 12, x0 - 1, 13, WHITE); g.r(x1 + 1, 12, x1 + 2, 13, WHITE)
    else:                       # side, facing right
        g.r(4, 12, 46, 45, WHITE); g.r(5, 11, 45, 11, WHITE)          # box
        g.r(5, 12, 45, 15, lt(WHITE))                                  # visible roof
        g.r(46, 18, 58, 45, WHITE); g.r(47, 17, 54, 17, WHITE)        # cab
        g.r(48, 19, 54, 27, GLASS); g.r(55, 22, 57, 28, GLASS); g.r(49, 20, 51, 20, GL2)
        g.r(58, 29, 59, 45, WHITE); g.r(58, 33, 59, 34, C((255, 246, 190)))
        g.r(4, 18, 9, 26, GLASS); g.r(36, 18, 44, 26, GLASS); g.r(37, 19, 39, 19, GL2)     # side windows
        for x in range(4, 60):
            if x < 47 or x > 46:
                g.p(x, 32, BLUE if (x // 3) % 2 == 0 else WHITE); g.p(x, 33, BLUE if (x // 3) % 2 == 0 else WHITE)
                g.p(x, 34, WHITE if (x // 3) % 2 == 0 else BLUE); g.p(x, 35, WHITE if (x // 3) % 2 == 0 else BLUE)
        g.r(4, 39, 59, 45, SHADE); g.r(45, 18, 45, 44, SHADE); g.r(30, 17, 30, 38, SHADE)
        g.r(4, 30, 5, 31, C((220, 40, 40)))
        g.r(46, 9, 56, 11, C((60, 60, 70))); g.r(46, 9, 50, 10, LON() if f == 0 else LOFF()); g.r(52, 9, 56, 10, BLUE_ON if f == 1 else BLUE)
        for wx in (10, 44):
            g.r(wx, 42, wx + 7, 49, TYRE); g.r(wx + 2, 44, wx + 5, 47, HUB)
    return outline(img)


def grua(view, f):
    img = Image.new('RGBA', (V, V), (0, 0, 0, 0)); g = Pen(img)
    if view in ('down', 'up'):
        x0, x1 = 21, 42
        cab = (40, 59) if view == 'down' else (4, 23)
        bed = (5, 39) if view == 'down' else (24, 58)
        for wy in ((10, 30, 50) if view == 'down' else (8, 32, 50)):
            g.r(x0 - 1, wy, x0, wy + 5, TYRE); g.r(x1, wy, x1 + 1, wy + 5, TYRE)
        g.r(x0 + 1, bed[0], x1 - 1, bed[1], GREY); g.r(x0 + 1, bed[0], x0 + 1, bed[1], DGREY); g.r(x1 - 1, bed[0], x1 - 1, bed[1], DGREY)
        for y in range(bed[0] + 2, bed[1], 4): g.r(x0 + 2, y, x1 - 2, y, DGREY)
        g.r(30, bed[0] + 2, 33, bed[1] - 2, AMBER)                                    # boom
        g.r(31, bed[0] + 3, 32, bed[1] - 3, AMBER_ON)
        hy = bed[0] + 1 if view == 'down' else bed[1] - 2
        g.r(29, hy - 1, 34, hy + 1, DGREY); g.p(31, hy, C((200, 200, 210)))         # hook
        g.r(x0, cab[0], x1, cab[1], WHITE); g.r(x0 + 1, cab[0] - 1, x1 - 1, cab[1] + 1, WHITE)
        checker_v(g, x0, cab[0], cab[1]); checker_v(g, x1, cab[0], cab[1])
        if view == 'down':
            g.r(x0 + 2, cab[0], x1 - 2, cab[0] + 2, C((60, 60, 70)))
            g.r(x0 + 3, cab[0], x0 + 9, cab[0] + 1, AMBER_ON if f == 0 else AMBER); g.r(x1 - 9, cab[0], x1 - 3, cab[0] + 1, AMBER_ON if f == 1 else AMBER)
            g.r(x0 + 2, cab[0] + 3, x1 - 2, cab[0] + 7, lt(WHITE))
            g.r(x0 + 2, cab[0] + 8, x1 - 2, cab[0] + 12, GLASS); g.r(x0 + 4, cab[0] + 9, x0 + 8, cab[0] + 9, GL2)
            g.r(x0, cab[1] - 5, x1, cab[1] + 1, SHADE); g.r(x0 + 2, cab[1] - 4, x0 + 5, cab[1] - 3, C((255, 246, 190))); g.r(x1 - 5, cab[1] - 4, x1 - 2, cab[1] - 3, C((255, 246, 190)))
            g.r(x0 + 8, cab[1] - 3, x1 - 8, cab[1] - 2, DGREY); g.r(x0 + 4, cab[1] - 6, x1 - 4, cab[1] - 6, BLUE)
        else:
            g.r(x0 + 2, cab[0], x1 - 2, cab[0] + 4, WHITE); g.r(x0 + 4, cab[0] + 2, x1 - 4, cab[0] + 2, BLUE)
            g.r(x0 + 2, cab[0] + 5, x1 - 2, cab[0] + 10, GLASS); g.r(x0 + 4, cab[0] + 6, x0 + 8, cab[0] + 6, GL2)
            g.r(x0 + 2, cab[0] + 11, x1 - 2, cab[1] - 3, lt(WHITE))
            g.r(x0 + 2, cab[1] - 2, x1 - 2, cab[1], C((60, 60, 70)))
            g.r(x0 + 3, cab[1] - 2, x0 + 9, cab[1] - 1, AMBER_ON if f == 0 else AMBER); g.r(x1 - 9, cab[1] - 2, x1 - 3, cab[1] - 1, AMBER_ON if f == 1 else AMBER)
            g.r(x0 + 1, bed[1] - 1, x0 + 3, bed[1], C((220, 40, 40))); g.r(x1 - 3, bed[1] - 1, x1 - 1, bed[1], C((220, 40, 40)))
    else:
        # chassis + bed
        g.r(4, 36, 44, 40, GREY); g.r(4, 36, 44, 36, lt(GREY)); g.r(4, 41, 44, 42, DGREY)
        g.r(3, 41, 6, 43, DGREY); g.r(3, 38, 4, 39, C((220, 40, 40)))
        # crane boom rising backwards, cable and hook
        g.d.polygon([(34, 36), (38, 36), (14, 14), (11, 15)], fill=AMBER)
        g.d.line([(36, 35), (13, 15)], fill=AMBER_ON)
        g.r(30, 28, 39, 35, DGREY); g.r(31, 29, 38, 30, GREY)
        g.d.line([(12, 15), (8, 15)], fill=DGREY); g.d.line([(8, 15), (8, 30)], fill=C((60, 60, 66)))
        g.r(6, 30, 10, 31, DGREY); g.p(6, 32, DGREY); g.p(10, 32, DGREY)
        # cab
        g.r(44, 20, 58, 44, WHITE); g.r(45, 19, 55, 19, WHITE)
        g.r(46, 21, 54, 29, GLASS); g.r(55, 24, 57, 30, GLASS); g.r(47, 22, 49, 22, GL2)
        for x in range(44, 59):
            g.p(x, 34, BLUE if (x // 3) % 2 == 0 else WHITE); g.p(x, 35, WHITE if (x // 3) % 2 == 0 else BLUE)
        g.r(44, 39, 58, 44, SHADE); g.r(57, 36, 58, 37, C((255, 246, 190)))
        g.r(45, 16, 55, 18, C((60, 60, 70))); g.r(45, 16, 49, 17, AMBER_ON if f == 0 else AMBER); g.r(51, 16, 55, 17, AMBER_ON if f == 1 else AMBER)
        for wx in (8, 22, 46):
            g.r(wx, 41, wx + 7, 48, TYRE); g.r(wx + 2, 43, wx + 5, 46, HUB)
    return outline(img)


for name, fn in (('furgon_atestados', van), ('grua', grua)):
    sh = Image.new('RGBA', (3 * V, 3 * V), (0, 0, 0, 0))
    for r, v in enumerate(('down', 'up', 'side')):
        for f in range(3): sh.paste(fn(v, f), (f * V, r * V))
    sh.save(f'sprites/coche_{name}.png')
    if name == 'furgon_atestados':
        LM = 'ra'; sh2 = Image.new('RGBA', (3 * V, 3 * V), (0, 0, 0, 0))
        for r, v in enumerate(('down', 'up', 'side')):
            for f in range(3): sh2.paste(fn(v, f), (f * V, r * V))
        sh2.save('sprites/coche_furgon_atestados_ra.png'); LM = 'b'

# ---------------------------------------------------------------- decals 32x32
S = 32


def blob(seed, n, rx, ry, cxy=(16, 16)):
    rnd = random.Random(seed); m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    for i in range(n):
        a = rnd.random() * 6.28; r = rnd.random() * min(rx, ry) * .6
        x = cxy[0] + math.cos(a) * r * rx / max(rx, ry); y = cxy[1] + math.sin(a) * r * ry / max(rx, ry)
        ex = rx * (.35 + rnd.random() * .45); ey = ry * (.35 + rnd.random() * .45)
        d.ellipse([x - ex, y - ey, x + ex, y + ey], fill=255)
    return m


def paint(mask, base, edge, alpha, extra=None):
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); px = img.load(); mp = mask.load()
    for y in range(S):
        for x in range(S):
            if mp[x, y]:
                inner = all(0 <= x + dx < S and 0 <= y + dy < S and mp[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                px[x, y] = (edge if not inner else base)[:3] + (alpha,)
    if extra: extra(img, mask)
    return img

SIZES = [(5, 4, 1), (9, 6, 6), (13, 9, 11)]
rows = {}
# charcos: 3 sizes x (normal, ripple)
ch = []
for i, (rx, ry, n) in enumerate(SIZES):
    m = blob(10 + i, max(3, n), rx, ry)
    for f in range(2):
        def ex(img, mask, f=f, rx=rx, ry=ry):
            d = ImageDraw.Draw(img); mp = mask.load()
            for (x, y) in ((16 - rx // 2, 16 - ry // 2), (16 - rx // 2 + 1, 16 - ry // 2)):
                if mp[x, y]: d.point((x, y), fill=(236, 248, 255, 230))
            if f == 1 and rx > 6:
                d.ellipse([16 - rx // 3, 16 - ry // 4, 16 + rx // 3, 16 + ry // 4], outline=(200, 230, 250, 200))
        ch.append(paint(m, (110, 160, 214), (80, 124, 182), 190, ex))
rows['charco'] = ch
# manchas de aceite
rows['mancha'] = [paint(blob(30 + i, max(3, n), rx, ry), (48, 42, 40), (70, 62, 56), 200,
                        lambda img, mask: ImageDraw.Draw(img).point((14, 14), fill=(110, 104, 110, 200))) for i, (rx, ry, n) in enumerate(SIZES)]
# sangre: gotas, mancha pequeña, charco
def drops(seed):
    rnd = random.Random(seed); m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    for i in range(7):
        x, y = 8 + rnd.random() * 16, 8 + rnd.random() * 16; r = 1 + rnd.random() * 1.6
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return m
sg = [paint(drops(51), (176, 24, 34), (120, 14, 22), 225)]
for i, (rx, ry, n) in enumerate(SIZES[1:]):
    m = blob(60 + i, n, rx, ry)
    def ex(img, mask):
        d = ImageDraw.Draw(img); d.point((13, 13), fill=(226, 90, 96, 225)); d.point((14, 13), fill=(226, 90, 96, 225))
    sg.append(paint(m, (176, 24, 34), (120, 14, 22), 225, ex))
rows['sangre'] = sg
# gasolina: charco con brillo irisado
gs = []
for i, (rx, ry, n) in enumerate(SIZES):
    m = blob(80 + i, max(3, n), rx, ry)
    def ex(img, mask, rx=rx, ry=ry):
        tmp = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
        cols = [(206, 130, 220, 220), (120, 214, 180, 220), (240, 220, 110, 220)]
        for k, c in enumerate(cols):
            ex_, ey_ = rx * (0.75 - k * 0.2), ry * (0.65 - k * 0.18)
            if ex_ < 1.5: continue
            d.arc([16 - ex_ - k, 16 - ey_, 16 + ex_ - k, 16 + ey_], 200, 340, fill=c)
        img.alpha_composite(Image.composite(tmp, Image.new('RGBA', (S, S), (0, 0, 0, 0)), mask))
    gs.append(paint(m, (84, 90, 116), (62, 66, 90), 190, ex))
rows['gasolina'] = gs
dec = Image.new('RGBA', (6 * S, 4 * S), (0, 0, 0, 0))
for r, k in enumerate(('charco', 'mancha', 'sangre', 'gasolina')):
    for c, im in enumerate(rows[k]): dec.paste(im, (c * S, r * S))
dec.save('sprites/suelo.png')

# ---------------------------------------------------------------- preview
try:
    FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception:
    FB = ImageFont.load_default()
Z = 3; bg = (214, 212, 204); road = (128, 130, 140)
prev = Image.new('RGB', (1260, 1010), bg); d = ImageDraw.Draw(prev)
def put(img, x, y, title, z=Z, back=None):
    d.text((x, y), title, fill=(30, 30, 50), font=FB)
    big = img.resize((img.width * z, img.height * z), Image.NEAREST)
    if back: d.rectangle([x, y + 24, x + big.width, y + 24 + big.height], fill=back)
    prev.paste(big, (x, y + 24), big)
put(Image.open('sprites/coche_furgon_atestados.png'), 20, 10, 'Furgón de atestados', 2)
put(Image.open('sprites/coche_grua.png'), 330, 10, 'Grúa municipal', 2)
labels = ['Charcos (3 tamaños × reflejo)', 'Manchas de aceite', 'Sangre', 'Gasolina']
for r, k in enumerate(('charco', 'mancha', 'sangre', 'gasolina')):
    strip = dec.crop((0, r * S, 6 * S if k == 'charco' else 3 * S, (r + 1) * S))
    put(strip, 660 if r % 2 == 0 else 660, 10 + r * 130, labels[r], Z, road)
prev = prev.crop((0, 0, 1260, 545))
prev.save('build/sprites_nuevos_preview.png'); print('ok')
