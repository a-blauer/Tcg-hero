"""The tamer, redrawn: 32 x 40 frames, about three heads tall, three facings, seventeen poses.
The body has no arms: the game draws them, from the shoulders to whatever the hands hold.
What is worn is drawn in layers, so each piece of gear shows on the body:
  hero_body_<0..6>.png   the body in each body armour (0: the shopkeeper's own vest)
  hero_helm_<1..6>.png   only the helm, to lay over the head
  hero_boots_<1..6>.png  only the boots, to lay over the feet
  hero_full.png          the body with arms hanging, for places that show the tamer standing still"""
import os
from PIL import Image
from gen_people import Fig, tones, LINE, RUN_SIDE, RUN_FRONT, POSES
OUT = '../assets/actors'; H = 40; GY = 37

class F40(Fig):
    def image(s):
        im = Image.new('RGBA', (32, H), (0, 0, 0, 0)); px = im.load()
        for (x, y), c in s.p.items():
            if 0 <= x < 32 and 0 <= y < H: px[x, y] = c
        for (x, y) in list(s.p):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in s.p and 0 <= q[0] < 32 and 0 <= q[1] < H: px[q[0], q[1]] = LINE
        return im

SKIN = tones('#f2c9a0'); HAIR = tones('#a8502a'); SHIRT = tones('#f0e6cc'); LEGS = tones('#35525e'); BOOT = tones('#5a3a28'); CAPE = tones('#2f8a84'); GOLD = tones('#e8b230')
BELT = tones('#6a4a2e'); DECK = tones('#6a4ab0'); EYE = (40, 28, 40, 255); WHITE = (255, 255, 255, 255)
# body armour: main, trim, accent (None: the plain vest over a shirt)
ARMOUR = [None, ('#8a5a34', '#c89a5a', '#5a3a22'), ('#9aa2b0', '#5a6270', '#d8dee8'), ('#9aa2b0', '#e8b230', '#fff2b0'), ('#6ad0d8', '#e8fbff', '#2a8a98'), ('#cfd8f0', '#8ab0ff', '#ffffff'), ('#3a2a6a', '#c8a8ff', '#f0e8ff')]
BOOTS = [None, '#7a5230', '#8a92a0', '#b89a3a', '#4ab8c4', '#b8c4e4', '#4a3a8a']

def pose_vars(face, pose, t):
    bob = 0; lean = 0
    if pose == 'idle': bob = 1 if t >= .5 else 0
    if pose == 'run': bob = (RUN_SIDE if face == 0 else [(0, 0, b) for *_, b in RUN_FRONT])[int(t * 6) % 6][2]
    if pose in ('guard', 'dash'): bob = 1
    if pose == 'atk': bob = 1 if t < .5 else 0; lean = 1
    if pose == 'dash': lean = 2
    if pose == 'hurt': lean = -1
    return bob, lean

def legs_side(f, pose, t, lean, legs, boot, only_boots=False):
    ff, bf = (0, 0), (0, 0)
    if pose == 'run': ff, bf, _ = RUN_SIDE[int(t * 6) % 6]
    if pose == 'dash': ff, bf = (-3, 1), (-6, 2)
    if pose == 'atk': ff, bf = (4, 0), (-3, 0)
    if pose == 'hurt': ff, bf = (2, 0), (-1, 0)
    if pose == 'guard': ff, bf = (2, 0), (-2, 0)
    dk = [legs[1]] * 3; bdk = [boot[1]] * 3
    for (x0, off, lm, bm, near) in ((13 + lean, bf, dk, bdk, False), (16 + lean, ff, legs, boot, True)):
        x1 = x0 - lean + off[0]; y1 = GY - 1 - off[1]; n = y1 - 28
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / max(1, n)); y = 28 + i; isb = i > n - 3
            if isb or not only_boots:
                m = bm if isb else lm
                for k in range(3): f.px(x + k, y, m[1] if k == 2 else (m[2] if (isb and i == n - 2 and near) else m[0]))
            if not isb and not only_boots and near and i == 3: f.px(x + 1, y, lm[1])                    # the knee
        f.px(x1 + 3, y1, bm[0]); f.px(x1 + 3, y1 + 1, bm[1])                                               # the toe
        for k in range(4): f.px(x1 + k, y1 + 1, bm[1])                                                     # the sole

def legs_front(f, pose, t, legs, boot, only_boots=False):
    lf = rf = 0
    if pose == 'run': lf, rf, _ = RUN_FRONT[int(t * 6) % 6]
    if pose == 'dash': lf = 2
    for (x0, up) in ((12, lf), (17, rf)):
        y1 = GY - up
        for y in range(28, y1 + 1):
            isb = y > y1 - 3
            if isb or not only_boots:
                m = boot if isb else legs
                for k in range(3): f.px(x0 + k, y, m[1] if k == 2 else (m[2] if (isb and y == y1 - 2) else m[0]))
        for k in range(3): f.px(x0 + k, y1, boot[1])

def torso(f, face, by, lean, tier):
    a = ARMOUR[tier]; x0 = 13 + lean if face == 0 else 12; x1 = 19 + lean if face == 0 else 19; y0 = 19 + by; y1 = 27 + by
    if a is None:
        vest = tones('#b8482a')
        f.box(x0, y0, x1, y1, SHIRT)
        if face == 0: f.box(x0, y0, x0 + 3, y1 - 1, vest); f.px(x0 + 3, y0 + 1, vest[2]); [f.px(x0 + 4, y, SHIRT[1]) for y in range(y0 + 2, y1, 2)]
        elif face == 1: f.box(x0, y0, x0 + 2, y1 - 1, vest); f.box(x1 - 2, y0, x1, y1 - 1, vest); [f.px(15 + (y % 2), y, SHIRT[1]) for y in range(y0 + 2, y1 - 1, 2)]; f.px(x0 + 2, y0 + 1, vest[2])
        else: f.box(x0, y0, x1, y1 - 1, vest)
        strap = tones('#7a5230')
        if face == 0: [f.px(x0 + 1 + i, y0 + i, strap[i % 2]) for i in range(6)]
        elif face == 1: [f.px(x0 + 1 + i, y0 + (i * 7) // 6, strap[i % 2]) for i in range(7)]
    else:
        m = tones(a[0]); tr = tones(a[1]); ac = tones(a[2])
        f.box(x0, y0, x1, y1, m)
        for y in range(y0 + 1, y1): f.px(x0 + 1, y, m[2]); f.px(x1, y, m[1])                               # a lit edge and a dark one: it is solid
        if tier == 1:                                                                                      # leather: stitched down the front, a strap across
            for y in range(y0 + 1, y1, 2): f.px((x0 + 4) if face == 0 else 15, y, tr[0])
            if face != 2: [f.px(x0 + 1 + i, y0 + i, ac[0]) for i in range(6)]
        else:                                                                                              # plate: a chest piece, a band at the waist, trim at the collar
            f.box(x0 + 1, y0 + 2, x1 - 1, y0 + 4, [m[2], m[0], m[2]], False); f.box(x0, y1 - 2, x1, y1 - 2, tr, False); f.box(x0, y0, x1, y0, tr, False)
            if face == 1: f.px(15, y0 + 3, ac[0]); f.px(16, y0 + 3, ac[0])
            if tier >= 4: f.px(x0 + 2, y0 + 5, ac[2] if tier != 6 else ac[0]); f.px(x1 - 2, y0 + 6, ac[2] if tier != 6 else ac[0])
            if tier == 6: f.px(x0 + 4, y0 + 2, WHITE); f.px(x0 + 1, y0 + 6, ac[0])
        if tier >= 2:                                                                                      # pauldrons
            if face == 0: f.box(x0 + 1, y0 - 1, x0 + 4, y0 + 1, [tr[0], tr[1], tr[2]])
            else: f.box(x0 - 1, y0 - 1, x0 + 1, y0 + 1, tr); f.box(x1 - 1, y0 - 1, x1 + 1, y0 + 1, tr)
    f.box(x0, y1, x1, y1, BELT, False)
    if face == 0: f.px(x1 - 1, y1, GOLD[0]); f.box(x0 + 3, y1 + 1, x0 + 5, y1 + 3, DECK); f.px(x0 + 4, y1 + 2, GOLD[0]); f.px(x0 + 3, y1 + 1, DECK[2])      # the deck box, always on the hip
    elif face == 1: f.px(15, y1, GOLD[0]); f.px(16, y1, GOLD[0]); f.box(18, y1 + 1, 19, y1 + 3, DECK); f.px(18, y1 + 2, GOLD[0])
    else: f.box(12, y1 + 1, 13, y1 + 3, DECK)
    if a is None and face != 0:
        for x in (x0 - 1, x1 + 1): f.px(x, y0, SHIRT[2] if x < 16 else SHIRT[0]); f.px(x, y0 + 1, SHIRT[1])       # shoulders, for the arms to hang from

def head(f, face, pose, by, lean):
    if face == 0:
        hx = 12 + lean + (1 if pose in ('atk', 'dash') else 0); hy = 9 + by
        f.px(16 + lean, 18 + by, SKIN[1]); f.px(17 + lean, 18 + by, SKIN[1])
        for y in range(9):
            for x in range(9):
                if x in (0, 8) and y in (0, 8): continue
                f.px(hx + x, hy + y, SKIN[0])
        for y in range(9):
            for x in range(9):
                if x in (0, 8) and y in (0, 8): continue
                top = y <= 2 or (y == 3 and x <= 6) or (y == 4 and x == 6); back = x <= 2 and y <= 7
                if top or back: f.px(hx + x, hy + y, HAIR[2] if (y == 1 and 2 <= x <= 6) else (HAIR[1] if (x == 0 or (y == 3 and x <= 5) or (back and y == 7)) else HAIR[0]))
        f.px(hx + 3, hy + 5, SKIN[1]); f.px(hx + 3, hy + 6, SKIN[1])                                       # ear
        for x in range(4, 8): f.px(hx + x, hy + 8, SKIN[1])
        f.px(hx + 8, hy + 6, SKIN[0]); f.px(hx + 9, hy + 6, SKIN[1])                                       # nose
        if pose == 'hurt': [f.px(hx + x, hy + 5, EYE) for x in (5, 6, 7)]
        else: f.px(hx + 6, hy + 4, EYE); f.px(hx + 6, hy + 5, EYE); f.px(hx + 7, hy + 4, WHITE); f.px(hx + 5, hy + 3, HAIR[1]); f.px(hx + 7, hy + 3, HAIR[1])
        f.px(hx + 5, hy + 6, (236, 150, 136, 255)); f.px(hx + 7, hy + 7, (190, 110, 100, 255) if pose in ('atk', 'hurt') else SKIN[1])
        sway = [0, 1, 1, 0, -1, -1][0] if pose != 'run' else 0
        f.box(hx - 2, hy + 3, hx - 1, hy + 5, HAIR); f.box(hx - 3 - (2 if pose == 'dash' else 0), hy + 5, hx - 2, hy + 9, HAIR); f.px(hx - 3, hy + 10, HAIR[1]); f.px(hx - 1, hy + 3, GOLD[0])
        return hx, hy
    hx, hy = 11, 9 + by
    f.px(15, 18 + by, SKIN[1]); f.px(16, 18 + by, SKIN[1])
    for y in range(9):
        for x in range(10):
            if x in (0, 9) and y in (0, 8): continue
            isk = face == 1 and y >= 3 and 1 <= x <= 8
            if face == 1 and y == 3 and x in (1, 2, 4, 7, 8): isk = False
            if face == 1 and y == 4 and x in (1, 8): isk = False
            if isk: f.px(hx + x, hy + y, SKIN[0] if y < 8 else SKIN[1])
            else:
                c = HAIR[0]
                if y == 1 and 2 <= x <= 7: c = HAIR[2]
                if x == 9 or (face == 2 and y == 8) or (face == 1 and y == 3): c = HAIR[1]
                if face == 1 and y >= 7 and x in (0, 9): continue
                f.px(hx + x, hy + y, c)
    if face == 1:
        if pose == 'hurt': [f.px(hx + x, hy + 5, EYE) for x in (2, 3, 6, 7)]
        else:
            for x in (3, 6): f.px(hx + x, hy + 5, EYE); f.px(hx + x, hy + 6, EYE); f.px(hx + x, hy + 4, HAIR[1])
            f.px(hx + 3, hy + 5, EYE); f.px(hx + 2, hy + 5, WHITE) if False else None
        f.px(hx + 2, hy + 7, (236, 150, 136, 255)); f.px(hx + 7, hy + 7, (236, 150, 136, 255)); f.px(hx + 4, hy + 7, (200, 120, 104, 255)); f.px(hx + 5, hy + 7, (200, 120, 104, 255))
        f.box(20, hy + 4, 21, hy + 9, HAIR)
    else: f.box(14, hy + 7, 17, hy + 12, HAIR); f.box(15, hy + 12, 16, hy + 15, HAIR); f.box(14, hy + 7, 17, hy + 7, GOLD, False)
    return hx, hy

def helm(f, face, hx, hy, tier):
    w = 9 if face == 0 else 10
    if tier == 1:                                                                                          # a leather cap
        c = tones('#8a5a34'); f.box(hx, hy - 1, hx + w - 1, hy + 2, c); f.box(hx + 1, hy - 2, hx + w - 2, hy - 2, c, False); f.box(hx, hy + 2, hx + w - 1, hy + 2, tones('#5a3a22'), False)
    elif tier in (2, 3):                                                                                   # an iron helm, open at the face; gilt, with a crest
        c = tones('#9aa2b0'); tr = tones('#e8b230' if tier == 3 else '#5a6270')
        f.box(hx, hy - 1, hx + w - 1, hy + 3, c); f.box(hx + 1, hy - 2, hx + w - 2, hy - 2, c, False); f.box(hx, hy + 3, hx + w - 1, hy + 3, tr, False)
        if face == 0: f.box(hx, hy + 3, hx + 3, hy + 7, c); f.px(hx + w - 1, hy + 4, tr[0]); f.px(hx + w - 1, hy + 5, tr[0])
        elif face == 1: f.box(hx, hy + 3, hx, hy + 7, c); f.box(hx + w - 1, hy + 3, hx + w - 1, hy + 7, c); f.box(hx + 4, hy + 3, hx + 5, hy + 5, tr, False)
        else: f.box(hx, hy + 3, hx + w - 1, hy + 8, c)
        if tier == 3:
            for i in range(4): f.px(hx + w // 2 - 1 + (0 if face else -i // 2), hy - 3 - i, (200, 60, 50, 255)); f.px(hx + w // 2 + (0 if face else -i // 2), hy - 3 - i, (150, 40, 40, 255))
    elif tier == 4:                                                                                        # a prism circlet: the hair still shows
        c = tones('#e8fbff'); f.box(hx, hy + 2, hx + w - 1, hy + 3, c, False); f.box(hx, hy + 3, hx + w - 1, hy + 3, tones('#6ad0d8'), False)
        if face != 2: f.px(hx + (w - 3 if face == 0 else w // 2), hy + 2, (120, 240, 255, 255)); f.px(hx + (w - 3 if face == 0 else w // 2 - 1), hy + 1, (255, 154, 232, 255))
    elif tier == 5:                                                                                        # moonsilver, winged
        c = tones('#cfd8f0'); bl = tones('#8ab0ff')
        f.box(hx, hy - 1, hx + w - 1, hy + 3, c); f.box(hx + 1, hy - 2, hx + w - 2, hy - 2, c, False); f.box(hx, hy + 3, hx + w - 1, hy + 3, bl, False)
        if face == 0: f.box(hx, hy + 3, hx + 2, hy + 7, c); [f.px(hx + 1 - i, hy - 2 - i, c[2]) for i in range(4)]; [f.px(hx + 2 - i, hy - 1 - i, c[0]) for i in range(4)]
        else:
            for sx, d in ((hx, -1), (hx + w - 1, 1)): [f.px(sx + d * (1 + i // 2), hy - i, c[2]) for i in range(5)]; [f.px(sx + d * (i // 2), hy - i, c[0]) for i in range(4)]
            if face == 2: f.box(hx, hy + 3, hx + w - 1, hy + 8, c)
    elif tier == 6:                                                                                        # a starglass crown
        c = tones('#3a2a6a'); v = tones('#c8a8ff')
        f.box(hx, hy, hx + w - 1, hy + 3, c); f.box(hx, hy + 3, hx + w - 1, hy + 3, v, False)
        for x in range(hx, hx + w, 3): f.px(x, hy - 1, c[0]); f.px(x, hy - 2, v[0]); f.px(x + 1, hy - 1, c[1])
        f.px(hx + 2, hy + 1, WHITE); f.px(hx + w - 3, hy + 2, v[2])
        if face == 2: f.box(hx, hy + 3, hx + w - 1, hy + 8, c); f.px(hx + 4, hy + 5, WHITE)

def cape(f, face, pose, t, by, lean):
    if face == 0:
        fl = {'run': [1, 2, 1, 0, 1, 2][int(t * 6) % 6], 'dash': 5, 'atk': 2}.get(pose, 1 if (pose == 'idle' and t >= .5) else 0)
        for i, y in enumerate(range(19 + by, 30 + by)):
            x0 = 12 + lean - (i * (2 + fl)) // 8; f.box(x0, y, 14 + lean, y, CAPE, False); f.px(x0, y, CAPE[1])
            if i % 3 == 2: f.px(x0 + 1, y, CAPE[2])
    elif face == 1: f.box(10, 19 + by, 21, 21 + by, CAPE, False)

def cape_over(f, face, pose, t, by, lean):
    if face == 0: f.box(13 + lean, 18 + by, 18 + lean, 19 + by, CAPE, False); f.px(18 + lean, 19 + by, GOLD[0]); f.px(13 + lean, 19 + by, CAPE[1])       # the scarf at the neck, with its clasp
    elif face == 1: f.box(12, 18 + by, 19, 19 + by, CAPE, False); f.px(15, 19 + by, GOLD[0]); f.px(16, 19 + by, GOLD[0]); f.px(12, 19 + by, CAPE[1])
    else:
        fl = 1 if (pose == 'run' and int(t * 6) % 2) or (pose == 'idle' and t >= .5) else (2 if pose == 'dash' else 0)
        for i, y in enumerate(range(18 + by, 31 + by)):
            w = i // 5 + fl * i // 10; f.box(12 - w, y, 19 + w, y, CAPE, False); f.px(19 + w, y, CAPE[1]); f.px(15, y, CAPE[1])
            if i % 4 == 3: f.px(13 - w, y, CAPE[2])

def hero(face, pose, t, tier=0, layer='body', arms=False):
    f = F40(); by, lean = pose_vars(face, pose, t)
    if layer == 'boots':
        b = tones(BOOTS[tier]); (legs_side(f, pose, t, lean, LEGS, b, True) if face == 0 else legs_front(f, pose, t, LEGS, b, True)); return f.image()
    if layer == 'helm':
        g = F40(); hx, hy = head(g, face, pose, by, lean); helm(f, face, hx, hy, tier); return f.image()
    cape(f, face, pose, t, by, lean)
    (legs_side(f, pose, t, lean, LEGS, BOOT) if face == 0 else legs_front(f, pose, t, LEGS, BOOT))
    torso(f, face, by, lean, tier)
    if arms:
        if face == 0: f.limb(15 + lean, 20 + by, 15 + lean, 28 + by, 2, SHIRT, SKIN, 2)
        else: f.limb(10, 20 + by, 10, 28 + by, 2, SHIRT, SKIN, 2); f.limb(20, 20 + by, 20, 28 + by, 2, SHIRT, SKIN, 2)
    cape_over(f, face, pose, t, by, lean)
    head(f, face, pose, by, lean)
    return f.image()

def sheet(**kw):
    sh = Image.new('RGBA', (32 * len(POSES), H * 3), (0, 0, 0, 0))
    for face in range(3):
        for i, (k, t) in enumerate(POSES): sh.paste(hero(face, k, t, **kw), (i * 32, face * H))
    return sh

if __name__ == '__main__':
    import sys
    if '--old' not in sys.argv: raise SystemExit('The tamer is drawn by gen_humans.py now.')
    for tier in range(7): sheet(tier=tier).save(f'{OUT}/hero_body_{tier}.png')
    for tier in range(1, 7): sheet(tier=tier, layer='helm').save(f'{OUT}/hero_helm_{tier}.png'); sheet(tier=tier, layer='boots').save(f'{OUT}/hero_boots_{tier}.png')
    sheet(arms=True).save(f'{OUT}/hero_full.png')
    pv = Image.new('RGBA', (32 * 9, H * 4), (98, 150, 84, 255))
    for r, tier in enumerate((0, 2, 4, 6)):
        b = Image.open(f'{OUT}/hero_body_{tier}.png')
        for i, (fr, face) in enumerate(((0, 0), (3, 0), (5, 0), (8, 0), (10, 0), (0, 1), (3, 1), (0, 2), (4, 2))):
            c = b.crop((fr * 32, face * H, fr * 32 + 32, face * H + H)); pv.paste(c, (i * 32, r * H), c)
            if tier:
                for lay in ('boots', 'helm'):
                    o = Image.open(f'{OUT}/hero_{lay}_{tier}.png').crop((fr * 32, face * H, fr * 32 + 32, face * H + H)); pv.paste(o, (i * 32, r * H), o)
    pv.resize((pv.width * 4, pv.height * 4), Image.NEAREST).save('/tmp/hero2.png'); print('hero sheets written')
