# 1.7.0: Inkhaven, laid out by hand. Every lane, house, tree and cabbage of the town is set down here, in tiles from the middle of the
# square (x to the right, y down). Running this writes data/town.json, which src/city_plan.gd reads, and draws the whole town from above
# into /tmp/scn/town.png so it can be looked at while it is being laid out. After changing it, run the game's checks named _town170.
#
# How it hangs together: the square is where four old tracks met, so nothing about it is square. Gate Street comes down from the North
# Gate and bends round the Guild. Tavern Lane leaves to the west and climbs to the Old Quarter, a ring of crooked houses round a well.
# Baker's Row falls away south-west to the farms and the windmill. Harbor Street runs down to the quay, where the ships are. Mill Lane
# joins the two along the bottom, past the workshops, and the High Street goes on south past the mill pond to the orchards.
import json, math, os, random, sys
from PIL import Image, ImageDraw
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
P = json.load(open(ROOT + 'data/props.json')); B = json.load(open(ROOT + 'data/buildings_atlas.json'))
T = 16

roads, areas, props, houses = [], [], [], []
def road(name, kind, w, pts): roads.append({'n': name, 'k': kind, 'w': w, 'p': pts})
def area(kind, pts, rim=''): areas.append({'k': kind, 'p': pts, 'rim': rim})
def oval(kind, x, y, rx, ry, rim='', n=20, seed=1):
    r = random.Random(seed); area(kind, [[round(x + math.cos(i * math.tau / n) * rx * r.uniform(.92, 1.06), 2), round(y + math.sin(i * math.tau / n) * ry * r.uniform(.92, 1.06), 2)] for i in range(n)], rim)
def put(pid, x, y, w=0, h=0, solid=None):
    m = P[pid]; f = m.get('foot') or [0, 0]
    if not w: w = f[0] or {'bench': 2, 'flowerbed': 2, 'cart': 2, 'laundry': 3, 'planter': 1}.get(pid, 1)
    if not h: h = f[1] or 1
    if solid is None: solid = pid not in ('cabbages', 'crop_wheat', 'crop_barley', 'flower_r', 'flower_y', 'flower_w', 'flower_b', 'grass', 'fern', 'lily', 'reeds', 'cat', 'pumpkin', 'mushrooms')
    props.append([pid, x, y, w, h, 1 if solid else 0])
def house(style, x, y, back=False): houses.append([style, x, y, 'b' if back else ''])
def turn(g):
    """Each house is turned to the lane it stands on: its front to us if the lane runs below it, its back if the lane is above, side-on if the
    lane goes by to the left or right. (A lane below wins a near tie: a front door is worth seeing.)"""
    out = []
    for style, x, y, want in houses:
        near = {}
        for face, pts in (('f', [(x + i, y + 3 + k) for i in range(4) for k in range(9)]), ('b', [(x + i, y - 1 - k) for i in range(4) for k in range(9)]), ('l', [(x - 1 - k, y + i) for i in range(3) for k in range(9)]), ('r', [(x + 4 + k, y + i) for i in range(3) for k in range(9)])):
            d = [n for n, (a, b) in ((abs(a - x - 1) + abs(b - y - 1), (a, b)) for a, b in pts) if g[(b + OY) * GW + a + OX] in (1, 2, 3)]; near[face] = min(d) + {'f': -2, 'b': 1}.get(face, -1) if d else 99
        face = want or min(near, key=near.get)
        out.append(['row%d_%s' % (style, face), x + (1 if face == 'r' else 0), y - (1 if face in 'lr' else 0)])
    houses[:] = out
def row(pid, x, y, n, dx, dy=0):
    for i in range(n): put(pid, x + i * dx, y + i * dy)
def fence(x, y, w, h, gate=()):
    """A rail fence round a plot; gate: the places along it left open, as (x, y)."""
    for i in range(w):
        for yy in (y, y + h - 1):
            if (x + i, yy) not in gate: put('fence_meadow', x + i, yy)
    for j in range(1, h - 1):
        for xx in (x, x + w - 1):
            if (xx, y + j) not in gate: put('fencev_meadow', xx, y + j)

# ---------------------------------------------------------------- the ground
area('tile', [[-19, -5.6], [-8, -5.6], [7, -5.6], [8, -7], [17, -7], [18.4, -3], [16.6, 3], [14.4, 8], [7, 10.6], [-4, 10], [-12.6, 9], [-17, 4.6], [-19, 0]], 'cobble')      # Fountain Square
road('Gate Street', 'cobble', 1.7, [[-14, -38], [-14, -33], [-16, -28], [-21, -23], [-23, -15], [-22, -8], [-18, -2]])
road('Tavern Lane', 'cobble', 1.5, [[-17, 2], [-22, 3.4], [-30, 3.2], [-37, 1], [-41, -4]])
road('Old Quarter', 'cobble', 1.3, [[-44, -12], [-41, -17.5], [-33, -20.5], [-22, -22]])
oval('cobble', -43.5, -8, 5.2, 4.4, '', 18, 4)
road("Baker's Row", 'cobble', 1.4, [[-14, 7], [-19, 11.8], [-27, 13], [-33, 14.4], [-37, 19], [-38, 25]])
road('East Street', 'cobble', 1.6, [[16, 0], [22, 1.8], [29, 2.2], [36, 1.4], [44, 1.2], [51, -1], [55, -7]])
oval('tile', 43.5, 1.2, 8.6, 3.6, 'cobble', 22, 2)
road('Harbor Street', 'cobble', 1.6, [[13, 7.5], [17.6, 10.4], [24, 12.4], [31, 13], [37, 15.6], [43, 17.4]])
area('cobble', [[39.6, 13], [45.6, 11], [48.4, 15], [47.6, 22], [48.6, 30], [53, 37], [50, 40], [44.6, 36.6], [42.6, 29], [41.8, 21]])      # the quay
road('High Street', 'cobble', 1.5, [[-1, 9], [-3.2, 13], [-4.2, 18], [-3.6, 23], [-0.6, 28], [-1, 32], [-2, 34.6], [-8, 39], [-10, 45], [-8, 52]])
road('Mill Lane', 'cobble', 1.5, [[-39, 24.6], [-32, 25.4], [-24, 24.4], [-17, 23.6], [-8, 24.6], [0, 27], [9, 27.6], [18, 27], [25, 25.2], [33, 25], [38, 23.4], [43, 21.6]])
road('forecourt', 'cobble', 1.1, [[-15, 18.6], [-7, 18.8], [-4, 18]])
oval('tile', 9, 27, 10.6, 3.2, 'cobble', 26, 5)      # the plaza before the Grand Card Hall (1.14.0)
road('North Lane', 'cobble', 1.3, [[-22.6, -18], [-14, -18.4], [-5, -17.2], [4, -18.4], [13, -17.4], [21, -14.8], [28, -13.6], [32.6, -9], [34, -3], [33.4, 1]])
oval('cobble', 21.4, -8.6, 5.6, 3.6, '', 16, 7)
road('dock path', 'cobble', 1.1, [[16.6, -5.6], [19, -6.6], [22, -8]])
road('dock lane', 'cobble', 1.0, [[24, -11], [26, -13]])
# tracks of beaten earth
road('Wall Walk', 'path', .8, [[-13, -31], [-5, -29.4], [4, -31.4], [14, -30], [24, -26.6], [32, -21], [35, -13], [33, -9]])
road('Gallows Track', 'path', .8, [[-16, -29], [-26, -31], [-36, -28.6], [-42, -21], [-42, -16]])
road('field track', 'path', .9, [[-38, 25], [-42, 31], [-48, 35], [-57, 34.6], [-65, 30]])
road('west track', 'path', .8, [[-48, -7], [-54, -3], [-57, 6], [-53, 14], [-45, 19], [-38, 20.6]])
road('pond track', 'path', .7, [[-17, 24.6], [-14, 29], [-13.6, 34], [-16, 38.6], [-22, 40], [-29, 37.6], [-31, 32], [-29.6, 26]])
road('orchard track', 'path', .8, [[17, 24.6], [18, 30], [24, 34.6], [32, 36.6], [40, 41], [48, 42.6]])
road('south track', 'path', .8, [[-1, 35], [4, 38.6], [11, 39.6], [18, 38], [22, 35]])
road('head track', 'path', .8, [[50, 38.6], [55, 42], [61, 45]])
road('east track', 'path', .8, [[55, -7], [60, -12], [58, -20], [48, -26], [38, -25], [32, -21]])
road('east field', 'path', .7, [[51, 1.6], [58, 4], [66, 3]])
# water: the harbor, and the mill pond
area('water', [[90, 4], [72, 9.6], [58, 12], [48.6, 13.6], [48.4, 21.6], [49.4, 29.4], [54, 36], [60, 40], [68, 41], [90, 48]], '')
oval('water', -22, 32.6, 6.4, 4.0, '', 18, 9)
for (x, y, w, h) in ((47, 17, 9, 2), (48, 25, 11, 2), (53, 33, 8, 2)): area('bridge', [[x, y], [x + w, y], [x + w, y + h], [x, y + h]])      # three jetties

# ---------------------------------------------------------------- the shops
sites = {'guild': ['city2_guild', -20, -10], 'exchange': ['city2_exchange', 10, -11], 'tavern': ['city2_tavern', -32, -3], 'bakery': ['city2_bakery', -26, 7],
    'smith': ['city2_smith', 20, -4], 'apoth': ['city2_apoth', 19, 6], 'outfit': ['city2_outfit', 27, 7], 'market': ['npc_stall2_market', -14, 4], 'stable': ['npc_stall2_travel', -11, -34],
    'rival': ['city2_rival', -14, 13], 'arena': ['city2_arena', 38, -8]}
lots = {'tannery': [-35, 21], 'shed': [-28, 21], 'barn': [-22, 20], 'store': [18, 20], 'yard': [22, 21], 'works': [29, 21]}
hall = [1, 12, 16, 12]      # 1.14.0: the ground its picture covers: its front steps are at the foot of it, on the plaza
boards = {'guild': [-25, -17], 'tavern': [28, -17], 'bakery': [-34, 11], 'smith': [41, 13], 'outfit': [-7, 21], 'apoth': [18, 29]}

# ---------------------------------------------------------------- the houses, lane by lane
# North Lane, looking down on the backs of the shops
for (s, x, y) in ((0, -13, -24), (2, -7, -23), (7, -1, -23), (3, 6, -24), (10, 12, -23), (5, 18, -21), (8, 24, -20)): house(s, x, y)
# under the town wall
for (s, x, y) in ((2, 1, -36), (9, 9, -35), (6, 19, -32), (3, 27, -28), (8, -26, -36)): house(s, x, y)
# the Old Quarter: close together round the well, none of them in line
for (s, x, y) in ((4, -50, -18), (1, -47, -21), (6, -38, -15), (9, -53, -12), (0, -37, -10), (11, -57, -7), (3, -37, -25), (5, -31, -25), (8, -48, -28), (7, -34, -34)): house(s, x, y)
# Tavern Lane and Baker's Row
for (s, x, y, b) in ((2, -40, 4, 0), (10, -47, 1, 0), (5, -34, 6, 0), (8, -36, 9, 0), (3, -45, 11, 0), (0, -51, 21, 0), (6, -26, 15, 1)): house(s, x, y, bool(b))
# Mill Lane, the south side: backs to us
for (s, x, y) in ((2, -36, 27), (9, -11, 27), (4, -7, 30), (7, 3, 33), (1, 9, 34), (5, 21, 29), (10, 26, 27), (3, 32, 27)): house(s, x, y, True)
# Harbor Street and the quay: fishermen, chandlers, a customs house
for (s, x, y, b) in ((7, 34, 9, 0), (4, 39, 8, 0), (0, 32, 18, 0), (6, 37, 27, 0), (1, 38, 32, 0), (9, 44, 44, 0), (11, 23, 15, 1)): house(s, x, y, bool(b))
# east, beyond the Champions' Hall
for (s, x, y) in ((8, 52, -15), (2, 47, -21), (5, 38, -21), (0, 56, 0), (10, 51, -31)): house(s, x, y)
# down by the pond and the orchards
for (s, x, y) in ((8, -38, 32), (2, -11, 33), (3, 14, 33), (11, -17, 42), (5, -4, 42), (8, 25, 38), (6, 13, 42)): house(s, x, y)

# ---------------------------------------------------------------- what grows, and what was left lying about
# the square
put('fountain_square', -3, 1, 6, 2)
for (p, x, y) in (('bench', -8, 2), ('bench', 6, 2), ('bench', 0, 9), ('lamp', -17, -4), ('lamp', 16, -4), ('lamp', -7, -5), ('lamp', 6, -5), ('lamp', -11, 9), ('lamp', 6, 10), ('banner_meadow', -11, -5), ('banner_coast', 11, -5), ('hero_statue', -14, -3), ('tree_oak0', 18, 33),
    ('flowerbed', -6, 9), ('flowerbed', 2, 9), ('planter', 14, 4), ('planter', 14, 6)): put(p, x, y)
# the dock yard
for (p, x, y) in (('lamp', 26, -9), ('crate', 25, -7), ('crate', 26, -6), ('crates2', 17, -12), ('barrel', 15, -12)): put(p, x, y)
# round the guild and the Exchange
for (p, x, y) in (('tree_oak1', -26, -9), ('tree_oak0', -27, -13), ('bench', -26, -6), ('bush_green', -24, -4), ('tree_maple0', 30, -6), ('tree_oak0', 29, -10), ('hay_bale', 28, -3), ('barrel', 28, -1), ('lamp', 30, 0)): put(p, x, y)
# the tavern garden
for (p, x, y) in (('barrel_stack', -35, -1), ('bench', -23, -1), ('tree_blossom0', -36, -4), ('lamp', -24, 0), ('lamp', -34, 4), ('flowerbed', -27, 5)): put(p, x, y)
# the Old Quarter's well
for (p, x, y) in (('well', -44, -9), ('bench', -41, -7), ('bench', -48, -9), ('tree_maple0', -46, -4), ('lamp', -40, -11), ('lamp', -48, -12), ('pots', -47, -6), ('laundry', -52, 0), ('tree_oak0', -56, -14), ('tree_oak1', -61, -6), ('bush_green', -34, -7), ('tree_blossom0', -33, -13), ('tree_oak0', -30, -17), ('laundry', -30, -15), ('tree_maple0', -40, -20), ('tree_oak1', -54, -24), ('tree_oak0', -41, -32), ('tree_oak1', -20, -33), ('tree_oak0', -30, -29)): put(p, x, y)
# between North Lane and the wall: gardens and a small orchard
for (x, y) in ((-10, -27), (-6, -26), (11, -27), (15, -26), (5, -28), (6, -34), (23, -23), (29, -22), (32, -16), (15, -34), (25, -33), (33, -30)): put('tree_blossom0' if (x + y) % 3 else 'tree_oak0', x, y)
for (p, x, y) in (('flowerbed', -4, -26), ('flowerbed', 1, -26), ('well', 5, -23), ('bench', 17, -28), ('bush_green', 24, -31), ('hay_bale', 14, -20), ('lamp', -10, -20), ('lamp', 3, -20), ('lamp', 17, -19), ('lamp', 30, -16), ('lamp', -25, -20), ('lamp', -26, -12), ('lamp', -18, -31), ('bush_green', -24, -26), ('tree_oak1', -8, -13), ('tree_oak0', 17, -23)): put(p, x, y)
# Baker's Row: herbs and hens, and the lane down to the farms
for (p, x, y) in (('tree_blossom0', -30, 10), ('sacks', -27, 11), ('lamp', -30, 11), ('lamp', -22, 14), ('flowerbed', -20, 7), ('tree_oak0', -18, 14), ('tree_maple0', -20, 17), ('well', -41, 14), ('lamp', -40, 18), ('lamp', -41, 23), ('cider_press', -42, 7), ('tree_blossom0', -50, 6), ('tree_blossom0', -51, 10), ('tree_blossom0', -47, 7), ('tree_oak1', -53, 18), ('tree_oak0', -60, 12), ('bush_green', -48, 15)): put(p, x, y)
# the farms: wheat by the windmill, cabbages in rows, a pumpkin patch, all fenced
put('lm_windmill', -53, 28); fence(-60, 37, 13, 9, ((-54, 37), (-53, 37)))
for j in range(6):
    for i in range(10): put('crop_wheat', -59 + i, 39 + j)
for (x, y) in ((-49, 39), (-49, 41), (-49, 43)): put('stook', x, y)
fence(-45, 38, 11, 8, ((-41, 38), (-40, 38)))
for j in (0, 2, 4):
    for i in range(8): put('cabbages', -44 + i, 40 + j)
fence(-66, 18, 11, 9, ((-61, 26), (-60, 26)))
for (x, y) in ((-64, 20), (-61, 21), (-58, 20), (-63, 23), (-59, 23), (-57, 24)): put('pumpkin', x, y)
for (p, x, y) in (('hay_bale', -50, 30), ('hay_bale', -51, 31), ('cart', -50, 32), ('scarecrow_post', -46, 36), ('tree_oak1', -44, 28), ('tree_oak0', -68, 14), ('tree_oak1', -62, 5), ('tree_oak0', -66, -2), ('tree_maple0', -64, -12), ('tree_oak0', -61, -22), ('bush_green', -58, 16), ('barrel', -56, 33), ('sacks', -56, 31), ('tree_oak1', -36, 50), ('tree_oak0', -32, 44)): put(p, x, y)
# the mill pond: willows, reeds, a bench to sit on
for (p, x, y) in (('tree_willow1', -33, 30), ('tree_willow0', -15, 35), ('tree_willow1', -23, 42), ('bench', -20, 27), ('bench', -29, 35), ('rowboat', -24, 32), ('lily', -20, 33), ('lily', -18, 32), ('lily', -25, 35), ('reeds', -28, 31), ('reeds', -28, 33), ('reeds', -17, 30), ('reeds', -16, 32), ('reeds', -22, 29), ('reeds', -21, 36), ('reeds', -24, 36), ('flower_b', -14, 27), ('flower_w', -27, 28), ('lamp', -15, 26), ('laundry', -13, 37), ('bush_green', -33, 40), ('tree_oak1', -27, 46), ('tree_oak0', -22, 46)): put(p, x, y)
# the workshops on Mill Lane
for (p, x, y) in (('lumber_stack', -31, 22), ('log_pile', -43, 25), ('hide_line', -33, 19), ('barrel', -24, 22), ('apple_crates', 26, 20), ('barrel_stack', 34, 21), ('lamp', -20, 22), ('lamp', -10, 21), ('lamp', 20, 22), ('lamp', 36, 26), ('tree_oak0', -13, 21), ('tree_maple0', -15, 11), ('flowerbed', -5, 12), ('well', -4, 15), ('lamp', -4, 18), ('lamp', 3, 11)): put(p, x, y)
# the plaza before the Grand Card Hall, and the trees at its sides
for (p, x, y) in (('lamp', 1, 25), ('lamp', 17, 25), ('lamp', 3, 30), ('lamp', 15, 30), ('bench', 5, 30), ('bench', 12, 30), ('planter', 8, 30), ('planter', 10, 30), ('flowerbed', 1, 31), ('flowerbed', 16, 31), ('tree_blossom0', -1, 16), ('tree_blossom0', -1, 21), ('tree_blossom0', 18, 16), ('bush_green', 0, 13), ('bush_green', 18, 18), ('cart', 24, 23)): put(p, x, y)
# Harbor Street and the quay
for (p, x, y) in (('lamp', 26, 14), ('lamp', 40, 21), ('lamp', 47, 13), ('lamp', 47, 23), ('lamp', 48, 31), ('fish_rack', 43, 25), ('fish_rack', 43, 28), ('anchor', 46, 20), ('crates2', 44, 14), ('crate', 45, 14), ('barrel_stack', 43, 31), ('crate_stack', 45, 33), ('barrel', 42, 20), ('pots', 35, 13), ('planter', 25, 10), ('planter', 26, 10), ('tree_oak0', 30, 17), ('cat', 40, 19), ('cart', 40, 24), ('laundry', 33, 32), ('tree_maple0', 35, 36), ('bush_green', 31, 15)): put(p, x, y)
put('ship_moored', 50, 21); put('ship_moored', 61, 30); row('rowboat', 50, 16, 2, 3); put('rowboat', 51, 28); put('rowboat', 56, 32); put('lm_lighthouse', 62, 44); put('tree_oak1', 56, 47); put('tree_oak0', 52, 49); put('tree_oak0', 60, 50)
# the orchards, in rows that follow the slope
for j in range(3):
    for i in range(5): put('tree_blossom0' if (i + j) % 4 else 'tree_maple0', 23 + i * 5 + j * 2, 44 + j * 5 + i // 2)
for j in range(3):
    for i in range(3): put('tree_blossom0', 6 + i * 5 - j, 46 + j * 5)
for (p, x, y) in (('apple_crates', 31, 40), ('cart', 20, 41), ('bush_green', 29, 33), ('tree_oak1', 40, 48), ('tree_oak0', -12, 50), ('tree_oak1', -3, 50), ('tree_oak0', -20, 55), ('tree_oak1', -40, 55), ('tree_oak0', 2, 57)): put(p, x, y)
# round the Champions' Hall and out east
for (p, x, y) in (('banner_meadow', 36, 0), ('banner_crystal', 51, 0), ('lamp', 37, 5), ('lamp', 50, 4), ('statue', 40, 4), ('statue', 46, 4), ('bench', 42, 5), ('tree_oak0', 37, -15), ('tree_maple0', 51, -7), ('tree_oak1', 63, -4), ('tree_oak0', 65, -14), ('tree_oak1', 43, -29), ('tree_oak0', 60, -27), ('tree_oak1', 39, -31), ('tree_oak0', 60, -34), ('bush_green', 57, -17), ('laundry', 51, -20), ('tree_oak0', 64, 7), ('hay_bale', 60, 1), ('tree_blossom0', 52, 7), ('tree_blossom0', 47, 7), ('tree_oak1', 57, 9), ('lamp', 58, -10), ('lamp', 40, -23)): put(p, x, y)

# ---------------------------------------------------------------- the ground as the game lays it, for checking and for the picture
GW, GH, OX, OY = 200, 170, 100, 60
NAMES = ['meadow', 'path', 'cobble', 'tile', 'water', 'bridge']
def spline(p, step=.4):
    out = []; q = [p[0]] + p + [p[-1]]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]; n = max(2, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append([.5 * (2 * b[z] + (c[z] - a[z]) * t + (2 * a[z] - 5 * b[z] + 4 * c[z] - d[z]) * t2 + (3 * b[z] - a[z] - 3 * c[z] + d[z]) * t3) for z in (0, 1)])
    out.append(p[-1]); return out
def inside(p, x, y):
    c = False; j = len(p) - 1
    for i in range(len(p)):
        if (p[i][1] > y) != (p[j][1] > y) and x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]: c = not c
        j = i
    return c
def raster():
    g = bytearray(GW * GH)
    def stamp(kind):
        for r in roads:
            if r['k'] != kind: continue
            L = 0
            for k, (x, y) in enumerate(spline(r['p'])):
                w = r['w'] + .28 * math.sin(k * .21 + len(r['n'])) * (1 if kind == 'cobble' else .6)
                for ty in range(math.floor(y - w), math.ceil(y + w) + 1):
                    for tx in range(math.floor(x - w), math.ceil(x + w) + 1):
                        if (tx - x) ** 2 + (ty - y) ** 2 <= w * w + .3: g[(ty + OY) * GW + tx + OX] = NAMES.index(kind)
    def fill(kinds):
        for a in areas:
            if a['k'] not in kinds: continue
            xs = [p[0] for p in a['p']]; ys = [p[1] for p in a['p']]; put = []
            for ty in range(max(-OY, math.floor(min(ys))), min(GH - OY, math.ceil(max(ys)) + 1)):
                for tx in range(max(-OX, math.floor(min(xs))), min(GW - OX, math.ceil(max(xs)) + 1)):
                    if inside(a['p'], tx + .5, ty + .5): put.append((tx, ty))
            s = set(put)
            for (tx, ty) in put:
                k = a['k']
                if a['rim'] and any((tx + dx, ty + dy) not in s for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): k = a['rim']
                g[(ty + OY) * GW + tx + OX] = NAMES.index(k)
    stamp('path'); stamp('cobble'); fill(('cobble', 'tile')); fill(('water',)); fill(('bridge',)); return g

def main():
    g = raster(); turn(g); at = lambda x, y: NAMES[g[(y + OY) * GW + x + OX]] if -OX <= x < GW - OX and -OY <= y < GH - OY else 'meadow'; bad = []; taken = {}
    def claim(what, x, y, w, h, street_ok=False):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                k = at(xx, yy)
                if k == 'water' and what.split()[0] not in ('ship_moored', 'rowboat', 'lily', 'reeds', 'anchor'): bad.append('%s stands in the water at %d,%d' % (what, xx, yy))
                if not street_ok and k in ('cobble', 'path', 'bridge'): bad.append('%s stands in a lane at %d,%d' % (what, xx, yy))
                if (xx, yy) in taken: bad.append('%s stands on %s at %d,%d' % (what, taken[(xx, yy)], xx, yy))
                taken[(xx, yy)] = what
    claim('your shop', -10, -11, 20, 6, True); claim('blimp', 18, -11, 6, 5, True)
    for k, s in sites.items(): b = B[s[0]]; claim(k, s[1], s[2], b['tw'], b['th'], k in ('market', 'stable', 'guild', 'exchange'))
    for k, s in lots.items(): claim(k, s[0], s[1], 4, 2)
    claim('grand hall', *hall)
    for h in houses: b = B[h[0]]; claim('house ' + h[0], h[1], h[2], b['tw'], b['th'])
    for p in props: claim(p[0], p[1], p[2], p[3], p[4], p[0] in ('fountain_square', 'bench', 'lamp', 'banner_meadow', 'banner_coast', 'banner_crystal', 'planter', 'hero_statue', 'statue', 'crate', 'crates2', 'barrel', 'anchor', 'flowerbed', 'crate_stack', 'barrel_stack', 'fish_rack', 'cart', 'rowboat', 'well', 'cat', 'pots'))
    # tufts, ferns and wild flowers in the open grass, thicker along the lanes and in drifts of one kind, as they grow
    r = random.Random(17); n0 = len(props)
    for _ in range(150):
        cx, cy = r.randint(-62, 62), r.randint(-34, 50); kind = r.choice(['flower_w', 'flower_y', 'flower_r', 'flower_b', 'grass', 'grass', 'grass', 'fern'])
        for k in range(r.randint(2, 5)):
            x, y = cx + r.randint(-2, 2), cy + r.randint(-2, 2)
            if at(x, y) == 'meadow' and (x, y) not in taken and math.hypot(x, y) < 68 and not any((x + a, y + b) in taken and taken[(x + a, y + b)].split()[0] in ('crop_wheat', 'cabbages') for a in (-1, 0, 1) for b in (-1, 0, 1)): props.append([kind, x, y, 1, 1, 0]); taken[(x, y)] = kind
    print(len(props) - n0, 'wild plants'); json.dump({'note': 'Written by art_src/town_plan.py: change it there.', 'roads': roads, 'areas': areas, 'sites': sites, 'lots': lots, 'hall': hall, 'boards': boards, 'houses': houses, 'props': props}, open(ROOT + 'data/town.json', 'w'), separators=(',', ':'))
    print({f: sum(h[0].endswith(f) for h in houses) for f in 'fblr'}); print(len(houses), 'houses', len(props), 'props', len(roads), 'lanes'); print('\n'.join(sorted(set(bad))[:60])); draw(g, at)

def draw(g, at):
    S = 8; x0, y0, x1, y1 = -80, -44, 84, 66; im = Image.new('RGB', ((x1 - x0) * T, (y1 - y0) * T), (28, 60, 110)); d = ImageDraw.Draw(im)
    col = {'meadow': (86, 148, 62), 'path': (160, 118, 76), 'cobble': (132, 132, 142), 'tile': (196, 170, 128), 'water': (44, 96, 168), 'bridge': (150, 104, 60)}
    for y in range(y0, y1):
        for x in range(x0, x1):
            rc = math.hypot(x, y) / 84
            if rc > .93 or y < -44: continue
            c = (226, 204, 150) if rc > .9 else ((90, 90, 100) if y in (-37, -36) and abs(x + 14) > 1 else col[at(x, y)]); c = tuple(v + ((x + y) % 2) * 4 for v in c)
            d.rectangle([(x - x0) * T, (y - y0) * T, (x - x0) * T + 15, (y - y0) * T + 15], fill=c)
    pr = Image.open(ROOT + 'assets/world/props.png').convert('RGBA'); bl = Image.open(ROOT + 'assets/buildings/buildings.png').convert('RGBA'); L = []
    def spr(sheet, m, x, y, w, h): L.append((y + h, x, sheet.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])), int((x + w / 2 - x0) * T - m['w'] / 2), int((y + h - y0) * T - m['h'] + 2)))
    for k, s in sites.items(): b = B[s[0]]; spr(bl, b, s[1], s[2], b['tw'], b['th'])
    for h in houses: b = B[h[0]]; spr(bl, b, h[1], h[2], b['tw'], b['th'])
    spr(bl, B['shop_5'], -3, -8, 6, 3); spr(bl, B['blimp_dock'], 19, -10, 4, 2)
    for p in props: spr(pr, P[p[0]], *p[1:5])
    gh = Image.open(ROOT + 'assets/world/grand_hall_12.png').convert('RGBA'); L.append((hall[1] + hall[3], hall[0], gh, int((hall[0] + hall[2] / 2 - x0) * T - gh.width / 2), int((hall[1] + hall[3] - y0) * T - gh.height + 4)))
    for o in sorted(L, key=lambda q: q[0]): im.paste(o[2], (o[3], o[4]), o[2])
    for k, s in list(lots.items()): d.rectangle([(s[0] - x0) * T, (s[1] - 3 - y0) * T, (s[0] + 4 - x0) * T, (s[1] + 2 - y0) * T], fill=(150, 90, 60), outline=(20, 10, 10))
    for k, s in boards.items(): d.rectangle([(s[0] - x0) * T, (s[1] - y0) * T, (s[0] + 1 - x0) * T, (s[1] + 1 - y0) * T], fill=(255, 220, 90))
    im.save('/tmp/scn/town_full.png'); im.resize((im.width * 5 // 8, im.height * 5 // 8), Image.LANCZOS).save('/tmp/scn/town.png')

if __name__ == '__main__': main()
