"""Enemies: the bad folk of each island, who hunt its creatures. Built on the same pixel-by-pixel figure as the townsfolk,
then given their own skins, heads, marks and weapons. Output matches the creature sheets: 15 frames of 32 x 32
(idle 2, walk 4, wind, strike, hurt, wind2, strike2, front walk 2, back walk 2), and data/enemies.json."""
import os, json
from PIL import Image
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_people.py')).read()
exec(src[:src.index('POSES = [')])                        # Fig, person, hat, tones, hexc, LINE
OUT = '../assets/creatures'
FRAMES = [(0, 'idle', 0), (0, 'idle', .5), (0, 'run', 0), (0, 'run', 1 / 6), (0, 'run', 3 / 6), (0, 'run', 4 / 6), (0, 'chan', 0), (0, 'atk', 0), (0, 'hurt', 0), (0, 'guard', 0), (0, 'atk', 1),
          (1, 'run', 0), (1, 'run', .5), (2, 'run', 0), (2, 'run', .5)]
EYE = (40, 28, 40, 255)

WEAPONS = {   # name: (length, shaft colour, head colour, head kind)
 'club': (8, '#7a5636', '#5a3a26', 'knob'), 'cudgel': (7, '#8a6a44', '#8a6a44', 'knob'), 'dagger': (5, '#c8d0d8', '#c8d0d8', 'none'), 'blade': (9, '#c8d0d8', '#e8eef4', 'none'),
 'spear': (12, '#8a6a44', '#d8e0e8', 'tip'), 'staff': (11, '#6a4a30', '#8af0d0', 'orb'), 'axe': (9, '#7a5636', '#b8c0c8', 'axe'), 'torch': (8, '#6a4a30', '#ffb040', 'orb'),
 'scythe': (11, '#6a4a30', '#c8d0d8', 'hook'), 'pick': (8, '#7a5636', '#9aa8b8', 'axe'), 'bow': (9, '#8a5a34', '#e8dcc0', 'bow'), 'bone': (8, '#e8e0c8', '#f6f0e0', 'knob'), 'harpoon': (12, '#7a5636', '#9ad4f0', 'tip'),
}
def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

def dress(im, o, face, pose):
    """Everything that makes this figure something other than a villager: marks on the head, and the weapon in its hand."""
    px = im.load(); skin = set(tones(o.get('skin', '#f2c9a0'))); ys = [y for y in range(32) for x in range(32) if px[x, y][3]]; top = min(ys)
    def row(y): xs = [x for x in range(32) if px[x, y][3] and px[x, y] != LINE]; return (min(xs), max(xs)) if xs else None
    eyes = [(x, y) for y in range(top, top + 12) for x in range(32) if px[x, y] == EYE]
    hx = row(top + 5) or (12, 20); extra = {}
    feats = o.get('feats', ())
    if 'glow' in feats:
        for (x, y) in eyes: px[x, y] = tuple(hexc(o.get('glowcol', '#ffe040'))) + (255,)
    if 'skull' in feats and face != 2:
        for (x, y) in eyes:
            if y + 1 < 32 and px[x, y + 1] in skin: px[x, y + 1] = (70, 56, 70, 255)
        ey = eyes[0][1] if eyes else top + 5
        for x in range(hx[0] + 2, hx[1] - 1, 2):
            if px[x, ey + 3] in skin: px[x, ey + 3] = (90, 76, 90, 255)
    if 'mask' in feats and face != 2:
        mc = tones(o.get('maskcol', '#3a3a46')); ey = eyes[0][1] if eyes else top + 5
        for y in (ey + 2, ey + 3):
            for x in range(32):
                if px[x, y] in skin: px[x, y] = mc[0] if y == ey + 2 else mc[1]
    if 'paint' in feats and face != 2 and eyes:                    # a stripe of war paint under the eyes
        pc = tuple(hexc(o.get('paintcol', '#c0392b'))) + (255,)
        for x in range(32):
            if px[x, eyes[0][1] + 1] in skin: px[x, eyes[0][1] + 1] = pc
    sk = tones(o.get('skin', '#f2c9a0'))
    if 'ears' in feats:
        ey = (eyes[0][1] if eyes else top + 5)
        if face == 0: extra[(hx[0] - 1, ey)] = sk[0]; extra[(hx[0] - 2, ey - 1)] = sk[0]; extra[(hx[0] - 1, ey - 1)] = sk[1]
        else:
            for sx, d in ((hx[0], -1), (hx[1], 1)): extra[(sx + d, ey)] = sk[0]; extra[(sx + 2 * d, ey - 1)] = sk[0]; extra[(sx + d, ey - 1)] = sk[1]
    if 'horns' in feats:
        hc = tones(o.get('horncol', '#e8e0c8')); t2 = top
        pts = ((hx[0] + 1, -1), (hx[1] - 1, 1)) if face != 0 else ((hx[0] + 2, -1), (hx[1] - 2, 1))
        for sx, d in pts: extra[(sx, t2 - 1)] = hc[0]; extra[(sx + d, t2 - 2)] = hc[0]; extra[(sx + d, t2 - 3)] = hc[2]
    if 'tusks' in feats and face != 2 and eyes:
        ey = eyes[0][1]
        for (x, y) in eyes[:2]: px[x, ey + 3] = (246, 240, 224, 255)
    if 'crest' in feats:                                           # a ridge of spines or a mohawk along the top of the head
        cc = tones(o.get('crestcol', '#c0392b')); mid = (hx[0] + hx[1]) // 2
        for i, x in enumerate(range(hx[0] + 2, hx[1] - 1) if face == 0 else (mid, mid + 1)): extra[(x, top - 1)] = cc[0]; extra[(x, top - 2)] = cc[2] if (i % 2 == 0 or face != 0) else cc[0]
    if 'crown' in feats:                                           # a band of gold with points: whoever wears it gives the orders
        gc = tones(o.get('crowncol', '#e8b230'))
        for i, x in enumerate(range(hx[0] + 1, hx[1])):
            extra[(x, top)] = gc[0]
            if i % 2 == 0: extra[(x, top - 1)] = gc[2]
    if 'cap' in feats:                                             # a mushroom cap, wide and spotted
        cc = tones(o.get('capcol', '#c0392b'))
        for dy, grow in ((0, 3), (-1, 3), (-2, 2), (-3, 0)):
            for x in range(hx[0] - grow, hx[1] + grow + 1): extra[(x, top + 1 + dy)] = cc[0] if dy > -3 else cc[2]
        for x in range(hx[0] - 3, hx[1] + 4): extra[(x, top + 1)] = cc[1]
        for x in (hx[0] - 1, hx[0] + 3, hx[1] - 1): extra[(x, top - 1)] = (246, 240, 224, 255)
    if 'tail' in feats and face == 0:
        hy = top + 17
        for i, (dx, dy) in enumerate(((-1, 0), (-2, 0), (-3, 1), (-4, 1), (-5, 2))): extra[(hx[0] + dx, hy + dy)] = sk[1] if i % 2 else sk[0]
    # ---- the weapon, from the leading hand
    hands = [(x, y) for y in range(top + 11, 32) for x in range(32) if px[x, y] in skin]
    w = WEAPONS[o['weapon']]; L = w[0]; shaft = tones(w[1]); head = tones(w[2]); wp = {}
    if hands:
        hand = max(hands, key=lambda p: (p[0], -p[1])) if face != 2 else min(hands, key=lambda p: (p[0], p[1]))
        hxp, hyp = hand
        if pose in ('idle', 'run', 'hurt', 'guard', 'chan'): hxp += (2 if face == 0 else (2 if face == 1 else -2)); hyp -= 1      # carried clear of the body, so it reads
        if face == 0:
            d = {'idle': (0.35, -1), 'run': (0.45, -1), 'chan': (-0.7, -1), 'atk': (1, -0.05), 'hurt': (0.6, 0.6), 'guard': (-0.35, -1)}[pose]
            if o['weapon'] == 'bow' and pose in ('atk', 'chan', 'guard'): d = (0.15, -1)
        else: d = (0.12 if face == 1 else -0.12, -1)
        n = (d[0] ** 2 + d[1] ** 2) ** .5; ux, uy = d[0] / n, d[1] / n; back = 2 if w[3] != 'bow' else L // 2
        a = (round(hxp - ux * back), round(hyp - uy * back)); b = (round(hxp + ux * (L - back)), round(hyp + uy * (L - back)))
        pts = line(a, b)
        for i, q in enumerate(pts): wp[q] = shaft[0] if i % 3 else shaft[1]
        if w[3] == 'none':
            for q in pts[back + 1:]: wp[q] = head[0]
            wp[pts[-1]] = head[2]; wp[pts[back]] = (232, 178, 48, 255)
        elif w[3] == 'knob':
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): wp[(b[0] + dx, b[1] + dy)] = head[0] if (dx, dy) != (-1, -1) else head[2]
        elif w[3] == 'tip': wp[pts[-1]] = head[2]; wp[pts[-2]] = head[0]; wp[pts[-3]] = head[0]; wp[(pts[-3][0] + round(-uy), pts[-3][1] + round(ux))] = head[0]; wp[(pts[-3][0] - round(-uy), pts[-3][1] - round(ux))] = head[0]
        elif w[3] == 'orb':
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): wp[(b[0] + dx, b[1] + dy)] = head[0]
            wp[(b[0], b[1] - 1)] = head[2]
        elif w[3] in ('axe', 'hook'):
            sx = 1 if (face == 0 or face == 1) else -1
            for k in range(1, 4 if w[3] == 'axe' else 6):
                q = (pts[-2][0] + sx * k * (1 if abs(uy) > abs(ux) else 0) + (0 if abs(uy) > abs(ux) else 0), pts[-2][1] + (k if abs(ux) >= abs(uy) else (0 if w[3] == 'axe' else k // 2)))
                wp[q] = head[0]; 
                if w[3] == 'axe': wp[(q[0], q[1] + 1 if abs(uy) > abs(ux) else q[1])] = head[1]; wp[(q[0], q[1] - 1 if abs(uy) > abs(ux) else q[1])] = head[2]
        elif w[3] == 'bow':
            wp = {}; nx, ny = -uy, ux                                # an arc of wood and a pale string
            for i, q in enumerate(pts):
                bend = round(2.2 * (1 - (2 * i / max(1, len(pts) - 1) - 1) ** 2)); wp[(q[0] + round(nx * -bend) + (1 if face == 0 else 0), q[1] + round(ny * -bend))] = shaft[0]
            for q in pts[1:-1]: wp.setdefault((q[0] - (1 if face == 0 else 0), q[1]), head[0])
    for q, c in extra.items():
        if 0 <= q[0] < 32 and 0 <= q[1] < 32: px[q[0], q[1]] = c
    behind = face == 2
    for q, c in wp.items():
        if 0 <= q[0] < 32 and 0 <= q[1] < 32 and (not behind or px[q[0], q[1]][3] == 0 or px[q[0], q[1]] == LINE): px[q[0], q[1]] = c
    solid = {(x, y) for y in range(32) for x in range(32) if px[x, y][3] and px[x, y] != LINE}
    for (x, y) in solid:                                           # redraw the dark line round everything that was added
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if 0 <= q[0] < 32 and 0 <= q[1] < 32 and px[q[0], q[1]][3] == 0: px[q[0], q[1]] = LINE
    return im

# id, name, biome, tier, attack, element, hp, atk, spd, blurb, look
E = [
 ('foe_poacher', 'Hedge Poacher', 'meadow', 1, 'slam', 'earth', 30, 6, 46, "Sets snares along the hedges and clubs what they catch.", dict(skin='#e0b088', hair='#4a3a2a', shirt='#6a7a4a', legs='#4a4032', hat='hood', hatcol='#4a5a3a', feats=('mask',), maskcol='#3a3a2e', weapon='cudgel')),
 ('foe_snarer', 'Snare Archer', 'meadow', 2, 'spit', 'nature', 26, 7, 50, "Shoots from the long grass.", dict(skin='#c89870', hair='#8a5a2a', shirt='#8a7a4a', vest='#4a5a3a', legs='#5a4a3a', hat='cap', hatcol='#4a5a3a', weapon='bow')),
 ('foe_goblin', 'Thorn Goblin', 'forest', 1, 'bite', 'nature', 26, 6, 58, "Small, quick and always hungry.", dict(skin='#7aa84a', hair='#3a4a22', shirt='#6a4a30', legs='#4a3a2a', feats=('ears', 'glow'), glowcol='#ffe040', blush=False, weapon='dagger')),
 ('foe_goblin_spear', 'Goblin Stalker', 'forest', 2, 'charge', 'shadow', 38, 8, 52, "Hunts among the roots with a long spear.", dict(skin='#5a8a3a', hair='#2a3a1a', shirt='#3a3a2a', vest='#6a2a2a', legs='#3a3028', feats=('ears', 'paint', 'glow'), paintcol='#e8e0c8', glowcol='#ff8a3a', blush=False, weapon='spear')),
 ('foe_raider', 'Dune Raider', 'desert', 1, 'slam', 'earth', 32, 7, 50, "Hunts desert creatures for hides and horn.", dict(skin='#b8825a', hair='#e8dcc0', shirt='#d8c8a0', vest='#8a3a2a', legs='#7a6a52', hat='hood', hatcol='#e8dcc0', feats=('mask',), maskcol='#8a3a2a', blush=False, weapon='blade')),
 ('foe_hexer', 'Sand Hexer', 'desert', 2, 'burst', 'fire', 30, 9, 44, "Uses magic to dry creatures to dust.", dict(skin='#a8744a', hair='#2a2028', shirt='#5a2a4a', legs='#3a2a3a', skirt='#5a2a4a', hat='hood', hatcol='#3a2038', feats=('glow',), glowcol='#ff9a3a', blush=False, weapon='staff')),
 ('foe_troll', 'Ice Troll', 'tundra', 2, 'slam', 'frost', 50, 9, 40, "Breaks the ice to reach what sleeps under it.", dict(skin='#8ab0c8', hair='#e8f0f8', shirt='#6a5a4a', legs='#4a4a5a', feats=('tusks', 'ears'), blush=False, weapon='club')),
 ('foe_rimestalker', 'Rime Stalker', 'tundra', 1, 'charge', 'frost', 30, 7, 54, 'Follows tracks in the snow for days.', dict(skin='#c8d8e8', hair='#5a6a8a', shirt='#e8eef4', vest='#5a6a8a', legs='#5a6a8a', hat='hood', hatcol='#e8eef4', feats=('mask',), maskcol='#5a6a8a', blush=False, weapon='spear')),
 ('foe_lizard', 'Mire Lizard', 'swamp', 1, 'charge', 'water', 32, 7, 52, "Waits in the reeds with a spear.", dict(skin='#4a8a6a', hair='#4a8a6a', shirt='#6a5a3a', legs='#3a4a3a', feats=('tail', 'crest', 'glow'), crestcol='#c8a030', glowcol='#ffe040', blush=False, weapon='spear')),
 ('foe_bogwitch', 'Bog Witch', 'swamp', 2, 'spit', 'nature', 30, 9, 42, "Boils marsh creatures down to make dyes.", dict(skin='#a8c890', hair='#3a4a3a', shirt='#3a4a3a', legs='#2a3a2a', skirt='#3a4a3a', hat='wizard', hatcol='#2a3a2a', trim='#8ac84a', feats=('glow',), glowcol='#8aff5a', blush=False, weapon='staff')),
 ('foe_cultist', 'Ash Cultist', 'volcanic', 1, 'burst', 'fire', 30, 7, 46, "Throws creatures into the volcano.", dict(skin='#d8a888', hair='#2a2028', shirt='#3a2a2e', legs='#2a2028', skirt='#3a2a2e', hat='hood', hatcol='#2a2028', feats=('glow',), glowcol='#ff5a2a', blush=False, weapon='torch')),
 ('foe_cinder', 'Cinder Brute', 'volcanic', 2, 'slam', 'fire', 52, 10, 42, "Its skin is as hard as cooled lava.", dict(skin='#b84a3a', hair='#2a2028', shirt='#3a3038', legs='#2a2028', feats=('horns', 'tusks', 'glow'), horncol='#2a2028', glowcol='#ffe040', blush=False, weapon='axe')),
 ('foe_ghoul', 'Prism Ghoul', 'crystal', 1, 'bite', 'crystal', 30, 7, 56, "Feeds on anything that glows.", dict(skin='#c8b8e8', hair='#7a5ac8', shirt='#4a3a6a', legs='#3a2a5a', feats=('glow', 'ears'), glowcol='#8af0ff', blush=False, weapon='dagger')),
 ('foe_cutter', 'Shard Cutter', 'crystal', 2, 'sting', 'crystal', 40, 9, 48, "Cuts crystal off living creatures and sells it.", dict(skin='#e0b088', hair='#5a4a7a', shirt='#6a5a8a', vest='#3a2a5a', legs='#3a3048', hat='cap', hatcol='#3a2a5a', feats=('mask',), maskcol='#8af0ff', weapon='pick')),
 ('foe_deckhand', 'Reef Pirate', 'coast', 1, 'slam', 'water', 30, 6, 52, "Nets everything in the shallows and moves on.", dict(skin='#c89870', hair='#2a2a32', shirt='#e8e0d0', vest='#2f5a8a', legs='#3a3a4a', hat='cap', hatcol='#c0392b', feats=('paint',), paintcol='#2a2a32', weapon='blade')),
 ('foe_harpooner', 'Harpooner', 'coast', 2, 'spit', 'storm', 36, 9, 46, "Can hit a gull with a harpoon at eighty paces.", dict(skin='#8a5a3a', hair='#e8e0d0', shirt='#3a5a6a', legs='#2a3a4a', hat='straw', hatcol='#d8c890', trim='#2f5a8a', blush=False, weapon='harpoon')),
 ('foe_scarecrow', 'Straw Reaver', 'autumn', 1, 'slam', 'nature', 30, 7, 48, "Looks like a scarecrow. It is not.", dict(skin='#d8c080', hair='#d8a040', shirt='#8a4a2a', legs='#5a4a3a', hat='straw', hatcol='#c8a040', trim='#8a4a2a', feats=('skull',), blush=False, weapon='scythe')),
 ('foe_crowcaller', 'Crow Caller', 'autumn', 2, 'volley', 'shadow', 32, 8, 46, "Whistles to call down a flock of crows.", dict(skin='#e0c8b0', hair='#2a2028', shirt='#2a2028', legs='#2a2028', cape='#3a2a3a', hat='hood', hatcol='#2a2028', feats=('glow',), glowcol='#ff5a2a', blush=False, weapon='staff')),
 ('foe_rotter', 'Rot Forager', 'fungal', 1, 'bite', 'nature', 30, 6, 48, "More mushroom than person now.", dict(skin='#c8c0a0', hair='#8a7a5a', shirt='#6a5a7a', legs='#4a3a4a', feats=('cap', 'glow'), capcol='#b8482a', glowcol='#8af0d0', blush=False, weapon='club')),
 ('foe_sporepriest', 'Spore Priest', 'fungal', 2, 'burst', 'shadow', 34, 9, 42, "Raises its dead with spores.", dict(skin='#a8a0c0', hair='#5a4a7a', shirt='#4a3a5a', legs='#3a2a4a', skirt='#4a3a5a', feats=('cap', 'glow'), capcol='#7a5ac8', glowcol='#ffe040', blush=False, weapon='staff')),
 ('foe_marauder', 'Steppe Marauder', 'steppe', 1, 'charge', 'earth', 34, 7, 54, "Chases herds down on foot.", dict(skin='#c89870', hair='#2a2028', shirt='#8a6a44', vest='#5a3a26', legs='#5a4a3a', feats=('horns', 'paint'), horncol='#e8e0c8', paintcol='#c0392b', blush=False, weapon='axe')),
 ('foe_howler', 'Wind Howler', 'steppe', 2, 'volley', 'storm', 32, 8, 50, "Fires three arrows before the first one lands.", dict(skin='#a8744a', hair='#e8e0d0', shirt='#5a6a7a', legs='#4a4a52', hat='hood', hatcol='#8a8a92', feats=('paint',), paintcol='#e8e0c8', blush=False, weapon='bow')),
 ('foe_bonepicker', 'Bone Picker', 'barrens', 1, 'slam', 'earth', 28, 7, 48, "A skeleton that scavenges the Barrens.", dict(skin='#e8e0c8', hair='#e8e0c8', shirt='#5a4a42', legs='#3a3038', feats=('skull',), blush=False, weapon='bone')),
 ('foe_gravewarden', 'Grave Warden', 'barrens', 2, 'charge', 'shadow', 44, 9, 46, "Counts everything that dies in the Barrens.", dict(skin='#d8d0b8', hair='#3a3038', shirt='#3a3038', legs='#2a2028', cape='#4a2a3a', hat='hood', hatcol='#3a3038', feats=('skull', 'glow'), glowcol='#8af0ff', blush=False, weapon='spear')),
 # ---- the ones who give the orders: one on each island, rarer and much harder
 ('foe_poacher_captain', 'Poacher Captain', 'meadow', 3, 'sting', 'earth', 80, 11, 50, "Leads the poachers. Knows every burrow in the meadow.", dict(skin='#e0b088', hair='#2a2028', shirt='#3a4a2e', vest='#2a2e22', legs='#2a2a26', cape='#5a2a2a', hat='straw', hatcol='#3a2a22', trim='#c0392b', feats=('mask',), maskcol='#2a2a26', weapon='blade')),
 ('foe_goblin_shaman', 'Goblin Shaman', 'forest', 3, 'volley', 'shadow', 70, 12, 46, "Leads the goblins and is always hungry.", dict(skin='#6a9a3a', hair='#2a3a1a', shirt='#4a2a4a', legs='#3a2a3a', skirt='#4a2a4a', feats=('ears', 'crest', 'paint', 'glow'), crestcol='#c0392b', paintcol='#e8e0c8', glowcol='#ff5aff', blush=False, weapon='staff')),
 ('foe_warlord', 'Dune Warlord', 'desert', 3, 'charge', 'fire', 90, 12, 50, "Leads the raiders. Wears the horns of their kills.", dict(skin='#8a5a3a', hair='#2a2028', shirt='#3a2a2a', vest='#8a3a2a', legs='#4a3a32', cape='#8a2a22', feats=('horns', 'mask', 'paint'), horncol='#e8e0c8', maskcol='#2a2028', paintcol='#e8b230', blush=False, weapon='axe')),
 ('foe_troll_chief', 'Troll Chieftain', 'tundra', 3, 'slam', 'frost', 100, 12, 40, "The oldest and strongest of the ice trolls.", dict(skin='#6a98b8', hair='#e8f0f8', shirt='#5a4a42', legs='#3a3a4a', cape='#e8f0f8', feats=('tusks', 'ears', 'horns', 'crown'), horncol='#d8e8f0', crowncol='#8ad8ff', blush=False, weapon='club')),
 ('foe_mire_seer', 'Mire Seer', 'swamp', 3, 'burst', 'water', 74, 12, 44, "Tells the lizards where the nests are.", dict(skin='#3a7a6a', hair='#3a7a6a', shirt='#2a3a4a', legs='#2a3038', cape='#4a2a5a', feats=('tail', 'crest', 'glow', 'paint'), crestcol='#8af0d0', glowcol='#8af0d0', paintcol='#e8e0c8', blush=False, weapon='staff')),
 ('foe_pyre_priest', 'Pyre Priest', 'volcanic', 3, 'volley', 'fire', 76, 12, 44, "Leads the cult of the volcano.", dict(skin='#c89878', hair='#2a2028', shirt='#6a1e1e', legs='#2a2028', skirt='#6a1e1e', cape='#2a2028', hat='hood', hatcol='#6a1e1e', feats=('horns', 'glow'), horncol='#ffb040', glowcol='#ffe040', blush=False, weapon='torch')),
 ('foe_baron', 'Shard Baron', 'crystal', 3, 'sting', 'crystal', 84, 12, 50, "Buys stolen crystal by the cartload.", dict(skin='#e0b088', hair='#e8e0f0', shirt='#3a2a5a', vest='#8a6ac8', legs='#2a2038', cape='#5a3a8a', hat='wizard', hatcol='#3a2a5a', trim='#8af0ff', feats=('mask',), maskcol='#8af0ff', weapon='blade')),
 ('foe_reef_captain', 'Reef Captain', 'coast', 3, 'charge', 'water', 86, 12, 50, "Commands three pirate ships.", dict(skin='#a8744a', hair='#2a2a32', shirt='#e8e0d0', vest='#8a2a2a', legs='#2a2a3a', cape='#1e3a5a', hat='straw', hatcol='#2a2a32', trim='#e8b230', feats=('paint',), paintcol='#2a2a32', blush=False, weapon='blade')),
 ('foe_harvest_king', 'Harvest King', 'autumn', 3, 'slam', 'shadow', 90, 12, 46, "The first scarecrow. The others follow it.", dict(skin='#c8b070', hair='#d8a040', shirt='#5a2a1a', legs='#3a2a22', cape='#c85a1a', feats=('skull', 'crown', 'glow'), glowcol='#ffb040', crowncol='#d8a040', blush=False, weapon='scythe')),
 ('foe_mold_mother', 'Mold Mother', 'fungal', 3, 'burst', 'nature', 80, 12, 40, "The leader of the foragers in the hollow.", dict(skin='#b8b0c8', hair='#5a4a7a', shirt='#3a2a4a', legs='#2a2038', skirt='#3a2a4a', cape='#7a2a4a', feats=('cap', 'glow', 'paint'), capcol='#c8a030', glowcol='#8af0d0', paintcol='#8af0d0', blush=False, weapon='staff')),
 ('foe_khan', 'Howler Khan', 'steppe', 3, 'charge', 'storm', 92, 12, 54, "Has never lost a chase.", dict(skin='#b8825a', hair='#2a2028', shirt='#5a4a3a', vest='#3a2a22', legs='#4a3a32', cape='#e8e0d0', feats=('horns', 'crest', 'paint'), horncol='#2a2028', crestcol='#c0392b', paintcol='#c0392b', blush=False, weapon='spear')),
 ('foe_ossuary', 'Ossuary Knight', 'barrens', 3, 'sting', 'shadow', 90, 12, 48, "Wears armor made of bones.", dict(skin='#e8e0c8', hair='#e8e0c8', shirt='#4a4a52', vest='#8a8a92', legs='#2a2a32', cape='#3a1e2a', feats=('skull', 'horns', 'glow'), horncol='#e8e0c8', glowcol='#ff5a2a', blush=False, weapon='bone')),
]
DROPS = {'meadow': ['fiber', 'hide'], 'forest': ['wood', 'fiber'], 'desert': ['hide', 'stone'], 'tundra': ['hide', 'stone'], 'swamp': ['fiber', 'gel'], 'volcanic': ['ore', 'stone'], 'crystal': ['crystal', 'ore'],
         'coast': ['shell', 'fiber'], 'autumn': ['wood', 'berries'], 'fungal': ['gel', 'fiber'], 'steppe': ['hide', 'feather'], 'barrens': ['stone', 'ore']}
import sys
if '--old' not in sys.argv: raise SystemExit('The enemy folk are drawn by gen_foes.py now. This file is kept for their table (E) and their weapons.')
out = []
for (eid, name, biome, tier, attack, element, hp, atk, spd, blurb, look) in E:
    sh = Image.new('RGBA', (48 * len(FRAMES), 48), (0, 0, 0, 0)); x0 = y0 = 48; x1 = y1 = 0                    # at the tamer's height, in a 48 frame: feet on the same line as every other creature
    for i, (face, pose, t) in enumerate(FRAMES):
        fr0 = tall(dress(person(look, face, pose, t), look, face, pose)); fr = Image.new('RGBA', (48, 48), (0, 0, 0, 0)); fr.paste(fr0, (8, 8), fr0); sh.paste(fr, (i * 48, 0))
        if i < 2:
            bb = fr.getbbox(); x0 = min(x0, bb[0]); y0 = min(y0, bb[1]); x1 = max(x1, bb[2]); y1 = max(y1, bb[3])
    sh.save(f'{OUT}/{eid}.png')
    out.append({'id': eid, 'name': name, 'biome': biome, 'plan': 'humanoid', 'size': 48, 'tier': tier, 'temper': 'hostile', 'attack': attack, 'element': element, 'ability': '', 'blurb': blurb,
                'variants': ['', '', '', '', ''], 'hp': round(hp * 1.5), 'atk': round(atk * 1.3), 'spd': spd, 'value': 0, 'drops': DROPS[biome], 'flying': False, 'boss': False, 'box': [x0, y0, x1 - x0, y1 - y0], 'enemy': True})
json.dump(out, open('../data/enemies.json', 'w'), indent=1)
big = Image.new('RGBA', (48 * 15, 48 * len(E)), (86, 120, 70, 255))
for i, e in enumerate(E): im = Image.open(f'{OUT}/{e[0]}.png'); big.paste(im, (0, i * 48), im)
big.resize((big.width * 3, big.height * 3), Image.NEAREST).save('/tmp/enemies.png'); print(len(out), 'enemies')
