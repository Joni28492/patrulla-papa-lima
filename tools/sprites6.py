"""Police K9 dog (German shepherd with police harness) + inventory icon."""
from PIL import Image, ImageDraw
import json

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


class Pen:
    def __init__(s, img): s.d = ImageDraw.Draw(img)
    def r(s, x0, y0, x1, y1, c):
        if x1 >= x0 and y1 >= y0: s.d.rectangle([x0, y0, x1, y1], fill=c)
    def p(s, x, y, c): s.d.point((x, y), fill=c)

TAN = (198, 142, 74, 255); TAN2 = (166, 112, 54, 255); BLK = (44, 38, 38, 255); LIGHT = (230, 196, 140, 255)
VEST = (36, 56, 120, 255); BAND = (214, 236, 48, 255); NOSE = (20, 20, 20, 255); EYE = (20, 20, 30, 255); TONG = (230, 110, 120, 255)


def k9(view, anim, f):
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = Pen(img)
    walk = anim in ('walk', 'sniff'); s = [0, 1, 0, -1][f % 4] if walk else 0
    if view == 'side':
        if anim == 'sit':
            # rear on the ground, chest up, head high: alert marking pose
            g.r(9, 19, 18, 26, TAN); g.r(10, 18, 16, 21, BLK)              # haunch + saddle
            g.r(8, 25, 14, 27, TAN2)                                        # rear leg folded
            g.r(15, 14, 21, 24, TAN); g.r(15, 15, 20, 19, VEST); g.r(15, 17, 20, 17, BAND)
            g.r(18, 24, 19, 28, TAN2); g.r(20, 24, 21, 28, TAN)             # front legs straight
            g.r(19, 7, 25, 14, TAN); g.r(25, 10, 28, 13, TAN2); g.p(29, 11, NOSE)
            g.r(19, 4, 20, 7, BLK); g.r(22, 4, 23, 7, BLK)                  # pricked ears
            g.p(23, 9, EYE)
            if f % 2: g.r(25, 13, 26, 14, TONG)
            g.r(5, 23 - (f % 2), 8, 25 - (f % 2), TAN2)                      # tail sweeping
        else:
            lower = 2 if anim == 'sniff' else 0
            g.r(8, 17, 22, 23, TAN); g.r(10, 16, 20, 18, BLK)              # body + black saddle
            g.r(11, 17, 19, 21, VEST); g.r(11, 19, 19, 19, BAND); g.r(14, 17, 15, 17, (240, 240, 244, 255))
            g.r(9, 22, 20, 23, LIGHT)
            for lx, ph in ((9, 1), (11, -1), (19, -1), (21, 1)):
                o = s * ph * (2 if anim == 'run' else 1); g.r(lx + o, 24, lx + 1 + o, 28 - (1 if o < 0 else 0), TAN2 if lx in (11, 19) else TAN)
            hy = 11 + lower + (1 if anim == 'idle' and f else 0)
            g.r(21, hy, 27, hy + 6, TAN); g.r(26, hy + 3, 29, hy + 5, BLK); g.p(30, hy + 3, NOSE)
            g.r(21, hy - 3, 22, hy, BLK); g.r(24, hy - 3, 25, hy, BLK); g.p(24, hy + 2, EYE)
            g.r(4, 15 - (s != 0), 8, 17, TAN2); g.p(3, 14 - (s != 0), TAN2)
            if anim == 'sniff' and f % 2: g.p(31, hy + 5, (200, 200, 210, 255))
    elif view == 'down':
        if anim == 'sit':
            g.r(11, 19, 20, 27, TAN); g.r(12, 20, 19, 24, VEST); g.r(12, 22, 19, 22, BAND)
            g.r(12, 26, 13, 29, TAN2); g.r(18, 26, 19, 29, TAN2)
            g.r(9, 25, 11, 28, TAN); g.r(20, 25, 22, 28, TAN)
        else:
            g.r(13, 19, 18, 25, TAN); g.r(13, 19, 18, 22, VEST); g.r(13, 21, 18, 21, BAND)
            for lx, ph in ((13, 1), (17, -1)):
                o = s * ph; g.r(lx, 25, lx + 1, 28 + o, TAN2)
        g.r(11, 9, 20, 18, TAN); g.r(13, 14, 18, 18, BLK); g.r(14, 16, 17, 17, NOSE)
        g.r(10, 5, 12, 9, BLK); g.r(19, 5, 21, 9, BLK); g.p(11, 6, TAN2); g.p(20, 6, TAN2)
        g.r(13, 11, 13, 12, EYE); g.r(18, 11, 18, 12, EYE)
        if anim == 'sit' and f % 2: g.r(15, 18, 16, 19, TONG)
    else:
        g.r(12, 13, 19, 26, TAN); g.r(13, 14, 18, 23, BLK); g.r(12, 16, 19, 21, VEST); g.r(12, 18, 19, 18, BAND)
        g.r(13, 8, 18, 14, TAN); g.r(12, 6, 13, 9, BLK); g.r(18, 6, 19, 9, BLK)
        for lx, ph in ((12, 1), (18, -1)):
            o = s * ph; g.r(lx, 26, lx + 1, 28 + o, TAN2)
        tx = 15 + (s if walk else (1 if f else -1)); g.r(tx, 26, tx + 1, 30, TAN2)
    return outline(img)

ROWS = [('down', 'idle', 2), ('down', 'walk', 4), ('up', 'idle', 2), ('up', 'walk', 4), ('side', 'idle', 2), ('side', 'walk', 4),
        ('side', 'sit', 2), ('down', 'sit', 2), ('side', 'sniff', 4)]
sh = Image.new('RGBA', (4 * S, len(ROWS) * S), (0, 0, 0, 0))
for r, (v, a, n) in enumerate(ROWS):
    for f in range(n): sh.paste(k9(v, a, f), (f * S, r * S))
sh.save('sprites/k9.png')

# icon (24x24) appended to iconos.png
icons = json.load(open('sprites/iconos.json'))
if 'k9' not in icons:
    ic = Image.new('RGBA', (24, 24), (0, 0, 0, 0)); g = Pen(ic)
    g.r(5, 6, 18, 17, TAN); g.r(8, 12, 15, 17, BLK); g.r(10, 15, 13, 16, NOSE); g.r(4, 1, 7, 7, BLK); g.r(16, 1, 19, 7, BLK)
    g.r(8, 9, 8, 10, EYE); g.r(15, 9, 15, 10, EYE); g.r(5, 18, 18, 22, VEST); g.r(5, 20, 18, 20, BAND)
    ic = outline(ic)
    old = Image.open('sprites/iconos.png'); new = Image.new('RGBA', (old.width + 24, 24), (0, 0, 0, 0)); new.paste(old, (0, 0)); new.paste(ic, (old.width, 0)); new.save('sprites/iconos.png')
    icons.append('k9'); json.dump(icons, open('sprites/iconos.json', 'w'))

prev = Image.new('RGBA', (sh.width * 4, sh.height * 4), (214, 220, 200, 255)); big = sh.resize((sh.width * 4, sh.height * 4), Image.NEAREST); prev.alpha_composite(big); prev.save('build/k9_preview.png')
print('ok', icons[-1])
