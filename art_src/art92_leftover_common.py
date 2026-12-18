# 0.92.0 (task leftover): shared set-up for the generators that redraw what the art overhaul had not reached (art92_leftover_*.py).
# They draw with the shared kit (/home/claude/ag/art/kit) and paint ONLY their own cells and files, in place: the twelve old cells of the
# props atlas no helper owned (chests, the old statue, the clear spring, the alpha den, the Sealed Vault's door, ...) keep their place and
# size in data/props.json, and the ladder out of a dungeon keeps its two files. Every generator can be run again on a merged tree.
import os, sys, json
import numpy as np
from PIL import Image
from art92_common import *                 # noqa: F401,F403  (PAL, P, load_json, the kit)
import artkit as AK

PREVIEW = os.environ.get('PREVIEW', '/tmp/peek_leftover/sheets')
os.makedirs(PREVIEW, exist_ok=True)
FLAT = os.environ.get('LO_NO_INSTALL', '') == '1'      # set to look at the art without writing the atlas


class Pix:
    """A step canvas: each pixel is a palette ramp and a step of it, placed on purpose (flat faces lit once from the top left, details by
    hand), so every tone is a clean cluster and nothing is noise. render() gives the colours; finish() outlines it and lays its shadow."""
    def __init__(s, w, h):
        s.w, s.h = w, h; s.m = np.full((h, w), -1, int); s.s = np.zeros((h, w), int); s.names = []; s.ramps = []; s.ids = {}
        s.yy, s.xx = np.mgrid[0:h, 0:w]
    def mat(s, ramp):
        if ramp not in s.ids: s.ids[ramp] = len(s.ramps); s.names.append(ramp); s.ramps.append(PAL.ramp(ramp))
        return s.ids[ramp]
    def _st(s, mid, st):
        n = len(s.ramps[mid]); st = st if st >= 0 else n + st
        return max(0, min(n - 1, st))
    # masks
    def rect(s, x0, y0, x1, y1):
        """Rows y0..y1-1, columns x0..x1-1 (end exclusive)."""
        m = np.zeros((s.h, s.w), bool); m[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True; return m
    def ell(s, cx, cy, rx, ry): return AK.ellipse_mask(s.w, s.h, cx, cy, rx, ry)
    def poly(s, pts): return AK.poly_mask(s.w, s.h, pts)
    # painting
    def fill(s, mask, ramp, st):
        mid = s.mat(ramp); s.m[mask] = mid; s.s[mask] = s._st(mid, st); return mask
    def box(s, x0, y0, x1, y1, ramp, st): return s.fill(s.rect(x0, y0, x1, y1), ramp, st)
    def px(s, x, y, ramp, st):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: mid = s.mat(ramp); s.m[y, x] = mid; s.s[y, x] = s._st(mid, st)
    def pts(s, pts, ramp, st):
        for (x, y) in pts: s.px(x, y, ramp, st)
    def hline(s, x0, x1, y, ramp, st):
        """Columns x0..x1 inclusive."""
        for x in range(int(x0), int(x1) + 1): s.px(x, y, ramp, st)
    def vline(s, x, y0, y1, ramp, st):
        """Rows y0..y1 inclusive."""
        for y in range(int(y0), int(y1) + 1): s.px(x, y, ramp, st)
    def line(s, x0, y0, x1, y1, ramp, st): s.pts(AK.line_pts(int(x0), int(y0), int(x1), int(y1)), ramp, st)
    def shade(s, mask, d, only=None):
        """Every painted pixel in mask d steps lighter (+) or darker (-) along its own ramp, never onto step 0."""
        sel = mask & (s.m >= 0)
        if only is not None: sel &= s.m == s.mat(only)
        for mid in np.unique(s.m[sel]):
            mm = sel & (s.m == mid); s.s[mm] = np.clip(s.s[mm] + d, 1, len(s.ramps[mid]) - 1)
        return sel
    def lit(s, mask, ramp, light, cuts, first=1):
        """Paint mask with a light field (0..1, an array or a number) cut into steps: below cuts[0] is step `first`, and so on up."""
        mid = s.mat(ramp); L = np.broadcast_to(np.asarray(light, float), (s.h, s.w))
        v = np.searchsorted(np.array(cuts, float), L, side='right') + first
        s.m[mask] = mid; s.s[mask] = np.clip(v[mask], 1, len(s.ramps[mid]) - 1); return mask
    def sphere(s, mask, ramp, cx, cy, rx, ry, cuts, first=1, amb=0.2):
        """A rounded part lit as a (squashed) ball from the top left, cut into a few clean steps."""
        nx = (s.xx + 0.5 - cx) / rx; ny = (s.yy + 0.5 - cy) / ry; d = np.clip(nx * nx + ny * ny, 0, 1); nz = np.sqrt(1 - d)
        L = amb + (1 - amb) * np.clip(nx * AK.LIGHT[0] + ny * AK.LIGHT[1] + nz * AK.LIGHT[2], 0, 1)
        return s.lit(mask, ramp, L, cuts, first)
    def clear(s, mask): s.m[mask] = -1
    def painted(s): return s.m >= 0
    def render(s):
        img = np.zeros((s.h, s.w, 4), np.uint8)
        for mid, ramp in enumerate(s.ramps):
            msk = s.m == mid
            if not msk.any(): continue
            arr = np.array(ramp, np.uint8); img[msk, :3] = arr[np.clip(s.s[msk], 0, len(ramp) - 1)]; img[msk, 3] = 255
        return Image.fromarray(img, 'RGBA')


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

def finish(pix_or_img, shadow=None, lit_lighter=True):
    """Outline (1 px selective, in a dark step of each part's own ramp; grows the sprite by one pixel) and a soft contact shadow
    (cx, cy, rx, ry) under the foot."""
    img = pix_or_img.render() if isinstance(pix_or_img, Pix) else pix_or_img
    img = unchecker(outline(img, PAL, lit_lighter=lit_lighter))
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img

def canvas_finish(c, shadow=None, steps=None, min_patch=1):
    """The same for a kit Canvas (material + light, cut into steps)."""
    img = unchecker(outline(c.render(steps=steps, min_patch=min_patch), PAL))
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img


# ------------------------------------------------------------------ installing
def paste_cells(cells, atlas_path=None, props=None):
    """Put sprites into their own old cells of the props atlas (the place and size data/props.json gives). The atlas keeps its size."""
    atlas_path = atlas_path or P('assets/world/props.png'); props = props if props is not None else load_json('data/props.json')
    a = Image.open(atlas_path).convert('RGBA')
    for name, im in cells:
        m = props[name]
        assert im.size == (m['w'], m['h']), (name, im.size, (m['w'], m['h']))
        a.paste(Image.new('RGBA', im.size), (m['x'], m['y'])); a.alpha_composite(im, (m['x'], m['y']))
    if not FLAT: a.save(atlas_path)
    return a

def report_all(items, kinds=None, parts=None):
    rows = []
    for k, im in items:
        kind = (kinds or {}).get(k) or ('small' if im.width * im.height <= 400 else 'sprite')
        r = report(im, PAL, kind, k, parts=(parts or {}).get(k, 1)); rows.append(r); print(report_line(r))
    return rows
