"""1.7.0: the village chiefs (one sheet each, assets/creatures/chiefs/<village>.png) and the great beasts (assets/creatures/beasts/<zone>.png), painted with
the same kits as the enemies they lead, each with a face, a hat and a weapon of its own. The twelve chiefs who are bosses are drawn larger.
    python3 art171_bosses.py [names] | view"""
import os, sys
import numpy as np
from PIL import Image
import art170_kit2 as K2
from art170_kit2 import SCALE, ROOT, grounded, ramp
import art171_folk as F, art171_beasts as B
from art171_folk import P_, GOB, HOB, BLUE, SEA, VIO, PALE, LIZ, TEAL, ASH, MOLD, BONE, SACK
BIG = {'meadow_lookout', 'forest_thornkeep', 'autumn_mill', 'coast_fort', 'swamp_coven', 'fungal_farm', 'steppe_warcamp', 'desert_market', 'barrens_dig', 'volcanic_forge', 'crystal_mine', 'tundra_camp'}
CHIEFS = {
    'meadow_lookout': P_(HOB, k=1.2, weapon='cleaver', hat='pelt', hc='fur_fox', tunic='leaf_dark', chest='leather', sleeve='leaf_dark', pants='bark_dark', boot='leather', cape='leaf', belt='straw', beard='hair_black', pauldron='bark'),
    'meadow_hedgerow': P_(GOB, k=1.1, weapon='dagger', hat='straw', hrim='leaf:2', tunic='cloth_green', sleeve='cloth_yellow', pants='bark_dark', cape='leaf_dark', belt='leather', ear=1.1),
    'meadow_orchard': P_(GOB, k=1.14, weapon='axe', hat='bandana', hc='cloth_red', tunic='cloth_yellow', sleeve='cloth_yellow', pants='cloth_brown', beard='hair_gray', belt='cloth_red', nose=1.3),
    'forest_thornkeep': P_(GOB, k=1.24, weapon='axe', wm='iron', hat='helm', hc='bark', horns=1, tunic='bark_dark', chest='bark', sleeve='grass_forest', pants='bark_dark', boot='bark', cape='grass_forest', pauldron='leaf_dark', beard='leaf_dark', ruff='leaf_dark', eye='magic_red'),
    'forest_webwood': P_(VIO, k=1.12, weapon='staff', head_w='orb', orb='snow', hat='hood', hc='snow', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='snow:4', ruff='snow', eye='magic_red', hair='cloth_white'),
    'forest_logging': P_(HOB, k=1.18, weapon='axe', hat='bandana', hc='cloth_red', tunic='cloth_red', chest='leather', sleeve='skin_hobgoblin', pants='cloth_blue', boot='leather', beard='hair_ginger', belt='leather'),
    'autumn_mill': P_(SACK, face='sack', k=1.22, weapon='scythe', big=1, hat='straw', hrim='cloth_white:3', tunic='cloth_white', chest='leather', sleeve='cloth_white', pants='cloth_brown', boot='straw', sash='cloth_red', cape='wheat', thin=.98, leg=2),
    'autumn_crowfields': P_(SACK, face='sack', k=1.14, weapon='staff', head_w='cage', orb='magic_gold', hat='pointy', hc='cloth_black', tunic='cloth_black', sleeve='cloth_black', pants='cloth_brown', boot='straw', cape='slate', ruff='slate', thin=.8, leg=2),
    'autumn_hamlet': P_(SACK, face='sack', k=1.18, weapon='scythe', hat='crown', hc='bark', gem='leaf_autumn', tunic='leaf_autumn', chest='bark', sleeve='cloth_brown', pants='cloth_brown', boot='straw', cape='leaf_red', thin=.86, leg=2),
    'coast_fort': P_(SEA, k=1.24, weapon='sword', curve_w=3.6, wm='gold', wl='gold:5', hat='tricorn', hc='cloth_navy', hrim='gold:4', tunic='cloth_navy', chest='cloth_white', pants='cloth_white', sleeve='cloth_navy', cape='cloth_red', pauldron='gold', beard='cloth_white', belt='gold', boot='cloth_black'),
    'coast_beacon': P_(SEA, k=1.14, weapon='spear', barb=1, hat='hood', hc='cloth_yellow', tunic='cloth_yellow', sleeve='cloth_yellow', pants='cloth_navy', cape='cloth_yellow', hair='leaf_teal', eye='petal_yellow'),
    'coast_reach': P_(SEA, k=1.16, weapon='sword', curve_w=3, hat='tricorn', hc='cloth_red', tunic='cloth_white', sleeve='cloth_white', chest='cloth_red', pants='cloth_brown', beard='hair_black', belt='cloth_red'),
    'swamp_coven': P_(MOLD, k=1.2, weapon='staff', head_w='skull', orb='magic_green', hat='pointy', hc='cloth_purple', hrim='magic_green:3', robe=1, tunic='cloth_purple', sleeve='cloth_purple', hair='cloth_white', nose=1.7, eye='magic_green', trim='magic_green:2', ruff='fur_cream', cape='cloth_black'),
    'swamp_pumps': P_(MOLD, k=1.14, weapon='hammer', hat='bandana', hc='cloth_green', tunic='mud', chest='leather', sleeve=MOLD, pants='mud', hair='grass_swamp', nose=1.4, eye='magic_green'),
    'swamp_stilts': P_(LIZ, face='lizard', belly='wheat', k=1.16, weapon='spear', hat='none', crest='cloth_red', tunic='reed', skirt='leather', pants=LIZ, sleeve=LIZ, boot=LIZ, tailc=LIZ, ruff='fur_fox', cape='reed'),
    'fungal_farm': P_(MOLD, k=1.24, weapon='scythe', big=1, hat='cap', hc='crystal_violet', tunic='cloth_purple', chest='bark', sleeve=MOLD, pants='bark_dark', boot='bark', cape='moss_fungal', ruff='moss_fungal', eye='magic_pink', beard='magic_violet'),
    'fungal_glow': P_(VIO, k=1.14, weapon='hammer', hat='cap', hc='gold', tunic='leather', chest='leather', sleeve=VIO, pants='cloth_purple', eye='magic_gold', beard='cloth_white'),
    'fungal_hollow': P_(MOLD, k=1.16, weapon='club', hat='cap', hc='petal_red', tunic='bark', chest='bark', pauldron='petal_red', sleeve=MOLD, pants='bark_dark', eye='magic_green', off='shield', shc='petal_red'),
    'steppe_warcamp': P_(HOB, k=1.28, weapon='spear', wm='steel', hat='helm', hc='gold', plume='cloth_red', tunic='cloth_red', chest='gold', pants='cloth_red', sleeve='cloth_red', cape='cloth_red', pauldron='gold', beard='hair_black', ruff='fur_cream', boot='fur_fox', belt='gold'),
    'steppe_sentinels': P_(PALE, k=1.14, weapon='staff', head_w='crystal', orb='magic_gold', hat='pelt', hc='slate', robe=1, tunic='cloth_blue', sleeve='cloth_blue', trim='magic_gold:3', eye='magic_gold', hair='cloth_white'),
    'steppe_stones': P_(HOB, k=1.16, weapon='axe', hat='topknot', hc='hair_black', tunic='leather', chest='iron', sleeve='skin_hobgoblin', pants='cloth_brown', boot='fur_fox', pauldron='fur_fox', ruff='fur_fox', cape='cloth_orange'),
    'desert_market': P_(HOB, k=1.18, weapon='sword', curve_w=5.4, wm='gold', wl='gold:5', hat='turban', hc='cloth_purple', plume='gold', tunic='cloth_teal', chest='gold', sleeve='cloth_white', pants='cloth_purple', sash='gold', cape='cloth_purple', beard='hair_black', belt='gold'),
    'desert_dig': P_(HOB, k=1.16, weapon='pick', hat='turban', hc='cloth_orange', tunic='cloth_brown', chest='leather', sleeve='cloth_white', pants='cloth_brown', mask='cloth_orange', belt='leather'),
    'desert_boneyard': P_(BONE, face='skull', k=1.18, weapon='scythe', hat='turban', hc='cloth_black', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='gold:3', eye='magic_red', thin=.86, cape='cloth_red'),
    'barrens_dig': P_(BONE, face='skull', k=1.24, weapon='shovel', hat='lamp', hc='iron', tunic='cloth_brown', chest='leather', ribs=1, pants='cloth_brown', sleeve=BONE, boot='leather', eye='magic_gold', pauldron='iron', cape='cloth_brown', belt='brass', thin=.96),
    'barrens_ossuary': P_(BONE, face='skull', k=1.18, weapon='bone', hat='crown', hc='marble', gem='cloth_red', tunic='cloth_red', chest='marble', ribs=1, pants='cloth_black', sleeve='cloth_red', cape='cloth_red', eye='magic_red', thin=.84),
    'barrens_well': P_(MOLD, k=1.14, weapon='shovel', hat='hood', hc='cloth_gray', robe=1, tunic='cloth_gray', sleeve='cloth_gray', hair='cloth_white', nose=1.6, eye='magic_green', trim='brass:3'),
    'volcanic_forge': P_(ASH, k=1.28, weapon='hammer', wm='fire', hat='topknot', hc='coal', mask='iron', tunic='leather', chest='iron', pants='coal', sleeve=ASH, boot='iron', beard='fire', pauldron='iron', eye='fire', pupil='fire:5', belt='brass'),
    'volcanic_cult': P_(ASH, k=1.18, weapon='staff', head_w='fire', ws='iron', orb='fire', hat='flames', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='fire:3', cape='cloth_red', ruff='coal', eye='fire', pupil='fire:5', chest='gold'),
    'volcanic_roost': P_(HOB, k=1.14, weapon='spear', wm='fire', hat='feathers', hc='cloth_red', hc2='cloth_orange', tunic='cloth_red', chest='leather', sleeve='skin_hobgoblin', pants='coal', boot='iron', cape='cloth_orange', eye='fire'),
    'crystal_mine': P_(VIO, k=1.24, weapon='pick', hat='lamp', hc='steel', tunic='cloth_navy', chest='steel', sleeve=VIO, pants='cloth_navy', boot='iron', pauldron='crystal_blue', beard='cloth_white', shards='crystal_blue', eye='magic_teal', belt='leather', cape='cloth_blue'),
    'crystal_claims': P_(VIO, k=1.14, weapon='sword', wm='crystal_blue', wl='crystal_blue:4', curve_w=0, hat='tricorn', hc='cloth_purple', tunic='cloth_purple', chest='silver', sleeve='cloth_purple', pants='cloth_navy', eye='magic_teal', belt='silver'),
    'crystal_warrens': P_(VIO, k=1.16, weapon='claws', hat='none', hair='cloth_white', shards='crystal_pink', tunic=VIO, skirt='cloth_purple', pants=VIO, sleeve=VIO, boot=VIO, eye='magic_pink', pupil='magic_pink:4', thin=.9, ear=1.2, ribs=1),
    'tundra_camp': P_(BLUE, face='troll', k=1.32, weapon='axe', wm='ice', hat='helm', hc='steel', horns=1, hair='cloth_white', beard='cloth_white', tunic='cloth_red', chest='steel', pants='cloth_navy', sleeve='water', boot='fur_cream', ear=.5, ruff='fur_cream', cape='cloth_red', pauldron='steel', nose=1.2),
    'tundra_barrows': P_(PALE, k=1.14, weapon='staff', head_w='skull', orb='magic_blue', hat='hood', hc='cloth_navy', hrim='ice:3', robe=1, tunic='cloth_navy', sleeve='cloth_navy', trim='ice:3', eye='magic_blue', hair='cloth_white'),
    'tundra_seals': P_(BLUE, face='troll', k=1.22, weapon='spear', barb=1, hat='pelt', hc='fur_cream', tunic='fur_fox', skirt='fur_cream', pants='water', sleeve='water', boot='fur_cream', ear=.55, ruff='fur_cream', beard='hair_gray', nose=1.3)}
def swap(fr, pairs):
    """The same drawing in other colors: every step of one ramp becomes the same step of another."""
    out = []
    for f in fr:
        q = f.copy()
        for a, b in pairs:
            ra = K2.RAMPS[a]; rb = K2.RAMPS[b]
            for i, h in enumerate(ra):
                m = (f[..., :3] == np.array(K2.rgb(h), np.uint8)).all(-1) & (f[..., 3] > 0)
                if m.any(): q[m, :3] = K2.rgb(rb[round(i * (len(rb) - 1) / max(1, len(ra) - 1))])
        out.append(q)
    return out
BEASTS = {
    'meadow': B.fr_q(dict(col=['bark_dark:0', 'bark_dark:1', 'bark:1', 'bark:2', 'bark:3'], body=10.6, leg=9, long=11, hump=5, neck=8, nh=0, ear=4, mane='leaf_dark', mh=10, snout=10, nose=3.6, muzzle='fur_fox', tusk=1, tail='whip', chest=1.16, eye='magic_red')),
    'autumn': B.fr_b(dict(col=['ink:0', 'ink:1', 'coal:2', 'cloth_purple:1', 'cloth_purple:3'], leg=8, legc='coal', beakc='brass', beak=10, nx=9, ny=8, z=1.02, eye='magic_red', ruff='cloth_black')),
    'coast': B.BEASTS['foe_snapper'], 'swamp': B.BEASTS['foe_gulper'], 'fungal': B.BEASTS['foe_sporehulk'], 'desert': B.BEASTS['foe_scarab'], 'volcanic': B.BEASTS['foe_slaggolem'], 'crystal': B.BEASTS['foe_prismeye'], 'tundra': B.BEASTS['foe_yeti'],
    'steppe': B.fr_q(dict(col=['bark_dark:0', 'bark:1', 'wood:2', 'wood_light:2', 'wood_light:3'], body=7.8, leg=13, long=11, hump=6, rump=.74, neck=8, nh=6, ear=6, mane='cloth_red', mh=8, tail='brush', spots='bark_dark', snout=8, muzzle='bark_dark', eye='magic_gold', paw='bark_dark')),
    'barrens': B.fr_q(dict(col=['bark_pale:0', 'marble:0', 'marble:1', 'marble:2', 'marble:4'], body=7.4, leg=14, long=11, neck=8, nh=8, ear=5, bones=1, thin=.66, tail='whip', snout=10, eye='magic_teal', mane='magic_teal'))}
SWAPS = {'swamp': [('grass_swamp', 'mud'), ('slate', 'grass_swamp')], 'crystal': [('crystal_blue', 'crystal_violet')], 'desert': [('cloth_blue', 'gold'), ('water', 'brass')]}
def draw(kind, n, k):
    SCALE[0] = k
    try: fr = F.frames(CHIEFS[n]) if kind == 'chiefs' else BEASTS[n]()
    finally: SCALE[0] = 1.0
    if kind == 'beasts' and n in SWAPS: fr = swap(fr, SWAPS[n])
    return fr if (kind == 'beasts' and n in ('crystal',)) else grounded(fr)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q != 'view']; todo = [('chiefs', n, 1.6 if n in BIG else 1.2) for n in CHIEFS] + [('beasts', n, 2.0) for n in BEASTS]; todo = [t for t in todo if not a or t[1] in a]; os.makedirs(ROOT + 'assets/creatures/beasts', exist_ok=True); prev = []
    for kind, n, k in todo:
        fr = draw(kind, n, k); Image.fromarray(np.concatenate(fr, 1)).save(ROOT + 'assets/creatures/%s/%s.png' % (kind, n)); prev.append((n, fr))
    c = 128; per = 3; m = Image.new('RGB', (per * 5 * c, ((len(prev) + per - 1) // per) * c), (86, 128, 74))
    for i, (n, fr) in enumerate(prev):
        for j, q in enumerate((0, 9, 7, 11, 13)): t = Image.fromarray(fr[q]); m.paste(t, (i % per * 5 * c + j * c + (c - t.width) // 2, i // per * c + c - t.height), t)
    m.save('/tmp/c.png'); print(len(prev), m.size)
