# 0.92.1: the card table's felled frame (frame 5) for creatures that stand upright and could not lie down in their rigs (golems, the armour,
# the imp, the penguin, the mushroom folk, the upright bosses): they now topple over backward. The standing idle frame (frame 0) is turned a
# quarter turn (whole pixels, nothing resampled), one palette step darker, laid with its outline on the cell's row 62, under the rising
# motes of essence the frame already had. Run after the card helpers' generators (art92_cards1..4), which write frame 5 first:
#     cd art_src && python3 art92_fix921_felled.py
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SPECIES = ['ice_golem', 'lava_golem', 'crystal_golem', 'rust_knight', 'cinder_imp', 'snowcap_penguin', 'boss_crystal', 'boss_iron_warden',
           'boss_final', 'boss_lich_owl', 'bloom_shambler', 'mycelid', 'elder_morel', 'boss_autumn', 'gourd_golem', 'boss_fungal',
           'glow_capling', 'bark_stumpkin', 'acorn_squirrel']
CW, CH, GROUND = 80, 64, 62
pal = json.load(open(os.path.join(ROOT, 'data/palette.json'))); ramps = pal.get('ramps', pal)
DARK = {}
for nm, r in ramps.items():
    if not isinstance(r, list): continue
    cs = [tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for h in r]
    for i, c in enumerate(cs):
        DARK.setdefault(c, cs[max(0, i - 1)])


def topple(cell0, old5):
    a = np.array(cell0); op = a[..., 3] > 200
    if not op.any(): return None
    ys, xs = np.nonzero(a[..., 3] > 0); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    body = Image.fromarray(a[y0:y1 + 1, x0:x1 + 1]).rotate(90, expand=True)      # a quarter turn back: facing right, it falls to the left
    b = np.array(body)
    for y, x in zip(*np.nonzero(b[..., 3] > 0)):
        b[y, x, :3] = DARK.get(tuple(int(v) for v in b[y, x, :3]), tuple(b[y, x, :3]))
    bh, bw = b.shape[:2]
    if bw > CW - 2 or bh > GROUND: return None
    cx = (x0 + x1) / 2.0; bx = int(round(min(max(cx - bw / 2.0, 1), CW - 1 - bw))); by = GROUND + 1 - bh
    o = np.array(old5); out = np.zeros_like(o)
    c = o[..., 3] > 10; lab, n = ndimage.label(c)                                 # the motes: everything in the old frame but its biggest piece
    if n > 1:
        sz = ndimage.sum(c, lab, range(1, n + 1)); big = int(np.argmax(sz)) + 1
        for i in range(1, n + 1):
            if i == big or sz[i - 1] > 12: continue
            m = lab == i; out[m] = o[m]
    region = out[by:by + bh, bx:bx + bw]; m = b[..., 3] > 0; region[m] = b[m]
    return Image.fromarray(out)


def main():
    done = []
    for sid in SPECIES:
        p = os.path.join(ROOT, 'assets/creatures_field/%s.png' % sid)
        if not os.path.exists(p): continue
        im = Image.open(p).convert('RGBA')
        for r in range(im.height // CH):
            cell0 = im.crop((0, r * CH, CW, (r + 1) * CH)); old5 = im.crop((5 * CW, r * CH, 6 * CW, (r + 1) * CH))
            new = topple(cell0, old5)
            if new is not None: im.paste(Image.new('RGBA', (CW, CH)), (5 * CW, r * CH)); im.paste(new, (5 * CW, r * CH))
        im.save(p); done.append(sid)
    print('felled frames toppled:', len(done), ' '.join(done))


if __name__ == '__main__':
    main()
