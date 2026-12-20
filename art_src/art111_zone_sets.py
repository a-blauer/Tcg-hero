# 1.1.1: the two sets of armor of each zone (src/db.gd ZONE_SETS), each drawn as itself: its own helm, its own cut of body armor, its own
# shoulders, chest device, belt and boots. Set n is zone * 2 (+1 for the light set); in the game its pieces are numbered 100 + n.
# art92_people_draw.py and art92_people_heads.py hand anything numbered 100 or more to the three functions at the foot of this file.
import numpy as np
from art92_people_body import X, span_mask, col_tones

def S(mat, trim, acc, base, pauld, emblem, helm, orn, hm=None, tasset='none', collar='none', cape=None, greave='plate', cover=True):
    return dict(mat=mat, trim=trim, acc=acc, base=base, pauld=pauld, emblem=emblem, helm=helm, orn=orn, hm=hm or mat, tasset=tasset, collar=collar, cape=cape, greave=greave, cover=cover)

SETS = [
    # meadow: Meadowguard, Wildflower
    S('leaf', 'brass', 'petal_yellow', 'plate', 'leaf', 'flower', 'open', [('band', 'brass'), ('flower', 'petal_yellow')], tasset='plates'),
    S('cloth_green', 'straw', 'petal_white', 'cloth', 'none', 'flower', 'hat', [('band', 'cloth_green'), ('flowers', 'petal_white')], hm='straw', tasset='skirt', greave='cuff'),
    # forest: Thornbark, Mosswalker
    S('bark', 'leaf_dark', 'magic_green', 'plate', 'spike', 'leaf', 'great', [('antlers', 'bark_pale')], tasset='plates'),
    S('leaf_dark', 'bark_pale', 'leaf', 'leather', 'leaf', 'none', 'hood', [('leaf', 'leaf')], collar='scarf', greave='wrap'),
    # autumn: Harvest, Scarecrow
    S('copper', 'leaf_autumn', 'leaf_gold', 'scale', 'round', 'wheat', 'open', [('band', 'leaf_autumn'), ('plume', 'leaf_gold')], tasset='plates'),
    S('cloth_orange', 'straw', 'leaf_red', 'cloth', 'fur', 'patch', 'cone', [('band', 'leaf_red')], tasset='skirt', collar='ruff', greave='cuff'),
    # coast: Tideguard, Driftweave
    S('water_teal', 'silver', 'foam', 'scale', 'shell', 'wave', 'open', [('band', 'silver'), ('fin', 'foam')], tasset='plates'),
    S('cloth_teal', 'salt', 'crystal_pink', 'cloth', 'none', 'wave', 'turban', [('shell', 'crystal_pink')], collar='scarf', cape='salt', greave='wrap'),
    # swamp: Bogiron, Mirefoot
    S('rust', 'reed', 'magic_green', 'plate', 'slab', 'rivets', 'great', [('horns_s', 'reed')], tasset='plates'),
    S('grass_swamp', 'mud', 'water_swamp', 'leather', 'none', 'none', 'cap', [('bumps', 'water_swamp')], tasset='skirt', greave='cuff'),
    # fungal: Sporeshell, Glowcap
    S('moss_fungal', 'petal_violet', 'magic_pink', 'plate', 'round', 'spots', 'mush', [('spots', 'magic_pink')], hm='petal_violet', tasset='skirt'),
    S('cloth_purple', 'moss_fungal', 'magic_teal', 'cloth', 'none', 'spots', 'hood', [('shrooms', 'magic_teal')], collar='ruff', greave='wrap'),
    # steppe: Windrider, Nomad
    S('wheat', 'brass', 'cloth_red', 'scale', 'round', 'none', 'open', [('band', 'brass'), ('tail', 'cloth_red')], cape='cloth_red', tasset='plates'),
    S('leather', 'fur_cream', 'cloth_blue', 'leather', 'fur', 'none', 'furhat', [('band', 'leather'), ('feather', 'cloth_blue')], hm='fur_cream', collar='ruff', greave='fur'),
    # desert: Sunforged, Dunecloak
    S('gold', 'sandstone', 'magic_gold', 'plate', 'slab', 'sun', 'great', [('rays', 'magic_gold')], tasset='skirt', cape='cloth_teal'),
    S('sand', 'cloth_white', 'cloth_teal', 'cloth', 'none', 'none', 'turban', [('gem', 'cloth_teal'), ('drape', 'cloth_white')], hm='cloth_white', cape='cloth_white', collar='scarf', greave='wrap'),
    # barrens: Bonewall, Dustwalker
    S('salt', 'barrens', 'ember', 'plate', 'bone', 'ribs', 'skull', [('horns', 'barrens')], tasset='plates', greave='spike'),
    S('barrens', 'cloth_brown', 'salt', 'leather', 'bone', 'none', 'hood', [('goggles', 'leather')], collar='scarf', greave='wrap'),
    # volcanic: Emberplate, Cinderwrap
    S('obsidian', 'ember', 'fire', 'plate', 'flame', 'flame', 'great', [('horns_s', 'ember'), ('flame', 'fire')], tasset='plates', greave='spike'),
    S('basalt', 'cloth_red', 'lava', 'cloth', 'none', 'flame', 'turban', [('band', 'cloth_red'), ('gem', 'lava')], collar='scarf', cape='cloth_red', greave='wrap'),
    # crystal: Prismguard, Glimmerweave
    S('crystal_blue', 'silver', 'light_magic', 'plate', 'crystal', 'gem', 'open', [('band', 'silver'), ('spires', 'light_magic')], tasset='plates'),
    S('crystal_violet', 'cloth_white', 'crystal_pink', 'mail', 'crystal', 'gem', 'circlet', [('gem', 'crystal_pink'), ('wings', 'cloth_white')], hm='silver', tasset='skirt', cover=False, greave='cuff'),
    # tundra: Frostbound, Snowstalker
    S('ice', 'steel', 'snow', 'plate', 'slab', 'flake', 'great', [('horns', 'steel'), ('furrim', 'snow')], cape='fur_cream', tasset='plates', collar='ruff', greave='fur'),
    S('fur_cream', 'ice', 'cloth_blue', 'leather', 'fur', 'none', 'furhat', [('ears', 'fur_cream'), ('band', 'cloth_blue')], collar='ruff', tasset='skirt', greave='fur'),
]


# ------------------------------------------------------------------ the body, from the front and from behind
EMBLEM = {      # a device on the chest: (dx, dy, which colour: 'a' accent / 't' trim, tone)
    'flower': [(-1, 2, 'a', 4), (0, 2, 'a', 3), (-1, 3, 'a', 3), (-2, 3, 'a', 4), (0, 3, 'a', 2), (-1, 4, 't', 3)],
    'leaf': [(-1, 2, 'a', 4), (0, 3, 'a', 3), (-1, 3, 'a', 3), (-2, 4, 'a', 2), (-1, 4, 'a', 4)],
    'wheat': [(-1, 2, 'a', 4), (-2, 3, 'a', 3), (0, 3, 'a', 3), (-1, 3, 'a', 4), (-1, 4, 'a', 3), (-1, 5, 'a', 2)],
    'patch': [(-3, 3, 'a', 3), (-2, 3, 'a', 2), (-3, 4, 'a', 2), (1, 2, 't', 3), (2, 2, 't', 4), (1, 3, 't', 2)],
    'wave': [(-3, 3, 'a', 4), (-2, 2, 'a', 4), (-1, 3, 'a', 3), (0, 2, 'a', 4), (1, 3, 'a', 3), (2, 2, 'a', 3)],
    'rivets': [(-3, 2, 't', 4), (2, 2, 't', 4), (-3, 4, 't', 3), (2, 4, 't', 3), (-1, 3, 'a', 4)],
    'spots': [(-3, 2, 'a', 4), (1, 2, 'a', 3), (-1, 4, 'a', 4), (2, 4, 'a', 3)],
    'sun': [(-1, 3, 'a', 4), (0, 3, 'a', 4), (-1, 2, 'a', 3), (-2, 3, 'a', 3), (1, 3, 'a', 2), (-1, 4, 'a', 3), (0, 4, 'a', 2), (-3, 2, 'a', 2), (2, 2, 'a', 2)],
    'ribs': [(-3, 2, 't', 2), (-2, 2, 't', 2), (1, 2, 't', 1), (2, 2, 't', 1), (-3, 4, 't', 2), (-2, 4, 't', 2), (1, 4, 't', 1), (2, 4, 't', 1), (-1, 3, 'a', 3)],
    'flame': [(-1, 2, 'a', 4), (-1, 3, 'a', 4), (0, 3, 'a', 3), (-2, 4, 'a', 3), (-1, 4, 'a', 4), (0, 4, 'a', 2), (-2, 3, 't', 3)],
    'gem': [(-1, 2, 'a', 4), (0, 2, 'a', 3), (-1, 3, 'a', 3), (0, 3, 'a', 2), (-2, 2, 't', 4), (1, 3, 't', 3)],
    'flake': [(-1, 3, 'a', 4), (-2, 2, 'a', 3), (0, 2, 'a', 3), (-2, 4, 'a', 3), (0, 4, 'a', 2), (-1, 2, 'a', 2), (-1, 4, 'a', 2)],
    'none': [],
}


def _pattern(fig, m, t, s):
    """The body's own surface, by its make."""
    base = s['base']; mat = s['mat']
    ys, xs = np.nonzero(m)
    if base == 'plate': fig.fill(m, mat, np.minimum(t + (1 if mat in ('gold', 'ice', 'crystal_blue') else 0), 5))
    elif base == 'scale':                                              # scales: a chequer of two tones, row over row
        fig.fill(m, mat, t)
        for y, x in zip(ys, xs):
            if (x + y) % 2 == 0: fig.put(x, y, mat, max(1, int(t[y, x]) - 1))
    elif base == 'mail':                                               # rings in rows
        fig.fill(m, mat, np.minimum(t + 1, 5))
        for y, x in zip(ys, xs):
            if y % 2 == 0: fig.put(x, y, mat, max(1, int(t[y, x])))
    else: fig.fill(m, mat, t)                                          # leather and cloth: plain, their seams drawn after


def _pauldrons(fig, s, top, sides, view):
    """sides: [(column of the shoulder's outer edge, +1 or -1 for which way is out)]"""
    kind = s['pauld']; mat = s['mat']; trim = s['trim']; acc = s['acc']
    if kind == 'none': return
    for (a, out) in sides:
        lit = 4 if out < 0 else 3
        cols = [a + out, a, a - out]
        pm = {'round': trim, 'slab': mat, 'spike': mat, 'fur': 'fur_cream' if trim != 'fur_cream' and mat != 'fur_cream' else 'snow', 'leaf': acc if kind == 'leaf' and s['base'] != 'plate' else trim, 'shell': trim, 'crystal': mat, 'bone': 'salt' if mat != 'salt' else trim, 'flame': mat}[kind]
        for c in cols: fig.put(X(c), top, pm, lit); fig.put(X(c), top + 1, pm, lit - 1)
        if kind == 'slab':
            fig.put(X(a + 2 * out), top, pm, lit - 1); fig.put(X(a + 2 * out), top + 1, pm, lit - 1); fig.put(X(a + out), top + 2, pm, 2); fig.put(X(a + 2 * out), top + 2, pm, 2); fig.put(X(a + 2 * out), top - 1, trim, lit); fig.put(X(a + out), top - 1, trim, lit)
        elif kind == 'spike':
            fig.put(X(a + out), top - 1, trim, 4); fig.put(X(a + 2 * out), top - 2, trim, 4); fig.put(X(a + 2 * out), top, trim, 3)
        elif kind == 'fur':
            fig.put(X(a + 2 * out), top + 1, pm, 4); fig.put(X(a + out), top - 1, pm, 4); fig.put(X(a), top + 2, pm, 3); fig.put(X(a + out), top + 2, pm, 2)
        elif kind == 'leaf':
            fig.put(X(a + 2 * out), top - 1, pm, 4); fig.put(X(a + 2 * out), top, pm, 3); fig.put(X(a + out), top + 2, pm, 2); fig.put(X(a), top, pm, 2)
        elif kind == 'shell':
            fig.put(X(a + 2 * out), top + 1, pm, 3); fig.put(X(a + out), top, pm, 5); fig.put(X(a - out), top, pm, 2); fig.put(X(a + out), top + 2, pm, 2)
        elif kind == 'crystal':
            fig.put(X(a + out), top - 1, acc, 4); fig.put(X(a + out), top - 2, acc, 3); fig.put(X(a), top - 1, acc, 2); fig.put(X(a + 2 * out), top, acc, 3)
        elif kind == 'bone':
            fig.put(X(a + 2 * out), top, pm, 4); fig.put(X(a + 3 * out), top - 1, pm, 4); fig.put(X(a + out), top + 2, pm, 2)
        elif kind == 'flame':
            fig.put(X(a + out), top - 1, acc, 4); fig.put(X(a + out), top - 2, acc, 3); fig.put(X(a + 2 * out), top - 1, s['trim'], 3); fig.put(X(a), top, s['trim'], 4)


def body_front(fig, b, o, view, n, m, t):
    s = SETS[n]; mat = s['mat']; trim = s['trim']; acc = s['acc']; top = b.sh; belt = b.belt; spans = b.torso_spans(); a0, a1 = spans[1][1], spans[1][2]
    back = view != 'f'
    _pattern(fig, m, t, s)
    if s['base'] == 'plate' and not back:
        for y in range(top + 1, belt - 1): fig.put(X(-1), y, mat, 4)                       # the ridge down a breastplate
    if s['base'] == 'leather':
        if not back:
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(-3 + i), y, trim, 3)   # a strap from shoulder to hip
            fig.put(X(2), top + 3, acc, 4)
        else:
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(2 - i), y, trim, 3)
    if s['base'] == 'cloth' and not back:                                              # a wrapped front: the lapel crossing to the hip
        for i, y in enumerate(range(top, belt)):
            fig.put(X(min(2, -1 + i)), y, trim, 4 if i < 2 else 3)
        fig.put(X(-1), top, trim, 4); fig.put(X(0), top, trim, 3)
    if not back:
        for (dx, dy, which, tone) in EMBLEM[s['emblem']]:
            if m[top + dy, X(dx)]: fig.put(X(dx), top + dy, acc if which == 'a' else trim, tone)
    # the belt, and what hangs from it
    bm = span_mask([(belt, a, c) for (y, a, c) in spans if y == belt], fig)
    fig.fill(bm, trim, col_tones(bm, 2, 1, lit=4, mid=3, dark=2))
    if not back: fig.put(X(-1), belt, acc, 4)
    ba = [a for (y, a, c) in spans if y == belt]; bc = [c for (y, a, c) in spans if y == belt]
    if ba:
        l, r = ba[0], bc[0]
        if s['tasset'] == 'plates':
            for x in (l, l + 1, r - 1, r): fig.put(X(x), belt + 1, mat, 3 if x <= l + 1 else 2)
            fig.put(X(l), belt + 2, mat, 2); fig.put(X(r), belt + 2, mat, 1)
        elif s['tasset'] == 'skirt':
            for x in range(l, r + 1): fig.put(X(x), belt + 1, mat, 3 if x < l + 2 else (1 if x == r else 2))
            for x in range(l, r + 1, 2): fig.put(X(x), belt + 2, mat, 2)
            for x in (l, r): fig.put(X(x), belt + 2, mat, 2)
    _pauldrons(fig, s, top, [(a0, -1), (a1, 1)], view)
    if s['collar'] == 'ruff':
        fm = 'fur_cream' if mat != 'fur_cream' else 'snow'
        for x in range(spans[0][1], spans[0][2] + 1): fig.put(X(x), top, fm, 4 if (x % 2 == 0) else 3)
    elif s['collar'] == 'scarf':
        for x in range(spans[0][1], spans[0][2] + 1): fig.put(X(x), top, acc, 4 if x < 0 else 3)
        if not back:
            for y in range(top + 1, top + 4): fig.put(X(2), y, acc, 3 if y < top + 3 else 2)
    if s['cape']:
        cp = s['cape']
        if back:                                                                       # from behind, the cape is most of what you see
            for y in range(top + 1, belt + 4):
                w0 = a0 - (1 if y > top + 2 else 0); w1 = a1 + (1 if y > top + 2 else 0)
                for x in range(w0, w1 + 1): fig.put(X(x), y, cp, 4 if x <= w0 + 1 else (2 if x >= w1 else 3))
            for x in range(a0, a1 + 1, 3): fig.put(X(x), belt + 3, cp, 2)
            for x in range(a0, a1 + 1): fig.put(X(x), top + 1, trim, 4 if x < 0 else 3)   # its clasp band across the shoulders
        else:                                                                          # from the front, its edges hang behind either arm
            for y in range(top + 2, belt + 3): fig.put(X(a0 - 2), y, cp, 3); fig.put(X(a1 + 2), y, cp, 2)


def body_side(fig, b, n, m, t, sx0, sx1, dx):
    s = SETS[n]; mat = s['mat']; trim = s['trim']; acc = s['acc']; top = b.sh; belt = b.belt
    _pattern(fig, m, t, s)
    if s['base'] == 'leather':
        for i, y in enumerate(range(top + 1, belt)): fig.put(X(sx0 + dx + min(i, 4)), y, trim, 3)
    if s['base'] == 'cloth':
        for y in range(top, belt): fig.put(X(sx1 + dx), y, trim, 3)
    if s['pauld'] != 'none':
        save = dict(s); _pauldrons(fig, s, top, [(sx0 + dx + 1, -1)], 's')
    bm = span_mask([(belt, sx0 + dx, sx1 + dx)], fig); fig.fill(bm, trim, col_tones(bm, 2, 1, lit=4, mid=3, dark=2)); fig.put(X(sx1 + dx), belt, acc, 4)
    if s['tasset'] == 'plates':
        for x in (sx0 + dx, sx0 + dx + 1): fig.put(X(x), belt + 1, mat, 3)
        fig.put(X(sx1 + dx), belt + 1, mat, 2); fig.put(X(sx0 + dx), belt + 2, mat, 2)
    elif s['tasset'] == 'skirt':
        for x in range(sx0 + dx, sx1 + dx + 1): fig.put(X(x), belt + 1, mat, 3 if x < sx0 + dx + 2 else 2)
        for x in range(sx0 + dx, sx1 + dx + 1, 2): fig.put(X(x), belt + 2, mat, 2)
    if s['collar'] == 'ruff':
        fm = 'fur_cream' if mat != 'fur_cream' else 'snow'
        for x in range(sx0 + dx, sx1 + dx + 1): fig.put(X(x), top, fm, 4 if x % 2 == 0 else 3)
    elif s['collar'] == 'scarf':
        for x in range(sx0 + 1 + dx, sx1 + dx + 1): fig.put(X(x), top, acc, 4)
        for y in range(top + 1, top + 4): fig.put(X(sx0 + dx - 1), y, acc, 3 if y < top + 3 else 2)      # its end flying behind
    if s['cape']:
        for y in range(top + 1, belt + 4):
            fig.put(X(sx0 + dx - 1), y, s['cape'], 3)
            if y > top + 2: fig.put(X(sx0 + dx - 2), y, s['cape'], 2)
            if y < belt: fig.put(X(sx0 + dx), y, s['cape'], 4)


def greave(fig, view, x0, top, n, far=False):
    s = SETS[n]; mat = s['mat']; trim = s['trim']; acc = s['acc']; d = 1 if far else 0; k = s['greave']
    if k == 'cuff':                                                     # a soft boot with a turned cuff in the trim
        for x in range(x0, x0 + 3): fig.put(x, top, trim, 4 - d)
        fig.put(x0 + 1, top + 1, acc, 3 - d); return
    if k == 'wrap':                                                     # cloth bound up the shin
        for i, y in enumerate((top - 2, top - 1, top)):
            for x in range(x0, x0 + 3): fig.put(x, y, trim if i % 2 == 0 else mat, 3 - d)
        fig.put(x0, top - 2, trim, 4 - d); return
    if k == 'fur':                                                      # a fur top
        fm = 'fur_cream' if mat != 'fur_cream' else 'snow'
        for x in range(x0, x0 + 3): fig.put(x, top - 1, fm, 4 - d); fig.put(x, top, fm, 3 - d)
        fig.put(x0 + 1, top - 2, fm, 4 - d); fig.put(x0 + 2, top + 1, acc, 3 - d); return
    for x in range(x0, x0 + 3): fig.put(x, top - 1, mat, 3 - d); fig.put(x, top - 2, mat, 2 - d)      # plate up the shin
    fig.put(x0, top - 2, mat, 4 - d); fig.put(x0 + 1, top - 3, trim, 4 - d); fig.put(x0 + 2, top, acc, 4 - d)
    if k == 'spike': fig.put(x0 + 1, top - 4, trim, 4 - d); fig.put(x0, top - 3, trim, 3 - d)


# ------------------------------------------------------------------ the helm
def helm(fig, n, view, b):
    from art92_people_heads import Shp
    s = SETS[n]; f = view == 'f'; sd = view == 's'; bk = view == 'b'; hx, hy = b.hx, b.hy; met = s['hm']; base = s['helm']
    h = Shp(fig, hx, hy, met); acc = []; cx = 7.0 if not sd else 6.0
    face = h.E(7.0, 9.6, 5.6, 4.6) if f else (h.E(10.8, 9.0, 4.6, 5.0) if sd else None)
    def mir(pts): return [(14.0 - x, y) for (x, y) in pts]
    def part(mat):
        p = Shp(fig, hx, hy, mat); acc.append(p); return p
    def cut(m): return m & ~face if face is not None else m
    if base in ('open', 'great', 'cap', 'skull'):
        dome = cut(h.E(cx, 4.6, 8.2, 7.4) & h.R(-3, -6, 17, 9 if base != 'cap' else 6))
        h.ball(dome, 4.5, 0.5, 9.0, 8.0, amb=0.3); h.band(dome, 4.5, 0.5, 9.0, 8.0, dl=0.3)
    if base == 'open':                                                  # an open helm: a nasal and cheek guards
        if f: h.ball(h.R(6, 4, 8, 10), 6.0, 5.0, 3.0, 5.0)
        if f or bk: h.ball(h.R(-1, 5, 2, 11) | h.R(12, 5, 15, 11), 3.0, 6.0, 9.0, 7.0)
        if sd: h.ball(h.R(1, 5, 6, 11), 2.0, 6.0, 5.0, 6.0); h.ball(h.R(11, 4, 14, 8), 12.0, 4.0, 3.0, 4.0)
    if base in ('great', 'skull'):                                      # a great helm: guards to the jaw, a brow plate
        guards = (h.R(-1, 5, 15, 12) & h.E(7.0, 6.0, 8.6, 7.4)) if (f or bk) else (h.R(0, 5, 8, 12) & h.E(5.0, 6.0, 7.6, 7.4))
        h.ball(cut(guards), 5.0, 4.0, 9.0, 8.0, amb=0.22)
        h.ball(h.E(cx, 4.4, 8.7, 1.4) & h.R(-2, 3, 16, 6), 3.0, 3.0, 10.0, 3.0, amb=0.62, k=1.1); h.line([(-2.0, 2.0), (16.0, 2.0)], 1)
    if base == 'skull' and f:                                           # a beast's skull worn as a helm: its teeth along the brow
        for x in (2.5, 5.0, 9.0, 11.5): h.line([(x, 6.0), (x, 7.0)], 1)
    if base == 'cap':
        rim = h.E(cx, 5.2, 8.4, 1.6) & h.R(-2, 4, 16, 7); h.ball(rim, 4.0, 4.0, 9.0, 3.0, amb=0.2, k=0.8)
        if f or bk: h.ball(h.R(-1, 5, 1, 10) | h.R(13, 5, 15, 10), 3.0, 6.0, 9.0, 6.0)
    if base == 'hood':                                                  # a hood: over the head and down to the shoulders, a point behind
        hood = h.E(cx, 5.4, 8.8, 8.8) & h.R(-3, -4, 17, 13)
        if f: hood &= ~h.E(7.0, 9.2, 5.2, 5.2)
        if sd: hood &= ~h.E(11.6, 9.2, 4.6, 5.6); hood |= h.Pg([(-1.0, 0.0), (-4.5, 2.5), (-2.5, 6.0), (0.0, 5.0)])
        h.ball(hood, 4.5, 0.5, 9.5, 9.5, amb=0.3)
        h.line([(7.0, -3.0), (7.0, 0.5)] if not sd else [(3.0, -2.0), (0.0, 3.0)], 1)
    if base == 'circlet':
        ring = h.E(cx, 2.8, 8.0, 1.3) & h.R(-2, 1, 16, 5); h.ball(ring, 4.0, 2.0, 9.0, 2.0, amb=0.55, k=1.1)
    if base in ('hat', 'cone'):                                         # a brimmed hat: a round crown, or a tall bent point
        if base == 'hat': crown = h.E(cx, 2.6, 6.0, 5.4) & h.R(-3, -6, 17, 5)
        else: crown = h.Pg([(1.0, 5.0), (13.0, 5.0), (10.0, -3.0), (12.5, -7.5), (7.0, -5.5), (4.0, -1.0)]) if not sd else h.Pg([(0.0, 5.0), (12.0, 5.0), (8.0, -3.0), (2.0, -7.5), (4.0, -3.5), (2.0, 0.0)])
        h.ball(crown, 4.5, -1.0, 8.0, 8.0, amb=0.3)
        brim = h.E(cx, 5.2, 11.6, 1.9); h.ball(brim, 3.0, 4.4, 12.0, 3.0, amb=0.4, k=0.9)
    if base == 'turban':                                                # wound cloth: fold over fold
        wrap = h.E(cx, 2.6, 8.7, 5.8) & h.R(-3, -5, 17, 7); h.ball(wrap, 4.0, 0.0, 9.5, 7.0, amb=0.36)
        for (p0, p1) in (((-1.0, 3.0), (9.0, -3.0)), ((3.0, 5.5), (14.0, -1.0)), ((8.0, 6.0), (15.5, 2.0))): h.line([p0, p1], 1)
    if base == 'mush':                                                  # a mushroom's cap, worn: wide, round, its gills showing under the rim
        cap = h.E(cx, 2.4, 11.4, 6.6) & h.R(-6, -6, 20, 4); h.ball(cap, 3.0, -1.5, 12.0, 8.0, amb=0.32); h.band(cap, 3.0, -1.0, 12.0, 8.0, dl=0.25)
        g = part(s['mat']); under = g.E(cx, 5.2, 8.6, 1.6) & g.R(-3, 4, 17, 7); g.ball(cut(under), 4.0, 4.5, 9.0, 3.0, amb=0.3)
        if f or bk: g.ball(g.R(-1, 5, 1, 10) | g.R(13, 5, 15, 10), 3.0, 6.0, 9.0, 6.0)
    if base == 'furhat':                                                # a fur hat: tall, soft, flaps over the ears
        hat = h.E(cx, 2.2, 8.9, 6.4) & h.R(-3, -5, 17, 6); h.ball(hat, 4.0, -1.0, 10.0, 8.0, amb=0.45, k=0.85)
        if f or bk: h.ball(h.R(-2, 5, 1, 11) | h.R(13, 5, 16, 11), 3.0, 6.0, 9.0, 7.0, amb=0.45)
        if sd: h.ball(h.R(0, 5, 5, 11), 2.0, 6.0, 5.0, 6.0, amb=0.45)
        for (x, y) in ((1.0, -1.0), (5.0, 2.0), (10.0, -2.0), (12.0, 3.0)): h.line([(x, y), (x + 1.0, y + 1.0)], 1)
    # ---- what stands on it
    for (kind, mat) in s['orn']:
        p = part(mat)
        if kind == 'band':
            p.ball(p.E(cx, 4.8 if base not in ('hat', 'cone', 'furhat') else 3.6, 8.5 if base not in ('hat', 'cone') else 5.6, 1.3) & p.R(-2, 2, 16, 7), 4.0, 3.0, 9.0, 3.0, amb=0.4, k=1.05)
        elif kind == 'furrim':
            p.ball(p.E(cx, 5.0, 9.0, 1.8) & p.R(-3, 3, 17, 7), 4.0, 4.0, 10.0, 3.0, amb=0.55, k=0.8)
        elif kind in ('horns', 'horns_s'):
            k = 1.0 if kind == 'horns' else 0.6
            if not sd:
                L = [(0.4, 2.6), (-2.4, 1.4), (-4.4 * k - 1.0 * (1 - k), -1.2 * k), (-4.8 * k - 1.0 * (1 - k), -4.4 * k), (-2.8 * k - 0.5, -2.2 * k), (0.8, 0.0)]
                p.ball(p.Pg(L) | p.Pg(mir(L)), 2.0, -3.0, 9.0, 5.0, amb=0.35)
            else: p.ball(p.Pg([(3.4, 1.6), (-0.6, 0.8), (-3.2 * k, -1.8 * k), (-3.6 * k, -4.4 * k), (-1.0, -2.4 * k), (4.2, -0.4)]), 0.0, -3.0, 6.0, 5.0, amb=0.35)
        elif kind == 'antlers':
            if not sd:
                L = [(1.0, 1.0), (-1.6, -2.6), (-2.6, -6.6), (-1.4, -6.4), (-0.4, -3.0), (2.2, 0.2)]; T1 = [(-1.6, -2.6), (-5.0, -4.2), (-4.6, -3.0), (-1.4, -1.6)]; T2 = [(-2.2, -4.6), (-4.6, -7.0), (-3.4, -6.8), (-1.8, -5.2)]
                p.ball(p.Pg(L) | p.Pg(T1) | p.Pg(T2) | p.Pg(mir(L)) | p.Pg(mir(T1)) | p.Pg(mir(T2)), 3.0, -4.0, 10.0, 6.0, amb=0.4)
            else:
                L = [(5.0, 0.6), (3.0, -3.0), (2.4, -6.8), (3.6, -6.6), (4.4, -3.2), (6.4, 0.0)]; T1 = [(3.2, -2.8), (-0.4, -4.4), (0.0, -3.2), (3.2, -1.8)]; T2 = [(3.0, -4.8), (6.4, -6.6), (6.0, -5.4), (3.4, -3.8)]
                p.ball(p.Pg(L) | p.Pg(T1) | p.Pg(T2), 3.0, -4.0, 6.0, 6.0, amb=0.4)
        elif kind == 'plume':
            pl = p.Pg([(5.5, -1.6), (8.5, -1.6), (9.2, -3.8), (7.6, -5.0), (5.6, -5.0), (4.6, -3.4)]) if not sd else p.Pg([(3.0, -1.6), (7.0, -2.0), (5.0, -4.4), (0.5, -5.0), (-3.0, -3.6), (0.0, -2.4)])
            p.ball(pl, 5.6, -4.0, 3.6, 3.0); p.band(pl, 5.6, -3.4, 3.6, 2.6)
        elif kind == 'tail':                                            # a horsehair tail from the crest, hanging down behind
            if f: tl = p.Pg([(6.0, -1.6), (8.0, -1.6), (8.4, -4.6), (5.6, -4.6)])
            elif bk: tl = p.Pg([(6.0, -4.6), (8.0, -4.6), (9.0, 2.0), (8.4, 10.0), (5.6, 10.0), (5.0, 2.0)])
            else: tl = p.Pg([(3.0, -1.8), (6.0, -3.2), (2.0, -4.8), (-3.4, -2.4), (-4.8, 7.0), (-3.0, 8.0), (-1.4, -0.4)])
            p.ball(tl, 4.0, -2.0, 6.0, 8.0, amb=0.3)
        elif kind == 'fin':
            fn = p.Pg([(6.2, -6.0), (7.8, -6.0), (7.8, -0.4), (6.2, -0.4)]) if not sd else p.Pg([(-0.5, -0.8), (2.0, -5.0), (7.0, -6.2), (11.5, -2.4), (9.0, -1.6), (4.0, -2.2)])
            p.ball(fn, 6.0, -4.0, 6.0, 5.0, amb=0.45)
            if sd:
                for x in (3.0, 6.0, 8.5): p.line([(x, -2.4), (x - 0.6, -4.6)], 1)
        elif kind == 'spires':
            sp = [(1.0, -1.8, 1.3), (4.0, -3.6, 1.4), (7.0, -5.0, 1.6), (10.0, -3.6, 1.4), (13.0, -1.8, 1.3)] if not sd else [(1.0, -1.8, 1.3), (5.0, -4.8, 1.5), (9.0, -3.0, 1.4)]
            p.cuts = (0.42, 0.66, 0.9)
            for (x, tp, w) in sp: p.ball(p.Pg([(x - w, 1.4), (x, tp), (x + w, 1.4)]), x - 0.6, tp + 1.5, 2.0, 3.0, amb=0.45)
        elif kind == 'rays':                                            # the sun's rays, fanned over the dome
            import math
            angs = (-70, -40, -12, 12, 40, 70) if not sd else (-60, -25, 10, 45)
            for a in angs:
                r = math.radians(a - 90); c0 = (cx + math.cos(r) * 6.6, 3.0 + math.sin(r) * 5.8); tip = (cx + math.cos(r) * 10.6, 3.0 + math.sin(r) * 9.8); nx, ny = -math.sin(r) * 1.1, math.cos(r) * 1.1
                p.flat(p.Pg([(c0[0] - nx, c0[1] - ny), tip, (c0[0] + nx, c0[1] + ny)]), 0.85)
        elif kind == 'flower':
            if not bk:
                at = (11.6, 1.2) if f else (4.0, 1.2)
                for (ox, oy) in ((0, -1.5), (1.5, 0), (0, 1.5), (-1.5, 0)): p.flat(p.E(at[0] + ox, at[1] + oy, 1.0, 1.0), 0.8)
                c = part(s['trim']); c.flat(c.E(at[0], at[1], 0.8, 0.8), 0.9)
        elif kind == 'flowers':
            for (x, y) in (((2.0, 3.4), (7.0, 3.0), (12.0, 3.4)) if not sd else ((2.0, 3.4), (8.0, 3.2))): p.flat(p.E(x, y, 1.2, 1.1), 0.9)
        elif kind == 'leaf':
            lf = [(10.0, 1.4), (14.4, -3.4), (13.2, 1.8)] if not sd else [(3.0, 0.4), (-0.6, -4.2), (4.6, -1.0)]
            p.ball(p.Pg(lf if not bk else mir(lf)), 12.0 if not sd else 2.0, -1.0, 3.0, 3.0, amb=0.45)
        elif kind == 'feather':
            ft = [(10.6, 2.6), (14.0, -5.6), (15.6, -4.6), (12.6, 3.0)] if not sd else [(2.0, 2.4), (-2.6, -5.4), (-0.8, -6.0), (3.8, 1.6)]
            p.ball(p.Pg(ft if not bk else mir(ft)), 13.0 if not sd else 0.0, -2.0, 3.0, 5.0, amb=0.45)
        elif kind == 'shell':
            if not bk: at = (3.0, 2.2) if f else (8.6, 2.2); p.ball(p.E(at[0], at[1], 1.9, 1.8), at[0] - 0.5, at[1] - 0.5, 2.2, 2.2, amb=0.5)
        elif kind in ('bumps', 'ears'):
            r = 1.9 if kind == 'bumps' else 2.3; y0 = -2.4 if kind == 'bumps' else -1.2
            for x in ((2.6, 11.4) if not sd else (5.6,)): p.ball(p.E(x, y0, r, r), x - 0.6, y0 - 0.6, r + 0.4, r + 0.4, amb=0.45)
            if kind == 'bumps' and not bk:
                e = part('coal')
                for x in ((2.6, 11.4) if not sd else (6.4,)): e.flat(e.E(x, y0, 0.7, 0.8), 0.2)
        elif kind == 'shrooms':
            st = part('cloth_white')
            for (x, y) in (((2.4, -1.6), (11.2, -0.8)) if not sd else ((3.0, -1.8), (8.4, -1.0))):
                st.flat(st.R(x - 0.5, y, x + 0.5, y + 2.4), 0.8); p.flat(p.E(x, y - 0.4, 2.0, 1.2), 0.9)
        elif kind == 'spots':
            for (x, y, r) in (((1.5, 0.6, 1.3), (7.5, -2.6, 1.5), (13.0, 0.0, 1.2), (4.0, -2.0, 0.9)) if not sd else ((1.0, 0.4, 1.3), (6.0, -2.6, 1.5), (11.5, 0.2, 1.2))): p.flat(p.E(x, y, r, r * 0.8), 0.9)
        elif kind == 'flame':
            fl = [(4.6, -1.6), (5.2, -4.4), (6.4, -3.2), (7.2, -7.4), (8.2, -3.8), (9.2, -5.0), (9.6, -1.6)] if not sd else [(0.6, -1.6), (-0.6, -5.0), (2.4, -3.4), (3.4, -7.4), (5.6, -3.8), (7.6, -5.4), (8.4, -1.8)]
            p.ball(p.Pg(fl), 6.5 if not sd else 3.5, -2.0, 4.0, 5.0, amb=0.55)
        elif kind == 'gem':
            if not bk: p.ball(p.E(7.0 if not sd else 12.4, 2.2, 1.7, 1.6), 6.5 if not sd else 12.0, 1.5, 2.0, 2.0, amb=0.5)
        elif kind == 'wings':
            w = (p.Pg([(-1.0, 3.0), (-3.6, -1.0), (-1.6, -0.2), (0.4, 2.0)]) | p.Pg([(15.0, 3.0), (17.6, -1.0), (15.6, -0.2), (13.6, 2.0)])) if not sd else p.Pg([(0.0, 3.0), (-3.2, -1.2), (-1.0, -0.2), (1.5, 2.0)])
            p.ball(w, 4.0, 0.0, 10.0, 4.0, amb=0.55, k=1.1)
        elif kind == 'drape':                                           # a cloth down the back of the neck
            d = (p.R(-2, 6, 1, 12) | p.R(13, 6, 16, 12)) if not sd else p.R(-1, 5, 4, 12)
            if bk: d = p.R(-1, 6, 15, 12)
            p.ball(d, 4.0, 6.0, 10.0, 8.0, amb=0.4)
        elif kind == 'goggles':
            if f: p.flat(p.R(2, 6, 12, 8), 0.3); g = part('ice'); g.flat(g.E(4.6, 7.0, 1.5, 1.2), 0.85); g.flat(g.E(9.4, 7.0, 1.5, 1.2), 0.85)
            elif sd: p.flat(p.R(1, 6, 13, 7), 0.3); g = part('ice'); g.flat(g.E(12.0, 7.0, 1.5, 1.3), 0.85)
            else: p.flat(p.R(0, 6, 14, 7), 0.3)
    m = h.lay(contour_onto=(fig.m != '') & (fig.m != met) & (fig.m != 'skin'))
    for a in acc: a.lay(contour_onto=(fig.m != '') & (fig.m != a.mat) & (fig.m != met) & (fig.m != 'skin'))
    return m
