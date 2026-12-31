"""How the people you meet underground came down: a rope ladder out of a hole in the roof, its foot pegged down in what fell from there, and a rope with a hook for whoever brought goods.
    python3 art521_ladder.py        writes assets/dig/ladder.png: the ladder (0, 0, 30, 176), the hoist (31, 0, 24, 176), the ladder's foot (56, 0, 46, 22)
    python3 art521_ladder.py look   the same, and /tmp/dg0/ladder.png to look at
src/dig_ladder.gd puts them up, lets them sway a little and puts the light round them."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art520_things import C, WD, WL, IR, BR, RO, R, INK, ROOT
H = 176; FADE = 64                                             # it goes up out of sight: the top of it fades into the dark of the hole


def fade(c):
    for y in range(FADE):
        k = max(0.0, min(1.0, (y - 6) / (FADE - 6.0))); k = round(k * 9) / 9.0; c.a[y, :, 3] *= k
    return c


def ladder():
    c = C(30, H); rs = np.random.RandomState(7)
    for x in (7, 21):                                          # two ropes, twisted: a light strand, a dark one, by turns
        for y in range(H):
            t = (y // 2 + (0 if x == 7 else 1)) % 3; c.px(x, y, RO[3 if t == 0 else 2]); c.px(x + 1, y, RO[1 if t == 2 else 2])
    y = H - 8
    while y > -4:                                              # rungs: round poles, worn pale in the middle where the boots go, tied on at both ends
        j = int(rs.randint(-1, 2)) if y < H - 20 else 0
        for i in range(20):
            x = 5 + i; dy = y + (j if i < 7 else 0 if i < 14 else -j) // 1; mid = 6 <= i <= 13
            c.px(x, dy, WD[5 if mid else 4]); c.px(x, dy + 1, WD[4 if mid else 3]); c.px(x, dy + 2, WD[2 if mid else 1])
        for x, e in ((6, j), (20, -j)):
            for q in range(4): c.px(x + q, y + e - 1, RO[3 if q in (1, 2) else 2]); c.px(x + q, y + e + 3, RO[1])
            c.px(x, y + e, RO[2]); c.px(x + 3, y + e + 1, RO[1]); c.px(x + 1, y + e + 1, RO[3]); c.px(x + 2, y + e, RO[2])
        y -= 9
    # a lamp on a hook, half way up a man
    lx, ly = 0, H - 62
    c.rect(lx + 5, ly, 2, 3, IR, 3, False); c.rect(lx + 2, ly + 3, 8, 2, BR, 4); c.rect(lx + 1, ly + 12, 10, 2, BR, 3)
    for yy in range(5, 12):
        for xx in range(2, 10): c.px(lx + xx, ly + yy, (255, 236, 160) if 4 <= xx <= 7 and 6 <= yy <= 10 else (247, 176, 74))
    c.px(lx + 5, ly + 8, (255, 255, 236)); c.px(lx + 6, ly + 8, (255, 255, 236)); c.px(lx + 5, ly + 9, (255, 255, 236))
    for yy in range(5, 12): c.px(lx + 1, ly + yy, BR[2]); c.px(lx + 10, ly + yy, BR[1])
    return fade(c.edge())


def hoist():
    c = C(24, H)
    for y in range(H - 38):
        t = (y // 2) % 3; c.px(11, y, RO[3 if t == 0 else 2]); c.px(12, y, RO[1 if t == 2 else 2])
    y = H - 38; c.rect(10, y, 4, 4, IR, 4); c.px(13, y + 4, IR[3]); c.px(13, y + 5, IR[2]); c.px(12, y + 6, IR[3]); c.px(11, y + 6, IR[4]); c.px(10, y + 5, IR[4])      # an iron hook
    top = H - 24
    c.line(11, y + 7, 4, top, RO[2], 1); c.line(12, y + 7, 19, top, RO[1], 1)
    c.rect(3, top, 18, 14, WL, 2, grain=.10, seed=4); c.rect(3, top, 18, 3, WL, 3); c.rect(3, top + 11, 18, 3, WL, 1)
    for x in (3, 18): c.rect(x, top, 3, 14, WL, 3)
    c.line(6, top + 10, 17, top + 3, WL[1], 2)
    for q in ((4, top + 1), (19, top + 1), (4, top + 12), (19, top + 12)): c.px(*q, IR[5])
    for yy in range(14): c.px(7, top + yy, RO[2]); c.px(16, top + yy, RO[2])      # the sling round it
    return fade(c.edge())


def foot():
    c = C(46, 22); s = R('stone'); e = R('earth') if 'earth' in __import__('art180_walls').RAMPS else R('wood')
    for (x, y, a, b, r, sd) in ((9, 14, 7, 4.4, s, 1), (37, 15, 6.4, 4.0, s, 2), (17, 17.5, 4.4, 2.6, s, 3), (30, 18, 5.0, 2.4, s, 4), (3.5, 17.5, 3.0, 2.0, s, 5), (42.5, 18.5, 2.8, 1.8, s, 6)):
        c.blob(x, y, a, b, r, 1, len(r) - 2, rough=.7, seed=sd)
    for x in (12, 31): c.rect(x, 5, 3, 9, WD, 3); c.px(x + 1, 4, WD[5]); c.px(x + 1, 5, WD[5])      # two pegs, with the rope's ends round them
    for x in (11, 30):
        for q in range(5): c.px(x + q, 9, RO[3 if q in (1, 3) else 2]); c.px(x + q, 10, RO[1])
    c.line(20, 19, 25, 20, RO[2], 1); c.line(25, 20, 28, 18, RO[1], 1)
    return c.edge().shade(23, 18, 22, 3.4, 80)


if __name__ == '__main__':
    sh = Image.new('RGBA', (104, H)); sh.paste(ladder().im(), (0, 0)); sh.paste(hoist().im(), (31, 0)); sh.paste(foot().im(), (56, 0)); sh.save(ROOT + '/assets/dig/ladder.png')
    if 'look' in sys.argv:
        os.makedirs('/tmp/dg0', exist_ok=True); bg = Image.new('RGBA', (180, 200), (112, 82, 58, 255)); f = foot().im(); l = ladder().im(); h = hoist().im()
        bg.alpha_composite(f, (40, 172)); bg.alpha_composite(l, (48, 10)); bg.alpha_composite(h, (92, 10)); bg.resize((720, 800), Image.NEAREST).convert('RGB').save('/tmp/dg0/ladder.png')
