# 0.92.0: shared set-up for the Tidelands art (world-2): the Saltwind Coast, Mirefen and Sporehollow. The generators art92_world2_*.py
# draw with the shared kit (/home/claude/ag/art/kit) and paint only the cells this task owns: they keep every other cell's place and size,
# add new cells only in the world-2 band of props.png (y 2600 on) and decals.png (the row at y 74), add their data by key, and can be
# re-run on a merged tree. Run from art_src:  python3 art92_world2_all.py
import os, sys, json, math, random
import numpy as np
from art92_common import *                 # noqa: F401,F403  (the kit, PAL, P(), load_json, save_json)

PREVIEW = os.environ.get('PREVIEW', '/tmp/peek_world2/sheets'); os.makedirs(PREVIEW, exist_ok=True)
BAND_Y = 2600                              # props.png: the world-2 band for new cells (PLAN.md), up to the world-3 band at 3000
BAND_END = 3000
DECAL_Y = 74                               # decals.png: the world-2 row of 16 px cells (PLAN.md)
REPORTS = []                               # every report() of this run, for the sheets and the final message


def grid(rows, legend, shadow=None):
    """A sprite from a picture in characters: each character is a palette colour from `legend` ({'r': ('petal_red', 3)}), '.' is empty.
    Thin stems are their own dark line; everything else carries its outline in the picture."""
    h = len(rows); w = len(rows[0].split()); im = Image.new('RGBA', (w, h)); a = im.load()
    for y, row in enumerate(rows):
        cells = row.split(); assert len(cells) == w, (y, len(cells), w, row)
        for x, ch in enumerate(cells):
            if ch != '.': a[x, y] = tuple(PAL.col(*legend[ch])) + (255,)
    if shadow: im = contact_shadow(im, *shadow, pal=PAL)
    return im


def finish(c, shadow=None, steps=None, min_patch=1, lit_lighter=True):
    """Render a canvas, give it its 1 px selective outline, and lay a contact shadow (cx, cy, rx, ry) under it."""
    img = outline(c.render(steps=steps, min_patch=min_patch), PAL, lit_lighter=lit_lighter)
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img


def check(name, im, kind=None, parts=1):
    kind = kind or ('small' if im.width * im.height <= 400 else 'sprite')
    r = report(im, PAL, kind, name, parts=parts); REPORTS.append(r); print(report_line(r)); return r


# ---------------------------------------------------------------- props.png
PROPS_PATH = 'data/props.json'
ATLAS_PATH = 'assets/world/props.png'

def load_props(): return load_json(PROPS_PATH)
def save_props(d): json.dump(d, open(P(PROPS_PATH), 'w'))          # the file's own layout: one line, default separators


def open_atlas(path, min_h=0):
    """An atlas as RGBA, grown (never shrunk) to at least min_h rows so a band past its end can be painted."""
    im = Image.open(P(path)).convert('RGBA')
    if im.height < min_h:
        big = Image.new('RGBA', (im.width, min_h)); big.paste(im, (0, 0)); im = big
    return im


def put_cell(atlas, im, x, y):
    """Clear a cell and paint a sprite into it (the cell is exactly the sprite's size)."""
    atlas.paste(Image.new('RGBA', im.size), (x, y)); atlas.alpha_composite(im, (x, y))


class Band:
    """New cells in the world-2 band of props.png, laid in shelves left to right in a fixed order, so every run puts each in the same place."""
    def __init__(self, x0=0, y0=BAND_Y, width=512, gap=1):
        self.x = x0; self.y = y0; self.row_h = 0; self.w = width; self.gap = gap; self.places = {}
    def place(self, key, w, h):
        if self.x + w > self.w: self.x = 0; self.y += self.row_h + self.gap; self.row_h = 0
        assert self.y + h <= BAND_END, ('world-2 band full', key)
        at = (self.x, self.y); self.places[key] = at; self.x += w + self.gap; self.row_h = max(self.row_h, h); return at
    def bottom(self): return self.y + self.row_h


def prop_entry(old, x, y, im, **kw):
    """A props.json entry: the old entry's flags (or the given ones), at a new place and size."""
    e = dict(old) if old else {"solid": 0, "harvest": None, "hp": 0, "sway": False, "glow": False}
    e.update({"x": int(x), "y": int(y), "w": im.width, "h": im.height}); e.update(kw)
    order = ["x", "y", "w", "h", "solid", "harvest", "hp", "sway", "glow"]
    return {k: e[k] for k in order if k in e} | {k: v for k, v in e.items() if k not in order}


# ---------------------------------------------------------------- shapes
def ell(w, h, cx, cy, rx, ry): return ellipse_mask(w, h, cx, cy, rx, ry)


def blob_lobes(cx, cy, rx, ry, n, seed, jitter=0.25, size=(0.45, 0.65)):
    """Leaf lobes round an ellipse, back to front (for foliage())."""
    r = random.Random(seed); out = []
    for k in range(n):
        a = -math.pi / 2 + k * 2 * math.pi / n + r.uniform(-jitter, jitter)
        out.append((cx + math.cos(a) * rx * 0.62, cy + math.sin(a) * ry * 0.62, rx * r.uniform(*size), ry * r.uniform(*size)))
    out.sort(key=lambda q: q[1]); return out


def sheet_pair(items, path, scale=4, cols=4, bg=None, title=''):
    """Before | after pairs side by side: items are (label, before, after)."""
    pairs = []
    for lab, b, a in items:
        w = max(b.width if b else 0, a.width) * 2 + 3; h = max(b.height if b else 0, a.height)
        im = Image.new('RGBA', (w, h))
        if b: im.alpha_composite(b, ((w // 2 - 1 - b.width) // 2, h - b.height))
        im.alpha_composite(a, (w // 2 + 2 + (w // 2 - 2 - a.width) // 2, h - a.height))
        pairs.append((lab, im))
    return sheet(pairs, path, scale=scale, cols=cols, bg=bg, title=title)
