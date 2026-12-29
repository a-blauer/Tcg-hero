# 1.1.1: writes the hero's layers for the two armor sets of each zone, each drawn as itself (art111_zone_sets.py): hero_body<f>_<n>.png,
# hero_boots<f>_<n>.png and hero_helm_<n>.png for n = 100 .. 123, and a preview of all of them from the front, the side and behind.
#   python3 art111_zone_armor.py [first last]
import os, sys
from PIL import Image
import art92_people as A
from art92_people import *
from art111_zone_sets import SETS

if __name__ == '__main__':
    lo = int(sys.argv[1]) if len(sys.argv) > 2 else 0; hi = int(sys.argv[2]) if len(sys.argv) > 2 else len(SETS) - 1
    K = A.KEYED; parts = ('body', 'head')
    def S(o, p): return frame_sheet([[figure(o, v, f, parts=p).render(keyed=K) for f in range(17)] for v in VIEWS])
    bases = {bf: S(dict(A.HERO, build=b), parts) for bf, b in (('', 'a'), ('f', 'f'))}
    cells = []
    for n in range(lo, hi + 1):
        t = 100 + n
        for bf, b in (('', 'a'), ('f', 'f')):
            H0 = dict(A.HERO, build=b)
            A.save(S(dict(H0, outfit='a%d' % t), parts), 'hero_body%s_%d' % (bf, t))
            lay, _ = diff_layer(bases[bf], S(dict(H0, boots=t), parts)); A.save(lay, 'hero_boots%s_%d' % (bf, t))
        lay, _ = diff_layer(S(A.faced(), parts), S(A.faced(helm=t), parts + ('helm',))); A.save(lay, 'hero_helm_%d' % t)
        body = Image.open(os.path.join(A.OUT, 'hero_body_%d.png' % t)); W = body.width // 17; H = body.height // 3
        cell = Image.new('RGBA', (W * 3, H))
        for r in range(3):
            fr = body.crop((0, r * H, W, r * H + H)).copy()
            for l in ('hero_boots_%d', 'hero_helm_%d'): fr.alpha_composite(Image.open(os.path.join(A.OUT, (l % t) + '.png')).crop((0, r * H, W, r * H + H)))
            cell.alpha_composite(fr, (r * W, 0))
        cells.append(cell); print('set', n, 'written')
    W, H = cells[0].size; sheet = Image.new('RGBA', (W * 4 * 4, ((len(cells) + 3) // 4) * H * 4), (70, 110, 70, 255))
    for i, c in enumerate(cells): sheet.alpha_composite(c.resize((W * 4, H * 4), Image.NEAREST), ((i % 4) * W * 4, (i // 4) * H * 4))
    os.makedirs('/tmp/peek_leftover/sheets', exist_ok=True); sheet.save('/tmp/peek_leftover/sheets/zone_armor.png')
