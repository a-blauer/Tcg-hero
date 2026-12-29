# 0.92.0 (cardsframe): the card frames, the card backs, the blank card and the small (40 x 52) frames.
# Writes assets/ui/cards.png (every full frame: 6 kinds x 5 rarities of 136 x 226, plus the blank card), assets/ui/card_thumbs.png
# (the same 30 at 40 x 52: thumb()) and assets/ui/card_backs.png (the eight back colours, 136 x 226 and 40 x 52). Only these three files.
# The layout here is the one the code draws its words and numbers into (src/card_view.gd, src/spell_face.gd, src/card_thumb.gd):
#   name plate y 4-21 with the spirit coin at (16, 13); the picture window (6, 24) 124 x 100 (Epic creatures (1, 22) 134 x 104, Mythic
#   creatures the whole face; field cards (1, 24) 134 x 100); the ribbon y 121-135 between the attack (15, 126) and health (121, 126) gems
#   on creatures, y 125-137 under the window on the other kinds; the text box (6, 141)-(129, 204); the foot y 205-221.
# Rarity: Common plain; Uncommon green enamel caps on the window's corners and a green rule under the name; Rare silver studs and a
# silver-edged name plate; Epic a gilt line inside the border and violet enamel on the name plate's end; Mythic a gold border with leaf
# curls and the face laid over the picture on dark translucent plates. Kind: colour, window shape and the ribbon's word together
# (spell: an arched top; utility: a double rule; trap: a row of teeth along the bottom; gear: a shallow shield point; field: full width).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

W, H = 136, 226
TW, TH = 40, 52
KINDS = ['creature', 'spell', 'utility', 'trap', 'gear', 'field']
RAR = ['rarity_common', 'rarity_uncommon', 'rarity_rare', 'rarity_epic', 'rarity_mythic']
INK0, INK1, INK2, INK3 = C('ink', 0), C('ink', 1), C('ink', 2), C('ink', 3)
PAPER = [C('ui_paper', i) for i in range(5)]

def band_of(kind, v):
    """(dark, shade, body, light) of the border: a creature's rarity, or the kind's own colour."""
    if kind == 'creature': r = RAR[v]; return (C(r, 0), C(r, 1), C(r, 2), C(r, 3))
    return {'spell': (C('magic_violet', 0), C('magic_violet', 0), C('magic_violet', 1), C('magic_violet', 2)),
            'utility': (C('cloth_teal', 0), C('magic_teal', 0), C('magic_teal', 1), C('magic_teal', 2)),
            'trap': (C('rust', 0), C('rust', 1), C('rust', 2), C('rust', 3)),
            'gear': (C('cloth_navy', 1), C('cloth_navy', 2), C('cloth_navy', 3), C('cloth_navy', 4)),
            'field': (C('grass_steppe', 0), C('grass_steppe', 1), C('grass_steppe', 3), C('grass_steppe', 5))}[kind]
GOLD = (C('gold', 0), C('gold', 1), C('gold', 3), C('gold', 4))

def silhouette(w, h, r=2):
    m = np.ones((h, w), bool)
    for (cx, cy, sx, sy) in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
        for i in range(r):
            for j in range(r - i):
                m[cy + sy * j, cx + sx * i] = False
    return m

def bevel_band(a, inner, outer_m, band):
    """The border: the ring between the silhouette's outline and `inner` (a box x0, y0, x1, y1). A raised rim lit from the top left."""
    dark, shade, body, light = band
    h, w = a.shape[:2]; x0, y0, x1, y1 = inner
    ring = outer_m.copy(); ring[y0:y1, x0:x1] = False
    a[ring] = body
    yy, xx = np.mgrid[0:h, 0:w]
    out_edge = ring & inner_edge(outer_m)                            # where the band meets the outline: lit on top and left
    a[out_edge & ((yy <= 1) | (xx <= 1))] = light
    a[out_edge & ((yy >= h - 2) | (xx >= w - 2))] = shade
    a[ring & (yy == y0 - 1) & (xx >= x0 - 1) & (xx <= x1)] = shade   # the inner lip of the top band faces down: in shade
    a[ring & (xx == x0 - 1) & (yy >= y0 - 1) & (yy <= y1)] = shade
    a[ring & (yy == y1) & (xx >= x0 - 1) & (xx <= x1)] = light       # the inner lips of the bottom and right bands face up and left: lit
    a[ring & (xx == x1) & (yy >= y0) & (yy <= y1)] = light
    a[inner_edge(outer_m)] = INK0

def octagon(w, h, cx, cy, r):
    pts = [(cx + math.cos(math.radians(22.5 + 45 * k)) * (r + 0.5), cy + math.sin(math.radians(22.5 + 45 * k)) * (r + 0.5)) for k in range(8)]
    return poly_mask(w, h, pts)

def gem(a, cx, cy, r, ramp, metal=None):
    """A cut stone (the attack and health sockets): a dark rim, a lit table, facets lit by the top-left light. From Rare up it sits in a
    ring of its rarity's metal (silver, then gold)."""
    h, w = a.shape[:2]; m = octagon(w, h, cx, cy, r); a[edge_of(m)] = INK0
    if metal:
        ring = m & ~octagon(w, h, cx, cy, r - 1); a[ring] = C(metal, 2)
        tl, br = lit_edges(m); a[ring & tl] = C(metal, -1); a[ring & br] = C(metal, 1)
        m = octagon(w, h, cx, cy, r - 1); a[inner_edge(m)] = INK1; m = octagon(w, h, cx, cy, r - 2); r = r - 1
    rr = PAL.ramp(ramp); n = len(rr)
    a[m] = C(ramp, max(1, n // 2 - 1))
    yy, xx = np.mgrid[0:h, 0:w]; d = (xx - cx) + (yy - cy)
    a[m & (d < -r * 0.55)] = C(ramp, min(n - 1, n // 2))             # the facets toward the light
    a[m & (d > r * 0.55)] = C(ramp, max(1, n // 2 - 2))              # and away from it
    tab = octagon(w, h, cx, cy, r - 4); a[tab] = C(ramp, max(1, n // 2 - 1))
    tl, br = lit_edges(tab); a[tl] = C(ramp, min(n - 1, n // 2 + 1)); a[br] = C(ramp, max(0, n // 2 - 2))
    px(a, cx - r + 3, cy - 3, C(ramp, n - 1)); px(a, cx - r + 4, cy - 4, C(ramp, n - 1))   # a glint on the lit facet
    return m

def stud(a, cx, cy, ramp='silver'):
    h, w = a.shape[:2]; m = disc_mask(w, h, cx, cy, 2.2); a[edge_of(m)] = INK0
    a[m] = C(ramp, 2); px(a, cx - 1, cy - 1, C(ramp, -1)); px(a, cx, cy - 1, C(ramp, 3)); px(a, cx - 1, cy, C(ramp, 3))
    px(a, cx + 1, cy + 1, C(ramp, 1)); px(a, cx + 1, cy, C(ramp, 1)); px(a, cx, cy + 1, C(ramp, 1))

def enamel_cap(a, x, y, sx, sy, ramp):
    """An L-shaped enamel cap on a window corner (x, y): arms 7 px long, 2 px thick, pointing along +sx and +sy."""
    m = np.zeros(a.shape[:2], bool)
    for i in range(7):
        for t in range(2):
            m[y + sy * t, x + sx * i] = True; m[y + sy * i, x + sx * t] = True
    a[edge_of(m)] = INK0; a[m] = C(ramp, 2)
    for i in range(7):                                               # the lit side of each arm
        px(a, x + sx * i, y + (0 if sy > 0 else sy), C(ramp, 3)); px(a, x + (0 if sx > 0 else sx), y + sy * i, C(ramp, 3))

def scroll(a, x, y, sx, sy, cols, size=7.0, turns=1.35, tail=6):
    """A gold scroll for the Mythic border and the card back: a tendril from (x, y) running along (sx, sy) that curls in on itself,
    2 px thick, lit on its top-left side, outlined in ink, with a small leaf where it leaves the corner. Clean line work, no glyphs."""
    dark, mid, body, light = cols
    h, w = a.shape[:2]
    cx, cy = x + sx * (tail + size), y + sy * (tail + size * 0.9)
    pts = [(x, y), (x + sx * tail * 0.6, y + sy * tail * 0.6)]
    for i in range(1, 15):
        t = i / 14.0; ang = math.atan2(-sy, -sx) + sx * sy * t * turns * 2 * math.pi; r = size * (1.0 - 0.72 * t)
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    line_ = curve_pts(pts)
    m = np.zeros((h, w), bool)
    for (u, v) in line_:
        for (du, dv) in ((0, 0), (1, 0), (0, 1)):
            if 0 <= u + du < w and 0 <= v + dv < h: m[v + dv, u + du] = True
    a[edge_of(m) & (a[..., 3] == 0) | edge_of(m) & ~m] = INK0
    a[m] = body
    tl, br = lit_edges(m); a[tl] = light; a[br & ~tl] = mid
    return m

def sprig(a, x, y, sx, sy, cols):
    """A gold leaf spray for the Mythic frame's corners: a curved stem from the corner with three leaves along it. Clean line work."""
    dark, mid, body, light = cols; h, w = a.shape[:2]; m = np.zeros((h, w), bool); lit = np.zeros((h, w), bool)
    stem = [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (5, 3), (6, 3), (7, 3), (8, 4), (9, 4), (10, 4), (11, 4)]
    for (u, v) in stem:
        if 0 <= x + sx * u < w and 0 <= y + sy * v < h: m[y + sy * v, x + sx * u] = True
    for (cu, cv, ru, rv) in ((4, 5.5, 2.2, 1.3), (8, 1.6, 2.2, 1.2), (12, 5.2, 2.4, 1.3)):     # leaves either side of the stem
        e = ell_mask(w, h, x + sx * cu, y + sy * cv, ru, rv); m |= e
        lit |= e & ell_mask(w, h, x + sx * cu - 0.8, y + sy * cv - 0.6, ru * 0.6, rv * 0.5)
    a[edge_of(m) & ~m] = INK0
    a[m] = body; a[lit] = light
    tl, br = lit_edges(m); a[br & m & ~lit] = mid
    return m

def curl(a, x, y, sx, sy, cols):
    """A leaf curl ornament for the Mythic border, its root at (x, y), growing along (sx, sy): clean line work, no glyphs."""
    dark, mid, body, light = cols
    pts = [(0, 0), (1, 0), (2, 0), (3, 1), (4, 2), (4, 3), (3, 4), (2, 4), (1, 3), (2, 2)]           # a spiral
    leaf = [(5, 0), (6, 0), (6, 1), (7, 1), (5, 1)]                                                 # a small leaf off it
    for (u, v) in pts + leaf:
        px(a, x + sx * u, y + sy * v, body)
    for (u, v) in pts[:4] + leaf[:2]: px(a, x + sx * u, y + sy * v - (1 if sy > 0 else -1), light)
    m = np.zeros(a.shape[:2], bool)
    for (u, v) in pts + leaf:
        xx, yy = x + sx * u, y + sy * v
        if 0 <= xx < a.shape[1] and 0 <= yy < a.shape[0]: m[yy, xx] = True
    e = edge_of(m)
    a[e & (a[..., 3] == 0)] = INK0

# ---------------------------------------------------------------- one full frame
def window_mask(kind, v):
    """Where the picture shows (transparent in the frame)."""
    m = np.zeros((H, W), bool)
    if kind == 'creature':
        if v >= 4: m[1:225, 1:135] = True
        elif v == 3: m[22:126, 1:135] = True
        else: m[24:124, 6:130] = True
        return m
    if kind == 'field': m[24:124, 1:135] = True; return m
    m[24:124, 6:130] = True
    yy, xx = np.mgrid[0:H, 0:W]
    if kind == 'spell':                                              # a shallow arch: 10 px higher in the middle than at the sides
        s, half = 10.0, 62.0; R = (half * half + s * s) / (2 * s); top = 24 + s - (np.sqrt(np.clip(R * R - (xx - 67.5) ** 2, 0, None)) - (R - s))
        m &= yy >= np.round(top)
    elif kind == 'trap':                                             # a row of teeth along the bottom
        tooth = 4 - np.abs(((xx - 6) % 8) - 4); m &= yy <= 123 - tooth
    elif kind == 'gear':                                             # the bottom closes in a shallow shield point
        m &= yy <= np.round(113 + 10 * (1 - np.abs(xx - 67.5) / 62.0))
    return m

def frame(kind, v):
    a = new(W, H); sil = silhouette(W, H); a[sil] = PAPER[2]
    band = band_of(kind, v); full = kind == 'creature' and v >= 4; ext = kind == 'creature' and v == 3
    if v >= 4: band = GOLD
    bevel_band(a, (5, 4, 131, 222), sil, band)
    win = window_mask(kind, v)
    # ---- the name plate: paper on creatures, the kind's own colour on the others
    if kind == 'creature':
        rect(a, 5, 4, 131, 21, PAPER[4]); rect(a, 5, 21, 131, 22, PAPER[1])
        if v == 1: rect(a, 6, 22, 130, 23, C('rarity_uncommon', 2))
        if v == 2:                                                   # a silver edge
            rect(a, 5, 4, 131, 5, C('silver', 3)); rect(a, 5, 21, 131, 22, C('silver', 1)); rect(a, 5, 20, 131, 21, C('silver', 2))
        if v == 3:                                                   # violet enamel on the plate's far end, held by a gold pin
            rect(a, 119, 4, 131, 21, C('rarity_epic', 1)); rect(a, 119, 4, 131, 5, C('rarity_epic', 2)); rect(a, 118, 4, 119, 21, INK1)
            rect(a, 120, 20, 131, 21, C('rarity_epic', 0)); stud(a, 125, 12, 'gold')
            rect(a, 5, 21, 131, 22, C('gold', 2))
    else:
        d, sh, bo, li = band_of(kind, v)
        rect(a, 5, 4, 131, 21, sh); rect(a, 5, 4, 131, 5, bo); rect(a, 5, 21, 131, 22, d)
        if v == 3: rect(a, 119, 4, 131, 21, C('rarity_epic', 1)); rect(a, 118, 4, 119, 21, INK1); stud(a, 125, 12, 'gold')
    # ---- the window, its rule and its shape
    a[win] = (0, 0, 0, 0)
    rule = INK1 if v < 2 else (C(RAR[v], 0) if kind == 'creature' and v < 4 else INK1)
    e = edge_of(win) & sil
    a[e] = rule
    if ext:                                                          # extended art: a gilt line along the picture's top and bottom
        rect(a, 1, 21, 135, 22, C('gold', 2)); rect(a, 1, 126, 135, 127, C('gold', 1))
    if kind == 'utility':                                            # the double rule of a framed print
        inner = win.copy(); inner[24:26, :] = False; inner[122:124, :] = False; inner[:, 6:8] = False; inner[:, 128:130] = False
        a[inner_edge(inner)] = C('magic_teal', 3)
    if kind in ('trap', 'gear', 'spell'):                            # the frame below the teeth or the point, above the arch: the kind's colour
        d, sh, bo, li = band_of(kind, v)
        yy, xx = np.mgrid[0:H, 0:W]; box = (xx >= 6) & (xx < 130) & (yy >= 24) & (yy < 124)
        rest = box & ~win & ~e
        a[rest] = sh
        tl, br = lit_edges(rest); a[tl & rest] = bo
    # ---- rarity ornaments
    if v == 1 or (v >= 2 and kind != 'creature' and v < 4):
        wx0, wy0, wx1, wy1 = (6, 24, 129, 123) if kind != 'field' else (1, 24, 134, 123)
        if kind == 'creature' or v == 1:
            for (x, y, sx, sy) in ((wx0, wy0, 1, 1), (wx1, wy0, -1, 1), (wx0, wy1, 1, -1), (wx1, wy1, -1, -1)):
                if kind == 'spell' and sy > 0: y = 34
                if kind in ('trap', 'gear') and sy < 0: y = 113 if kind == 'gear' else 119
                enamel_cap(a, x, y, sx, sy, 'rarity_uncommon' if v == 1 else RAR[v])
    if v >= 2 and v < 4:
        for (x, y) in ((3, 3), (132, 3), (3, 222), (132, 222)): stud(a, x, y, 'silver' if v == 2 else 'gold')
    if v == 3:                                                       # a gilt line inside the border
        yy, xx = np.mgrid[0:H, 0:W]
        g = sil & ~win & (((xx == 5) | (xx == 130)) & (yy >= 4) & (yy <= 221) | ((yy == 4) | (yy == 221)) & (xx >= 5) & (xx <= 130))
        a[g & (a[..., 3] > 0) & ~(((xx > 6) & (xx < 129)) & (yy > 4) & (yy < 221))] = C('gold', 3)
        for (x, y) in ((3, 3), (132, 3), (3, 222), (132, 222)): stud(a, x, y, 'gold')
    # ---- under the picture: the ribbon and the gems (creatures), or the ribbon (the others)
    if kind == 'creature':
        r = RAR[v]
        rect(a, 20, 121, 116, 136, INK0); rect(a, 21, 122, 115, 135, C(r, 0) if v != 0 else C('rarity_common', 0)); rect(a, 21, 122, 115, 123, C(r, 1))
        if v >= 3: rect(a, 21, 134, 115, 135, C('gold', 1))
        metal = None if v < 2 else ('silver' if v == 2 else 'gold')
        gem(a, 15, 126, 11, 'fire', metal); gem(a, 120, 126, 11, 'berry', metal)
    else:
        d, sh, bo, li = band_of(kind, v)
        rect(a, 5, 125, 131, 138, INK0); rect(a, 6, 126, 130, 137, d); rect(a, 6, 126, 130, 127, sh)
    # ---- the text box
    rect(a, 6, 141, 130, 205, INK2); rect(a, 7, 142, 129, 204, PAPER[4]); rect(a, 7, 142, 129, 143, (255, 251, 240, 255) if False else PAPER[4])
    rect(a, 7, 203, 129, 204, PAPER[3])
    if v >= 2 and kind == 'creature' and v < 4: rect(a, 6, 141, 130, 142, C(RAR[v], 1))
    # ---- Mythic: the face goes over the picture on dark translucent plates, framed in gold
    if full:
        f = new(W, H); f[sil] = (0, 0, 0, 0)
        bevel_band(f, (4, 4, 132, 222), sil, GOLD)
        for (x, y, sx, sy) in ((6, 23, 1, 1), (129, 23, -1, 1)): sprig(f, x, y, sx, sy, GOLD)
        plate = (0x14, 0x10, 0x19, 158)
        rect(f, 5, 5, 131, 21, plate); rect(f, 5, 21, 131, 22, C('gold', 3)); rect(f, 5, 4, 131, 5, C('gold', 1))
        rect(f, 20, 121, 116, 136, INK0); rect(f, 21, 122, 115, 135, C('rarity_mythic', 0)); rect(f, 21, 122, 115, 123, C('rarity_mythic', 1)); rect(f, 21, 134, 115, 135, C('gold', 1))
        rect(f, 6, 141, 130, 205, C('gold', 2)); rect(f, 7, 142, 129, 204, (0x14, 0x10, 0x19, 176))
        rect(f, 5, 206, 131, 221, (0x14, 0x10, 0x19, 128)); rect(f, 5, 205, 131, 206, C('gold', 1))
        gem(f, 15, 126, 11, 'fire', 'gold'); gem(f, 120, 126, 11, 'berry', 'gold')
        for (x, y) in ((3, 3), (132, 3), (3, 222), (132, 222)): stud(f, x, y, 'gold')
        a = f
    coin(a)
    return a

def coin(a):
    """The spirit coin on the name plate's left end: the game's spirit blue, a gold rim."""
    m = ball(a, 16, 13, 8.2, 'magic_blue', steps=[0.42, 0.62, 0.8, 0.93])
    h, w = a.shape[:2]; ring = disc_mask(w, h, 16, 13, 9.4) & ~m
    a[ring] = C('gold', 2); a[ring & (np.mgrid[0:h, 0:w][0] + np.mgrid[0:h, 0:w][1] < 16 + 13 - 2)] = C('gold', 4)
    a[edge_of(disc_mask(w, h, 16, 13, 9.4))] = INK0
    inner = disc_mask(w, h, 16, 13, 6.6); a[edge_of(inner) & m] = C('magic_blue', 1)

def blank():
    """The blank card the imbuing screen fills: the Common frame with nothing printed, the window plain paper with a faint mark."""
    a = frame('creature', 0)
    rect(a, 6, 24, 130, 124, PAPER[3]); rect(a, 6, 24, 130, 25, PAPER[2]); rect(a, 6, 24, 7, 124, PAPER[2])
    for (x, y) in ((16, 13),):                                       # the coin unprinted: paper with a faint ring
        m = disc_mask(W, H, x, y, 9.4); a[m] = PAPER[3]; a[edge_of(m)] = PAPER[1]
    rect(a, 20, 121, 116, 136, PAPER[1]); rect(a, 21, 122, 115, 135, PAPER[3])
    for cx in (15, 120):
        m = octagon(W, H, cx, 126, 11); a[m] = PAPER[3]; a[edge_of(m)] = PAPER[1]
    rect(a, 6, 141, 130, 205, PAPER[1]); rect(a, 7, 142, 129, 204, PAPER[4])
    # a faint watermark: an empty medallion in the middle of the window, for the essence to settle into
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt((xx - 67.5) ** 2 + (yy - 73.5) ** 2)
    a[(d >= 15) & (d < 16.2)] = PAPER[2]; a[(d >= 11) & (d < 12)] = PAPER[2]
    return a

# ---------------------------------------------------------------- the small frames (40 x 52)
def gem_small(a, cx, cy, r, ramp, metal=None):
    """The attack and health stones, thirteen pixels across: a dark rim, a facet lit from the top left, one in shade, a glint."""
    h, w = a.shape[:2]; m = octagon(w, h, cx, cy, r); a[edge_of(m)] = INK0; rr = PAL.ramp(ramp); n = len(rr); yy, xx = np.mgrid[0:h, 0:w]; d = (xx - cx) + (yy - cy)
    if metal: ring = m & ~octagon(w, h, cx, cy, r - 1); a[ring] = C(metal, 2); a[ring & (d < 0)] = C(metal, -1); r -= 1
    s = octagon(w, h, cx, cy, r); a[s] = C(ramp, max(1, n // 2 - 1)); a[s & (d < -r * .6)] = C(ramp, min(n - 1, n // 2)); a[s & (d > r * .6)] = C(ramp, max(1, n // 2 - 2))
    px(a, cx - r + 2, cy - 2, C(ramp, n - 1)); px(a, cx - r + 3, cy - 3, C(ramp, n - 1))
def thumb(kind, v):
    """1.27.0: the small card, 40 x 52: the card as it is now with its proportions pulled together so that what counts can be read: the border, the spirit coin on its
    gold ring, the picture (3, 3) 34 x 28, the ribbon in the color of its rarity with the attack and health stones at its ends (creatures) or in the color of its kind
    with the word on it (the rest), and the box of words (4, 41) 32 x 7, where src/card_thumb.gd draws a chip for each keyword and a line for each line. (It was a
    frame of its own from 0.92.0, with two red numbers on white: at the stations every card still looked like an old one.)"""
    a = new(TW, TH); sil = silhouette(TW, TH, 1); a[sil] = PAPER[2]; full = kind == 'creature' and v >= 4
    band = band_of(kind, v) if v < 4 else GOLD
    bevel_band(a, (3, 3, 37, 49), sil, band)
    if full: a[3:49, 3:37] = C('ink', 1)
    rect(a, 3, 3, 37, 31, (0, 0, 0, 0)); rect(a, 3, 2, 37, 3, INK1 if v < 3 or kind != 'creature' else C('gold', 1))
    if kind == 'trap':                                               # a row of teeth
        for x in range(3, 37, 4): rect(a, x, 30, x + 3, 31, band_of(kind, v)[1]); px(a, x + 1, 29, band_of(kind, v)[1])
    elif kind == 'gear':
        for (x0, x1, y0) in ((3, 9, 29), (31, 37, 29), (9, 15, 30), (25, 31, 30)): rect(a, x0, y0, x1, 31, band_of(kind, v)[1])
    # ---- the ribbon, and the stones at its ends
    rect(a, 3, 31, 37, 39, INK0)
    if kind == 'creature':
        r = RAR[v]; rect(a, 3, 32, 37, 38, C(r, 0)); rect(a, 3, 32, 37, 33, C(r, 1))
        if v >= 3: rect(a, 3, 37, 37, 38, C('gold', 1))
    else: d, sh, bo, li = band_of(kind, v); rect(a, 3, 32, 37, 38, sh if kind != 'field' else d); rect(a, 3, 32, 37, 33, bo)
    # ---- the box of words
    if full: rect(a, 3, 40, 37, 49, C('ink', 1)); rect(a, 4, 40, 36, 49, C('gold', 1)); rect(a, 5, 41, 35, 48, C('ink', 2))
    else: rect(a, 3, 39, 37, 49, PAPER[2]); rect(a, 4, 40, 36, 49, INK2 if v < 2 or kind != 'creature' else C(RAR[v], 1)); rect(a, 5, 41, 35, 48, PAPER[4])
    if kind == 'creature': metal = None if v < 2 else ('silver' if v == 2 else 'gold'); gem_small(a, 7, 35, 6, 'fire', metal); gem_small(a, 32, 35, 6, 'berry', metal)
    if v == 1 and kind == 'creature':
        for (x, y, sx, sy) in ((36, 3, -1, 1),): px(a, x, y, C('rarity_uncommon', 3)); px(a, x + sx, y, C('rarity_uncommon', 3)); px(a, x, y + sy, C('rarity_uncommon', 3)); px(a, x + 2 * sx, y, C('rarity_uncommon', 2)); px(a, x, y + 2 * sy, C('rarity_uncommon', 2))
    if v >= 2:
        for (x, y) in ((1, 1), (38, 1), (1, 50), (38, 50)): px(a, x, y, C('silver' if v == 2 else 'gold', 3))
    # ---- the coin, on its gold ring
    yy, xx = np.mgrid[0:TH, 0:TW]; ring = disc_mask(TW, TH, 8, 8, 6.6); a[edge_of(ring)] = INK0; a[ring] = C('gold', 2); a[ring & (xx + yy < 14)] = C('gold', 4); m = ball(a, 8, 8, 5.2, 'magic_blue', steps=[0.42, 0.62, 0.8, 0.93])
    return a

# ---------------------------------------------------------------- the card backs
BACKS = [((0x2c, 0x20, 0x40), (0x3e, 0x2e, 0x58)), ((0x1c, 0x2a, 0x4a), (0x2a, 0x3c, 0x66)), ((0x1e, 0x3a, 0x2c), (0x2c, 0x52, 0x40)), ((0x4a, 0x1c, 0x2a), (0x66, 0x28, 0x3a)),
         ((0x26, 0x24, 0x2c), (0x38, 0x35, 0x3f)), ((0x17, 0x40, 0x48), (0x22, 0x5a, 0x64)), ((0x3a, 0x26, 0x18), (0x52, 0x38, 0x24)), ((0x6a, 0x3a, 0x16), (0x8a, 0x4e, 0x20))]
BACK_RAMPS = ['cloth_purple', 'cloth_navy', 'cloth_green', 'cloth_red', 'cloth_black', 'cloth_teal', 'cloth_brown', 'rust']

def back_cols(i):
    """(deep, ground, pattern, light) of back colour i, snapped to the palette: the game's eight backs, a quiet two-tone."""
    r = BACK_RAMPS[i]; n = len(PAL.ramp(r))
    return C(r, 0), C(r, 1), C(r, 2), C(r, min(3, n - 1))

MED = 12.5        # the medallion's inner radius on the back: the shop's 16 x 16 mark sits in it at its own size

def back(i):
    """The back of a card: rotationally symmetric, one colour leading, a quiet lattice of small diamonds, a gold double rule with scrolls
    at its corners, a lozenge round the middle, and a beaded gold medallion for the shop's mark (the game draws the mark, 16 x 16, in it)."""
    a = new(W, H); sil = silhouette(W, H)
    deep, ground, pat, light = back_cols(i)
    a[sil] = ground
    yy, xx = np.mgrid[0:H, 0:W]
    dd = np.abs((xx - 3) % 8 - 4) + np.abs((yy - 1) % 8 - 4)
    a[(dd == 4) & sil] = pat                                         # a lattice of diamonds: lines one pixel wide, crossing every 8 px
    cx, cy = 67.5, 112.5
    loz = np.abs(xx - cx) / 52.0 + np.abs(yy - cy) / 86.0             # a large lozenge round the middle, the lattice calmer inside it
    a[(loz < 1.0) & sil] = ground
    a[(loz >= 0.985) & (loz < 1.0 + 1.0 / 60.0)] = C('brass', 2)
    a[(loz >= 0.93) & (loz < 0.945)] = pat
    a[inner_edge(sil)] = INK0
    for k, col in ((4, C('brass', 3)), (6, C('brass', 1))):          # the gold double rule
        rr = (((xx == k) | (xx == W - 1 - k)) & (yy >= k) & (yy <= H - 1 - k)) | (((yy == k) | (yy == H - 1 - k)) & (xx >= k) & (xx <= W - 1 - k))
        a[rr] = col
    a[(xx < 4) & sil & ~inner_edge(sil) | (xx > W - 5) & sil & ~inner_edge(sil) | (yy < 4) & sil & ~inner_edge(sil) | (yy > H - 5) & sil & ~inner_edge(sil)] = deep
    a[inner_edge(sil)] = INK0
    brass = (C('brass', 0), C('brass', 1), C('brass', 3), C('brass', 4))
    for (x, y, sx, sy) in ((6, 6, 1, 1), (W - 7, 6, -1, 1), (6, H - 7, 1, -1), (W - 7, H - 7, -1, -1)): corner(a, x, y, sx, sy, ground, deep)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)                      # the medallion
    a[(d < 26) & (d >= MED + 4)] = deep
    a[(d < MED)] = deep
    a[(d >= MED) & (d < MED + 3)] = C('brass', 2)
    a[(d >= MED) & (d < MED + 1) & (xx + yy < cx + cy)] = C('brass', 1)
    a[(d >= MED + 2) & (d < MED + 3) & (xx + yy < cx + cy)] = C('brass', 4)
    a[(d >= MED + 3) & (d < MED + 4)] = INK0
    for k in range(20):                                              # beads round it
        ang = k * math.pi * 2 / 20 + math.pi / 20; bx, by = int(round(cx + math.cos(ang) * (MED + 7.5))), int(round(cy + math.sin(ang) * (MED + 7.5)))
        px(a, bx, by, C('brass', 3)); px(a, bx + 1, by, C('brass', 2)); px(a, bx, by + 1, C('brass', 1)); px(a, bx + 1, by + 1, C('brass', 1))
    a[(d >= 25) & (d < 26)] = C('brass', 1)
    for (dx, dy) in ((0, -1), (0, 1), (-1, 0), (1, 0)):              # four points on the lozenge's axes
        for t in range(4):
            px(a, int(cx + dx * (27 + t)), int(cy + dy * (27 + t)), C('brass', 3 - (t > 1)))
    return a

def corner(a, x, y, sx, sy, ground, deep):
    """A corner of the back's inner rule: it steps in round a quarter circle, with a gold bead in the notch."""
    for i in range(9):
        for j in range(9):
            if (i <= 7 and j == 0) or (j <= 7 and i == 0): px(a, x + sx * i, y + sy * j, ground)
    pts = set()
    for k in range(0, 91, 3):
        t = math.radians(k); pts.add((int(round(x + sx * 8 * math.cos(t))), int(round(y + sy * 8 * math.sin(t)))))
    for (u, v) in pts: px(a, u, v, C('brass', 1))
    for (u, v) in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 1), (1, 2)):
        px(a, x + sx * (u + 1), y + sy * (v + 1), C('brass', 3) if u + v < 2 else C('brass', 2))
    px(a, x + sx, y + sy, C('brass', 4))

def back_small(i):
    a = new(TW, TH); sil = silhouette(TW, TH, 1); deep, ground, pat, light = back_cols(i)
    a[sil] = ground; yy, xx = np.mgrid[0:TH, 0:TW]
    dd = np.abs((xx - 3) % 8 - 4) + np.abs((yy - 1) % 8 - 4); a[(dd == 4) & sil] = pat
    rr = (((xx == 2) | (xx == TW - 3)) & (yy >= 2) & (yy <= TH - 3)) | (((yy == 2) | (yy == TH - 3)) & (xx >= 2) & (xx <= TW - 3))
    a[rr] = C('brass', 3); a[sil & ((xx < 2) | (xx > TW - 3) | (yy < 2) | (yy > TH - 3))] = deep
    d = np.sqrt((xx - 19.5) ** 2 + (yy - 25.5) ** 2); a[d < 10.5] = deep; a[(d >= 10.5) & (d < 12)] = C('brass', 2); a[(d >= 10.5) & (d < 11.2) & (xx + yy < 45)] = C('brass', 4); a[(d >= 12) & (d < 13)] = INK0
    a[inner_edge(sil)] = INK0
    return a

def build():
    big = new(W * 6, H * 6)
    for k, kind in enumerate(KINDS):
        for v in range(5): big[k * H:(k + 1) * H, v * W:(v + 1) * W] = frame(kind, v)
    big[0:H, 5 * W:6 * W] = blank()
    small = new(TW * 5, TH * 6)
    for k, kind in enumerate(KINDS):
        for v in range(5): small[k * TH:(k + 1) * TH, v * TW:(v + 1) * TW] = thumb(kind, v)
    backs = new(W * 8, H + TH)
    for i in range(8): backs[0:H, i * W:(i + 1) * W] = back(i); backs[H:H + TH, i * TW:(i + 1) * TW] = back_small(i)
    img(big).save(P('assets/ui/cards.png')); img(small).save(P('assets/ui/card_thumbs.png')); img(backs).save(P('assets/ui/card_backs.png'))
    return big, small, backs

if __name__ == '__main__':
    big, small, backs = build()
    items = [('%s %d' % (KINDS[k], v), img(big[k * H:(k + 1) * H, v * W:(v + 1) * W])) for k in range(6) for v in range(5)] + [('blank', img(big[0:H, 5 * W:6 * W]))]
    out = os.environ.get('CF_SHEETS', '/tmp/peek_cardsframe/sheets'); os.makedirs(out, exist_ok=True)
    sheet(items[:10], out + '/frames_a.png', scale=2, cols=5, bg=(42, 36, 48))
    sheet(items[10:20], out + '/frames_b.png', scale=2, cols=5, bg=(42, 36, 48))
    sheet(items[20:], out + '/frames_c.png', scale=2, cols=6, bg=(42, 36, 48))
    sheet([('thumbs', img(small)), ('backs', img(backs))], out + '/thumbs_backs.png', scale=3, cols=1, bg=(42, 36, 48))
    print('frames written')
