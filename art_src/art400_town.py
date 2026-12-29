"""1.28.0: the things townspeople have about them while they are at something (src/town_life.gd): a painter's easel, a table with cards on it, a stool, a ball, a kite, a player's open case.
  python3 art400_town.py look      to /tmp/clay/bits.png;  without a word it installs assets/world/town_bits.png and data/town_bits.json ({name: [x, y, w, h, pictures side by side]}; each stands on the middle of its foot)."""
import sys, os, json
from art400_doll import *
from art92_common import P


def shot(build, w, h, turn=0, foot=None, how=None, tilt=18):
    m = Model(); build(m); s = m.look(w, h, turn=turn, tilt=tilt, cx=w / 2, foot=(h - 2) if foot is None else foot, ss=4, light=LIGHT); return Pic.of(s, how).lines().rim().image({})
def easel(k):
    def b(m):
        g = m.group()
        for s in (1, -1): m.limb(g, (-1.0, 20.5, .6 * s), (1.2, .4, 5.6 * s), .55, .6, 'wood', near=.2)
        m.limb(g, (-1.0, 20.5, 0), (-5.0, .4, 0), .55, .6, 'wood_dark'); c = m.group(); m.box(c, (.4, 13.4, 0), (.5, 6.2, 7.0), 'fur_cream', R=rot(6), r=.2, near=.2); m.box(m.group(), (1.4, 6.8, 0), (1.0, .5, 7.4), 'wood', near=.4)
        # what is on it so far: sky, water and the fountain, put in one after the other
        f = lambda y, z, ry_, rz_, col: m.ball(m.group(), (1.1 + .1 * (13 - y) * .1, y, z), (.5, ry_, rz_), col, near=.5)
        if k > 0: m.paintbox(c, (.9, 17.2, 0), (2, 1.9, 6.2), 'ice'); m.paintbox(c, (.9, 9.0, 0), (2, 1.2, 6.2), 'leaf')
        if k > 1: f(11.6, 0, .9, 3.6, 'water_teal'); f(13.2, 0, 1.5, .9, 'marble')
        if k > 2: f(15.6, 0, .9, 1.7, 'foam'); f(16.6, -4.0, .8, 1.3, 'petal_white'); f(11.0, 4.4, 1.1, .9, 'petal_red')
    return shot(b, 24, 28, 90)
def flat(w, h, px, ink=True):
    """A small thing set down pixel by pixel: px: {(x, y): (ramp, tone)}, with a line round it."""
    im = Image.new('RGBA', (w, h)); f = {q: c for q, c in px.items() if 0 <= q[0] < w and 0 <= q[1] < h}
    for (x, y) in list(f):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in f and 0 <= q[0] < w and 0 <= q[1] < h: im.putpixel(q, (*edges(f[(x, y)][0])[0], 255))
    for q, (r, t) in f.items(): im.putpixel(q, (*tones(r)[t], 255))
    return im
def table():
    px = {}; cx, cy, a, b = 12, 6, 10.4, 5.2
    for y in range(12, 19):                                          # the foot
        for x in range(10, 15) if y < 16 else range(7, 18): px[(x, y)] = ('wood_dark', 3 if x < 11 else (1 if x > 13 else 2))
    for y in range(0, 14):
        for x in range(0, 25):
            u, v = (x + .5 - cx - .5) / a, (y + .5 - cy) / b
            if u * u + v * v <= 1: px[(x, y)] = ('wood', 3 if (x // 5) % 2 else 4) if u * u + v * v < .80 else ('wood', 2)
            elif u * u + ((y + .5 - cy - 2) / b) ** 2 <= 1 and y > cy: px[(x, y)] = ('wood', 1)
    for x0, y0, r in ((4, 5, 'fur_cream'), (7, 7, 'cloth_red'), (17, 5, 'fur_cream'), (14, 4, 'cloth_blue'), (11, 7, 'cloth_purple'), (15, 8, 'fur_cream')):
        for dx in range(3):
            for dy in range(2): px[(x0 + dx, y0 + dy)] = (r, 3 if dy == 0 else 2)
    for x0, y0 in ((9, 2), (19, 7)):
        for dx in range(3):
            for dy in range(4): px[(x0 + dx, y0 + dy - 1)] = ('fur_cream', 4) if dy == 0 else ('leather', 3 if dx == 0 else (1 if dx == 2 else 2))
    return flat(25, 20, px)
def stool():
    px = {}
    for y in range(4, 10):
        for x in (2, 3, 7, 8): px[(x, y)] = ('wood_dark', 3 if x in (2, 7) else 2)
    for y in range(1, 6):
        for x in range(1, 10):
            u, v = (x - 5) / 4.5, (y - 2.6) / 2.2
            if u * u + v * v <= 1: px[(x, y)] = ('wood', 4 if y < 3 else 3)
            elif u * u + ((y - 3.8) / 2.2) ** 2 <= 1 and y > 3: px[(x, y)] = ('wood', 1)
    return flat(11, 11, px)
def ball(k):
    def b(m):
        R = rot(-90 * k); g = m.group(); m.ball(g, (0, 3.0, 0), 3.0, 'cloth_red')
        for a in (0, 120, 240): v = R @ V(math.cos(math.radians(a)), math.sin(math.radians(a)), .45); m.paint(g, V(0, 3.0, 0) + v * 2.8, 1.35, 'fur_cream')
    return shot(b, 10, 10, 0, 9)
def kite(k):
    im = Image.new('RGBA', (15, 24)); C = lambda r, t: (*tones(r)[t], 255); cx = 7; f = {}
    for y in range(0, 13):
        w = y if y <= 4 else max(0, 4 - (y - 4) // 2)
        for x in range(-w, w + 1): f[(cx + x, 1 + y)] = C('cloth_blue' if (x <= 0) == (y < 5) else 'cloth_yellow', 3 if x < 0 or y < 3 else 2)
    for y in range(1, 13): f[(cx, 1 + y)] = C('wood', 2)
    for x in range(-4, 5): f[(cx + x, 5)] = C('wood', 2) if x % 2 == 0 else f.get((cx + x, 5), C('wood', 2))
    for i in range(9): x = cx + int(round(math.sin(i * .95 + k * 1.6) * 1.6)); f[(x, 14 + i)] = C('fur_cream', 3); (i % 3 == 1) and [f.update({(x + d, 14 + i): C('cloth_red', 3 if d < 0 else 2)}) for d in (-1, 0, 1)]
    for (x, y) in list(f):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in f and 0 <= q[0] < 15 and 0 <= q[1] < 24: im.putpixel(q, (*INK, 255))
    for q, c in f.items():
        if 0 <= q[0] < 15 and 0 <= q[1] < 24: im.putpixel(q, c)
    return im
def case():
    def b(m):
        g = m.group(); m.box(g, (0, 1.0, 0), (2.6, 1.0, 6.2), 'bark_dark', r=.6); m.box(m.group(), (0, 1.9, 0), (2.0, .35, 5.4), 'cloth_red', r=.2, near=.4); m.box(g, (-2.9, 2.6, 0), (.6, 2.0, 6.0), 'bark_dark', R=rot(18), r=.4)
        for x, z in ((.6, -1.8), (-.3, 1.2), (.9, 2.6), (-.5, -3.2), (.2, .2)): m.ball(m.group(), (x, 2.4, z), (.75, .4, .75), 'gold', near=.6)
    return shot(b, 18, 11, 90)
def note(k):
    A = [['..kk', '..k.', '..k.', '.kk.', 'kkk.', '.k..'], ['.kkkk', '.k..k', '.k..k', 'kk.kk', 'kk.kk', '.....']][k]; im = Image.new('RGBA', (7, 8)); c = tuple(int(v) for v in PAL.ramp('fur_cream')[4][:3]); d = INK0
    px = {(x + 1, y + 1) for y, r in enumerate(A) for x, ch in enumerate(r) if ch == 'k'}
    for x, y in px:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in px and 0 <= x + dx < 7 and 0 <= y + dy < 8: im.putpixel((x + dx, y + dy), (*d, 255))
    for p in px: im.putpixel(p, (*c, 255))
    return im
BITS = {'easel': [easel(k) for k in range(4)], 'table': [table()], 'stool': [stool()], 'ball': [ball(k) for k in range(4)], 'kite': [kite(0), kite(1)], 'case': [case()], 'note': [note(0), note(1)]}


if __name__ == '__main__':
    W_ = max(sum(i.width for i in L) for L in BITS.values()); H_ = sum(L[0].height for L in BITS.values()); out = Image.new('RGBA', (W_, H_)); y = 0; data = {}
    for n, L in BITS.items():
        for i, im in enumerate(L): out.paste(im, (i * im.width, y))
        data[n] = [0, y, L[0].width, L[0].height, len(L)]; y += L[0].height
    if len(sys.argv) > 1: b = Image.new('RGBA', out.size, (116, 120, 96, 255)); b.alpha_composite(out); b.resize((W_ * 6, H_ * 6), 0).convert('RGB').save('/tmp/clay/bits.png')
    else:
        for n in ('ball', 'kite', 'note'):                           # what moves about is shown in a friend's game as people are, so it lies with them
            L = BITS.pop(n); im = Image.new('RGBA', (L[0].width * len(L), L[0].height)); [im.paste(a, (i * a.width, 0)) for i, a in enumerate(L)]; os.makedirs(P('assets/actors/do'), exist_ok=True); im.save(P('assets/actors/do/_%s.png' % n))
        out.save(P('assets/world/town_bits.png')); json.dump(data, open(P('data/town_bits.json'), 'w')); print(data)
