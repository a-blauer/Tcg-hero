# 0.92.0: Inkhaven's homes (row0..row11, each seen four ways: f front door to the street, b back to us, l/r end-on to a lane with the door
# in the wall facing it), redrawn to the art guide with the city-out kit. Twelve houses, each its own: a stone cottage, a tall timber-framed
# house, a thatched cottage, a brick townhouse, a clapboard house with a porch, a shopkeeper's house, a turret house, a tall ochre house
# with a balcony, a long half-timbered cottage under a mossy roof, a lavender house with a bay window, a stone-and-log house, a rose
# Georgian house. Every one keeps its atlas cell (data/buildings_atlas.json) and writes where its door, its doorstep and its chimney
# are, and where its windows are (for the lit picture, assets/buildings/buildings_lit.png, that the game fades in after dark).
import random
from art92_cityout_kit import *

# ------------------------------------------------------------------------------------------------ the twelve houses
# wall: (kind, ramp, step); roof: (kind, ramp, step, shape); trim: window frames; door: (ramp, style); shut: shutters ramp or None;
# box: window-box flowers or None; chim: (ramp, where); extra: features.
D = {
    0: dict(name='stone cottage', wall=('stone', 'stone_warm', 4), roof=('slate', 'slate', 3, 'hip'), trim=('cloth_white', 3), door=('cloth_red', 'panel'),
            shut=('cloth_green', 3), box=('petal_red', 'petal_yellow'), chim=('stone', 'r'), storeys=2, extra=('lamp',)),
    1: dict(name='tall timber house', wall=('timber', 'ui_paper', 2), roof=('tiles', 'clay', 3, 'gable'), trim=('wood_dark', 2), door=('wood', 'planks'),
            shut=None, box=('petal_red', 'petal_white'), chim=('clay', 'l'), storeys=2, extra=('cross', 'jetty')),
    2: dict(name='thatched cottage', wall=('plaster', 'cloth_white', 3), roof=('thatch', 'straw', 2, 'hip'), trim=('wood', 2), door=('cloth_blue', 'planks'),
            shut=('cloth_blue', 3), box=None, chim=('stone', 'r'), storeys=1, extra=('roses', 'eyebrow')),
    3: dict(name='brick townhouse', wall=('brick', 'clay', 3), roof=('slate', 'slate', 3, 'gable'), trim=('cloth_white', 4), door=('cloth_navy', 'panel'),
            shut=None, box=None, chim=('clay', 'both'), storeys=2, extra=('dormers', 'steps', 'lintels')),
    4: dict(name='clapboard house', wall=('boards', 'cloth_teal', 3), roof=('shingle', 'wood_dark', 3, 'gable'), trim=('cloth_white', 4), door=('cloth_yellow', 'glass'),
            shut=None, box=('petal_red', 'petal_yellow'), chim=('stone', 'l'), storeys=2, extra=('porch',)),
    5: dict(name="shopkeeper's house", wall=('plaster', 'cloth_green', 4), roof=('tiles', 'clay', 3, 'hip'), trim=('cloth_white', 3), door=('wood', 'glass'),
            shut=('wood', 2), box=('petal_yellow', 'petal_red'), chim=('clay', 'r'), storeys=2, extra=('awning', 'sign')),
    6: dict(name='turret house', wall=('stone', 'sandstone', 4), roof=('tiles', 'clay', 3, 'hip'), trim=('cloth_white', 3), door=('wood', 'arch'),
            shut=None, box=('petal_blue', 'petal_white'), chim=('sandstone', 'r'), storeys=2, extra=('turret',)),
    7: dict(name='tall ochre house', wall=('plaster', 'cloth_yellow', 3), roof=('tiles', 'cloth_red', 3, 'gable'), trim=('cloth_white', 3), door=('cloth_green', 'panel'),
            shut=('cloth_green', 2), box=('petal_red', 'petal_white'), chim=('clay', 'r'), storeys=2, extra=('dormers', 'balcony')),
    8: dict(name='long cottage', wall=('nogging', 'clay', 3), roof=('moss', 'clay', 2, 'half'), trim=('wood_dark', 2), door=('wood', 'planks'),
            shut=None, box=('petal_red', 'petal_yellow'), chim=('stone', 'both'), storeys=1, extra=(),
            posts=(5, 21, 45, 61), rails=(64, 75), braces=((7, 74, 12, 66), (59, 74, 54, 66))),
    9: dict(name='lavender house', wall=('plaster', 'cloth_purple', 4), roof=('slate', 'slate', 3, 'half'), trim=('cloth_white', 4), door=('cloth_white', 'panel'),
            shut=None, box=('petal_white', 'petal_yellow'), chim=('stone', 'l'), storeys=2, extra=('bay',)),
    10: dict(name='stone and log house', wall=('split', 'stone', 3), roof=('shingle', 'bark', 3, 'gable'), trim=('wood_dark', 2), door=('wood_dark', 'planks'),
             shut=('wood', 2), box=None, chim=('stone', 'r'), storeys=2, extra=('logs',)),
    11: dict(name='rose georgian house', wall=('plaster', 'cloth_pink', 3), roof=('slate', 'cloth_navy', 3, 'hip'), trim=('cloth_white', 4), door=('cloth_navy', 'fan'),
             shut=None, box=None, chim=('stone', 'both'), storeys=2, extra=('columns', 'urns')),
}

def wall_fill(sc, d, x0, y0, x1, y1, seed, eave=2):
    kind, ramp, st = d['wall']
    if kind == 'stone': return wall_stone(sc, x0, y0, x1, y1, ramp, st=st, seed=seed, eave=eave, mortar=True)
    if kind == 'brick': return wall_brick(sc, x0, y0, x1, y1, ramp, st=st, seed=seed, eave=eave)
    if kind == 'boards': return wall_boards(sc, x0, y0, x1, y1, ramp, st=st, board=4, eave=eave)
    if kind in ('timber', 'nogging'):
        m = wall_plaster(sc, x0, y0, x1, y1, ramp if kind == 'timber' else 'ui_paper', st=st if kind == 'timber' else 2, eave=eave)
        if kind == 'nogging': wall_brick(sc, x0, y0, x1, y1, 'clay', st=3, seed=seed, eave=eave)
        return m
    if kind == 'split':                                                   # stone below, logs above
        mid = y1 - (y1 - y0) // 2
        wall_boards(sc, x0, y0, x1, mid, 'wood_light', st=2, board=4, eave=eave)
        wall_stone(sc, x0, mid, x1, y1, ramp, st=st, seed=seed, eave=0, mortar=True)
        sc.box(x0, mid - 1, x1, mid + 1, 'wood_dark', 2)
        return sc.rect(x0, y0, x1, y1)
    return wall_plaster(sc, x0, y0, x1, y1, ramp, st=st, eave=eave)

def frame_timber(sc, d, x0, y0, x1, y1, posts, rails, braces=()):
    if d['wall'][0] not in ('timber', 'nogging'): return
    for x in posts: sc.box(x, y0, x + 2, y1, 'wood_dark', 2)
    for y in rails: sc.box(x0, y, x1, y + 2, 'wood_dark', 2)
    for (a, b, c, e) in braces:
        for (x, y) in AK.line_pts(a, b, c, e): sc.box(x, y, x + 2, y + 1, 'wood_dark', 2)

def win_d(sc, d, x, y, w, h, shut=True, box=True, arch=False):
    tr, ts = d['trim']
    window(sc, x, y, w, h, frame=tr, fst=ts, shutters=d['shut'] if shut else None, box=d['box'] if box else None, sill='stone', arch=arch, cross=h >= 9)

def door_d(sc, d, x, y, w, h):
    ramp, style = d['door']; tr, ts = d['trim']
    if style == 'arch': door(sc, x, y, w, h, ramp, 3, frame='sandstone', fst=2, arch=True)
    elif style == 'glass': door(sc, x, y, w, h, ramp, 3, frame=tr, fst=ts, glass=True, planks=False, panel=False)
    elif style == 'fan':
        door(sc, x, y, w, h, ramp, 3, frame=tr, fst=ts, planks=False, panel=True)
        sc.box(x - 1, y - 5, x + w + 1, y - 1, tr, ts); sc.pane(x, y - 4, x + w, y - 1)       # a fanlight over it
    elif style == 'panel': door(sc, x, y, w, h, ramp, 3, frame=tr, fst=ts, planks=False, panel=True)
    else: door(sc, x, y, w, h, ramp, 3, frame='wood_dark', fst=1, planks=True)

def put_chim(sc, d, ex0, ex1, rtop, which, roof_x0=None, roof_x1=None):
    ramp, where = d['chim']; out = []
    spots = {'l': [ex0 + 11], 'r': [ex1 - 17], 'both': [ex0 + 9, ex1 - 15]}[where if which is None else which]
    for x in spots:
        out.append(chimney(sc, x, rtop - 5, 6, rtop + 8, ramp, 3))
    return out

# ------------------------------------------------------------------------------------------------ front and back (f / b)
def front_house(i, face, w, h):
    d = D[i]; seed = 100 + i * 7 + (1 if face == 'b' else 0); sc = SC(w, h, seed); r = random.Random(seed)
    gy = h - 3; x0, x1 = 5, w - 5
    one = d['storeys'] == 1
    hw = 23 if one else 40                                                # wall height
    if h >= 100 and not one: hw = 42
    wt = gy - hw + 1; ey = wt - 1
    kind, rramp, rst, shape = d['roof']
    rtop = 9 if h < 100 else 12
    if one: rtop = max(9, ey - 40)
    ex0, ex1 = x0 - 3, x1 + 3
    jetty = 'jetty' in d['extra'] and face == 'f'
    # walls
    if jetty:                                                              # the upper floor overhangs the lower by a pixel each side
        wall_fill(sc, d, x0 + 1, gy - 20, x1 - 1, gy + 1, seed, eave=0)
        wall_fill(sc, d, x0 - 1, wt, x1 + 1, gy - 19, seed + 1)
        sc.box(x0 - 1, gy - 21, x1 + 1, gy - 19, 'wood_dark', 2)
    else:
        wall_fill(sc, d, x0, wt, x1, gy + 1, seed)
    plinth(sc, x0 + (1 if jetty else 0), x1 - (1 if jetty else 0), gy, 3, 'stone', 3)
    # timber framing
    posts = d.get('posts', (x0, x1 - 2, w // 2 - 7, w // 2 + 5))
    rails = d.get('rails', () if one else (gy - 21,))
    frame_timber(sc, d, x0 - (1 if jetty else 0), wt, x1 + (1 if jetty else 0), gy - 2, posts, rails,
                 braces=d.get('braces', ((x0 + 2, gy - 22, x0 + 9, wt + 1), (x1 - 4, gy - 22, x1 - 11, wt + 1)) if (d['wall'][0] == 'timber' and not one) else ()))
    # roof
    roof_front(sc, ex0, ex1, ey, rtop, rramp, rst, kind, shape, seed=seed)
    sc.shade(sc.rect(x0, ey + 3, x1, ey + 5) & (sc.m >= 0) & ~sc.glass, -1)      # the eave's shadow on the wall
    chims = put_chim(sc, d, ex0, ex1, rtop, None if face == 'f' else ('l' if d['chim'][1] == 'r' else ('r' if d['chim'][1] == 'l' else 'both')))
    cx = w // 2
    meta = {}
    if face == 'f':
        # the front: door, windows below and above, each house's own features
        dx = cx - 5 + (0 if i % 3 else (-12 if i % 2 else 12)) if i not in (3, 11, 9, 1) else cx - 5
        if 'bay' in d['extra']: dx = cx + 8
        if 'awning' in d['extra']: dx = cx + 10
        door_d(sc, d, dx, gy - 18, 10, 18)
        meta['door'] = [dx + 5 - w // 2, -2]
        lower = [x for x in (11, 22, cx + 6, w - 21) if abs(x + 4 - (dx + 5)) > 10][:3]
        if 'bay' in d['extra']:
            bx0, bx1 = 9, 33
            sc.box(bx0, gy - 20, bx1, gy - 1, d['trim'][0], d['trim'][1]); sc.box(bx0, gy - 22, bx1, gy - 20, 'slate', 4); sc.box(bx0 - 1, gy - 23, bx1 + 1, gy - 22, 'slate', 2)
            for k in range(3): sc.pane(bx0 + 2 + k * 7, gy - 18, bx0 + 7 + k * 7, gy - 6)
            sc.box(bx0, gy - 6, bx1, gy - 1, d['wall'][1], d['wall'][2] - 1)
            lower = []
        if 'awning' in d['extra']:
            sc.box(8, gy - 15, 38, gy - 1, 'wood', 2); sc.pane(10, gy - 13, 36, gy - 3)
            for k in range(3): sc.box(12 + k * 8, gy - 8, 16 + k * 8, gy - 3, ['cloth_red', 'cloth_yellow', 'cloth_blue'][k], 3)      # goods in the window
            awning(sc, 6, 40, gy - 20, 5, 'cloth_green', 'cloth_white', 3)
            sc.hline(x1 - 9, x1 - 1, gy - 30, 'iron', 2); sc.vline(x1 - 8, gy - 30, gy - 28, 'iron', 2)
            sc.box(x1 - 11, gy - 28, x1 - 3, gy - 21, 'wood', 3); sc.box(x1 - 10, gy - 27, x1 - 4, gy - 22, 'cloth_white', 4)
            sc.box(x1 - 9, gy - 26, x1 - 5, gy - 23, 'cloth_red', 3)            # the shop's sign: a boot
            lower = []
        for x in lower:
            win_d(sc, d, x, gy - 16, 8, 10, box=False)
        if not one:
            ups = [x for x in (11, cx - 4, w - 19)]
            if 'balcony' in d['extra']:
                sc.box(cx - 13, wt + 21, cx + 13, wt + 23, 'wood_dark', 2)
                for k in range(cx - 13, cx + 13, 3): sc.vline(k, wt + 17, wt + 21, 'wood_dark', 2)
                sc.hline(cx - 13, cx + 13, wt + 17, 'wood_dark', 3)
                door(sc, cx - 4, wt + 6, 8, 15, 'cloth_green', 3, frame=d['trim'][0], fst=d['trim'][1], planks=False, glass=True, step=None, knob=False)
                ups = [11, w - 19]
            for x in ups:
                win_d(sc, d, x, wt + 7, 8, 10, shut=d['shut'] is not None and 'balcony' not in d['extra'], box='awning' not in d['extra'])
        if 'cross' in d['extra']:                                         # a gable over the middle with an attic window
            cross_gable(sc, cx, ey + 1, 13, 15, rtop + 6, d['wall'][1], d['wall'][2], rramp, rst, kind)
            frame_timber(sc, d, cx - 12, ey - 14, cx + 12, ey + 1, (cx - 1,), (), ())
            win_d(sc, d, cx - 4, ey - 9, 8, 8, shut=False, box=False)
        if 'dormers' in d['extra']:
            for x in (cx - 15, cx + 15):
                dormer(sc, x, ey - 6, 11, 12, rramp, rst, d['wall'][1] if d['wall'][0] == 'plaster' else 'cloth_white', 3, d['trim'][0], d['trim'][1])
        if 'eyebrow' in d['extra']:
            dormer(sc, cx, ey - 5, 13, 11, rramp, rst, 'cloth_white', 3, d['trim'][0], d['trim'][1])
        if 'porch' in d['extra']:
            px0, px1 = dx - 5, dx + 15
            sc.box(px0, gy - 25, px1, gy - 21, 'wood_dark', 3); sc.box(px0 - 1, gy - 27, px1 + 1, gy - 25, 'wood_dark', 4)
            for x in (px0, px1 - 2): sc.box(x, gy - 21, x + 2, gy + 1, 'cloth_white', 4)
        if 'turret' in d['extra']:
            tx0, tx1 = 2, 20
            sc.clear(sc.rect(0, 0, tx1 + 1, gy + 3) & (sc.xx < tx1))
            tw = sc.rect(tx0, wt - 4, tx1, gy + 1); wall_stone(sc, tx0, wt - 4, tx1, gy + 1, 'sandstone', st=4, seed=seed + 9, eave=1, mortar=True)
            sc.shade(tw & (sc.xx >= tx1 - 5), -1); sc.shade(tw & (sc.xx < tx0 + 3), 1)
            plinth(sc, tx0, tx1, gy, 3, 'stone', 3)
            cone = sc.poly([(tx0 - 2, wt - 3), ((tx0 + tx1) / 2.0, wt - 30), (tx1 + 2, wt - 3)])
            cover(sc, cone, 'cloth_teal', 3, 'slate', seed=seed + 3, marks=False); sc.shade(cone & (sc.xx >= (tx0 + tx1) // 2 + 2), -1)
            sc.box(tx0 - 2, wt - 4, tx1 + 2, wt - 2, 'wood_dark', 2)
            sc.vline((tx0 + tx1) // 2, wt - 34, wt - 29, 'brass', 3); sc.px((tx0 + tx1) // 2, wt - 35, 'brass', 5)
            win_d(sc, d, tx0 + 6, wt + 4, 6, 9, shut=False, box=False, arch=True); win_d(sc, d, tx0 + 6, gy - 16, 6, 10, shut=False, box=True, arch=True)
        if 'columns' in d['extra']:
            for x in (dx - 4, dx + 12): sc.box(x, gy - 22, x + 2, gy + 1, 'cloth_white', 4)
            sc.box(dx - 6, gy - 25, dx + 16, gy - 22, 'cloth_white', 3); sc.hline(dx - 6, dx + 16, gy - 25, 'cloth_white', 4)
        if 'urns' in d['extra']:
            for x in (dx - 9, dx + 17):
                sc.box(x, gy - 4, x + 4, gy + 1, 'stone', 4); sc.box(x - 1, gy - 7, x + 5, gy - 4, 'leaf', 3); sc.box(x, gy - 8, x + 4, gy - 7, 'leaf', 4)
        if 'roses' in d['extra']:
            for (x, y) in ((x0 + 1, gy - 14), (x0 + 2, gy - 18), (x1 - 4, gy - 12), (x1 - 3, gy - 17)):
                sc.box(x, y, x + 3, y + 3, 'leaf_dark', 3); sc.box(x + 1, y, x + 3, y + 2, 'petal_red', 3)
            sc.box(x0 + 1, gy - 11, x0 + 3, gy, 'leaf_dark', 2); sc.box(x1 - 3, gy - 9, x1 - 1, gy, 'leaf_dark', 2)
        if 'steps' in d['extra']:
            sc.box(dx - 3, gy - 1, dx + 13, gy + 2, 'stone', 4); sc.hline(dx - 3, dx + 13, gy + 1, 'stone', 3)
            for x in (dx - 4, dx + 13): sc.vline(x, gy - 7, gy + 1, 'iron', 1)
            sc.hline(dx - 4, dx - 1, gy - 7, 'iron', 1); sc.hline(dx + 11, dx + 14, gy - 7, 'iron', 1)
        if 'lamp' in d['extra']: lantern(sc, dx + 13, gy - 17)
        if 'logs' in d['extra']: pass
    else:
        # the back: a back door, a few windows, and each house's own yard: a scullery lean-to, a woodpile, a water butt, a bench, a
        # cellar hatch, a coop or a tool rack; never the same three things on every house
        r2 = random.Random(seed * 3 + 1)
        bdx = 10 if i % 2 else w - 22
        yard = [('leanto', 'woodpile', 'butt'), ('steps', 'bench', 'butt'), ('leanto', 'coop', 'tools'), ('porch', 'woodpile', 'hatch'),
                ('leanto', 'bench', 'butt'), ('porch', 'tools', 'woodpile'), ('steps', 'hatch', 'butt'), ('leanto', 'woodpile', 'bench'),
                ('porch', 'coop', 'butt'), ('steps', 'tools', 'bench'), ('leanto', 'hatch', 'woodpile'), ('porch', 'bench', 'butt')][i]
        lean0, lean1 = bdx - 4, bdx + 16
        if yard[0] == 'leanto':
            sc.box(lean0, gy - 19, lean1, gy + 1, d['wall'][1] if d['wall'][0] in ('plaster', 'timber') else 'wood_light', 2 if d['wall'][0] not in ('plaster',) else d['wall'][2])
            sc.box(lean0 - 1, gy - 24, lean1 + 1, gy - 19, 'wood_dark', 3); sc.hline(lean0 - 1, lean1 + 1, gy - 24, 'wood_dark', 4); sc.hline(lean0 - 1, lean1 + 1, gy - 19, 'wood_dark', 1)
        elif yard[0] == 'porch':                                           # a little roof on two posts over the back door
            sc.box(lean0, gy - 23, lean1, gy - 20, rramp if kind != 'thatch' else 'wood_dark', max(1, rst - 1)); sc.hline(lean0, lean1, gy - 23, rramp if kind != 'thatch' else 'wood_dark', rst)
            for x in (lean0 + 1, lean1 - 3): sc.box(x, gy - 20, x + 2, gy + 1, 'wood', 2)
        door(sc, bdx, gy - 16, 9, 16, 'wood', 3, frame='wood_dark', fst=1, planks=True, step=None if yard[0] == 'steps' else 'stone')
        if yard[0] == 'steps':                                             # two stone steps down from the back door
            sc.box(bdx - 3, gy - 1, bdx + 12, gy + 1, 'stone', 3); sc.box(bdx - 2, gy - 2, bdx + 11, gy - 1, 'stone', 4); sc.hline(bdx - 3, bdx + 12, gy - 1, 'stone', 4)
        meta['door'] = [bdx + 4 - w // 2, -2]
        wx = [x for x in (12, cx - 4, w - 20) if abs(x + 4 - (bdx + 4)) > 13][:2]
        for x in wx: win_d(sc, d, x, gy - 15, 7, 8, shut=False, box=False)
        if not one:
            for x in (14, w - 22): win_d(sc, d, x, wt + 8, 7, 8, shut=False, box=d['box'] is not None)
        far = w - 18 if bdx < cx else 7                                    # the side of the yard away from the door
        near = lean1 + 2 if bdx < cx else lean0 - 9
        def woodpile(x):
            for k in range(3):
                for j in range(4 - (k == 2)):
                    lx = x + j * 3 + (k % 2); ly = gy - 3 - k * 3
                    sc.box(lx, ly, lx + 3, ly + 3, 'wood', 3); sc.px(lx + 1, ly + 1, 'wood_light', 3)
            sc.box(x - 1, gy - 13, x + 13, gy - 11, 'wood_dark', 2)
        def butt(x):
            sc.box(x, gy - 8, x + 7, gy + 1, 'wood', 3); sc.box(x + 5, gy - 8, x + 7, gy + 1, 'wood', 2)
            sc.hline(x, x + 7, gy - 5, 'iron', 2); sc.hline(x, x + 7, gy - 1, 'iron', 2); sc.box(x + 1, gy - 9, x + 6, gy - 8, 'water', 3)
        def bench(x):
            sc.box(x, gy - 6, x + 12, gy - 4, 'wood', 3); sc.hline(x, x + 12, gy - 6, 'wood', 4)
            for lx in (x + 1, x + 9): sc.box(lx, gy - 4, lx + 2, gy + 1, 'wood', 2)
        def hatch(x):
            sc.box(x, gy - 4, x + 12, gy + 1, 'wood_dark', 2); sc.box(x + 1, gy - 3, x + 6, gy + 1, 'wood', 2); sc.box(x + 6, gy - 3, x + 11, gy + 1, 'wood', 3)
            sc.px(x + 5, gy - 1, 'iron', 3); sc.px(x + 7, gy - 1, 'iron', 3)
        def coop(x):
            sc.box(x, gy - 10, x + 12, gy + 1, 'wood_light', 2); sc.box(x - 1, gy - 13, x + 13, gy - 10, 'wood_dark', 3)
            sc.box(x + 4, gy - 6, x + 8, gy + 1, 'ink', 2); sc.box(x + 1, gy - 8, x + 3, gy - 6, 'wood_light', 3)
        def tools(x):
            sc.box(x, gy - 16, x + 10, gy - 14, 'wood_dark', 2)
            for k, (ln, hd) in enumerate(((12, 'iron'), (10, 'steel'), (13, 'iron'))):
                tx = x + 1 + k * 3; sc.vline(tx, gy - 14, gy - 14 + ln, 'wood', 3); sc.box(tx - 1, gy - 14 + ln, tx + 2, gy - 12 + ln, hd, 3)
        put = {'woodpile': woodpile, 'butt': butt, 'bench': bench, 'hatch': hatch, 'coop': coop, 'tools': tools}
        put[yard[1]](far if yard[1] != 'tools' else far + 1)
        put[yard[2]](near if 0 <= near <= w - 9 else far - 10)
    # contact shadow
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 1, 2.2), glow_keep=_keep(seed))
    meta['smoke'] = None
    if chims: meta['smoke'] = [int(chims[0][0]) - w // 2, int(chims[0][1]) - (h - 2) - 1]
    meta['glass'] = boxes
    if face == 'f': meta['stand'] = [meta['door'][0], 7]
    return img, lit, meta

def _keep(seed):
    r = random.Random(seed * 31 + 7)
    return lambda mm, k: r.random() < 0.78                                # now and then a room is dark

# ------------------------------------------------------------------------------------------------ end-on to a lane (l / r)
def end_house(i, side, w, h):
    """The house end-on: its gable end faces us; the long wall with the door is turned toward the lane (side 'r': the lane is to the
    right, the wall runs back to the right)."""
    d = D[i]; s = 1 if side == 'r' else -1; seed = 300 + i * 7 + (1 if side == 'l' else 0); sc = SC(w, h, seed)
    gy = h - 3; L = 19; one = d['storeys'] == 1
    hw = (h - 46) if one else (h - 47)                                    # as tall as the cell allows: two storeys, two and a half in the tallest
    floors = 1 if one else (3 if hw >= 56 else 2)
    fw = w - L - 6                                                        # the gable end's width
    if s > 0: fx0 = 3; fx1 = fx0 + fw
    else: fx1 = w - 3; fx0 = fx1 - fw
    wt = gy - hw + 1
    kind, rramp, rst, shape = d['roof']
    rise = (18 if one else 16) if kind != 'thatch' else 19
    apex_x = (fx0 + fx1) / 2.0; apex_y = wt - rise
    lift = int(L * Turned.K)
    # the turned wall (the lane side), lit if it faces left
    tw = Turned(sc, fx1 if s > 0 else fx0 - 1, gy, L, hw, side=s)
    wkind, wramp, wst = d['wall']
    side_st = wst - 1 if s > 0 else wst + 1
    tmask = tw.area(0, 0, L, hw)
    if wkind == 'stone' or wkind == 'split':
        sc.fill(tmask, wramp if wkind == 'stone' else 'stone', side_st)
        for v in range(5, hw, 6): sc.shade(tw.area(0, v, L, v + 1), -1)
    elif wkind == 'brick' or wkind == 'nogging':
        sc.fill(tmask, 'clay', side_st)
        for v in range(2, hw, 4): sc.shade(tw.area(0, v, L, v + 2) & ((sc.xx // 3) % 2 == 0), -1)
    elif wkind == 'boards':
        sc.fill(tmask, wramp, side_st)
        for v in range(3, hw, 4): sc.shade(tw.area(0, v, L, v + 1), -1)
    else:
        sc.fill(tmask, wramp if wkind != 'timber' else wramp, side_st)
    if wkind in ('timber', 'nogging'):
        for u in (0, L - 2): tw.box(u, 0, u + 2, hw, 'wood_dark', 2)
        tw.box(0, hw // 2, L, hw // 2 + 2, 'wood_dark', 2)
    if wkind == 'split':
        tw.box(0, hw // 2, L, hw, 'wood_light', side_st - 1); tw.box(0, hw // 2 - 1, L, hw // 2 + 1, 'wood_dark', 2)
    tw.box(0, 0, L, 3, 'stone', 2 if s > 0 else 4)                        # its footing
    # the gable end facing us
    fm = wall_fill(sc, d, fx0, wt, fx1, gy + 1, seed)
    plinth(sc, fx0, fx1, gy, 3, 'stone', 3)
    tri = sc.poly([(fx0, wt + 1), (apex_x, apex_y), (fx1, wt + 1)])
    gk = d['wall'][0]
    if gk in ('stone', 'brick'): wall_fill(sc, d, fx0, apex_y, fx1, wt + 1, seed + 3, eave=0); sc.clear(sc.rect(fx0, apex_y, fx1, wt + 1) & ~tri)
    else: sc.fill(tri, d['wall'][1] if gk not in ('split',) else 'wood_light', d['wall'][2] if gk not in ('split', 'nogging') else 2)
    if gk in ('timber', 'nogging'):
        frame_timber(sc, d, fx0, wt, fx1, gy - 2, (fx0, fx1 - 2, int(apex_x) - 1), (gy - 21,) if not one else (), ())
        sc.box(fx0, wt, fx1, wt + 2, 'wood_dark', 2)
    # the roof: the slope over the lane wall (seen from above), the slope away from it, the barge boards on the gable
    near = sc.poly([(apex_x, apex_y), (fx1 + (1 if s > 0 else 0), wt) if s > 0 else (fx0, wt), ((fx1 + 1 + L) if s > 0 else (fx0 - 1 - L), wt - lift), (apex_x + s * L, apex_y - lift)])
    far = sc.poly([(apex_x, apex_y), (fx0 - 1, wt) if s > 0 else (fx1 + 1, wt), ((fx0 - 1 + L) if s > 0 else (fx1 + 1 - L), wt - lift), (apex_x + s * L, apex_y - lift)])
    far &= ~tri; near &= ~tri
    cover(sc, far, rramp, rst + (1 if s > 0 else -1), kind, seed + 4, marks=False)
    cover(sc, near, rramp, rst + (-1 if s > 0 else 1), kind, seed + 5, marks=False)
    sc.shade(near & ~grow_m(tri, 0), 0)
    for (x, y) in AK.line_pts(apex_x, apex_y, apex_x + s * L, apex_y - lift): sc.px(x, y, rramp, rst + 1); sc.px(x, y - 1, rramp, rst + 1)      # the ridge
    for k in (0, 1):                                                       # barge boards on the gable's two raking edges
        for (x, y) in AK.line_pts(fx0 - 1, wt + 1 - k, apex_x, apex_y - 1 - k): sc.px(x, y, 'wood_dark' if kind != 'thatch' else rramp, 3 - k if kind != 'thatch' else rst)
        for (x, y) in AK.line_pts(apex_x, apex_y - 1 - k, fx1 + 1, wt + 1 - k): sc.px(x, y, 'wood_dark' if kind != 'thatch' else rramp, 2 - k if kind != 'thatch' else rst - 1)
    # eave line along the lane wall
    for u in range(-1, L + 1):
        sc.px(tw.X(u), tw.Y(u, hw) + 1, 'wood_dark', 1); sc.px(tw.X(u), tw.Y(u, hw) + 2, 'wood_dark', 1)
    # chimney on the far slope, toward the back
    cxx = int(apex_x + s * (L - 6)) - 3; cyy = int(apex_y - lift + 2)
    ch = chimney(sc, cxx, cyy - 7, 6, cyy + 6, d['chim'][0], 3)
    # openings: the gable end gets windows, the lane wall the door under its hood and a window or two
    gx = int(apex_x)
    fl_h = (hw - 4) // floors
    for f in range(floors):                                               # a window on every floor of the gable end, the lowest with a box of flowers
        win_d(sc, d, gx - 4, gy - 4 - f * fl_h - 13 + (2 if f == 0 else 0), 8, 10, shut=False, box=(f == 0))
    win_d(sc, d, gx - 3, apex_y + 6, 6, 6, shut=False, box=False)
    du = 3
    tw.door(du, 7, 17, ramp=d['door'][0], st=3, frame='wood_dark', fst=1, hood=rramp if kind != 'thatch' else 'straw')
    tw.window(12, 7, 4, 9, trim=d['trim'][0], tst=d['trim'][1])
    for f in range(1, floors):
        for u in (4, 12): tw.window(u, 4 + f * fl_h + 3, 4, 8, trim=d['trim'][0], tst=d['trim'][1])
    img, lit, boxes = finish(sc, shadow=((fx0 + fx1) / 2.0 + s * 4, gy + 1.5, fw / 2.0 + 6, 2.2), glow_keep=_keep(seed))
    dxp = tw.X(du + 3); dyp = tw.Y(du + 3, 0)
    meta = {'door': [dxp - w // 2, dyp - (h - 2)], 'stand': [29 * s, -5], 'glass': boxes,      # out on the lane, a step from the door
            'smoke': [int(ch[0]) - w // 2, int(ch[1]) - (h - 2) - 1]}
    return img, lit, meta

def grow_m(m, n): return AK.grow(m, n) if n else m

# ------------------------------------------------------------------------------------------------ install
def build(cell, w, h):
    """The picture for one atlas cell: ('row3_l', 52, 91) -> (day, lit, meta)."""
    nm, face = cell.split('_'); i = int(nm[3:])
    if face in ('f', 'b'): return front_house(i, face, w, h)
    return end_house(i, face, w, h)

CELLS = ['row%d_%s' % (i, f) for i in range(12) for f in ('f', 'b', 'l', 'r')]

if __name__ == '__main__':
    import sys
    from art92_cityout_atlas import install
    install(CELLS, build, sheet_name='cityout_houses', only=sys.argv[1:] or None)
