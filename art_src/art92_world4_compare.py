# 0.92.0: before | after sheets of everything the High Reaches task redrew, from two copies of the game (an untouched base and this one),
# each thing on the ground it stands on.   python3 art92_world4_compare.py BASE_COPY NEW_COPY OUT_DIR
# Writes OUT_DIR/w4_cmp_*.png: nodes (4x), rocks and crystals (4x), plants and camp (4x), trees (3x), landmarks (2x), mouths (3x), grounds
# (each tile 2 x 2, 2x) and the ground marks (6x).
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/ag/art/kit')
from artkit import Palette
PAL = Palette()

def font(sz=12):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def pairs_sheet(items, scale, cols, title, out):
    """items: [(label, before_img, after_img, bg)]. Each cell: before | after, scaled, on its own ground colour, label under it."""
    cw = max(b.width + a.width for _, b, a, _ in items) * scale + 18; ch = max(max(b.height, a.height) for _, b, a, _ in items) * scale + 30
    rows = (len(items) + cols - 1) // cols
    im = Image.new('RGB', (cols * cw, rows * ch + 28), (28, 26, 34)); d = ImageDraw.Draw(im); f = font(12)
    d.text((8, 6), title, fill=(240, 236, 220), font=font(14))
    for i, (lab, b, a, bg) in enumerate(items):
        x0 = (i % cols) * cw + 4; y0 = (i // cols) * ch + 28
        d.rectangle([x0, y0, x0 + cw - 8, y0 + ch - 22], fill=bg)
        B = b.resize((b.width * scale, b.height * scale), Image.NEAREST); A = a.resize((a.width * scale, a.height * scale), Image.NEAREST)
        yb = y0 + 3 + (ch - 26 - B.height); ya = y0 + 3 + (ch - 26 - A.height)
        im.paste(B, (x0 + 3, yb), B); im.paste(A, (x0 + 9 + B.width, ya), A)
        d.line([x0 + 6 + B.width, y0 + 2, x0 + 6 + B.width, y0 + ch - 24], fill=(28, 26, 34), width=2)
        d.text((x0 + 2, y0 + ch - 20), lab + '  (before | after)', fill=(230, 226, 214), font=f)
    im.save(out); print(out); return out

ASH, CRY, SNOW, ICE, STONE = PAL.col('ash', 3), PAL.col('ground_crystal', 3), PAL.col('snow', 6), PAL.col('ice', 2), PAL.col('stone', 2)
GROUPS = [
    ('nodes', 4, 5, 'Ore nodes and rare veins, 4x', [('ore_coal', STONE), ('ore_mithril', STONE), ('ore_adamant', CRY), ('ore_salt', SNOW), ('vein_gilt', STONE), ('vein_prism', STONE), ('vein_moon', STONE), ('vein_star', ASH), ('rock_cave', STONE)]),
    ('rocks', 4, 5, 'Rocks, crystals and vents, 4x', [('rock_obsidian', ASH), ('rock_ash', ASH), ('vent', ASH), ('rock_glim', CRY), ('crystal_c', CRY), ('crystal_p', CRY), ('rock_snow', SNOW), ('icespike', SNOW)]),
    ('plants', 4, 5, 'Plants, crops and the mine cart, 4x', [('frostgrass', SNOW), ('bush_frost', SNOW), ('crop_yam', ASH), ('crop_starfruit', CRY), ('minecart', CRY)]),
    ('camp', 3, 6, 'Tents and banners, 3x', [('tent_volcanic', ASH), ('tent_crystal', CRY), ('tent_tundra', SNOW), ('banner_volcanic', ASH), ('banner_crystal', CRY), ('banner_tundra', SNOW)]),
    ('trees', 3, 4, 'Trees, 3x', [('tree_charred0', ASH), ('tree_crystaltree0', CRY), ('tree_snowpine0', SNOW), ('tree_snowpine1', SNOW)]),
    ('landmarks', 2, 3, 'Landmarks, 2x', [('lm_altar', ASH), ('lm_obsidian_spire', ASH), ('lm_great_crystal', CRY), ('lm_mine', CRY), ('lm_frozen_ship', ICE), ('lm_ice_arch', SNOW)]),
    ('mouths', 3, 4, 'Dungeon mouths and the cave mouth, 3x', [('mouth_volcanic', ASH), ('mouth_crystal', CRY), ('mouth_tundra', SNOW), ('cave_mouth', STONE)]),
]
GROUNDS = ['tundra', 'volcanic', 'crystal', 'lava', 'ice', 'cave_floor', 'cave_wall', 'wall_basalt', 'wall_shard', 'wall_ice']

def crop(proj, k):
    props = json.load(open(os.path.join(proj, 'data/props.json'))); m = props[k]
    at = Image.open(os.path.join(proj, 'assets/world/props.png')).convert('RGBA')
    return at.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))

def ground(proj, k):
    order = json.load(open(os.path.join(proj, 'data/ground.json')))['order']; g = Image.open(os.path.join(proj, 'assets/world/ground.png')).convert('RGBA')
    t = g.crop((order.index(k) * 128, 0, order.index(k) * 128 + 128, 128)); big = Image.new('RGBA', (256, 256))
    for y in (0, 128):
        for x in (0, 128): big.paste(t, (x, y))
    return big

def marks(proj, zone):
    dj = json.load(open(os.path.join(proj, 'data/decals.json'))); at = Image.open(os.path.join(proj, 'assets/world/decals.png')).convert('RGBA')
    seen = []; out = Image.new('RGBA', (16 * 8, 16))
    for r in dj.get(zone, []):
        if r[:4] in seen: continue
        seen.append(r[:4]); im = at.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])); i = len(seen) - 1
        if i < 8: out.alpha_composite(im, (i * 16 + (16 - r[2]) // 2, 16 - r[3]))
    return out

def main(base, new, outd):
    os.makedirs(outd, exist_ok=True)
    for (name, scale, cols, title, ids) in GROUPS:
        pairs_sheet([(k, crop(base, k), crop(new, k), bg) for (k, bg) in ids], scale, cols, 'High Reaches: ' + title, os.path.join(outd, 'w4_cmp_%s.png' % name))
    pairs_sheet([(k, ground(base, k), ground(new, k), (40, 40, 40)) for k in GROUNDS], 1, 5, 'High Reaches: grounds, each tile 2 x 2', os.path.join(outd, 'w4_cmp_grounds.png'))
    zb = {'volcanic': ASH, 'crystal': CRY, 'tundra': SNOW}
    pairs_sheet([(z, marks(base, z), marks(new, z), zb[z]) for z in zb], 6, 1, 'High Reaches: the marks laid on each zone\'s ground, 6x', os.path.join(outd, 'w4_cmp_marks.png'))

if __name__ == '__main__':
    main(*sys.argv[1:4])
