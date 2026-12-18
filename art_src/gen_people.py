"""People, drawn pixel by pixel: 32 x 32 frames, three facings (side, front, back), seventeen poses each.
A fixed light from the upper left, three tones per material, and a dark line round the whole figure."""
import os, math
from PIL import Image
OUT = '../assets/actors'; os.makedirs(OUT, exist_ok=True)
LINE = (38, 28, 36, 255)

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def tones(h):
    r, g, b = hexc(h); dk = (int(r * .68), int(g * .64), int(b * .74)); lt = (min(255, int(r * 1.16 + 14)), min(255, int(g * 1.14 + 12)), min(255, int(b * 1.08 + 8)))
    return [(r, g, b, 255), dk + (255,), lt + (255,)]

class Fig:
    def __init__(s): s.p = {}
    def px(s, x, y, c): s.p[(int(x), int(y))] = c
    def box(s, x0, y0, x1, y1, m, shade=True):
        """Filled block, lit from the upper left: top edge light, right and bottom edges dark."""
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                c = m[0]
                if shade and (x == int(x1) or y == int(y1)) and (x1 - x0 >= 2 or y1 - y0 >= 2): c = m[1]
                elif shade and y == int(y0) and x < int(x1) and x1 - x0 >= 2: c = m[2]
                s.p[(x, y)] = c
    def limb(s, x0, y0, x1, y1, w, m, end=None, endlen=2):
        """A straight limb w pixels wide from one point to another; the last rows can be another material (a hand, a boot)."""
        n = max(abs(int(y1) - int(y0)), abs(int(x1) - int(x0)), 1)
        for i in range(n + 1):
            t = i / n; x = round(x0 + (x1 - x0) * t); y = round(y0 + (y1 - y0) * t); mm = end if (end is not None and i > n - endlen) else m
            for k in range(w): s.p[(x + k, y)] = mm[1] if k == w - 1 and w > 1 else mm[0]
    def image(s):
        im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); px = im.load()
        for (x, y), c in s.p.items():
            if 0 <= x < 32 and 0 <= y < 32: px[x, y] = c
        for (x, y) in list(s.p):                                   # the dark line round the figure
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in s.p and 0 <= q[0] < 32 and 0 <= q[1] < 32: px[q[0], q[1]] = LINE
        return im

RUN_SIDE = [((3, 0), (-3, 0), 0), ((1, 0), (-2, 2), -1), ((-1, 0), (1, 2), -1), ((-3, 0), (3, 0), 0), ((-2, 2), (1, 0), -1), ((1, 2), (-1, 0), -1)]
RUN_FRONT = [(0, 2, 0), (0, 1, -1), (0, 0, 0), (2, 0, 0), (1, 0, -1), (0, 0, 0)]

def person(o, face, pose, t):
    f = Fig()
    skin = tones(o.get('skin', '#f2c9a0')); hair = tones(o.get('hair', '#9a4a26')); shirt = tones(o.get('shirt', '#efe4c8')); vest = tones(o['vest']) if o.get('vest') else None
    legs = tones(o.get('legs', '#3d5a66')); boot = tones(o.get('boot', '#5a3a28')); cape = tones(o['cape']) if o.get('cape') else None; gold = tones(o.get('trim', '#e8b230'))
    belt = tones('#6a4a2e'); skirt = tones(o['skirt']) if o.get('skirt') else None; apron = tones(o['apron']) if o.get('apron') else None
    eye = (40, 28, 40, 255); bob = 0; lean = 0
    if pose == 'idle': bob = 1 if t >= .5 else 0
    if pose == 'run': bob = (RUN_SIDE if face == 0 else [(0, 0, b) for *_, b in RUN_FRONT])[int(t * 6) % 6][2]
    if pose in ('guard', 'dash'): bob = 1
    if pose == 'atk': bob = 1 if t < .5 else 0; lean = 1
    if pose == 'dash': lean = 2
    if pose == 'hurt': lean = -1
    by = bob                                                         # everything above the hips moves with the bob
    if face == 0:
        # ---------------------------------------------------------- side, looking right
        ff, bf = ((0, 0), (0, 0))
        if pose == 'run': ff, bf, _ = RUN_SIDE[int(t * 6) % 6]
        if pose == 'dash': ff, bf = (-3, 1), (-5, 2)
        if pose == 'atk': ff, bf = (3, 0), (-3, 0)
        if pose == 'hurt': ff, bf = (2, 0), (-1, 0)
        if cape:
            fl = {'run': [1, 2, 1, 0, 1, 2][int(t * 6) % 6], 'dash': 4, 'atk': 2}.get(pose, 1 if (pose == 'idle' and t >= .5) else 0)
            for i, y in enumerate(range(15 + by, 23 + by)):
                x0 = 12 + lean - (i * (2 + fl)) // 7; f.box(x0, y, 14 + lean, y, cape, False); f.px(x0, y, cape[1])
        f.limb(13 + lean, 22, 13 + bf[0], 27 - bf[1], 3, [legs[1], legs[1], legs[1]], [boot[1], boot[1], boot[1]], 2)                    # far leg, in shadow
        if skirt is None:
            f.limb(16 + lean, 22, 16 + ff[0], 27 - ff[1], 3, legs, boot, 2); f.px(19 + ff[0], 27 - ff[1], boot[0])
        f.box(13 + lean, 15 + by, 19 + lean, 21 + by, shirt)
        if vest: f.box(13 + lean, 15 + by, 16 + lean, 20 + by, vest)
        if apron: f.box(16 + lean, 17 + by, 19 + lean, 24, apron)
        f.box(13 + lean, 20 + by, 19 + lean, 20 + by, belt, False)
        if skirt is not None:
            for i, y in enumerate(range(21 + by, 26)): f.box(12 + lean - i // 2, y, 20 + lean + i // 2, y, skirt, False); f.px(20 + lean + i // 2, y, skirt[1])
            f.box(14 + ff[0] // 2, 26, 16 + ff[0] // 2, 27, boot)
        if o.get('satchel'): f.box(12 + lean, 19 + by, 14 + lean, 22 + by, belt); f.px(13 + lean, 20 + by, gold[0])
        if o.get('hero'):                                                              # a strap across the chest, a deck box on the hip, a proper shoulder
            strap = tones('#7a5230'); deck = tones('#6a4ab0')
            for i in range(5): f.px(14 + lean + i, 15 + by + i, strap[0 if i % 2 else 1])
            f.box(16 + lean, 21 + by, 18 + lean, 23 + by, deck); f.px(17 + lean, 22 + by, gold[0]); f.px(16 + lean, 21 + by, deck[2])
            if vest: f.px(15 + lean, 15 + by, vest[2]); f.px(16 + lean, 15 + by, vest[2]); f.px(17 + lean, 16 + by, shirt[2])
        # the near arm
        sx, sy = 15 + lean, 16 + by; hx, hy = sx, sy + 6
        if pose == 'run': hx += [-2, -1, 1, 2, 1, -1][int(t * 6) % 6]
        if pose == 'atk': hx, hy = (sx + 7, sy + 1) if t < .5 else (sx + 6, sy + 4)
        if pose == 'guard': hx, hy = sx + 4, sy + 3
        if pose == 'dash': hx, hy = sx - 3, sy + 4
        if pose == 'hurt': hx, hy = sx - 2, sy - 2
        if pose == 'chan': hx, hy = sx + 3, sy - 6 - (1 if t >= .5 else 0)
        if pose == 'work': hx, hy = (sx + 3, sy - 5) if t < .5 else (sx + 5, sy + 3)
        if not o.get('noarms'): f.limb(sx, sy, hx, hy, 2, shirt, skin, 2)
        if pose == 'work' and not o.get('noarms'):                                                             # a hammer, raised and then brought down
            tw = tones('#7a5636'); ir = tones('#9a9aa2')
            if t < .5: f.limb(hx + 1, hy - 1, hx + 3, hy - 4, 1, tw); f.box(hx + 2, hy - 7, hx + 5, hy - 5, ir)
            else: f.limb(hx + 2, hy, hx + 4, hy + 1, 1, tw); f.box(hx + 4, hy, hx + 6, hy + 3, ir)
        if cape: f.box(13 + lean, 15 + by, 17 + lean, 15 + by, cape, False); f.px(17 + lean, 15 + by, gold[0])
        # head
        hx0 = 12 + lean + (1 if pose in ('atk', 'dash') else 0); hy0 = 6 + by
        f.px(16 + lean, 15 + by, skin[1])
        for y in range(9):
            for x in range(9):
                if (x in (0, 8) and y in (0, 8)) or (x == 0 and y == 7 and False): continue
                f.px(hx0 + x, hy0 + y, skin[0])
        for x in range(9):
            for y in range(9):
                if (x in (0, 8) and y in (0, 8)): continue
                top = y <= 2 or (y == 3 and x <= 5); back = x <= 2 and y <= 6
                if top or back: f.px(hx0 + x, hy0 + y, hair[2] if (y == 1 and 2 <= x <= 5) else (hair[1] if (x == 0 or (y == 3 and x <= 5) or (back and y == 6)) else hair[0]))
        f.px(hx0 + 3, hy0 + 5, skin[1])                                                  # ear
        for x in range(4, 9): f.px(hx0 + x, hy0 + 8, skin[1])
        if pose == 'hurt': f.px(hx0 + 5, hy0 + 5, eye); f.px(hx0 + 6, hy0 + 5, eye); f.px(hx0 + 7, hy0 + 5, eye)
        else: f.px(hx0 + 6, hy0 + 4, eye); f.px(hx0 + 6, hy0 + 5, eye); f.px(hx0 + 7, hy0 + 4, (255, 255, 255, 255))
        if o.get('blush', True): f.px(hx0 + 5, hy0 + 6, (236, 150, 136, 255))
        if o.get('pony'):
            sway = [0, 1, 1, 0, -1, -1][int(t * 6) % 6] if pose == 'run' else (2 if pose == 'dash' else 0)
            f.box(hx0 - 2 - sway // 2, hy0 + 3, hx0 - 1, hy0 + 5, hair); f.box(hx0 - 3 - sway, hy0 + 5, hx0 - 2, hy0 + 8, hair); f.px(hx0 - 1, hy0 + 3, gold[0])
        hat(f, o, 0, hx0, hy0, tones)
    else:
        # ---------------------------------------------------------- front (1) or back (2)
        lf = rf = 0
        if pose == 'run': lf, rf, _ = RUN_FRONT[int(t * 6) % 6]
        if pose == 'dash': lf = 2
        if cape and face == 1: f.box(11, 15 + by, 20, 17 + by, cape, False)
        if skirt is None:
            f.limb(13, 22, 13, 27 - lf, 3, legs, boot, 2); f.limb(17, 22, 17, 27 - rf, 3, legs, boot, 2)
        f.box(12, 15 + by, 19, 21 + by, shirt)
        if vest and face == 1: f.box(12, 15 + by, 13, 20 + by, vest); f.box(18, 15 + by, 19, 20 + by, vest)
        if vest and face == 2: f.box(12, 15 + by, 19, 20 + by, vest)
        if apron and face == 1: f.box(13, 17 + by, 18, 24, apron)
        f.box(12, 20 + by, 19, 20 + by, belt, False)
        if face == 1: f.px(15, 20 + by, gold[0]); f.px(16, 20 + by, gold[0])
        if skirt is not None:
            for i, y in enumerate(range(21 + by, 26)): f.box(12 - i // 2, y, 19 + i // 2, y, skirt, False); f.px(19 + i // 2, y, skirt[1])
            f.box(13, 26 - lf // 2, 14, 27 - lf // 2, boot); f.box(17, 26 - rf // 2, 18, 27 - rf // 2, boot)
        # arms
        la = ra = 0; lup = rup = False
        if pose == 'run': la, ra = (1 if rf else 0), (1 if lf else 0)
        if pose == 'atk': rup = t < .5; ra = 0 if t < .5 else 1
        if pose in ('chan',): rup = True
        if pose == 'hurt': lup = rup = True
        if pose == 'work': rup = t < .5
        if pose == 'guard': la = ra = -1
        if o.get('hero'):
            strap = tones('#7a5230'); deck = tones('#6a4ab0')
            for i in range(6): f.px((13 + i) if face == 1 else (18 - i), 15 + by + (i * 5) // 6, strap[0 if i % 2 else 1])
            if face == 1: f.box(18, 21 + by, 19, 23 + by, deck); f.px(18, 22 + by, gold[0])
            else: f.box(12, 21 + by, 13, 23 + by, deck)
            for x in (11, 20): f.px(x, 15 + by, shirt[2] if x == 11 else shirt[0]); f.px(x, 16 + by, shirt[1])       # shoulders, for the arms to hang from
        for side, x, up, d in ((0, 10, lup, la), (1, 20, rup, ra)):
            if o.get('noarms'): continue
            if up: f.limb(x, 16 + by, x + (-1 if side == 0 else 1), 10 + by, 2, shirt, skin, 2)
            else: f.limb(x, 16 + by, x, 21 + by - d, 2, shirt, skin, 2)
        if cape and face == 2:
            fl = 1 if (pose == 'run' and int(t * 6) % 2) or (pose == 'idle' and t >= .5) else (2 if pose == 'dash' else 0)
            for i, y in enumerate(range(15 + by, 24 + by)): w = i // 4 + fl * i // 8; f.box(12 - w, y, 19 + w, y, cape, False); f.px(19 + w, y, cape[1]); f.px(15, y, cape[1])
        if cape and face == 1: f.px(15, 15 + by, gold[0]); f.px(16, 15 + by, gold[0])
        # head
        hx0, hy0 = 11, 6 + by
        f.px(15, 15 + by, skin[1]); f.px(16, 15 + by, skin[1])
        for y in range(9):
            for x in range(10):
                if x in (0, 9) and y in (0, 8): continue
                isk = face == 1 and y >= 3 and 1 <= x <= 8
                if face == 1 and y == 3 and x in (1, 2, 4, 7, 8): isk = False              # a ragged fringe
                if isk: f.px(hx0 + x, hy0 + y, skin[0] if y < 8 else skin[1])
                else:
                    c = hair[0]
                    if y == 1 and 2 <= x <= 6: c = hair[2]
                    if x == 9 or (face == 2 and y == 8) or (face == 1 and y == 3): c = hair[1]
                    if face == 1 and y >= 7 and x in (0, 9): continue
                    if face == 2 and y == 8 and not o.get('long'): 
                        if 3 <= x <= 6: c = skin[1]
                    f.px(hx0 + x, hy0 + y, c)
        if face == 1:
            if pose == 'hurt':
                for x in (2, 3, 6, 7): f.px(hx0 + x, hy0 + 5, eye)
            else:
                for x in (3, 6): f.px(hx0 + x, hy0 + 4, eye); f.px(hx0 + x, hy0 + 5, eye)
                f.px(hx0 + 3, hy0 + 4, (255, 255, 255, 255)) if False else None
            if o.get('blush', True): f.px(hx0 + 2, hy0 + 6, (236, 150, 136, 255)); f.px(hx0 + 7, hy0 + 6, (236, 150, 136, 255))
            f.px(hx0 + 4, hy0 + 7, skin[1]); f.px(hx0 + 5, hy0 + 7, skin[1])
        if o.get('pony') and face == 2: f.box(14, hy0 + 7, 17, hy0 + 11, hair); f.box(15, hy0 + 11, 16, hy0 + 13, hair); f.box(14, hy0 + 7, 17, hy0 + 7, gold, False)
        if o.get('pony') and face == 1: f.box(20, hy0 + 4, 21, hy0 + 8, hair)
        hat(f, o, face, hx0, hy0, tones)
    return f.image()

def hat(f, o, face, hx0, hy0, tones):
    h = o.get('hat'); w = 9 if face == 0 else 10
    if not h: return
    c = tones(o.get('hatcol', '#e0c070')); band = tones(o.get('trim', '#e8b230'))
    if h == 'straw':
        f.box(hx0 - 3, hy0 + 2, hx0 + w + 2, hy0 + 2, c, False); f.box(hx0 - 2, hy0 + 1, hx0 + w + 1, hy0 + 1, c, False)
        f.box(hx0 + 1, hy0 - 2, hx0 + w - 2, hy0, c); f.box(hx0 + 1, hy0, hx0 + w - 2, hy0, band, False)
        for x in range(hx0 - 3, hx0 + w + 3): f.px(x, hy0 + 2, c[1])
    elif h == 'cap':
        f.box(hx0, hy0 - 1, hx0 + w - 1, hy0 + 1, c); f.box(hx0 + 1, hy0 - 2, hx0 + w - 2, hy0 - 2, c, False)
        if face == 0: f.box(hx0 + w, hy0 + 1, hx0 + w + 2, hy0 + 1, c, False)
        if face == 1: f.box(hx0 + 1, hy0 + 2, hx0 + w - 2, hy0 + 2, c, False); [f.px(x, hy0 + 2, c[1]) for x in range(hx0 + 1, hx0 + w - 1)]
    elif h == 'wizard':
        f.box(hx0 - 2, hy0 + 1, hx0 + w + 1, hy0 + 2, c, False)
        for i in range(9): half = (9 - i) * (w // 2) // 9; cx = hx0 + w // 2 + (i // 3 if face == 0 else 0); f.box(cx - half, hy0 - i, cx + half, hy0 - i, c, False); f.px(cx + half, hy0 - i, c[1])
        f.box(hx0, hy0, hx0 + w - 1, hy0, band, False)
    elif h == 'hood':
        for x in range(w):
            for y in range(-1, 4 if face != 2 else 9):
                if face == 1 and y >= 3 and 1 <= x <= w - 2: continue
                if face == 0 and y >= 3 and x >= 4: continue
                f.px(hx0 + x, hy0 + y, c[1] if x == w - 1 else c[0])

TALL_ROWS = (16, 17, 18, 23, 24, 25)
def tall(im):
    """The same figure at the tamer's height: three more rows of body and three of leg, in a 32 x 40 frame with the feet where they were."""
    out = Image.new('RGBA', (32, 40), (0, 0, 0, 0)); y = 40 - 32 - len(TALL_ROWS)
    for r in range(32):
        row = im.crop((0, r, 32, r + 1))
        for _ in range(2 if r in TALL_ROWS else 1): out.paste(row, (0, y)); y += 1
    return out

POSES = [('idle', 0), ('idle', .5)] + [('run', i / 6) for i in range(6)] + [('dash', 0), ('hurt', 0), ('atk', 0), ('atk', 1), ('guard', 0), ('chan', 0), ('chan', 1), ('work', 0), ('work', 1)]
PEOPLE = {
 'tamer': dict(hair='#a8502a', shirt='#f0e6cc', vest='#b8482a', legs='#35525e', boot='#5a3a28', cape='#2f8a84', satchel=True, pony=True, hero=True),
 'tamer_body': dict(hair='#a8502a', shirt='#f0e6cc', vest='#b8482a', legs='#35525e', boot='#5a3a28', cape='#2f8a84', satchel=True, pony=True, hero=True, noarms=True),      # the player in the world: arms are drawn in the game, holding whatever is held
 'villager_a': dict(hair='#3a2a22', shirt='#b8c8a0', legs='#6a5a4a', hat='straw', hatcol='#e0c070', trim='#b8482a', blush=False),
 'villager_b': dict(hair='#d8a040', shirt='#f0e8d8', skirt='#c87a5a', apron='#f6f0e0', pony=True),
 'villager_c': dict(hair='#8a8a92', shirt='#7a8ab0', legs='#4a4a5a', hat='cap', hatcol='#4a6a3a', skin='#c89870', vest='#4a5a80'),
 'villager_d': dict(hair='#2a1a1e', shirt='#e0d0a0', legs='#5a4a3a', skin='#8a5a3a', apron='#7a5636', blush=False),
 'merchant': dict(hair='#cfcfd8', shirt='#8a2a3a', legs='#3a2a5a', cape='#3a2a5a', hat='wizard', hatcol='#3a2a5a', trim='#f0c040', skin='#e0b088'),
 'trader': dict(hair='#2a2a32', shirt='#d8b060', vest='#8a3a2a', legs='#4a3a32', hat='cap', hatcol='#8a3a2a', skin='#c89870', pony=True),
}
import sys
if '--old' not in sys.argv: raise SystemExit('The townsfolk are drawn by gen_humans.py now. This file is kept for the figure the enemies are still built on (gen_enemies.py).')
for name, o in PEOPLE.items():
    big_ = name not in ('tamer', 'tamer_body'); fh_ = 40 if big_ else 32
    sh = Image.new('RGBA', (32 * len(POSES), fh_ * 3), (0, 0, 0, 0))
    for face in range(3):
        for i, (k, t) in enumerate(POSES): fr_ = person(o, face, k, t); sh.paste(tall(fr_) if big_ else fr_, (i * 32, face * fh_))
    sh.save(f'{OUT}/{name}.png')
import numpy as np
from scipy import ndimage
bad = 0
for name in PEOPLE:
    im = np.array(Image.open(f'{OUT}/{name}.png'))
    for face in range(3):
        for i in range(17):
            fh_ = im.shape[0] // 3; a = im[face * fh_:face * fh_ + fh_, i * 32:i * 32 + 32, 3] > 0; n = ndimage.label(a, structure=np.ones((3, 3)))[1]
            if n != 1: bad += 1; print('floating piece:', name, face, POSES[i])
print('frames with floating pieces:', bad)
pv = Image.new('RGBA', (32 * 17, 40 * 6), (98, 150, 84, 255))
for i, n in enumerate(['villager_a', 'villager_b', 'villager_c', 'villager_d', 'merchant', 'trader']): im = Image.open(f'{OUT}/{n}.png').crop((0, 0, 544, 40)); pv.paste(im, (0, i * 40), im)
pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save('/tmp/people.png')
