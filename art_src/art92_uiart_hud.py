# 0.92.0 (uiart): the heads-up display's and the map's own pictures, as pixel art in the palette:
#   assets/ui/hud.png + data/uihud.json: the round map's brass rim with north on it, your facing arrow in eight directions (small for the
#     round map, larger on a paper disc for the Map page), the round map's marks (the way out, the gold goal, a blimp station found or not,
#     a dungeon's mouth, a chest, a spring, another hero), the level medallion's disc;
#   assets/ui/dash_pip.png: the dash charge, full and spent (two 9 x 9 frames, as hud.gd reads it);
#   assets/ui/map_marks.png + data/map_marks.json: the Map page's marks (castle, standing stone, place ring, boss skulls, houses, blimp,
#     faint blimp, task pennant, compass rose, the ink plants, a camp, a mouth, the road for the legend).
# Everything here used to be drawn in code with circles, arcs and polygons at fractional sizes, which at the game's integer scale
# came out as smooth shapes finer than the art's own pixels; these are drawn on whole pixels and shown 1:1.
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from art92_uiart_common import *
from art92_uiart_shapes import blank, rows, put, ball, disc, ring, rect, line

C = lambda r, s: PAL.col(r, s)


def px_img(w, h, fn):
    a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            c = fn(x, y)
            if c is None: continue
            a[y, x, :3] = c[:3]; a[y, x, 3] = c[3] if len(c) > 3 else 255
    return Image.fromarray(a, 'RGBA')


def mini_rim():
    """The round map's frame, 62 x 66: drawn at (0, -4) over the 60 px map. An outline, a two-pixel brass rim lit on its upper left, a dark
    line inside it; north is a small brass cap with a red point at the top."""
    def f(x, y):
        dx = x + 0.5 - 31.0; dy = y + 0.5 - 35.0; d = math.hypot(dx, dy); lit = (dx + dy) < 0
        if 30.0 < d <= 31.0: return C('ui_walnut', 0)
        if 28.4 < d <= 30.0: return (C('gold', 4) if d > 29.2 else C('brass', 3)) if lit else (C('brass', 2) if d > 29.2 else C('brass', 1))
        if 27.6 < d <= 28.4: return C('ui_walnut', 1)
        return None
    im = px_img(62, 66, f); a = np.array(im)
    cap = ["...ooooo...", "..oBBBBBo..", ".oBbRRRbBo.", ".obbRRRbbo.", "..obbRbbo..", "...obbbo...", "....ooo...."]
    col = {'o': C('ui_walnut', 0), 'B': C('gold', 4), 'b': C('brass', 2), 'R': C('cloth_red', 2)}
    for yy, r in enumerate(cap):
        for xx, ch in enumerate(r):
            if ch != '.': a[yy, 26 + xx, :3] = col[ch][:3]; a[yy, 26 + xx, 3] = 255
    a[2, 31, :3] = C('cloth_red', 3)[:3]
    return Image.fromarray(a, 'RGBA')


def arrow(k, size=11, long=4.6, wide=3.9, back=3.2, notch=1.2):
    """Your facing arrow, pointing k * 45 degrees clockwise from north, rasterized at pixel centres (no smoothing), lit on its left flank."""
    c = size / 2.0; ang = math.radians(45 * k); ux, uy = math.sin(ang), -math.cos(ang); sx, sy = -uy, ux
    pts = [(c + ux * long, c + uy * long), (c - ux * back + sx * wide, c - uy * back + sy * wide), (c - ux * notch, c - uy * notch), (c - ux * back - sx * wide, c - uy * back - sy * wide)]
    m = poly_mask(size, size, pts); a = np.zeros((size, size, 4), np.uint8)
    for y in range(size):
        for x in range(size):
            if not m[y, x]: continue
            side = (x + 0.5 - c) * sx + (y + 0.5 - c) * sy
            col = C('cloth_red', 3) if side < -0.3 else C('cloth_red', 2)
            a[y, x, :3] = col[:3]; a[y, x, 3] = 255
    im = outline(Image.fromarray(a, 'RGBA'), PAL, lit_lighter=False, color=C('ui_walnut', 0))
    return im


def mark_img(rows_, cols):
    h = len(rows_); w = len(rows_[0]); a = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows_):
        for x, ch in enumerate(r):
            if ch in '. ': continue
            c = cols[ch]; a[y, x, :3] = c[:3]; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


O = C('ui_walnut', 0)
MINI = {   # the round map's marks
    'm_exit': (["ooooooo", "oLLLLLo", "oLdLdLo", "oLdddLo", "oLdLdLo", "oLLLLLo", "ooooooo"], {'o': O, 'L': C('light_warm', 2), 'd': C('wood', 2)}),
    'm_goal': (["oooooo", "oGGGGo", "oGHHGo", "oGHHgo", "oggggo", "oooooo"], {'o': O, 'G': C('gold', 4), 'H': C('gold', 5), 'g': C('gold', 3)}),
    'm_station': (["oooooo", "oOOOOo", "oOPPOo", "oOOOOo", "oooooo", ".oddo.", "..oo.."], {'o': O, 'O': C('cloth_orange', 3), 'P': C('cloth_orange', 4), 'd': C('wood', 2)}),
    'm_station_far': (["......", ".cccc.", ".cPPc.", ".cccc.", "......", "..cc..", "......"], {'c': C('sand', 3), 'P': C('sand', 5)}),
    'm_mouth': (["oooooo", "oWWWWo", "oWkkWo", "oWkkWo", "oWkkWo", "oooooo"], {'o': O, 'W': C('ui_paper', 4), 'k': C('ui_walnut', 1)}),
    'm_cave': ([".oooo.", "oLSSSo", "oSkkSo", "oSkkSo", "oooooo"], {'o': O, 'L': C('stone', 4), 'S': C('stone', 3), 'k': C('ui_walnut', 0)}),      # 1.10.2: a secret cave
    'm_chest': (["ooo", "oGo", "ooo"], {'o': O, 'G': C('gold', 4)}),
    'm_spring': (["ooo", "oTo", "ooo"], {'o': O, 'T': C('magic_teal', 3)}),
    'm_home': (["oooo", "oTTo", "oTTo", "oooo"], {'o': O, 'T': C('magic_teal', 2)}),
    'm_hero': (["oooo", "oBBo", "oBBo", "oooo"], {'o': O, 'B': C('magic_blue', 3)}),
    'm_foe': (["oo", "oo"], {'o': C('magic_red', 2)}),
    'm_digger': (["..ooo...", "oooSoo..", "oPPPOooo", "oYOOOoSo", "oOOOOSWS", "okskskSo", "oooooooo"], {'o': O, 'S': C('stone', 4), 'P': C('cloth_orange', 4), 'O': C('cloth_orange', 3), 'Y': C('gold', 5), 'W': C('ui_paper', 4), 'k': C('ui_walnut', 1), 's': C('stone', 3)}),      # 2.1.3: a digging machine
    'm_drill': (["..ooo..", ".owwwo.", ".owSwo.", "owoSowo", "owoSowo", "owoWowo", "ooooooo"], {'o': O, 'w': C('wood', 4), 'S': C('stone', 4), 'W': C('ui_paper', 4)}),
    'm_alert': (["ooooo", "oRWRo", "oRWRo", "oRWRo", "oRRRo", "oRWRo", "ooooo"], {'o': O, 'R': C('magic_red', 2), 'W': C('ui_paper', 5)}),      # something has stopped, and waits for you
    'm_life': (["oo", "oo"], {'o': C('ui_paper', 3)}),
    'm_town': (["...o...", "..oRo..", ".oRRro.", "oRRRrro", "oWWkWWo", "ooooooo"], {'o': O, 'R': C('magic_red', 2), 'r': C('cloth_red', 2), 'W': C('ui_paper', 4), 'k': C('ui_walnut', 0)}),      # 2.4.0: a town, a fort, an outpost: whoever lives there attacks you
}
MARKS = {   # the Map page's marks
    'castle': (["ooooooooooooo", "oWWooWWWooWWo", "oWWooWWWooWWo", "oWWWWWWWWWWWo", "oWlllllllllWo", "oWllllolllllo", "oWlllooolllWo", "oWlllooolllWo",
                "ooooooooooooo"], {'o': C('ui_walnut', 1), 'W': C('ui_paper', 4), 'l': C('ui_paper', 2)}),
    'pillar': ([".oooooo.", ".oWWllo.", ".oWlllo.", ".oWlllo.", ".oWlllo.", ".oWlllo.", ".oWlllo.", ".oWlllo.", "oooooooo", "oddddddo", "oooooooo"],
               {'o': C('ui_walnut', 1), 'W': C('ui_paper', 4), 'l': C('ui_paper', 2), 'd': C('stone_warm', 3)}),
    'ring': ([".ooo.", "oWWWo", "oWlWo", "oWWWo", ".ooo."], {'o': C('ui_walnut', 1), 'W': C('ui_paper', 4), 'l': C('ui_paper', 2)}),
    'ring_on': ([".ooo.", "oGGGo", "oGgGo", "oGGGo", ".ooo."], {'o': C('ui_walnut', 1), 'G': C('brass', 4), 'g': C('brass', 3)}),
    'blimp': ([".oooooooooooo.", "oOOOOOOOOOOOPo", "oPPPPPPPPPPPOo", "oOOOOOOOOOOOOo", ".oooooooooooo.", "....oddddo....", "....oooooo...."],
              {'o': C('ui_walnut', 1), 'O': C('cloth_orange', 3), 'P': C('cloth_orange', 4), 'd': C('wood', 2)}),
    'blimp_far': ([".cccccccccccc.", "cssssssssssssc", "cssssssssssssc", "cssssssssssssc", ".cccccccccccc.", "....cddddc....", "....cccccc...."],
                  {'c': C('sand', 2), 's': C('sand', 5), 'd': C('sand', 3)}),
    'flag': (["ooo........", "oWoooo.....", "oWoGGGoo...", "oWoGHHGGoo.", "oWoGHHHGGGo", "oWoGGGGGoo.", "oWoGGgoo...", "oWoooo.....", "oWo........",
              "oWo........", "oWo........", "oWo........", "oWo........", "ooo........"], {'o': C('ui_walnut', 1), 'W': C('ui_paper', 4), 'G': C('gold', 4), 'H': C('gold', 5), 'g': C('gold', 3)}),
    'camp': (["....o....", "...oRo...", "..oRRro..", "..oRrro..", ".oRRrrro.", ".oRRorro.", "oRRRoorro", "ooooooooo"], {'o': C('ui_walnut', 1), 'R': C('cloth_red', 3), 'r': C('cloth_red', 2)}),
    'town': (["....o.........", "...oRo...o....", "..oRRro.oRo...", ".oRRRrroRRro..", "oRRRRRrrRRrro.", "ooooooooooooo.", ".oWWWWooWWWo..", ".oWooWooWoWo..", ".oWooWooWoWo..", ".ooooooooooo.."],
             {'o': C('ui_walnut', 1), 'R': C('cloth_red', 3), 'r': C('cloth_red', 2), 'W': C('ui_paper', 4)}),      # 2.4.0: the places where people live who attack you: a town,
    'fort': (["......ooooo..", "......oRRRRo.", "......oRRRo..", "oooo.ooo.oooo", "oLSo.oLo.oLSo", "oLSoooLoooLSo", "oLSSSSLSSSSSo", "oLSSSoooSSSso", "oLSSokkkoSSso", "oLSSokkkoSSso", "ooooooooooooo"],
             {'o': C('ui_walnut', 1), 'R': C('cloth_red', 3), 'L': C('stone', 4), 'S': C('stone', 3), 's': C('stone', 2), 'k': C('ui_walnut', 0)}),      # a fort, a temple or a tomb,
    'works': (["...ooooo...", ".ooLSSSLoo.", "oLSSowoSSLo", "oSoo.w.ooSo", "ooo.owo.ooo", "....owo....", "....owo....", "...ooooo...", "..oRRrrro..", "..ooooooo.."],
              {'o': C('ui_walnut', 1), 'L': C('stone', 5), 'S': C('stone', 3), 'w': C('wood', 4), 'R': C('cloth_red', 3), 'r': C('cloth_red', 2)}),      # and where they work
    'mouth': (["oooooooooo", "oSSSSSSSSo", "oSSkkkkSSo", "oSkkkkkkSo", "oSkkkkkkSo", "oSkkkkkkSo", "oSkkkkkkSo", "oooooooooo"], {'o': C('ui_walnut', 1), 'S': C('stone', 3), 'k': C('ui_walnut', 0)}),
    'cave': (["...ooooo...", "..oLLLSSo..", ".oLLSSSSSo.", ".oLSkkkSSo.", "oLSkkkkkSso", "oSSkkkkkSso", "oSskkkkksso", "ooooooooooo"],
             {'o': C('ui_walnut', 1), 'L': C('stone', 4), 'S': C('stone', 3), 's': C('stone', 2), 'k': C('ui_walnut', 0)}),      # 1.10.2: a mound of rock with a way in
    'digger': (["....oooo......", "....oSSo......", ".oooossooo....", "oPPPPPPPPoo...", "oPYYOOOOOoSoo.", "oOYYOOOOOoWSSo", "olllllllloSkWo", "oOOOOOOOOoSSSo", "ooooooooooWoo.", "osksksksksoo..", ".oooooooooo..."],
               {'o': C('ui_walnut', 1), 'S': C('stone', 4), 's': C('stone', 3), 'P': C('cloth_orange', 4), 'O': C('cloth_orange', 3), 'Y': C('gold', 5), 'l': C('stone', 3), 'W': C('ui_paper', 4), 'k': C('ui_walnut', 1)}),      # 2.1.3: the machines
    'drill': (["...ooooo...", "...owwwo...", "..owoSowo..", "..owoSowo..", ".owooSoowo.", ".owwwSwwwo.", ".owooSoowo.", "owo.oSo.owo", "owo.oWo.owo", "ooo..o..ooo"], {'o': C('ui_walnut', 1), 'w': C('wood', 4), 'S': C('stone', 4), 'W': C('ui_paper', 4)}),
    'helper': (["....ooo....", "...oYYYo...", "...oYYYo...", "....oYo....", "ooooogooooo", "oRRoGGoBBPo", "obbbbbbbbbo", "obbbbbbbbbo", "ooSooooSooo", ".oSo..oSo..", "..o....o..."],
               {'o': C('ui_walnut', 1), 'Y': C('cloth_yellow', 4), 'g': C('wood', 3), 'R': C('magic_pink', 3), 'G': C('leaf', 3), 'B': C('magic_blue', 3), 'P': C('cloth_orange', 4), 'b': C('sand', 4), 'S': C('stone', 4)}),
    'alert': (["ooooooo", "oRRWRRo", "oRRWRRo", "oRRWRRo", "oRRWRRo", "oRRRRRo", "oRRWRRo", "ooooooo"], {'o': C('ui_walnut', 1), 'R': C('magic_red', 2), 'W': C('ui_paper', 5)}),
    'hole': (["...ooooo...", "..oGGGGGo..", ".oGGkkkGGo.", ".oGkkkkkGo.", "oGGkkkkkGGo", "oGkkkkkkkGo", "oGkkkkkkkGo", "ooooooooooo"], {'o': C('ui_walnut', 1), 'G': C('brass', 4), 'k': C('ui_walnut', 0)}),      # 2.3.0: what the digging machine came upon: a cavern, and rock it can't cut
    'hard': (["..ooooo..", ".oLLSSSo.", "oLRSSSRSo", "oSSRSRSso", "oSSSRSSso", "oSSRSRSso", "osRsssRso", "ooooooooo"], {'o': C('ui_walnut', 1), 'L': C('stone', 4), 'S': C('stone', 3), 's': C('stone', 2), 'R': C('magic_red', 2)}),
    'road': (["ooooooooooooooo", "WWWWWWWWWWWWWWW", "ooooooooooooooo"], {'o': C('ui_walnut', 1), 'W': C('ui_paper', 4)}),
    'track': (["o.o.o.o.o.o.o.o"], {'o': C('ui_walnut', 2)}),
}


def skull(col, big):
    """A boss: a horned skull on a dark diamond with a paper rim. Red until it is beaten, then pale."""
    n = 17 if big else 15; c = n // 2; a = np.zeros((n, n, 4), np.uint8)
    P = C('ui_paper', 4); D = C('ui_walnut', 1)
    for y in range(n):
        for x in range(n):
            d = abs(x - c) + abs(y - c)
            if d <= c: a[y, x, :3] = (P if d == c else D)[:3]; a[y, x, 3] = 255
    sk = ["..h.....h..", "..hh...hh..", "...SSSSS...", "..SSSSSSS..", "..SeeSeeS..", "..SeeSeeS..", "..SSSsSSS..", "...SSSSS...", "...S.S.S..."]
    cols = {'h': col[2], 'S': col[1], 's': D, 'e': D}
    oy = c - 5; ox = c - 5
    for yy, r in enumerate(sk):
        for xx, ch in enumerate(r):
            if ch == '.': continue
            yy2, xx2 = oy + yy, ox + xx
            if 0 <= yy2 < n and 0 <= xx2 < n: a[yy2, xx2, :3] = cols[ch][:3]
    for (xx, yy) in [(ox + 3, oy + 2), (ox + 3, oy + 3)]: a[yy, xx, :3] = col[2][:3]
    return Image.fromarray(a, 'RGBA')


def rose():
    """A compass rose, 25 x 25: four long points (north red), four short ones between, an N above (drawn by the map in its own font)."""
    n = 25; c = 12.5; a = np.zeros((n, n, 4), np.uint8)
    def tri(p, col):
        m = poly_mask(n, n, p)
        for y in range(n):
            for x in range(n):
                if m[y, x]: a[y, x, :3] = col[:3]; a[y, x, 3] = 255
    for k in range(4):
        ang = math.radians(45 + 90 * k); ux, uy = math.sin(ang), -math.cos(ang); sx, sy = -uy, ux
        tri([(c + ux * 7.6, c + uy * 7.6), (c + sx * 2.2, c + sy * 2.2), (c - sx * 2.2, c - sy * 2.2)], C('sand', 3))
    for k in range(4):
        ang = math.radians(90 * k); ux, uy = math.sin(ang), -math.cos(ang); sx, sy = -uy, ux
        tri([(c + ux * 11.8, c + uy * 11.8), (c + sx * 2.9, c + sy * 2.9), (c, c)], C('ui_walnut', 1))
        tri([(c + ux * 11.8, c + uy * 11.8), (c - sx * 2.9, c - sy * 2.9), (c, c)], C('cloth_red', 2) if k == 0 else C('ui_paper', 4))
    a[11:14, 11:14, :3] = C('ui_walnut', 1)[:3]; a[11:14, 11:14, 3] = 255; a[12, 12, :3] = C('brass', 4)[:3]
    return Image.fromarray(a, 'RGBA')


def you(k):
    """You on the Map page: the facing arrow on a paper disc with an ink ring, 15 x 15."""
    n = 15; base = px_img(n, n, lambda x, y: (C('ui_walnut', 1) if math.hypot(x + 0.5 - 7.5, y + 0.5 - 7.5) > 6.2 else C('ui_paper', 4))
                          if math.hypot(x + 0.5 - 7.5, y + 0.5 - 7.5) <= 7.2 else None)
    ar = arrow(k, size=11, long=4.4, wide=3.6, back=3.0, notch=1.0); base.alpha_composite(ar, (2, 2)); return base


def pip(full):
    """A dash charge: a cut gem, 9 x 9. Spent: an empty dark socket."""
    rows_ = ["....o....", "...oLo...", "..oLLlo..", ".oLLlllo.", "oLLllllDo", ".olllDDo.", "..olDDo..", "...oDo...", "....o...."]
    if full: cols = {'o': C('ui_walnut', 0), 'L': C('magic_teal', 4), 'l': C('magic_teal', 2), 'D': C('magic_teal', 1)}
    else: cols = {'o': C('ui_walnut', 0), 'L': C('ui_walnut', 2), 'l': C('ui_walnut', 1), 'D': C('ui_walnut', 1)}
    return mark_img(rows_, cols)


def pack_atlas(items, width):
    order = sorted(items, key=lambda k: (-items[k].height, k)); x = y = 0; row_h = 0; place = {}
    for k in order:
        im = items[k]
        if x + im.width > width: x = 0; y += row_h + 1; row_h = 0
        place[k] = [x, y, im.width, im.height]; x += im.width + 1; row_h = max(row_h, im.height)
    atlas = Image.new('RGBA', (width, y + row_h), (0, 0, 0, 0))
    for k, (px_, py, w, h) in place.items(): atlas.alpha_composite(items[k], (px_, py))
    return atlas, place


def main():
    hud = {'mini_rim': mini_rim()}
    for k in range(8): hud['arrow_%d' % k] = arrow(k)
    for k, (r, c) in MINI.items(): hud[k] = mark_img(r, c)
    atlas, place = pack_atlas(hud, 128); atlas.save(P('assets/ui/hud.png')); open(P('data/uihud.json'), 'w').write(json.dumps(place, separators=(', ', ': ')))
    pipim = Image.new('RGBA', (18, 9), (0, 0, 0, 0)); pipim.alpha_composite(pip(True), (0, 0)); pipim.alpha_composite(pip(False), (9, 0)); pipim.save(P('assets/ui/dash_pip.png'))
    marks = {}
    for k, (r, c) in MARKS.items(): marks[k] = mark_img(r, c)
    red = (C('magic_red', 0), C('magic_red', 2), C('magic_red', 3)); pale = (C('stone_warm', 1), C('stone_warm', 4), C('stone_warm', 5))
    marks['boss'] = skull(red, False); marks['boss_big'] = skull(red, True); marks['boss_done'] = skull(pale, False); marks['boss_done_big'] = skull(pale, True)
    for nm, rp in [('house_shop', 'cloth_blue'), ('house_lot', 'gold'), ('house_home', 'magic_teal')]:
        marks[nm] = mark_img([".....oo.....", "....oRRo....", "...oRRRRo...", "..oRRRRRRo..", ".oRRRRRRRRo.", "oooooooooooo", ".oWWWWWWWWo.", ".oWWWooWWWo.",
                              ".oWWWooWWWo.", ".oooooooooo."], {'o': C('ui_walnut', 1), 'R': C(rp, 3), 'W': C('ui_paper', 4)})
    for i, rp in enumerate(['water_teal', 'magic_pink', 'cloth_yellow', 'cloth_black']):
        edge = C('ui_paper', 4) if i == 3 else C('ui_walnut', 1)
        marks['ink%d' % i] = mark_img(["..o..", ".oIo.", "oIIIo", ".oIo.", "..o.."], {'o': edge, 'I': C(rp, 3 if i < 3 else 1)})
    marks['rose'] = rose()
    for k in range(8): marks['you_%d' % k] = you(k)
    matlas, mplace = pack_atlas(marks, 160); matlas.save(P('assets/ui/map_marks.png')); open(P('data/map_marks.json'), 'w').write(json.dumps(mplace, separators=(', ', ': ')))
    bad = 0
    for nm, im in list(hud.items()) + list(marks.items()) + [('pip_full', pip(True)), ('pip_empty', pip(False))]:
        pal_ok = palette_share(im, PAL) if min(im.size) >= 3 else palette_share(im, PAL)
        if pal_ok < 1.0: bad += 1; print('PALETTE', nm, pal_ok)
    print('hud pieces %d, map marks %d, off-palette %d' % (len(hud), len(marks), bad))
    names_sheet(sorted(hud.items()) + [('pip_full', pip(True)), ('pip_empty', pip(False))], os.path.join(OUT_SHEETS, 'hud_pieces.png'), scale=5, cols=8, bg=(70, 90, 70))
    names_sheet(sorted(marks.items()), os.path.join(OUT_SHEETS, 'map_marks.png'), scale=5, cols=8, bg=(232, 218, 180))


if __name__ == '__main__':
    main()
