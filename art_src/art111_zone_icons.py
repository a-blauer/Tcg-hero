# 1.1.1: a 24 px picture for every piece of zone gear (assets/ui/zgear.png): a row for each zone; across it the four weapons, then the
# heavy set's helm, body, gloves and boots, then the light set's. Each is taken from the thing itself: a weapon from its own strip, held
# point up; a helm, a body and boots from the hero's own layers for that set; gloves drawn in the set's two materials.
#   python3 art111_zone_icons.py      (after art110_zone_weapons.py and art111_zone_armor.py)
import os, json, math
import numpy as np
from PIL import Image
from art92_leftover_common import P
from art110_zone_weapons import ZONES, draw
from art111_zone_sets import SETS

PAL = json.load(open(P('data/palette.json'))); PAL = PAL.get('ramps', PAL)
INK = (26, 18, 32, 255)
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def tone(ramp, t): r = PAL[ramp]; return rgb(r[min(len(r) - 1, max(0, int(round(t * (len(r) - 1) / 5.0))))])


def fit(im, box=22, up=1):
    """Cut to what is drawn, enlarge by whole steps or reduce to fit the box, and set it in the middle of a 24 px tile with a dark line round it."""
    bb = im.getbbox(); im = im.crop(bb)
    if up > 1: im = im.resize((im.width * up, im.height * up), Image.NEAREST)
    if max(im.size) > box:
        k = box / float(max(im.size)); im = im.resize((max(1, int(round(im.width * k))), max(1, int(round(im.height * k)))), Image.NEAREST)
    out = Image.new('RGBA', (24, 24)); out.alpha_composite(im, ((24 - im.width) // 2, (24 - im.height) // 2))
    a = np.array(out); solid = a[..., 3] > 0; edge = np.zeros_like(solid)
    edge[1:, :] |= solid[:-1, :]; edge[:-1, :] |= solid[1:, :]; edge[:, 1:] |= solid[:, :-1]; edge[:, :-1] |= solid[:, 1:]
    a[edge & ~solid] = INK; return Image.fromarray(a, 'RGBA')


def glove(s):
    """A gauntlet or a wrap, in the set's material with its trim at the cuff."""
    im = Image.new('RGBA', (24, 24)); px = im.load(); mat = s['mat']; trim = s['trim']; acc = s['acc']; heavy = s['greave'] in ('plate', 'spike')
    shape = ["....####....", "...######...", "..########..", "..########.#", "..##########", "..##########", "..#########.", "...#######..", "...######...", "...######...", "..########..", "..########.."]
    for y, row in enumerate(shape):
        for x, ch in enumerate(row):
            if ch != '#': continue
            cuff = y >= 9; t = 4 if x < 5 else (2 if x > 8 else 3)
            c = tone(trim if cuff else mat, t)
            for dy in (0, 1):
                for dx in (0, 1):
                    if 0 <= x * 2 + dx < 24 and 0 <= y * 2 + dy < 24: px[x * 2 + dx, y * 2 + dy] = c
    for (x, y) in ((6, 2), (10, 2), (14, 2)) if heavy else ((8, 12), (12, 12)): px[x, y] = tone(acc, 5); px[x + 1, y] = tone(acc, 4)
    if heavy:
        for x in range(4, 20, 4): px[x, 7] = tone(mat, 1); px[x, 8] = tone(mat, 1)       # the knuckle plates
    return fit(im, 20)


if __name__ == '__main__':
    A = P('assets/actors'); sheet = Image.new('RGBA', (24 * 12, 24 * 12))
    for zi, z in enumerate(ZONES):
        for k in range(4):
            sheet.alpha_composite(fit(draw(z, k, -math.pi / 4)), (k * 24, zi * 24))
        for si in range(2):
            n = zi * 2 + si; t = 100 + n
            base = Image.open(os.path.join(A, 'hero_body_0.png')).convert('RGBA'); body = Image.open(os.path.join(A, 'hero_body_%d.png' % t)).convert('RGBA'); W = body.width // 17; H = body.height // 3
            fr = lambda im: im.crop((0, H, W, 2 * H))                    # the first frame, from the front
            d = np.array(fr(body)); b0 = np.array(fr(base)); d[(d == b0).all(-1)] = 0
            ys = np.nonzero(d[..., 3].any(1))[0]; mid = int(ys.min() + (ys.max() - ys.min()) * 0.72)       # the armor without the legs under it
            torso = Image.fromarray(d, 'RGBA').crop((0, 0, W, mid + 3))
            helm = fr(Image.open(os.path.join(A, 'hero_helm_%d.png' % t)).convert('RGBA')); boots = fr(Image.open(os.path.join(A, 'hero_boots_%d.png' % t)).convert('RGBA'))
            col = 4 + si * 4
            sheet.alpha_composite(fit(helm, 22), (col * 24, zi * 24)); sheet.alpha_composite(fit(torso, 22, 2), ((col + 1) * 24, zi * 24))
            sheet.alpha_composite(glove(SETS[n]), ((col + 2) * 24, zi * 24)); sheet.alpha_composite(fit(boots, 22, 2), ((col + 3) * 24, zi * 24))
    os.makedirs(P('assets/ui'), exist_ok=True); sheet.save(P('assets/ui/zgear.png'))
    big = Image.new('RGBA', sheet.size, (238, 224, 190, 255)); big.alpha_composite(sheet); big.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save('/tmp/peek_leftover/sheets/zgear.png'); print('wrote assets/ui/zgear.png')
