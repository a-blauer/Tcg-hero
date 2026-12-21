# 1.1.1: the two sets of armor of each zone (src/db.gd ZONE_SETS), each drawn as itself: its own helm, its own cut of body armor, its own
# shoulders, chest device, belt and boots. Set n is zone * 2 (+1 for the light set); in the game its pieces are numbered 100 + n.
# art92_people_draw.py and art92_people_heads.py hand anything numbered 100 or more to the three functions at the foot of this file.
import numpy as np
from art92_people_body import X, span_mask, col_tones

def S(mat, trim, acc, base, pauld, emblem, helm, orn, hm=None, tasset='none', collar='none', cape=None, greave='plate', cover=True, face='open', glow=None, fm=None, tabard=None, mantle=None):
    return dict(tabard=tabard, mantle=mantle, mat=mat, trim=trim, acc=acc, base=base, pauld=pauld, emblem=emblem, helm=helm, orn=orn, hm=hm or mat, tasset=tasset, collar=collar, cape=cape, greave=greave, cover=cover, face=face, glow=glow, fm=fm)

# 1.2.2: every helm is its own make, and many hide the face. helm: the shell (open, great, sallet, bucket, barbute, conical, kettle, hood,
# cowl, wrap, hat, cone, turban, mush, furhat, circlet, cap, skull, wolf, nemes, crystal). face: what is over the face (open; slit, cross,
# eyes2: cut in a closed helm; shadow: lost in a hood's dark; veil: cloth over nose and mouth; grille: bars over the mouth; sack; beak;
# mask; visor). glow: a color for eyes that shine out of the dark. fm: the material of a veil, mask or beak.
SETS = [
    # meadow: Meadowguard, Wildflower
    S('leaf', 'brass', 'petal_yellow', 'plate', 'leaf', 'flower', 'sallet', [('band', 'brass'), ('crest', 'petal_yellow')], tasset='plates', face='slit', tabard='petal_yellow', cape='cloth_green'),
    S('cloth_green', 'straw', 'petal_white', 'cloth', 'none', 'flower', 'hat', [('band', 'cloth_green'), ('flowers', 'petal_white')], hm='straw', tasset='skirt', greave='cuff'),
    # forest: Thornbark, Mosswalker
    S('bark', 'leaf_dark', 'magic_green', 'plate', 'spike', 'leaf', 'great', [('antlers_big', 'bark_pale'), ('leaf', 'leaf')], tasset='plates', face='eyes2', glow='magic_green', mantle='leaf_dark', cape='leaf_dark'),
    S('leaf_dark', 'bark_pale', 'leaf', 'leather', 'leaf', 'none', 'cowl', [('leaf', 'leaf')], collar='scarf', greave='wrap', face='shadow', glow='magic_green'),
    # autumn: Harvest, Scarecrow
    S('copper', 'leaf_autumn', 'leaf_gold', 'scale', 'round', 'wheat', 'barbute', [('crest', 'leaf_red')], tasset='plates', tabard='leaf_autumn'),
    S('cloth_orange', 'straw', 'leaf_red', 'cloth', 'fur', 'patch', 'cone', [('band', 'leaf_red')], tasset='skirt', collar='ruff', greave='cuff', face='sack', fm='straw'),
    # coast: Tideguard, Driftweave
    S('water_teal', 'silver', 'foam', 'scale', 'shell', 'wave', 'open', [('band', 'silver'), ('fin', 'foam')], tasset='plates', face='grille', fm='silver'),
    S('cloth_teal', 'salt', 'crystal_pink', 'cloth', 'none', 'wave', 'turban', [('shell', 'crystal_pink')], collar='scarf', cape='salt', greave='wrap', face='veil', fm='salt'),
    # swamp: Bogiron, Mirefoot
    S('rust', 'reed', 'magic_green', 'plate', 'slab', 'rivets', 'bucket', [('spikes3', 'reed'), ('horns_s', 'reed')], tasset='plates', face='cross'),
    S('grass_swamp', 'mud', 'water_swamp', 'leather', 'none', 'none', 'hood', [], tasset='skirt', greave='cuff', face='beak', fm='salt', hm='mud'),
    # fungal: Sporeshell, Glowcap
    S('moss_fungal', 'petal_violet', 'magic_pink', 'plate', 'round', 'spots', 'mush', [('spots', 'magic_pink')], hm='petal_violet', tasset='skirt', face='shadow', glow='magic_pink'),
    S('cloth_purple', 'moss_fungal', 'magic_teal', 'cloth', 'none', 'spots', 'hood', [('shrooms', 'magic_teal')], collar='ruff', greave='wrap', face='veil', fm='moss_fungal'),
    # steppe: Windrider, Nomad
    S('wheat', 'brass', 'cloth_red', 'scale', 'round', 'none', 'conical', [('band', 'brass'), ('tail', 'cloth_red')], cape='cloth_red', tasset='plates'),
    S('leather', 'fur_cream', 'cloth_blue', 'leather', 'fur', 'none', 'furhat', [('band', 'leather'), ('feather', 'cloth_blue')], hm='fur_cream', collar='ruff', greave='fur', face='veil', fm='cloth_blue', mantle='fur_cream'),
    # desert: Sunforged, Dunecloak
    S('gold', 'sandstone', 'magic_gold', 'plate', 'slab', 'sun', 'nemes', [('sundisc', 'gold')], tasset='skirt', cape='cloth_teal', face='mask', fm='gold', hm='cloth_teal', tabard='cloth_teal'),
    S('sand', 'cloth_white', 'cloth_teal', 'cloth', 'none', 'none', 'turban', [('gem', 'cloth_teal'), ('drape', 'cloth_white')], hm='cloth_white', cape='cloth_white', collar='scarf', greave='wrap', face='veil', fm='cloth_white'),
    # barrens: Bonewall, Dustwalker
    S('salt', 'barrens', 'ember', 'plate', 'bone', 'ribs', 'skull', [('horns_big', 'barrens')], tasset='plates', greave='spike', face='skull', glow='ember', mantle='barrens', cape='cloth_brown'),
    S('barrens', 'cloth_brown', 'salt', 'leather', 'bone', 'none', 'hood', [('goggles', 'leather')], collar='scarf', greave='wrap', face='veil', fm='cloth_brown'),
    # volcanic: Emberplate, Cinderwrap
    S('obsidian', 'ember', 'fire', 'plate', 'flame', 'flame', 'great', [('horns_big', 'ember'), ('flame', 'fire')], tasset='plates', greave='spike', face='slit', glow='fire', cape='ember'),
    S('basalt', 'cloth_red', 'lava', 'cloth', 'none', 'flame', 'wrap', [('band', 'cloth_red'), ('gem', 'lava')], collar='scarf', cape='cloth_red', greave='wrap'),
    # crystal: Prismguard, Glimmerweave
    S('crystal_blue', 'silver', 'light_magic', 'plate', 'crystal', 'gem', 'crystal', [('spires_big', 'light_magic')], tasset='plates', face='visor', fm='light_magic', tabard='silver', cape='crystal_violet'),
    S('crystal_violet', 'cloth_white', 'crystal_pink', 'mail', 'crystal', 'gem', 'circlet', [('gem', 'crystal_pink'), ('wings', 'cloth_white')], hm='silver', tasset='skirt', cover=False, greave='cuff'),
    # tundra: Frostbound, Snowstalker
    S('ice', 'steel', 'snow', 'plate', 'slab', 'flake', 'great', [('wings_big', 'steel'), ('furrim', 'snow')], cape='fur_cream', tasset='plates', collar='ruff', greave='fur', face='cross', glow='crystal_blue', tabard='steel'),
    S('fur_cream', 'ice', 'cloth_blue', 'leather', 'fur', 'none', 'wolf', [], collar='ruff', tasset='skirt', greave='fur', mantle='snow'),
]
# the helms of the six grades (art92_people_heads.py helm): 1 wood, 2 iron, 3 steel, 5 adamant. 4 and 6 are a circlet and a crown, drawn there.
GRADE_HELM = {
    1: S('wood', 'leather', 'brass', 'plate', 'none', 'none', 'kettle', [], hm='wood'),
    2: S('iron', 'iron', 'iron', 'plate', 'none', 'none', 'conical', [('band', 'iron')], face='grille', fm='iron'),
    3: S('steel', 'steel', 'berry', 'plate', 'none', 'none', 'sallet', [('crest', 'berry')], face='slit'),
    5: S('leaf_dark', 'leaf_dark', 'magic_green', 'plate', 'none', 'none', 'great', [('horns_big', 'magic_green')], face='slit', glow='magic_green'),
}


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
        if s['base'] in ('plate', 'scale'):                              # 1.3.0: armor's shoulders are layered: a cap, a second plate under it, a rim in the trim
            for c in (a + 2 * out, a + out, a, a - out): fig.put(X(c), top - 1, pm, min(5, lit + 1) if c != a + 2 * out else lit)
            fig.put(X(a + 2 * out), top, pm, lit - 1); fig.put(X(a + 2 * out), top + 1, pm, max(1, lit - 2)); fig.put(X(a + 3 * out), top, pm, max(1, lit - 2))
            for c in (a + 2 * out, a + out, a): fig.put(X(c), top + 2, pm, max(1, lit - 2)); fig.put(X(c), top + 3, s['trim'], lit - 1)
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
    if s['base'] in ('plate', 'scale'):                                                # 1.3.0: with room to draw it: a gorget at the throat, the breast in one piece, then lames across the belly
        for x in range(spans[0][1] + 1, spans[0][2]): fig.put(X(x), top, trim, 4 if x < 0 else 3)
        for y in (top + 5, top + 7):
            for (yy, a_, c_) in spans:
                if yy == y:
                    for x in range(a_, c_ + 1): fig.put(X(x), y, mat, 1 if x > a_ + 1 else 2)
        for (yy, a_, c_) in spans:
            if yy in (top + 6, top + 8): fig.put(X(a_), yy, mat, 5); fig.put(X(a_ + 1), yy, mat, 4)
        if not back: fig.put(X(spans[2][1] + 1), top + 2, trim, 5); fig.put(X(spans[2][2] - 1), top + 2, trim, 4)      # a rivet under each shoulder
    if s['base'] == 'plate' and not back:
        for y in range(top + 1, top + 5): fig.put(X(-1), y, mat, 5 if y < top + 3 else 4)  # the ridge down a breastplate
    if s['base'] == 'leather':
        if not back:
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(-4 + i), y, trim, 3); fig.put(X(-3 + i), y, trim, 2)   # a strap from shoulder to hip, two wide
            fig.put(X(0), top + 4, acc, 5); fig.put(X(1), top + 4, acc, 3)                                               # its buckle
            for x in (-3, 2): fig.put(X(x), belt - 2, trim, 2)                                                            # pouches at the hip
        else:
            for i, y in enumerate(range(top + 1, belt)): fig.put(X(3 - i), y, trim, 3); fig.put(X(2 - i), y, trim, 2)
    if s['base'] == 'cloth' and not back:                                              # a wrapped front: the lapel crossing to the hip
        for i, y in enumerate(range(top, belt)):
            fig.put(X(min(3, -2 + i)), y, trim, 4 if i < 2 else 3); fig.put(X(min(3, -1 + i)), y, trim, 3 if i < 2 else 2)
        for x in range(spans[-2][1], spans[-2][2] + 1): fig.put(X(x), belt - 1, acc, 3 if x < 0 else 2)                 # a sash wound above the belt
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
        if not back: fig.put(X(-2), belt, acc, 5); fig.put(X(0), belt, acc, 3)                                          # a buckle three wide
        if s['tasset'] == 'plates':                                                                                   # 1.3.0: a tasset over each thigh, three rows, edged in the trim
            for y in (belt + 1, belt + 2, belt + 3):
                for x in (l, l + 1, l + 2): fig.put(X(x), y, mat, 4 if x == l else 3)
                for x in (r - 2, r - 1, r): fig.put(X(x), y, mat, 2 if x < r else 1)
            for x in (l, l + 1, l + 2, r - 2, r - 1, r): fig.put(X(x), belt + 4, trim, 3 if x <= l + 2 else 2)
            for x in range(l + 3, r - 2): fig.put(X(x), belt + 1, mat, 2)
        elif s['tasset'] == 'skirt':                                                                                  # a skirt of the set's stuff to mid-thigh, pleated
            for y in range(belt + 1, belt + 6):
                for x in range(l - (1 if y > belt + 2 else 0), r + 1 + (1 if y > belt + 2 else 0)): fig.put(X(x), y, mat, 3 if x < l + 2 else (1 if x >= r else 2))
                for x in range(l + 1, r, 3): fig.put(X(x), y, mat, 1)
            for x in range(l - 1, r + 2): fig.put(X(x), belt + 5, trim, 3 if x < 0 else 2)
    if s.get('tabard') and not back:                                                   # 1.2.2: a tabard: a strip of the set's own color from the collar to below the belt
        for y in range(top + 1, belt + 7):
            for (x, tn) in ((-2, 4), (-1, 4), (0, 3), (1, 2)):
                if y > belt or m[y, X(x)]: fig.put(X(x), y, s['tabard'], tn if y != belt else tn - 1)
        for (dx, dy, which, tone) in EMBLEM[s['emblem']]:
            if m[top + dy, X(dx)]: fig.put(X(dx), top + dy, mat, max(1, tone - 1))
    _pauldrons(fig, s, top, [(a0, -1), (a1, 1)], view)
    if s.get('mantle'):                                                                # 1.2.2: a mantle of fur, leaves or hide lying over both shoulders
        mm = s['mantle']
        for x in range(a0 - 1, a1 + 2): fig.put(X(x), top, mm, 4 if (x + top) % 2 == 0 else 3)
        for x in (a0 - 1, a0, a0 + 1, a1 - 1, a1, a1 + 1): fig.put(X(x), top + 1, mm, 3 if x < 0 else 2)
        for x in (a0 - 1, a1 + 1): fig.put(X(x), top + 2, mm, 2)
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
            for y in range(top + 1, belt + 10):
                w0 = a0 - (1 if y > top + 2 else 0) - (1 if y > belt + 3 else 0); w1 = a1 + (1 if y > top + 2 else 0) + (1 if y > belt + 3 else 0)
                for x in range(w0, w1 + 1): fig.put(X(x), y, cp, 4 if x <= w0 + 1 else (2 if x >= w1 else 3))
            for x in range(a0, a1 + 1, 3):
                for y in range(belt + 2, belt + 10): fig.put(X(x), y, cp, 2)
            for x in range(a0, a1 + 1): fig.put(X(x), top + 1, trim, 4 if x < 0 else 3)   # its clasp band across the shoulders
        else:                                                                          # from the front, its edges hang behind either arm
            for y in range(top + 3, belt + 9): fig.put(X(a0 - 3), y, cp, 3); fig.put(X(a1 + 3), y, cp, 2)


def body_side(fig, b, n, m, t, sx0, sx1, dx):
    s = SETS[n]; mat = s['mat']; trim = s['trim']; acc = s['acc']; top = b.sh; belt = b.belt
    _pattern(fig, m, t, s)
    if s['base'] == 'leather':
        for i, y in enumerate(range(top + 1, belt)): fig.put(X(sx0 + dx + min(i, 4)), y, trim, 3)
    if s['base'] == 'cloth':
        for y in range(top, belt): fig.put(X(sx1 + dx), y, trim, 3)
    if s['pauld'] != 'none':
        save = dict(s); _pauldrons(fig, s, top, [(sx0 + dx + 1, -1)], 's')
    if s.get('tabard'):
        for y in range(top + 1, belt + 7): fig.put(X(sx1 + dx), y, s['tabard'], 3)
    if s.get('mantle'):
        for x in range(sx0 + dx - 1, sx1 + dx + 1): fig.put(X(x), top, s['mantle'], 4 if x % 2 == 0 else 3)
        for x in (sx0 + dx - 1, sx0 + dx): fig.put(X(x), top + 1, s['mantle'], 3)
    bm = span_mask([(belt, sx0 + dx, sx1 + dx)], fig); fig.fill(bm, trim, col_tones(bm, 2, 1, lit=4, mid=3, dark=2)); fig.put(X(sx1 + dx), belt, acc, 4)
    if s['base'] in ('plate', 'scale'):
        for y in (top + 5, top + 7):
            for x in range(sx0 + dx, sx1 + dx + 1): fig.put(X(x), y, mat, 1 if x > sx0 + dx + 1 else 2)
    if s['tasset'] == 'plates':
        for y in (belt + 1, belt + 2, belt + 3):
            for x in range(sx0 + dx, sx1 + dx + 1): fig.put(X(x), y, mat, 3 if x < sx0 + dx + 2 else 2)
        for x in range(sx0 + dx, sx1 + dx + 1): fig.put(X(x), belt + 4, trim, 3)
    elif s['tasset'] == 'skirt':
        for y in range(belt + 1, belt + 6):
            for x in range(sx0 + dx - (1 if y > belt + 2 else 0), sx1 + dx + 1): fig.put(X(x), y, mat, 3 if x < sx0 + dx + 2 else 2)
        for x in range(sx0 + dx - 1, sx1 + dx + 1): fig.put(X(x), belt + 5, trim, 3)
    if s['collar'] == 'ruff':
        fm = 'fur_cream' if mat != 'fur_cream' else 'snow'
        for x in range(sx0 + dx, sx1 + dx + 1): fig.put(X(x), top, fm, 4 if x % 2 == 0 else 3)
    elif s['collar'] == 'scarf':
        for x in range(sx0 + 1 + dx, sx1 + dx + 1): fig.put(X(x), top, acc, 4)
        for y in range(top + 1, top + 4): fig.put(X(sx0 + dx - 1), y, acc, 3 if y < top + 3 else 2)      # its end flying behind
    if s['cape']:
        for y in range(top + 1, belt + 10):
            fig.put(X(sx0 + dx - 1), y, s['cape'], 3)
            if y > top + 2: fig.put(X(sx0 + dx - 2), y, s['cape'], 2)
            if y > belt + 2: fig.put(X(sx0 + dx - 3), y, s['cape'], 2)
            if y < belt: fig.put(X(sx0 + dx), y, s['cape'], 4)


def greave(fig, view, x0, top, n, far=False):
    s = SETS[n]; mat = s['mat']; trim = s['trim']; acc = s['acc']; d = 1 if far else 0; k = s['greave']
    W4 = range(x0, x0 + 4)                                               # 1.3.0: a leg is four wide and a boot seven rows tall: room for a real greave
    if k == 'cuff':                                                     # a soft boot with a turned cuff in the trim, a button at the ankle
        for x in W4: fig.put(x, top, trim, 4 - d); fig.put(x, top + 1, trim, 3 - d)
        fig.put(x0 + 1, top + 3, acc, 4 - d); return
    if k == 'wrap':                                                     # cloth bound up the shin to the knee
        for i, y in enumerate(range(top - 4, top + 3)):
            for x in W4: fig.put(x, y, trim if i % 2 == 0 else mat, 3 - d)
        fig.put(x0, top - 4, trim, 4 - d); return
    if k == 'fur':                                                      # a deep fur top, a thong round the ankle
        fm = 'fur_cream' if mat != 'fur_cream' else 'snow'
        for x in W4: fig.put(x, top - 1, fm, 4 - d); fig.put(x, top, fm, 3 - d); fig.put(x, top + 1, fm, 4 - d if x % 2 else 3 - d)
        fig.put(x0 + 1, top - 2, fm, 4 - d); fig.put(x0 + 3, top - 2, fm, 3 - d)
        for x in W4: fig.put(x, top + 4, acc, 3 - d)
        return
    for y in range(top - 1, top + 4):                                   # plate up the shin: lit down its left, a ridge, then a knee cop over it
        for x in W4: fig.put(x, y, mat, (4 if x == x0 else (3 if x < x0 + 3 else 2)) - d)
    for x in W4: fig.put(x, top - 2, trim, 4 - d if x < x0 + 2 else 3 - d); fig.put(x, top - 3, mat, 4 - d if x < x0 + 2 else 3 - d)
    fig.put(x0 + 1, top - 4, mat, 5 - d); fig.put(x0 + 2, top - 4, mat, 3 - d); fig.put(x0 + 2, top + 4, acc, 4 - d)
    if k == 'spike': fig.put(x0 + 1, top - 5, trim, 4 - d); fig.put(x0 + 1, top - 6, trim, 4 - d); fig.put(x0, top - 4, trim, 3 - d)


# ------------------------------------------------------------------ the helm
def helm(fig, n, view, b, spec=None):
    from art92_people_heads import Shp
    s = spec or SETS[n]; f = view == 'f'; sd = view == 's'; bk = view == 'b'; hx, hy = b.hx, b.hy; met = s['hm']; base = s['helm']; fmode = s.get('face', 'open')
    h = Shp(fig, hx, hy, met); acc = []; cx = 7.0 if not sd else 6.0
    face = h.E(7.0, 9.6, 5.6, 4.6) if f else (h.E(10.8, 9.0, 4.6, 5.0) if sd else None)
    closed = fmode in ('slit', 'cross', 'eyes2', 'mask', 'skull', 'visor')          # the shell itself goes over the face
    dark = fmode == 'shadow'                                                       # the face is left open but lost in the dark
    def mir(pts): return [(14.0 - x, y) for (x, y) in pts]
    def part(mat):
        p = Shp(fig, hx, hy, mat); acc.append(p); return p
    def cut(m): return m & ~face if (face is not None and not closed) else m
    def whole(): return (h.E(7.0, 5.8, 8.6, 7.9) & h.R(-3, -6, 17, 13)) if not sd else (h.E(6.8, 5.8, 8.9, 7.9) & h.R(-3, -6, 17, 13))      # the whole head, down to the chin
    if base in ('open', 'cap'):
        dome = cut(h.E(cx, 4.6, 8.2, 7.4) & h.R(-3, -6, 17, 9 if base != 'cap' else 6))
        h.ball(dome, 4.5, 0.5, 9.0, 8.0, amb=0.3); h.band(dome, 4.5, 0.5, 9.0, 8.0, dl=0.3)
    if base == 'open':                                                  # an open helm: a nasal and cheek guards
        if f: h.ball(h.R(6, 4, 8, 10), 6.0, 5.0, 3.0, 5.0)
        if f or bk: h.ball(h.R(-1, 5, 2, 11) | h.R(12, 5, 15, 11), 3.0, 6.0, 9.0, 7.0)
        if sd: h.ball(h.R(1, 5, 6, 11), 2.0, 6.0, 5.0, 6.0); h.ball(h.R(11, 4, 14, 8), 12.0, 4.0, 3.0, 4.0)
    if base == 'great':                                                 # a great helm: closed to the chin, a brow plate, a ridge down the face
        m0 = whole() if closed else cut(whole())
        h.ball(m0, 4.5, 1.0, 9.5, 9.0, amb=0.26); h.band(m0, 4.5, 0.5, 9.0, 8.0, dl=0.3)
        h.ball(h.E(cx, 4.4, 8.9, 1.4) & h.R(-2, 3, 16, 6), 3.0, 3.0, 10.0, 3.0, amb=0.62, k=1.1); h.line([(-2.0, 2.0), (16.0, 2.0)], 1)
        if f and closed: h.line([(7.0, 9.0), (7.0, 12.5)], 4)
    if base == 'skull':                                                 # a beast's skull worn over the head: its brow over the eyes, its teeth along the lip
        dome = h.E(cx, 4.4, 8.4, 7.2) & h.R(-3, -6, 17, 9); h.ball(dome, 4.5, 0.5, 9.0, 8.0, amb=0.34); h.band(dome, 4.5, 0.5, 9.0, 8.0, dl=0.3)
        if f: h.ball(h.Pg([(2.0, 8.0), (12.0, 8.0), (10.0, 12.0), (4.0, 12.0)]), 6.0, 9.0, 5.0, 4.0, amb=0.3)
        if sd: h.ball(h.Pg([(7.0, 5.0), (15.0, 6.5), (18.0, 9.5), (17.0, 11.5), (10.0, 11.0), (8.0, 9.0)]), 12.0, 7.0, 7.0, 5.0, amb=0.3)
        if bk: h.ball(h.R(-1, 8, 15, 11) & h.E(7.0, 6.0, 8.4, 6.0), 5.0, 8.0, 9.0, 4.0, amb=0.25)
    if base == 'sallet':                                                # a sallet: low over the eyes, swept to a tail behind, the mouth left bare
        if f: m0 = h.E(7.0, 4.8, 8.8, 7.6) & h.R(-3, -6, 17, 10)
        elif bk: m0 = h.E(7.0, 5.2, 8.8, 7.8) & h.R(-3, -6, 17, 12)
        else: m0 = (h.E(6.4, 4.8, 9.0, 7.6) & h.R(-4, -6, 17, 10)) | h.Pg([(-2.0, 6.0), (-6.5, 11.5), (2.0, 10.0)]) | h.Pg([(13.0, 5.0), (17.5, 7.8), (13.0, 10.0)])
        h.ball(m0, 4.5, 0.5, 9.5, 8.5, amb=0.3); h.band(m0, 4.5, 0.5, 9.0, 8.0, dl=0.35); closed = True
        if not bk: h.line([(-2.0, 5.0), (16.0, 5.0)], 1)
    if base == 'bucket':                                                # a flat-topped great helm, riveted: a bucket with a cross cut in it
        m0 = h.R(-1, -3, 15, 13) & (h.E(7.0, 5.0, 9.6, 10.4) if not sd else h.E(7.0, 5.0, 9.6, 10.4)); closed = True
        h.ball(m0, 4.0, 2.0, 10.0, 11.0, amb=0.36, k=0.85); h.ball(h.R(-1, -3, 15, -1), 4.0, -3.0, 10.0, 2.0, amb=0.6, k=1.1)
        for y in (0.0, 11.5):
            for x in (0.5, 4.0, 10.0, 13.5): h.line([(x, y), (x, y)], 4)
    if base == 'barbute':                                               # a barbute: one piece to the chin, a T left open for the eyes and mouth
        opening = (h.R(3, 6, 11, 9) | h.R(6, 8, 8, 14)) if f else ((h.R(9, 6, 17, 9) | h.R(12, 8, 17, 14)) if sd else h.R(0, 0, 0, 0))
        m0 = whole() & ~opening; h.ball(m0, 4.5, 1.0, 9.5, 9.0, amb=0.28); h.band(m0, 4.5, 0.5, 9.0, 8.0, dl=0.35); closed = True; fmode = 'T'
        h.line([(cx, -2.0), (cx, 4.0)], 4)
    if base == 'conical':                                               # a pointed helm of four plates, a nasal bar down the face
        pts = [(-1.6, 8.0), (15.6, 8.0), (14.4, 2.0), (10.0, -4.0), (7.0, -7.5), (4.0, -4.0), (-0.4, 2.0)] if not sd else [(-2.6, 8.0), (14.6, 8.0), (13.4, 2.0), (9.0, -4.0), (6.0, -7.5), (3.0, -4.0), (-1.4, 2.0)]
        m0 = cut(h.Pg(pts)); h.ball(m0, 4.0, -1.0, 9.0, 9.0, amb=0.3); h.band(m0, 4.0, 0.0, 8.0, 8.0, dl=0.3)
        h.line([(cx, -6.0), (cx, 4.0)], 1)
        if f: h.ball(h.R(6, 4, 8, 11), 6.0, 5.0, 3.0, 6.0)
        if sd: h.ball(h.R(13, 4, 15, 10), 13.0, 5.0, 2.0, 5.0)
    if base == 'kettle':                                                # a kettle hat: a shallow crown and a wide brim all round
        crown = h.E(cx, 2.4, 6.6, 5.6) & h.R(-3, -6, 17, 5); h.ball(crown, 4.5, -1.0, 8.0, 7.0, amb=0.3); h.band(crown, 4.5, -0.5, 7.0, 6.0, dl=0.3)
        brim = h.E(cx, 5.0, 11.2, 2.0); h.ball(brim, 3.0, 4.2, 12.0, 3.0, amb=0.42, k=0.95); h.line([(cx - 6.0, 4.0), (cx + 6.0, 4.0)], 1)
    if base in ('hood', 'cowl'):                                        # a hood: over the head and down to the shoulders; a cowl stands taller and comes to a point
        if base == 'hood': hood = h.E(cx, 5.4, 8.8, 8.8) & h.R(-3, -4, 17, 13)
        else: hood = (h.Pg([(-3.0, 13.0), (-3.4, 4.0), (0.0, -2.5), (7.0, -7.0), (14.0, -2.5), (17.4, 4.0), (17.0, 13.0)]) if not sd else h.Pg([(-3.0, 13.0), (-4.0, 4.0), (-3.0, -3.0), (-6.5, -6.5), (3.0, -6.0), (11.0, -3.5), (16.5, 3.0), (15.0, 13.0)]))
        if f: hood &= ~h.E(7.0, 9.4, 5.0 if base == 'cowl' else 5.2, 5.0)
        if sd: hood &= ~h.E(12.0, 9.2, 4.0 if base == 'cowl' else 4.6, 5.4)
        if sd and base == 'hood': hood |= h.Pg([(-1.0, 0.0), (-4.5, 2.5), (-2.5, 6.0), (0.0, 5.0)])
        h.ball(hood, 4.5, 0.5, 9.5, 9.5, amb=0.3)
        h.line([(7.0, -3.0), (7.0, 0.5)] if not sd else [(3.0, -2.0), (0.0, 3.0)], 1)
    if base == 'wrap':                                                  # the whole head bound in cloth, a strip left for the eyes
        strip = h.R(2, 6, 12, 9) if f else (h.R(9, 6, 17, 9) if sd else h.R(0, 0, 0, 0))
        m0 = whole() & ~strip; h.ball(m0, 4.5, 1.0, 9.5, 9.0, amb=0.34); closed = True; fmode = 'strip'
        for (p0, p1) in (((-1.0, 2.0), (9.0, -3.5)), ((1.0, 5.5), (14.0, -1.0)), ((1.0, 11.0), (13.0, 9.5)), ((3.0, 12.5), (12.0, 11.5))): h.line([p0, p1], 1)
        if sd or bk: tl = part(s['trim']); tl.ball(tl.Pg([(-1.0, 4.0), (-5.0, 7.0), (-6.0, 12.0), (-4.0, 12.0), (-2.5, 8.0), (0.0, 6.0)] if sd else [(5.0, 6.0), (9.0, 6.0), (10.0, 13.0), (8.0, 14.0), (6.0, 13.0), (4.0, 14.0)]), 0.0, 7.0, 6.0, 6.0, amb=0.4)
    if base == 'wolf':                                                  # a wolf's pelt worn as a hood: its ears up, its muzzle over the brow, its eyes shut
        pelt = cut(h.E(cx, 4.8, 8.9, 8.0) & h.R(-3, -6, 17, 12)); h.ball(pelt, 4.0, 0.0, 10.0, 9.0, amb=0.45, k=0.85)
        ears = (h.Pg([(-1.0, -0.5), (-0.5, -6.5), (4.0, -2.5)]) | h.Pg([(15.0, -0.5), (14.5, -6.5), (10.0, -2.5)])) if not sd else (h.Pg([(1.0, -1.5), (0.0, -7.0), (5.0, -3.0)]) | h.Pg([(6.0, -2.5), (7.0, -7.0), (10.0, -2.0)]))
        h.ball(ears, 4.0, -4.0, 10.0, 5.0, amb=0.5)
        if f: h.ball(h.Pg([(3.5, 2.0), (10.5, 2.0), (9.0, 6.0), (5.0, 6.0)]), 6.0, 3.0, 4.0, 3.0, amb=0.6, k=1.1)
        if sd: h.ball(h.Pg([(9.0, 0.5), (17.0, 3.0), (17.5, 5.5), (10.0, 5.5)]), 12.0, 2.5, 6.0, 3.0, amb=0.6, k=1.1)
        ink = part('coal')
        if f:
            ink.flat(ink.R(6, 5, 8, 6), 0.2); ink.flat(ink.R(3, 1, 5, 2) | ink.R(9, 1, 11, 2), 0.2)
            t2 = part('snow'); t2.flat(t2.R(4, 6, 5, 7) | t2.R(9, 6, 10, 7), 0.95)
        if sd: ink.flat(ink.R(16, 3, 18, 4), 0.2); ink.flat(ink.R(11, 1, 13, 2), 0.2); t2 = part('snow'); t2.flat(t2.R(14, 5, 15, 7), 0.95)
        for (x, y) in ((1.0, 1.0), (12.0, 0.0), (0.0, 7.0), (13.5, 8.0)): h.line([(x, y), (x + 1.0, y + 1.0)], 1)
    if base == 'nemes':                                                 # a striped headcloth: flat over the brow, a wing falling to each shoulder
        if f: cloth = h.Pg([(-4.0, 13.5), (-2.6, 1.0), (1.5, -3.5), (12.5, -3.5), (16.6, 1.0), (18.0, 13.5), (12.6, 13.5), (12.6, 4.6), (1.4, 4.6), (1.4, 13.5)])
        elif bk: cloth = h.Pg([(-4.0, 13.5), (-2.6, 1.0), (1.5, -3.5), (12.5, -3.5), (16.6, 1.0), (18.0, 13.5)])
        else: cloth = h.Pg([(-3.0, 13.5), (-3.6, 1.0), (0.5, -3.5), (10.5, -3.5), (14.6, 1.0), (15.0, 4.6), (7.0, 4.6), (8.0, 13.5)])
        h.ball(cloth, 4.0, 0.0, 11.0, 11.0, amb=0.4)
        for y in (-1.5, 1.5, 4.5, 7.5, 10.5): h.line([(-4.0, y), (18.0, y)], 1)
        closed = False
    if base == 'crystal':                                               # a helm cut like a gem: flat faces, hard edges
        pts = [(-2.0, 10.0), (-2.6, 2.0), (1.5, -3.0), (7.0, -5.0), (12.5, -3.0), (16.6, 2.0), (16.0, 10.0)] if not sd else [(-3.0, 10.0), (-3.6, 2.0), (0.5, -3.0), (6.0, -5.0), (11.5, -3.0), (16.0, 3.0), (16.0, 10.0)]
        h.cuts = (0.42, 0.66, 0.9); m0 = h.Pg(pts); h.ball(m0, 3.5, -1.0, 9.0, 9.0, amb=0.4); closed = True
        for (p0, p1) in (((1.5, -3.0), (4.0, 4.0)), ((12.5, -3.0), (10.0, 4.0)), ((-2.6, 2.0), (4.0, 4.0)), ((16.6, 2.0), (10.0, 4.0)), ((4.0, 4.0), (10.0, 4.0))): h.line([p0, p1], 1)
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
        elif kind == 'horns_big':                                       # great horns: out from the temples, then up to a point well above the crown
            if not sd:
                L = [(0.6, 3.0), (-3.2, 2.4), (-6.4, -0.6), (-6.8, -7.0), (-4.6, -3.6), (-2.8, -0.6), (1.0, 0.2)]
                p.ball(p.Pg(L) | p.Pg(mir(L)), 2.0, -3.0, 11.0, 7.0, amb=0.35)
            else: p.ball(p.Pg([(4.0, 2.0), (-1.0, 1.4), (-5.2, -1.4), (-5.8, -7.0), (-3.2, -3.6), (-0.6, -0.8), (4.8, -0.2)]), 0.0, -3.0, 7.0, 7.0, amb=0.35)
        elif kind == 'wings_big':                                       # a swept wing rising from each side of the helm
            if not sd:
                L = [(0.6, 4.0), (-2.6, 2.0), (-6.6, -2.0), (-7.2, -7.5), (-4.6, -5.0), (-3.6, -6.6), (-2.2, -3.0), (-1.2, -4.4), (1.0, 0.6)]
                p.ball(p.Pg(L) | p.Pg(mir(L)), 3.0, -4.0, 12.0, 8.0, amb=0.5, k=1.1)
                for q in (L, mir(L)): p.line([q[2], q[8]], 1)
            else:
                L = [(5.0, 3.0), (0.0, 2.0), (-5.0, -1.0), (-7.0, -7.5), (-3.6, -5.0), (-2.6, -7.0), (-0.6, -3.4), (1.0, -5.0), (5.6, 0.2)]
                p.ball(p.Pg(L), 0.0, -4.0, 8.0, 8.0, amb=0.5, k=1.1); p.line([L[2], L[8]], 1)
        elif kind == 'crest':                                           # a fan of stiff hair from brow to nape
            cr = p.Pg([(4.4, -1.0), (4.0, -5.0), (7.0, -7.2), (10.0, -5.0), (9.6, -1.0)]) if not sd else p.Pg([(11.0, -0.6), (10.0, -5.0), (5.0, -7.2), (-1.0, -6.4), (-5.0, -2.0), (-5.4, 5.0), (-2.6, 3.0), (0.0, -1.0)])
            p.ball(cr, 6.0 if not sd else 3.0, -5.0, 6.0 if not sd else 9.0, 6.0, amb=0.4)
            for x in ((5.5, 7.0, 8.5) if not sd else (-2.0, 1.5, 5.0, 8.5)): p.line([(x, -1.5), (x - (0.0 if not sd else 1.0), -6.5)], 1)
        elif kind == 'spikes3':                                         # iron spikes along the top
            for x in ((2.0, 7.0, 12.0) if not sd else (2.0, 7.0, 12.0)): p.ball(p.Pg([(x - 1.6, -2.0), (x, -7.5), (x + 1.6, -2.0)]), x - 0.5, -5.0, 2.0, 4.0, amb=0.45)
        elif kind == 'sundisc':                                         # the sun's disc standing behind the head, its rays cut round its rim
            import math
            if not sd:
                p.ball(p.E(7.0, 0.5, 7.0, 6.0) & p.R(-6, -10, 20, 0), 5.0, -2.0, 9.0, 8.0, amb=0.35, k=1.0)
                for a in (-75, -50, -25, 0, 25, 50, 75):
                    r = math.radians(a - 90); c0 = (7.0 + math.cos(r) * 6.6, 0.5 + math.sin(r) * 5.6); tip = (7.0 + math.cos(r) * 9.4, 0.5 + math.sin(r) * 7.6); nx, ny = -math.sin(r) * 1.2, math.cos(r) * 1.2
                    p.flat(p.Pg([(c0[0] - nx, c0[1] - ny), tip, (c0[0] + nx, c0[1] + ny)]), 0.9)
            else: p.ball(p.Pg([(1.0, -3.0), (2.0, -9.5), (4.0, -9.5), (5.0, -3.0)]), 2.6, -6.0, 3.0, 6.0, amb=0.55, k=1.1)
        elif kind == 'spires_big':
            sp = [(0.0, -3.0, 1.5), (3.4, -6.0, 1.5), (7.0, -7.2, 1.8), (10.6, -6.0, 1.5), (14.0, -3.0, 1.5)] if not sd else [(0.0, -3.0, 1.5), (4.0, -7.5, 1.7), (9.0, -5.5, 1.6), (13.0, -2.5, 1.3)]
            p.cuts = (0.42, 0.66, 0.9)
            for (x, tp, w) in sp: p.ball(p.Pg([(x - w, 1.0), (x, tp), (x + w, 1.0)]), x - 0.6, tp + 2.0, 2.4, 4.0, amb=0.45)
        elif kind == 'antlers_big':
            if not sd:
                L = [(1.2, 1.4), (-2.4, -3.0), (-3.6, -7.2), (-2.2, -7.0), (-1.0, -3.6), (2.6, 0.4)]; T1 = [(-2.2, -3.0), (-6.6, -5.0), (-6.0, -3.4), (-2.0, -1.6)]; T2 = [(-3.0, -5.6), (-6.2, -7.4), (-4.8, -7.2), (-2.6, -6.4)]; T3 = [(-1.0, -3.0), (1.6, -6.4), (2.0, -5.0), (0.0, -2.0)]
                p.ball(p.Pg(L) | p.Pg(T1) | p.Pg(T2) | p.Pg(T3) | p.Pg(mir(L)) | p.Pg(mir(T1)) | p.Pg(mir(T2)) | p.Pg(mir(T3)), 3.0, -5.0, 12.0, 8.0, amb=0.4)
            else:
                L = [(5.0, 0.8), (2.6, -3.6), (1.8, -7.2), (3.2, -7.0), (4.2, -3.8), (6.6, 0.0)]; T1 = [(2.8, -3.2), (-1.8, -5.2), (-1.2, -3.8), (2.8, -2.0)]; T2 = [(2.4, -5.6), (6.8, -7.2), (6.4, -6.0), (3.0, -4.4)]
                p.ball(p.Pg(L) | p.Pg(T1) | p.Pg(T2), 3.0, -5.0, 7.0, 8.0, amb=0.4)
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
    # ---- 1.2.2: what is over the face
    glow = s.get('glow'); fmat = s.get('fm') or met
    def eyes(mat, lit=0.95):
        e = part(mat)
        if f: e.flat(e.R(4, 7, 5, 8) | e.R(9, 7, 10, 8), lit)
        if sd: e.flat(e.R(12, 7, 13, 8), lit)
    if face is not None:
        if fmode == 'slit':                                               # one slit across the eyes, breaths below it
            k = part('coal'); k.flat(k.R(2, 7, 12, 8) if f else k.R(9, 7, 16, 8), 0.12)
            if f: k.flat(k.R(4, 10, 5, 12) | k.R(9, 10, 10, 12), 0.12)
            if sd: k.flat(k.R(12, 10, 13, 12) | k.R(14, 10, 15, 12), 0.12)
            if glow: eyes(glow)
        elif fmode == 'cross':                                            # a cross cut for sight and breath
            k = part('coal'); k.flat((k.R(2, 7, 12, 8) | k.R(6, 5, 8, 12)) if f else (k.R(9, 7, 16, 8) | k.R(13, 5, 14, 12)), 0.12)
            if glow: eyes(glow)
        elif fmode == 'eyes2':                                            # two holes, and something shining in them
            k = part('coal'); k.flat((k.R(3, 6, 6, 9) | k.R(8, 6, 11, 9)) if f else k.R(11, 6, 14, 9), 0.12)
            if f: k.flat(k.R(5, 11, 9, 12), 0.12)
            if glow: eyes(glow)
        elif fmode == 'shadow':                                           # a hood's dark, and two eyes in it
            k = part('coal'); k.flat(face, 0.16)
            eyes(glow or 'snow')
        elif fmode == 'veil':                                             # cloth over the nose and mouth
            v = part(fmat); v.ball(face & (v.R(-3, 9, 18, 16)), 6.0 if f else 11.0, 10.0, 6.0, 5.0, amb=0.4)
            v.line([(3.0, 11.0), (11.0, 12.0)] if f else [(9.0, 11.0), (15.0, 12.0)], 1)
        elif fmode == 'grille':                                           # bars over the mouth
            k = part('coal'); k.flat(face & k.R(-3, 9, 18, 16), 0.14)
            g = part(fmat); bars = g.R(1, 9, 13, 10) if f else g.R(7, 9, 16, 10)
            for x in ((3, 5, 7, 9, 11) if f else (9, 11, 13, 15)): bars = bars | g.R(x, 9, x + 1, 14)
            g.flat(face & bars, 0.8)
        elif fmode == 'sack':                                             # a sack with two holes cut in it and a mouth sewn on
            v = part(fmat); v.ball(face, 6.0 if f else 11.0, 8.0, 7.0, 6.0, amb=0.45, k=0.9)
            k = part('coal')
            if f: k.flat(k.R(3, 6, 6, 9) | k.R(8, 6, 11, 9), 0.1); k.flat(k.R(3, 11, 4, 12) | k.R(5, 12, 6, 13) | k.R(7, 12, 8, 13) | k.R(9, 12, 10, 13) | k.R(11, 11, 12, 12), 0.1)
            if sd: k.flat(k.R(11, 6, 14, 9), 0.1); k.flat(k.R(10, 12, 11, 13) | k.R(12, 12, 13, 13) | k.R(14, 11, 15, 12), 0.1)
        elif fmode == 'beak':                                             # a leather mask with a long beak and two round glasses
            v = part(met); v.ball(face, 6.0 if f else 11.0, 8.0, 7.0, 6.0, amb=0.3)
            bk2 = part(fmat)
            if f: bk2.ball(bk2.Pg([(4.6, 8.6), (9.4, 8.6), (8.0, 14.5), (6.0, 14.5)]), 6.0, 9.5, 3.0, 5.0, amb=0.4)
            if sd: bk2.ball(bk2.Pg([(11.0, 7.6), (15.0, 8.4), (21.5, 12.0), (20.5, 13.0), (12.0, 12.0)]), 14.0, 9.0, 8.0, 4.0, amb=0.4)
            r = part('brass'); g = part('ice')
            if f: r.flat(r.E(3.6, 7.0, 2.2, 2.1) | r.E(10.4, 7.0, 2.2, 2.1), 0.6); g.flat(g.E(3.6, 7.0, 1.3, 1.2) | g.E(10.4, 7.0, 1.3, 1.2), 0.9)
            if sd: r.flat(r.E(10.6, 6.8, 2.2, 2.1), 0.6); g.flat(g.E(10.6, 6.8, 1.3, 1.2), 0.9)
        elif fmode == 'mask':                                             # a face of beaten metal: still eyes, a straight mouth
            v = part(fmat); v.ball(face, 5.0 if f else 10.0, 7.5, 7.0, 6.5, amb=0.4, k=1.1)
            k = part('coal')
            if f: k.flat(k.R(4, 7, 6, 8) | k.R(8, 7, 10, 8) | k.R(6, 11, 8, 12), 0.12); v.line([(7.0, 8.0), (7.0, 10.0)], 4); v.line([(3.0, 6.0), (6.0, 6.0)], 4); v.line([(8.0, 6.0), (11.0, 6.0)], 4)
            if sd: k.flat(k.R(11, 7, 14, 8) | k.R(12, 11, 15, 12), 0.12)
        elif fmode == 'skull':                                            # the skull's sockets, and embers in them; its teeth
            k = part('coal')
            if f: k.flat(k.E(4.2, 6.8, 1.9, 1.7) | k.E(9.8, 6.8, 1.9, 1.7), 0.1); k.flat(k.R(6, 9, 8, 10), 0.1)
            if sd: k.flat(k.E(11.4, 6.6, 1.9, 1.7), 0.1); k.flat(k.R(16, 9, 17, 10), 0.1)
            for x in ((4.5, 6.5, 8.5) if f else (11.5, 13.5, 15.5)): h.line([(x, 11.0), (x, 12.0)], 1)
            if glow: eyes(glow)
        elif fmode == 'visor':                                            # a plate of clear crystal over the eyes
            v = part(fmat); v.cuts = (0.42, 0.66, 0.9); v.flat(v.R(1, 6, 13, 9) if f else v.R(8, 6, 16, 9), 0.9)
            k = part('coal'); k.flat(k.R(2, 8, 12, 9) if f else k.R(9, 8, 16, 9), 0.2)
    m = h.lay(contour_onto=(fig.m != '') & (fig.m != met) & (fig.m != 'skin'))
    for a in acc: a.lay(contour_onto=(fig.m != '') & (fig.m != a.mat) & (fig.m != met) & (fig.m != 'skin'))
    return m
