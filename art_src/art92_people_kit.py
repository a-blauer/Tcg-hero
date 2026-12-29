# 0.92.0: the people kit: a small paper-doll renderer for TCG Hero's people, drawn to the art guide (clean shapes, a 1 px selective outline,
# three or four tones a material, light from the top left). Every person is put together from parts:
#   - heads, faces, hair, beards, hats and helms are pixel templates drawn by hand (they are what makes a person a person);
#   - the torso, arms, legs, skirts and boots are drawn from a pose's joints with clean pixel shapes, so every pose, build and outfit agrees.
# A part is painted in a MATERIAL (a name: 'skin', 'hair', 'coat', 'iron' ...) and a TONE (the step of that material's ramp: 0 is the line,
# 1 shade, 2 mid, 3 light, 4 highlight; metals have a fifth). A Fig maps materials to palette ramps when it is rendered: the hero's sheets
# are drawn in KEY ramps that the game swaps for the player's chosen colours (src/looks.gd); townsfolk are drawn in their own ramps.
# Used by art92_people.py (the sheets) and art92_people_gear.py (weapons, tools, the shield).
import math
import numpy as np
from art92_common import *

W, H = 32, 40                 # a frame
GROUND = 37                   # the row the soles stand on
CX = 16                       # the figure's middle: between columns 15 and 16

# the hero's key ramps: what each part a player can colour is drawn in. They are also the first look (red tail, red vest, teal scarf).
KEY = {'skin': 'skin_2', 'hair': 'hair_auburn', 'eye': 'cloth_blue', 'shirt': 'cloth_white', 'coat': 'cloth_red', 'legs': 'cloth_navy',
       'boot': 'leather', 'scarf': 'cloth_teal', 'trim': 'cloth_yellow', 'belt': 'cloth_brown', 'hat': 'cloth_green', 'lip': 'magic_pink'}      # 1.27.0: the lips have a color of their own
# what never changes colour: drawn in ramps that no key uses
FIXED = ['ink', 'iron', 'steel', 'mithril', 'adamant', 'brass', 'gold', 'silver', 'copper', 'wood', 'wood_dark', 'wood_light', 'bark', 'bark_dark',
         'crystal_violet', 'crystal_blue', 'crystal_pink', 'magic_violet', 'magic_teal', 'light_magic', 'cloth_purple', 'cloth_pink', 'cloth_orange',
         'cloth_gray', 'cloth_black', 'straw', 'fur_cream', 'petal_white', 'salt', 'marble', 'stone', 'slate', 'obsidian', 'berry', 'petal_red',
         'ice', 'reed', 'wheat', 'leaf', 'leaf_dark', 'rust', 'snow', 'cloth_red', 'leather', 'magic_green', 'magic_gold']


# 0.92.0 (round 2): the blush on the cheeks of each skin: a warm tone a little apart from the skin itself (the hero's key skin's blush is
# berry 4, swapped by the look shader with the rest of the skin: data/humans.json keeps it as the sixth tone of each skin swatch)
BLUSH = {'skin_1': ('cloth_pink', 4), 'skin_2': ('berry', 4), 'skin_3': ('cloth_red', 4), 'skin_hobgoblin': ('leaf_red', 4), 'skin_4': ('berry', 3),
         'skin_5': ('rust', 3), 'skin_6': ('clay', 3), 'stone_warm': ('cloth_pink', 3), 'skin_goblin': ('leaf_red', 4), 'adamant': ('magic_pink', 4)}


class Fig:
    """One frame being drawn: a material and a tone for every pixel, and a depth (what is in front of what)."""
    def __init__(s, ramps, w=W, h=H):
        s.w, s.h = w, h; s.ramps = dict(ramps)                # material -> palette ramp
        s.m = np.full((h, w), '', dtype=object); s.t = np.zeros((h, w), np.int8); s.d = np.zeros((h, w), np.int16)
        s.fixed = {}                                           # (x, y) -> exact palette colour (eyes, glints)
    def ramp(s, mat): return PAL.ramp(s.ramps.get(mat, mat))
    def put(s, x, y, mat, tone, depth=0):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h:
            s.m[y, x] = mat; s.t[y, x] = tone; s.d[y, x] = depth; s.fixed.pop((x, y), None)
    def exact(s, x, y, col):
        """An exact colour at one pixel: col is (ramp, step) of a fixed ramp."""
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.m[y, x] = col[0]; s.t[y, x] = col[1]
    def fill(s, mask, mat, tone, depth=0):
        mask = mask & True; s.m[mask] = mat
        s.t[mask] = tone[mask] if np.ndim(tone) else tone; s.d[mask] = depth
        return mask
    def filled(s): return s.m != ''
    def contour(s, mask, mat, tone=0, onto=None, diag=False):
        """A 1 px line round a part, drawn over whatever is behind it (not over empty space: the outline pass does that)."""
        ring = grow(mask, 1, diag) & ~mask & s.filled()
        if onto is not None: ring &= onto
        s.m[ring] = mat; s.t[ring] = tone; return ring
    def blit(s, tpl, x0, y0, mat, legend=None, depth=0, only=None, flip=False, cut=None):
        """A template: '.' leaves the pixel; a digit is that tone of mat; other letters come from legend {ch: (mat, tone) or None to clear}.
        only: limit to rows y >= only (what shows below a rim). cut: rows y < cut only. flip: mirrored left to right."""
        out = np.zeros((s.h, s.w), bool)
        for j, row in enumerate(tpl):
            if flip: row = row[::-1]
            for i, ch in enumerate(row):
                if ch in '. ': continue
                x, y = x0 + i, y0 + j
                if not (0 <= x < s.w and 0 <= y < s.h): continue
                if only is not None and y < only: continue
                if cut is not None and y >= cut: continue
                if ch.isdigit(): s.put(x, y, mat, int(ch), depth); out[y, x] = True
                else:
                    v = (legend or {}).get(ch)
                    if v is None and ch == 'x': s.m[y, x] = ''; continue
                    if v is None: continue
                    s.put(x, y, v[0], v[1], depth); out[y, x] = True
        return out
    def rgba(s):
        img = np.zeros((s.h, s.w, 4), np.uint8)
        for y, x in zip(*np.nonzero(s.m != '')):
            if s.m[y, x] == 'skin' and int(s.t[y, x]) == 5: img[y, x, :3] = PAL.col(*BLUSH.get(s.ramps.get('skin', 'skin_2'), ('berry', 4))); img[y, x, 3] = 255; continue
            r = s.ramp(s.m[y, x]); img[y, x, :3] = r[max(0, min(len(r) - 1, int(s.t[y, x])))]; img[y, x, 3] = 255
        return Image.fromarray(img, 'RGBA')
    def render(s, line=True, keyed=None):
        img = s.rgba()
        return people_outline(img, s, keyed) if line else img


OUTLINE_LUMA = 0.21          # a part whose own darkest step is lighter than this is outlined in ink instead


def people_outline(img, fig, keyed=None):
    """The 1 px silhouette outline for people: the darkest step of the part it borders where that is dark (a red coat, navy trousers,
    auburn hair keep a warm line of their own), and the ink colour where it is not (skin, white cloth, steel, blond hair), so a person
    reads clearly against any ground. keyed: materials whose colour the player chooses (the hero's): always ink, so the line does not
    change with the colour picked."""
    a = np.array(img); h, w = a.shape[:2]; op = a[..., 3] > 0; out = a.copy(); ink = PAL.col('ink', 1)
    ring = grow(op, 1) & ~op
    for y, x in zip(*np.nonzero(ring)):
        best = None
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and op[yy, xx]:
                mat = fig.m[yy, xx]; r = fig.ramp(mat) if mat else None
                if r is None: c = ink
                elif keyed is not None and mat in keyed: c = ink
                else: c = r[0] if luma(r[0]) < OUTLINE_LUMA else ink
                if best is None or luma(c) < luma(best): best = c
        out[y, x, :3] = best; out[y, x, 3] = 255
    return Image.fromarray(out, 'RGBA')


def mask_rows(w, h, x0, y0, rows):
    """A mask from row spans: rows = [(y, xa, xb), ...] inclusive."""
    m = np.zeros((h, w), bool)
    for (y, a, b) in rows:
        yy = y0 + y
        if 0 <= yy < h: m[yy, max(0, x0 + a):max(0, min(w, x0 + b + 1))] = True
    return m


def thick_line(a, b, width=2):
    """The pixels of a limb from a to b, `width` px across: a pixel-perfect 1 px path, doubled across its minor axis.
    Returns [(x, y, lit)] where lit marks the pixel on the side the light comes from (left or top)."""
    pts = line_pts(a[0], a[1], b[0], b[1]); dx = abs(b[0] - a[0]); dy = abs(b[1] - a[1]); out = []
    for (x, y) in pts:
        if width == 1: out.append((x, y, True)); continue
        if dy >= dx: out += [(x, y, True), (x + 1, y, False)] + ([(x + 2, y, False)] if width >= 3 else [])
        else: out += [(x, y, True), (x, y + 1, False)] + ([(x, y + 2, False)] if width >= 3 else [])
    return out


def limb(fig, pts, mat, width=2, tones=(3, 2), depth=0, line=None, far=False):
    """A limb through joints pts (a polyline), `width` px wide, lit on its left or top. far: a tone darker (the far arm, the far leg).
    line: also draw its contour (in step 0 of `line`, default its own material) over what is behind it."""
    m = np.zeros((fig.h, fig.w), bool); lit = np.zeros((fig.h, fig.w), bool)
    for i in range(len(pts) - 1):
        for (x, y, l) in thick_line(pts[i], pts[i + 1], width):
            if 0 <= x < fig.w and 0 <= y < fig.h: m[y, x] = True; lit[y, x] |= l
    if line is not None: fig.contour(m, line if isinstance(line, str) else mat, 0)
    t0, t1 = tones; d = 1 if far else 0
    tone = np.where(lit, t0 - d, t1 - d)
    fig.fill(m, mat, tone, depth)
    return m


def shade_cols(mask, x_lit, x_dark, lit=3, mid=2, dark=1, top=None, bottom=None):
    """Tones for an upright part lit from the left: columns up to x_lit are light, from x_dark on are dark, between mid.
    top: rows up to it take one tone lighter (a shoulder catching the light); bottom: rows from it one darker (tucked under)."""
    h, w = mask.shape; xx = np.tile(np.arange(w), (h, 1)); yy = np.tile(np.arange(h)[:, None], (1, w))
    t = np.where(xx <= x_lit, lit, np.where(xx >= x_dark, dark, mid))
    if top is not None: t = np.where(yy <= top, np.minimum(t + 1, lit + 1), t)
    if bottom is not None: t = np.where(yy >= bottom, np.maximum(t - 1, 1), t)
    return t


def frame_sheet(frames, cols=17):
    """Frames (rows of images) -> one sheet image."""
    rows = len(frames); sh = Image.new('RGBA', (W * cols, H * rows), (0, 0, 0, 0))
    for r, fr in enumerate(frames):
        for i, im in enumerate(fr): sh.alpha_composite(im, (i * W, r * H))
    return sh


def diff_layer(base, full):
    """What a layer adds: every pixel of the dressed figure that differs from the undressed one. Laid over the undressed figure it gives
    the dressed one exactly. Returns the layer and how many pixels it would have had to take away (it cannot)."""
    a = np.array(base); b = np.array(full); d = np.any(a != b, axis=-1); out = np.zeros_like(b); out[d] = b[d]
    gone = d & (b[..., 3] == 0)
    return Image.fromarray(out, 'RGBA'), int(gone.sum())
