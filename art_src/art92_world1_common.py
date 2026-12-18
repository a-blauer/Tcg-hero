# 0.92.0: shared set-up for the Greenlands generators (task world1: region 1, Greenmeadow, Thornwood and Emberleaf Vale). They draw with the
# shared kit (/home/claude/ag/art/kit) the way the pilot's art92_*.py do, and paint ONLY world1's cells: the old cells of the props atlas that
# region 1 owns (each keeps its place and size), new cells in world1's band of the atlas (props.png from y 2200), world1's ground columns
# and its row of ground marks. Every generator can be run again on a merged tree: it pastes into the atlases as they stand.
import os, sys, json, math, random
import numpy as np
from art92_common import *                 # noqa: F401,F403  (PAL, P, load_json, the kit)

PREVIEW = os.environ.get('PREVIEW', '/tmp/peek_world1/sheets')
os.makedirs(PREVIEW, exist_ok=True)
ATLAS = P('assets/world/props.png')
BAND_Y = 2200                              # world1's band of props.png (PLAN.md): new cells go from here down, never above
BAND_H = 400                               # ... and stay above world-2's band at 2600
FLAT = os.environ.get('W1_NO_INSTALL', '') == '1'      # set to look at the art without writing the atlases

def R(name): return PAL.ramp(name)
def C(name, step): return tuple(PAL.col(name, step))

def unchecker(img):
    """Breaks any 2 x 2 checkerboard left where parts and outlines meet (a b / b a): its lower right pixel takes its lower left's colour."""
    a = np.array(img.convert('RGBA')); h, w = a.shape[:2]
    key = (a[..., 0].astype(np.int64) << 24) | (a[..., 1].astype(np.int64) << 16) | (a[..., 2].astype(np.int64) << 8) | a[..., 3]
    for y in range(h - 1):
        for x in range(w - 1):
            if a[y, x, 3] == 255 and a[y, x + 1, 3] == 255 and a[y + 1, x, 3] == 255 and a[y + 1, x + 1, 3] == 255:
                if key[y, x] == key[y + 1, x + 1] and key[y, x + 1] == key[y + 1, x] and key[y, x] != key[y, x + 1]:
                    a[y + 1, x + 1] = a[y + 1, x]; key[y + 1, x + 1] = key[y + 1, x]
    return Image.fromarray(a, 'RGBA')

def finish(c, shadow=None, steps=None, min_patch=1, lit_lighter=True):
    """Render a canvas, outline it (1 px selective outline in a dark step of each part's own ramp) and lay a soft contact shadow (cx, cy, rx, ry)."""
    img = unchecker(outline(c.render(steps=steps, min_patch=min_patch), PAL, lit_lighter=lit_lighter))
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img

def grid(rows, legend, shadow=None):
    """A sprite from a picture in characters (space separated): each character is (ramp, step) from `legend`, '.' is empty. For things too
    small to shade by form: stems, petals, tiny caps. Thin stems are their own dark line."""
    cells = [r.split() for r in rows]; h = len(cells); w = max(len(r) for r in cells)
    im = Image.new('RGBA', (w, h)); a = im.load()
    for y, row in enumerate(cells):
        for x, ch in enumerate(row):
            if ch != '.': a[x, y] = tuple(PAL.col(*legend[ch])) + (255,)
    if shadow: im = contact_shadow(im, *shadow, pal=PAL)
    return im

def put_rows(c, x0, y0, rows, legend, mats):
    """Hand-placed detail on a canvas: rows of characters, each (material id or ramp name, step) from legend; '.' leaves what is there."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row.split()):
            if ch == '.': continue
            m, s = legend[ch]
            if isinstance(m, str): c.put(x0 + i, y0 + j, (m, s))
            else: c.step(x0 + i, y0 + j, m, s)

def cut_steps(n_steps, first=1, lo=0.30, hi=0.92):
    """Evenly spread light cuts for a ramp of n_steps, from step `first` up to the last."""
    k = n_steps - first
    return ([lo + (hi - lo) * i / max(1, k - 1) for i in range(k - 1)], first) if k > 1 else ([], first)

# ------------------------------------------------------------------ installing
_atlas_cache = {}
def atlas(need_h=0):
    """The props atlas as it stands, grown (never shrunk) to at least need_h rows so world1's band fits."""
    if 'a' not in _atlas_cache: _atlas_cache['a'] = Image.open(ATLAS).convert('RGBA')
    a = _atlas_cache['a']
    if a.height < need_h:
        big = Image.new('RGBA', (a.width, need_h)); big.paste(a, (0, 0)); _atlas_cache['a'] = a = big
    return a

def save_atlas():
    if FLAT or 'a' not in _atlas_cache: return
    _atlas_cache['a'].save(ATLAS)

def paste_cell(name, im, props=None):
    """Put a sprite into its own old cell of the props atlas (same place and size as data/props.json says)."""
    props = props if props is not None else load_json('data/props.json')
    m = props[name]
    assert im.size == (m['w'], m['h']), (name, im.size, (m['w'], m['h']))
    a = atlas(); a.paste(Image.new('RGBA', im.size), (m['x'], m['y'])); a.alpha_composite(im, (m['x'], m['y']))

def band_layout(items, width=512, pad=1):
    """Places new cells in world1's band: left to right in rows (shelf packing), in the order given. Deterministic, so a re-run puts every new
    cell in the same place. items: [(name, w, h)] -> {name: (x, y)}."""
    out = {}; x = 0; y = BAND_Y; row_h = 0
    for name, w, h in items:
        if x + w > width: x = 0; y += row_h + pad; row_h = 0
        out[name] = (x, y); x += w + pad; row_h = max(row_h, h)
    assert y + row_h <= BAND_Y + BAND_H, 'world1 band overflow'
    return out

def report_all(items, kinds=None, parts=None):
    rows = []
    for k, im in items:
        kind = (kinds or {}).get(k) or ('small' if im.width * im.height <= 400 else 'sprite')
        r = report(im, PAL, kind, k, parts=(parts or {}).get(k, 1)); rows.append(r); print(report_line(r))
    return rows

def before_after(names, old_atlas_path, new_imgs, path, scale=4, bg=None, cols=4):
    """A sheet of each sprite before | after at `scale`, on a ground colour."""
    oldA = Image.open(old_atlas_path).convert('RGBA'); props = load_json('data/props.json'); items = []
    for n in names:
        m = props[n]; items.append((n + ' before', oldA.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))))
        items.append((n + ' after', new_imgs[n]))
    sheet(items, path, scale=scale, cols=cols * 2, bg=bg)
