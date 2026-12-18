# 0.92.0: world1's before | after sheets, from two copies of the game (an untouched base and this one): every prop world1 drew at 4x
# (on the ground it stands on), its grounds tiled 2 x 2 at 2x, and Emberleaf Vale's marks at 8x.
#   python3 art92_world1_compare.py BASE_COPY NEW_COPY OUT_DIR
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/ag/art')
from compare_pilot import pairs_sheet

GROUPS = [
    ('trees', 'Region 1 trees, 4x', ['tree_darkoak0', 'tree_darkoak1', 'tree_pine0', 'tree_pine1', 'tree_autumn0', 'tree_maple0', 'tree_maple1', 'tree_gold0'], 3, (64, 106, 69)),
    ('plants', 'Region 1 undergrowth, crops and dye plants, 4x', ['bush_dark', 'fern', 'mushrooms', 'stump', 'rock_moss', 'fallen_log', 'pumpkin', 'hay_bale',
                                                                'pig_marigold', 'pig_woad', 'pig_soot'], 4, (64, 106, 69)),
    ('stones', 'Region 1 old stones, 4x', ['standing_stone', 'menhir0', 'menhir1', 'cairn'], 4, (140, 128, 68)),
    ('camp', 'Region 1 camps and farms, 4x', ['tent_meadow', 'tent_forest', 'tent_autumn', 'banner_meadow', 'banner_forest', 'banner_autumn', 'scarecrow_post',
                                             'dummy', 'lantern_post', 'campfire', 'torch', 'brazier', 'spikes', 'cage', 'skull_pole'], 4, (94, 68, 52)),
    ('dress', 'Region 1 dressing, 4x', ['d_bench', 'd_cart', 'd_millstone', 'd_sacks', 'd_signpost', 'd_column', 'd_column_fallen'], 4, (140, 128, 68)),
    ('dungeon', 'Region 1 dungeon pieces, 4x', ['pillar_autumn', 'dgate', 'mouth_meadow', 'mouth_forest', 'mouth_autumn'], 3, (140, 128, 68)),
    ('landmarks', 'Region 1 landmarks, 2x', ['lm_elder_oak', 'lm_windmill', 'lm_hollow_tree', 'lm_moss_arch', 'lm_chapel', 'lm_dolmen'], 3, (94, 143, 69)),
]
NEW_ONLY = [('bush_ember', 'bush_dry'), ('grass_russet', 'drygrass')]      # new cells: shown beside what they replace in Emberleaf Vale
GROUNDS = ['autumn', 'soil', 'wall_earth', 'wall_root']

def main(base, new, out):
    os.makedirs(out, exist_ok=True)
    pb = json.load(open(os.path.join(base, 'data/props.json'))); pn = json.load(open(os.path.join(new, 'data/props.json')))
    sb = Image.open(os.path.join(base, 'assets/world/props.png')).convert('RGBA'); sn = Image.open(os.path.join(new, 'assets/world/props.png')).convert('RGBA')
    def cell(sheet, m): return sheet.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    for key, title, names, cols, bg in GROUPS:
        sc = 2 if key == 'landmarks' else 4
        items = [(k, cell(sb, pb[k]), cell(sn, pn[k])) for k in names]
        print(pairs_sheet(items, sc, cols, title + ': before (0.92 base) | after (world1)', os.path.join(out, 'w1_cmp_%s.png' % key), bg=bg))
    items = [('%s (new) for %s' % (n, o), cell(sb, pb[o]), cell(sn, pn[n])) for n, o in NEW_ONLY]
    print(pairs_sheet(items, 4, 2, "Emberleaf Vale's own undergrowth, 4x: the old dry ones it replaces | the new cells", os.path.join(out, 'w1_cmp_new.png'), bg=(140, 128, 68)))
    gb = json.load(open(os.path.join(base, 'data/ground.json'))); gn = json.load(open(os.path.join(new, 'data/ground.json')))
    ib = Image.open(os.path.join(base, 'assets/world/ground.png')).convert('RGBA'); inn = Image.open(os.path.join(new, 'assets/world/ground.png')).convert('RGBA')
    def tile(img, order, k):
        i = order.index(k); t = img.crop((i * 128, 0, i * 128 + 128, 128)); r = Image.new('RGBA', (256, 256))
        for y in (0, 128):
            for x in (0, 128): r.paste(t, (x, y))
        return r
    items = [(k, tile(ib, gb['order'], k), tile(inn, gn['order'], k)) for k in GROUNDS]
    print(pairs_sheet(items, 2, 2, 'Region 1 grounds, each tile 2 x 2, 2x: before | after', os.path.join(out, 'w1_cmp_grounds.png')))
    db_ = json.load(open(os.path.join(base, 'data/decals.json'))); dn = json.load(open(os.path.join(new, 'data/decals.json')))
    ab = Image.open(os.path.join(base, 'assets/world/decals.png')).convert('RGBA'); an = Image.open(os.path.join(new, 'assets/world/decals.png')).convert('RGBA')
    def strip(img, rects):
        im = Image.new('RGBA', (sum(r[2] + 3 for r in rects), max(r[3] for r in rects)))
        x = 0
        for r in rects: im.alpha_composite(img.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])), (x, im.height - r[3])); x += r[2] + 3
        return im
    seen = []; uniq = [r for r in dn['autumn'] if not (r in seen or seen.append(r))]
    print(pairs_sheet([('autumn marks', strip(ab, db_['autumn']), strip(an, uniq))], 6, 1, "Emberleaf Vale's ground marks, 6x: before | after", os.path.join(out, 'w1_cmp_decals.png'), bg=(140, 128, 68)))

if __name__ == '__main__':
    main(*sys.argv[1:4])
