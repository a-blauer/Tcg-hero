# 1.1.0: the two sets of armor each zone's enemies carry (src/db.gd ZONE_SETS; a heavy one and a light one), as the hero wears them. Each
# is one of the six crafted grades' shapes in the zone's own materials: the grade's metal, trim and accent ramps are exchanged, tone for
# tone, for the set's (the list is the same as src/looks.gd ZONE_MATS). Written beside the grades' own sheets, numbered 100 and up:
# hero_body<f>_<n>.png, hero_boots<f>_<n>.png, hero_helm_<n>.png, with n = 100 + zone * 2 + (1 for the light set).
#   python3 art110_zone_armor.py        (after art92_people.py has written the grades)
import os, json
import numpy as np
from PIL import Image
from art92_leftover_common import P, PREVIEW

ZONES = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']
MATS = [["leaf", "brass", "petal_yellow"], ["cloth_green", "straw", "petal_white"], ["bark", "leaf_dark", "magic_green"], ["leaf_dark", "bark_pale", "leaf"],
        ["copper", "leaf_autumn", "leaf_gold"], ["cloth_orange", "straw", "leaf_red"], ["water_teal", "silver", "foam"], ["cloth_teal", "salt", "crystal_pink"],
        ["rust", "reed", "magic_green"], ["grass_swamp", "mud", "water_swamp"], ["moss_fungal", "petal_violet", "magic_pink"], ["cloth_purple", "moss_fungal", "magic_teal"],
        ["wheat", "brass", "cloth_red"], ["fur_cream", "leather", "cloth_blue"], ["gold", "sandstone", "magic_gold"], ["sand", "cloth_white", "cloth_teal"],
        ["salt", "barrens", "ember"], ["barrens", "cloth_brown", "salt"], ["obsidian", "ember", "fire"], ["basalt", "cloth_red", "lava"],
        ["crystal_blue", "silver", "light_magic"], ["crystal_violet", "cloth_white", "crystal_pink"], ["ice", "steel", "snow"], ["fur_cream", "ice", "cloth_blue"]]
SHAPE = [2, 1, 2, 1, 3, 1, 3, 4, 2, 1, 5, 4, 3, 1, 6, 4, 5, 1, 5, 4, 6, 4, 6, 4]      # the grade each set is cut like
# what a grade's sheet is painted in: [its metal, its trim, its accent] (art92_people_draw.ARMOR and the helms in art92_people_heads)
BASE = {1: [['wood_dark'], ['wood'], ['brass']], 2: [['iron'], [], []], 3: [['steel'], ['brass', 'gold'], ['berry']], 4: [['mithril'], [], ['crystal_blue']],
        5: [['leaf_dark'], [], ['magic_green']], 6: [['adamant'], ['gold'], ['magic_gold']]}
PAL = json.load(open(P('data/palette.json'))); PAL = PAL.get('ramps', PAL)
OUT = P('assets/actors')


def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def table(shape, mats):
    """Colour for colour: each tone of the grade's ramps to the tone as far along the set's ramp."""
    out = {}
    for part in range(3):
        to = [rgb(c) for c in PAL[mats[part]]]
        for src in BASE[shape][part]:
            fr = [rgb(c) for c in PAL[src]]
            for i, c in enumerate(fr):
                j = int(round(i * (len(to) - 1) / max(1, len(fr) - 1))); out.setdefault(c, to[j])
    return out


def recolour(im, tb):
    a = np.array(im.convert('RGBA')); out = a.copy()
    for fr, to in tb.items():
        m = (a[..., 0] == fr[0]) & (a[..., 1] == fr[1]) & (a[..., 2] == fr[2]) & (a[..., 3] > 0)
        out[m, 0] = to[0]; out[m, 1] = to[1]; out[m, 2] = to[2]
    return Image.fromarray(out, 'RGBA')


if __name__ == '__main__':
    made = 0; strip = []
    for n, mats in enumerate(MATS):
        s = SHAPE[n]; tb = table(s, mats)
        for name in ('hero_body_%d', 'hero_bodyf_%d', 'hero_boots_%d', 'hero_bootsf_%d', 'hero_helm_%d'):
            src = os.path.join(OUT, (name % s) + '.png')
            im = recolour(Image.open(src), tb); im.save(os.path.join(OUT, (name % (100 + n)) + '.png')); made += 1
        body = Image.open(os.path.join(OUT, 'hero_body_%d.png' % (100 + n))); W = body.width // 17; H = body.height // 3
        cell = Image.new('RGBA', (W * 3, H))
        for r in range(3):
            fr = body.crop((0, r * H, W, r * H + H)).copy()
            for lay in ('hero_boots_%d', 'hero_helm_%d'): fr.alpha_composite(Image.open(os.path.join(OUT, (lay % (100 + n)) + '.png')).crop((0, r * H, W, r * H + H)))
            cell.alpha_composite(fr, (r * W, 0))
        strip.append(cell)
    W, H = strip[0].size; sheet = Image.new('RGBA', (W * 4 * 3, H * 6 * 3), (70, 110, 70, 255))
    for i, c in enumerate(strip): sheet.alpha_composite(c.resize((W * 3, H * 3), Image.NEAREST), ((i % 4) * W * 3, (i // 4) * H * 3))
    os.makedirs(PREVIEW, exist_ok=True); sheet.save(os.path.join(PREVIEW, 'zone_armor.png')); print('wrote', made, 'sheets; preview in', PREVIEW)
