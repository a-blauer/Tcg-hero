# 0.92.0: shared helpers for the Drylands (world-3) art generators (art92_world3_*.py): small sprites drawn from character pictures,
# finishing a canvas (render, outline, contact shadow), painting cells into the props atlas by key (old cells in place, new ones in the
# world-3 band at y 3000), before | after sheets against the untouched build, and a quick mock of a patch of ground (tone patches and
# marks in drifts, as World bakes them) for judging a zone's look without starting the game.
import os, sys, json, math, random
import numpy as np
from art92_common import *

BASE = os.environ.get('W3_BASE', '/home/claude/ag/base94/tcg-tamer')      # the untouched build: the "before" of every sheet
OUT = os.environ.get('W3_OUT', '/tmp/peek_world3/sheets')
os.makedirs(OUT, exist_ok=True)
ATLAS = P('assets/world/props.png')
BAND_Y = 3000                      # world-3's band of new cells in assets/world/props.png (PLAN.md)
BAND_H = 400                       # and how far it may run (world-4's band starts at 3400)
L_TOP = (-0.3, -0.92, 0.5); L_FRONT = (-0.2, 0.15, 1.0); L_LEFT = (-0.8, 0.0, 0.6); L_RIGHT = (0.9, 0.0, 0.42); L_UNDER = (0.0, 0.9, 0.4)      # face normals: a top, a front, a left and a right face, an underside


def kind_of(im):
    return 'small' if im.width * im.height <= 400 else 'sprite'


def grid(rows, legend, shadow=None):
    """A sprite from a picture in characters: each character names a palette colour in `legend` ({'r': ('petal_red', 3)}), '.' is empty.
    Thin stems are their own dark line; outlines are drawn into the picture."""
    rows = [r.split() for r in rows]
    h = len(rows); w = max(len(r) for r in rows); im = Image.new('RGBA', (w, h)); a = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.': a[x, y] = tuple(PAL.col(*legend[ch])) + (255,)
    if shadow: im = contact_shadow(im, *shadow, pal=PAL)
    return im


def finish(c, shadow=None, steps=None, min_patch=1, lit_lighter=True):
    """Render a canvas (light -> ramp steps), outline it, and lay a contact shadow (cx, cy, rx, ry) under it."""
    img = unchecker(outline(c.render(steps=steps, min_patch=min_patch), PAL, lit_lighter=lit_lighter))
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img


def fit(img, w, h, foot=None):
    """Place a drawing in a cell of exactly w x h, centred across, its foot on row `foot` (default h - 1: what it was drawn on)."""
    out = Image.new('RGBA', (w, h)); x = (w - img.width) // 2; y = (h - img.height) if foot is None else foot - img.height + 1
    out.alpha_composite(img, (x, y)); return out


def props_json():
    return load_json('data/props.json')


def paint_props(pieces, only=None):
    """Paint sprites into their existing cells of the props atlas (each keeps its place and size in data/props.json). Clears the cell first.
    Returns [(key, image)]."""
    pj = props_json(); atlas = Image.open(ATLAS).convert('RGBA'); done = []
    for k, fn in pieces.items():
        if only and k not in only: continue
        m = pj[k]; im = fn() if callable(fn) else fn
        assert im.size == (m['w'], m['h']), (k, im.size, (m['w'], m['h']))
        atlas.paste(Image.new('RGBA', im.size), (m['x'], m['y'])); atlas.alpha_composite(im, (m['x'], m['y'])); done.append((k, im))
    atlas.save(ATLAS)
    return done


def band_layout(sizes):
    """Where each new cell goes in the world-3 band: shelves left to right, 1 px apart, in the order given (so a re-run lays them out the same)."""
    x, y, shelf = 0, BAND_Y, 0; out = {}
    for k, (w, h) in sizes:
        if x + w > 512: x = 0; y += shelf + 1; shelf = 0
        out[k] = (x, y); x += w + 1; shelf = max(shelf, h)
    assert y + shelf <= BAND_Y + BAND_H, 'world-3 band overflows'
    return out


def add_props(entries):
    """New cells in the world-3 band. entries: [(key, image, meta)] (meta: solid, harvest, hp, sway, glow, foot, and any extra such as
    "light"). Grows the atlas if it is not tall enough; never moves anything else. Writes the keys into data/props.json (other keys untouched)."""
    pj = props_json(); atlas = Image.open(ATLAS).convert('RGBA')
    lay = band_layout([(k, im.size) for k, im, _ in entries])
    need = max(lay[k][1] + im.height for k, im, _ in entries)
    if atlas.height < need:
        big = Image.new('RGBA', (atlas.width, need)); big.paste(atlas, (0, 0)); atlas = big
    for k, im, meta in entries:
        x, y = lay[k]
        atlas.paste(Image.new('RGBA', im.size), (x, y)); atlas.alpha_composite(im, (x, y))
        d = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': None}
        d.update(meta); pj[k] = d
    atlas.save(ATLAS); json.dump(pj, open(P('data/props.json'), 'w'))
    return [(k, im) for k, im, _ in entries]


def set_meta(key, **kw):
    """Change some fields of an existing props.json entry (a light, say), leaving the rest of the file as it is."""
    pj = props_json(); pj[key].update(kw); json.dump(pj, open(P('data/props.json'), 'w'))


def base_cell(key):
    """The same cell from the untouched build (None if it had none)."""
    try:
        pj = json.load(open(os.path.join(BASE, 'data/props.json')))
        if key not in pj: return None
        m = pj[key]; return Image.open(os.path.join(BASE, 'assets/world/props.png')).convert('RGBA').crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    except Exception:
        return None


def _font(sz=12):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def pairs_sheet(items, out, scale=4, cols=4, title='', bg=None):
    """Before | after at `scale`: items [(label, before or None, after)], each pair on the ground colour `bg` (rgb) or a neutral checker."""
    from PIL import ImageDraw
    cw = max((b.width if b is not None else 0) + a.width for _, b, a in items) * scale + 22
    ch = max(max(b.height if b is not None else 0, a.height) for _, b, a in items) * scale + 30
    rows = (len(items) + cols - 1) // cols; top = 28
    im = Image.new('RGB', (cols * cw, rows * ch + top), (28, 26, 34)); d = ImageDraw.Draw(im); f = _font(12)
    d.text((8, 6), title, fill=(240, 236, 220), font=_font(14))
    for i, (lab, b, a) in enumerate(items):
        x0 = (i % cols) * cw + 4; y0 = (i // cols) * ch + top
        cell = Image.new('RGBA', (cw - 8, ch - 22), tuple(bg) + (255,) if bg is not None else (98, 96, 106, 255))
        bx = 3
        if b is not None:
            B = b.resize((b.width * scale, b.height * scale), Image.NEAREST); cell.alpha_composite(B, (bx, (cell.height - B.height) // 2)); bx += B.width + 8
            ImageDraw.Draw(cell).line([bx - 5, 0, bx - 5, cell.height], fill=(28, 26, 34, 255), width=2)
        A = a.resize((a.width * scale, a.height * scale), Image.NEAREST); cell.alpha_composite(A, (bx, (cell.height - A.height) // 2))
        im.paste(cell.convert('RGB'), (x0, y0)); d.text((x0 + 2, y0 + ch - 20), lab + ('  (before | after)' if b is not None else '  (new)'), fill=(230, 226, 214), font=f)
    im.save(out); return out


def report_all(items, parts=None):
    """report() for every sprite; prints a line each; returns the rows. parts: {key: how many separate pieces it may have}."""
    rows = []
    for k, im in items:
        r = report(im, PAL, kind_of(im), k, parts=(parts or {}).get(k, 1)); rows.append(r); print(report_line(r))
    return rows


# ---------------------------------------------------------------- a mock of a patch of ground, as World bakes it
def _vnoise(w, h, cell, seed):
    rng = np.random.RandomState(seed); gw = w // cell + 3; gh = h // cell + 3; g = rng.rand(gh, gw)
    ys = np.arange(h) / cell; xs = np.arange(w) / cell; y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
    ty = ys - y0; tx = xs - x0; ty = ty * ty * (3 - 2 * ty); tx = tx * tx * (3 - 2 * tx)
    a = g[np.ix_(y0, x0)]; b = g[np.ix_(y0, x0 + 1)]; c = g[np.ix_(y0 + 1, x0)]; d = g[np.ix_(y0 + 1, x0 + 1)]
    return (a * (1 - tx[None]) + b * tx[None]) * (1 - ty[:, None]) + (c * (1 - tx[None]) + d * tx[None]) * ty[:, None]


def tone_lut(ramps):
    """colour -> (one step lighter, one step darker) along its own ground ramp (as World.tone_table)."""
    up, dn = {}, {}
    for rk in ramps:
        r = PAL.ramp(rk)
        for i, c in enumerate(r):
            up[tuple(c)] = tuple(r[min(i + 1, len(r) - 1)]); dn[tuple(c)] = tuple(r[max(i - 1, 0)])
    return up, dn


def mock_ground(tile, marks=(), w=640, h=360, seed=3, tone_ramps=('grass_steppe', 'desert', 'barrens', 'sand', 'dirt', 'soil'), rate=0.16, props=()):
    """The ground as the game bakes it: the tile repeated, marks laid in drifts (World._decals), large tone patches one ramp step up or
    down (World.TONE), then props standing on it (sorted by their feet). marks: [(image, is_flower)]; props: [(image, x, y_foot)]."""
    im = Image.new('RGBA', (w, h))
    for y in range(0, h, tile.height):
        for x in range(0, w, tile.width): im.paste(tile, (x, y))
    drift = _vnoise(w // 16 + 2, h // 16 + 2, 4, seed + 7)
    rng = random.Random(seed); flowers = [m for m, f in marks if f]; rest = [m for m, f in marks if not f]
    for ty in range(h // 16 + 1):
        for tx in range(w // 16 + 1):
            dv = min(1.0, max(0.0, (drift[ty, tx] - 0.45) / 0.35))
            if rng.random() >= rate * (0.15 + 3.2 * dv) or not marks: continue
            pool = flowers if (flowers and (rng.random() < 0.3 or not rest)) else rest
            if not pool: continue
            m = pool[(tx // 6 + ty // 6 * 7) % len(pool)] if pool is flowers else rng.choice(pool)
            im.alpha_composite(m, (max(0, min(w - m.width, tx * 16 + 8 - m.width // 2 + rng.randint(-4, 4))), max(0, min(h - m.height, ty * 16 + 8 - m.height // 2 + rng.randint(-4, 4)))))
    a = np.array(im); up, dn = tone_lut(tone_ramps); n = _vnoise(w, h, 360, seed) * 0.66 + _vnoise(w, h, 140, seed + 1) * 0.34
    key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    for c in set(up) | set(dn):                                         # whole ramp steps, by exact colour, as World.TONE does
        k = (c[0] << 16) | (c[1] << 8) | c[2]; m = key == k
        if not m.any(): continue
        a[m & (n > 0.6), :3] = up[c]; a[m & (n < 0.4), :3] = dn[c]
    im = Image.fromarray(a, 'RGBA')
    for (p, x, yf) in sorted(props, key=lambda q: q[2]):
        im.alpha_composite(p, (int(x - p.width // 2), int(yf - p.height + 3)))
    return im

def unchecker(img, passes=2):
    """Break any 2 x 2 checkerboard (a b / b a) left in a finished sprite: its lower right pixel takes its lower left's colour (as the kit's
    render does before the outline; the outline and hand-placed pixels can make new ones)."""
    a = np.array(img.convert('RGBA')); h, w = a.shape[:2]
    for _ in range(passes):
        key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]; op = a[..., 3] > 0; n = 0
        for y in range(h - 1):
            for x in range(w - 1):
                if not (op[y, x] and op[y, x + 1] and op[y + 1, x] and op[y + 1, x + 1]): continue
                p, q, r, s = key[y, x], key[y, x + 1], key[y + 1, x], key[y + 1, x + 1]
                if p == s and q == r and p != q: a[y + 1, x + 1] = a[y + 1, x]; key[y + 1, x + 1] = key[y + 1, x]; n += 1
        if not n: break
    return Image.fromarray(a, 'RGBA').copy()
