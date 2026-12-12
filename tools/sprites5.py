"""Police motorbikes (with/without rider, blue or red+blue lights) and inventory icons."""
from PIL import Image, ImageDraw, ImageFont
import json

OUT = (24, 22, 36, 255)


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


class Pen:
    def __init__(s, img): s.d = ImageDraw.Draw(img)
    def r(s, x0, y0, x1, y1, c):
        if x1 >= x0 and y1 >= y0: s.d.rectangle([x0, y0, x1, y1], fill=c)
    def p(s, x, y, c): s.d.point((x, y), fill=c)

W_ = (244, 244, 248, 255); SH = (200, 202, 212, 255); BL = (40, 78, 196, 255); TY = (30, 30, 34, 255); HUB = (150, 150, 160, 255)
GL = (150, 190, 220, 255); SEAT = (40, 40, 46, 255); SKIN = (244, 196, 160, 255); NAVY = (36, 56, 120, 255); NAVYD = (28, 40, 86, 255)
VEST = (232, 236, 40, 255); HEL = (246, 246, 250, 255); VIS = (40, 50, 70, 255); BOOT = (22, 22, 26, 255)
B_ON, B_OFF = (175, 228, 255, 255), (40, 78, 196, 255); R_ON, R_OFF = (255, 72, 72, 255), (176, 28, 32, 255)
V = 48


def lights(mode, f):
    l = (R_ON if f == 0 else R_OFF) if mode == 'ra' else (B_ON if f == 0 else B_OFF)
    r = B_ON if f == 1 else B_OFF
    return l, r


def moto(view, f, rider, mode):
    img = Image.new('RGBA', (V, V), (0, 0, 0, 0)); g = Pen(img); L, R = lights(mode, f)
    if view == 'down':
        g.r(22, 34, 25, 43, TY); g.r(23, 35, 24, 42, (60, 60, 66, 255))                    # front wheel
        g.r(18, 21, 29, 34, W_); g.r(18, 21, 18, 34, SH); g.r(29, 21, 29, 34, SH)       # fairing
        for y in range(22, 34): g.p(18, y, BL if (y // 2) % 2 else W_); g.p(29, y, BL if (y // 2) % 2 else W_)
        g.r(20, 19, 27, 23, GL); g.r(21, 20, 22, 20, (220, 240, 255, 255))               # windscreen
        g.r(22, 30, 25, 31, (255, 246, 190, 255))                                          # headlight
        g.r(14, 25, 33, 26, SEAT); g.r(13, 23, 14, 24, SH); g.r(33, 23, 34, 24, SH)    # handlebar + mirrors
        g.r(16, 32, 17, 33, L); g.r(30, 32, 31, 33, R)                                     # front flashers
        g.r(19, 10, 28, 20, W_); g.r(20, 8, 27, 9, W_)                                     # rear case behind
        g.r(19, 4, 21, 6, L); g.r(26, 4, 28, 6, R); g.r(23, 4, 24, 9, SH)                 # mast lights
        if rider:
            g.r(18, 14, 29, 24, NAVY); g.r(18, 15, 29, 22, VEST); g.r(18, 18, 29, 18, SH)
            g.r(15, 21, 17, 26, NAVY); g.r(30, 21, 32, 26, NAVY); g.r(15, 26, 17, 26, SKIN); g.r(30, 26, 32, 26, SKIN)
            g.r(19, 4, 28, 14, HEL); g.r(20, 3, 27, 3, HEL); g.r(23, 3, 24, 13, BL); g.r(20, 9, 27, 12, VIS); g.r(21, 10, 23, 10, (110, 130, 160, 255))
            g.r(17, 28, 19, 33, NAVYD); g.r(28, 28, 30, 33, NAVYD); g.r(17, 33, 19, 34, BOOT); g.r(28, 33, 30, 34, BOOT)
    elif view == 'up':
        g.r(22, 33, 25, 43, TY); g.r(23, 34, 24, 42, (60, 60, 66, 255))                   # rear wheel
        g.r(17, 26, 30, 36, W_); g.r(17, 26, 17, 36, SH); g.r(30, 26, 30, 36, SH)       # top case
        for x in range(17, 31): g.p(x, 33, BL if (x // 2) % 2 else W_)
        g.r(21, 37, 26, 38, (220, 40, 40, 255))                                            # taillight
        g.r(18, 22, 20, 25, L); g.r(27, 22, 29, 25, R); g.r(23, 21, 24, 26, SH)          # mast lights
        g.r(19, 8, 28, 25, W_); g.r(14, 12, 33, 13, SEAT); g.r(13, 10, 14, 11, SH); g.r(33, 10, 34, 11, SH)
        g.r(20, 5, 27, 8, GL)
        if rider:
            g.r(18, 10, 29, 22, NAVY); g.r(18, 11, 29, 20, VEST); g.r(18, 14, 29, 14, SH); g.r(18, 17, 29, 17, SH)
            g.r(15, 11, 17, 14, NAVY); g.r(30, 11, 32, 14, NAVY)
            g.r(19, 1, 28, 11, HEL); g.r(23, 1, 24, 11, BL)
    else:                                   # side, facing right
        for wx in (6, 31):
            g.d.ellipse([wx, 32, wx + 10, 42], fill=TY); g.d.ellipse([wx + 3, 35, wx + 7, 39], fill=HUB)
        g.r(12, 26, 37, 33, W_); g.r(12, 32, 37, 33, SH)                                  # body
        for x in range(12, 38): g.p(x, 29, BL if (x // 2) % 2 else W_); g.p(x, 30, W_ if (x // 2) % 2 else BL)
        g.r(34, 18, 39, 28, W_); g.r(36, 13, 39, 18, GL); g.r(37, 14, 37, 16, (220, 240, 255, 255))   # front fairing + screen
        g.r(39, 23, 40, 24, (255, 246, 190, 255)); g.r(38, 26, 40, 27, R)
        g.r(18, 24, 30, 26, SEAT)
        g.r(6, 18, 15, 27, W_); g.r(6, 18, 15, 19, SH); g.r(6, 24, 15, 24, BL)             # top case
        g.r(9, 13, 9, 17, SH); g.r(8, 11, 10, 12, L); g.r(5, 25, 6, 26, (220, 40, 40, 255))
        g.r(33, 17, 35, 18, SEAT)
        if rider:
            g.r(22, 22, 29, 25, NAVYD); g.r(27, 25, 29, 31, NAVYD); g.r(27, 31, 31, 32, BOOT)   # leg
            g.r(20, 11, 26, 22, NAVY); g.r(20, 12, 26, 20, VEST); g.r(20, 15, 26, 15, SH)
            g.r(25, 14, 33, 16, NAVY); g.r(33, 15, 34, 16, SKIN)                               # arm to handlebar
            g.r(19, 2, 27, 11, HEL); g.r(20, 1, 26, 1, HEL); g.r(19, 4, 26, 4, BL); g.r(25, 6, 28, 9, VIS)
    return outline(img)


for rider, nm in ((True, 'moto_policia'), (False, 'moto_policia_aparcada')):
    for mode, suf in (('b', ''), ('ra', '_ra')):
        sh = Image.new('RGBA', (3 * V, 3 * V), (0, 0, 0, 0))
        for r, v in enumerate(('down', 'up', 'side')):
            for f in range(3): sh.paste(moto(v, f, rider, mode), (f * V, r * V))
        sh.save(f'sprites/coche_{nm}{suf}.png')

# ---------------------------------------------------------------- inventory icons (24x24)
I = 24
ICONS = ['casco', 'chaleco_reflectante', 'chaleco_antibalas', 'escudo', 'defensa', 'linterna', 'grilletes', 'radio', 'silbato',
         'libreta', 'botiquin', 'alcoholimetro', 'cinta', 'guantes', 'gorra', 'caja', 'lector']


def icon(k):
    im = Image.new('RGBA', (I, I), (0, 0, 0, 0)); g = Pen(im); d = g.d
    if k == 'casco':
        d.ellipse([4, 4, 20, 20], fill=HEL); g.r(4, 13, 20, 18, HEL); g.r(11, 4, 12, 17, BL); g.r(5, 12, 19, 14, VIS); g.r(7, 12, 10, 12, (110, 130, 160, 255)); g.r(4, 18, 20, 19, SH)
    elif k in ('chaleco_reflectante', 'chaleco_antibalas'):
        c = VEST if k == 'chaleco_reflectante' else (44, 48, 64, 255)
        d.polygon([(6, 3), (10, 3), (12, 7), (14, 3), (18, 3), (21, 8), (20, 21), (4, 21), (3, 8)], fill=c)
        if k == 'chaleco_reflectante': g.r(4, 12, 20, 13, (206, 206, 214, 255)); g.r(4, 16, 20, 17, (206, 206, 214, 255))
        else: g.r(5, 11, 19, 13, (236, 236, 240, 255)); g.r(6, 6, 8, 8, (250, 210, 60, 255))
        g.r(11, 8, 12, 21, (0, 0, 0, 0)) if False else None
    elif k == 'escudo':
        g.r(5, 2, 18, 22, (90, 110, 140, 255)); g.r(6, 3, 17, 21, (176, 206, 234, 255)); g.r(6, 9, 17, 10, W_); g.r(7, 4, 9, 4, (236, 246, 255, 255))
    elif k == 'defensa':
        d.line([(5, 19), (18, 5)], fill=(30, 30, 34, 255), width=3); d.line([(6, 14), (9, 17)], fill=(30, 30, 34, 255), width=2); g.r(4, 18, 6, 20, (60, 60, 66, 255))
    elif k == 'linterna':
        g.r(3, 10, 13, 14, (40, 40, 46, 255)); g.r(13, 9, 16, 15, (70, 70, 80, 255)); d.polygon([(17, 9), (22, 5), (22, 19), (17, 15)], fill=(255, 240, 140, 255)); g.r(6, 11, 7, 11, (120, 120, 130, 255))
    elif k == 'grilletes':
        for cx in (8, 16): d.ellipse([cx - 5, 9, cx + 5, 19], outline=(170, 174, 186, 255), width=2)
        g.r(10, 6, 14, 7, (170, 174, 186, 255)); g.r(11, 7, 13, 9, (130, 134, 146, 255))
    elif k == 'radio':
        g.r(7, 6, 17, 21, (40, 40, 46, 255)); g.r(14, 1, 15, 6, (60, 60, 66, 255)); g.r(9, 8, 15, 12, (110, 180, 140, 255)); g.r(9, 14, 15, 19, (70, 70, 80, 255))
        for y in (15, 17): g.r(9, y, 15, y, (40, 40, 46, 255))
    elif k == 'silbato':
        d.ellipse([3, 9, 13, 19], fill=(170, 174, 186, 255)); g.r(11, 10, 21, 14, (170, 174, 186, 255)); g.r(6, 12, 8, 14, (60, 60, 66, 255)); d.line([(3, 6), (8, 10)], fill=(200, 60, 60, 255))
    elif k == 'libreta':
        g.r(5, 3, 19, 21, (30, 60, 140, 255)); g.r(7, 5, 19, 20, W_); for_ = [g.r(9, y, 17, y, (150, 160, 180, 255)) for y in (8, 11, 14, 17)]; g.r(5, 3, 6, 21, (20, 40, 100, 255))
    elif k == 'botiquin':
        g.r(3, 7, 20, 20, W_); g.r(8, 4, 15, 7, (120, 120, 130, 255)); g.r(10, 9, 13, 18, (220, 40, 40, 255)); g.r(7, 12, 16, 15, (220, 40, 40, 255))
    elif k == 'alcoholimetro':
        g.r(8, 4, 16, 21, (240, 240, 244, 255)); g.r(10, 6, 14, 10, (80, 160, 120, 255)); g.r(11, 1, 13, 4, (130, 180, 220, 255)); g.r(10, 13, 11, 14, (220, 40, 40, 255)); g.r(13, 13, 14, 14, (40, 160, 80, 255))
    elif k == 'cinta':
        d.ellipse([3, 5, 17, 19], fill=W_); d.ellipse([7, 9, 13, 15], fill=(120, 120, 130, 255))
        for a in range(0, 360, 45):
            pass
        g.r(4, 10, 16, 11, (220, 40, 40, 255)); g.r(4, 14, 16, 15, (220, 40, 40, 255))
        for x in range(14, 23): g.p(x, 18 + (x % 2), (220, 40, 40, 255) if (x // 2) % 2 else W_)
    elif k == 'guantes':
        g.r(5, 9, 11, 20, (40, 40, 46, 255)); g.r(5, 5, 6, 10, (40, 40, 46, 255)); g.r(8, 4, 9, 10, (40, 40, 46, 255)); g.r(11, 6, 12, 12, (40, 40, 46, 255))
        g.r(13, 9, 19, 20, (60, 60, 66, 255)); g.r(13, 5, 14, 10, (60, 60, 66, 255)); g.r(16, 4, 17, 10, (60, 60, 66, 255)); g.r(19, 6, 20, 12, (60, 60, 66, 255))
    elif k == 'gorra':
        g.r(3, 6, 20, 14, NAVY); g.r(4, 5, 19, 5, NAVY)
        for x in range(3, 21): g.p(x, 14, W_ if x % 2 else BL)
        g.r(5, 15, 18, 17, (18, 18, 24, 255)); g.r(11, 8, 12, 9, VEST)
    elif k == 'caja':
        g.r(3, 8, 20, 20, (196, 150, 96, 255)); g.r(3, 8, 20, 10, (226, 186, 130, 255)); g.r(10, 8, 13, 20, (160, 116, 70, 255)); g.r(10, 4, 13, 8, (250, 220, 90, 255))
    elif k == 'lector':
        g.r(7, 9, 16, 21, (60, 64, 74, 255)); g.r(8, 10, 15, 14, (120, 210, 170, 255)); g.r(9, 11, 12, 11, (210, 250, 230, 255))
        g.r(9, 16, 10, 17, (220, 60, 60, 255)); g.r(13, 16, 14, 17, (60, 180, 90, 255)); g.r(10, 19, 13, 20, (40, 40, 46, 255))
        d.ellipse([6, 1, 17, 9], outline=(170, 174, 186, 255), width=2); g.r(10, 7, 13, 9, (60, 64, 74, 255))
    return outline(im)

sheet = Image.new('RGBA', (len(ICONS) * I, I), (0, 0, 0, 0))
for i, k in enumerate(ICONS): sheet.paste(icon(k), (i * I, 0))
sheet.save('sprites/iconos.png'); json.dump(ICONS, open('sprites/iconos.json', 'w'))

# ---------------------------------------------------------------- preview
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception:
    F = FB = ImageFont.load_default()
prev = Image.new('RGB', (1240, 980), (226, 230, 216)); d = ImageDraw.Draw(prev)
def put(im, x, y, z):
    big = im.resize((im.width * z, im.height * z), Image.NEAREST); prev.paste(big, (x, y), big)
d.text((14, 8), 'Moto policial (con agente / aparcada) · rotativos azules y rojos+azules', fill=(30, 30, 50), font=FB)
x = 14
for nm in ('moto_policia', 'moto_policia_ra', 'moto_policia_aparcada', 'moto_policia_aparcada_ra'):
    put(Image.open(f'sprites/coche_{nm}.png'), x, 34, 2); x += 2 * V * 2 + 14
d.text((14, 340), 'Rotativos rojos y azules', fill=(30, 30, 50), font=FB)
put(Image.open('sprites/coche_policia_ra.png'), 14, 366, 2); put(Image.open('sprites/coche_furgon_atestados_ra.png'), 220, 366, 2)
d.text((520 + 60, 340), 'Equipo visible en el agente', fill=(30, 30, 50), font=FB)
put(Image.open('eq_test.png').crop((0, 0, 1728, 96)).resize((864, 48), Image.NEAREST), 520, 372, 1) if False else None
eq = Image.open('eq_test.png'); eqs = eq.crop((0, 0, eq.width, eq.height // 2)); eqs = eqs.resize((eqs.width * 2 // 5, eqs.height * 2 // 5), Image.NEAREST)
prev.paste(eqs, (580, 370))
labs = ['Base', 'Reflectante', 'Antibalas', 'Casco', 'Escudo', 'Todo']
for i, l in enumerate(labs): d.text((580 + i * eqs.width // 6 + 6, 370 + eqs.height + 4), l, fill=(40, 40, 60), font=F)
d.text((14, 770), 'Iconos de inventario', fill=(30, 30, 50), font=FB)
NAMES = ['Casco', 'Chaleco refl.', 'Chaleco antib.', 'Escudo', 'Defensa', 'Linterna', 'Grilletes', 'Radio', 'Silbato', 'Libreta', 'Botiquín', 'Alcoholímetro', 'Cinta', 'Guantes', 'Gorra', 'Caja', 'Lector chip']
for i, k in enumerate(ICONS):
    xx = 14 + (i % 8) * 150; yy = 798 + (i // 8) * 86
    put(icon(k), xx + 40, yy, 3); tw = d.textlength(NAMES[i], font=F); d.text((xx + 76 - tw / 2, yy + 72), NAMES[i], fill=(40, 40, 60), font=F)
prev.save('build/moto_inventario_preview.png'); print('ok')
