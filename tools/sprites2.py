"""Original chibi top-down RPG sprites: characters (3 views), animals, vehicles."""
from PIL import Image, ImageDraw, ImageFont
import json, os

OUT = (24, 22, 36, 255)
S = 32
os.makedirs('sprites', exist_ok=True)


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


def C(t, a=255): return tuple(t) + (a,)
def dk(c, f=0.78): return tuple(int(v * f) for v in c[:3]) + (255,)
def lt(c, f=1.18): return tuple(min(255, int(v * f + 12)) for v in c[:3]) + (255,)


class Pen:
    def __init__(s, img): s.d = ImageDraw.Draw(img); s.img = img
    def r(s, x0, y0, x1, y1, c):
        if x1 >= x0 and y1 >= y0: s.d.rectangle([x0, y0, x1, y1], fill=c)
    def p(s, x, y, c): s.d.point((x, y), fill=c)


# ---------------------------------------------------------------- characters
CHARS = {
    'policia':   dict(skin=(244, 196, 160), hair=(70, 46, 34), hs='short', top=(36, 56, 120), pants=(30, 38, 70), shoes=(22, 22, 26),
                      hat='police', band=(214, 236, 48), belt=True),
    'senora':    dict(skin=(240, 198, 170), hair=(206, 206, 216), hs='bun', top=(150, 92, 164), pants=(240, 198, 170), skirt=(92, 72, 112),
                      shoes=(110, 64, 44), bag=(180, 60, 60)),
    'ejecutivo': dict(skin=(214, 160, 120), hair=(36, 30, 30), hs='short', top=(62, 66, 84), pants=(52, 56, 72), shoes=(20, 20, 22),
                      shirt=(244, 244, 248), tie=(200, 50, 50)),
    'joven':     dict(skin=(250, 206, 176), hair=(150, 96, 52), hs='messy', top=(72, 164, 112), pants=(66, 98, 160), shoes=(244, 244, 244),
                      hood=True),
    'nina':      dict(skin=(250, 210, 182), hair=(120, 70, 40), hs='pigtails', top=(240, 136, 168), pants=(250, 210, 182), skirt=(240, 136, 168),
                      shoes=(210, 50, 60), short=True),
    'repartidor': dict(skin=(196, 140, 100), hair=(40, 30, 26), hs='short', top=(240, 140, 40), pants=(48, 48, 60), shoes=(30, 30, 34),
                      hat='cap', capc=(240, 140, 40), box=(196, 150, 96)),
}


def char_frame(k, view, anim, f):
    P_ = CHARS[k]; img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = Pen(img)
    skin = C(P_['skin']); hair = C(P_['hair']); top = C(P_['top']); pants = C(P_['pants']); shoes = C(P_['shoes'])
    oy = 3 if P_.get('short') else 0
    run = anim == 'run'; walk = anim in ('walk', 'run'); idle = anim == 'idle'
    step = [0, 1, 0, -1][f % 4] if walk else 0           # -1/0/1
    amp = 2 if run else 1
    bob = (-1 if (walk and f % 2 == 1) else 0) + (1 if idle and f % 2 == 1 else 0)
    lean = 1 if (run and view == 'side') else 0
    hy = 3 + oy + bob; ty = 16 + oy + bob          # head top, torso top
    legtop = 24 + bob if not P_.get('short') else 25 + bob
    # ---------- legs
    if view in ('down', 'up'):
        for side, lx in ((-1, 12), (1, 17)):
            ext = step * side * (-1 if view == 'up' else 1) * amp
            bottom = 29 + (1 if ext > 0 else 0) - (1 if ext < 0 else 0) * (2 if run else 1)
            g.r(lx, legtop, lx + 2, bottom - 1, pants)
            g.r(lx - (1 if side < 0 else 0), bottom - 1, lx + 2 + (1 if side > 0 else 0), bottom, shoes)
    else:
        for which, c in ((-1, dk(pants, .8)), (1, pants)):
            off = step * which * (2 if run else 1) * (1 if walk else 0)
            lx = 15 + off + lean
            lift = 1 if (walk and off < 0) else 0
            g.r(lx, legtop, lx + 2, 28 - lift, c)
            g.r(lx, 29 - lift, lx + 3, 30 - lift, shoes if which > 0 else dk(shoes, .8))
    # skirt
    if P_.get('skirt'):
        sk = C(P_['skirt'])
        if view == 'side': g.r(13 + lean, legtop - 1, 20 + lean, legtop + 2, sk)
        else: g.r(11, legtop - 1, 20, legtop + 2, sk)
    # ---------- torso
    tx0, tx1 = (11, 20) if view != 'side' else (13 + lean, 19 + lean)
    g.r(tx0, ty, tx1, legtop - 1, top)
    g.r(tx0, ty, tx0, legtop - 1, dk(top, .85))
    if P_.get('band'): g.r(tx0, ty + 4, tx1, ty + 4, C(P_['band']))
    if P_.get('belt'):
        g.r(tx0, legtop - 1, tx1, legtop - 1, C((24, 24, 28)))
        if view == 'down': g.p(15, legtop - 1, C((200, 200, 210))); g.p(16, legtop - 1, C((200, 200, 210)))
    if view == 'down' and P_.get('shirt'):
        g.r(15, ty, 16, ty + 5, C(P_['shirt'])); g.r(15, ty + 1, 16, ty + 6, C(P_['tie'])); g.p(15, ty, C(P_['shirt'])); g.p(16, ty, C(P_['shirt']))
    if P_.get('hood') and view == 'up': g.r(12, ty, 19, ty + 2, dk(top, .85))
    if P_.get('hood') and view == 'down': g.r(14, ty + 3, 14, ty + 6, C((240, 240, 240))); g.r(17, ty + 3, 17, ty + 6, C((240, 240, 240)))
    if P_.get('belt') and view == 'up': g.r(13, ty + 1, 18, ty + 2, C(P_['band']))
    # ---------- arms
    sleeve = dk(top, .9)
    if view in ('down', 'up'):
        box = P_.get('box') and view == 'down'
        for side, ax in ((-1, 9), (1, 21)):
            sw = -step * side * amp if walk else 0
            if run: sw = sw - 1
            if box:
                g.r(ax, ty + 1, ax + 1, ty + 4, sleeve); continue
            g.r(ax, ty + 1, ax + 1, ty + 5 + sw, sleeve)
            g.r(ax, ty + 6 + sw, ax + 1, ty + 7 + sw, skin)
        if box:
            bx = C(P_['box']); g.r(10, ty + 3, 21, ty + 9, bx); g.r(10, ty + 3, 21, ty + 3, lt(bx)); g.r(15, ty + 3, 16, ty + 9, dk(bx, .8))
    else:
        if P_.get('box'):
            bx = C(P_['box']); g.r(18 + lean, ty + 2, 24 + lean, ty + 8, bx); g.r(18 + lean, ty + 2, 24 + lean, ty + 2, lt(bx))
            g.r(17 + lean, ty + 3, 19 + lean, ty + 4, skin)
        else:
            sw = step * (3 if run else 2) if walk else 0
            if run:
                g.r(15 + lean, ty + 1, 17 + lean, ty + 3, sleeve); g.r(16 + lean + sw, ty + 3, 18 + lean + sw, ty + 5, sleeve)
                g.r(16 + lean + sw, ty + 6, 18 + lean + sw, ty + 6, skin)
            else:
                g.r(15 + lean, ty + 1, 17 + lean, ty + 4, sleeve)
                g.r(15 + lean + (sw > 0) - (sw < 0), ty + 5, 17 + lean + (sw > 0) - (sw < 0), ty + 6, sleeve)
                g.r(15 + lean + sw, ty + 7, 17 + lean + sw, ty + 7, skin)
    if P_.get('bag') and view != 'up':
        bx = 21 if view == 'down' else 12 + lean
        g.r(bx, ty + 5, bx + 2, ty + 8, C(P_['bag'])); g.p(bx + 1, ty + 4, C(P_['bag']))
    # ---------- head
    hx0, hx1 = (10, 21) if view != 'side' else (11 + lean, 21 + lean)
    g.r(hx0 + 1, hy, hx1 - 1, hy + 12, skin); g.r(hx0, hy + 1, hx1, hy + 11, skin)
    hs = P_['hs']
    if view == 'down':
        g.r(hx0, hy, hx1, hy + 4, hair); g.r(hx0 + 1, hy - 1, hx1 - 1, hy - 1, hair)
        g.r(hx0, hy + 5, hx0 + 1, hy + 8, hair); g.r(hx1 - 1, hy + 5, hx1, hy + 8, hair)
        if hs == 'messy': g.p(hx0 + 3, hy + 5, hair); g.p(hx0 + 7, hy + 5, hair); g.p(hx0 + 5, hy - 2, hair)
        if hs in ('long', 'pigtails'): g.r(hx0 - 1, hy + 5, hx0, hy + 11, hair); g.r(hx1, hy + 5, hx1 + 1, hy + 11, hair)
        if hs == 'pigtails': g.r(hx0 - 3, hy + 6, hx0 - 1, hy + 9, hair); g.r(hx1 + 1, hy + 6, hx1 + 3, hy + 9, hair)
        if hs == 'bun': g.r(13, hy - 3, 18, hy - 1, hair)
        ey = hy + 7
        eye = C((30, 30, 44))
        g.r(13, ey, 13, ey + 1, eye); g.r(18, ey, 18, ey + 1, eye)
        g.p(12, ey + 3, C((240, 150, 140))); g.p(19, ey + 3, C((240, 150, 140)))
        g.r(15, ey + 3, 16, ey + 3, dk(skin, .82))
    elif view == 'up':
        g.r(hx0, hy - 1, hx1, hy + 11, hair); g.r(hx0, hy - 1, hx0, hy - 1, (0, 0, 0, 0)); g.p(hx1, hy - 1, (0, 0, 0, 0))
        g.r(hx0 + 2, hy + 1, hx0 + 4, hy + 2, lt(hair, 1.1))
        if hs == 'bun': g.r(13, hy - 3, 18, hy, hair); g.r(14, hy - 2, 17, hy - 2, lt(hair))
        if hs in ('long', 'pigtails'): g.r(hx0, hy + 11, hx1, hy + 13, hair)
        if hs == 'pigtails': g.r(hx0 - 3, hy + 6, hx0 - 1, hy + 9, hair); g.r(hx1 + 1, hy + 6, hx1 + 3, hy + 9, hair)
    else:
        g.r(hx0, hy - 1, hx1 - 2, hy + 4, hair); g.r(hx0, hy + 5, hx0 + 4, hy + 9, hair)
        if hs == 'messy': g.p(hx0 + 6, hy - 2, hair); g.p(hx0 + 2, hy - 2, hair)
        if hs in ('long', 'pigtails'): g.r(hx0 - 1, hy + 5, hx0 + 3, hy + 12, hair)
        if hs == 'pigtails': g.r(hx0 - 3, hy + 6, hx0, hy + 9, hair)
        if hs == 'bun': g.r(hx0 - 2, hy, hx0 + 1, hy + 4, hair)
        g.p(hx0 + 3, hy + 7, dk(skin, .82))
        g.r(hx1 - 2, hy + 7, hx1 - 2, hy + 8, C((30, 30, 44))); g.p(hx1 + 1, hy + 9, skin)
        g.p(hx1 - 3, hy + 10, C((240, 150, 140)))
    # hats
    if P_.get('hat') == 'police':
        cap = C((30, 40, 82)); w_ = C((240, 242, 248)); bl = C((50, 84, 180))
        if view == 'down':
            g.r(hx0 - 1, hy - 2, hx1 + 1, hy + 3, cap); g.r(hx0, hy - 3, hx1, hy - 3, cap)
            for i in range(hx0 - 1, hx1 + 2): g.p(i, hy + 3, w_ if (i % 2 == 0) else bl)
            g.r(hx0 + 1, hy + 4, hx1 - 1, hy + 4, C((18, 18, 24)))
            g.r(15, hy - 1, 16, hy, C(P_['band']))
        elif view == 'up':
            g.r(hx0 - 1, hy - 2, hx1 + 1, hy + 3, cap); g.r(hx0, hy - 3, hx1, hy - 3, cap)
            for i in range(hx0 - 1, hx1 + 2): g.p(i, hy + 3, w_ if (i % 2 == 0) else bl)
            g.r(hx0 + 2, hy - 1, hx0 + 4, hy - 1, lt(cap))
        else:
            g.r(hx0 - 1, hy - 2, hx1, hy + 3, cap); g.r(hx0, hy - 3, hx1 - 1, hy - 3, cap)
            for i in range(hx0 - 1, hx1 + 1): g.p(i, hy + 3, w_ if (i % 2 == 0) else bl)
            g.r(hx1 - 1, hy + 4, hx1 + 2, hy + 4, C((18, 18, 24)))
    if P_.get('hat') == 'cap':
        cc = C(P_['capc'])
        if view == 'down': g.r(hx0, hy - 2, hx1, hy + 2, cc); g.r(hx0 + 1, hy + 3, hx1 - 1, hy + 3, dk(cc, .7))
        elif view == 'up': g.r(hx0, hy - 2, hx1, hy + 2, cc); g.r(14, hy + 1, 17, hy + 2, C((240, 240, 240)))
        else: g.r(hx0, hy - 2, hx1 - 1, hy + 2, cc); g.r(hx1 - 2, hy + 3, hx1 + 3, hy + 3, dk(cc, .7))
    # ---------- equipment layers (used to build overlays)
    if P_.get('vest'):
        vc = C(P_['vest']); bandc = C((206, 206, 214)) if P_['vest'][0] > 150 else C((236, 236, 240))
        if view in ('down', 'up'):
            g.r(tx0, ty, tx1, legtop - 2, vc); g.r(tx0, ty, tx0, legtop - 2, dk(vc, .85))
            if P_['vest'][0] > 150:
                g.r(tx0, ty + 4, tx1, ty + 4, bandc); g.r(tx0, ty + 6, tx1, ty + 6, bandc)
                if view == 'down': g.r(15, ty, 16, ty + 2, top)
            else:
                g.r(tx0 + 1, ty + 3, tx1 - 1, ty + 4, bandc)
                if view == 'down': g.r(tx0 + 2, ty + 1, tx0 + 3, ty + 2, C((250, 210, 60)))
        else:
            g.r(tx0, ty, tx1, legtop - 2, vc)
            if P_['vest'][0] > 150: g.r(tx0, ty + 4, tx1, ty + 4, bandc); g.r(tx0, ty + 6, tx1, ty + 6, bandc)
            else: g.r(tx0, ty + 3, tx1, ty + 4, bandc)
            g.r(15 + lean, ty + 1, 17 + lean, ty + 4, sleeve)
    if P_.get('helmet'):
        hw = C((244, 246, 250)); hs_ = C((206, 212, 226)); hb = C((40, 84, 180)); vis = C((40, 50, 70))
        if view == 'down':
            g.r(hx0 - 2, hy - 3, hx1 + 2, hy + 4, hw); g.r(hx0 - 1, hy - 4, hx1 + 1, hy - 4, hw)
            g.r(15, hy - 4, 16, hy + 3, hb); g.r(hx0 - 2, hy + 3, hx1 + 2, hy + 4, hs_)
            g.r(hx0 - 2, hy + 5, hx0, hy + 9, hw); g.r(hx1, hy + 5, hx1 + 2, hy + 9, hw)
        elif view == 'up':
            g.r(hx0 - 2, hy - 4, hx1 + 2, hy + 9, hw); g.r(15, hy - 4, 16, hy + 8, hb); g.r(hx0 - 2, hy + 8, hx1 + 2, hy + 9, hs_)
        else:
            g.r(hx0 - 2, hy - 4, hx1 + 1, hy + 4, hw); g.r(hx0 - 2, hy + 5, hx0 + 4, hy + 10, hw)
            g.r(hx0, hy - 2, hx1 - 1, hy - 2, hb); g.r(hx1 - 1, hy + 3, hx1 + 2, hy + 4, vis)
    if P_.get('shield'):
        sc = C((176, 206, 234)); sf = C((90, 110, 140)); sw = C((246, 246, 250))
        if view == 'down':
            g.r(7, ty - 3, 24, ty + 12, sf); g.r(8, ty - 2, 23, ty + 11, sc); g.r(9, ty + 3, 22, ty + 4, sw)
            g.r(9, ty - 1, 11, ty - 1, C((236, 246, 255)))
        elif view == 'up':
            g.r(6, ty - 1, 9, ty + 10, sf); g.r(7, ty, 8, ty + 9, sc)
        else:
            g.r(20 + lean, ty - 4, 25 + lean, ty + 11, sf); g.r(21 + lean, ty - 3, 24 + lean, ty + 10, sc); g.r(21 + lean, ty + 2, 24 + lean, ty + 3, sw)
    return outline(img)


def police_action(kind, f):
    """side view, facing right: baton (4) / shoot (4) built on the idle side frame"""
    base = char_frame('policia', 'side', 'idle', 0); g = Pen(base)
    top = C(CHARS['policia']['top']); skin = C(CHARS['policia']['skin']); sl = dk(top, .9)
    blk = C((22, 22, 26)); gun = C((84, 86, 96))
    # erase default arm area by repainting torso
    g.r(15, 17, 19, 23, top); g.r(13, 20, 19, 20, C(CHARS['policia']['band']))
    if kind == 'baton':
        arm = [((15, 14), (13, 10)), ((16, 14), (18, 9)), ((18, 18), (23, 19)), ((17, 19), (19, 23))][f]
        tip = [(9, 4), (21, 3), (29, 23), (22, 28)][f]
        g.d.line([arm[0], arm[1]], fill=sl, width=3)
        g.d.line([arm[1], tip], fill=blk, width=2)
        g.r(arm[1][0] - 1, arm[1][1] - 1, arm[1][0], arm[1][1], skin)
    else:
        ys = [21, 18, 17, 18][f]; xs = [20, 24, 23, 24][f]
        g.d.line([(16, 18), (xs, ys)], fill=sl, width=3)
        g.r(xs, ys - 1, xs + 1, ys, skin)
        if f > 0:
            g.r(xs + 1, ys - 2, xs + 5, ys - 2, gun); g.p(xs + 1, ys - 1, gun)
        if f == 2:
            g.r(xs + 6, ys - 4, xs + 8, ys, C((255, 160, 40))); g.p(xs + 7, ys - 2, C((255, 246, 150))); g.p(xs + 9, ys - 2, C((255, 246, 150)))
    return outline(base)


ROWS = [(v, a) for v in ('down', 'up', 'side') for a in ('idle', 'walk', 'run')]
meta = {'frame': 32, 'chars': {}, 'rows': [f'{v}-{a}' for v, a in ROWS]}
for k in CHARS:
    extra = 2 if k == 'policia' else 0
    sh = Image.new('RGBA', (4 * S, (len(ROWS) + extra) * S), (0, 0, 0, 0))
    for r, (v, a) in enumerate(ROWS):
        n = 2 if a == 'idle' else 4
        for f in range(n):
            sh.paste(char_frame(k, v, a, f), (f * S, r * S))
    if k == 'policia':
        for f in range(4):
            sh.paste(police_action('baton', f), (f * S, len(ROWS) * S))
            sh.paste(police_action('shoot', f), (f * S, (len(ROWS) + 1) * S))
    sh.save(f'sprites/{k}.png'); meta['chars'][k] = f'sprites/{k}.png'

# ---------------------------------------------------------------- animals
def animal(kind, view, anim, f):
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = Pen(img)
    if kind in ('perro', 'gato'):
        if kind == 'perro': body, dark, belly = C((184, 124, 72)), C((128, 80, 44)), C((236, 206, 160))
        else: body, dark, belly = C((156, 156, 168)), C((100, 100, 114)), C((226, 226, 232))
        walk = anim == 'walk'; s = [0, 1, 0, -1][f % 4] if walk else 0
        if view == 'side':
            g.r(8, 18, 21, 23, body); g.r(10, 22, 19, 23, belly)
            if kind == 'gato':
                for x in (11, 14, 17): g.r(x, 18, x, 20, dark)
            for lx, ph in ((9, 1), (11, -1), (18, -1), (20, 1)):
                o = s * ph; g.r(lx + o, 24, lx + 1 + o, 27 - (1 if o < 0 else 0), dark if lx in (11, 20) else body)
            g.r(19, 12 + (1 if anim == 'idle' and f else 0), 26, 19, body)
            if kind == 'perro':
                g.r(25, 16, 28, 18, belly); g.p(29, 16, C((20, 20, 20))); g.r(20, 12, 22, 16, dark)
                g.r(5, 15 - (s != 0), 7, 17, body); g.p(4, 14 - (s != 0), body)
            else:
                g.r(25, 15, 27, 17, belly); g.p(28, 15, C((240, 150, 160))); g.p(20, 11, body); g.p(20, 10, body); g.p(24, 11, body); g.p(24, 10, body)
                g.r(5, 11, 6, 19, body); g.r(4, 9, 5, 11, body)
            g.p(24, 14, C((20, 20, 30)))
        elif view == 'down':
            g.r(13, 19, 18, 25, body)
            for lx, ph in ((13, 1), (17, -1)):
                o = s * ph; g.r(lx, 25, lx + 1, 28 + o, dark if kind == 'perro' else body)
            g.r(11, 10, 20, 19, body)
            if kind == 'perro':
                g.r(9, 11, 11, 16, dark); g.r(20, 11, 22, 16, dark); g.r(13, 15, 18, 19, belly); g.r(15, 15, 16, 16, C((20, 20, 20)))
            else:
                g.r(11, 8, 12, 9, body); g.r(19, 8, 20, 9, body); g.r(13, 16, 18, 18, belly); g.p(15, 16, C((240, 150, 160))); g.p(16, 16, C((240, 150, 160)))
                for x in (14, 17): g.p(x, 10, dark)
            g.r(13, 13, 13, 14, C((20, 20, 30))); g.r(18, 13, 18, 14, C((20, 20, 30)))
        else:
            g.r(12, 13, 19, 26, body); g.r(13, 9, 18, 14, body)
            if kind == 'perro': g.r(11, 9, 12, 13, dark); g.r(19, 9, 20, 13, dark)
            else:
                g.p(13, 8, body); g.p(18, 8, body)
                for y in (16, 19, 22): g.r(13, y, 18, y, dark)
            for lx, ph in ((12, 1), (18, -1)):
                o = s * ph; g.r(lx, 26, lx + 1, 28 + o, dark)
            tx = 15 + (s if walk else (1 if f else -1))
            g.r(tx, 26, tx + 1, 29 if kind == 'perro' else 30, body)
    else:  # birds, side view
        if kind == 'paloma': body, wing, head, beak, leg = C((150, 156, 172)), C((112, 118, 138)), C((120, 126, 150)), C((60, 60, 60)), C((220, 120, 130))
        else: body, wing, head, beak, leg = C((246, 246, 250)), C((150, 160, 176)), C((246, 246, 250)), C((246, 200, 40)), C((240, 170, 90))
        fly = anim == 'fly'; oy = -7 if fly else 0
        g.r(11, 20 + oy, 20, 25 + oy, body); g.r(8, 21 + oy, 11, 23 + oy, wing)
        if kind == 'gaviota': g.r(7, 21 + oy, 8, 22 + oy, C((30, 30, 34)))
        hx = 19 + (1 if anim == 'walk' and f else 0); hy = 15 + oy + (4 if anim == 'peck' else 0)
        if anim == 'peck': hx += 2
        g.r(hx, hy, hx + 3, hy + 4, head); g.r(hx + 4, hy + 2, hx + 5, hy + 2, beak)
        if kind == 'gaviota': g.p(hx + 4, hy + 3, C((220, 40, 40)))
        if kind == 'paloma': g.r(hx, hy + 4, hx + 1, hy + 5, C((96, 160, 130)))
        g.p(hx + 2, hy + 1, C((20, 20, 24)))
        if fly:
            if f % 2 == 0: g.r(12, 10 + oy + 4, 17, 19 + oy, wing); g.r(12, 9 + oy + 4, 14, 10 + oy + 4, wing)
            else: g.r(12, 25 + oy, 17, 29 + oy, wing)
        else:
            g.r(12, 20, 17, 22, wing)
            lx = 14 + (1 if anim == 'walk' and f else 0)
            g.r(lx, 26, lx, 28, leg); g.r(17 - (1 if anim == 'walk' and f else 0), 26, 17 - (1 if anim == 'walk' and f else 0), 28, leg)
    return outline(img)

for k in ('perro', 'gato'):
    sh = Image.new('RGBA', (4 * S, 6 * S), (0, 0, 0, 0))
    for r, (v, a) in enumerate([(v, a) for v in ('down', 'up', 'side') for a in ('idle', 'walk')]):
        for f in range(2 if a == 'idle' else 4): sh.paste(animal(k, v, a, f), (f * S, r * S))
    sh.save(f'sprites/{k}.png')
for k in ('paloma', 'gaviota'):
    sh = Image.new('RGBA', (4 * S, 3 * S), (0, 0, 0, 0))
    for r, (a, n) in enumerate([('walk', 2), ('peck', 2), ('fly', 2)]):
        for f in range(n):
            fr = animal(k, 'side', 'idle' if (a == 'peck' and f == 0) else a, f); sh.paste(fr, (f * S, r * S))
    sh.save(f'sprites/{k}.png')

# ---------------------------------------------------------------- vehicles (48x48)
V = 48
CARCOL = {'rojo': (214, 58, 52), 'azul': (52, 104, 200), 'amarillo': (240, 196, 48), 'gris': (150, 154, 164), 'verde': (64, 150, 96), 'blanco': (236, 236, 240)}


LM = 'b'
def car(col, view, police=False, f=0):
    img = Image.new('RGBA', (V, V), (0, 0, 0, 0)); g = Pen(img)
    body = C(col); shade = dk(body, .78); hi = lt(body, 1.08)
    glass = C((92, 140, 186)); gl2 = C((170, 210, 236)); tyre = C((30, 30, 34)); hub = C((150, 150, 160))
    blue = C((40, 80, 200)); blue_on = C((175, 228, 255)); w_ = C((246, 246, 250))
    L_ON, L_OFF = (C((255, 72, 72)), C((150, 24, 28))) if LM == 'ra' else (blue_on, blue)
    if view in ('down', 'up'):
        x0, x1 = 13, 34
        for wy in (10, 32): g.r(x0 - 1, wy, x0, wy + 5, tyre); g.r(x1, wy, x1 + 1, wy + 5, tyre)
        g.r(x0 + 1, 5, x1 - 1, 42, body); g.r(x0, 6, x1, 41, body)
        g.r(x0, 6, x0, 41, shade); g.r(x1, 6, x1, 41, shade)
        if view == 'down':
            g.r(x0 + 3, 9, x1 - 3, 13, glass)                 # rear window
            g.r(x0 + 2, 14, x1 - 2, 23, hi)                   # roof
            g.r(x0 + 2, 24, x1 - 2, 30, glass); g.r(x0 + 4, 25, x0 + 8, 25, gl2); g.r(x0 + 4, 26, x0 + 6, 26, gl2)
            g.r(x0 + 1, 31, x1 - 1, 36, body); g.r(x0 + 3, 32, x1 - 3, 32, hi)
            g.r(x0, 37, x1, 42, shade)                         # front face
            g.r(x0 + 2, 38, x0 + 5, 39, C((255, 246, 190))); g.r(x1 - 5, 38, x1 - 2, 39, C((255, 246, 190)))
            g.r(x0 + 8, 39, x1 - 8, 40, C((40, 40, 46))); g.r(x0 + 1, 42, x1 - 1, 43, C((90, 90, 98)))
            g.r(x0 - 2, 25, x0 - 1, 26, body); g.r(x1 + 1, 25, x1 + 2, 26, body)
            lb = 18
        else:
            g.r(x0 + 1, 6, x1 - 1, 11, body); g.r(x0 + 3, 7, x1 - 3, 7, hi)
            g.r(x0 + 2, 12, x1 - 2, 18, glass); g.r(x0 + 4, 13, x0 + 8, 13, gl2)
            g.r(x0 + 2, 19, x1 - 2, 28, hi)
            g.r(x0 + 3, 29, x1 - 3, 33, glass)
            g.r(x0 + 1, 34, x1 - 1, 36, body)
            g.r(x0, 37, x1, 42, shade)
            g.r(x0 + 1, 38, x0 + 4, 39, C((220, 40, 40))); g.r(x1 - 4, 38, x1 - 1, 39, C((220, 40, 40)))
            g.r(x0 + 8, 39, x1 - 8, 40, w_); g.r(x0 + 1, 42, x1 - 1, 43, C((90, 90, 98)))
            g.r(x0 - 2, 17, x0 - 1, 18, body); g.r(x1 + 1, 17, x1 + 2, 18, body)
            lb = 22
        if police:
            for y in range(6, 42):
                c = blue if (y // 2) % 2 == 0 else w_
                g.p(x0, y, c); g.p(x1, y, c)
            g.r(x0 + 2, lb, x1 - 2, lb + 2, C((60, 60, 70)))
            g.r(x0 + 3, lb, x0 + 9, lb + 1, L_ON if f == 0 else L_OFF); g.r(x1 - 9, lb, x1 - 3, lb + 1, blue_on if f == 1 else blue)
            g.r(x0 + 4, 32 if view == 'down' else 9, x1 - 4, 33 if view == 'down' else 10, blue)
    else:
        y0 = 22
        g.r(3, y0 + 2, 44, y0 + 12, body); g.r(4, y0 + 1, 43, y0 + 1, body)
        g.r(13, 13, 33, y0 + 1, hi)                            # roof + cabin top
        g.r(14, 12, 32, 12, hi)
        g.r(13, y0 - 4, 33, y0, glass); g.r(23, y0 - 4, 23, y0, body); g.r(15, y0 - 4, 18, y0 - 4, gl2)
        g.r(33, y0 - 1, 44, y0 + 1, body); g.r(3, y0 - 1, 12, y0 + 1, body)
        g.r(3, y0 + 8, 44, y0 + 12, shade); g.r(23, y0 + 2, 23, y0 + 9, shade)
        g.r(43, y0 + 3, 44, y0 + 4, C((255, 246, 190))); g.r(3, y0 + 3, 4, y0 + 4, C((220, 40, 40)))
        g.r(27, y0 + 4, 29, y0 + 4, shade)
        for wx in (7, 34):
            g.r(wx, y0 + 9, wx + 6, y0 + 15, tyre); g.r(wx + 2, y0 + 11, wx + 4, y0 + 13, hub)
        if police:
            for x in range(4, 44):
                g.p(x, y0 + 6, blue if (x // 2) % 2 == 0 else w_); g.p(x, y0 + 7, w_ if (x // 2) % 2 == 0 else blue)
            g.r(19, 10, 28, 11, C((60, 60, 70))); g.r(19, 10, 22, 10, L_ON if f == 0 else L_OFF); g.r(25, 10, 28, 10, blue_on if f == 1 else blue)
    return outline(img)

cars = {}
for name, col in list(CARCOL.items()) + [('policia', (244, 244, 248))]:
    pol = name == 'policia'
    sh = Image.new('RGBA', ((3 if pol else 2) * V, 3 * V), (0, 0, 0, 0))
    for r, v in enumerate(('down', 'up', 'side')):
        for f in range(3 if pol else 1): sh.paste(car(col, v, pol, f), (f * V, r * V))
    sh.save(f'sprites/coche_{name}.png'); cars[name] = f'sprites/coche_{name}.png'
    if pol:
        LM = 'ra'; sh2 = Image.new('RGBA', (3 * V, 3 * V), (0, 0, 0, 0))
        for r, v in enumerate(('down', 'up', 'side')):
            for f in range(3): sh2.paste(car(col, v, True, f), (f * V, r * V))
        sh2.save('sprites/coche_policia_ra.png'); LM = 'b'


# ---------------------------------------------------------------- equipment overlays (diff against base police)
import copy
EQUIP = {'eq_chaleco_reflectante': {'vest': (232, 236, 40)}, 'eq_chaleco_antibalas': {'vest': (44, 48, 64)},
         'eq_casco': {'helmet': True}, 'eq_escudo': {'shield': True}}
base_p = dict(CHARS['policia'])
for eqn, extra in EQUIP.items():
    CHARS['_v'] = dict(base_p, **extra)
    sh = Image.new('RGBA', (4 * S, len(ROWS) * S), (0, 0, 0, 0))
    for r, (v, a) in enumerate(ROWS):
        for f in range(2 if a == 'idle' else 4):
            b0 = char_frame('policia', v, a, f); b1 = char_frame('_v', v, a, f)
            p0 = b0.load(); p1 = b1.load(); o = Image.new('RGBA', (S, S), (0, 0, 0, 0)); po = o.load()
            for y in range(S):
                for x in range(S):
                    if p1[x, y] != p0[x, y] and p1[x, y][3]: po[x, y] = p1[x, y]
            sh.paste(o, (f * S, r * S))
    sh.save(f'sprites/{eqn}.png')
del CHARS['_v']
# ---------------------------------------------------------------- preview sheet
try:
    FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
except Exception:
    FB = FS = ImageFont.load_default()
Z = 3; bg = (232, 236, 222)
blocks = []
for k in CHARS: blocks.append((k, Image.open(f'sprites/{k}.png')))
for k in ('perro', 'gato', 'paloma', 'gaviota'): blocks.append((k, Image.open(f'sprites/{k}.png')))
NAMES = {'policia': 'Policía (con porra y disparo)', 'senora': 'Señora mayor', 'ejecutivo': 'Ejecutivo', 'joven': 'Joven', 'nina': 'Niña', 'repartidor': 'Repartidor',
         'perro': 'Perro', 'gato': 'Gato', 'paloma': 'Paloma', 'gaviota': 'Gaviota'}
# characters: show one frame per view+anim compactly (down/up/side walk frames)
cols = 4; cw = 4 * S * Z + 30
pw = 3 * cw; y = 10; ims = []
def blk(title, sheet):
    im = Image.new('RGB', (sheet.width * Z, sheet.height * Z + 26), bg); d = ImageDraw.Draw(im)
    d.text((4, 4), title, fill=(30, 30, 50), font=FB)
    big = sheet.resize((sheet.width * Z, sheet.height * Z), Image.NEAREST); im.paste(big, (0, 26), big); return im
# compact char preview: rows down-walk, up-walk, side-walk only
tiles = []
for k in CHARS:
    sh = Image.open(f'sprites/{k}.png'); sub = Image.new('RGBA', (4 * S, 3 * S))
    for i, r in enumerate((1, 4, 7)): sub.paste(sh.crop((0, r * S, 4 * S, (r + 1) * S)), (0, i * S))
    tiles.append(blk(NAMES[k], sub))
for k in ('perro', 'gato'):
    sh = Image.open(f'sprites/{k}.png'); sub = Image.new('RGBA', (4 * S, 3 * S))
    for i, r in enumerate((1, 3, 5)): sub.paste(sh.crop((0, r * S, 4 * S, (r + 1) * S)), (0, i * S))
    tiles.append(blk(NAMES[k], sub))
for k in ('paloma', 'gaviota'): tiles.append(blk(NAMES[k], Image.open(f'sprites/{k}.png')))
ctiles = [blk('Coche ' + n, Image.open(p)) for n, p in cars.items()]
pol = Image.open('sprites/policia.png').crop((0, 9 * S, 4 * S, 11 * S)); tiles.insert(1, blk('Policía: porra y disparo', pol))
W_ = 3 * (4 * S * Z + 24) + 24
rows = [tiles[i:i + 3] for i in range(0, len(tiles), 3)] + [ctiles[i:i + 4] for i in range(0, len(ctiles), 4)]
H_ = sum(max(t.height for t in r) + 16 for r in rows) + 20
W_ = max(W_, max(sum(t.width + 20 for t in r) for r in rows) + 20)
prev = Image.new('RGB', (W_, H_), bg); yy = 12
for r in rows:
    xx = 14
    for t in r: prev.paste(t, (xx, yy)); xx += t.width + 20
    yy += max(t.height for t in r) + 16
prev.save('build/sprites_preview.png')
json.dump({'chars': list(CHARS), 'cars': list(cars)}, open('sprites/index.json', 'w'))
print('ok', prev.size)
