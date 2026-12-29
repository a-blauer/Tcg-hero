# 0.92.0: drawing one frame of a person: legs, boots, skirts, the torso in its outfit or armor, arms, the head and all that goes on it.
# o (what the person is): build, outfit ('vest' 'tunic' 'coat' 'dress' 'apron' 'robe' or 'a1'..'a6' for the hero's body armor),
# neck ('scarf' 'collar' None), deck (the hero's deck box on the hip), hair, beard, hat, helm (1..6), boots (0..6, the hero's greaves),
# arms (draw them: townsfolk yes, the hero no: the game draws the hero's), old, cols (material -> ramp for townsfolk).
from art92_people_heads import *
from art92_people_body import *

# armor by grade: the metal (or hide) and its trim. Grade names (src/db.gd GEAR_NAME): Leather, Iron, Steel, Mithril, Adamant, Starglass.
ARMOR = {1: ('wood_dark', 'wood', 'brass'), 2: ('iron', 'iron', 'iron'), 3: ('steel', 'steel', 'brass'), 4: ('mithril', 'mithril', 'crystal_blue'),
         5: ('leaf_dark', 'magic_green', 'magic_green'), 6: ('adamant', 'gold', 'magic_gold')}      # HELPER_RULES "Material colors": adamant is dark green; starglass is the violet ramp named 'adamant'
SLEEVE = {'tunic': 'coat', 'coat': 'coat', 'robe': 'coat', 'jerkin': 'skin'}      # 1.1.2: what the sleeves are (else the shirt): a dress has its blouse's, a jerkin has none
SKIRT = {'tunic': 4, 'coat': 7, 'dress': 8, 'apron': 6, 'robe': 9, 'jerkin': 1}      # 1.1.2: each outfit its own length, so each has its own outline


# ------------------------------------------------------------------ legs and boots
BOOT_S = ["3332..", "3322..", "33222.", "332222", "111111"]   # side on, facing right: the cuff, the shaft, the foot, the toe, the sole (0.92.0 round 2: chunkier)
BOOT_F = ["3332", "3221", "3221", "3221", "1111"]            # toward you: a pixel wider than the leg, a cuff at the top
BOOT_SC = ["332..", "3322.", "33222", "11111"]                # a child's: a row shorter
BOOT_FC = ["332", "3221", "3221", "1111"]


def boot_mat(o):
    g = int(o.get('boots', 0))
    if g >= 100: import art111_zone_sets as Z; return Z.SETS[g - 100]['mat'] if Z.SETS[g - 100]['greave'] in ('plate', 'spike') else Z.SETS[g - 100]['trim' if Z.SETS[g - 100]['greave'] == 'cuff' else 'mat']
    return ARMOR[g][0] if g else 'boot'


def greave(fig, view, x0, top, g, far=False, side=False):
    """What a grade of boot adds over the plain one: a cuff, knee plates, a glint. x0: the boot's left column, top: its top row."""
    if not g: return
    if g >= 100: import art111_zone_sets as Z; Z.greave(fig, view, x0, top, g - 100, far); return
    met, trim, acc = ARMOR[g]; d = 1 if far else 0
    if g == 1:                                                          # leather boots: a turned-down cuff
        for x in range(x0, x0 + 3): fig.put(x, top, 'wood', 3 - d)
        return
    for x in range(x0, x0 + 3): fig.put(x, top - 1, met, 3 - d); fig.put(x, top - 2, met, 2 - d)     # greaves run up the shin
    fig.put(x0, top - 2, met, 4 - d)
    if g >= 3: fig.put(x0 + 1, top - 3, trim if g != 4 else met, 4 - d)  # a knee cop
    if g >= 5: fig.put(x0 + 2, top, acc, 4 - d)                         # trim at the ankle
    if g == 6: fig.put(x0 + 1, top - 1, 'magic_gold', 4)               # starglass: a glint of light in the plate


def legs_front(fig, b, o, mat_legs='legs'):
    """Two legs and their boots, toward you or away. The hips first, full width, then each leg down to its boot."""
    feet = b.p['feet']; spread = feet[2]; child = b.child; bm = boot_mat(o); g = int(o.get('boots', 0))
    (l0, l1), (r0, r1) = b.B['legs']; top = b.hip
    hips = span_mask([(top, l0, r1)], fig); fig.fill(hips, mat_legs, col_tones(hips))
    tpl = BOOT_FC if child else BOOT_F; bh = len(tpl)
    for side, (a, c), lift in ((0, (l0 - spread, l1 - spread), feet[0]), (1, (r0 + spread, r1 + spread), feet[1])):
        btop = b.sole - bh + 1 - lift
        leg = span_mask([(y, a, c) for y in range(top + 1, btop)], fig)
        fig.fill(leg, mat_legs, col_tones(leg, 1, 0))                    # a narrow leg: lit on its left, one tone else (three tones across three pixels is noise)
        bx0 = X(a) - 1 if side == 0 else X(a)                           # each boot a pixel wider than its leg, on the outer side
        fig.blit(tpl, bx0, btop, bm)
        if not child: greave(fig, 'f', X(a), btop, g)


def legs_side(fig, b, o, mat_legs='legs', near_only=False):
    """Side on: the far leg (a tone darker), then the near leg over it, each from the hip to its boot, the knee bending when the foot is
    up. Returns the near leg's mask (its contour goes over the far leg)."""
    nd, nl, fd, fl = b.p['feet']; child = b.child; bm = boot_mat(o); g = int(o.get('boots', 0))
    sx0, sx1 = b.B['side']; hipx = (sx0 + sx1) // 2 + (1 if b.p.get('lunge') else 0)
    top = b.hip; tpl = BOOT_SC if child else BOOT_S; bh = len(tpl)
    hips = span_mask([(top, sx0, sx1)], fig); fig.fill(hips, mat_legs, col_tones(hips))
    near = None
    for far, dx, lift in ((True, fd, fl), (False, nd, nl)):
        if far and near_only: continue
        hx = hipx - (1 if far else 0)
        btop = b.sole - bh + 1 - lift
        a = (X(hx - 1), top + 1); c = (X(hx - 1 + dx), btop - 1)
        pts = [a, c]
        if lift >= 2 and not child: pts = [a, (X(hx - 1 + dx + 1), (top + btop) // 2), c]      # a lifted foot: the knee comes forward
        m = limb(fig, pts, mat_legs, width=3, tones=(3, 2), far=far, line=(mat_legs if not far else None))
        fig.blit(tpl, X(hx - 1 + dx), btop, bm, legend=None)
        if far:
            for yy in range(btop, btop + bh):
                for xx in range(X(hx - 1 + dx), X(hx - 1 + dx) + 6):
                    if fig.m[yy, xx] == bm: fig.t[yy, xx] = max(1, fig.t[yy, xx] - 1)
        if not child: greave(fig, 's', X(hx - 1 + dx), btop, g, far)
        if not far:
            near = m | span_mask([(y, hx - 1 + dx, hx + 4 + dx) for y in range(btop, btop + bh)], fig) & (fig.m == bm)
    return near


# ------------------------------------------------------------------ skirts (below the belt)
def skirt_front(fig, b, o, view):
    of = o.get('outfit', 'vest'); n = SKIRT.get(of, 0)
    if not n: return
    if b.child: n = max(1, n - 3)
    if of == 'apron' and view == 'b': return                             # an apron has no back
    top = b.belt + 1; sw = b.p['swing']
    if of == 'robe': n = b.sole - 2 - top + 1
    spans = []
    for i in range(n):
        y = top + i; w = 4 + min(2, (i + 1) // 2) if of == 'dress' else (4 + min(1, i // 3) if of == 'robe' else (5 if of in ('tunic', 'coat') else (4 if of == 'jerkin' else 3)))
        if of == 'apron': spans.append((y, -3, 2)); continue
        spans.append((y, -w, w - 1))
    m = span_mask(spans, fig)
    if of == 'coat' and view == 'f':                                    # a long coat hangs open at the front
        m &= ~span_mask([(top + i, -1, 0) for i in range(n)], fig)
    mat = 'coat'
    t = col_tones(m, 2, 1)
    fig.fill(m, mat, t)
    hem = span_mask([spans[-1]], fig) & m
    if of == 'dress': fig.fill(hem, 'shirt', col_tones(hem, 2, 1))
    elif of in ('robe', 'tunic'): fig.fill(hem, 'trim', col_tones(hem, 2, 1))
    if of == 'robe' and view == 'f':                                    # the robe's front band, hem to sash
        for i in range(n - 1): fig.put(X(-1), top + i, 'trim', 3); fig.put(X(0), top + i, 'trim', 2)
    if of == 'coat':                                                    # the coat's tails: a dark seam up the back, light edges on the open front
        if view == 'b':
            for i in range(1, n): fig.put(X(-1), top + i, mat, 1)
        else:
            for i in range(n): fig.put(X(-2), top + i, mat, 3); fig.put(X(1), top + i, mat, 1)
    if of == 'apron' and view == 'f':
        for y in range(top, top + n): fig.put(X(-3), y, 'coat', 3)
    # the folds of a long skirt: one darker line down from the waist, so it reads as cloth and not a box
    if of in ('dress', 'robe') and view in ('f', 'b'):
        for i in range(2, n - 1): fig.put(X(-2), top + i, mat, 1); fig.put(X(2), top + i, mat, 1)


def skirt_side(fig, b, o):
    of = o.get('outfit', 'vest'); n = SKIRT.get(of, 0)
    if not n or of == 'apron' and False: return
    if b.child: n = max(1, n - 3)
    top = b.belt + 1; sx0, sx1 = b.B['side']; sw = b.p['swing']
    if of == 'robe': n = b.sole - 2 - top + 1
    spans = []
    for i in range(n):
        y = top + i; back = sx0 - (min(2, (i + 1) // 2) if of == 'dress' else (1 if of in ('coat', 'tunic', 'robe') else 0)) - (sw if i >= n // 2 else 0)
        front = sx1 + (min(2, (i + 1) // 2) if of == 'dress' else (1 if of in ('tunic', 'robe') else 0))
        if of == 'apron': back = sx1 - 1; front = sx1 + 1
        if of == 'coat': front = sx0 + 2                                   # open at the front: only the back skirt shows side on
        spans.append((y, back, front))
    m = span_mask(spans, fig); fig.fill(m, 'coat', col_tones(m, 2, 1))
    hem = span_mask([spans[-1]], fig) & m
    if of == 'dress': fig.fill(hem, 'shirt', col_tones(hem, 2, 1))
    elif of in ('robe', 'tunic'): fig.fill(hem, 'trim', col_tones(hem, 2, 1))


# ------------------------------------------------------------------ the torso
def torso_front(fig, b, o, view):
    of = o.get('outfit', 'vest'); spans = b.torso_spans(); m = span_mask(spans, fig); top = b.sh; belt = b.belt
    tier = int(of[1:]) if of.startswith('a') and of[1:].isdigit() else 0
    t = col_tones(m, 2, 1)
    main = 'coat' if of in ('tunic', 'dress', 'robe', 'coat', 'jerkin') else 'shirt'
    fig.fill(m, main, t)
    mid = span_mask([(y, -1, 0) for y in range(top, belt)], fig) & m       # the middle two columns
    if of == 'vest' and view == 'f':
        fig.fill(m & ~mid, 'coat', t)
        for y in range(top + 1, belt): fig.put(X(-2), y, 'coat', 2); fig.put(X(1), y, 'coat', 1)      # the vest's open edges
    elif of == 'vest' and view == 'b': fig.fill(m, 'coat', t)
    elif of == 'coat' and view == 'f':
        fig.fill(mid, 'shirt', t)
        fig.put(X(-2), top + 1, 'coat', 4); fig.put(X(-2), top + 2, 'coat', 3); fig.put(X(1), top + 1, 'coat', 3)      # the lapels catch the light
    elif of in ('tunic', 'robe') and view == 'f':
        fig.put(X(-1), top, 'shirt', 3); fig.put(X(0), top, 'shirt', 2)                                         # a little of the shirt at the neck
    elif of == 'dress' and view == 'f':                                  # 1.1.2: a square neckline, the blouse showing in it
        for x in (-2, -1, 0, 1): fig.put(X(x), top, 'shirt', 3 if x < 0 else 2)
        fig.put(X(-1), top + 1, 'shirt', 3); fig.put(X(0), top + 1, 'shirt', 2)
    elif of == 'jerkin':                                                 # 1.1.2: a sleeveless leather jerkin: bare at the neck, laced down the front, studs at the shoulders
        if view == 'f':
            fig.put(X(-1), top, 'skin', 2); fig.put(X(0), top, 'skin', 2); fig.put(X(-1), top + 1, 'skin', 1)
            for y in range(top + 2, belt): fig.put(X(-1), y, 'coat', 1)
            for y in range(top + 2, belt, 2): fig.put(X(0), y, 'trim', 3)
        a0, a1 = spans[1][1], spans[1][2]
        fig.put(X(a0), top + 1, 'trim', 3); fig.put(X(a1), top + 1, 'trim', 2)
    elif of == 'apron':
        fig.fill(m, 'shirt', t)
        if view == 'f':
            bib = span_mask([(y, -2, 1) for y in range(top + 2, belt)], fig); fig.fill(bib, 'coat', col_tones(bib, 1, 1))
            fig.put(X(-2), top + 1, 'coat', 2); fig.put(X(1), top + 1, 'coat', 1)                               # its straps
    if view == 'f' and not tier:                                        # 0.92.0 (round 2): what makes an outfit look made: pockets, buttons, lacing, trim
        if of == 'vest': fig.put(X(-3), belt - 2, 'coat', 1); fig.put(X(-2), belt - 2, 'coat', 1); fig.put(X(2), belt - 2, 'coat', 1)      # pocket slits
        elif of == 'tunic':
            fig.put(X(-2), top, 'trim', 3); fig.put(X(1), top, 'trim', 3); fig.put(X(-1), top + 1, 'trim', 3); fig.put(X(0), top + 1, 'trim', 2)      # a trimmed neckline
            for yy in (top + 2, top + 3): fig.put(X(-1), yy, 'coat', 1)                              # and its slit, laced
        elif of == 'coat':
            for yy in (top + 2, top + 4): fig.put(X(-2), yy, 'trim', 3)                              # buttons down the front
            a0, a1 = spans[0][1], spans[0][2]
            fig.put(X(a0), top, 'coat', 4); fig.put(X(a0 + 1), top, 'coat', 4); fig.put(X(a1), top, 'coat', 3); fig.put(X(a1 - 1), top, 'coat', 3)      # the collar turned up
        elif of == 'dress':
            for yy in (top + 1, top + 3): fig.put(X(-1), yy, 'trim', 3); fig.put(X(0), yy, 'trim', 3)      # lacing on the bodice
        elif of == 'apron':
            for xx in (-2, -1, 0): fig.put(X(xx), belt + 2, 'coat', 3); fig.put(X(xx), belt + 3, 'coat', 1)      # a pocket on the apron
        if o.get('patch'): fig.put(X(1), belt - 3, 'cloth_brown', 2); fig.put(X(2), belt - 3, 'cloth_brown', 2); fig.put(X(1), belt - 2, 'cloth_brown', 2); fig.put(X(2), belt - 2, 'cloth_brown', 1)
    if tier: armor_front(fig, b, o, view, tier, m, t)
    # the belt and its buckle
    bm = span_mask([(belt, a, c) for (y, a, c) in spans if y == belt], fig)
    if of == 'dress': fig.fill(bm, 'shirt', col_tones(bm, 2, 1))          # a dress is tied with a sash, the color of its blouse
    elif of != 'robe' and tier not in (2, 3, 5, 6) and tier < 100:
        fig.fill(bm, 'belt', col_tones(bm, 2, 1))
        if view == 'f': fig.put(X(-1), belt, 'trim', 3); fig.put(X(0), belt, 'trim', 3)
    elif of == 'robe': fig.fill(bm, 'trim', col_tones(bm, 2, 1))
    # what is at the neck
    neck = o.get('neck')
    if neck == 'scarf' and not tier in (2, 3, 5, 6) and tier < 100:
        sc = span_mask([(top, -3, 2)] + ([(top + 1, -1, 1), (top + 2, 0, 1), (top + 3, 0, 1)] if view == 'f' else [(top + 1, -2, 1)]), fig)
        fig.fill(sc, 'scarf', col_tones(sc, 2, 1))
        if view == 'f': fig.put(X(0), top + 3, 'scarf', 1); fig.put(X(1), top + 3, 'scarf', 1)
    elif neck == 'collar' and view == 'f':
        for x, tt in ((-2, 4), (-1, 3), (0, 3), (1, 2)): fig.put(X(x), top, 'shirt', tt)
    elif neck == 'fur':                                                  # 1.24.0: a thick fur collar lying on the shoulders
        a0, a1 = spans[0][1], spans[0][2]; fr = span_mask([(top - 1, a0 + 1, a1 - 1), (top, a0 - 1, a1 + 1), (top + 1, a0 - 1, a1 + 1)] + ([(top + 2, a0, a0 + 2), (top + 2, a1 - 2, a1)] if view == 'f' else [(top + 2, a0 + 1, a1 - 1)]), fig)
        fig.fill(fr, 'fur_cream', col_tones(fr, 3, 2))
        for x in range(a0 - 1, a1 + 2, 2): fig.put(X(x), top + 1, 'fur_cream', 1)
    if o.get('mask') and view == 'f':                                    # 1.24.0: a spore mask hanging at the chest: teal, with a filter on each side
        for y in (top + 2, top + 3):
            for x in range(-2, 2): fig.put(X(x), y, 'cloth_teal', 3 if x < 0 else 2)
        for x in (-3, 2): fig.put(X(x), top + 3, 'iron', 4); fig.put(X(x), top + 4, 'iron', 2)
        fig.put(X(-1), top + 4, 'cloth_teal', 1); fig.put(X(0), top + 4, 'cloth_teal', 1); fig.put(X(-2), top + 2, 'magic_green', 3); fig.put(X(1), top + 2, 'magic_green', 3)
    if o.get('rope'):                                                    # 1.24.0: a coil of rope worn across the body
        n = belt - top
        for i in range(n):
            x = (-3 + int(i * 6 / max(1, n - 1))) * (1 if view == 'f' else -1); fig.put(X(x), top + i, 'straw', 4 if i % 2 else 3); fig.put(X(x + 1), top + i, 'straw', 2)
    n_ = o.get('named') or {}
    if n_.get('epaulettes'):                                             # 1.25.0: gold at the shoulders; a shawl; steel over the chest and a cloak on one shoulder
        a0, a1 = spans[0][1], spans[0][2]
        for x in (a0 - 1, a0, a1, a1 + 1): fig.put(X(x), top, 'gold', 4 if x < 0 else 3); fig.put(X(x), top + 1, 'gold', 2 if x % 2 else 3)
    if n_.get('shawl'):
        a0, a1 = spans[0][1], spans[0][2]; sw = span_mask([(top, a0, a1), (top + 1, a0 - 1, a1 + 1), (top + 2, a0 - 1, a1 + 1), (top + 3, a0, a1)], fig); fig.fill(sw, n_['shawl'], col_tones(sw, 2, 1))
        for x in range(a0, a1 + 1, 2): fig.put(X(x), top + 4, n_.get('fringe', n_['shawl']), 3)
        if view == 'f': fig.put(X(-1), top + 2, 'gold', 4); fig.put(X(0), top + 2, 'gold', 3)
    if n_.get('plate'):
        a0, a1 = spans[0][1], spans[0][2]
        if view == 'f':
            pm = span_mask([(y, -2, 1) for y in range(top, belt)], fig); fig.fill(pm, 'steel', col_tones(pm, 2, 1)); fig.put(X(-1), top + 1, 'steel', 4)
        for y in range(top, belt + 3): fig.put(X(a1), y, 'cloth_red', 2); fig.put(X(a1 + 1), y, 'cloth_red', 1); fig.put(X(a1 - 1), y, 'cloth_red', 3)
        for x in (a0 - 1, a0, a0 + 1): fig.put(X(x), top, 'steel', 4); fig.put(X(x), top + 1, 'steel', 3); fig.put(X(x), top + 2, 'steel', 1)
    if n_.get('sash') and view == 'f':
        for i in range(belt - top): fig.put(X(-3 + i), top + i, n_['sash'], 3); fig.put(X(-2 + i), top + i, n_['sash'], 2)
    if n_.get('medal') and view == 'f': fig.put(X(-1), top + 3, 'gold', 4); fig.put(X(0), top + 3, 'gold', 3); fig.put(X(-1), top + 4, 'gold', 3); fig.put(X(0), top + 4, 'gold', 2)
    if n_.get('stripes'):
        for y in range(top + 1, belt, 2):
            for x in range(spans[1][1], spans[1][2] + 1):
                if fig.m[y, X(x)] == main: fig.put(X(x), y, n_['stripes'], 3 if x < 0 else 2)
    if o.get('deck') and view == 'f':                                    # the deck box on the hip
        for y in (belt, belt + 1):
            for x in (spans[-1][2], spans[-1][2] + 1): fig.put(X(x), y, 'cloth_purple', 3 if y == belt else 2)
    return m


def armor_front(fig, b, o, view, tier, m, t):
    if tier >= 100: import art111_zone_sets as Z; Z.body_front(fig, b, o, view, tier - 100, m, t); return
    met, trim, acc = ARMOR[tier]; top = b.sh; belt = b.belt; spans = b.torso_spans()
    if tier == 1:                                                        # leather jerkin: hide over the shirt, a strap across, stitches
        body = m & ~span_mask([(top, -1, 0)], fig)
        fig.fill(body, met, t)
        if view == 'f':
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(-3 + i), y, 'wood', 3)                       # the strap, shoulder to hip
            fig.put(X(2), top + 3, 'brass', 4)
        else:
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(2 - i), y, 'wood', 3)
        return
    lift = {4: 1, 6: 1}.get(tier, 0)                                    # mithril and starglass shine: a tone lighter all over
    plate = m.copy(); fig.fill(plate, met, np.minimum(t + lift, 5))
    # pauldrons: a plate on each shoulder, wider than the body; adamant's are great slabs
    a0, a1 = spans[1][1], spans[1][2]; big = 1 if tier in (5, 6) else 0
    pl = span_mask([(top, a0 - 1 - big, a0 + 1), (top + 1, a0 - 1 - big, a0 + 1), (top, a1 - 1, a1 + 1 + big), (top + 1, a1 - 1, a1 + 1 + big)] + ([(top + 2, a0 - 2, a0), (top + 2, a1, a1 + 2)] if big else []), fig)
    if tier == 4: pl = np.zeros_like(pl)
    tp = col_tones(pl, 1, 1, lit=4, mid=3, dark=2); fig.fill(pl, met, tp)
    if tier == 5:                                                        # adamant: green-black slabs edged with sharp green crystal
        for (x, y) in ((a0 - 2, top + 2), (a1 + 2, top + 2), (a0 - 1, top), (a1 + 1, top)): fig.put(X(x), y, 'magic_green', 4)
    if tier == 6:                                                        # starglass: violet crystal points rising off the shoulders, a star at each tip
        for x in (a0 - 1, a1 + 1): fig.put(X(x), top - 1, 'adamant', 4); fig.put(X(x), top - 2, 'magic_gold', 4)
    if tier == 4:                                                        # mithril: a bright rim along the top, catching the light
        for x in range(spans[0][1], spans[0][2] + 1): fig.put(X(x), top, met, 5 if x < 0 else 4)
    if tier == 4:                                                        # mithril mail: rings in rows, a pattern meant to be seen
        for y in range(top + 2, belt, 2):                                # every other row a shade darker: rows of rings
            for x in range(-5, 5):
                if m[y, X(x)]: fig.put(X(x), y, met, max(1, int(t[y, X(x)]) - 1))
        for x in range(-2, 2): fig.put(X(x), top, 'crystal_blue', 3 if x < 0 else 2)                               # a collar with a blue sheen
    if tier == 4 and view == 'f': fig.put(X(-1), top + 2, 'crystal_blue', 4); fig.put(X(0), top + 2, 'crystal_blue', 3)      # a sapphire at the collar
    if tier in (2, 3, 5, 6) and view == 'f':
        for y in range(top + 1, belt - 1): fig.put(X(-1), y, met, 4 if tier >= 3 else 3)                            # the ridge down the breastplate
        fig.put(X(-3), top + 2, met, 4)
    if tier == 2:
        for x in (-3, 2): fig.put(X(x), top + 3, 'iron', 4)                                                           # rivets
    if tier == 3:
        fig.put(X(-1), top + 1, 'brass', 4); fig.put(X(0), top + 1, 'brass', 3)                                        # a brass gorget
    if tier == 5 and view == 'f':                                        # adamant: a green crystal set in the chest, sharp and bright
        fig.put(X(-1), top + 2, 'magic_green', 4); fig.put(X(0), top + 2, 'magic_green', 2); fig.put(X(-1), top + 3, 'magic_green', 2)
    if tier == 6:                                                        # starglass: pale crystal plate lit from within, stars caught in it
        for x in range(spans[1][1], spans[1][2] + 1): fig.put(X(x), belt - 1, 'gold', 3 if x < 0 else 2)
        if view == 'f':
            fig.put(X(-1), top + 2, 'magic_gold', 4); fig.put(X(0), top + 2, 'magic_violet', 4); fig.put(X(-1), top + 3, 'magic_violet', 4); fig.put(X(0), top + 3, 'magic_violet', 3)
            fig.put(X(-3), top + 4, 'magic_gold', 4); fig.put(X(2), top + 1, 'magic_gold', 4)
    # a faulds band at the belt, in the metal (adamant's a heavy plate a tone lighter than the body, a crystal at its buckle)
    bm = span_mask([(belt, a, c) for (y, a, c) in spans if y == belt], fig)
    fig.fill(bm, met, col_tones(bm, 2, 1, lit=4, mid=3, dark=2) if tier == 5 else col_tones(bm, 2, 1, lit=3, mid=2, dark=1))
    if tier == 5 and view == 'f': fig.put(X(-1), belt, 'magic_green', 3)


def torso_side(fig, b, o):
    of = o.get('outfit', 'vest'); sx0, sx1 = b.B['side']; top = b.sh; belt = b.belt; dx = b.dx
    tier = int(of[1:]) if of.startswith('a') and of[1:].isdigit() else 0
    spans = [(top, sx0 + 1 + dx, sx1 + dx)] + [(y, sx0 + dx, sx1 + dx) for y in range(top + 1, belt + 1)]
    if b.B.get('bust'): spans += [(top + 1, sx1 + 1 + dx, sx1 + 1 + dx), (top + 2, sx1 + 1 + dx, sx1 + 1 + dx)]
    if b.B.get('belly'): spans += [(y, sx1 + 1 + dx, sx1 + 1 + dx) for y in range(top + 2, belt)]
    m = span_mask(spans, fig); t = col_tones(m, 2, 1)
    main = 'coat' if of in ('tunic', 'dress', 'robe', 'coat', 'vest', 'jerkin') else 'shirt'
    fig.fill(m, main, t)
    front = span_mask([(y, sx1 + dx, sx1 + 1 + dx) for y in range(top + 1, belt)], fig) & m      # the open front: a strip of shirt
    if of in ('vest', 'coat'): fig.fill(front, 'shirt', 2)
    if of == 'apron':
        fig.fill(front, 'coat', 2)
    if tier >= 100:
        import art111_zone_sets as Z; Z.body_side(fig, b, tier - 100, m, t, sx0, sx1, dx); return m
    if tier:
        met, trim, acc = ARMOR[tier]
        fig.fill(m, met, t)
        if tier == 1:
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(sx0 + dx + min(i, 4)), y, 'wood', 3)
        elif tier == 4:
            for y in range(top + 2, belt, 2):
                for x in range(sx0 + dx, sx1 + dx + 2):
                    if m[y, X(x)]: fig.put(X(x), y, met, max(1, int(t[y, X(x)]) - 1))
        else:
            pl = span_mask([(top, sx0 + dx, sx0 + 2 + dx), (top + 1, sx0 - 1 + dx, sx0 + 2 + dx)], fig)
            fig.fill(pl, met, col_tones(pl, 1, 1, lit=4, mid=3, dark=2))
            if tier == 5: fig.put(X(sx1 + dx), top + 2, 'magic_green', 4)
            if tier == 6: fig.put(X(sx1 + dx), top + 2, 'magic_gold', 4)
    bm = span_mask([(belt, sx0 + dx, sx1 + dx)], fig)
    if of == 'robe': fig.fill(bm, 'trim', col_tones(bm, 2, 1))
    elif of == 'dress': fig.fill(bm, 'shirt', col_tones(bm, 2, 1))
    elif tier == 5: fig.fill(bm, 'leaf_dark', col_tones(bm, 2, 1, lit=4, mid=3, dark=2)); fig.put(X(sx1 + dx), belt, 'magic_green', 3)     # adamant: the heavy plate band, its crystal
    elif tier == 6: fig.fill(bm, 'adamant', col_tones(bm, 2, 1)); fig.put(X(sx1 + dx), belt, 'magic_gold', 4)
    elif tier in (2, 3, 4): fig.fill(bm, ARMOR[tier][1], col_tones(bm, 2, 1))
    else: fig.fill(bm, 'belt', col_tones(bm, 2, 1)); fig.put(X(sx1 + dx), belt, 'trim', 4)
    neck = o.get('neck')
    if neck == 'scarf' and tier in (0, 1, 4):
        sc = span_mask([(top, sx0 + 1 + dx, sx1 + dx), (top + 1, sx1 + dx, sx1 + 1 + dx), (top + 2, sx1 + dx, sx1 + dx)], fig)      # wound at the neck, its end hanging at the front
        fig.fill(sc, 'scarf', col_tones(sc, 2, 1))
    elif neck == 'collar': fig.put(X(sx1 + dx), top, 'shirt', 4)
    elif neck == 'fur':
        fr = span_mask([(top - 1, sx0 + 1 + dx, sx1 + dx), (top, sx0 + dx, sx1 + 1 + dx), (top + 1, sx0 + dx, sx1 + 1 + dx), (top + 2, sx1 - 1 + dx, sx1 + 1 + dx)], fig); fig.fill(fr, 'fur_cream', col_tones(fr, 3, 2))
        for x in range(sx0 + dx, sx1 + dx + 1, 2): fig.put(X(x), top + 1, 'fur_cream', 1)
    if o.get('mask'):
        for y in (top + 2, top + 3): fig.put(X(sx1 + dx), y, 'cloth_teal', 3); fig.put(X(sx1 + 1 + dx), y, 'cloth_teal', 2)
        fig.put(X(sx1 + dx), top + 4, 'iron', 3)
    if o.get('rope'):
        for i in range(belt - top): x = sx0 + dx + min(i, sx1 - sx0); fig.put(X(x), top + i, 'straw', 4 if i % 2 else 3); fig.put(X(x + 1), top + i, 'straw', 2)
    n_ = o.get('named') or {}
    if n_.get('epaulettes'):
        for x in range(sx0 + 1 + dx, sx1 + 1 + dx): fig.put(X(x), top, 'gold', 4 if x % 2 else 3)
    if n_.get('shawl'):
        sw = span_mask([(top, sx0 + dx, sx1 + dx), (top + 1, sx0 + dx, sx1 + 1 + dx), (top + 2, sx0 + dx, sx1 + 1 + dx), (top + 3, sx0 + dx, sx1 + dx)], fig); fig.fill(sw, n_['shawl'], col_tones(sw, 2, 1))
        for x in range(sx0 + dx, sx1 + dx + 1, 2): fig.put(X(x), top + 4, n_.get('fringe', n_['shawl']), 3)
    if n_.get('plate'):
        for y in range(top, belt): fig.put(X(sx1 + dx), y, 'steel', 3); fig.put(X(sx1 - 1 + dx), y, 'steel', 2)
        for y in range(top, belt + 3): fig.put(X(sx0 + dx), y, 'cloth_red', 2); fig.put(X(sx0 + 1 + dx), y, 'cloth_red', 3)
    if n_.get('stripes'):
        for y in range(top + 1, belt, 2):
            for x in range(sx0 + dx, sx1 + dx + 1):
                if fig.m[y, X(x)] in ('coat', 'shirt'): fig.put(X(x), y, n_['stripes'], 2)
    if o.get('deck'):
        for y in (belt, belt + 1):
            fig.put(X(sx0 + dx), y, 'cloth_purple', 3 if y == belt else 2); fig.put(X(sx0 + 1 + dx), y, 'cloth_purple', 3 if y == belt else 2)
    return m


# ------------------------------------------------------------------ arms (townsfolk, and the hero's arms layer)
def arm_pts(b, which):
    """The arm's joints: shoulder, (elbow), hand. which 0: the main arm, 1: the other."""
    (sx, sy) = b.shoulders()[which]; p = b.p; h = p['hands']; L = 4 if b.child else 5
    if b.view == 's':
        dx, dy = (h[0], h[1]) if which == 0 else (h[2], h[3])
        hand = (X(sx) + dx, sy + L + dy)
        if dy <= -3:                                                    # a raised arm bends at the elbow
            el = (X(sx) + max(1, dx // 2 + 1), sy + 3)
            return [(X(sx), sy), el, hand]
        return [(X(sx), sy), hand]
    dy = h[0] if which == (0 if b.view == 'f' else 1) else h[1]
    out = -1 if sx < 0 else 1
    hand = (X(sx) + (out * min(2, -dy // 3) if dy < -2 else 0), sy + L + dy)
    if dy <= -4:
        el = (X(sx) + out * 2, sy + 3); return [(X(sx), sy), el, (X(sx) + out * 0, sy + L + dy)]
    return [(X(sx), sy), hand]


def arm(fig, b, which, sleeve, glove='skin', far=False, behind=False):
    pts = arm_pts(b, which)
    m = limb(fig, pts[:-1] + [(pts[-1][0], pts[-1][1] - 1)], sleeve, width=2, tones=(3, 2), far=far, line=None if behind else sleeve)
    hx, hy = pts[-1]
    hm = np.zeros((fig.h, fig.w), bool); ht = np.zeros((fig.h, fig.w), np.int8)
    ox = -1 if (b.view != 's' and arm_pts(b, which)[0][0] < CX) else 0     # 0.92.0 (round 2): a chunky 3 x 3 fist, a little outward of the sleeve
    for dy in range(3):
        for dx in range(3):
            x, y = hx + ox + dx, hy + dy
            if 0 <= x < fig.w and 0 <= y < fig.h: hm[y, x] = True; ht[y, x] = (3 if dx + dy <= 1 else (1 if dx + dy >= 4 else 2)) - (1 if far else 0)
    if not behind: fig.contour(hm, glove, 0)
    fig.fill(hm, glove, np.maximum(ht, 1))
    return m | hm


# ------------------------------------------------------------------ the whole figure
def figure(o, view, frame, parts=('body', 'arms', 'head', 'ears', 'hair', 'beard', 'eyewear', 'hat', 'helm'), low=False):
    """One frame of a person. parts: which parts to draw (the hero's layers leave some out)."""
    ramps = dict(KEY); ramps.update(o.get('cols', {}))
    fig = Fig(ramps); b = Body(view, frame, o.get('build', 'a'), o)
    sleeve = SLEEVE.get(o.get('outfit', 'vest'), 'shirt')
    draw_arms = 'arms' in parts and o.get('arms', True)
    hair = o.get('hair', 'short') if 'hair' in parts else None
    if hair == 'bald': hair = None
    if hair and o.get('hat') == 'hood' and 'hat' in parts and hair in ('crest', 'pony', 'lowpony', 'twin', 'pigtails', 'braid', 'bun', 'buns', 'topknot', 'afro', 'spiky'): hair = 'short'      # 1.17.0: tucked in under a hood
    # what hangs behind everything: long hair and tails, seen from the front
    if hair and view == 'f': hair_under(fig, hair, b)
    if view == 's':
        if draw_arms: arm(fig, b, 1, sleeve, far=True, behind=True)
        if 'body' in parts:
            legs_side(fig, b, o); skirt_side(fig, b, o); torso_side(fig, b, o)
        if 'head' in parts: hm = head(fig, view, b.hx, b.hy, bald=(o.get('hair') == 'bald' and 'hair' in parts) or (o.get('hair') == 'bald' and o.get('arms')), jaw=jaw_of(o, b.fem, b.child)); o.get('ears') == 'pointed' and 'ears' in parts and pointed_ears(fig, view, b.hx, b.hy); o.get('earrings') and 'ears' in parts and ear_rings(fig, view, b.hx, b.hy, o['earrings']); fig.contour(hm, 'skin', 0); face(fig, view, b.hx, b.hy, b.p['expr'], age=o.get('old', 0), o=o)
        if 'beard' in parts and o.get('beard', 'none') != 'none': beard(fig, view, o['beard'], b)
        if 'eyewear' in parts and o.get('eyewear', 'none') != 'none': eyewear(fig, view, b.hx, b.hy, o['eyewear'])      # 0.92.11
        if hair: hair_over(fig, hair, view, b, low)
        if 'hat' in parts and o.get('hat'): hat(fig, o['hat'], view, b, o)
        if 'hat' in parts and o.get('goggles'): goggles(fig, view, b, o['goggles'])
        if 'hat' in parts and o.get('named'): marks(fig, view, b, o['named'])
        if 'helm' in parts and o.get('helm'): helm(fig, int(o['helm']), view, b)
        if draw_arms: arm(fig, b, 0, sleeve)
    else:
        if 'body' in parts:
            legs_front(fig, b, o); skirt_front(fig, b, o, view); torso_front(fig, b, o, view)
        if draw_arms:
            for k in (0, 1): arm(fig, b, k, sleeve)
        if 'head' in parts: hm = head(fig, view, b.hx, b.hy, bald=(o.get('hair') == 'bald' and 'hair' in parts) or (o.get('hair') == 'bald' and o.get('arms')), jaw=jaw_of(o, b.fem, b.child)); o.get('ears') == 'pointed' and 'ears' in parts and pointed_ears(fig, view, b.hx, b.hy); o.get('earrings') and 'ears' in parts and ear_rings(fig, view, b.hx, b.hy, o['earrings']); fig.contour(hm, 'skin', 0); face(fig, view, b.hx, b.hy, b.p['expr'], age=o.get('old', 0), o=o)
        if 'beard' in parts and o.get('beard', 'none') != 'none': beard(fig, view, o['beard'], b)
        if 'eyewear' in parts and o.get('eyewear', 'none') != 'none': eyewear(fig, view, b.hx, b.hy, o['eyewear'])      # 0.92.11
        if hair: hair_over(fig, hair, view, b, low)
        if 'hat' in parts and o.get('hat'): hat(fig, o['hat'], view, b, o)
        if 'hat' in parts and o.get('goggles'): goggles(fig, view, b, o['goggles'])
        if 'hat' in parts and o.get('named'): marks(fig, view, b, o['named'])
        if 'helm' in parts and o.get('helm'): helm(fig, int(o['helm']), view, b)
    return fig


def frame_img(o, view, frame, **kw):
    return figure(o, view, frame, **kw).render()


def sheet_of(o, **kw):
    return frame_sheet([[frame_img(o, v, f, **kw) for f in range(17)] for v in VIEWS])
