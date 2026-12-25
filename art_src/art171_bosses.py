"""1.7.0: the village chiefs (one sheet each, assets/creatures/chiefs/<village>.png) and the great beasts (assets/creatures/beasts/<zone>.png), painted with
the same kits as the enemies they lead, each with a face, a hat and a weapon of its own. The twelve chiefs who are bosses are drawn larger.
    python3 art171_bosses.py [names] | view"""
import os, sys
import numpy as np
from PIL import Image
import art170_kit2 as K2
from art170_kit2 import SCALE, ROOT, grounded, ramp
import art171_folk as F, art171_beasts as B
from art171_folk import *
BIG = {'meadow_lookout', 'forest_thornkeep', 'autumn_mill', 'coast_fort', 'swamp_coven', 'fungal_farm', 'steppe_warcamp', 'desert_market', 'barrens_dig', 'volcanic_forge', 'crystal_mine', 'tundra_camp'}
CHIEFS = {
    'meadow_lookout': P_(HOB, k=1.2, weapon='cleaver', hat='pelt', hc='fur_fox', tunic='leaf_dark', chest='leather', sleeve='leaf_dark', pants='bark_dark', boot='leather', cape='leaf', belt='straw', beard='hair_black', pauldron='bark'),
    'meadow_hedgerow': P_(GOB, k=1.1, weapon='dagger', hat='straw', hrim='leaf:2', tunic='cloth_green', sleeve='cloth_yellow', pants='bark_dark', cape='leaf_dark', belt='leather', ear=1.1),
    'meadow_orchard': P_(GOB, k=1.14, weapon='axe', hat='bandana', hc='cloth_red', tunic='cloth_yellow', sleeve='cloth_yellow', pants='cloth_brown', beard='hair_gray', belt='cloth_red', nose=1.3),
    # Thornwood: satyrs
    'forest_thornkeep': P_('skin_4', kind='satyr', fur=['bark_dark:0', 'bark_dark:1', 'bark_dark:2', 'bark:2', 'bark:3'], faceC='skin_4', horn='bark_pale', k=1.2, weapon='axe', wm='iron', tunic='bark_dark', chest='bark', sleeve='grass_forest', cape='grass_forest', pauldron='leaf_dark', beard='leaf_dark', ruff='leaf_dark', eye='magic_red', hoof='coal'),
    'forest_webwood': P_('skin_3', kind='satyr', fur=['slate:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4'], faceC='slate', horn='obsidian', k=1.1, weapon='staff', head_w='orb', orb='cloth_white', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='cloth_white:3', ruff='cloth_white', eye='magic_red', beard='cloth_white', hoof='coal'),
    'forest_logging': P_('skin_3', kind='satyr', fur='hair_ginger', faceC='skin_3', horn='wood_light', k=1.16, weapon='axe', tunic='cloth_red', chest='leather', sleeve='cloth_red', beard='hair_ginger', belt='leather', sash='leather', hoof='coal'),
    # Emberleaf Vale: straw men, and a crow
    'autumn_mill': P_(SACK, kind='straw', face='sack', k=1.2, weapon='scythe', big=1, hat='straw', hrim='cloth_white:3', tunic='cloth_white', sleeve='cloth_white', pants='cloth_brown', boot='straw', cape='wheat', patch='cloth_red'),
    'autumn_crowfields': P_('coal', kind='crow', fur='coal', k=1.12, weapon='staff', head_w='cage', orb='magic_gold', beak='brass', hat='pointy', hc='cloth_brown', tunic='cloth_black', skirt='cloth_black', sleeve='coal', pants='coal', boot='brass', cape='slate', ruff='straw', eye='magic_gold'),
    'autumn_hamlet': P_(SACK, kind='straw', face='pumpkin', k=1.16, weapon='scythe', hat='pointy', hc='cloth_black', hrim='leaf_autumn:3', tunic='leaf_red', sleeve='cloth_black', skirt='cloth_black', pants='cloth_black', boot='straw', cape='cloth_black', patch='leaf_gold'),
    # Saltwind Coast: finfolk under a shark
    'coast_fort': P_(['stone:0', 'stone:1', 'stone:3', 'stone:4', 'stone:5'], kind='fin', shark=1, finc='stone', belly='cloth_white', k=1.22, weapon='sword', curve_w=3.6, wm='gold', wl='gold:5', hat='tricorn', hc='cloth_navy', tunic='cloth_navy', chest='cloth_white', pants='cloth_white', sleeve='cloth_navy', cape='cloth_red', pauldron='gold', belt='gold', boot='cloth_black', eye='magic_red'),
    'coast_beacon': P_(TEAL, kind='fin', finc='petal_yellow', belly='sand', k=1.12, weapon='spear', barb=1, hat='hood', hc='cloth_yellow', tunic='cloth_yellow', sleeve='cloth_yellow', pants='cloth_navy', cape='cloth_yellow', boot=TEAL),
    'coast_reach': P_(['cloth_purple:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3', 'petal_violet:4'], kind='fin', finc='magic_pink', belly='sand', k=1.14, weapon='sword', curve_w=3, hat='tricorn', hc='cloth_red', tunic='cloth_white', sleeve='cloth_white', chest='cloth_red', pants='cloth_brown', beard='petal_violet', belt='cloth_red', boot='cloth_black'),
    # Mirefen: the toads and the lizards
    'swamp_coven': P_(MOLD, kind='toad', k=1.18, weapon='staff', head_w='skull', orb='magic_green', hat='pointy', hc='cloth_purple', hrim='magic_green:3', tunic='cloth_purple', sleeve='cloth_purple', hair='cloth_white', belly='sand', eye='magic_green', cape='cloth_black', ruff='fur_cream', boot=MOLD),
    'swamp_pumps': P_(['clay:0', 'clay:1', 'clay:2', 'clay:3', 'clay:5'], kind='toad', k=1.12, weapon='hammer', hat='lamp', hc='brass', tunic='leather', sleeve='cloth_green', pants='mud', belly='sand', eye='magic_gold', boot='leather'),
    'swamp_stilts': P_(LIZ, kind='lizard', belly='wheat', k=1.14, weapon='spear', crest='cloth_red', skirt='leather', boot=LIZ, ruff='fur_fox', cape='reed', chest='reed'),
    # Sporehollow: the mushroom folk
    'fungal_farm': P_(MYC, kind='myc', caps='wide', k=1.24, weapon='scythe', big=1, hc='crystal_violet', tunic='cloth_purple', chest='bark', skirt='bark_dark', sleeve=MYC, pants=MYC, boot='bark_dark', eye='magic_pink', veil='magic_pink', spots='petal_violet'),
    'fungal_glow': P_(MYC, kind='myc', k=1.14, weapon='hammer', hc='gold', tunic='leather', skirt='leather', sleeve=MYC, pants=MYC, boot='leather', eye='magic_gold', spots='magic_gold'),
    'fungal_hollow': P_(MYCG, kind='myc', k=1.18, weapon='club', hc='petal_red', tunic='bark', chest='bark', pauldron='petal_red', skirt='bark', sleeve=MYCG, pants=MYCG, boot='bark_dark', eye='magic_green', off='shield', shc='petal_red'),
    # the Windsteppe: centaurs
    'steppe_warcamp': P_('skin_4', kind='centaur', coat='fur_cream', mane='cloth_white', k=1.1, weapon='spear', wm='steel', hat='helm', hc='gold', plume='cloth_red', tunic='cloth_red', chest='gold', sleeve='cloth_red', pauldron='gold', beard='hair_black', ruff='fur_cream', belt='gold', rug='cloth_red', skirt='cloth_red'),
    'steppe_sentinels': P_('skin_2', kind='centaur', coat='slate', mane='cloth_white', k=1.02, weapon='staff', head_w='crystal', orb='magic_gold', tunic='cloth_blue', sleeve='cloth_blue', skirt='cloth_blue', trim='magic_gold:3', eye='magic_gold', beard='cloth_white', rug='cloth_blue', hat='feathers', hc='slate'),
    'steppe_stones': P_('skin_5', kind='centaur', coat='bark_dark', mane='hair_ginger', k=1.06, weapon='axe', tunic='leather', chest='iron', sleeve='skin_5', skirt='fur_fox', pauldron='fur_fox', ruff='fur_fox', beard='hair_ginger', paint='cloth_white', sock='fur_cream', spotsc='fur_cream', rug='cloth_orange'),
    # the Sunscorch: jackal folk, and a dead one
    'desert_market': P_(JACK, kind='jackal', k=1.2, weapon='sword', curve_w=5.4, wm='gold', wl='gold:5', tunic='cloth_teal', chest='gold', sleeve='cloth_white', skirt='cloth_purple', sash='gold', cape='cloth_purple', nemes='cloth_purple', muz='sand', eye='magic_gold', kohl='coal', ring=1, col2='cloth_purple', belt='gold'),
    'desert_dig': P_(['bark_dark:0', 'bark:1', 'bark:2', 'bark:3', 'bark:4'], kind='jackal', k=1.14, weapon='pick', tunic='cloth_orange', sleeve='cloth_white', skirt='cloth_brown', sash='cloth_orange', mask='cloth_orange', muz='sand', eye='petal_yellow', belt='leather', col1='brass', col2='cloth_orange'),
    'desert_boneyard': P_(BONE, kind='jackal', bony=1, k=1.18, weapon='scythe', skirt='cloth_black', sleeve=BONE, pants=BONE, boot=BONE, nemes='cloth_black', inner='marble', muz=BONE, eye='magic_red', cape='cloth_red', belt='gold'),
    # the Barrens: bones
    'barrens_dig': P_(BONE, kind='bones', k=1.24, weapon='shovel', hat='lamp', hc='iron', chest='leather', skirt='cloth_brown', pants=BONE, sleeve=BONE, boot=BONE, eye='magic_gold', pauldron='iron', cape='cloth_brown', belt='brass', glim='magic_gold'),
    'barrens_ossuary': P_(BONE, kind='bones', k=1.18, weapon='bone', hat='crown', hc='marble', gem='cloth_red', skirt='cloth_red', pants=BONE, sleeve=BONE, boot=BONE, cape='cloth_red', eye='magic_red', ruff='fur_cream'),
    'barrens_well': P_(BONE, kind='bones', k=1.14, weapon='shovel', hat='hood', hc='cloth_blue', robe=1, tunic='cloth_blue', sleeve='cloth_blue', hair='cloth_white', eye='magic_teal', trim='brass:3', boot=BONE, glim='magic_teal'),
    # Emberfall: bulls and imps
    'volcanic_forge': P_('rust', kind='bull', k=1.24, weapon='hammer', wm='fire', muz='basalt', horn='obsidian', apron='leather', sleeve='rust', pants='rust', hair='fire', beard='fire', pauldron='iron', eye='fire', crack=1, hoof='iron', belt='brass'),
    'volcanic_cult': P_(ASHI, kind='imp', k=1.18, weapon='staff', head_w='fire', ws='iron', orb='fire', hat='flames', wing='coal', robe=1, tunic='cloth_black', sleeve='cloth_black', trim='fire:3', eye='fire', chest='gold', horn='gold', beard='coal', boot=ASHI, ruff='coal'),
    'volcanic_roost': P_(IMP, kind='imp', k=1.12, weapon='spear', wm='fire', wing='cloth_orange', wingk=1.24, tunic='leather', sleeve=IMP, pants=IMP, boot=IMP, eye='petal_yellow', horn='marble', skirt='cloth_orange', pauldron='brass'),
    # the Glimmer Highlands: dwarves, and one the crystals have
    'crystal_mine': P_('skin_2', kind='dwarf', k=1.24, weapon='pick', hat='lamp', hc='steel', tunic='cloth_navy', chest='steel', sleeve='cloth_navy', pants='cloth_navy', boot='iron', pauldron='crystal_blue', beard='hair_gray', braid=1, noseC='skin_1', eye='magic_teal', belt='leather', cape='cloth_blue'),
    'crystal_claims': P_('skin_3', kind='dwarf', k=1.14, weapon='sword', wm='crystal_blue', wl='crystal_blue:4', curve_w=0, hat='tricorn', hc='cloth_purple', tunic='cloth_purple', chest='silver', sleeve='cloth_purple', pants='cloth_navy', beard='hair_black', noseC='skin_2', eye='magic_teal', belt='silver', boot='iron'),
    'crystal_warrens': P_(['crystal_violet:0', 'petal_violet:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3'], kind='shard', k=1.18, weapon='claws', shards='crystal_pink', shards2='crystal_blue', skirt='cloth_purple', sleeve=['crystal_violet:0', 'petal_violet:0', 'petal_violet:1', 'petal_violet:2', 'petal_violet:3'], eye='magic_pink', beard='cloth_white'),
    # Frostreach: trolls and walrus folk
    'tundra_camp': P_(BLUE, kind='troll', sleeve=BLUE, pants=BLUE, boot=BLUE, k=1.28, weapon='axe', wm='ice', hat='helm', hc='steel', horns=1, hair='cloth_white', beard='cloth_white', belly=['water:3', 'water:5', 'water:6', 'water:7', 'ice:3'], chest='steel', skirt='cloth_red', pauldron='steel', noseC='water', ice=1, cape='cloth_red'),
    'tundra_barrows': P_(WAL, kind='walrus', k=1.16, weapon='staff', head_w='skull', orb='magic_blue', tunic='cloth_navy', sleeve='cloth_navy', pants='cloth_navy', boot=WAL, hc='cloth_navy', mitt='leather', eye='magic_blue', trimf='cloth_white'),
    'tundra_seals': P_(['bark_dark:0', 'bark_dark:2', 'stone_warm:1', 'stone_warm:2', 'stone_warm:3'], kind='walrus', k=1.2, weapon='spear', barb=1, tunic='fur_fox', sleeve='fur_fox', pants='water', boot='bark_dark', hoodf=0, hat='pelt', hc='slate', mitt='leather', eye='petal_yellow', trimf='fur_cream')}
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
