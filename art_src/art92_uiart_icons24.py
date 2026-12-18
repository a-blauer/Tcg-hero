# 0.92.0 (uiart): the 24 px icon set, for the places that show a thing larger than 16 px (the Bag's and the stock's slots, the gear
# and weapon lists, an ability's own page). Each is drawn from the same tone map as its 16 px icon, made half again as large in a
# pixel-art way: Scale3x (which turns every stair of a curve into a smooth diagonal) to three times the size, then each 2 x 2 block
# takes the tone most of its pixels have. No new colour comes in (every pixel is still a step of the icon's own ramps), and the outline
# is added after, at 24 px, so it stays one pixel. OVERRIDE holds the ones redrawn by hand at 24 px.
import os, sys, json
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from art92_uiart_common import *

OVERRIDE = {}


def _scale3(g):
    h = len(g); w = len(g[0])
    def P(x, y): return g[y][x] if 0 <= x < w and 0 <= y < h else '.'
    o = [['.'] * (w * 3) for _ in range(h * 3)]
    for y in range(h):
        for x in range(w):
            a, b, c, d, e, f, gg, hh, i = P(x - 1, y - 1), P(x, y - 1), P(x + 1, y - 1), P(x - 1, y), P(x, y), P(x + 1, y), P(x - 1, y + 1), P(x, y + 1), P(x + 1, y + 1)
            db = d == b and d != hh and b != f; bf = b == f and b != d and f != hh; hd = hh == d and hh != f and d != b; fh = f == hh and f != b and hh != d
            o[y * 3][x * 3] = d if db else e; o[y * 3][x * 3 + 1] = b if ((db and e != c) or (bf and e != a)) else e; o[y * 3][x * 3 + 2] = f if bf else e
            o[y * 3 + 1][x * 3] = d if ((hd and e != a) or (db and e != gg)) else e; o[y * 3 + 1][x * 3 + 1] = e; o[y * 3 + 1][x * 3 + 2] = f if ((bf and e != i) or (fh and e != c)) else e
            o[y * 3 + 2][x * 3] = d if hd else e; o[y * 3 + 2][x * 3 + 1] = hh if ((fh and e != gg) or (hd and e != i)) else e; o[y * 3 + 2][x * 3 + 2] = f if fh else e
    return o


def _half(o):
    out = []
    for y in range(len(o) // 2):
        row = ''
        for x in range(len(o[0]) // 2):
            m = Counter([o[2 * y][2 * x], o[2 * y][2 * x + 1], o[2 * y + 1][2 * x], o[2 * y + 1][2 * x + 1]]).most_common()
            best = m[0][0]
            if best == '.' and len(m) > 1 and m[0][1] == 2: best = m[1][0]        # a tie between the drawing and the empty: the drawing
            row += best
        out.append(row)
    return out


def up(rows_):
    """A 14 x 14 tone map made 21 x 21."""
    return _half(_scale3([list(r) for r in rows_]))


def render24(name, entry):
    if name in OVERRIDE:
        e = OVERRIDE[name]; return icon(e[0], e[1], size=24, fixed=e[2] if len(e) > 2 else None)
    rows_, ramps = entry[0], entry[1]; fx = entry[2] if len(entry) > 2 else None
    return icon(up(rows_), ramps, size=24, fixed=fx)


def main():
    from art92_uiart_icons import all16, SK, SKILL_ORDER, PARTS
    d16 = all16(); icons = json.load(open(P('data/icons.json')))
    keys = [k for k in icons if not k.startswith('sk_')] + ['sk_' + s for s in SKILL_ORDER]
    cols = 10; atlas = Image.new('RGBA', (cols * 24, ((len(keys) + cols - 1) // cols) * 24), (0, 0, 0, 0)); data = {}; made = {}; fails = 0
    for i, k in enumerate(keys):
        e = SK[k[3:]] if k.startswith('sk_') else d16[k]
        im = render24(k, e); x, y = (i % cols) * 24, (i // cols) * 24; atlas.alpha_composite(im, (x, y)); data[k] = [x, y]; made[k] = im
        n_op = int((np.array(im)[..., 3] > 0).sum())
        r = check(k + '@24', im, 'sprite' if n_op > 400 else 'small', PARTS.get(k[3:] if k.startswith('sk_') else k, 1) + (1 if k.startswith('sk_') else 0))
        print(report_line(r)); fails += not r['pass']
    atlas.save(P('assets/ui/icons24.png'))
    open(P('data/icons24.json'), 'w').write(json.dumps(data, separators=(', ', ': ')))
    print('icons24: %d drawn, %d failing a check' % (len(made), fails))
    items = [(k, made[k]) for k in keys if not k.startswith('sk_')]
    for i in range(0, len(items), 72):
        names_sheet(items[i:i + 72], os.path.join(OUT_SHEETS, 'icons24_%d.png' % (i // 72 + 1)), scale=3, cols=12)
    names_sheet([(k, made[k]) for k in keys if k.startswith('sk_')], os.path.join(OUT_SHEETS, 'skills24_all.png'), scale=3, cols=10, bg=(52, 40, 30))
    return made


if __name__ == '__main__':
    main()
