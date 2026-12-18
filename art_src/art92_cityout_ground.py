# 0.92.0: Inkhaven's paving, drawn to the art guide: calm, mid-value grounds that read as laid stone without noise. Joints are two pixels
# of one tone (never a ruled hairline), each stone is one whole tone, a few a quiet step lighter or darker, nothing sparkles.
#   tile   - Fountain Square's flagstones (warm grey sandstone in a running bond); also the floor of the bakery and the apothecary and the
#            "Cobblestone" floor piece, which is why it stays a plain, handsome stone floor.
#   cobble - new (appended to data/ground.json "order"): the city's streets and lanes, cool grey setts in rows.
#   bridge - planks laid across, where a road crosses water out in the zones.
# Each column of assets/world/ground.png is found by its name in data/ground.json; "cobble" is appended once (by name, so re-running this
# on a merged tree, or after another helper has appended grounds of their own, finds the same column again).
import os, random
import numpy as np
from art92_common import *

S = 128

def _tone_rows(rows, ramp, base, joint, seed, row_h, widths, light=0.10, dark=0.10, stagger=True):
    """A seamless S x S field of stones laid in rows: each stone one whole tone, two-pixel joints of one tone between them."""
    r = random.Random(seed); idx = np.full((S, S), base, int)
    y = 0; i = 0
    while y < S:
        h = row_h if isinstance(row_h, int) else r.choice(row_h)
        if y + h > S: h = S - y
        x = (r.randint(0, widths[1]) if stagger else 0)
        start = x; pieces = []
        while x < start + S:
            w = r.randint(*widths)
            if x + w > start + S: w = start + S - x
            if w < widths[0] // 2 and pieces: pieces[-1] = (pieces[-1][0], pieces[-1][1] + w); x += w; continue
            pieces.append((x, w)); x += w
        for (px, w) in pieces:
            roll = r.random(); t = base + (1 if roll < light else (-1 if roll < light + dark else 0))
            for xx in range(px, px + w):
                X = xx % S
                idx[y:y + h, X] = t
            for xx in (px, px + 1):                                        # the joint at each stone's left end, two pixels wide
                idx[y:y + h, xx % S] = joint
        idx[y:y + 2, :] = joint                                            # and along the top of each row, two pixels deep
        y += h; i += 1
    return idx

def paint(idx, ramp):
    r = np.array(PAL.ramp(ramp), np.uint8); img = np.zeros((S, S, 4), np.uint8); img[..., :3] = r[idx]; img[..., 3] = 255; return Image.fromarray(img, 'RGBA')

def flagstones():
    """Fountain Square: big warm-grey flags in a running bond, a few a quiet step lighter or darker."""
    idx = _tone_rows(None, 'stone_warm', 3, 2, seed=921, row_h=16, widths=(20, 34), light=0.08, dark=0.0)
    return paint(idx, 'stone_warm')

def setts():
    """The streets: cool grey setts, smaller than the square's flags, in rows of eight, a few lighter, a few darker."""
    idx = _tone_rows(None, 'stone', 3, 2, seed=922, row_h=11, widths=(12, 18), light=0.10, dark=0.0)
    return paint(idx, 'stone')

def planks():
    """A bridge's deck: planks laid across the way, each one whole tone of weathered wood, two-pixel gaps between them, the plank ends
    staggered so it reads as boards and not as stripes."""
    r = random.Random(923); idx = np.full((S, S), 3, int)
    y = 0
    while y < S:
        h = min(r.choice((8, 8, 9, 10)), S - y)
        t = r.choice((3, 3, 3, 4)); idx[y:y + h, :] = t; idx[y:y + 2, :] = 2
        for x in range(r.randint(0, 40), S + 40, r.choice((40, 48, 56))):
            idx[y:y + h, x % S] = 2; idx[y:y + h, (x + 1) % S] = 2
        y += h
    return paint(idx, 'wood')

def install():
    gj = load_json('data/ground.json')
    if 'cobble' not in gj['order']: gj['order'].append('cobble')
    gimg = Image.open(P('assets/world/ground.png')).convert('RGBA')
    need = len(gj['order']) * S
    if gimg.width < need:
        big = Image.new('RGBA', (need, S)); big.paste(gimg, (0, 0)); gimg = big
    tiles = {'tile': flagstones(), 'cobble': setts(), 'bridge': planks()}
    for k, im in tiles.items(): gimg.paste(im, (gj['order'].index(k) * S, 0))
    gimg.save(P('assets/world/ground.png'))
    gj['rim']['tile'] = rgbhex(PAL.col('stone_warm', 1)); gj['rim']['cobble'] = rgbhex(PAL.col('stone', 1)); gj['rim']['bridge'] = rgbhex(PAL.col('wood', 1))
    save_json('data/ground.json', gj)
    rows = []
    from art92_cityout_atlas import SHEETS
    for k, im in tiles.items():
        r = report(im, PAL, 'tile', k); rows.append(r); print(report_line(r)); tile_preview(im, os.path.join(SHEETS, 'tile_%s.png' % k), 3, 2)
    return rows

if __name__ == '__main__':
    install()
