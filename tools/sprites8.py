"""Street bins and public-way occupation (works) sprites, 32x32, + meta json."""
from PIL import Image, ImageDraw
import json, math, random

OUT = (24, 22, 36, 255); S = 32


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


def C(t, a=255): return tuple(t[:3]) + (a,)
def dk(c, f=.75): return tuple(int(v * f) for v in c[:3]) + (255,)
def lt(c, f=1.15): return tuple(min(255, int(v * f + 14)) for v in c[:3]) + (255,)
def new(): im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
WHITE = C((246, 246, 246)); GREY = C((150, 154, 164)); DGREY = C((84, 86, 96)); BLK = C((30, 30, 34))
YEL = C((246, 200, 40)); ORA = C((240, 120, 30)); RED = C((214, 40, 40)); GREEN = C((48, 150, 78))
sprites = {}


def bin_(col, lid_col=None, label=None):
    im, d = new(); col = C(col); lid = C(lid_col) if lid_col else dk(col, .8)
    d.rectangle([7, 11, 24, 27], fill=col); d.rectangle([7, 11, 8, 27], fill=lt(col)); d.rectangle([23, 11, 24, 27], fill=dk(col))
    d.rectangle([6, 6, 25, 11], fill=lid); d.rectangle([6, 6, 25, 7], fill=lt(lid)); d.rectangle([14, 4, 17, 6], fill=dk(lid))   # lid seen from above
    d.rectangle([9, 13, 22, 13], fill=dk(col, .85))
    if label: d.rectangle([12, 16, 19, 21], fill=WHITE); d.rectangle([13, 17, 18, 20], fill=C(label))
    d.ellipse([7, 26, 10, 29], fill=BLK); d.ellipse([21, 26, 24, 29], fill=BLK)
    return outline(im)

sprites['cont_gris'] = [bin_((112, 118, 126), (70, 74, 82), (112, 118, 126))]
sprites['cont_amarillo'] = [bin_((240, 196, 36), None, (60, 60, 60))]
sprites['cont_azul'] = [bin_((40, 96, 196), None, (240, 240, 240))]
sprites['cont_marron'] = [bin_((132, 88, 52), None, (90, 160, 70))]
im, d = new()                                    # glass igloo
d.ellipse([5, 8, 26, 29], fill=GREEN); d.ellipse([7, 9, 18, 19], fill=lt(GREEN)); d.ellipse([11, 6, 20, 13], fill=dk(GREEN, .8))
d.rectangle([12, 15, 19, 17], fill=BLK); d.ellipse([19, 8, 24, 13], fill=C((60, 170, 90))); d.rectangle([14, 3, 17, 7], fill=DGREY)
sprites['cont_verde'] = [outline(im)]


def cuba(full=False, lights=None):
    im, d = new(); body = C((236, 168, 36))
    d.polygon([(3, 12), (28, 12), (25, 27), (6, 27)], fill=body)                 # trapezoid skip
    d.polygon([(3, 12), (28, 12), (27, 15), (4, 15)], fill=lt(body))
    d.rectangle([5, 9, 26, 12], fill=dk(body, .55))                             # inside seen from above
    for x in range(6, 26, 4): d.line([(x, 17), (x + 2, 25)], fill=dk(body, .8))
    for i, x in enumerate(range(6, 26, 3)): d.rectangle([x, 22, x + 1, 23], fill=RED if i % 2 else WHITE)   # reflective band
    d.rectangle([2, 13, 3, 16], fill=DGREY); d.rectangle([28, 13, 29, 16], fill=DGREY)                       # lifting lugs
    if full:
        rnd = random.Random(3)
        for _ in range(26):
            x, y = rnd.randrange(6, 26), rnd.randrange(5, 12); c = rnd.choice([(150, 140, 130), (180, 110, 80), (120, 120, 126), (210, 200, 180)])
            d.rectangle([x, y, x + rnd.randrange(1, 4), y + rnd.randrange(1, 3)], fill=C(c))
    if lights is not None:
        for x in (4, 27):
            d.rectangle([x - 1, 7, x + 1, 9], fill=DGREY); d.ellipse([x - 2, 3, x + 2, 7], fill=C((255, 236, 110)) if (lights == (x < 16)) else C((120, 84, 30)))
    return outline(im)
sprites['cuba'] = [cuba()]
sprites['cuba_llena'] = [cuba(True)]
sprites['cuba_balizas'] = [cuba(True, True), cuba(True, False)]
im, d = new()                                    # big bag (saca)
d.rectangle([7, 12, 25, 27], fill=C((236, 236, 230))); d.rectangle([7, 12, 25, 14], fill=C((210, 210, 204)))
for (x, y) in ((7, 10), (24, 10)): d.rectangle([x, y, x + 1, y + 3], fill=C((60, 110, 200)))
for x in range(9, 24, 3): d.line([(x, 15), (x, 26)], fill=C((214, 214, 208)))
rnd = random.Random(7)
for _ in range(14):
    x, y = rnd.randrange(9, 23), rnd.randrange(7, 12); d.rectangle([x, y, x + 2, y + 1], fill=C(rnd.choice([(150, 140, 130), (180, 110, 80), (120, 120, 126)])))
sprites['saca_escombros'] = [outline(im)]


def scaffold(net=True):
    im, d = new(); pipe = C((176, 180, 190)); plank = C((176, 124, 70))
    for x in (2, 29): d.rectangle([x, 0, x + 1, 31], fill=pipe)
    for y in (2, 12, 22): d.rectangle([0, y, 31, y + 2], fill=plank); d.rectangle([0, y + 2, 31, y + 2], fill=dk(plank))
    d.line([(3, 3), (28, 12)], fill=pipe); d.line([(3, 13), (28, 22)], fill=pipe)
    if net:
        n = Image.new('RGBA', (S, S), (0, 0, 0, 0)); nd = ImageDraw.Draw(n)
        nd.rectangle([0, 0, 31, 31], fill=(40, 150, 90, 120))
        for k in range(-32, 32, 4): nd.line([(k, 0), (k + 31, 31)], fill=(30, 120, 70, 150))
        im.alpha_composite(n)
    d.rectangle([0, 28, 31, 31], fill=DGREY)
    return outline(im)
sprites['andamio'] = [scaffold()]


def corridor():
    im, d = new()
    d.rectangle([0, 6, 31, 9], fill=C((200, 200, 204))); d.rectangle([0, 6, 31, 6], fill=WHITE)              # covered roof edge
    d.rectangle([0, 10, 31, 27], fill=C((214, 206, 192)))                                                     # walkway floor
    for x in range(0, 32, 5): d.line([(x, 10), (x, 27)], fill=C((196, 188, 172)))
    for x in range(0, 32, 8):                                                                                # side barriers red/white
        d.rectangle([x, 26, x + 3, 29], fill=RED); d.rectangle([x + 4, 26, x + 7, 29], fill=WHITE)
    for x in (1, 30): d.rectangle([x, 6, x, 29], fill=DGREY)
    d.rectangle([11, 12, 20, 18], fill=C((40, 84, 180))); d.point((15, 13), fill=WHITE); d.line([(15, 14), (15, 16)], fill=WHITE); d.line([(14, 17), (16, 17)], fill=WHITE)
    return outline(im)
sprites['pasillo_obra'] = [corridor()]
im, d = new()                                    # open trench with steel plate walkway
d.rectangle([2, 8, 29, 25], fill=C((120, 92, 64))); d.rectangle([4, 10, 27, 23], fill=C((70, 52, 38)))
d.rectangle([4, 10, 27, 11], fill=C((150, 116, 80)))
d.rectangle([10, 6, 21, 27], fill=C((150, 154, 162))); d.rectangle([10, 6, 21, 7], fill=C((196, 200, 208)))
for y in range(9, 26, 3): d.line([(11, y), (20, y)], fill=C((124, 128, 136)))
for x in (2, 29): d.rectangle([x - 1, 4, x + 1, 29], fill=YEL)
sprites['zanja'] = [outline(im)]
im, d = new()                                    # mesh fence panel on concrete feet
for x in (3, 28): d.rectangle([x - 2, 27, x + 3, 29], fill=C((170, 170, 170))); d.rectangle([x, 8, x + 1, 27], fill=GREY)
d.rectangle([3, 8, 29, 26], outline=GREY)
for x in range(5, 29, 3): d.line([(x, 9), (x, 25)], fill=C((196, 200, 208)))
for y in range(10, 26, 3): d.line([(4, y), (28, y)], fill=C((196, 200, 208)))
d.rectangle([10, 14, 21, 19], fill=C((20, 110, 200))); d.rectangle([11, 15, 20, 15], fill=WHITE); d.rectangle([11, 17, 18, 17], fill=WHITE)
sprites['valla_malla'] = [outline(im)]
im, d = new()                                    # site hut
d.rectangle([3, 6, 28, 12], fill=C((230, 230, 226))); d.rectangle([3, 6, 28, 7], fill=WHITE)
d.rectangle([3, 12, 28, 27], fill=C((236, 236, 232))); d.rectangle([3, 26, 28, 27], fill=DGREY)
d.rectangle([6, 15, 12, 20], fill=C((120, 170, 220))); d.rectangle([19, 14, 25, 27], fill=C((60, 100, 170))); d.point((20, 21), fill=YEL)
for x in range(3, 29, 4): d.line([(x, 12), (x, 25)], fill=C((214, 214, 210)))
sprites['caseta_obra'] = [outline(im)]
im, d = new()                                    # licence placard on a post
d.rectangle([15, 18, 16, 28], fill=GREY); d.rectangle([13, 28, 18, 29], fill=DGREY)
d.rectangle([7, 4, 24, 19], fill=WHITE); d.rectangle([7, 4, 24, 6], fill=C((40, 84, 180)))
for y in (9, 12, 15): d.line([(9, y), (22, y)], fill=C((150, 150, 160)))
d.ellipse([18, 13, 22, 17], fill=C((200, 60, 60)))
sprites['cartel_licencia'] = [outline(im)]

COLS = 8; idx = 0; meta = {}
total = sum(len(v) for v in sprites.values()); rows = math.ceil(total / COLS) + 1
sheet = Image.new('RGBA', (COLS * S, rows * S), (0, 0, 0, 0))
for name, frs in sprites.items():
    if idx % COLS + len(frs) > COLS: idx += COLS - idx % COLS
    meta[name] = [idx % COLS, idx // COLS, len(frs)]
    for k, f in enumerate(frs): sheet.paste(f, ((idx % COLS + k) * S, (idx // COLS) * S))
    idx += len(frs)
rows = idx // COLS + (1 if idx % COLS else 0); sheet = sheet.crop((0, 0, COLS * S, rows * S))
sheet.save('sprites/urbano.png'); json.dump(meta, open('sprites/urbano.json', 'w'))
prev = Image.new('RGBA', (sheet.width * 4, sheet.height * 4), (214, 212, 204, 255)); prev.alpha_composite(sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST)); prev.save('build/urbano_preview.png')
print('ok', meta)
