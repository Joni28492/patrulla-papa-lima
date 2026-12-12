"""Cyclists and e-scooter (VMP) riders, 32x32 frames, rows: down(4), up(4), side(4)."""
from PIL import Image, ImageDraw
import math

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


def C(t): return tuple(t) + (255,)
SKIN = C((244, 198, 162)); TYRE = C((34, 34, 40)); SPOKE = C((170, 172, 182)); FRAME_DK = C((60, 62, 72))

VARS = {
    'ciclista1': dict(kind='bici', top=(214, 60, 60), pants=(40, 40, 52), helmet=(246, 246, 250), frame=(40, 110, 200)),
    'ciclista2': dict(kind='bici', top=(60, 160, 96), pants=(52, 56, 72), helmet=(36, 36, 42), frame=(220, 160, 40)),
    'patinete1': dict(kind='vmp', top=(134, 84, 176), pants=(60, 80, 130), helmet=None, hair=(110, 70, 40)),
    'patinete2': dict(kind='vmp', top=(232, 190, 52), pants=(44, 44, 52), helmet=(36, 36, 42)),
}


def frame(v, view, f):
    P = VARS[v]; img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    top = C(P['top']); pants = C(P['pants']); hel = C(P['helmet']) if P['helmet'] else None
    hair = C(P.get('hair', (60, 40, 30)))
    def head(x0, y0, w=8, face=True, back=False):
        d.rectangle([x0, y0 + 1, x0 + w - 1, y0 + 7], fill=SKIN)
        if hel:
            d.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + 3], fill=hel); d.point((x0 + w // 2, y0 - 1), fill=C((200, 60, 60)) if P['helmet'][0] > 200 else C((90, 90, 100)))
        else:
            d.rectangle([x0, y0, x0 + w - 1, y0 + 2], fill=hair); d.rectangle([x0, y0 + 3, x0, y0 + 5], fill=hair); d.rectangle([x0 + w - 1, y0 + 3, x0 + w - 1, y0 + 5], fill=hair)
        if back: d.rectangle([x0, y0 + 2, x0 + w - 1, y0 + 6], fill=hel if hel else hair)
        elif face: d.point((x0 + 2, y0 + 4), fill=C((30, 30, 40))); d.point((x0 + w - 3, y0 + 4), fill=C((30, 30, 40)))
    if P['kind'] == 'bici':
        fr = C(P['frame']); ang = f * math.pi / 2
        if view == 'side':
            for cx in (7, 24):
                d.ellipse([cx - 5, 20, cx + 5, 30], outline=TYRE, width=2); d.line([(cx - 3, 25), (cx + 3, 25)], fill=SPOKE); d.line([(cx, 22), (cx, 28)], fill=SPOKE)
            d.line([(7, 25), (14, 25), (12, 17), (7, 25)], fill=fr, width=1); d.line([(14, 25), (21, 17), (24, 25)], fill=fr); d.line([(12, 17), (21, 17)], fill=fr)
            d.rectangle([10, 15, 13, 16], fill=FRAME_DK); d.line([(21, 17), (22, 13)], fill=FRAME_DK); d.rectangle([21, 12, 24, 13], fill=FRAME_DK)
            px_, py_ = 14 + round(3 * math.cos(ang)), 25 + round(3 * math.sin(ang)); px2, py2 = 14 - round(3 * math.cos(ang)), 25 - round(3 * math.sin(ang))
            d.line([(12, 15), ((12 + px2) // 2 + 2, (15 + py2) // 2 - 1), (px2, py2)], fill=C(tuple(int(c * .75) for c in P['pants'])), width=2)
            d.line([(12, 15), ((12 + px_) // 2 + 3, (15 + py_) // 2 - 2), (px_, py_)], fill=pants, width=2)
            d.polygon([(10, 15), (14, 15), (19, 9), (15, 8)], fill=top)                 # leaning torso
            d.line([(17, 10), (22, 12)], fill=top, width=2); d.point((23, 12), fill=SKIN)
            head(16, 2, 7)
        else:
            d.rectangle([15, 23, 16, 31], fill=TYRE)
            back = view == 'up'
            d.rectangle([8, 15, 23, 16], fill=FRAME_DK)
            k = [0, 1, 0, -1][f]
            d.rectangle([12, 19 - k, 14, 24 - k], fill=pants); d.rectangle([17, 19 + k, 19, 24 + k], fill=pants)
            d.rectangle([12, 25 - k, 14, 26 - k], fill=TYRE); d.rectangle([17, 25 + k, 19, 26 + k], fill=TYRE)
            d.rectangle([11, 10, 20, 19], fill=top)
            d.rectangle([8, 12, 10, 15], fill=top); d.rectangle([21, 12, 23, 15], fill=top); d.point((9, 15), fill=SKIN); d.point((22, 15), fill=SKIN)
            if not back: d.rectangle([14, 22, 17, 23], fill=C((255, 246, 190)))
            else: d.rectangle([14, 27, 17, 28], fill=C((220, 40, 40)))
            head(12, 2, 8, face=not back, back=back)
    else:
        bob = 1 if f % 2 else 0
        if view == 'side':
            d.rectangle([5, 26, 24, 27], fill=FRAME_DK); d.ellipse([4, 26, 9, 31], fill=TYRE); d.ellipse([20, 26, 25, 31], fill=TYRE)
            d.line([(23, 26), (22, 10)], fill=C((90, 92, 104)), width=1); d.rectangle([20, 9, 24, 10], fill=FRAME_DK)
            d.rectangle([24, 22, 25, 23], fill=C((255, 246, 190)))
            d.rectangle([12, 18 + bob, 14, 25], fill=pants); d.rectangle([15, 18 + bob, 16, 25], fill=C(tuple(int(c * .75) for c in P['pants'])))
            d.rectangle([11, 25, 17, 25], fill=C((40, 40, 44)))
            d.rectangle([11, 10 + bob, 17, 18 + bob], fill=top); d.line([(16, 12 + bob), (21, 10)], fill=top, width=2); d.point((21, 9), fill=SKIN)
            if f % 4 in (1, 2): d.point((10, 12 + bob), fill=top)
            head(11, 2 + bob, 7)
        else:
            back = view == 'up'
            d.rectangle([15, 10, 16, 28], fill=C((90, 92, 104))); d.rectangle([10, 10, 21, 11], fill=FRAME_DK)
            d.rectangle([14, 27, 17, 31], fill=TYRE)
            d.rectangle([12, 20 + bob, 14, 26], fill=pants); d.rectangle([17, 20 + bob, 19, 26], fill=pants)
            d.rectangle([11, 12 + bob, 20, 20 + bob], fill=top); d.rectangle([9, 12 + bob, 10, 13 + bob], fill=top); d.rectangle([21, 12 + bob, 22, 13 + bob], fill=top)
            d.point((10, 11), fill=SKIN); d.point((21, 11), fill=SKIN)
            if not back: d.rectangle([14, 13, 17, 14], fill=C((255, 246, 190)))
            head(12, 3 + bob, 8, face=not back, back=back)
    return outline(img)

for v in VARS:
    sh = Image.new('RGBA', (4 * S, 3 * S), (0, 0, 0, 0))
    for r, view in enumerate(('down', 'up', 'side')):
        for f in range(4): sh.paste(frame(v, view, f), (f * S, r * S))
    sh.save(f'sprites/{v}.png')
prev = Image.new('RGBA', (4 * S * 4 + 30, 3 * S * 4 * 2 + 30), (214, 218, 206, 255))
for i, v in enumerate(VARS):
    big = Image.open(f'sprites/{v}.png'); big = big.resize((big.width * 2, big.height * 2), Image.NEAREST)
    prev.alpha_composite(big, ((i % 2) * (big.width + 20) + 5, (i // 2) * (big.height + 20) + 5))
prev.save('build/riders_preview.png'); print('ok')
