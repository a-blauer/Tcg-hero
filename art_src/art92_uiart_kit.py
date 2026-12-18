# 0.92.0 (uiart): the interface's own pieces, drawn as pixel art in the palette: the window frame, the title band, the page tabs, every
# key (button) in every colour and state, paper cards, sunk wells and slots, leather plates, the heads-up display's dark glass, chips,
# bars and their tracks, the slider knob, the close cross, keycaps. Each piece keeps the size and nine-slice margins the 0.90 code-drawn
# piece had (so no window moves by a pixel); what changes is the hand: every colour is a palette step, light comes from the top left
# everywhere, edges are selective outlines, and nothing is noise (the old frame's paper had a random tooth and its wood random flecks).
# Writes assets/ui/kit.png + data/uikit.json ({name: [x, y, w, h]}), the old single-piece files in assets/ui (btn.png, panel.png, ...)
# redrawn to match, and 4x sheets. uikit.gd slices the atlas.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from art92_uiart_common import *

C = lambda r, s: PAL.col(r, s)
T = (0, 0, 0, 0)

# ---------------------------------------------------------------- materials: name -> the palette steps a piece is painted with
# o: outline, l: lit top row, h: the brightest glint, b: body, s: shade (lower body), f: foot row, p: the lip under a key
KEY = {
    'walnut': dict(o=C('ui_walnut', 0), h=C('wood_dark', 4), l=C('wood_dark', 3), b=C('wood_dark', 1), s=C('ui_walnut', 2), f=C('ui_walnut', 2), p=C('ui_walnut', 1)),
    'walnut_hover': dict(o=C('ui_walnut', 0), h=C('wood_dark', 4), l=C('wood_dark', 4), b=C('wood_dark', 2), s=C('wood_dark', 1), f=C('ui_walnut', 2), p=C('ui_walnut', 1)),
    'gold': dict(o=C('brass', 0), h=C('gold', 5), l=C('gold', 4), b=C('gold', 3), s=C('gold', 2), f=C('gold', 2), p=C('brass', 1)),
    'gold_hover': dict(o=C('brass', 0), h=C('gold', 5), l=C('gold', 5), b=C('gold', 4), s=C('gold', 3), f=C('gold', 2), p=C('brass', 1)),
    'ghost': dict(o=C('ui_walnut', 0), h=C('wood_dark', 4), l=C('wood_dark', 4), b=C('wood_dark', 2), s=C('wood_dark', 1), f=C('wood_dark', 1), p=C('ui_walnut', 2)),
    'ghost_hover': dict(o=C('ui_walnut', 0), h=C('wood', 5), l=C('wood', 5), b=C('wood_dark', 3), s=C('wood_dark', 2), f=C('wood_dark', 1), p=C('ui_walnut', 2)),
    'paper': dict(o=C('wood_dark', 3), h=C('ui_paper', 4), l=C('ui_paper', 4), b=C('ui_paper', 2), s=C('fur_cream', 2), f=C('ui_paper', 1), p=C('sand', 3)),
    'paper_hover': dict(o=C('wood_dark', 3), h=C('ui_paper', 4), l=C('ui_paper', 4), b=C('ui_paper', 3), s=C('ui_paper', 2), f=C('ui_paper', 1), p=C('sand', 3)),
    'red': dict(o=C('cloth_red', 0), h=C('cloth_red', 4), l=C('cloth_red', 3), b=C('cloth_red', 2), s=C('cloth_red', 1), f=C('cloth_red', 1), p=C('cloth_red', 0)),
    'red_hover': dict(o=C('cloth_red', 0), h=C('cloth_red', 4), l=C('cloth_red', 4), b=C('cloth_red', 3), s=C('cloth_red', 2), f=C('cloth_red', 1), p=C('cloth_red', 0)),
    'cap': dict(o=C('ui_walnut', 0), h=C('wood_dark', 4), l=C('wood_dark', 3), b=C('wood_dark', 2), s=C('wood_dark', 1), f=C('wood_dark', 1), p=C('ui_walnut', 1)),
    'capl': dict(o=C('wood_dark', 3), h=C('ui_paper', 4), l=C('ui_paper', 4), b=C('ui_paper', 2), s=C('fur_cream', 2), f=C('ui_paper', 1), p=C('sand', 3)),
}
FLAT = {   # keys that cannot be pressed: one body, one edge
    'off_page': (C('ui_paper', 1), C('fur_cream', 1)),
    'off_wood': (C('ui_walnut', 2), C('ui_walnut', 1)),
    'off_paper': (C('fur_cream', 2), C('ui_paper', 1)),
}


def _nip(x, y, w, h, n=1):
    return min(x, w - 1 - x) + min(y, h - 1 - y) < n


def key(m, state):
    """A key, 10 x 14 (nine-slice 3,3,3,4): a hard outline with nipped corners, a lit top row with a brighter glint at its left, the body,
    a shaded lower band, a foot row and a two-pixel lip it sinks onto when pressed. Pressed: the body drops a pixel and the lit row goes."""
    w, h = 10, 14; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            edge = x == 0 or y == 0 or x == w - 1 or y == h - 1
            if edge: c = m['o']
            elif state == 'pressed':                               # sunk a pixel: the rim's shadow along the top, no lit row, a thinner lip
                c = m['s'] if y == 1 else (m['b'] if y < h - 3 else (m['f'] if y == h - 3 else m['p']))
            else:
                if y == h - 2: c = m['p']                         # the lip
                elif y == h - 3: c = m['f']
                elif y == h - 4: c = m['s']                       # one row of shade above the foot (outside the stretched middle)
                elif y == 1: c = m['h'] if x <= 2 else m['l']
                else: c = m['b']
                if 1 < y < h - 4 and x == 1 and state == 'hover': c = m['l']
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def flat_key(body, edge):
    w, h = 10, 14; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            c = edge if (x == 0 or y == 0 or x == w - 1 or y == h - 1) else body
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def paper(body, edge, lit, foot, bar=None, bar_lit=None):
    """A raised sheet on the page, 12 x 12 (nine-slice 4,3,3,3)."""
    w = h = 12; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            if x == 0 or y == 0 or x == w - 1 or y == h - 1: c = edge
            elif y == 1: c = lit
            elif y == h - 2: c = foot
            else: c = body
            if bar is not None and x in (1, 2) and 0 < y < h - 1: c = bar if x == 1 else bar_lit
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def sunk(body, edge, shade, deep, light, ring=None):
    """A hollow in the page, 12 x 12 (nine-slice 4): the edge, the shadow of the rim along the top and left (two steps), light along the foot."""
    w = h = 12; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            if x == 0 or y == 0 or x == w - 1 or y == h - 1: c = edge
            elif ring is not None and (x == 1 or y == 1 or x == w - 2 or y == h - 2): c = ring
            elif y == 1 or x == 1: c = deep
            elif y == 2 or x == 2: c = shade
            elif y == h - 2: c = light
            else: c = body
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def leather(body, lit, foot, outline, stitch=None):
    """A dark plate, 16 x 16 (nine-slice 5, tiled middle): outline, a lit top row, a dark foot row, and brass stitching two pixels in,
    as dashes of two with a gap of one (a pattern, placed, not scattered)."""
    w = h = 16; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h, 2): continue
            d = min(x, y, w - 1 - x, h - 1 - y)
            if d == 0: c = outline
            elif y == 1: c = lit
            elif y == h - 2: c = foot
            else: c = body
            if stitch is not None and d == 3:
                along = x if (y == 3 or y == h - 4) else y
                if along % 3 != 2: c = stitch
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def glass():
    """The heads-up display's plates, 10 x 10 (nine-slice 3): dark walnut you can half see through, a hard edge, a lit top row."""
    w = h = 10; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            if x == 0 or y == 0 or x == w - 1 or y == h - 1: c, al = C('ui_walnut', 0), 255
            elif y == 1: c, al = C('wood_dark', 1), 250
            elif y == h - 2: c, al = C('ui_walnut', 0), 250
            else: c, al = C('ui_walnut', 1), 244          # 0.92.0: nearly solid: at 0.86 the grass showed through as smudges
            a[y, x, :3] = c[:3]; a[y, x, 3] = al
    return Image.fromarray(a, 'RGBA')


def shell():
    """The frame of a window, 40 x 40 (nine-slice 12, tiled): a walnut molding (outline, a lit bevel along the top and left, the body, a dark
    cove), an inlaid brass line, a dark line, then the page with the frame's shadow along its top and left. Brass corner brackets with a
    rivet hold each corner."""
    n = 40; a = np.zeros((n, n, 4), np.uint8)
    lit_wood = [C('wood_dark', 3), C('wood_dark', 2), C('wood_dark', 2), C('wood_dark', 1)]
    dark_wood = [C('wood_dark', 2), C('wood_dark', 1), C('ui_walnut', 2), C('ui_walnut', 2)]
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            lit = (y == d or x == d) and x + y < n - 1
            if d == 0: c = C('ui_walnut', 0)
            elif d <= 4: c = (lit_wood if lit else dark_wood)[d - 1]
            elif d == 5: c = C('brass', 4) if lit else C('brass', 2)
            elif d == 6: c = C('ui_walnut', 1)
            elif d == 7: c = C('fur_cream', 2) if lit else C('ui_paper', 2)
            else: c = C('ui_paper', 2)
            cx = min(x, n - 1 - x); cy = min(y, n - 1 - y)
            if 1 <= d <= 5 and cx < 10 and cy < 10 and (cx < 6 or cy < 6):          # the bracket: an L of brass, bevelled
                c = C('brass', 4) if (cx == 1 or cy == 1) else (C('brass', 3) if (cx <= 3 or cy <= 3) else C('brass', 2))
                if (cx == 9 and cy < 6) or (cy == 9 and cx < 6) or (cx == 5 and cy >= 6) or (cy == 5 and cx >= 6): c = C('brass', 1)
            if cx == 3 and cy == 3: c = C('gold', 5)                                    # the rivet
            elif (cx == 4 and cy == 3) or (cx == 3 and cy == 4): c = C('brass', 1)
            elif cx == 4 and cy == 4: c = C('brass', 0)
            if cx + cy == 0: continue
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def band():
    """The title band, 8 x 26 (nine-slice top 3, bottom 2): a walnut plank lit along its top, two long runs of grain, a dark line where the
    page begins."""
    w, h = 8, 26; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        if y == 0: c = C('wood_dark', 3)
        elif y == 1: c = C('wood_dark', 2)
        elif y < 12: c = C('wood_dark', 1)
        elif y < h - 2: c = C('ui_walnut', 2)
        elif y == h - 2: c = C('ui_walnut', 1)
        else: c = C('ui_walnut', 0)
        if y in (8, 17): c = C('ui_walnut', 2) if y == 8 else C('ui_walnut', 1)
        for x in range(w): a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


TAB = {'normal': C('sand', 4), 'hover': C('sand', 5), 'pressed': C('ui_paper', 2), 'disabled': C('sand', 2)}
TAB_LIT = {'normal': C('sand', 6), 'hover': C('sand', 7), 'pressed': C('ui_paper', 4), 'disabled': C('sand', 3)}
TAB_DARK = {'normal': C('sand', 3), 'hover': C('sand', 4), 'pressed': C('fur_cream', 2), 'disabled': C('sand', 1)}


def tab(state):
    """A page tab, 10 x 12 (nine-slice 3,3,3,1): a parchment bookmark with its top corners cut. The open one is the page's own colour and has no
    foot, so it joins the page; the others are a shade darker and sit behind a dark line."""
    w, h = 10, 12; a = np.zeros((h, w, 4), np.uint8); body = TAB[state]
    for y in range(h):
        for x in range(w):
            if y < 2 and (x + y < 2 or (w - 1 - x) + y < 2): continue
            c = body
            if x == 0 or x == w - 1 or y == 0: c = C('ui_walnut', 0)
            elif y == 1: c = TAB_LIT[state]
            elif x == 1: c = TAB_LIT[state]
            elif x == w - 2: c = TAB_DARK[state]
            if state != 'pressed' and y == h - 1: c = C('ui_walnut', 0)
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


CHIP = {'slate': ('wood_dark', 1), 'good': ('cloth_green', 1), 'warn': ('brass', 1), 'bad': ('cloth_red', 1)}


def chip(ramp, s):
    """A small pill, 8 x 10 (nine-slice 3)."""
    w, h = 8, 10; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            if x == 0 or y == 0 or x == w - 1 or y == h - 1: c = C(ramp, 0)
            elif y == 1: c = C(ramp, s + 1)
            else: c = C(ramp, s)
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


BAR = {   # fill: (ramp, body step): lit row one step up, foot one down
    'green': ('cloth_green', 2), 'brass': ('brass', 3), 'red': ('magic_red', 1), 'blue': ('magic_blue', 1), 'meter': ('leaf', 3), 'food': ('cloth_orange', 2),
}


def bar_fill(ramp, s):
    w = h = 6; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        c = C(ramp, s + 1) if y == 0 else (C(ramp, s - 1) if y == h - 1 else C(ramp, s))
        for x in range(w): a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def bar_track(body, edge, shade):
    w = h = 6; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            c = edge if (x == 0 or y == 0 or x == w - 1 or y == h - 1) else (shade if y == 1 else body)
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def knob(lit):
    w, h = 8, 12; a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if _nip(x, y, w, h): continue
            if x == 0 or y == 0 or x == w - 1 or y == h - 1: c = C('brass', 0)
            elif y == 1: c = C('gold', 5)
            elif y >= h - 3: c = C('brass', 2)
            elif x == 1: c = C('gold', 5) if lit else C('gold', 4)
            else: c = C('gold', 4) if lit else C('gold', 3)
            a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def close_x():
    """The close key's cross, 8 x 8, two pixels thick, in cream with a dark shadow pixel under each stroke end."""
    w = h = 8; a = np.zeros((h, w, 4), np.uint8); cr = C('ui_paper', 4)
    for i in range(w):
        for o in (-1, 0):
            x2 = min(max(i + o, 0), w - 1)
            for (xx, yy) in ((x2, i), (w - 1 - x2, i)): a[yy, xx, :3] = cr[:3]; a[yy, xx, 3] = 255
    return Image.fromarray(a, 'RGBA')


def check_box(on):
    """The checkbox: a sunk square, 12 x 12, with a green tick when on."""
    im = sunk(C('ui_paper', 4), C('sand', 3), C('fur_cream', 2), C('ui_paper', 1), C('ui_paper', 4))
    if on:
        tick = [(3, 6), (4, 7), (5, 8), (6, 7), (7, 6), (8, 5), (9, 4), (3, 5), (4, 6), (5, 7), (6, 6), (7, 5), (8, 4), (9, 3)]
        a = np.array(im)
        for (x, y) in tick: a[y, x, :3] = C('cloth_green', 1)[:3]
        for (x, y) in [(4, 6), (5, 7), (6, 6), (7, 5), (8, 4)]: a[y, x, :3] = C('cloth_green', 2)[:3]
        im = Image.fromarray(a, 'RGBA')
    return im


CURSOR = [
    "OO..............",
    "OWO.............",
    "OWWO............",
    "OWWWO...........",
    "OWWWWO..........",
    "OWWWWWO.........",
    "OWWWWWWO........",
    "OWWWWWWWO.......",
    "OWWWWWWWWO......",
    "OWWWWWGGGGO.....",
    "OWWWGOOOOOOO....",
    "OWWGOO..........",
    "OWGO.OO.........",
    "OGO..OGO........",
    "OO....OGO.......",
    "......OO........",
]
CROSS = [
    "......OOO......",
    "......OWO......",
    "......OWO......",
    "......OWO......",
    "...............",
    "...............",
    "OOOO...O...OOOO",
    "OWWW..OGO..WWWO",
    "OOOO...O...OOOO",
    "...............",
    "...............",
    "......OWO......",
    "......OWO......",
    "......OWO......",
    "......OOO......",
]


def cursor():
    """The pointer: a cream arrow with a walnut outline and a brass heel, lit along its left edge."""
    return mark(CURSOR, {'O': C('ui_walnut', 0), 'W': C('ui_paper', 4), 'G': C('brass', 3)})


def crosshair():
    """The aim: four short cream strokes and a brass centre, each outlined in walnut, readable on any ground."""
    return mark(CROSS, {'O': C('ui_walnut', 0), 'W': C('ui_paper', 4), 'G': C('gold', 4)})


def mark(rows_, cols):
    h = len(rows_); w = len(rows_[0]); a = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows_):
        for x, ch in enumerate(r):
            if ch == '.': continue
            c = cols[ch]; a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def pieces():
    p = {}
    for st in ('normal', 'hover', 'pressed'):
        for mat in ('walnut', 'gold', 'ghost', 'paper', 'red'):
            m = KEY[mat + '_hover'] if st == 'hover' else KEY[mat]
            p['key_%s_%s' % (mat, st)] = key(m, st)
    p['key_cap_normal'] = key(KEY['cap'], 'normal'); p['key_capl_normal'] = key(KEY['capl'], 'normal')
    for nm, (b, e) in FLAT.items(): p['flat_' + nm] = flat_key(b, e)
    p['paper_card'] = paper(C('ui_paper', 3), C('ui_paper', 0), C('ui_paper', 4), C('ui_paper', 2))
    p['paper_on'] = paper(C('gold', 5), C('brass', 3), C('ui_paper', 4), C('wheat', 4), C('brass', 3), C('gold', 4))
    p['sunk_inset'] = sunk(C('fur_cream', 2), C('sand', 3), C('ui_paper', 1), C('fur_cream', 1), C('ui_paper', 3))
    p['sunk_well'] = sunk(C('ui_walnut', 1), C('ui_walnut', 0), C('ui_walnut', 1), C('ui_walnut', 0), C('ui_walnut', 2))
    p['sunk_slot'] = sunk(C('fur_cream', 2), C('sand', 3), C('ui_paper', 1), C('fur_cream', 1), C('ui_paper', 3))
    p['sunk_slot_hover'] = sunk(C('ui_paper', 3), C('brass', 2), C('ui_paper', 2), C('ui_paper', 1), C('ui_paper', 4))
    p['sunk_slot_on'] = sunk(C('gold', 5), C('brass', 1), C('wheat', 4), C('wheat', 4), C('ui_paper', 4), C('brass', 3))
    p['sunk_slot_off'] = sunk(C('ui_paper', 2), C('fur_cream', 1), C('fur_cream', 2), C('fur_cream', 2), C('ui_paper', 2))
    p['sunk_field'] = sunk(C('ui_paper', 4), C('sand', 3), C('ui_paper', 2), C('ui_paper', 1), C('ui_paper', 4))
    p['sunk_field_on'] = sunk(C('ui_paper', 4), C('brass', 1), C('ui_paper', 2), C('ui_paper', 1), C('ui_paper', 4), C('brass', 3))
    p['leather_head'] = leather(C('ui_walnut', 2), C('wood_dark', 1), C('ui_walnut', 1), C('ui_walnut', 0), C('brass', 2))
    p['leather_side'] = leather(C('ui_walnut', 1), C('ui_walnut', 2), C('ui_walnut', 0), C('ui_walnut', 0))
    p['leather_tip'] = leather(C('ui_walnut', 1), C('ui_walnut', 2), C('ui_walnut', 0), C('ui_walnut', 0))
    p['glass'] = glass(); p['shell'] = shell(); p['band'] = band()
    for st in TAB: p['tab_' + st] = tab(st)
    for nm, (r, s) in CHIP.items(): p['chip_' + nm] = chip(r, s)
    for nm, (r, s) in BAR.items(): p['bar_' + nm] = bar_fill(r, s)
    p['track_paper'] = bar_track(C('fur_cream', 2), C('sand', 3), C('ui_paper', 1))
    p['track_dark'] = bar_track(C('ui_walnut', 1), C('ui_walnut', 0), C('ui_walnut', 0))
    p['knob'] = knob(False); p['knob_lit'] = knob(True); p['close_x'] = close_x()
    p['check_off'] = check_box(False); p['check_on'] = check_box(True)
    return p


def pack(p):
    """Shelf-pack the pieces into one atlas, 128 wide, tallest first; returns the atlas and {name: [x, y, w, h]}."""
    order = sorted(p, key=lambda k: (-p[k].height, k)); W = 128; x = y = 0; row_h = 0; place = {}
    for k in order:
        im = p[k]
        if x + im.width > W: x = 0; y += row_h + 1; row_h = 0
        place[k] = [x, y, im.width, im.height]; x += im.width + 1; row_h = max(row_h, im.height)
    H = y + row_h; atlas = Image.new('RGBA', (W, H), T)
    for k, (px, py, w, h) in place.items(): atlas.alpha_composite(p[k], (px, py))
    return atlas, place


LEGACY = {   # the old single-piece files in assets/ui: each redrawn to match the piece it stood for (the game draws from kit.png)
    'btn': ('key_walnut_normal', 24, 20), 'btn_hover': ('key_walnut_hover', 24, 20), 'btn_down': ('key_walnut_pressed', 24, 20), 'btn_off': ('flat_off_page', 24, 20),
    'btn_gold': ('key_gold_normal', 24, 20), 'btn_gold_hover': ('key_gold_hover', 24, 20), 'btn_small': ('key_paper_normal', 16, 16),
    'btn_small_hover': ('key_paper_hover', 16, 16), 'btn_small_down': ('key_paper_pressed', 16, 16), 'btn_close': ('key_red_normal', 16, 16),
    'btn_close_hover': ('key_red_hover', 16, 16), 'chip': ('chip_slate', 16, 12), 'chip_good': ('chip_good', 16, 12), 'chip_warn': ('chip_warn', 16, 12),
    'chip_bad': ('chip_bad', 16, 12), 'inset': ('sunk_inset', 32, 32), 'panel': ('shell', 48, 48), 'panel_dark': ('leather_side', 32, 32),
    'slot': ('sunk_slot', 22, 22), 'slot_dark': ('sunk_well', 22, 22), 'slot_sel': ('sunk_slot_on', 22, 22), 'tab': ('tab_normal', 24, 18), 'tab_on': ('tab_pressed', 24, 18),
    'bar_frame': ('track_dark', 16, 10), 'bar_hp': ('bar_red', 4, 6), 'bar_mana': ('bar_blue', 4, 6), 'bar_prog': ('bar_green', 4, 6), 'bar_stam': ('bar_food', 4, 6),
    'bar_xp': ('bar_brass', 4, 6),
}
MARGIN = {'key': (3, 3, 3, 4), 'flat': (3, 3, 3, 3), 'paper': (4, 3, 3, 3), 'sunk': (4, 4, 4, 4), 'leather': (5, 5, 5, 5), 'glass': (3, 3, 3, 3),
          'shell': (12, 12, 12, 12), 'tab': (3, 3, 3, 1), 'chip': (3, 3, 3, 3), 'bar': (2, 2, 2, 2), 'track': (2, 2, 2, 2)}


def nine(im, size, kind):
    """A piece laid out at another size the way the game slices it: corners kept, edges and middle stretched (tiled for the frame)."""
    w, h = size; l, t, r, b = MARGIN.get(kind, (0, 0, 0, 0))
    if im.width == w and im.height == h: return im.copy()
    out = Image.new('RGBA', (w, h), T); W, H = im.size
    cols = [(0, l, 0, l), (l, W - r, l, w - r), (W - r, W, w - r, w)]; rws = [(0, t, 0, t), (t, H - b, t, h - b), (H - b, H, h - b, h)]
    for (sx0, sx1, dx0, dx1) in cols:
        for (sy0, sy1, dy0, dy1) in rws:
            if sx1 <= sx0 or sy1 <= sy0 or dx1 <= dx0 or dy1 <= dy0: continue
            src = im.crop((sx0, sy0, sx1, sy1))
            if kind == 'shell':
                tile = Image.new('RGBA', (dx1 - dx0, dy1 - dy0), T)
                for yy in range(0, dy1 - dy0, src.height):
                    for xx in range(0, dx1 - dx0, src.width): tile.alpha_composite(src, (xx, yy))
                out.alpha_composite(tile, (dx0, dy0))
            else: out.alpha_composite(src.resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out


def main():
    p = pieces(); atlas, place = pack(p)
    atlas.save(P('assets/ui/kit.png')); open(P('data/uikit.json'), 'w').write(json.dumps(place, separators=(', ', ': ')))
    fails = 0
    for k, im in p.items():
        kind = 'small'; r = report(im, PAL, kind, k, parts=None)
        ok = r['palette'] >= 1.0 or k == 'glass'                      # the HUD glass is see-through on purpose: its colours are palette colours at one alpha
        if not ok: fails += 1
        print('%-22s %dx%d palette %.3f checker %.3f %s' % (k, im.width, im.height, r['palette'], r['checker'], 'PASS' if ok else 'FAIL'))
    for nm, (src, w, h) in LEGACY.items():
        kind = src.split('_')[0]
        nine(p[src], (w, h), kind).save(P('assets/ui/%s.png' % nm))
    cursor().save(P('assets/ui/cursor.png')); crosshair().save(P('assets/ui/crosshair.png'))
    try:                                                              # head.png (not used by the game): the person icon at 24 px, so the file matches the family
        hd = Image.open(P('assets/ui/icons24.png')).convert('RGBA'); hj = json.load(open(P('data/icons24.json')))
        if 'pop' in hj: x, y = hj['pop']; hd.crop((x, y, x + 24, y + 24)).save(P('assets/ui/head.png'))
    except Exception as e: print('head.png not made:', e)
    print('kit: %d pieces, %d failing; atlas %dx%d' % (len(p), fails, atlas.width, atlas.height))
    show = []
    for k in sorted(p): show.append((k, p[k]))
    names_sheet(show, os.path.join(OUT_SHEETS, 'kit_pieces.png'), scale=6, cols=8, bg=(120, 110, 100))
    demo = []
    for k, sz in [('shell', (96, 64)), ('band', (96, 26)), ('paper_card', (60, 30)), ('paper_on', (60, 30)), ('sunk_slot', (41, 40)), ('sunk_slot_on', (41, 40)),
                  ('leather_head', (80, 30)), ('glass', (80, 24)), ('key_walnut_normal', (48, 18)), ('key_gold_normal', (48, 18)), ('key_paper_normal', (48, 18)),
                  ('key_red_normal', (18, 18)), ('tab_pressed', (40, 18)), ('tab_normal', (40, 18))]:
        demo.append((k, nine(p[k], sz, k.split('_')[0])))
    names_sheet(demo, os.path.join(OUT_SHEETS, 'kit_laid_out.png'), scale=4, cols=4, bg=(120, 110, 100))
    return p


if __name__ == '__main__':
    main()
