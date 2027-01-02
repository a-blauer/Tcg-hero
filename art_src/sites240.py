#!/usr/bin/env python3
"""The places under the shop where people live who attack you: towns, forts and temples, works, outposts.
Writes data/sites.json: the plans (how each lies, tile by tile, and what stands where) and the skins (what each layer builds with). src/dig_sites.gd sets them down.
    python3 art_src/sites240.py            writes it, after checking every plan: nothing stands in a wall or on something else, and all of it can be reached
    python3 art_src/sites240.py look town_a meadow [out.png]     a quick picture of one plan with one layer's pieces (the game's own light and rock are not in it)
A plan is drawn from the front, as everything here is: houses face down, so a street runs in front of them and rock or a wall stands behind them.
Floors:  . yard  : road  , square  _ planks  " green  ~ what flows here  = bridge  c carpet  t tile  m marble  b brick  s water to the knee  + doorway  % gate
         # wall nobody can break  (blank) the rock that is there"""
import json, math, os, random, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = json.load(open(ROOT + '/data/props.json'))
ZONES = ['meadow', 'forest', 'autumn', 'coast', 'swamp', 'fungal', 'steppe', 'desert', 'barrens', 'volcanic', 'crystal', 'tundra']
OPEN = set('.:,_"~=ctmbsyf+%')
SUFFIX = {'hut': 'hut_', 'round': 'hut_round_', 'hall': 'hall_', 'store': 'store_', 'tower': 'tower_', 'tent': 'tent_', 'pen': 'pen_', 'totem': 'totem_', 'banner': 'banner_', 'fence': 'fence_', 'fencev': 'fencev_',
          'wall': 'wall_', 'wallv': 'wallv_', 'gatehouse': 'gate_', 'rack': 'rack_', 'spit': 'spit_'}
# roles whose piece differs from layer to layer in size: how much room each keeps, [tiles to the left, wide, tiles up]
ROOM = {'big': [-4, 8, 2], 'mid': [-2, 5, 2], 'machine': [-3, 6, 2], 'stall': [-2, 4, 1], 'work': [-1, 3, 1], 'yard': [-1, 2, 1], 'altar': [-3, 6, 2], 'tomb': [-1, 2, 1], 'column': [0, 1, 1], 'lamp': [0, 1, 1], 'box': [0, 1, 1],
        'stack': [-1, 2, 1], 'grow': [0, 1, 1], 'tree': [0, 1, 1], 'rock': [0, 1, 1], 'litter': [0, 1, 1], 'crop': [0, 1, 1], 'sconce': [0, 1, 0], 'torch': [0, 1, 0], 'weapon': [-1, 3, 1], 'shelf': [-1, 2, 1], 'table': [-3, 6, 2],
        'seat': [0, 1, 0], 'keg': [-1, 2, 1], 'cage': [0, 1, 1], 'rug': [-2, 4, 0], 'pole': [0, 1, 1], 'plant': [0, 1, 1], 'statue': [0, 1, 1], 'fallen': [-1, 2, 1], 'gear': [0, 1, 1], 'sleep': [-1, 2, 0], 'pit': [-2, 5, 4], 'shrine': [-1, 3, 1],
        'ship': [-4, 8, 2], 'boat': [-1, 2, 1], 'candle': [0, 1, 1], 'throne': [0, 1, 1], 'loot': [-1, 2, 1], 'machine2': [-2, 4, 2], 'heap': [-1, 3, 1], 'dig': [-2, 5, 4], 'cart': [0, 1, 1], 'scaffold': [0, 1, 1], 'ore': [-1, 3, 1], 'scare': [0, 1, 1]}


STAY = ('torch', 'sconce', 'rug', 'gatehouse', 'wall', 'wallv', 'tower', 'hall', 'big', 'machine', 'litter', 'grow', 'grave_open', 'dig', 'ship')      # what stands just there or not at all


class Plan:
    def __init__(s, name, w, h, kind, seed=1):
        s.name, s.w, s.h, s.kind = name, w, h, kind
        s.g = [[' '] * w for _ in range(h)]; s.things = []; s.packs = []; s.gates = []; s.chests = []; s.traps = []; s.rolls = []; s.cards = []; s.enter = []; s.r = random.Random(seed); s.taken = {}; s.free = set()

    # ---- ground
    def set(s, x, y, ch, over=True):
        if 0 <= x < s.w and 0 <= y < s.h and (over or s.g[y][x] == ' '): s.g[y][x] = ch
    def rect(s, x, y, w, h, ch, over=True):
        for j in range(y, y + h):
            for i in range(x, x + w): s.set(i, j, ch, over)
        return s
    def blob(s, x0, y0, x1, y1, ch, r=3, rough=0.9, over=True):
        """Open ground with rounded, uneven edges, from one corner to the other (both inside it)."""
        cx, cy, a, b = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2, (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2
        ph = [s.r.uniform(0, 6.28) for _ in range(4)]
        for y in range(y0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2):
                dx, dy = abs(x + .5 - cx) - (a - r), abs(y + .5 - cy) - (b - r)
                d = math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - r       # a rounded box: below 0 is inside
                an = math.atan2(y - cy, x - cx)
                if d + rough * (0.45 * math.sin(an * 5 + ph[0]) + 0.35 * math.sin(an * 9 + ph[1]) + 0.25 * math.sin(x * 0.9 + y * 1.3 + ph[2])) < 0.05: s.set(x, y, ch, over)
        return s
    def road(s, pts, wide, ch, over=True, wob=0.0):
        """A way from point to point, so many tiles wide."""
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(max(abs(bx - ax), abs(by - ay)) * 2) + 1
            for k in range(n + 1):
                x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
                if wob: y += wob * math.sin(x * 0.35 + ay); x += wob * 0.5 * math.sin(y * 0.3 + ax)
                r = wide / 2
                for j in range(int(math.floor(y - r + .5)), int(math.floor(y + r + .5))):
                    for i in range(int(math.floor(x - r + .5)), int(math.floor(x + r + .5))): s.set(i, j, ch, over)
        return s
    def paint(s, ch, onto, x0, y0, x1, y1):
        """Changes what is already open here to another floor."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < s.w and 0 <= y < s.h and s.g[y][x] in onto: s.g[y][x] = ch
        return s
    def brick(s, t=2, up=3):
        """A wall round everything that is open: so thick at the sides and below, and thicker above, where its face is seen."""
        was = [r[:] for r in s.g]
        for y in range(s.h):
            for x in range(s.w):
                if was[y][x] != ' ': continue
                if any(0 <= x + i < s.w and 0 <= y + j < s.h and was[y + j][x + i] in OPEN and was[y + j][x + i] != 'o' for j in range(-t, up + 1) for i in range(-t, t + 1)): s.g[y][x] = '#'
        return s

    # ---- what stands on it
    def foot(s, role, x, y):
        if role in ROOM: a, w, u = ROOM[role]; return [(x + a + i, y - j) for j in range(max(u, 1)) for i in range(w)]
        m = P[SUFFIX[role] + 'meadow'] if role in SUFFIX else P[role]; f = m.get('foot') or [1, 1]
        return [(x - f[0] // 2 + i, y - j) for j in range(f[1]) for i in range(f[0])]
    def aside(s, role, x, y):
        """A small piece that has no room where it is meant to stand goes a step or two aside."""
        def fits(i, j): return all(0 <= q[0] < s.w and 0 <= q[1] < s.h and q not in s.taken and s.g[q[1]][q[0]] in OPEN and (s.g[q[1]][q[0]] != '~' or role in ('ship', 'boat', 'big')) for q in s.foot(role, i, j))
        for d, dx, dy in sorted((math.hypot(a, b), a, b) for a in range(-3, 4) for b in range(-3, 4)):
            if d <= 3.2 and fits(x + dx, y + dy): return x + dx, y + dy
        return x, y
    def put(s, role, *at, loose=False, flip=False):
        for (x, y) in at:
            if role not in STAY: x, y = s.aside(role, x, y)
            solid = not (role in ('torch', 'sconce', 'rug', 'gatehouse', 'litter', 'grow') or role.startswith('rug') or role.startswith('furrow') or role.startswith('sconce') or role in ('torch', 'grave_open', 'dig_pit', 'dig_pit_slate'))
            if solid:
                for q in s.foot(role, x, y):
                    if q in s.taken: s.say('%s at %d,%d stands on %s' % (role, x, y, s.taken[q]))
                    if not (0 <= q[0] < s.w and 0 <= q[1] < s.h) or s.g[q[1]][q[0]] not in OPEN: s.say('%s at %d,%d stands in the wall (%d,%d)' % (role, x, y, *q))
                    elif s.g[q[1]][q[0]] == '~' and role not in ('ship', 'boat', 'big'): s.say('%s at %d,%d stands in the water' % (role, x, y))
                    s.taken[q] = role
            s.things.append([role, x, y])
        return s
    def line(s, role, x0, x1, y, step, flip=False):
        return s.put(role, *[(x, y) for x in range(x0, x1 + 1, step)])
    def wallrow(s, x0, x1, y):
        """Stakes from x0 to x1 (pieces of three tiles)."""
        return s.put('wall', *[(x, y) for x in range(x0 + 1, x1, 3)])
    def scatter(s, role, n, x0, y0, x1, y1, on='.:,"', gap=1.6):
        """So many of them about this stretch of ground, wherever there is room."""
        k = 0
        for _ in range(n * 40):
            if k >= n: break
            x, y = s.r.randint(x0, x1), s.r.randint(y0, y1)
            if s.g[y][x] not in on or any(s.g[j][i] not in OPEN for (i, j) in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= i < s.w and 0 <= j < s.h): continue
            f = s.foot(role, x, y)
            if any(q in s.taken or s.g[q[1]][q[0]] not in on for q in f): continue
            if any(math.hypot(x - t[0], y - t[1]) < gap for t in s.taken): continue
            s.put(role, (x, y)); k += 1
        return s

    # ---- who lives there
    def pack(s, n, who, at, **more):
        """Some who keep together. who: f0 the common ones, f1 who shoot, f2 a captain, f3 the big ones, f4 the quick ones, b a beast they keep, v vermin, L the leader; ! after one: a lookout with a horn, * an old hand."""
        assert len(who) == len(at), (s.name, n)
        s.packs.append(dict(n=n, who=[[w, x, y] for w, (x, y) in zip(who, at)], **more)); return s
    def gate(s, x, y, need, look='', wide=3):
        """A gate across a doorway: it opens when these packs are beaten ('L': the leader)."""
        s.gates.append({'x': x, 'y': y, 'wide': wide, 'need': need, 'look': look}); return s
    def chest(s, x, y, rank, lock=None):
        if (x, y) in s.taken: s.say('chest at %d,%d stands on %s' % (x, y, s.taken[(x, y)]))
        s.chests.append([x, y, rank, lock or '']); s.taken[(x, y)] = 'chest'; return s
    def trap(s, *at, phase=0.0):
        for k, (x, y) in enumerate(at): s.traps.append([x, y, round(phase + 0.0 * k, 2)])
        return s
    def roll(s, *pts, rest=6.0): s.rolls.append({'path': [list(p) for p in pts], 'rest': rest}); return s
    def card(s, *at): s.cards += [list(a) for a in at]; return s
    def door(s, x, y, way='S'): s.enter.append([x, y, way]); return s

    # ---- a few more lamps where no light reaches yet
    LIT = {'lamp': 7.0, 'bonfire': 9.0, 'campfire': 6.5, 'brazier': 6.5, 'torch': 6.5, 'sconce': 5.5, 'altar': 7.0, 'candle': 6.0}
    def light(s, most, role='lamp'):
        ground = [(x, y) for y in range(s.h) for x in range(s.w) if s.g[y][x] in OPEN]; on = [(t[1], t[2], s.LIT[t[0]]) for t in s.things if t[0] in s.LIT]; near = lambda a, b, r: math.hypot(a[0] - b[0], a[1] - b[1]) <= r
        stands = [(t[1], t[2]) for t in s.things]; folk = [(f[1], f[2]) for p in s.packs for f in p['who']]
        for _ in range(most):
            dark = [q for q in ground if not any(near(q, o, o[2]) for o in on)]; best = None; n = 0
            for q in ground:
                if s.g[q[1]][q[0]] in '~:=+%' or q in s.taken or any(near(q, o, 1.5) for o in stands + folk): continue
                if any(not (0 <= q[0] + i < s.w) or not (0 <= q[1] + j < s.h) or s.g[q[1] + j][q[0] + i] not in OPEN or (q[0] + i, q[1] + j) in s.taken for i, j in ((1, 0), (-1, 0), (0, 1))): continue
                k = sum(near(q, d, 6.5) for d in dark)
                if k > n: n = k; best = q
            if n < 16: break
            s.put(role, best); stands.append(best); on.append((best[0], best[1], s.LIT[role]))
        return s

    # ---- a patrol's way: it walks straight from one point to the next, so there is one wherever something stands in between
    def straight(s, a, b, ok):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) * 6) + 1
        for k in range(n + 1):
            x, y = a[0] + .5 + (b[0] - a[0]) * k / n, a[1] + .5 + (b[1] - a[1]) * k / n
            if any((math.floor(x + i), math.floor(y + j)) not in ok for i in (-.46, .46) for j in (-.4, .4)): return False
        return True
    def walk(s, pts, ok):
        import heapq
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            a, b = tuple(a), tuple(b); cost = {a: 0.0}; frm = {}; q = [(0.0, a)]
            while q:
                _, c = heapq.heappop(q)
                if c == b: break
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        e = (c[0] + i, c[1] + j)
                        if (i, j) == (0, 0) or e not in ok or (c[0] + i, c[1]) not in ok or (c[0], c[1] + j) not in ok: continue
                        v = cost[c] + math.hypot(i, j) * (1.0 + 0.35 * sum((e[0] + m, e[1] + n) not in ok for m in (-1, 0, 1) for n in (-1, 0, 1)))      # a step away from walls and tables, if there is room
                        if v < cost.get(e, 1e9): cost[e] = v; frm[e] = c; heapq.heappush(q, (v + math.hypot(e[0] - b[0], e[1] - b[1]), e))
            if b not in cost: s.say('no way from %s to %s' % (a, b)); return pts
            way = [b]
            while way[-1] != a: way.append(frm[way[-1]])
            way.reverse(); at = 0; out.append(list(a))
            while at < len(way) - 1:
                to = next(k for k in range(len(way) - 1, at, -1) if k == at + 1 or s.straight(way[at], way[k], ok)); at = to
                if at < len(way) - 1: out.append(list(way[at]))
        return out

    bad = []
    def say(s, t): Plan.bad.append('%s: %s' % (s.name, t))
    def check(s):
        solid = set(s.taken); start = [(e[0], e[1]) for e in s.enter]; seen = set(start); q = list(start)
        if not start: s.say('no way in')
        for (x, y) in start:
            if s.g[y][x] not in OPEN: s.say('the way in lies in the wall')
        while q:
            x, y = q.pop()
            for i, j in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= i < s.w and 0 <= j < s.h and (i, j) not in seen and (i, j) not in solid and s.g[j][i] in OPEN and s.g[j][i] != '~': seen.add((i, j)); q.append((i, j))
        near = lambda x, y: any((x + i, y + j) in seen for i in (-1, 0, 1) for j in (-1, 0, 1))
        for p in s.packs:
            for w, x, y in p['who']:
                if (x, y) not in seen: s.say('pack %s: %s at %d,%d cannot be reached (%s %s)' % (p['n'], w, x, y, s.g[y][x], s.taken.get((x, y), '')))
            for x, y in p.get('route', []):
                if (x, y) not in seen: s.say('pack %s: its way goes through %d,%d (%s)' % (p['n'], x, y, s.taken.get((x, y), s.g[y][x])))
            if p.get('route') and all(tuple(q) in seen for q in p['route']): p['route'] = s.walk([tuple(q) for q in p['route']], seen)
        for c in s.chests:
            if not any((c[0] + i, c[1] + j) in seen for i, j in ((1, 0), (-1, 0), (0, 1))): s.say('chest at %d,%d cannot be reached' % (c[0], c[1]))
            if s.g[c[1]][c[0]] not in OPEN: s.say('chest at %d,%d stands in the wall' % (c[0], c[1]))
        for t in s.things:
            if t[0] in ('torch', 'sconce') and (s.g[t[2]][t[1]] not in OPEN or (t[2] > 0 and s.g[t[2] - 1][t[1]] in OPEN)): s.say('%s at %d,%d does not hang on a wall' % (t[0], t[1], t[2]))
        # some of what stands about in a yard is three or four tiles wide and the rest two: how wide it may be here (a fourth number, if that is less than four)
        busy = set(s.taken) | {(f[1], f[2]) for p in s.packs for f in p['who']}
        for p in s.packs:
            way = p.get('route') or []
            for a, b in zip(way, way[1:] + way[:1]):
                n = int(math.hypot(b[0] - a[0], b[1] - a[1]) * 4) + 1
                for k in range(n + 1): busy |= {(math.floor(a[0] + .5 + (b[0] - a[0]) * k / n + i), math.floor(a[1] + .5 + (b[1] - a[1]) * k / n + j)) for i in (-.46, .46) for j in (-.4, .4)}
        free = lambda x, y: 0 <= x < s.w and (x, y) not in busy and s.g[y][x] in OPEN and s.g[y][x] != '~'
        for t in s.things:
            if t[0] != 'yard': continue
            wide = 2
            if free(t[1] + 1, t[2]): wide = 4 if free(t[1] - 2, t[2]) else 3
            if wide < 4: t.append(wide)
            busy |= {(t[1] + 1, t[2])} if wide > 2 else set(); busy |= {(t[1] - 2, t[2])} if wide > 3 else set()
        s.n_open = sum(ch in OPEN for r in s.g for ch in r)
    def out(s):
        return {'kind': s.kind, 'w': s.w, 'h': s.h, 'rows': [''.join(r) for r in s.g], 'things': s.things, 'packs': s.packs, 'gates': s.gates, 'chests': s.chests, 'traps': s.traps, 'rolls': s.rolls, 'cards': s.cards, 'enter': s.enter}


# ==================================================================== towns
def town_a():
    """A town on both sides of a canal: the gate and the lower street in front, two bridges, the square, and the leader's hall at the back."""
    s = Plan('town_a', 68, 54, 'town', 3)
    s.blob(20, 10, 48, 18, ','); s.rect(30, 8, 9, 3, ',')                                   # the yard of the hall
    s.road([(34, 17), (34, 23)], 7, ':'); s.blob(16, 22, 52, 32, ',', 4)                    # the way down to the square
    s.blob(2, 13, 14, 30, '.', 3); s.blob(54, 13, 66, 30, '.', 3)                           # the quarters on both sides
    s.road([(12, 26), (19, 27)], 4, ':'); s.road([(50, 27), (57, 26)], 4, ':')
    s.road([(7, 15), (7, 9), (20, 13)], 3, '.'); s.road([(48, 13), (58, 9), (61, 15)], 3, '.')      # alleys round the back, up to the hall
    s.blob(3, 32, 65, 38, '.', 2, 0.6)
    for x in range(0, 68):                                                                  # the canal
        m = 35 + 1.1 * math.sin(x * 0.17 + 0.8)
        for y in range(54):
            if abs(y + .5 - m) < 1.7 and 3 < x < 65 and s.g[y][x] != ' ': s.g[y][x] = '~'
    s.blob(5, 38, 63, 46, '.', 3)
    s.rect(19, 32, 4, 7, '='); s.rect(45, 32, 4, 7, '=')
    s.road([(8, 42), (60, 42)], 3, ':'); s.road([(21, 31), (21, 42)], 3, ':', wob=0); s.road([(47, 31), (47, 42)], 3, ':'); s.rect(19, 33, 4, 5, '='); s.rect(45, 33, 4, 5, '=')
    s.rect(27, 45, 15, 9, '.'); s.road([(34, 42), (34, 53)], 3, ':')
    # the hall
    s.put('hall', (34, 10)).put('banner', (29, 11), (39, 11)).put('brazier', (30, 13), (38, 13)).put('store', (25, 12), (43, 12)).put('totem', (21, 14), (47, 14))
    s.put('stack', (28, 12)).put('box', (23, 13), (45, 13), (46, 16), (22, 16)).put('torch', (23, 10), (42, 10)).put('lamp', (31, 18), (37, 18)).put('fence', (24, 17), (25, 17), (26, 17), (42, 17), (43, 17), (44, 17))
    # the square
    s.put('big', (34, 28)).put('hut', (21, 24), (27, 24), (42, 24), (48, 24)).put('bonfire', (26, 28), (42, 28)).put('lamp', (17, 28), (51, 28), (31, 24), (38, 24), (24, 31), (44, 31))
    s.put('stall', (30, 31), (38, 31)).put('box', (24, 25), (45, 25), (28, 30), (40, 30), (18, 25)).put('seat', (25, 30), (27, 30), (41, 30), (43, 30)).put('yard', (50, 30), (19, 30)).put('banner', (18, 31), (50, 32))
    # the quarters
    s.put('hut', (5, 16), (11, 16), (57, 16), (63, 16)).put('round', (5, 22), (64, 22)).put('store', (11, 22), (57, 22)).put('pen', (5, 29), (63, 29)).put('lamp', (8, 18), (60, 18), (9, 28), (59, 28))
    s.put('rack', (10, 25), (60, 25)).put('spit', (8, 24), (62, 25)).put('yard', (4, 18), (65, 18), (12, 29), (56, 29)).put('box', (13, 19), (3, 24), (55, 19), (65, 25), (9, 20), (59, 20)).put('stack', (13, 24), (55, 25))
    s.put('box', (13, 11), (52, 12))
    # the lower street
    s.put('tent', (11, 40), (15, 40), (53, 40), (58, 40)).put('rack', (8, 40), (56, 45)).put('hut', (10, 45)).put('round', (60, 46)).put('fence', *[(x, 39) for x in (25, 26, 27, 28, 40, 41, 42, 43)])
    s.put('lamp', (18, 41), (24, 41), (44, 41), (50, 41), (31, 44), (38, 44), (14, 45), (54, 44)).put('stack', (14, 46), (55, 42)).put('box', (16, 46), (17, 45), (51, 46), (52, 45), (6, 43), (62, 41), (34, 39))
    s.put('yard', (22, 46), (46, 46)).put('work', (26, 46), (42, 46)).put('weapon', (50, 40)).put('dummy', (19, 46)).put('campfire', (57, 44)).put('seat', (29, 41), (39, 41))
    # the gate
    s.put('tower', (28, 48), (41, 48)).put('wall', (30, 48), (38, 48)).put('gatehouse', (34, 48)).put('spikes', (29, 51), (39, 51)).put('pole', (32, 50), (36, 50)).put('lamp', (32, 46), (36, 46))
    s.pack(1, ['f0', 'f0', 'f1!'], [(32, 45), (36, 45), (30, 46)], alarm=1)
    s.pack(2, ['f1', 'f0', 'f0'], [(20, 43), (18, 43), (16, 43)], route=[(10, 42), (33, 41), (59, 42), (34, 43)])
    s.pack(3, ['f0', 'f1'], [(10, 43), (12, 44)]).pack(4, ['f0', 'f0'], [(58, 42), (60, 43)])
    s.pack(5, ['f3'], [(21, 31)]).pack(6, ['f0', 'f1'], [(46, 31), (48, 31)])
    s.pack(7, ['f0', 'f0', 'f1'], [(25, 27), (27, 29), (29, 27)]).pack(8, ['f4', 'f4'], [(41, 26), (44, 29)])
    s.pack(9, ['f0', 'f1', 'b'], [(8, 21), (7, 25), (9, 26)]).pack(10, ['f0', 'f3'], [(60, 21), (58, 26)])
    s.pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(34, 13), (31, 14), (37, 14), (32, 20), (36, 20)])
    s.chest(41, 11, 5, 'L').chest(4, 25, 2).chest(64, 25, 2).chest(7, 10, 1).chest(58, 10, 3)
    s.scatter('grow', 16, 3, 13, 65, 46).scatter('litter', 9, 3, 13, 65, 47)
    return s.door(34, 53)


def town_b():
    """A round square with something great in the middle of it, two ponds, a quarter in each corner, and the hall to the north."""
    s = Plan('town_b', 66, 54, 'town', 5)
    s.blob(15, 16, 50, 39, ',', 10, 0.8); s.blob(20, 9, 46, 14, ',', 3); s.rect(29, 7, 9, 3, ','); s.road([(33, 13), (33, 19)], 7, ':')
    s.blob(2, 13, 14, 25, '.', 3); s.blob(52, 13, 63, 25, '.', 3); s.blob(2, 30, 14, 42, '.', 3); s.blob(52, 30, 63, 42, '.', 3)
    s.road([(12, 21), (20, 23)], 4, ':'); s.road([(54, 21), (46, 23)], 4, ':'); s.road([(12, 35), (19, 33)], 4, ':'); s.road([(54, 35), (47, 33)], 4, ':'); s.road([(7, 24), (7, 32)], 3, '.'); s.road([(58, 24), (58, 32)], 3, '.')
    s.blob(20, 32, 26, 36, '~', 2); s.blob(41, 32, 47, 36, '~', 2); s.road([(33, 37), (33, 53)], 5, ':'); s.rect(26, 43, 15, 11, '.'); s.road([(33, 38), (33, 53)], 3, ':')
    for k in range(40):                                                                     # a paved ring round the middle
        an = k * math.tau / 40; s.paint(':', ',', int(33 + 11 * math.cos(an)), int(27 + 7.4 * math.sin(an)), int(34 + 11 * math.cos(an)), int(28 + 7.4 * math.sin(an)))
    s.put('hall', (33, 9)).put('brazier', (29, 12), (37, 12)).put('banner', (28, 10), (38, 10)).put('store', (24, 11), (42, 11)).put('totem', (21, 12), (45, 12)).put('box', (26, 12), (40, 12), (22, 14), (44, 13)).put('lamp', (29, 15), (37, 15))
    s.put('big', (33, 29)).put('lamp', (27, 25), (39, 25), (27, 31), (39, 31), (18, 27), (48, 27), (30, 38), (36, 38)).put('hut', (21, 18), (45, 18)).put('round', (26, 18), (40, 18)).put('bonfire', (22, 27), (44, 27)).put('seat', (20, 28), (24, 28), (42, 28), (46, 28))
    s.put('stall', (29, 34), (37, 34)).put('box', (17, 31), (49, 31), (18, 23), (48, 23), (31, 35), (35, 35)).put('tree', (17, 25), (49, 25), (18, 36), (48, 36)).put('grow', (21, 31), (25, 37), (42, 31), (46, 37), (27, 34), (40, 35))
    for dx in (0, 50):
        s.put('hut', (5 + dx, 16), (11 + dx, 16)).put('store', (11 + dx, 23)).put('round', (4 + dx, 22)).put('lamp', (8 + dx, 18), (8 + dx, 32)).put('hut', (5 + dx, 33), (11 + dx, 33)).put('box', (13 + dx, 18), (3 + dx, 24), (3 + dx, 35))
    s.put('pen', (6, 41)).put('rack', (11, 38)).put('spit', (12, 41)).put('yard', (4, 19), (11, 41)).put('work', (57, 37), (61, 37)).put('yard', (55, 41), (60, 41)).put('stack', (62, 20), (53, 20)).put('weapon', (57, 20)).put('dummy', (61, 24))
    s.put('tower', (27, 48), (40, 48)).put('wall', (29, 48), (37, 48)).put('gatehouse', (33, 48)).put('spikes', (29, 51), (38, 51)).put('pole', (31, 50), (35, 50)).put('lamp', (30, 45), (36, 45)).put('tent', (28, 45), (39, 45)).put('box', (26, 46), (40, 44))
    s.pack(1, ['f0', 'f0', 'f1!'], [(31, 46), (35, 46), (29, 46)], alarm=1)
    s.pack(2, ['f1', 'f0', 'f0'], [(33, 37), (31, 37), (35, 37)], route=[(33, 38), (17, 29), (23, 21), (33, 18), (43, 21), (49, 29)])
    s.pack(3, ['f0', 'f1'], [(6, 37), (9, 36)]).pack(4, ['f0', 'f3'], [(7, 19), (9, 21)]).pack(5, ['f0', 'f1', 'b'], [(56, 22), (59, 21), (58, 25)]).pack(6, ['f4', 'f4'], [(56, 39), (60, 39)])
    s.pack(7, ['f0', 'f0', 'f1'], [(20, 25), (24, 29), (21, 30)]).pack(8, ['f3', 'f0'], [(45, 30), (42, 25)]).pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(33, 12), (30, 14), (36, 14), (31, 17), (35, 17)])
    s.chest(40, 10, 5, 'L').chest(3, 39, 2).chest(62, 40, 2).chest(3, 18, 1).chest(62, 24, 2)
    s.scatter('grow', 18, 3, 13, 62, 46).scatter('litter', 10, 3, 13, 62, 47).scatter('tree', 2, 16, 20, 24, 38, on=',', gap=3).scatter('tree', 2, 42, 20, 49, 38, on=',', gap=3)
    return s.door(33, 53)


def town_c():
    """A harbor: what flows here fills the middle, the town lies round it, and piers go out from two sides."""
    s = Plan('town_c', 70, 54, 'town', 8)
    s.blob(5, 13, 64, 44, '.', 6, 0.8); s.rect(26, 9, 19, 6, ','); s.blob(27, 9, 43, 17, ',', 2, 0.3)
    s.blob(18, 21, 52, 36, '~', 5, 0.9); s.road([(8, 18), (62, 18)], 3, ':'); s.road([(11, 18), (11, 40)], 3, ':'); s.road([(59, 18), (59, 40)], 3, ':'); s.road([(11, 40), (59, 40)], 3, ':'); s.paint(',', '.:', 27, 15, 43, 19)
    s.rect(23, 20, 4, 9, '='); s.rect(43, 20, 4, 9, '='); s.rect(33, 30, 4, 9, '='); s.rect(21, 27, 8, 3, '='); s.rect(41, 27, 8, 3, '=')
    s.rect(27, 43, 16, 11, '.'); s.road([(35, 40), (35, 53)], 3, ':')
    s.put('hall', (35, 11)).put('brazier', (30, 13), (40, 13)).put('banner', (29, 12), (41, 12)).put('store', (27, 13), (43, 13)).put('lamp', (31, 20), (39, 20)).put('box', (32, 13), (45, 14))
    s.put('hut', (11, 16), (17, 16), (53, 16), (59, 16)).put('round', (22, 16), (48, 16)).put('lamp', (14, 17), (20, 17), (50, 17), (56, 17), (9, 24), (9, 33), (61, 24), (61, 33), (16, 42), (24, 42), (46, 42), (54, 42))
    s.put('ship', (35, 27)).put('boat', (20, 31), (50, 31), (30, 24)).put('mid', (10, 29)).put('big', (60, 29)).put('box', (22, 28), (28, 28), (42, 28), (48, 28), (34, 37), (36, 31)).put('stack', (26, 21), (46, 21))
    s.put('yard', (8, 21), (15, 21), (62, 21), (55, 21), (16, 38), (54, 38)).put('work', (15, 24), (55, 24), (15, 31), (55, 32)).put('rack', (7, 26), (63, 25)).put('stack', (7, 34), (62, 35), (15, 27), (55, 28)).put('box', (16, 34), (7, 37), (54, 35), (63, 38), (16, 35))
    s.put('tent', (15, 43), (20, 43), (50, 43), (55, 43)).put('store', (10, 44), (60, 44)).put('campfire', (18, 41), (52, 41)).put('seat', (16, 41), (20, 41), (50, 41), (54, 41)).put('stall', (28, 39), (42, 39)).put('fence', (23, 38), (24, 38), (25, 38), (45, 38), (46, 38), (47, 38))
    s.put('tower', (28, 48), (42, 48)).put('wall', (30, 48), (39, 48)).put('gatehouse', (35, 48)).put('spikes', (30, 51), (40, 51)).put('pole', (33, 50), (37, 50)).put('lamp', (32, 46), (38, 46)).put('gear', (29, 45), (41, 45))
    s.pack(1, ['f0', 'f0', 'f1!'], [(33, 45), (37, 45), (31, 46)], alarm=1)
    s.pack(2, ['f1', 'f0', 'f0'], [(44, 40), (46, 40), (48, 40)], route=[(35, 41), (12, 40), (11, 19), (35, 18), (59, 19), (58, 40)])
    s.pack(3, ['f0', 'f0'], [(17, 42), (19, 42)]).pack(4, ['f0', 'f4'], [(12, 24), (12, 30)]).pack(5, ['f3', 'f0'], [(57, 27), (58, 23)]).pack(6, ['f1'], [(24, 27)]).pack(7, ['f1'], [(44, 27)]).pack(8, ['f0', 'f0', 'f1'], [(16, 19), (19, 20), (21, 19)]).pack(9, ['f4', 'f0'], [(50, 19), (53, 20)])
    s.pack('L', ['L', 'f1', 'f1', 'f3'], [(35, 14), (31, 16), (39, 16), (35, 19)])
    s.chest(44, 15, 5, 'L').chest(6, 31, 2).chest(64, 32, 2).chest(35, 32, 2).chest(7, 41, 1)
    s.scatter('grow', 12, 6, 14, 63, 46).scatter('litter', 9, 6, 14, 63, 47)
    return s.door(35, 53)


def town_d():
    """A town on both sides of a deep cut, with two bridges over it: the gate on one side, the hall on the other."""
    s = Plan('town_d', 72, 54, 'town', 11)
    s.blob(3, 12, 29, 24, '.', 3); s.blob(3, 29, 29, 44, '.', 3); s.road([(25, 20), (25, 33)], 5, ':'); s.blob(43, 11, 68, 24, ',', 3); s.rect(52, 7, 9, 5, ','); s.blob(42, 29, 68, 44, '.', 3); s.road([(46, 20), (46, 33)], 5, ':')
    for y in range(8, 48):
        m = 35.5 + 2.2 * math.sin(y * 0.15 + 1.0); wide = 3.4 + 0.7 * math.sin(y * 0.31); bank = 2.0 if 11 < y < 44 else 0.6
        for x in range(24, 48):
            e = abs(x + .5 - m)
            if e < wide: s.set(x, y, '~')
            elif e < wide + bank: s.set(x, y, '.', over=False)
    s.road([(6, 18), (30, 18)], 3, ':'); s.road([(6, 36), (30, 36)], 3, ':'); s.road([(42, 36), (66, 36)], 3, ':'); s.road([(41, 18), (50, 18)], 3, ':')
    s.rect(28, 16, 16, 4, '='); s.rect(28, 34, 16, 4, '='); s.rect(8, 42, 15, 12, '.'); s.road([(15, 36), (15, 53)], 3, ':')
    s.put('hall', (56, 10)).put('brazier', (51, 13), (61, 13)).put('banner', (50, 12), (62, 12)).put('store', (46, 13), (66, 13)).put('totem', (48, 15), (64, 16)).put('lamp', (49, 20), (63, 20), (56, 23)).put('fence', (53, 23), (54, 23), (58, 23), (59, 23)).put('box', (67, 15), (45, 22), (67, 21), (66, 22)).put('stack', (63, 23))
    s.put('hut', (6, 15), (12, 15), (18, 15)).put('round', (24, 15)).put('lamp', (9, 17), (21, 17), (15, 22), (27, 24)).put('bonfire', (12, 21)).put('seat', (10, 22), (14, 21)).put('yard', (5, 21), (20, 22)).put('rack', (7, 23), (17, 23)).put('box', (4, 18), (22, 22), (27, 14))
    s.put('hut', (6, 32), (12, 32)).put('store', (18, 32)).put('pen', (6, 42)).put('tent', (12, 40), (20, 40)).put('lamp', (9, 34), (22, 34), (11, 38), (19, 38)).put('spit', (10, 42)).put('box', (4, 35), (21, 42), (27, 39), (26, 41)).put('stack', (26, 32), (4, 38)).put('weapon', (24, 41))
    s.put('big', (57, 36)).put('work', (46, 41), (52, 42), (62, 42)).put('yard', (48, 38), (66, 38), (57, 42)).put('round', (47, 32)).put('hut', (65, 32)).put('lamp', (51, 33), (62, 34), (50, 40), (60, 40)).put('stack', (67, 41), (44, 39)).put('box', (43, 42), (64, 39), (67, 35))
    s.put('pole', (29, 15), (42, 15), (29, 33), (42, 33)).put('lamp', (30, 21), (41, 21), (30, 39), (41, 39))
    s.put('tower', (9, 48), (22, 48)).put('wall', (11, 48), (19, 48)).put('gatehouse', (15, 48)).put('spikes', (11, 51), (20, 51)).put('pole', (13, 50), (17, 50)).put('lamp', (12, 46), (18, 46))
    s.pack(1, ['f0', 'f0', 'f1!'], [(13, 45), (17, 45), (20, 46)], alarm=1)
    s.pack(2, ['f1', 'f0', 'f0'], [(24, 36), (22, 36), (20, 36)], route=[(20, 36), (47, 36), (46, 18), (24, 18), (25, 30)])
    s.pack(3, ['f0', 'f1', 'b'], [(7, 36), (10, 37), (9, 39)]).pack(4, ['f0', 'f0', 'f1'], [(10, 20), (14, 23), (16, 19)]).pack(5, ['f3'], [(27, 18)]).pack(6, ['f0', 'f4'], [(44, 36), (45, 34)]).pack(7, ['f3', 'f0'], [(61, 37), (64, 36)]).pack(8, ['f0', 'f1'], [(50, 37), (53, 39)])
    s.pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(56, 14), (52, 17), (60, 17), (48, 18), (50, 21)])
    s.chest(65, 15, 5, 'L').chest(4, 23, 2).chest(67, 30, 2).chest(27, 43, 2).chest(66, 43, 1)
    s.scatter('grow', 14, 4, 12, 67, 46).scatter('litter', 9, 4, 12, 67, 46)
    return s.door(15, 53)


# ==================================================================== forts, temples and tombs: brick all round, a room at a time
def hold_keep():
    """A keep: the entry, a guard room and a store, the great hall, and the leader's hall behind a gate."""
    s = Plan('hold_keep', 56, 50, 'hold', 2)
    s.rect(22, 3, 12, 4, 'm'); s.rect(27, 7, 3, 4, '+'); s.rect(14, 11, 28, 9, 't'); s.rect(27, 20, 3, 4, '+'); s.rect(12, 24, 32, 9, '_'); s.rect(26, 33, 4, 4, '+'); s.rect(19, 37, 18, 6, 'b'); s.rect(26, 43, 4, 3, '+')
    s.rect(3, 36, 12, 7, '_'); s.rect(15, 39, 4, 3, '+'); s.rect(41, 36, 12, 7, 'b'); s.rect(37, 39, 4, 3, '+'); s.rect(2, 23, 7, 10, 'b'); s.rect(9, 27, 3, 3, '+'); s.rect(47, 23, 7, 10, 't'); s.rect(44, 27, 3, 3, '+')
    s.rect(2, 11, 9, 7, '_'); s.rect(11, 14, 3, 3, '+'); s.rect(45, 11, 9, 7, '_'); s.rect(42, 14, 3, 3, '+'); s.brick(2, 3); s.blob(19, 46, 37, 49, '.', 2, 0.4)
    s.paint('c', 't', 26, 12, 30, 19); s.paint('c', 'b', 26, 37, 29, 42); s.rect(28, 46, 1, 4, ':'); s.rect(27, 46, 3, 4, ':')
    s.put('sconce', (21, 37), (34, 37), (16, 11), (21, 11), (35, 11), (40, 11), (14, 24), (20, 24), (36, 24), (42, 24), (5, 36), (12, 36), (43, 36), (50, 36), (5, 23), (50, 23), (6, 11), (49, 11), (23, 3), (32, 3))
    s.put('column', (21, 40), (24, 40), (31, 40), (34, 40)).put('banner', (24, 38), (31, 38)).put('pole', (24, 47), (32, 47)).put('lamp', (22, 47), (34, 47))
    s.put('weapon', (6, 38), (11, 38)).put('table', (9, 41)).put('seat', (4, 40), (13, 41)).put('box', (3, 42), (14, 37)).put('gear', (3, 37))
    s.put('stack', (43, 38), (46, 38), (50, 38), (52, 42)).put('box', (48, 37), (42, 42), (44, 42), (49, 42), (47, 41)).put('keg', (43, 40))
    s.put('table', (19, 29), (38, 29)).put('seat', (15, 29), (23, 29), (34, 29), (42, 29)).put('column', (16, 26), (24, 26), (32, 26), (40, 26), (16, 31), (24, 31), (32, 31), (40, 31)).put('keg', (14, 26), (42, 26)).put('box', (13, 32), (43, 32), (13, 31)).put('rug', (28, 30))
    s.put('cage', (3, 25), (7, 25), (3, 30), (7, 30)).put('gear', (5, 32), (2, 32)).put('litter', (4, 27), (6, 29))
    s.put('statue', (50, 26)).put('shelf', (48, 25), (52, 25)).put('candle', (48, 28), (52, 28)).put('box', (53, 32)).put('shelf', (49, 32))
    s.put('throne', (28, 12)).put('brazier', (25, 12), (31, 12)).put('column', (18, 13), (22, 13), (34, 13), (38, 13), (18, 17), (22, 17), (34, 17), (38, 17)).put('banner', (19, 12), (37, 12)).put('statue', (16, 13), (40, 13))
    s.put('weapon', (4, 13), (8, 13)).put('gear', (3, 17), (10, 17), (2, 15)).put('sleep', (48, 13)).put('shelf', (52, 13)).put('table', (49, 17)).put('box', (53, 16))
    s.put('loot', (24, 5), (31, 5)).put('urn', (22, 6), (33, 6), (26, 4)).put('brazier', (22, 4), (33, 4))
    s.pack(1, ['f0', 'f0', 'f1!'], [(24, 41), (32, 41), (22, 39)]).pack(2, ['f0', 'f0', 'f1'], [(5, 39), (12, 39), (8, 39)]).pack(3, ['v', 'v'], [(46, 40), (50, 40)])
    s.pack(4, ['f0', 'f0', 'f1'], [(18, 27), (20, 31), (14, 29)]).pack(5, ['f0', 'f1', 'f3'], [(36, 27), (41, 31), (30, 28)]).pack(6, ['f1*', 'f0'], [(5, 27), (5, 30)]).pack(7, ['f4', 'f4'], [(49, 29), (52, 30)]).pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(28, 14), (20, 15), (36, 15), (24, 18), (32, 18)])
    s.gate(28, 22, [4, 5]).gate(28, 9, ['L']).chest(28, 4, 5, 'L').chest(26, 6, 2).chest(30, 6, 3).chest(51, 40, 2).chest(5, 24, 1).chest(53, 24, 2).chest(6, 13, 3)
    s.trap((26, 34), (27, 34), phase=0.0).trap((28, 34), (29, 34), phase=0.9).trap((26, 36), (27, 36), phase=1.5).trap((28, 36), (29, 36), phase=2.4)
    return s.door(28, 49)


def hold_temple():
    """A temple: a long nave between two channels, a chapel at each corner whose keepers hold the way on, and the sanctuary."""
    s = Plan('hold_temple', 54, 54, 'hold', 4)
    s.rect(13, 3, 28, 9, 'm'); s.rect(26, 12, 3, 4, '+'); s.rect(18, 16, 19, 21, 't'); s.rect(26, 37, 3, 4, '+'); s.rect(17, 41, 21, 6, 't'); s.rect(26, 47, 3, 3, '+')
    for y in (18, 29): s.rect(4, y, 10, 8, 't'); s.rect(14, y + 3, 4, 3, '+'); s.rect(41, y, 10, 8, 't'); s.rect(37, y + 3, 4, 3, '+')
    s.rect(3, 4, 6, 7, 'm'); s.rect(9, 6, 4, 3, '+'); s.rect(45, 4, 6, 7, 'm'); s.rect(41, 6, 4, 3, '+'); s.brick(2, 3); s.blob(17, 49, 37, 53, '.', 2, 0.4); s.rect(26, 50, 3, 4, ':')
    for y in range(17, 36):
        if y not in (21, 22, 23, 32, 33, 34, 35): s.rect(19, y, 3, 1, '~'); s.rect(33, y, 3, 1, '~')
    s.paint('c', 't', 26, 16, 28, 36); s.paint('c', 'm', 25, 5, 29, 11); s.paint('c', 't', 26, 41, 28, 46)
    s.put('sconce', (19, 41), (23, 41), (31, 41), (35, 41), (18, 16), (23, 16), (31, 16), (36, 16), (15, 3), (20, 3), (34, 3), (39, 3), (6, 18), (11, 18), (43, 18), (48, 18), (6, 29), (11, 29), (43, 29), (48, 29), (5, 4), (48, 4))
    s.put('column', *[(x, y) for x in (23, 31) for y in (19, 23, 27, 31, 35)]).put('brazier', (24, 17), (30, 17), (24, 36), (30, 36)).put('statue', (19, 43), (35, 43)).put('box', (18, 46), (36, 46), (37, 45)).put('seat', (22, 45), (32, 45)).put('lamp', (20, 51), (34, 51)).put('pole', (23, 51), (31, 51))
    s.put('altar', (27, 6)).put('brazier', (21, 6), (33, 6)).put('column', (16, 6), (16, 10), (20, 10), (34, 10), (38, 6), (38, 10)).put('candle', (24, 7), (30, 7)).put('banner', (18, 5), (36, 5)).put('statue', (14, 5), (40, 5))
    s.put('shrine', (8, 20)).put('candle', (6, 21), (11, 21)).put('seat', (7, 24), (10, 24)).put('tomb', (8, 32), (12, 32)).put('fallen', (6, 35)).put('urn', (5, 31), (13, 36)).put('shrine', (46, 20)).put('candle', (44, 21), (49, 21)).put('shelf', (43, 25), (49, 25)).put('tomb', (44, 32), (48, 32)).put('urn', (50, 31), (42, 36), (43, 36))
    s.put('loot', (5, 6)).put('urn', (3, 10), (4, 10), (8, 5)).put('shelf', (47, 6), (50, 6)).put('table', (48, 10))
    s.pack(1, ['f0', 'f0', 'f1!'], [(23, 44), (31, 44), (21, 43)]).pack(2, ['f1', 'f0', 'f0'], [(27, 34), (26, 35), (28, 35)], route=[(27, 35), (27, 18)]).pack(3, ['f1*', 'f0', 'f0'], [(8, 22), (6, 24), (11, 23)]).pack(4, ['v', 'v'], [(8, 34), (11, 34)])
    s.pack(5, ['f1*', 'f3'], [(46, 22), (48, 24)]).pack(6, ['f4', 'f4'], [(45, 34), (48, 35)]).pack(7, ['f0', 'f1', 'f0'], [(25, 20), (29, 21), (25, 28)]).pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(27, 8), (22, 8), (32, 8), (24, 11), (30, 11)])
    s.gate(27, 14, [3, 5]).chest(6, 5, 5, 'L').chest(48, 6, 3).chest(12, 20, 2).chest(50, 20, 2).chest(5, 36, 2).chest(50, 36, 1)
    s.trap((26, 38), (27, 38), (28, 38), phase=0.0).trap((26, 40), (27, 40), (28, 40), phase=1.5).trap((15, 32), (15, 33), (15, 34), phase=0.4).trap((39, 32), (39, 33), (39, 34), phase=1.9)
    return s.door(27, 53)


def hold_tomb():
    """A tomb: a ring of passages a stone rolls through, small graves along it, and the burial room in the middle, whose gate opens when its three keepers are beaten."""
    s = Plan('hold_tomb', 62, 50, 'hold', 6)
    s.rect(13, 8, 36, 30, 'b'); s.rect(18, 13, 26, 20, ' '); s.rect(21, 17, 20, 12, 'm'); s.rect(30, 29, 3, 4, '+'); s.rect(29, 38, 4, 4, '+')
    for k, y in enumerate((9, 19, 29)):
        s.rect(2, y, 7, 6, 't'); s.rect(9, y + 2, 4, 3, '+'); s.rect(53, y, 7, 6, 't'); s.rect(49, y + 2, 4, 3, '+')
    s.brick(2, 3); s.blob(21, 41, 41, 49, '.', 3, 0.5); s.rect(30, 42, 3, 8, ':'); s.paint('c', 'm', 30, 21, 32, 28)
    s.put('sconce', (15, 8), (22, 8), (28, 8), (35, 8), (41, 8), (47, 8), (20, 33), (26, 33), (36, 33), (42, 33), (22, 17), (27, 17), (35, 17), (39, 17), (4, 9), (57, 9), (4, 19), (57, 19), (4, 29), (57, 29))
    s.put('column', (23, 20), (23, 26), (38, 20), (38, 26), (27, 20), (34, 20), (27, 26), (34, 26)).put('altar', (31, 20)).put('brazier', (26, 19), (35, 19)).put('tomb', (24, 23), (37, 23), (24, 28), (37, 28)).put('urn', (21, 18), (40, 18), (21, 28), (40, 28)).put('candle', (29, 22), (33, 22))
    s.put('tomb', (4, 12), (7, 12), (55, 12), (58, 12), (5, 32), (57, 32)).put('urn', (2, 14), (8, 14), (53, 14), (2, 24), (59, 24), (8, 30), (53, 30)).put('shelf', (4, 21), (57, 21)).put('candle', (7, 21), (55, 21)).put('statue', (5, 22), (56, 23)).put('fallen', (14, 36), (46, 11)).put('box', (48, 37), (13, 10), (48, 24), (13, 23))
    s.put('statue', (26, 43), (36, 43)).put('lamp', (24, 46), (38, 46)).put('pole', (28, 47), (34, 47)).put('litter', (23, 45), (39, 44), (16, 20), (46, 30))
    s.pack(1, ['f0', 'f0', 'f1!'], [(28, 45), (34, 45), (26, 46)]).pack(2, ['f1*', 'f0', 'f0'], [(5, 24), (4, 23), (7, 23)]).pack(3, ['f3*'], [(55, 23)]).pack(4, ['f1*', 'f4', 'f4'], [(31, 10), (27, 11), (35, 11)])
    s.pack(5, ['v', 'v'], [(5, 14), (7, 13)]).pack(6, ['v', 'v'], [(56, 14), (54, 13)]).pack(7, ['f0', 'f1'], [(17, 36), (20, 35)], route=[(16, 36), (16, 11)]).pack(8, ['f0', 'f0'], [(44, 36), (42, 35)], route=[(46, 36), (46, 12)]).pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(31, 23), (27, 23), (35, 23), (29, 27), (33, 27)])
    s.gate(31, 31, [2, 3, 4]).chest(36, 18, 5, 'L').chest(8, 11, 2).chest(54, 10, 2).chest(3, 31, 3).chest(58, 31, 2).chest(22, 27, 2)
    s.roll((15, 9), (15, 36), rest=5.0).roll((47, 36), (47, 9), rest=6.5).trap((29, 39), (30, 39), (31, 39), (32, 39), phase=0.0).trap((29, 41), (30, 41), (31, 41), (32, 41), phase=1.5)
    return s.door(31, 49)


def hold_fort():
    """A fort: an open yard with quarters on both sides of it, and the leader's keep at the back."""
    s = Plan('hold_fort', 58, 52, 'hold', 9)
    s.rect(16, 18, 27, 18, 'y'); s.rect(28, 36, 3, 4, '+'); s.rect(16, 4, 27, 9, 't'); s.rect(28, 13, 3, 5, '+')
    for y, h in ((18, 9), (30, 7)): s.rect(3, y, 9, h, '_'); s.rect(12, y + 3, 4, 3, '+'); s.rect(47, y, 9, h, '_'); s.rect(43, y + 3, 4, 3, '+')
    s.rect(3, 5, 9, 7, 'b'); s.rect(12, 7, 4, 3, '+'); s.rect(47, 5, 9, 7, 'm'); s.rect(43, 7, 4, 3, '+'); s.brick(2, 3); s.blob(18, 39, 41, 51, '.', 3, 0.5); s.rect(28, 40, 3, 12, ':'); s.paint(':', 'y', 28, 18, 30, 35); s.paint('c', 't', 27, 5, 31, 12)
    s.put('sconce', (18, 18), (24, 18), (35, 18), (41, 18), (18, 4), (23, 4), (36, 4), (41, 4), (5, 18), (10, 18), (49, 18), (54, 18), (5, 30), (10, 30), (49, 30), (54, 30), (5, 5), (10, 5), (49, 5), (54, 5))
    s.put('mid', (22, 27)).put('bonfire', (36, 28)).put('dummy', (18, 32), (21, 33), (24, 32)).put('weapon', (20, 20)).put('tent', (38, 21), (34, 21)).put('rack', (40, 25)).put('stack', (41, 34), (38, 35)).put('box', (17, 20), (17, 35), (42, 31), (36, 35), (33, 34)).put('lamp', (26, 24), (32, 24), (26, 33), (32, 33)).put('banner', (26, 19), (32, 19)).put('seat', (34, 29), (38, 29)).put('cage', (17, 24), (17, 28))
    s.put('sleep', (5, 20), (9, 20), (5, 25), (9, 25)).put('gear', (3, 23), (11, 19)).put('table', (7, 33)).put('keg', (4, 36), (10, 36)).put('box', (11, 31), (3, 31)).put('weapon', (50, 20), (54, 20)).put('gear', (48, 25), (51, 25), (54, 25)).put('shelf', (49, 32), (53, 32)).put('stack', (49, 36), (53, 36)).put('box', (55, 34), (47, 35))
    s.put('throne', (29, 5)).put('brazier', (26, 5), (32, 5)).put('column', (20, 6), (24, 6), (34, 6), (38, 6), (20, 10), (24, 10), (34, 10), (38, 10)).put('banner', (22, 5), (36, 5)).put('statue', (17, 6), (42, 6)).put('shrine', (7, 7)).put('candle', (5, 8), (10, 8)).put('seat', (6, 10), (9, 10)).put('loot', (49, 7), (53, 7)).put('urn', (47, 11), (55, 11), (55, 6)).put('brazier', (47, 6))
    s.put('tower', (22, 44), (38, 44)).put('wall', (24, 44), (34, 44)).put('gatehouse', (29, 44)).put('spikes', (23, 48), (36, 48)).put('pole', (27, 46), (31, 46)).put('lamp', (25, 42), (33, 42)).put('box', (20, 42), (39, 41))
    s.pack(1, ['f0', 'f0', 'f1!'], [(27, 42), (31, 42), (23, 42)]).pack(2, ['f0', 'f0', 'f1'], [(35, 31), (37, 27), (33, 29)]).pack(3, ['f1', 'f0', 'f0'], [(20, 23), (22, 23), (18, 22)], route=[(19, 23), (40, 23), (40, 32), (29, 34), (20, 31)]).pack(4, ['f0', 'f1'], [(6, 23), (9, 22)]).pack(5, ['f0', 'f3'], [(50, 23), (52, 22)])
    s.pack(6, ['v', 'v'], [(7, 35), (5, 34)]).pack(7, ['f4', 'f0'], [(50, 34), (52, 34)]).pack(8, ['f3', 'f0'], [(24, 29), (26, 29)]).pack('L', ['L', 'f1', 'f1', 'f0', 'f0'], [(29, 8), (22, 8), (36, 8), (26, 11), (32, 11)])
    s.gate(29, 15, [2, 3, 8]).chest(51, 6, 5, 'L').chest(50, 11, 3).chest(11, 24, 2).chest(55, 23, 2).chest(3, 35, 1).chest(4, 7, 2)
    s.trap((28, 37), (29, 37), (30, 37), phase=0.0).trap((28, 39), (29, 39), (30, 39), phase=1.5)
    return s.door(29, 51)


# ==================================================================== where they work
def works_farm():
    """Fields in rows, sheds, a pen, and somebody to see that the work gets done."""
    s = Plan('works_farm', 50, 38, 'works', 12)
    s.blob(3, 5, 46, 30, '.', 5); s.road([(6, 16), (44, 16)], 3, ':'); s.road([(25, 14), (25, 37)], 3, ':'); s.rect(19, 29, 13, 9, '.'); s.road([(25, 28), (25, 37)], 3, ':')
    for x0, y0, x1, y1 in ((6, 19, 21, 27), (29, 19, 44, 27)):
        for y in range(y0, y1, 3): s.rect(x0, y, x1 - x0, 2, 'f')
        for y in range(y0, y1, 3): s.put('crop', *[(x, y + 1) for x in range(x0 + 1, x1 - 1, 2)])
    s.put('hut', (9, 9)).put('store', (15, 9)).put('big', (33, 11)).put('pen', (42, 11)).put('stall', (22, 9)).put('yard', (5, 12), (12, 12), (18, 12), (27, 11), (45, 14)).put('work', (40, 15)).put('stack', (7, 13), (38, 8)).put('box', (19, 8), (26, 8), (13, 9), (45, 8))
    s.put('lamp', (8, 14), (17, 14), (23, 18), (27, 18), (35, 14), (23, 26), (27, 26), (5, 22), (45, 22)).put('scare', (14, 21), (36, 24)).put('bonfire', (22, 13)).put('seat', (20, 14), (24, 13)).put('fence', *[(x, 29) for x in (8, 9, 10, 11, 12, 13, 14, 36, 37, 38, 39, 40, 41)])
    s.put('tower', (20, 33)).put('wall', (22, 33), (29, 33)).put('gatehouse', (25, 33)).put('pole', (23, 35), (28, 35)).put('spikes', (21, 36))
    s.pack(1, ['f0', 'f1!'], [(24, 31), (21, 31)]).pack(2, ['f0', 'f0'], [(10, 18), (14, 18)]).pack(3, ['f0', 'f1'], [(36, 18), (40, 17)]).pack(4, ['f3'], [(43, 24)]).pack('L', ['L', 'f0', 'f0', 'b'], [(25, 12), (21, 15), (28, 14), (18, 15)])
    s.chest(30, 9, 4, 'L').chest(5, 27, 1).chest(44, 28, 2).scatter('grow', 10, 4, 6, 45, 29).scatter('litter', 4, 4, 6, 45, 29)
    return s.door(25, 37)


def works_yard():
    """One great machine, and everything that goes into it and comes out of it stacked round about."""
    s = Plan('works_yard', 52, 40, 'works', 14)
    s.blob(3, 6, 48, 32, '.', 5); s.road([(6, 20), (46, 20)], 3, ':'); s.road([(26, 18), (26, 39)], 3, ':'); s.blob(18, 8, 34, 18, ',', 3); s.rect(20, 31, 13, 9, '.'); s.road([(26, 30), (26, 39)], 3, ':')
    s.blob(37, 23, 46, 29, '~', 2); s.rect(40, 21, 3, 9, '=')
    s.put('machine', (26, 12)).put('machine2', (10, 13), (42, 13)).put('stack', (19, 11), (33, 11), (17, 16), (36, 16), (6, 18), (47, 18)).put('work', (15, 11), (37, 11), (8, 26), (14, 28)).put('heap', (6, 23), (11, 23), (16, 23), (20, 26), (7, 29)).put('yard', (21, 16), (31, 16), (33, 29), (47, 25))
    s.put('lamp', (16, 18), (23, 18), (29, 18), (37, 18), (12, 21), (40, 19), (23, 27), (29, 27), (18, 29), (36, 30)).put('store', (35, 25)).put('hut', (12, 29)).put('bonfire', (31, 23)).put('seat', (29, 24), (33, 23)).put('box', (23, 10), (30, 10), (44, 17), (5, 15), (32, 30), (19, 20), (46, 30)).put('rack', (21, 23))
    s.put('tower', (21, 35)).put('wall', (23, 35), (30, 35)).put('gatehouse', (26, 35)).put('pole', (24, 37), (29, 37)).put('spikes', (22, 38))
    s.pack(1, ['f0', 'f1!'], [(25, 33), (22, 33)]).pack(2, ['f0', 'f0', 'f1'], [(9, 19), (13, 20), (10, 21)]).pack(3, ['f0', 'f3'], [(39, 17), (42, 20)]).pack(4, ['f4', 'f4'], [(18, 25), (15, 26)]).pack('L', ['L', 'f1', 'f0', 'f0'], [(26, 16), (22, 14), (30, 14), (26, 19)])
    s.chest(30, 12, 4, 'L').chest(4, 27, 2).chest(41, 30, 2).chest(46, 11, 1).scatter('grow', 8, 4, 7, 47, 31).scatter('litter', 7, 4, 7, 47, 31)
    return s.door(26, 39)


def works_dig():
    """Pits, winches and heaps of rubble, tents for whoever digs, and what they have found so far."""
    s = Plan('works_dig', 52, 40, 'works', 16)
    s.blob(3, 6, 48, 31, '.', 5); s.road([(6, 19), (46, 19)], 3, ':'); s.road([(26, 8), (26, 39)], 3, ':'); s.rect(20, 30, 13, 10, '.'); s.road([(26, 30), (26, 39)], 3, ':')
    s.put('dig', (11, 14), (41, 14), (12, 27), (40, 28)).put('winch', (17, 13), (35, 13), (18, 26)).put('heap', (7, 18), (16, 17), (45, 18), (36, 17), (6, 24), (17, 30), (35, 24), (46, 23)).put('ore', (6, 10), (46, 9), (47, 28), (5, 28)).put('cart', (21, 17), (23, 20), (31, 17), (38, 21), (14, 20))
    s.put('tent', (21, 11), (30, 11)).put('big', (26, 10)).put('work', (22, 24), (30, 24)).put('bonfire', (30, 27)).put('seat', (28, 28), (32, 27)).put('yard', (19, 8), (33, 8), (22, 28)).put('scaffold', (8, 12), (44, 12), (9, 25), (43, 26)).put('box', (18, 10), (34, 10), (24, 14), (28, 14), (33, 29), (19, 22)).put('stack', (33, 21), (20, 30))
    s.put('lamp', (17, 20), (23, 16), (29, 16), (35, 20), (23, 22), (29, 22), (8, 20), (44, 20), (15, 24), (37, 26), (23, 29))
    s.put('tower', (21, 35)).put('wall', (23, 35), (30, 35)).put('gatehouse', (26, 35)).put('pole', (24, 37), (29, 37)).put('spikes', (31, 38))
    s.pack(1, ['f0', 'f1!'], [(25, 33), (22, 33)]).pack(2, ['f0', 'f0', 'f4'], [(13, 18), (10, 19), (16, 21)]).pack(3, ['f0', 'f1'], [(39, 18), (42, 20)]).pack(4, ['f3'], [(36, 30)]).pack('L', ['L', 'f1', 'f0', 'f0'], [(26, 13), (22, 15), (30, 15), (26, 17)])
    s.chest(31, 13, 4, 'L').chest(5, 16, 2).chest(47, 15, 1).chest(8, 30, 2).scatter('litter', 8, 4, 7, 47, 30).scatter('grow', 6, 4, 7, 47, 30)
    return s.door(26, 39)


# ==================================================================== outposts, and the three camps there have always been
def post_a():
    """A few tents behind stakes."""
    s = Plan('post_a', 28, 24, 'post', 21); s.blob(3, 5, 24, 16, '.', 4); s.rect(8, 15, 12, 9, '.'); s.road([(13, 12), (13, 23)], 3, ':')
    s.put('hut', (7, 9)).put('tent', (13, 8), (18, 8), (22, 11)).put('bonfire', (14, 12)).put('seat', (12, 13), (16, 12)).put('banner', (10, 8), (20, 8)).put('rack', (6, 13)).put('box', (4, 10), (23, 13), (21, 15), (5, 15)).put('stack', (20, 13)).put('lamp', (10, 15), (17, 15)).put('yard', (22, 8))
    s.put('tower', (9, 19)).put('wall', (11, 19), (17, 19)).put('gatehouse', (14, 19)).put('spikes', (9, 22), (18, 22)).put('pole', (12, 21), (16, 21))
    s.pack(1, ['f0', 'f1!'], [(13, 16), (10, 17)]).pack('L', ['f1*', 'f0', 'f0'], [(16, 10), (12, 11), (18, 12)]).chest(9, 11, 2, 'L').scatter('litter', 4, 4, 6, 23, 16).scatter('grow', 4, 4, 6, 23, 16); s.packs[-1]['who'][0][0] = 'L'
    return s.door(13, 23)


def post_b():
    """A gate across a narrow pass, held from both sides."""
    s = Plan('post_b', 24, 32, 'post', 22); s.blob(5, 4, 18, 12, '.', 3); s.blob(2, 11, 21, 23, '.', 4); s.rect(6, 22, 12, 10, '.'); s.road([(12, 5), (12, 31)], 3, ':')
    s.put('tower', (5, 15), (20, 15)).put('wall', (7, 15), (17, 15)).put('gatehouse', (12, 15)).put('spikes', (7, 12), (17, 12)).put('hut', (6, 21)).put('tent', (18, 20)).put('bonfire', (16, 17)).put('seat', (18, 17)).put('rack', (19, 23)).put('lamp', (9, 17), (15, 22), (9, 8), (15, 8), (9, 25), (15, 25)).put('box', (3, 18), (4, 23), (20, 18), (16, 10), (7, 7)).put('stack', (8, 23))
    s.put('pole', (9, 28), (15, 28)).put('banner', (9, 13), (15, 13))
    s.pack(1, ['f0', 'f1!'], [(11, 24), (14, 24)]).pack('L', ['L', 'f0', 'f0'], [(12, 18), (9, 20), (15, 19)]).pack(2, ['f0', 'f1'], [(10, 10), (14, 9)]).chest(3, 21, 2, 'L').chest(7, 9, 1).scatter('litter', 4, 3, 5, 20, 24)
    return s.door(12, 31)


def post_c():
    """Across the water, with one bridge to it."""
    s = Plan('post_c', 32, 28, 'post', 23); s.blob(4, 5, 27, 23, '.', 5)
    for x in range(2, 30):
        m = 17 + 1.0 * math.sin(x * 0.3)
        for y in range(28):
            if abs(y + .5 - m) < 1.8 and 2 < x < 29: s.set(x, y, '~')
    s.rect(13, 14, 4, 6, '='); s.road([(15, 9), (15, 13)], 3, ':'); s.road([(15, 21), (15, 27)], 3, ':'); s.rect(10, 22, 11, 6, '.'); s.road([(15, 20), (15, 27)], 3, ':')
    s.put('hut', (8, 9)).put('round', (22, 9)).put('tent', (13, 8)).put('tower', (26, 13)).put('bonfire', (15, 11)).put('seat', (13, 11), (17, 12)).put('box', (5, 11), (25, 9), (19, 9), (6, 13)).put('stack', (23, 13)).put('rack', (9, 13)).put('banner', (12, 14), (18, 14)).put('lamp', (11, 12), (20, 12), (12, 20), (18, 20)).put('yard', (19, 7)).put('pole', (12, 23), (18, 23))
    s.pack(1, ['f0', 'f0'], [(14, 21), (17, 21)]).pack('L', ['L', 'f0', 'f1'], [(15, 13), (11, 10), (19, 11)]).pack(2, ['f1!'], [(24, 11)]).chest(27, 10, 2, 'L').chest(5, 21, 1).scatter('grow', 6, 4, 5, 27, 23).scatter('litter', 4, 4, 5, 27, 23)
    return s.door(15, 27)


def post_d():
    """A ring of totems round an altar, and whoever prays there."""
    s = Plan('post_d', 30, 27, 'post', 24); s.blob(3, 4, 26, 20, '.', 8, 0.7); s.blob(9, 8, 20, 15, ',', 4, 0.5); s.rect(11, 19, 9, 8, '.'); s.road([(15, 14), (15, 26)], 3, ':')
    s.put('altar', (15, 9)).put('totem', (8, 8), (21, 8), (6, 13), (23, 13), (9, 18), (20, 18)).put('brazier', (10, 11), (19, 11)).put('lamp', (12, 20), (18, 20)).put('tent', (5, 10), (25, 10)).put('urn', (11, 8), (19, 8), (12, 15)).put('box', (24, 16), (5, 16)).put('pole', (12, 23), (18, 23)).put('banner', (7, 6), (22, 6)).put('seat', (11, 14), (18, 15))
    s.pack(1, ['f0', 'f0'], [(13, 20), (17, 20)]).pack('L', ['L', 'f1', 'f1'], [(15, 12), (12, 12), (18, 12)]).pack(2, ['f4'], [(22, 17)]).chest(21, 11, 2, 'L').scatter('litter', 6, 4, 5, 25, 19).scatter('grow', 4, 4, 5, 25, 19)
    return s.door(15, 26)


def camp_1():
    s = Plan('camp_1', 30, 25, 'camp', 31); s.blob(3, 5, 26, 17, '.', 5); s.rect(9, 16, 12, 9, '.'); s.road([(14, 12), (14, 24)], 3, ':')
    s.put('hut', (7, 9), (23, 9)).put('tent', (12, 8), (18, 8)).put('bonfire', (15, 12)).put('seat', (13, 13), (17, 13)).put('totem', (15, 8)).put('rack', (5, 13)).put('yard', (25, 13), (20, 10)).put('box', (4, 11), (25, 15), (10, 9), (21, 15), (8, 16)).put('stack', (5, 16)).put('lamp', (11, 15), (18, 15)).put('cage', (23, 13))
    s.put('tower', (10, 20)).put('wall', (12, 20), (17, 20)).put('gatehouse', (14, 20)).put('spikes', (11, 23), (19, 23)).put('pole', (12, 22), (17, 22))
    s.pack(1, ['f0', 'f0'], [(13, 17), (16, 17)]).pack('L', ['L', 'f0'], [(15, 10), (19, 12)]).chest(10, 12, 3, 'L').scatter('litter', 5, 4, 6, 25, 17).scatter('grow', 5, 4, 6, 25, 17)
    return s.door(14, 24)


def camp_2():
    s = Plan('camp_2', 36, 30, 'camp', 32); s.blob(3, 5, 32, 21, '.', 5); s.blob(9, 9, 26, 17, ',', 4, 0.6); s.rect(12, 20, 12, 10, '.'); s.road([(17, 16), (17, 29)], 3, ':'); s.road([(6, 15), (29, 15)], 3, ':'); s.paint('.', ',', 4, 17, 32, 19)
    s.put('hut', (7, 9), (13, 9), (28, 9)).put('store', (22, 9)).put('tent', (5, 13), (30, 14)).put('bonfire', (18, 13)).put('seat', (16, 14), (20, 13)).put('totem', (17, 9)).put('rack', (6, 18), (29, 18)).put('spit', (11, 19)).put('yard', (26, 20), (31, 11)).put('box', (4, 16), (25, 9), (31, 17), (10, 10), (24, 20), (9, 20)).put('stack', (8, 20), (28, 20)).put('lamp', (13, 17), (22, 17), (14, 21), (21, 21)).put('cage', (26, 12), (28, 12)).put('weapon', (22, 12))
    s.put('tower', (13, 25), (23, 25)).put('wall', (15, 25), (20, 25)).put('gatehouse', (17, 25)).put('spikes', (14, 28), (21, 28)).put('pole', (15, 27), (20, 27))
    s.pack(1, ['f0', 'f1!'], [(16, 22), (14, 23)]).pack(2, ['f0', 'f0'], [(8, 15), (10, 16)]).pack(3, ['f3'], [(27, 16)]).pack('L', ['L', 'f1'], [(18, 11), (22, 14)]).chest(12, 12, 4, 'L').scatter('litter', 6, 4, 6, 31, 21).scatter('grow', 6, 4, 6, 31, 21)
    return s.door(17, 29)


def camp_3():
    s = Plan('camp_3', 42, 34, 'camp', 33); s.blob(3, 6, 38, 25, '.', 5); s.blob(11, 10, 30, 20, ',', 4, 0.6); s.rect(15, 24, 12, 10, '.'); s.road([(20, 18), (20, 33)], 3, ':'); s.road([(6, 18), (35, 18)], 3, ':'); s.paint('.', ',', 4, 20, 38, 22)
    s.put('hut', (7, 10), (13, 10), (29, 10), (35, 10)).put('store', (24, 10)).put('round', (18, 10)).put('pen', (7, 23)).put('tent', (34, 22), (29, 23)).put('bonfire', (15, 15), (26, 15)).put('seat', (13, 16), (17, 15), (24, 16), (28, 15)).put('totem', (20, 13), (10, 13), (31, 13)).put('rack', (5, 15), (36, 15)).put('spit', (12, 22)).put('yard', (36, 19), (26, 24))
    s.put('box', (4, 12), (37, 12), (33, 11), (11, 21), (14, 24), (31, 20), (4, 18)).put('stack', (4, 21), (37, 23)).put('lamp', (16, 20), (24, 20), (9, 16), (32, 16), (17, 25), (23, 25)).put('cage', (34, 13), (36, 13)).put('weapon', (29, 20)).put('banner', (22, 11), (16, 11))
    s.put('tower', (16, 29), (26, 29)).put('wall', (18, 29), (23, 29)).put('gatehouse', (20, 29)).put('spikes', (17, 32), (24, 32)).put('pole', (18, 31), (23, 31))
    s.pack(1, ['f0', 'f0', 'f1!'], [(19, 26), (22, 26), (17, 27)]).pack(2, ['f0', 'f1'], [(8, 18), (11, 18)]).pack(3, ['f3'], [(32, 18)]).pack('L', ['L', 'f0', 'f0'], [(20, 15), (17, 13), (24, 13)]).chest(27, 12, 5, 'L').scatter('litter', 8, 4, 7, 37, 25).scatter('grow', 7, 4, 7, 37, 25)
    return s.door(20, 33)


# ==================================================================== what each layer builds with
COMMON = dict(box=['barrel', 'crate', 'urn'], stack=['crate_stack', 'barrel_stack', 'loot_pile'], seat=['bench_log', 'stump'], pole='skull_pole', weapon='in_weapons', gear=['in_armor', 'in_dummy', 'anvil_block'], shelf=['in_bolts', 'in_herbrack', 'in_packs'],
              table=['in2_longtable', 'in_table_map'], keg='in_kegs', cage='cage_beast', rug='rug_red', candle='brazier', throne='in_armchair', loot='loot_pile', statue='hero_statue', shrine='bone_altar', tomb='tomb_knight', column=['pillar_steppe', 'pillar_steppe', 'd_column'], fallen='d_column_fallen', altar='lm_altar',
              sconce='sconce', gate='dgate', scare='scarecrow_post', heap=['spoil_heap'], dig='dig_pit', cart='minecart', scaffold='d_scaffold', ship='ship_moored', boat='rowboat', mid='well', sleep='rug_hide', work=['soul_bench'], machine2=['store_meadow'])


def skins():
    """Names are data/props.json's. floor: what each letter of a plan is on this layer's ground. A role with a place after it ("big.works") is used only there. lead_*: [the drawing (assets/clay/chiefs), the name]."""
    F = dict(earth=0, stone=1, grass=2, path=3, slime=4, brick=5, plank=6, slab=7, bed=8, water=9, lava=10, mud=11, deep=12, ice=13, flood=14, own=15, tile=16, cobble=17, oldbrick=18, marble=19, red=20, blue=21, green=22, lawn=23, deck=24, rope=25, crust=26, dark=27, check=28)
    base = {'.': 'earth', ':': 'path', ',': 'cobble', '_': 'plank', '"': 'grass', '~': 'water', '=': 'deck', 'c': 'red', 't': 'tile', 'm': 'marble', 'b': 'oldbrick', 's': 'flood', 'y': 'earth', 'f': 'bed', '+': 'oldbrick', '%': 'oldbrick'}
    S = {
        'meadow': dict(town='Goblin Town', hold='The Old Fort', works='The Goblin Farm', post='Goblin Outpost', plan_town='town_a', plan_hold='hold_fort', plan_works='works_farm', lead_town=['meadow_orchard', 'Old Grubbins'], lead_hold=['meadow_hedgerow', 'Snarejack'],
            big='lm_windmill', **{'big.works': 'yd_meadow_shed'}, stall=['yd_meadow_balehut', 'stall_cages'], yard=['yd_meadow_barrow', 'yd_meadow_churns', 'yd_meadow_apples', 'yd_meadow_honey', 'yd_meadow_hives'], lamp='yd_meadow_lamp', crop=['crop_wheat', 'crop_wheat', 'cabbages'],
            grow=['clump_meadow_grass', 'clump_meadow_daisy', 'clump_meadow_gold'], litter=['bones', 'mushrooms']),
        'forest': dict(town='Satyr Village', hold='The Root Hall', works='The Logging Camp', post='Satyr Outpost', plan_town='town_b', plan_hold='hold_keep', plan_works='works_yard', lead_town=['forest_logging', 'Foreman Gnashtooth'], lead_hold=['forest_webwood', 'Silkmother Vesk'],
            big='lm_hollow_tree', machine='lm_elder_oak', machine2=['lumber_stack'], heap=['log_pile', 'saw_pit'], work=['saw_bench', 'web_frame'], stall=['yd_forest_leanto', 'yd_forest_hollowlog'], stack=['yd_forest_planks', 'yd_forest_wood', 'crate_stack'], rug='rug_green', floor={'c': 'green', 't': 'cobble', 'b': 'oldbrick', '.': 'earth'}),
        'autumn': dict(town='Reaver Village', hold='The Old Tomb', works='The Pumpkin Farm', post='Reaver Outpost', plan_town='town_a', plan_hold='hold_tomb', plan_works='works_farm', lead_town=['autumn_hamlet', 'Reaver-Chief Hollowgrin'], lead_hold=['autumn_crowfields', 'Old Scarrow'],
            big='yd_autumn_bigpumpkin', **{'big.works': 'mill_burnt'}, stall=['yd_autumn_booth', 'yd_autumn_stooktent'], work=['millstone', 'pumpkin_pile'], crop=['pumpkin', 'pumpkin', 'stook'], tomb='tomb_autumn', column='pillar_autumn', box=['barrel', 'crate', 'pumpkin'], gatehouse='gate_meadow', gate='gate_autumn', floor={':': 'cobble', ',': 'oldbrick', 't': 'cobble', 'm': 'slab'}),
        'coast': dict(town='Pirate Harbor', hold='The Sunken Temple', works='The Shipyard', post='Pirate Outpost', plan_town='town_c', plan_hold='hold_temple', plan_works='works_yard', lead_town=['coast_reach', 'Captain Saltgrin'], lead_hold=['coast_beacon', 'Wrecker Mag'],
            big='lm_lighthouse', mid='yd_coast_figure', machine='lm_shipwreck', machine2=['crane_mine'], heap=['cannon', 'yd_coast_racks', 'yd_coast_nets'], work=['fish_rack', 'try_pot'], stall=['yd_coast_boat', 'yd_coast_sailtent'], gear=['anchor', 'yd_coast_cannon', 'in_armor'], rug='rug_blue', floor={':': 'deck', ',': 'cobble', 'c': 'blue', 't': 'tile', '_': 'plank'}),
        'swamp': dict(town='Lizard Village', hold='The Flooded Fort', works="The Witches' Kitchen", post='Lizard Outpost', plan_town='town_d', plan_hold='hold_fort', plan_works='works_yard', lead_town=['swamp_stilts', 'Huntress Grimgill'], lead_hold=['swamp_pumps', 'Sister Sludge'],
            big='lm_stilt_hut', machine='mk_supper', machine2=['jar_rack'], heap=['yd_swamp_traps', 'yd_swamp_reeds', 'yd_swamp_jars'], work=['cauldron', 'try_pot'], stall=['yd_swamp_porch', 'yd_swamp_hammock'], mid='lm_sunken_head', yard=['yd_swamp_jars', 'yd_swamp_traps', 'yd_swamp_cauldron', 'yd_swamp_reeds', 'yd_swamp_bottletree'], rug='rug_green', floor={'~': 'mud', ':': 'deck', ',': 'plank', 'y': 'flood', 'c': 'green', 't': 'cobble'}),
        'fungal': dict(town='Redcap Village', hold='The Spore Temple', works='The Mushroom Farm', post='Redcap Outpost', plan_town='town_b', plan_hold='hold_temple', plan_works='works_farm', lead_town=['fungal_glow', 'Kilnmaster Puffscab'], lead_hold=['fungal_hollow', 'Warden Sporeknuckle'],
            big='lm_giant_cap', **{'big.works': 'lm_spore_shrine'}, altar='lm_rot_altar', stall=['yd_fungal_hut', 'yd_fungal_umbrella'], work=['spore_bed'], crop=['clump_fungal_glowcap', 'glowshrooms', 'mushrooms'], sconce='sconce_shroom', scare='spore_vat', gatehouse='gate_swamp', gate='gate_fungal', box=['barrel', 'crate', 'urn'], floor={',': 'cobble', '.': 'earth', 'c': 'blue', 't': 'dark', 'm': 'slab'}),
        'steppe': dict(town='Centaur Town', hold="The Khan's Fort", works='The Quarry', post='Centaur Outpost', plan_town='town_d', plan_hold='hold_keep', plan_works='works_dig', lead_town=['steppe_stones', 'Herd-Chief Hakkar'], lead_hold=['steppe_sentinels', 'Stonecaller Urza'],
            big='yurt_great', **{'big.works': 'lm_storm_spire'}, work=['saddle_rail', 'yd_steppe_saddles'], stall=['yd_steppe_awning', 'yd_steppe_windbreak'], column='pillar_steppe', pole='tail_standard', heap=['spoil_heap', 'rock_stone', 'menhir1'], floor={'~': 'deep', '=': 'deck', ',': 'cobble', 't': 'cobble'}),
        'desert': dict(town='Jackal Town', hold="The King's Tomb", works='The Dig Site', post='Jackal Outpost', plan_town='town_a', plan_hold='hold_tomb', plan_works='works_dig', lead_town=['desert_dig', 'Delvemaster Grubjaw'], lead_hold=['desert_boneyard', 'Bonemaster Rattlejaw'],
            big='lm_sand_head', **{'big.works': 'lm_obelisk'}, work=['yd_desert_trough', 'yd_desert_drums'], stall=['stall_desert', 'yd_desert_tent', 'yd_desert_pavilion'], column='yd_desert_column', tomb='tomb_barrens', statue=['yd_desert_cat', 'hero_statue'], heap=['spoil_heap', 'd_sacks'], box=['urn', 'urn', 'crate'],
            altar='lm_altar', litter=['bones', 'skull', 'drygrass'], floor={'.': 'own', ':': 'slab', ',': 'tile', 'b': 'slab', 'm': 'marble', 'y': 'own'}),
        'barrens': dict(town='Bone Village', hold='The Bone Crypt', works='The Grave Pits', post='Bone Picker Outpost', plan_town='town_b', plan_hold='hold_tomb', plan_works='works_dig', lead_town=['barrens_ossuary', 'Picker-King Marrowgnaw'], lead_hold=['barrens_well', 'Old Mother Shovel'],
            big='lm_titan_skull', **{'big.works': 'lm_ossuary_gate'}, work=['bone_cart', 'yd_barrens_finds'], stall=['yd_barrens_digtent', 'yd_barrens_chapel'], column='pillar_barrens', tomb='tomb_barrens', sconce='sconce_skull', candle='yd_barrens_candles', statue='yd_barrens_raven', heap=['spoil_heap', 'bone_cart', 'bone_pile'], box=['bone_pile', 'urn', 'crate'],
            lamp='yd_barrens_lamp', gatehouse='gate_desert', gate='gate_barrens', altar='lm_bone_ribs', cart='skull_heap', litter=['bones', 'skull'], floor={'~': 'deep', ',': 'slab', 't': 'cobble', 'm': 'slab'}),
        'volcanic': dict(town='Imp Town', hold='The Fire Temple', works='The Great Forge', post='Imp Outpost', plan_town='town_c', plan_hold='hold_temple', plan_works='works_yard', lead_town=['volcanic_cult', 'High Priest Ashtongue'], lead_hold=['volcanic_roost', 'Roost-Master Scorchwing'],
            big='lm_obsidian_spire', ship='lm_altar', boat='vent_cone0', mid='chain_post', machine='mk_furnace', machine2=['forge_great'], heap=['yd_volcanic_orecart', 'yd_volcanic_ingots', 'yd_volcanic_coal'], work=['yd_volcanic_tools', 'anvil_block'], stall=['yd_volcanic_hood', 'yd_volcanic_cabin'], gear=['chain_post', 'in_armor', 'anvil_block'],
            floor={'~': 'lava', '=': 'crust', ':': 'path', ',': 'tile', 't': 'dark', 'm': 'tile'}),
        'crystal': dict(town='Dwarf Town', hold='The Crystal Keep', works='The Crystal Mine', post='Dwarf Outpost', plan_town='town_d', plan_hold='hold_keep', plan_works='works_dig', lead_town=['crystal_claims', 'Claim-Boss Glintnail'], lead_hold=['crystal_warrens', 'Ghoul-Mother Hollowgut'],
            big='lm_great_crystal', **{'big.works': 'lm_mine'}, work=['yd_crystal_lenses', 'yd_crystal_shards'], stall=['yd_crystal_canopy', 'yd_crystal_geode'], dig='dig_pit_slate', heap=['crystal_heap', 'spoil_heap'], rug='rug_blue', lamp='yd_crystal_lamp', floor={'~': 'deep', '.': 'stone', ':': 'cobble', ',': 'check', 'c': 'blue', 't': 'check'}),
        'tundra': dict(town='Troll Village', hold='The Ice Fort', works='The Smokehouse', post='Troll Outpost', plan_town='town_c', plan_hold='hold_fort', plan_works='works_yard', lead_town=['tundra_seals', 'Headman Blubberjaw'], lead_hold=['tundra_barrows', 'Wraith-Caller Sleetbone'],
            big='hot_pool0', ship='lm_frozen_ship', boat='icespike', mid='frozen_troll', machine='hall_tundra', machine2=['yd_tundra_igloo', 'yd_tundra_tent'], heap=['fish_rack', 'yd_tundra_sled', 'yd_tundra_fish'], work=['try_pot', 'yd_tundra_furs'], stall=['yd_tundra_windbreak', 'yd_tundra_tent'], column='ice_pillar', rug='rug_blue', gatehouse='gate_crystal', gate='gate_tundra',
            floor={'~': 'ice', '.': 'earth', ':': 'path', ',': 'cobble', 'y': 'own', 'c': 'blue', 't': 'marble'}),
    }
    out = {}
    for z, d in S.items():
        f = dict(base); f.update(d.pop('floor', {})); d = dict(COMMON, **d); d['floor'] = {k: F[v] for k, v in f.items()}; out[z] = d
    return out


PLANS = [town_a, town_b, town_c, town_d, hold_keep, hold_temple, hold_tomb, hold_fort, works_farm, works_yard, works_dig, post_a, post_b, post_c, post_d, camp_1, camp_2, camp_3]


# ==================================================================== a quick look, and writing it down
import re
TH = open(ROOT + '/src/dig_themes.gd').read()
def _theme(z):
    t = TH[TH.index('"%s": {"name"' % z):][:5200]; g = lambda k: json.loads(re.search(r'"%s": (\[.*?\])' % k, t).group(1)); w = re.search(r'"lamp_prop": "(.*?)"', t).group(1)
    return dict(lamp=w, yard=g('yard'), rock=g('stal'), litter=g('litter'), tree=g('trees'), grow=g('fiber') + g('small'), crop=g('crops'), ore=['ore_iron_big'])
THEME = {z: _theme(z) for z in ZONES}


def look(name, z, path):
    from PIL import Image
    s = next(p() for p in PLANS if p.__name__ == name); sk = json.load(open(ROOT + '/data/dig_look.json')); sheets = {}
    def pic(k):
        m = P[k]; sh = m.get('sheet', 'world/props')
        if sh not in sheets: sheets[sh] = Image.open(ROOT + '/assets/%s.png' % sh).convert('RGBA')
        return sheets[sh].crop((int(m['x']), int(m['y']), int(m['x']) + int(m['w']), int(m['y']) + int(m['h'])))
    col = {'.': '#6a5038', ':': '#8a7352', ',': '#7c7468', '_': '#8a5c34', '"': '#4c7038', '~': '#2f7fa8', '=': '#9a6c3c', 'c': '#8c3030', 't': '#8a8478', 'm': '#b8b4ac', 'b': '#6c6460', 's': '#4a8098', '+': '#5a5450', '%': '#c0a040', 'y': '#66584a', 'f': '#4a3626'}
    im = Image.new('RGBA', (s.w * 16, s.h * 16 + 40), (34, 27, 30, 255)); px = im.load()
    hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    for y in range(s.h):
        for x in range(s.w):
            c = s.g[y][x]
            if c in col: im.paste(hx(col[c]), (x * 16, y * 16 + 40, x * 16 + 16, y * 16 + 56))
    for y in range(s.h):                                                                  # the face of a wall: 40 pixels up from where the ground ends
        for x in range(s.w):
            if s.g[y][x] in col and (y == 0 or s.g[y - 1][x] not in col): im.paste(hx('#8a8078') if y and s.g[y - 1][x] == '#' else hx('#5c4636'), (x * 16, y * 16, x * 16 + 16, y * 16 + 40))
            elif s.g[y][x] == '#' and not (y + 1 < s.h and s.g[y + 1][x] in col): im.paste((52, 48, 52, 255), (x * 16, y * 16 + 40, x * 16 + 16, y * 16 + 56))
    r = random.Random(4); d = skin_for(z)
    def piece(role):
        k = d.get(role + '.' + s.kind, d.get(role))
        if k is None and role in ('lamp', 'yard', 'rock', 'litter', 'tree', 'grow', 'crop', 'ore'): k = THEME[z].get(role)
        if k is None: k = SUFFIX[role] + z if role in SUFFIX else role
        return r.choice(k) if isinstance(k, list) else k
    for role, x, y in sorted([t[:3] for t in s.things] + [['chest_war' if c[2] > 2 else 'chest', c[0], c[1]] for c in s.chests], key=lambda t: (not (t[0].startswith('rug') or t[0] in ('dig_pit', 'dig_pit_slate')), t[2])):
        k = piece(role)
        if k not in P: print('no', role, k); continue
        m = P[k]; q = pic(k); im.alpha_composite(q, (max(0, x * 16 + 8 - int(m['w']) // 2), max(0, y * 16 + 13 + 40 - int(m['h']) + 2)))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    for p in s.packs:
        for w, x, y in p['who']: dr.ellipse((x * 16 + 2, y * 16 + 38, x * 16 + 14, y * 16 + 50), fill=(220, 40, 60, 255), outline=(255, 255, 255, 255)); dr.text((x * 16 + 2, y * 16 + 50), '%s:%s' % (p['n'], w), fill=(255, 255, 160, 255))
    for a in s.enter: dr.rectangle((a[0] * 16, a[1] * 16 + 40, a[0] * 16 + 15, a[1] * 16 + 55), outline=(80, 255, 80, 255))
    im.convert('RGB').save(path); print(name, s.w, 'x', s.h)


def skin_for(z): return skins()[z]


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look': look(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else '/tmp/%s_%s.png' % (sys.argv[2], sys.argv[3])); [print('  !', b) for b in Plan.bad]; sys.exit()
    plans = {}
    for f in PLANS: s = f(); s.light(7, 'brazier' if s.kind == 'hold' else 'lamp'); s.check(); plans[f.__name__] = s.out(); print('%-10s %2d x %2d, %4d open, %2d things, %2d who live there' % (f.__name__, s.w, s.h, s.n_open, len(s.things), sum(len(p['who']) for p in s.packs)))
    for b in Plan.bad: print('  !', b)
    sk = skins()
    for z, d in sk.items():
        for k, v in d.items():
            for q in (v if isinstance(v, list) else [v]):
                if isinstance(q, str) and k not in ('town', 'hold', 'works', 'post', 'liquid') and not k.startswith('plan_') and not k.startswith('say') and not k.startswith('lead') and q not in P: print('  ! %s: no piece called %s (%s)' % (z, q, k))
        for k in ('torch', 'sconce', 'litter', 'grow', 'rug', 'gatehouse'):                # what nobody has to walk round, as check() takes them
            v = d.get(k, THEME[z].get(k, SUFFIX.get(k, '') + z if k in SUFFIX else k))
            for q in (v if isinstance(v, list) else [v]):
                if q in P and int(P[q].get('solid') or 0) == 1: print('  ! %s: %s (%s) is in the way' % (z, q, k)); Plan.bad.append(q)
    json.dump({'plans': plans, 'skins': sk}, open(ROOT + '/data/sites.json', 'w'), separators=(',', ':')); print('data/sites.json', os.path.getsize(ROOT + '/data/sites.json') // 1000, 'kB'); sys.exit(1 if Plan.bad else 0)
