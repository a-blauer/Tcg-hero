# 0.92.0: the city-out kit: Inkhaven's buildings, drawn to the art guide with the shared kit (/home/claude/ag/art/kit).
# A building is drawn in "step space": every pixel is a material (a palette ramp) and a step of that ramp, so each tone is placed
# on purpose: walls and roofs are flat faces lit once from the top left, texture is clusters of whole tones (courses of stone, rows
# of tiles, boards), never per-pixel noise. Window glass is also kept in a mask, so the generators can write the "lit" picture of
# every building (its panes glowing warm) beside the day picture; the game fades that in after dark.
# Used by art92_cityout_*.py; nothing here writes to the game.
import math, random
import numpy as np
from PIL import Image
from art92_common import *            # PAL, Canvas, outline, contact_shadow, report, report_line, sheet, line_pts, curve_pts, P, PREVIEW
import artkit as AK

LIGHT = AK.LIGHT

def lit_of(normal):
    """How much a flat face pointing along `normal` (x right, y down, z toward you) is lit: 0..1."""
    n = np.array(normal, float); n /= np.linalg.norm(n); return float(max(0.0, n @ LIGHT))


class SC:
    """A step canvas: material ids and ramp steps per pixel, plus exact colours placed by hand."""
    def __init__(s, w, h, seed=1):
        s.w, s.h = w, h; s.m = np.full((h, w), -1, int); s.s = np.zeros((h, w), int)
        s.names = []; s.ramps = []; s.ids = {}; s.rng = random.Random(seed)
        s.glass = np.zeros((h, w), bool)          # window glass: lit after dark
        s.glow = np.zeros((h, w), int)            # which light_warm step a lit pane takes here (0 = not set: worked out from its place)
        s.yy, s.xx = np.mgrid[0:h, 0:w]
        s.meta = {}
    # -- materials
    def mat(s, ramp):
        if ramp not in s.ids:
            s.ids[ramp] = len(s.ramps); s.names.append(ramp); s.ramps.append(PAL.ramp(ramp))
        return s.ids[ramp]
    def n(s, mid): return len(s.ramps[mid])
    def clamp(s, mid, st): return max(1, min(s.n(mid) - 1, st))
    # -- masks
    def rect(s, x0, y0, x1, y1):
        m = np.zeros((s.h, s.w), bool); m[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True; return m
    def poly(s, pts): return AK.poly_mask(s.w, s.h, pts)
    def rrect(s, x0, y0, x1, y1, r=2): return AK.rrect_mask(s.w, s.h, int(x0), int(y0), int(x1), int(y1), r)
    def ell(s, cx, cy, rx, ry): return AK.ellipse_mask(s.w, s.h, cx, cy, rx, ry)
    # -- painting
    def fill(s, mask, ramp, st):
        mid = s.mat(ramp); s.m[mask] = mid; s.s[mask] = s.clamp(mid, st) if st >= 1 else st; s.glass[mask] = False; return mask
    def face(s, mask, ramp, normal, lo=1, hi=None, amb=0.25):
        """A flat face lit by its normal: the light is spread over the ramp's steps lo..hi."""
        mid = s.mat(ramp); n = s.n(mid); hi = n - 1 if hi is None else hi
        l = amb + (1 - amb) * lit_of(normal); st = int(round(lo + (hi - lo) * l))
        return s.fill(mask, ramp, st)
    def shade(s, mask, d, only=None):
        """Move every pixel in mask d steps lighter (+) or darker (-) along its own ramp (never onto step 0)."""
        sel = mask & (s.m >= 0)
        if only is not None: sel &= s.m == s.mat(only)
        for mid in np.unique(s.m[sel]):
            mm = sel & (s.m == mid); s.s[mm] = np.clip(s.s[mm] + d, 1, s.n(mid) - 1)
        return sel
    def px(s, x, y, ramp, st):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h:
            mid = s.mat(ramp); s.m[y, x] = mid; s.s[y, x] = max(0, min(s.n(mid) - 1, st if st >= 0 else s.n(mid) + st)); s.glass[y, x] = False
    def line(s, x0, y0, x1, y1, ramp, st):
        for (x, y) in AK.line_pts(x0, y0, x1, y1): s.px(x, y, ramp, st)
    def hline(s, x0, x1, y, ramp, st):
        for x in range(int(x0), int(x1)): s.px(x, y, ramp, st)
    def vline(s, x, y0, y1, ramp, st):
        for y in range(int(y0), int(y1)): s.px(x, y, ramp, st)
    def box(s, x0, y0, x1, y1, ramp, st): s.fill(s.rect(x0, y0, x1, y1), ramp, st)
    def get(s, x, y):
        if 0 <= x < s.w and 0 <= y < s.h and s.m[y, x] >= 0: return s.names[s.m[y, x]], int(s.s[y, x])
        return None
    def clear(s, mask): s.m[mask] = -1; s.glass[mask] = False
    # -- glass: drawn dark by day, kept in the mask for the lit picture
    def pane(s, x0, y0, x1, y1, style='day'):
        """Window glass: dark blue-green with a pale glint across its top left by day. Marked as glass for the night picture."""
        m = s.rect(x0, y0, x1, y1); s.fill(m, 'water', 2)
        s.fill(m & (s.yy >= y0 + max(2, (y1 - y0) // 2)), 'water', 1)                     # the room behind is darker low down
        g = m & ((s.xx - x0) + (s.yy - y0) <= 1)                                         # a glint in the top left corner
        if (x1 - x0) >= 3 and (y1 - y0) >= 3: s.fill(g, 'ice', 3)
        s.glass[m] = True
        return m
    # -- render
    def index(s, clean=True):
        idx = s.s.copy()
        if clean:
            idx = AK._clean_index(idx, s.m, passes=1)
        return idx
    def render(s, clean=False):
        idx = s.index(clean)
        img = np.zeros((s.h, s.w, 4), np.uint8)
        for mid, ramp in enumerate(s.ramps):
            msk = s.m == mid
            if not msk.any(): continue
            arr = np.array(ramp, np.uint8); img[msk, :3] = arr[np.clip(idx[msk], 0, len(ramp) - 1)]; img[msk, 3] = 255
        return Image.fromarray(img, 'RGBA')
    def lit_image(s, keep=None, rng=None):
        """The night picture: only the glass, in warm lamplight, brighter toward each pane's top left. keep(mask_of_one_window) -> bool
        decides whether that window is lit (a dark room now and then)."""
        from scipy import ndimage
        out = np.zeros((s.h, s.w, 4), np.uint8); lw = PAL.ramp('light_warm'); gd = PAL.ramp('gold'); fi = PAL.ramp('fire')
        lab, n = ndimage.label(s.glass, structure=np.ones((3, 3)))
        boxes = []
        for i in range(1, n + 1):
            mm = lab == i
            if keep is not None and not keep(mm, i): continue
            ys, xs = np.nonzero(mm); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            boxes.append([int(x0), int(y0), int(x1 - x0), int(y1 - y0)])
            for (y, x) in zip(ys, xs):
                u = (x - x0) / max(1, x1 - x0 - 1); v = (y - y0) / max(1, y1 - y0 - 1)
                k = s.glow[y, x]
                if k == 0: k = 3 if (u + v) < 0.5 else (2 if v < 0.62 else 1)
                col = {3: lw[2], 2: lw[1], 1: gd[4], 4: fi[5]}.get(int(k), lw[1])
                out[y, x, :3] = col; out[y, x, 3] = 255
        return Image.fromarray(out, 'RGBA'), boxes


def finish(sc, shadow=None, clean=False, glow_keep=None):
    """Render, outline (1 px selective, growing the sprite by one pixel), a contact shadow at the foot. Returns (day, lit, boxes)."""
    img = sc.render(clean=clean)
    img = AK.outline(img, PAL)
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    lit, boxes = sc.lit_image(keep=glow_keep)
    return img, lit, boxes


# ===================================================================================== walls
def wall_plaster(sc, x0, y0, x1, y1, ramp, st=None, eave=2):
    """A plastered wall facing us: one flat tone, a soft shadow band under the eaves."""
    mid = sc.mat(ramp); n = sc.n(mid); st = (n - 2) if st is None else st
    m = sc.rect(x0, y0, x1, y1); sc.fill(m, ramp, st)
    if eave: sc.shade(m & (sc.yy < y0 + eave), -1)
    return m

def wall_boards(sc, x0, y0, x1, y1, ramp, st=None, board=3, eave=2):
    """Clapboard siding: boards `board` px tall, each with a darker lower lip (two pixels when the board is tall enough)."""
    mid = sc.mat(ramp); n = sc.n(mid); st = (n - 2) if st is None else st
    m = sc.rect(x0, y0, x1, y1); sc.fill(m, ramp, st)
    for y in range(int(y1) - 1, int(y0), -board):
        sc.shade(m & (sc.yy == y), -1)
    if eave: sc.shade(m & (sc.yy < y0 + eave), -1)
    return m

def wall_stone(sc, x0, y0, x1, y1, ramp, st=None, course=6, block=(8, 13), seed=3, eave=2, mortar=False):
    """Coursed stone: blocks of a few widths, each one whole tone (one of three), mortar a step darker between courses."""
    r = random.Random(seed); mid = sc.mat(ramp); n = sc.n(mid); st = (n - 3) if st is None else st
    m = sc.rect(x0, y0, x1, y1); sc.fill(m, ramp, st)
    y = int(y1)
    row = 0
    while y > y0:
        top = max(int(y0), y - course)
        x = int(x0) - (r.randint(0, block[0] // 2) if row % 2 else 0)
        while x < x1:
            bw = r.randint(*block); bx0, bx1 = max(int(x0), x), min(int(x1), x + bw)
            t = (1 if r.random() < 0.5 else -1) if ((bx1 - bx0) >= 3 and r.random() < 0.12) else 0
            if t: sc.shade(m & sc.rect(bx0, top, bx1, y), t)
            if mortar and bx1 < x1 and bx1 - bx0 >= 3: sc.shade(m & sc.rect(bx1 - 1, top + 1, bx1, y), -1)
            x += bw
        if mortar: sc.shade(m & (sc.yy == top), -1)
        y = top; row += 1
    if eave: sc.shade(m & (sc.yy < y0 + eave), -1)
    return m

def wall_brick(sc, x0, y0, x1, y1, ramp='clay', st=None, eave=2, seed=5):
    """Brick: two-pixel courses in two tones laid like bricks (no mortar lines: the bond is in the tones), a few darker headers."""
    r = random.Random(seed); mid = sc.mat(ramp); n = sc.n(mid); st = (n - 3) if st is None else st
    m = sc.rect(x0, y0, x1, y1); sc.fill(m, ramp, st)
    for i, y in enumerate(range(int(y1) - 2, int(y0) - 2, -2)):
        off = 0 if i % 2 == 0 else 3
        for x in range(int(x0) - 6 + off, int(x1), 6):
            if (x // 6 + i) % 2 == 0: sc.shade(m & sc.rect(x, y, x + 3, y + 2), -1)
            if r.random() < 0.04: sc.shade(m & sc.rect(x + 3, y, x + 6, y + 2), 1)
    if eave: sc.shade(m & (sc.yy < y0 + eave), -1)
    return m

def timber(sc, x0, y0, x1, y1, ramp='wood_dark', st=2, posts=(), rails=(), braces=()):
    """Timber framing over a plastered wall: posts (x), rails (y) and braces ((x0, y0, x1, y1)), two pixels thick, lit on top and left."""
    for x in posts:
        sc.box(x, y0, x + 2, y1, ramp, st); sc.vline(x, y0, y1, ramp, st + 1)
    for y in rails:
        sc.box(x0, y, x1, y + 2, ramp, st); sc.hline(x0, x1, y, ramp, st + 1)
    for (a, b, c, d) in braces:
        for (x, y) in AK.line_pts(a, b, c, d): sc.px(x, y, ramp, st); sc.px(x + 1, y, ramp, st)

def plinth(sc, x0, x1, gy, hgt=3, ramp='stone', st=3):
    """The stone footing a wall stands on, its top course lit."""
    sc.box(x0, gy - hgt + 1, x1, gy + 1, ramp, st); sc.hline(x0, x1, gy - hgt + 1, ramp, st + 1)

# ===================================================================================== roofs
def roof_rows(sc, mask, ramp, st, row=5, band=2, seed=7, shade_right=0, tiles=7, x0=None, x1=None, odd=8, marks=True):
    """Tiles or shingles in rows: each row a body of one tone and a `band`-pixel darker lip at its foot (the next row's shadow); a short
    dark mark where two tiles meet, staggered row to row; now and then (one tile in `odd`) a tile a step lighter. Clean clusters, no noise."""
    r = random.Random(seed); sc.fill(mask, ramp, st)
    ys, xs = np.nonzero(mask)
    if not len(ys): return mask
    top, bot = ys.min(), ys.max() + 1; x0 = xs.min() if x0 is None else x0; x1 = xs.max() + 1 if x1 is None else x1
    y = bot; i = 0
    while y > top:
        t0 = max(top, y - row)
        sc.shade(mask & (sc.yy >= y - band) & (sc.yy < y), -1)
        x = x0 + (tiles // 2 if i % 2 else 0) - tiles
        while x < x1:
            if marks and y - band - 2 >= t0: sc.shade(mask & sc.rect(x, y - band - 2, x + 1, y - band), -1)
            if odd and r.randint(1, odd) == 1: sc.shade(mask & sc.rect(x + 1, t0, x + tiles, y - band), 1)
            x += tiles
        y = t0; i += 1
    if shade_right: sc.shade(mask & (sc.xx >= x1 - shade_right), -1)
    return mask

def roof_thatch(sc, mask, ramp='straw', st=2, seed=9, row=7):
    """Thatch: soft layered straw. Each layer's foot is a gently waving edge a step darker (never a ruled line), short combed strands
    in clusters, the whole roof lit like a loaf: lighter up on the left, a step darker down on the right."""
    r = random.Random(seed); sc.fill(mask, ramp, st)
    ys, xs = np.nonzero(mask)
    top, bot = ys.min(), ys.max() + 1; x0, x1 = xs.min(), xs.max() + 1
    y = bot - 4; k = 0
    while y > top + 3:
        for x in range(x0, x1):
            wy = y + (1 if ((x + k * 3) // 4) % 2 else 0)
            sc.shade(mask & sc.rect(x, wy - 2, x + 1, wy), -1)
        for x in range(x0 + 2 + (k % 2) * 4, x1 - 2, 8):                 # combed strands: a few short darker strokes running down the slope
            sc.shade(mask & sc.rect(x, y - 5, x + 1, y - 2), -1)
        y -= row; k += 1
    w = x1 - x0; h = bot - top
    sc.shade(mask & ((sc.xx - x0) + (sc.yy - top) * 1.2 < min(w, h) * 0.55), 1)
    sc.shade(mask & ((sc.xx - x0) > w * 0.78), -1)
    return mask

def roof_slate(sc, mask, ramp='slate', st=3, seed=11, row=4):
    """Slate: small flat slates in close rows, cooler and flatter than tiles."""
    return roof_rows(sc, mask, ramp, st, row=row, band=1, seed=seed, tiles=6)

def ridge_cap(sc, x0, x1, y, ramp, st):
    """The ridge: a two-pixel cap of rounded tiles along the top of a roof."""
    sc.box(x0, y, x1, y + 2, ramp, st); sc.hline(x0, x1, y, ramp, st + 1)

def eave_line(sc, x0, x1, y, ramp='wood_dark', st=1):
    """The fascia board under the eave, and the eave's shadow line."""
    sc.hline(x0, x1, y, ramp, st)

def gable(sc, cx, base_y, half, rise, wall_ramp, st, roof_ramp, rst, trim='wood_dark', board=2):
    """A front-facing gable: a triangle of wall under two roof verges (barge boards) that meet at the top."""
    tri = sc.poly([(cx - half, base_y), (cx, base_y - rise), (cx + half, base_y)])
    sc.fill(tri, wall_ramp, st)
    for k in range(board):                                                # the two verges, `board` px thick, in the roof's colour
        for (x, y) in AK.line_pts(cx - half - 1 - k, base_y + k, cx, base_y - rise - 1 + k):
            sc.px(x, y - k, roof_ramp, rst + (1 if k == 0 else 0))
        for (x, y) in AK.line_pts(cx, base_y - rise - 1 + k, cx + half + 1 + k, base_y + k):
            sc.px(x, y - k, roof_ramp, rst - 1)
    return tri

# ===================================================================================== openings
def window(sc, x, y, w, h, frame='cloth_white', fst=3, mull=True, sill='stone', sst=4, shutters=None, box=None, arch=False, lit_keep=True, cross=True):
    """A window: frame, glass (dark by day, marked for the night picture), a mullion and transom, a sill; shutters and a flower box if asked."""
    sc.box(x - 1, y - 1, x + w + 1, y + h + 1, frame, fst)
    if arch:
        for (dx, dy) in ((-1, -1), (w, -1)): sc.clear(sc.rect(x + dx, y + dy, x + dx + 1, y + dy + 1))
    sc.pane(x, y, x + w, y + h)
    if arch:
        sc.px(x, y, frame, fst); sc.px(x + w - 1, y, frame, fst)
    if mull and w >= 5:
        mx = x + w // 2 - (1 if w % 2 == 0 else 0)
        sc.vline(mx, y, y + h, frame, fst - 1)
        if w % 2 == 0: sc.vline(mx + 1, y, y + h, frame, fst - 1)
    if cross and h >= 7: sc.hline(x, x + w, y + h // 2 - 1, frame, fst - 1)
    if sill: sc.box(x - 2, y + h + 1, x + w + 2, y + h + 2, sill, sst)
    if shutters:
        ramp, st = shutters
        for sx in (x - 4, x + w + 1):
            sc.box(sx, y - 1, sx + 3, y + h + 1, ramp, st); sc.vline(sx + 1, y, y + h, ramp, st - 1)
            sc.hline(sx, sx + 3, y + h // 2 - 1, ramp, st - 1)
    if box:
        flowers_box(sc, x - 2, y + h + 2, w + 4, box)
    return (x, y, w, h)

def flowers_box(sc, x, y, w, colours=('petal_red', 'petal_yellow')):
    """A window box: a wooden trough and a row of flowers over its rim, in clusters (never single pixels)."""
    sc.box(x, y, x + w, y + 3, 'wood', 2); sc.hline(x, x + w, y, 'wood', 3)
    for i, cx in enumerate(range(x + 1, x + w - 1, 3)):
        sc.box(cx, y - 2, cx + 2, y, 'leaf', 3)
        c = colours[i % len(colours)]
        sc.box(cx, y - 3, cx + 2, y - 2, c, 3)
        sc.px(cx, y - 3, c, 4)

def door(sc, x, y, w, h, ramp='wood', st=3, frame='wood_dark', fst=2, step='stone', arch=False, glass=False, knob=True, planks=True, panel=False):
    """A door: a frame, planks or panels in one wood, a knob that catches the light, a stone step in front."""
    sc.box(x - 1, y - 1, x + w + 1, y + h, frame, fst)
    m = sc.rect(x, y, x + w, y + h); sc.fill(m, ramp, st)
    if arch:
        sc.clear(sc.rect(x - 1, y - 1, x, y)); sc.clear(sc.rect(x + w, y - 1, x + w + 1, y))
        sc.px(x, y, frame, fst); sc.px(x + w - 1, y, frame, fst)
    if planks:
        for px in range(x + 2, x + w - 1, 3): sc.vline(px, y + (1 if arch else 0), y + h, ramp, st - 1)
    if panel:
        sc.box(x + 1, y + 2, x + w - 1, y + h // 2 - 1, ramp, st - 1); sc.box(x + 1, y + h // 2 + 1, x + w - 1, y + h - 2, ramp, st - 1)
    if glass:
        sc.pane(x + 2, y + 2, x + w - 2, y + 2 + max(2, h // 4))
    sc.shade(m & (sc.xx >= x + w - 1), -1)
    if knob: sc.px(x + w - 3, y + h // 2 + 1, 'brass', 4)
    if step: sc.box(x - 2, y + h, x + w + 2, y + h + 2, step, 4); sc.hline(x - 2, x + w + 2, y + h + 1, step, 3)
    return (x, y, w, h)

def chimney(sc, x, y_top, w, y_base, ramp='clay', st=3, cap='stone', smoke=None):
    """A chimney stack: a lit left face and a shaded right one, a stone cap with the dark flue mouth seen from above."""
    sc.box(x, y_top, x + w, y_base, ramp, st); sc.box(x + w - 2, y_top, x + w, y_base, ramp, st - 1)
    for yy in range(y_top + 3, y_base, 3): sc.hline(x, x + w, yy, ramp, st - 1)
    sc.box(x - 1, y_top - 2, x + w + 1, y_top + 1, cap, 4); sc.hline(x - 1, x + w + 1, y_top + 1, cap, 2)
    sc.hline(x, x + w, y_top - 2, cap, 5)
    sc.box(x + 1, y_top - 1, x + w - 1, y_top, 'ink', 2)                  # the flue, seen from above
    return (x + w // 2, y_top - 2)

def lantern(sc, x, y, lit=True):
    """A small wall lantern on an iron bracket: its glass lit warm (it is a light source, drawn bright)."""
    sc.px(x - 1, y - 1, 'iron', 2); sc.px(x, y - 1, 'iron', 2)
    sc.box(x - 1, y, x + 2, y + 1, 'iron', 2)
    sc.box(x - 1, y + 1, x + 2, y + 4, 'light_warm', 1); sc.px(x - 1, y + 1, 'light_warm', 2); sc.px(x, y + 1, 'light_warm', 2)
    sc.hline(x - 1, x + 2, y + 4, 'iron', 2)

def hanging_sign(sc, x, y, w, h, board='wood', st=3, icon=None, side=1):
    """A sign hung from an iron bracket off the wall, its picture painted on it."""
    bx = x if side > 0 else x - w
    sc.hline(x - (1 if side > 0 else -1) * 0, x + side * (w // 2 + 2), y - 1, 'iron', 2)
    sc.box(bx, y, bx + w, y + h, board, st); sc.hline(bx, bx + w, y, board, st + 1); sc.hline(bx, bx + w, y + h - 1, board, st - 1)
    if icon: icon(sc, bx + 1, y + 1, w - 2, h - 2)

def awning(sc, x0, x1, y, h=5, a='cloth_red', b='cloth_white', stripe=3):
    """A striped canvas awning seen from the front: stripes, a darker underside lip, a scalloped edge."""
    for x in range(x0, x1):
        ramp = a if ((x - x0) // stripe) % 2 == 0 else b
        sc.vline(x, y, y + h, ramp, 3)
        sc.px(x, y + h - 1, ramp, 2)
        if ((x - x0) % stripe) == stripe // 2: sc.px(x, y + h, ramp, 2)
    sc.hline(x0, x1, y, a, 4)


# ===================================================================================== whole roofs seen from the front (3/4 view)
ROOF_KIND = {        # how each kind of roof covering is laid: rows, lip, joint marks
    'tiles': dict(row=5, band=2, tiles=7, marks=True),
    'slate': dict(row=4, band=2, tiles=6, marks=True),
    'shingle': dict(row=4, band=2, tiles=5, marks=True),
    'moss': dict(row=5, band=2, tiles=7, marks=True),
}
def cover(sc, mask, ramp, st, kind='tiles', seed=1, marks=True):
    """Lay a roof covering over a mask: tiles, slate, shingles or thatch."""
    if kind == 'thatch': return roof_thatch(sc, mask, ramp, st, seed=seed)
    k = dict(ROOF_KIND.get(kind, ROOF_KIND['tiles'])); k['marks'] = k['marks'] and marks
    roof_rows(sc, mask, ramp, st, row=k['row'], band=k['band'], seed=seed, tiles=k['tiles'], odd=0, marks=k['marks'])
    if kind == 'moss':                                                     # a little moss on the old tiles: small cushions along the lips, low on the slope
        r = random.Random(seed + 5); ys, xs = np.nonzero(mask)
        for _ in range(max(2, int(mask.sum()) // 420)):
            cx = r.randint(xs.min() + 4, xs.max() - 6); cy = r.randint((ys.min() + 2 * ys.max()) // 3, ys.max() - 2)
            cy -= (cy - ys.max()) % 5
            sc.fill(mask & sc.rect(cx, cy - 1, cx + r.randint(4, 6), cy + 1), 'leaf_dark', 4)
    return mask

def roof_front(sc, ex0, ex1, ey, rtop, ramp, st, kind='tiles', shape='hip', inset=None, seed=1, ridge=True, fascia='wood_dark'):
    """A roof over a wall that faces us: its eave along row ey, its ridge at rtop. shape 'hip' (a sloped end each side, lit on the left,
    shaded on the right), 'gable' (straight ends with barge boards) or 'half' (a gable clipped at the top). Returns the roof's mask."""
    H = ey - rtop; inset = (H // 3 if shape == 'hip' else 4) if inset is None else inset
    if shape == 'hip':
        b = max(3, inset // 2)                                             # how far in from the eave the front slope starts at each end
        front = sc.poly([(ex0 + inset, rtop), (ex1 - inset, rtop), (ex1 - b, ey + 1), (ex0 + b, ey + 1)])
        left = sc.poly([(ex0, ey + 1), (ex0 + inset, rtop), (ex0 + b + 1, ey + 1)]) & ~front
        right = sc.poly([(ex1 - b - 1, ey + 1), (ex1 - inset, rtop), (ex1, ey + 1)]) & ~front
        cover(sc, front, ramp, st, kind, seed)
        cover(sc, left, ramp, st + 1, kind, seed + 1, marks=False); cover(sc, right, ramp, st - 2 if st > 2 else 1, kind, seed + 2, marks=False)
        if ridge and kind != 'thatch': ridge_cap(sc, ex0 + inset, ex1 - inset, rtop, ramp, st + 1)
        allm = front | left | right
    elif shape == 'half':
        front = sc.poly([(ex0 + inset, rtop), (ex1 - inset, rtop), (ex1, rtop + inset), (ex1, ey + 1), (ex0, ey + 1), (ex0, rtop + inset)])
        cover(sc, front, ramp, st, kind, seed)
        sc.shade(front & sc.poly([(ex0, rtop), (ex0 + inset, rtop), (ex0, rtop + inset)]), 1)
        sc.shade(front & (sc.xx >= ex1 - 3), -1)
        if ridge and kind != 'thatch': ridge_cap(sc, ex0 + inset, ex1 - inset, rtop, ramp, st + 1)
        allm = front
    else:
        front = sc.rect(ex0, rtop, ex1, ey + 1)
        cover(sc, front, ramp, st, kind, seed)
        sc.box(ex0, rtop, ex0 + 2, ey + 1, fascia, 2); sc.box(ex1 - 2, rtop, ex1, ey + 1, fascia, 1)      # barge boards
        if ridge and kind != 'thatch': ridge_cap(sc, ex0 + 2, ex1 - 2, rtop, ramp, st + 1)
        allm = front
    if kind == 'thatch':                                                   # thatch: rounded top corners, a thick eave lip that droops at the ends
        for (cx_, sgn) in ((ex0 + (inset if shape == 'hip' else 0), 1), (ex1 - (inset if shape == 'hip' else 0), -1)):
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (2, 0)):
                sc.clear(sc.rect(cx_ + sgn * dx - (1 if sgn < 0 else 0), rtop + dy, cx_ + sgn * dx + (1 if sgn > 0 else 0), rtop + dy + 1) & allm)
        lip = sc.rect(ex0, ey - 2, ex1, ey + 2) & (sc.m >= 0)
        sc.fill(sc.rect(ex0 - 1, ey - 1, ex1 + 1, ey + 2), ramp, max(1, st - 1)); sc.fill(sc.rect(ex0, ey - 2, ex1, ey - 1), ramp, st)
        for x in range(ex0, ex1, 4): sc.px(x + 1, ey + 2, ramp, max(1, st - 1)); sc.px(x + 2, ey + 2, ramp, max(1, st - 1))
    else:
        sc.box(ex0, ey + 1, ex1, ey + 3, fascia, 2)                       # the fascia board along the eave
    return allm

def dormer(sc, cx, base_y, w, h, roof_ramp, rst, wall_ramp, wst, trim='cloth_white', tst=3, kind='tiles'):
    """A dormer window standing out of the roof: a small front wall with its window, a gable roof over it that overhangs a pixel,
    lit on its left slope and shaded on its right, and the cheek on its right side in shade."""
    x0 = cx - w // 2; x1 = x0 + w; rise = w // 2 + 1; top = base_y - h
    sc.box(x0, top, x1, base_y, wall_ramp, wst); sc.box(x1 - 1, top, x1, base_y, wall_ramp, max(1, wst - 1))
    ww = w - 4; window(sc, x0 + 2, top + 3, ww, h - 5, frame=trim, fst=tst, sill=None, mull=ww >= 5, cross=False)
    tri = sc.poly([(x0 - 2, top + 1), (cx, top - rise), (x1 + 2, top + 1)])
    sc.fill(tri & (sc.xx < cx), roof_ramp, min(rst + 1, sc.n(sc.mat(roof_ramp)) - 1)); sc.fill(tri & (sc.xx >= cx), roof_ramp, max(1, rst - 1))
    for (x, y) in AK.line_pts(x0 - 2, top + 1, cx, top - rise): sc.px(x, y, roof_ramp, min(rst + 2, sc.n(sc.mat(roof_ramp)) - 1))
    for (x, y) in AK.line_pts(cx, top - rise, x1 + 2, top + 1): sc.px(x, y, roof_ramp, max(1, rst - 2))
    sc.hline(x0 - 1, x1 + 1, top + 1, 'wood_dark', 1)
    return (x0 - 2, top - rise, x1 + 2, base_y)

def cross_gable(sc, cx, wall_top, half, rise, roof_top, wall_ramp, wst, roof_ramp, rst, kind='tiles', barge='wood_dark'):
    """A gable facing us that rises out of the main roof (over a bay or the door): its triangle of wall, barge boards, and its own roof
    running back to the main ridge (lit on the left of its ridge, shaded on the right)."""
    apex = wall_top - rise
    back = sc.poly([(cx - half - 1, wall_top), (cx - 2, roof_top), (cx + 2, roof_top), (cx + half + 1, wall_top)])
    cover(sc, back & (sc.xx < cx), roof_ramp, rst + 1, kind, seed=cx, marks=False); cover(sc, back & (sc.xx >= cx), roof_ramp, rst - 1, kind, seed=cx + 1, marks=False)
    sc.vline(cx, roof_top, apex, roof_ramp, rst + 1)
    tri = sc.poly([(cx - half, wall_top + 1), (cx, apex), (cx + half, wall_top + 1)])
    sc.fill(tri, wall_ramp, wst)
    for k in (0, 1):
        for (x, y) in AK.line_pts(cx - half - 1, wall_top + 1 - k, cx, apex - 1 - k): sc.px(x, y, barge, 2 + (1 - k))
        for (x, y) in AK.line_pts(cx, apex - 1 - k, cx + half + 1, wall_top + 1 - k): sc.px(x, y, barge, 1 + (1 - k))
    return tri

# ===================================================================================== turned walls (houses end-on to a lane)
class Turned:
    """A wall turned toward a lane, seen from the street to its south: it runs back (up the screen) half a pixel for every pixel it runs
    along. u runs along the wall from its near corner, v up it. side +1: the wall is on the house's right (it runs back to the right)."""
    K = 0.5
    def __init__(s, sc, x0, gy, length, height, side=1):
        s.sc = sc; s.x0 = x0; s.gy = gy; s.L = length; s.H = height; s.side = side
    def lift(s, u): return int(math.floor(u * s.K + 0.5))
    def X(s, u): return s.x0 + s.side * u
    def Y(s, u, v): return s.gy - v - s.lift(u)
    def area(s, u0, v0, u1, v1):
        m = np.zeros((s.sc.h, s.sc.w), bool)
        for u in range(int(u0), int(u1)):
            x = s.X(u)
            if not (0 <= x < s.sc.w): continue
            ya, yb = s.Y(u, v1 - 1), s.Y(u, v0)
            m[max(0, ya):max(0, yb + 1), x] = True
        return m
    def put(s, u, v, ramp, st): s.sc.px(s.X(u), s.Y(u, v), ramp, st)
    def box(s, u0, v0, u1, v1, ramp, st): return s.sc.fill(s.area(u0, v0, u1, v1), ramp, st)
    def window(s, u, v, w, h, trim='cloth_white', tst=3, sill='stone'):
        s.box(u - 1, v - 1, u + w + 1, v + h + 1, trim, tst)
        m = s.area(u, v, u + w, v + h); s.sc.fill(m, 'water', 2); s.sc.fill(m & s.area(u, v, u + w, v + h // 2), 'water', 1)
        s.sc.glass[m] = True
        if sill: s.box(u - 1, v - 2, u + w + 1, v - 1, sill, 4)
    def door(s, u, w, h, ramp='wood', st=3, frame='wood_dark', fst=2, hood=None):
        """A door in the turned wall, a stone step down to the lane, and (if hood is a ramp) a little roof over it on two brackets."""
        s.box(u - 1, 0, u + w + 1, h + 1, frame, fst); s.box(u, 0, u + w, h, ramp, st)
        s.box(u + w - 1, 0, u + w, h, ramp, st - 1)
        s.put(u + 1 if s.side < 0 else u + w - 2, h // 2, 'brass', 4)
        for k in range(w + 4):                                            # the step: a slab sticking out toward the lane
            x = s.X(u - 2 + k); y = s.Y(u - 2 + k, 0)
            s.sc.px(x, y + 1, 'stone', 4); s.sc.px(x, y + 2, 'stone', 3)
        if hood:
            for k in range(-2, w + 3):
                x = s.X(u + k); y = s.Y(u + k, h + 3)
                s.sc.px(x, y, hood, 4); s.sc.px(x, y + 1, hood, 3); s.sc.px(x, y + 2, 'wood_dark', 1)


# ===================================================================================== ornament for the grander buildings
def cornice(sc, x0, x1, y, ramp='stone', st=4):
    """A moulded cornice: a lit top course over a shadowed one, a row of small blocks (dentils) under it."""
    sc.box(x0 - 1, y, x1 + 1, y + 2, ramp, st); sc.box(x0, y + 2, x1, y + 3, ramp, st - 2)
    for x in range(x0 + 1, x1 - 1, 4): sc.box(x, y + 3, x + 2, y + 4, ramp, st - 1)

def quoins(sc, x, y0, y1, ramp='stone', st=4, w=4):
    """Corner stones: long and short blocks in turn up a corner, lit a step above the wall."""
    for k, y in enumerate(range(y1, y0, -5)):
        ww = w if k % 2 == 0 else w - 2
        sc.box(x, max(y0, y - 4), x + ww, y, ramp, st); sc.hline(x, x + ww, max(y0, y - 4), ramp, st + 1 if st + 1 < sc.n(sc.mat(ramp)) else st)

def round_window(sc, cx, cy, r, frame='cloth_white', fst=4):
    """A round window (an oculus): a ring of frame, glass, a cross of glazing bars."""
    ring = sc.ell(cx, cy, r + 1, r + 1); sc.fill(ring, frame, fst)
    gl = sc.ell(cx, cy, r - 0.4, r - 0.4); sc.fill(gl, 'water', 2); sc.fill(gl & (sc.yy >= cy), 'water', 1); sc.glass[gl] = True
    sc.vline(int(cx), int(cy - r), int(cy + r) + 1, frame, fst - 1); sc.hline(int(cx - r), int(cx + r) + 1, int(cy), frame, fst - 1)

def clock(sc, cx, cy, r=5, frame='gold'):
    """A clock face: a gilt ring, a pale face, two hands at ten to two."""
    sc.fill(sc.ell(cx, cy, r + 1, r + 1), frame, 3); sc.fill(sc.ell(cx, cy, r, r), 'ui_paper', 4)
    sc.line(cx, cy, cx - 2, cy - 3, 'ink', 2); sc.line(cx, cy, cx + 3, cy - 1, 'ink', 2); sc.px(cx, cy, frame, 4)

def flag(sc, x, y, cloth='cloth_red', h=14):
    """A flag on a pole: the pole lit on its left, the cloth flying to the right with a fold."""
    sc.vline(x, y, y + h, 'wood_dark', 3); sc.px(x, y - 1, 'gold', 4)
    sc.box(x + 1, y + 1, x + 8, y + 6, cloth, 3); sc.box(x + 4, y + 1, x + 6, y + 6, cloth, 2); sc.hline(x + 1, x + 8, y + 1, cloth, 4)

def oriel(sc, cx, y_top, w, h, wall='wood_dark', roof='slate', rst=3, trim='cloth_white'):
    """A bay window standing out from the upper floor on corbels: three lights under its own little roof."""
    x0 = cx - w // 2; x1 = x0 + w
    sc.box(x0, y_top, x1, y_top + h, trim, 3)
    n = 3; pw = (w - 2 - (n - 1)) // n
    for k in range(n): sc.pane(x0 + 1 + k * (pw + 1), y_top + 2, x0 + 1 + k * (pw + 1) + pw, y_top + h - 2)
    sc.shade(sc.rect(x1 - 3, y_top, x1, y_top + h), -1)
    sc.box(x0 - 2, y_top - 3, x1 + 2, y_top, roof, rst); sc.hline(x0 - 2, x1 + 2, y_top - 3, roof, rst + 1)
    sc.box(x0 + 1, y_top + h, x1 - 1, y_top + h + 2, wall, 2); sc.box(x0 + 3, y_top + h + 2, x1 - 3, y_top + h + 4, wall, 2)

def mansard(sc, x0, x1, y_base, h, ramp='slate', st=3, kind='slate', seed=1, windows=2, trim='cloth_white'):
    """A mansard roof seen from the front: a steep lower slope with dormer windows in it, a flatter crown above."""
    low = sc.poly([(x0, y_base), (x0 + 3, y_base - h + 5), (x1 - 3, y_base - h + 5), (x1, y_base)]); cover(sc, low, ramp, st, kind, seed)
    crown = sc.rect(x0 + 3, y_base - h, x1 - 3, y_base - h + 5); sc.fill(crown, ramp, st + 1); sc.hline(x0 + 3, x1 - 3, y_base - h, ramp, min(st + 2, sc.n(sc.mat(ramp)) - 1))
    sc.box(x0 - 1, y_base, x1 + 1, y_base + 2, 'stone', 4)
    for k in range(windows):
        cx = x0 + (x1 - x0) * (k + 1) // (windows + 1)
        sc.box(cx - 4, y_base - h + 8, cx + 4, y_base - 1, trim, 3); sc.pane(cx - 2, y_base - h + 10, cx + 2, y_base - 2)
        sc.box(cx - 5, y_base - h + 6, cx + 5, y_base - h + 8, trim, 4)
