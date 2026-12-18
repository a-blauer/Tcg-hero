# 0.92.0: before | after preview sheets of the Tidelands' art (world-2), from two copies of the game. Writes only previews.
#   python3 art92_world2_sheets.py BASE_COPY [OUT_DIR]      (this copy is the "after")
# Each cell: before on the left, after on the right, on the ground the thing stands on; new cells show the cell they stand in for.
import os, sys, json
from art92_world2_common import *
import art92_world2_props as PR, art92_world2_landmarks as LM, art92_world2_ground as GR

GROUPS = [
    ('coast', 4, 'sand', ['tree_palm0', 'tree_palm1', 'driftwood', 'shell', 'seagrass', 'bush_sea', 'rock_beach', 'crop_coconut', 'rowboat', 'd_netrack', 'tent_coast', 'banner_coast', 'mouth_coast']),
    ('swamp', 4, 'grass_swamp', ['tree_willow0', 'tree_willow1', 'tree_snag0', 'reeds_rush', 'lily', 'bush_swamp', 'rock_mud', 'tent_swamp', 'banner_swamp', 'mouth_swamp']),
    ('fungal', 4, 'moss_fungal', ['tree_shroomtree0', 'tree_shroomtree1', 'glowshrooms', 'flower_glow', 'shroom_lamp', 'tent_fungal', 'banner_fungal', 'mouth_fungal']),
    ('landmarks_coast', 3, 'sand', ['lm_lighthouse', 'lm_shipwreck']),
    ('landmarks_swamp', 3, 'grass_swamp', ['lm_stilt_hut', 'lm_sunken_head', 'lm_sunk_chapel']),
    ('landmarks_fungal', 3, 'moss_fungal', ['lm_giant_cap', 'lm_spore_shrine', 'lm_rot_altar']),
]
STANDS_FOR = {'tree_palm1': 'tree_palm0', 'tree_willow1': 'tree_willow0', 'tree_snag0': 'tree_dead0', 'reeds_rush': 'reeds', 'shroom_lamp': 'lantern_post',
              'lm_sunk_chapel': 'lm_chapel', 'lm_rot_altar': 'lm_altar'}


def main(base, out):
    os.makedirs(out, exist_ok=True)
    bp = json.load(open(os.path.join(base, 'data/props.json'))); ba = Image.open(os.path.join(base, 'assets/world/props.png')).convert('RGBA')
    cp = load_props(); ca = Image.open(P('assets/world/props.png')).convert('RGBA')
    crop = lambda a, m: a.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    made = []
    for name, sc, ground, keys in GROUPS:
        items = []
        for k in keys:
            src = STANDS_FOR.get(k, k)
            b = crop(ba, bp[src]) if src in bp else None
            items.append((k if src == k else '%s (was %s)' % (k, src), b, crop(ca, cp[k])))
        path = os.path.join(out, 'cmp_w2_%s_%dx.png' % (name, sc))
        sheet_pair(items, path, scale=sc, cols=3 if sc == 4 else 2, bg=PAL.col(ground, 4), title='%s: before | after, %dx' % (name, sc)); made.append(path)
    # the grounds, each tile repeated 2 x 2 at 2x, before | after
    bj = json.load(open(os.path.join(base, 'data/ground.json'))); bg = Image.open(os.path.join(base, 'assets/world/ground.png')).convert('RGBA')
    cj = load_json('data/ground.json'); cg = Image.open(P('assets/world/ground.png')).convert('RGBA')
    def rep(im):
        r = Image.new('RGBA', (256, 256))
        for a in range(2):
            for b2 in range(2): r.paste(im, (a * 128, b2 * 128))
        return r
    items = []
    for k in GR.GROUNDS:
        b = bg.crop((bj['order'].index(k) * 128, 0, bj['order'].index(k) * 128 + 128, 128)); a = cg.crop((cj['order'].index(k) * 128, 0, cj['order'].index(k) * 128 + 128, 128))
        items.append((k, rep(b), rep(a)))
    ws = Image.open(P('assets/world/water_swamp.png')).convert('RGBA'); wb = bg.crop((0, 0, 128, 128))
    items.append(('water in Mirefen (was the sea)', rep(wb), rep(ws.crop((0, 0, 128, 128)))))
    path = os.path.join(out, 'cmp_w2_grounds_2x.png'); sheet_pair(items, path, scale=2, cols=3, title='Tidelands grounds: before | after, 2x (tile repeated 2 x 2)'); made.append(path)
    # the marks on the ground
    bd = json.load(open(os.path.join(base, 'data/decals.json'))); bdi = Image.open(os.path.join(base, 'assets/world/decals.png')).convert('RGBA')
    cd = load_json('data/decals.json'); cdi = Image.open(P('assets/world/decals.png')).convert('RGBA')
    for zb, g in (('coast', 'sand'), ('swamp', 'grass_swamp'), ('fungal', 'moss_fungal')):
        old = [bdi.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])) for r in bd[zb]]; new = []
        seen = set()
        for r in cd[zb]:
            if tuple(r[:4]) in seen: continue
            seen.add(tuple(r[:4])); new.append(cdi.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])))
        def strip(ims):
            wd = sum(i.width for i in ims) + 3 * (len(ims) + 1); ht = max(i.height for i in ims) + 6; s_ = Image.new('RGBA', (wd, ht)); x = 3
            for i in ims: s_.alpha_composite(i, (x, 3)); x += i.width + 3
            return s_
        path = os.path.join(out, 'cmp_w2_marks_%s_6x.png' % zb)
        sheet([('before', strip(old)), ('after', strip(new))], path, scale=6, cols=1, bg=PAL.col(g, 4), title='%s: the marks laid on its ground, before and after, 6x' % zb); made.append(path)
    return made


if __name__ == '__main__':
    base = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ag/base94/tcg-tamer'
    for p in main(base, sys.argv[2] if len(sys.argv) > 2 else '/tmp/peek_world2/sheets'): print(p)
