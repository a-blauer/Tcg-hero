"""0.98.0: where the outposts' village maps (data/villages/<key>.txt) are drawn. Each village is set out by hand here, piece by piece and
path by path, on a grid of tiles, and written out as the map the game reads (Outpost.load_village): one grid for the ground, one for what
stands on it and who lives there. The legend is Outpost.V_THINGS / V_GROUND (art_src/village_preview.py has the same).

Run from art_src:   python3 villages98.py [key ...]        then   python3 village_preview.py <key>   to look at one.
"""
import sys, os, math

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


class Map:
    def __init__(s, key, w, h, name, chief=None, legend=None):
        s.key, s.w, s.h, s.name, s.chief = key, w, h, name, chief
        s.g = [[' '] * w for _ in range(h)]; s.t = [[' '] * w for _ in range(h)]; s.legend = legend or {}
        s.nat = None                                                        # the ground the world already has here (terrain99/<key>.txt, from peek's terrain99)
        tp = os.path.join(ROOT, 'art_src', 'terrain99', key + '.txt')
        if os.path.exists(tp):
            rows = [r for r in open(tp).read().split('\n') if r and not r.startswith('#')]
            ox, oy = len(rows[0]) // 2 - w // 2, len(rows) // 2 - h // 2
            s.nat = [[rows[y + oy][x + ox] if 0 <= y + oy < len(rows) and 0 <= x + ox < len(rows[0]) else '.' for x in range(w)] for y in range(h)]

    def wet(s, x, y):
        """Is this tile water (or rock, or lava) out in the world already, which the village leaves as it is?"""
        return s.nat is not None and s.nat[y][x] in '~#^'

    # ---- ground
    def fill(s, ch, x0, y0, x1, y1):
        for y in range(max(0, y0), min(s.h, y1 + 1)):
            for x in range(max(0, x0), min(s.w, x1 + 1)): s.g[y][x] = ch

    def noise(s, x, y, f=0.35, k=0):
        """Smooth noise from -1 to 1 over the map, the same every time for this village: for edges that wander the way ground does."""
        h = (sum(map(ord, s.key)) * 7 + k * 131) % 997
        return (math.sin(x * f * 0.91 + h) * 0.5 + math.sin(y * f * 1.13 + h * 1.7) * 0.5 + math.sin((x + y) * f * 0.61 + h * 0.3) * 0.6
                + math.sin((x - y) * f * 1.43 + h * 2.1) * 0.4) / 2.0

    def ell(s, ch, cx, cy, rx, ry, rough=0.0, seed=0):
        """A blob of ground round a middle: its edge wanders in and out in a few slow swells, never a polygon (0.99.1)."""
        amp = min(0.07 + rough * 1.6, 1.2 / min(rx, ry)) if min(rx, ry) >= 3 else rough * 0.8      # a big ring of rock wanders a tile, not a quarter of its size
        ph = [(seed * 2.3 + k * 1.9) % math.tau for k in range(4)]
        for y in range(s.h):
            for x in range(s.w):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                a = math.atan2(dy, dx)
                rr = 1.0 + amp * (0.55 * math.sin(2 * a + ph[0]) + 0.3 * math.sin(3 * a + ph[1]) + 0.2 * math.sin(5 * a + ph[2]) + 0.12 * math.sin(7 * a + ph[3]))
                if dx * dx + dy * dy <= rr * rr: s.g[y][x] = ch

    def ring(s, ch, x0, y0, x1, y1, w, rad=4.0, inner=None):
        """A band w tiles wide round a rounded rectangle (a moat, a ditch), its inner and outer edges wandering a little."""
        for y in range(s.h):
            for x in range(s.w):
                qx = max(x0 + rad - x, 0, x - (x1 - rad)); qy = max(y0 + rad - y, 0, y - (y1 - rad))
                d = math.hypot(qx, qy) - rad                                  # how far outside the rounded rectangle
                inside_x = min(x - x0, x1 - x); inside_y = min(y - y0, y1 - y)
                if d <= 0: d = -min(inside_x, inside_y) if qx == 0 and qy == 0 else d
                n = s.noise(x, y, 0.3, 3) * 0.7
                if -0.5 <= d <= w - 0.5 + n:                              # its inner edge along the wall, its outer edge wandering
                    s.g[y][x] = ch
                elif inner and d < -0.5 + n: s.g[y][x] = inner

    def path(s, ch, pts, r=1.0, wobble=0.18):
        """A path through a line of points, r tiles either side of its middle: drawn as one smooth curve through them (a Catmull-Rom
        spline, so a lane bends at a corner instead of turning on a point), its width breathing a little along its length (0.99.1)."""
        P = [pts[0]] + list(pts) + [pts[-1]]
        samp = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            L = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) * 4))
            for j in range(L + (1 if i == len(P) - 3 else 0)):
                t = j / L; t2 = t * t; t3 = t2 * t
                px = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                py = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                samp.append((px, py))
        if len(pts) == 1: samp = [pts[0]]
        for (px, py) in samp:
            rr = r * (1.0 + wobble * s.noise(px, py, 0.5, 7)) if r >= 0.9 else r
            for y in range(int(py - rr - 1), int(py + rr + 2)):
                for x in range(int(px - rr - 1), int(px + rr + 2)):
                    if 0 <= x < s.w and 0 <= y < s.h and (x - px) ** 2 + (y - py) ** 2 <= rr * rr: s._lay(ch, x, y)

    def _lay(s, ch, x, y):
        if ch == '=':                                                      # boards go down only over water (the map's or the world's); on land it is a path
            s.g[y][x] = '=' if (s.g[y][x] in '~^=' or (s.g[y][x] in ' .,:s' and s.wet(x, y))) else (':' if s.g[y][x] in '.,s' else s.g[y][x])
        else: s.g[y][x] = ch

    def bridge(s, pts, r=0.8):
        """Boards over the water along a curve, and a path where it reaches land at either end."""
        s.path('=', pts, r, 0.0)

    def rows(s, ch, rows):
        """Ground drawn by hand: rows of text from the top left, a space leaves the tile as it is."""
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != ' ': s.g[dy][dx] = ch if c == 'x' else c

    def shore(s, ch, r=2.5, over='.'):
        """A strip of `ch` along the world's water (a beach, a muddy bank): as deep as r where the ground is low, thinning to nothing in
        places, and fading out before the map's edge so it never stops in a straight line (0.99.1)."""
        if not s.nat: return
        wet = [(x, y) for y in range(s.h) for x in range(s.w) if s.nat[y][x] == '~']
        R = int(r) + 2
        for y in range(s.h):
            for x in range(s.w):
                if s.g[y][x] not in over or s.wet(x, y): continue
                edge = min(x, y, s.w - 1 - x, s.h - 1 - y)
                rr = r * (0.75 + 0.45 * s.noise(x, y, 0.4, 5)) * min(1.0, max(0.0, (edge - 1.5) / 4.0))
                if rr <= 0.4: continue
                if any((x - a) ** 2 + (y - b) ** 2 <= rr * rr for a, b in wet if abs(a - x) <= R and abs(b - y) <= R): s.g[y][x] = ch

    def coastline(s, amp=2.0, f=0.22, land='s'):
        """The world's own sea edge, worn: its line pushed in and out a tile or two in slow swells (bays and spits), fading back to the
        world's line before the map's edge so the two meet (0.99.2)."""
        if not s.nat: return
        wet = [(x, y) for y in range(s.h) for x in range(s.w) if s.nat[y][x] == '~']
        dry = [(x, y) for y in range(s.h) for x in range(s.w) if s.nat[y][x] != '~']
        R = int(amp) + 2
        for y in range(s.h):
            for x in range(s.w):
                edge = min(x, y, s.w - 1 - x, s.h - 1 - y)
                k = min(1.0, max(0.0, (edge - 1.5) / 4.0))
                if k <= 0: continue
                w = s.nat[y][x] == '~'
                other = dry if w else wet
                d = min([math.hypot(x - a, y - b) for a, b in other if abs(a - x) <= R and abs(b - y) <= R] or [R + 1])
                if d > R: continue
                n = amp * k * s.noise(x, y, f, 11)
                if not w and n < -(d - 0.5): s.g[y][x] = '~'                # the sea eats a bay into the beach
                elif w and n > d - 0.5: s.g[y][x] = land                    # a spit of sand runs out into it

    # ---- what stands
    def put(s, ch, *pts):
        for x, y in pts:
            if s.t[y][x] != ' ' and s.t[y][x] != ch: print('  ! %s: %s at %d,%d put over %s' % (s.key, ch, x, y, s.t[y][x]))
            s.t[y][x] = ch

    def line(s, ch, x0, y0, x1, y1, step):
        """A row of the same piece, every `step` tiles from one end to the other (a wall, a fence)."""
        n = max(abs(x1 - x0), abs(y1 - y0)) // step
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i * step // max(1, n * step); y = y0 + (y1 - y0) * i * step // max(1, n * step)
            s.t[y][x] = ch

    def write(s):
        for y in range(s.h):                                               # its edge: the world's own ground, in a band that wanders, so no straight line shows (0.99.1)
            for x in range(s.w):
                edge = min(x, y, s.w - 1 - x, s.h - 1 - y)
                if s.g[y][x] == '.' and edge < 2.5 + 1.8 * s.noise(x, y, 0.33, 9): s.g[y][x] = ' '
        if s.nat:                                                           # grass is not laid over the world's own water and rock: they stay
            for y in range(s.h):
                for x in range(s.w):
                    if s.wet(x, y) and s.g[y][x] in '.,:': s.g[y][x] = ' '
                    if s.wet(x, y) and s.t[y][x] != ' ' and s.g[y][x] != '=' and s.legend.get(s.t[y][x], '') not in WETOK: print('  ! %s: %s at %d,%d stands in the water' % (s.key, s.t[y][x], x, y))
        for y in range(s.h):                                               # nobody lives in the water, the rock or the lava the map lays
            for x in range(s.w):
                if s.g[y][x] in '~#^' and s.t[y][x] in 'gsM':           # one of the folk set down in the water: they stand on the nearest dry tile
                    ch = s.t[y][x]; s.t[y][x] = ' '
                    for r in range(1, 6):
                        spot = next(((x + dx, y + dy) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if 0 <= x + dx < s.w and 0 <= y + dy < s.h
                                     and s.g[y + dy][x + dx] not in '~#^ ' and s.t[y + dy][x + dx] == ' ' and not s.wet(x + dx, y + dy)), None)
                        if spot: s.t[spot[1]][spot[0]] = ch; break
                elif s.g[y][x] in '~#^' and s.t[y][x] != ' ' and s.legend.get(s.t[y][x], '') not in WETOK: print('  ! %s: %s at %d,%d stands in %s' % (s.key, s.t[y][x], x, y, s.g[y][x]))
        out = ['# %s. Drawn by art_src/villages98.py: edit it there.' % s.name, 'name ' + s.name]
        if s.chief: out.append('chief ' + s.chief)
        for k, v in s.legend.items(): out.append('legend %s %s' % (k, v))
        out.append('ground'); out += ['|' + ''.join(r) + '|' for r in s.g]
        out.append('things'); out += ['|' + ''.join(r) + '|' for r in s.t]
        os.makedirs(os.path.join(ROOT, 'data', 'villages'), exist_ok=True)
        open(os.path.join(ROOT, 'data', 'villages', s.key + '.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print('wrote', s.key, s.w, 'x', s.h)


# ============================================================================ 1.1.1: every village is the keep of a war camp
STRUCT = set('HRLSTWVGNPfF')                                            # the letters that are buildings and walls whatever the map (src/outpost.gd V_THINGS)
HEX = ('swamp', 'fungal', 'desert', 'barrens', 'volcanic', 'crystal')

def warcamp(m):
    """What makes a village a place to think twice about. The village as it was drawn is the keep. Round it, filling the ground out to the
    map's edge, goes the war camp: knots of tents about their fires with weapon racks, banners, cages and practice dummies, and the
    warriors who sleep there; round all of it a line of sharpened stakes and skulls on poles with a watchtower at each corner, open only
    where a road goes through; up the road from the way in, a gauntlet of braziers, banners and skull poles under two gate towers with
    sentries; and at the clan's fire a war drum, a totem, a heap of skulls and braziers. Inside the keep the grass is trodden to bare earth."""
    z = m.key.split('_')[0]; W, H = m.w, m.h
    K = {'α': 'tent_' + z, 'β': 'campfire', 'γ': 'rack_' + z, 'δ': 'banner_' + z, 'ε': 'spikes', 'ζ': 'skull_pole', 'η': 'brazier', 'θ': 'tower_' + z, 'ι': 'war_drum',
         'κ': 'skull_heap', 'λ': 'cage_beast', 'μ': 'dummy', 'ν': 'totem_goblin' if z == 'meadow' else 'totem_' + z, 'ο': 'bone_pile', 'π': 'crate_stack'}
    m.legend.update(K)
    def name(ch): return m.legend.get(ch, '')
    def is_struct(ch): return ch != ' ' and ((ch in STRUCT and ch not in m.legend) or name(ch).split('_')[0] in ('hut', 'hall', 'store', 'tower', 'wall', 'wallv', 'gate', 'tent', 'pen', 'lm'))
    pts = [(x, y) for y in range(H) for x in range(W) if is_struct(m.t[y][x])]
    if not pts: return
    bx0 = max(6, min(p[0] for p in pts) - 2); bx1 = min(W - 7, max(p[0] for p in pts) + 2); by0 = max(6, min(p[1] for p in pts) - 3); by1 = min(H - 7, max(p[1] for p in pts) + 2)
    def ground_ok(x, y): return 0 <= x < W and 0 <= y < H and m.g[y][x] in '.,sio' and not m.wet(x, y)
    def road(x, y, r=1):
        return any(0 <= x + dx < W and 0 <= y + dy < H and m.g[y + dy][x + dx] in ':=' for dy in range(-r, r + 1) for dx in range(-r, r + 1))
    def clear(x, y, rx, ry):
        return all(0 <= x + dx < W and 0 <= y + dy < H and m.t[y + dy][x + dx] == ' ' for dy in range(-ry, ry + 1) for dx in range(-rx, rx + 1))
    def edge(x, y): return min(x, y, W - 1 - x, H - 1 - y)
    def put(ch, x, y, rx=1, ry=1, on_road=False):
        if edge(x, y) < 5 or not ground_ok(x, y) or not clear(x, y, rx, ry) or (not on_road and road(x, y, 1)): return False
        m.t[y][x] = ch; return True
    # ---- the keep's ground: trodden bare, with grass left in patches
    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            if m.g[y][x] == '.' and m.noise(x, y, 0.5, 21) > -0.3 and not m.wet(x, y): m.g[y][x] = ','
    # ---- the gauntlet: from the way in, up the road
    E = next(((x, y) for y in range(H) for x in range(W) if m.t[y][x] == 'E'), None)
    if E:
        ex, ey = E; cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0; dx, dy = cx - ex, cy - ey
        horiz = abs(dx) > abs(dy); sx = (1 if dx > 0 else -1) if horiz else 0; sy = 0 if horiz else (1 if dy > 0 else -1); px, py = (0, 1) if horiz else (1, 0)
        seq = ['η', 'ζ', 'δ', 'η', 'ζ']
        for i, k in enumerate(range(3, 16, 3)):
            x, y = ex + sx * k, ey + sy * k
            if edge(x, y) < 5: continue
            for side in (-1, 1): put(seq[i], x + px * 3 * side, y + py * 3 * side, 1, 1)
        gx, gy = ex + sx * 6, ey + sy * 6                                 # the gate towers, and the two who stand under them
        for side in (-1, 1):
            put('θ', gx + px * 6 * side, gy + py * 6 * side, 3, 3); put('s', gx + px * 2 * side, gy + py * 2 * side, 0, 0, True)
    # ---- the line of stakes round everything, a tower at each corner
    inset = 6; x0, y0, x1, y1 = inset, inset, W - 1 - inset, H - 1 - inset; rad = 6.0; ring = []
    for x in range(x0 + int(rad), x1 - int(rad) + 1): ring += [(x, y0), (x, y1)]
    for y in range(y0 + int(rad), y1 - int(rad) + 1): ring += [(x0, y), (x1, y)]
    for (ccx, ccy, a0) in ((x0 + rad, y0 + rad, math.pi), (x1 - rad, y0 + rad, -math.pi / 2), (x1 - rad, y1 - rad, 0.0), (x0 + rad, y1 - rad, math.pi / 2)):
        for i in range(1, 9): a = a0 + (math.pi / 2) * i / 9.0; ring.append((int(round(ccx + math.cos(a) * rad)), int(round(ccy + math.sin(a) * rad))))
        a = a0 + math.pi / 4; put('θ', int(round(ccx + math.cos(a) * (rad + 0.5))), int(round(ccy + math.sin(a) * (rad + 0.5))), 3, 3)
    n = 0
    for (x, y) in sorted(set(ring)):
        if (x + y) % 2: continue
        if road(x, y, 2) or (bx0 <= x <= bx1 and by0 <= y <= by1) or any(is_struct(m.t[yy][xx]) for yy in range(max(0, y - 3), min(H, y + 4)) for xx in range(max(0, x - 3), min(W, x + 4))): continue
        if any(m.t[yy][xx] not in ' εζδ' for yy in range(max(0, y - 2), min(H, y + 3)) for xx in range(max(0, x - 2), min(W, x + 3))): continue
        n += 1; put('ζ' if n % 7 == 0 else ('δ' if n % 11 == 0 else 'ε'), x, y, 0, 0)
    # ---- the war camp between the keep and the stakes: knots of tents about a fire
    made = 0
    for gy_ in range(inset + 4, H - inset - 2, 6):                      # wherever there is open ground for one, inside the walls or out
        for gx_ in range(inset + 5, W - inset - 4, 9):
            x = gx_ + int(round(m.noise(gx_, gy_, 0.9, 31) * 1.5)); y = gy_ + int(round(m.noise(gx_, gy_, 0.9, 37)))
            if made >= 12 or not all(ground_ok(x + ddx, y + ddy) for ddy in range(-2, 3) for ddx in range(-4, 5)) or not clear(x, y, 4, 3) or road(x, y, 1): continue
            if not put('β', x, y, 1, 1): continue
            made += 1; tents = 0
            for (ox, oy) in ((-3, -1), (3, -1), (0, -2), (-3, 2), (3, 2)):
                if tents < 2 + made % 2 and put('α', x + ox, y + oy, 2, 1): tents += 1
            put('γ' if made % 2 else 'π', x - 2, y + 2, 2, 1); put('δ', x + 2, y - 2, 1, 1); put(('λ', 'μ', 'ο')[made % 3], x + 2, y + 2, 2, 1)
            put('g', x + 1, y + 1, 0, 0); put('g' if made % 2 else 'M', x - 2, y, 0, 0)
    # ---- the clan's fire: a drum, a totem, skulls, and braziers about it
    fire = next(((x, y) for y in range(H) for x in range(W) if m.t[y][x] != ' ' and (name(m.t[y][x]) == 'bonfire' or (m.t[y][x] == 'O' and 'O' not in m.legend))), None)
    if fire is None:
        fx_, fy_ = int((bx0 + bx1) / 2), int((by0 + by1) / 2)
        for r in range(0, 8):
            spot = next(((fx_ + ddx, fy_ + ddy) for ddy in range(-r, r + 1) for ddx in range(-r, r + 1) if ground_ok(fx_ + ddx, fy_ + ddy) and clear(fx_ + ddx, fy_ + ddy, 3, 2)), None)
            if spot: m.legend['Ω'] = 'bonfire'; m.t[spot[1]][spot[0]] = 'Ω'; fire = spot; break
    if fire:
        fx_, fy_ = fire
        for (ch, ox, oy) in (('ι', -3, 1), ('κ', 3, 1), ('η', -5, -1), ('η', 5, -1), ('ν', 0, -4), ('η', -4, 3), ('η', 4, 3)):
            x, y = fx_ + ox, fy_ + oy
            if 0 <= x < W and 0 <= y < H and ground_ok(x, y) or (0 <= x < W and 0 <= y < H and m.g[y][x] in ':' ):
                if clear(x, y, 2, 1): m.t[y][x] = ch


MAPS = {}
WETOK = ('lm_stilt_hut', 'eel_trap', 'lm_shipwreck', 'rowboat', 'reeds', 'lily', 'pier', 'ship_moored', 'reeds_rush', 'seagrass')      # what may stand in the water


def village(fn):
    MAPS[fn.__name__] = fn
    return fn


# ============================================================================ GREENMEADOW: the Hedge Goblins

@village
def meadow_lookout():
    """The Goblin Lookout: the hedge goblins' chief town, in a hollow under a ridge of rock. A stockade on three sides with towers at its
    corners and either side of the gate; one street up from the gate to the chief's longhouse on its terrace, the clan's fire in the
    square half way; the trappers' huts and the soul bench to the west, the storehouse, the pen and the garden to the east, homes in
    the two south corners. Laid out clean: grass between the yards, each house with only what it needs beside it."""
    m = Map('meadow_lookout', 64, 48, 'The Goblin Lookout', chief='f2 Chief Nettlegrin')
    m.fill('.', 0, 0, 63, 47)
    # the ridge behind it: rock along the north, ragged at its foot, with trees on top
    m.rows('#', [
        '      xxxxxxx         xxxxxxxxxx               xxxxxxx          ',
        '   xxxxxxxxxxxxx   xxxxxxxxxxxxxxxxxx      xxxxxxxxxxxxxxxx     ',
        '  xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx   ',
        ' xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx ',
        ' xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx ',
        '  xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  ',
        '   xxxxxxxx xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx xxxxxxxx   ',
        '     xxxx     xxxxxx  xxxxxxxxxxxxxxxxxxxxxx  xxxxx     xxxx     ',
        '                         xxxxxxxxxxxxxxxx                       ',
    ])
    m.fill('o', 24, 10, 38, 18)                                    # the chief's terrace
    # the streets: one up from the gate to the terrace, one across past the square, a lane to each yard
    m.path(':', [(31.5, 47), (31.5, 19)], 1.5)
    m.ell(':', 31.5, 26, 5.5, 3.2)                                  # the square round the fire
    m.path(':', [(9, 30), (20, 31), (31.5, 30), (43, 31), (54, 30)], 0.9)
    m.path(':', [(9, 19.5), (16, 20.5), (24, 19.5)], 0.8); m.path(':', [(39, 19.5), (47, 20.5), (55, 19.5)], 0.8)
    m.path(':', [(15, 19.5), (15, 30)], 0.7); m.path(':', [(48, 19.5), (48, 30)], 0.7)
    m.fill(',', 41, 23, 56, 26)                                     # the pen's trodden yard
    m.fill(',', 41, 33, 47, 36)                                     # the garden's beds
    m.fill(',', 7, 38, 56, 39)                                      # along the foot of the wall
    # ---- the stockade
    m.put('T', (5, 10), (57, 10), (5, 39), (57, 39), (28, 39), (34, 39))
    for y in range(13, 38, 3): m.put('V', (5, y), (58, y))
    for x in range(8, 27, 3): m.put('W', (x, 39))
    for x in range(38, 56, 3): m.put('W', (x, 39))
    m.put('G', (31, 39))
    # ---- the chief's terrace and longhouse
    m.put('L', (31, 15)); m.put('C', (36, 16)); m.put('B', (31, 18))
    m.put('U', (25, 13), (38, 13)); m.put('u', (26, 17), (37, 17))
    # ---- the square: the fire, the totem, the benches round it
    m.put('O', (31, 26)); m.put('I', (31, 23)); m.put('e', (27, 26), (35, 26))
    # ---- west: the trappers' two huts, the soul bench, the round houses
    m.put('H', (11, 17), (19, 17)); m.put('D', (15, 22)); m.put('t', (22, 18))
    m.put('J', (11, 26)); m.put('j', (8, 25), (14, 25), (9, 28), (13, 28)); m.put('X', (20, 26))
    m.put('R', (11, 36), (19, 36)); m.put('p', (15, 33))
    # ---- east: the storehouse, a hut, the pen with its cages, the garden
    m.put('S', (44, 17)); m.put('y', (48, 17)); m.put('H', (53, 17))
    m.put('P', (49, 25)); m.put('x', (43, 25), (55, 25))
    for x in range(41, 48): m.put('f', (x, 32)); m.put('f', (x, 37))
    for y in range(33, 37): m.put('F', (40, y)); m.put('F', (48, y))
    m.t[32][44] = ' '
    for x in (42, 44, 46):
        for y in (34, 36): m.put('m', (x, y))
    m.put('R', (52, 36)); m.put('w', (52, 32)); m.put('l', (37, 36))
    # ---- outside: trees on the ridge and round the wall, the way in
    m.put('A', (2, 0), (16, 0), (35, 0), (44, 0), (60, 0)); m.put('a', (19, 0), (40, 0), (57, 0))
    m.put('A', (1, 16), (62, 23), (1, 30), (62, 33), (1, 43), (62, 44)); m.put('a', (2, 37), (61, 40))
    m.put('^', (2, 11), (60, 12))
    m.put('i', (28, 42), (35, 42))
    m.put('a', (7, 21), (40, 23), (24, 34))                        # a few old trees left standing for shade
    # ---- who lives here
    m.put('s', (29, 37), (34, 37), (27, 18), (36, 18))
    m.put('g', (12, 21), (17, 28), (10, 32), (17, 33), (27, 29), (36, 29), (44, 21), (51, 21), (52, 28), (44, 29), (50, 34), (22, 22))
    m.put('M', (46, 26), (53, 27))
    m.put('E', (31, 47))
    return m


@village
def meadow_hedgerow():
    """Hedge Row: the goblin trappers' hamlet in the old hedges. Lines of hedge and oak cut the ground into small fields, the way the farms
    once did; every run through them is snared. A brook runs across the middle under two plank bridges. The head trapper's lodge stands in
    the middle field with the fire in front of it, the trappers' yards in the field to the west, the store and the pen to the east, and
    the homes south of the brook."""
    m = Map('meadow_hedgerow', 60, 46, 'Hedge Row', chief='f2 Snarejack', legend={'a': 'tree_oak1', 'A': 'tree_oak0'})
    m.fill('.', 0, 0, 59, 45)
    # the brook, and its banks of soft ground
    brook = [(4, 30), (8, 29), (12, 31), (19, 30), (26, 28), (33, 28), (40, 29), (47, 27), (54, 26)]
    m.path(',', brook, 2.0); m.ell(',', 4, 30, 4.2, 3.2, 0.1, 1); m.ell(',', 54, 26, 5.2, 3.4, 0.1, 2)
    m.path('~', brook, 1.3); m.ell('~', 4, 30, 3.2, 2.2, 0.1, 1); m.ell('~', 54, 26, 4.2, 2.5, 0.1, 2)      # a spring pond it rises from, a pool it runs out into
    # the ways through: in from the south over the bridge, up to the fire; a lane to each field
    m.path(':', [(30, 45), (30, 37), (30, 30), (30, 22)], 1.2)
    m.ell(':', 30, 20, 4.5, 2.4)
    m.fill('o', 25, 12, 35, 16)                                     # the lodge's yard, laid with flags
    m.path(':', [(26, 20), (19, 18), (11, 16)], 0.8); m.path(':', [(34, 20), (41, 18), (48, 15)], 0.8)
    m.path(':', [(30, 35), (21, 36), (13, 36)], 0.8); m.path(':', [(30, 35), (39, 36), (47, 36)], 0.8)
    m.fill(',', 46, 18, 54, 21)                                     # the pen's yard
    m.fill(',', 26, 38, 34, 41)                                     # the garden
    for x in range(28, 33): m.g[29][x] = '='; m.g[30][x] = '='; m.g[28][x] = '=' if m.g[28][x] == '~' else m.g[28][x]
    # ---- the hedges: oak and bush in lines, the old field bounds, with gaps where the ways go through
    def hedge(pts, gaps=(), seed=0):
        for i, (x, y) in enumerate(pts):
            if any(a <= (x if len(set(p[1] for p in pts)) == 1 else y) <= b for a, b in gaps): continue
            ch = 'A' if (i + seed) % 3 == 0 else ('a' if (i + seed) % 3 == 1 else 'z')
            if m.t[y][x] == ' ' and m.g[y][x] != '~': m.t[y][x] = ch
    hedge([(x, 2) for x in range(2, 59, 4)], seed=1)
    hedge([(1, y) for y in range(6, 44, 4)], gaps=[(13, 17)], seed=2); hedge([(58, y) for y in range(6, 44, 4)], gaps=[(11, 15)], seed=3)
    hedge([(20, y) for y in range(6, 25, 3)], gaps=[(15, 20)], seed=4); hedge([(40, y) for y in range(6, 25, 3)], gaps=[(14, 19)], seed=5)
    hedge([(x, 34) for x in range(4, 24, 3)], gaps=[(11, 15)], seed=6); hedge([(x, 34) for x in range(37, 58, 3)], gaps=[(44, 48)], seed=7)
    # ---- the head trapper's lodge and the fire
    m.put('L', (30, 12)); m.put('C', (35, 13)); m.put('B', (30, 15)); m.put('U', (24, 11), (36, 11)); m.put('u', (25, 15), (35, 15))
    m.put('O', (30, 20)); m.put('e', (26, 21), (34, 21)); m.put('I', (30, 17))
    # ---- the trappers' field, west: two huts with their racks, the soul bench, the cages
    m.put('H', (7, 10), (15, 10)); m.put('r', (4, 13)); m.put('D', (15, 13))
    m.put('J', (10, 21)); m.put('j', (7, 20), (13, 20), (8, 23), (12, 23)); m.put('x', (4, 25), (16, 24))
    # ---- the store and the pen, east
    m.put('S', (46, 10)); m.put('y', (51, 10)); m.put('H', (55, 10))
    m.put('P', (50, 21)); m.put('x', (44, 21), (56, 21))
    # ---- the homes, south of the brook
    m.put('R', (7, 39), (14, 40), (21, 39)); m.put('p', (10, 43)); m.put('l', (4, 43))
    m.put('H', (46, 40)); m.put('R', (39, 39), (54, 39)); m.put('w', (50, 43))
    for x in range(26, 35): m.put('f', (x, 37)); m.put('f', (x, 42))
    for y in range(38, 42): m.put('F', (25, y)); m.put('F', (35, y))
    m.t[42][30] = ' '; m.g[42][30] = ':'; m.t[37][30] = ' '
    for x in (27, 29, 31, 33):
        for y in (39, 41): m.put('m', (x, y))
    m.put('i', (28, 44), (32, 44))
    # ---- who lives here
    m.put('s', (28, 31), (32, 31), (28, 43), (32, 43))
    m.put('g', (9, 16), (13, 25), (6, 18), (45, 14), (52, 24), (46, 24), (10, 37), (18, 37), (42, 37), (51, 37), (26, 23), (34, 23))
    m.put('M', (48, 24), (5, 22))
    m.put('E', (30, 45))
    return m



@village
def meadow_orchard():
    """The Cider Orchard: a farm the goblins burned to drive its creatures out, and kept. The east half of the orchard is black stumps
    and charred trees; the west half still blossoms in its old rows. The farm's long barn is the chief's hall now, the cider press works
    for the goblins, barrels and apples everywhere, the souls jarred in the press yard. A pond with a jetty below, tents pitched between
    the trees, and the orchard's old fence round it, broken where they came through."""
    m = Map('meadow_orchard', 62, 44, 'The Cider Orchard', chief='f2 Old Grubbins', legend={'A': 'tree_blossom0', 'a': 'tree_oak1', '7': 'tree_charred0',
        'Q': 'cider_press', 'Y': 'apple_crates', '8': 'barrel_stack'})
    m.fill('.', 0, 0, 61, 43)
    m.ell(',', 46, 14, 12, 8, 0.1, 3)                               # the burned half: bare ash and earth
    m.fill('o', 24, 9, 36, 14)                                      # the barn's yard
    m.ell('~', 50, 35, 6, 3.6, 0.1, 6)                              # the pond
    for x in range(44, 51): m.g[35][x] = '='; m.g[36][x] = '='     # the jetty out into it
    m.path(':', [(31, 43), (31, 33), (30, 15)], 1.3)
    m.ell(':', 30, 25, 5, 2.6)                                      # the feast fire's ring
    m.path(':', [(25, 25), (18, 23)], 0.9); m.path(':', [(31, 33), (20, 35), (11, 35)], 0.8); m.path(':', [(31, 33), (40, 35), (44, 35)], 0.8)
    m.path(':', [(35, 15), (44, 17), (52, 16)], 0.7)
    m.ell(',', 18.5, 25, 5.2, 4.2, 0.08, 2)                          # the press yard
    # ---- the orchard's fence, all round, broken where they came through
    for x in range(2, 60):
        if x not in (29, 30, 31, 32, 33, 15, 16, 47, 48, 49) and (x * 7) % 11 != 3: m.put('f', (x, 42))
        if x not in (12, 13, 14, 41, 42, 43) and (x * 5) % 13 != 4: m.put('f', (x, 2))
    for y in range(3, 42):
        if y not in (20, 21, 22) and (y * 3) % 10 != 7: m.put('F', (1, y))
        if y not in (24, 25, 26) and (y * 7) % 9 != 5: m.put('F', (60, y))
    # ---- the west half: the old rows still in blossom, one tent pitched under them
    for y in (6, 11, 16):
        for x in range(5, 21, 5): m.put('A' if (x + y) % 3 else 'a', (x, y))
    m.put('N', (13, 9))
    # ---- the east half: burned, black trees and stumps in what were its rows
    for (x, y) in ((40, 7), (48, 7), (56, 7), (44, 12), (52, 12), (40, 17), (56, 17)): m.put('7', (x, y))
    for (x, y) in ((44, 7), (52, 7), (40, 12), (56, 12), (48, 12), (52, 17)): m.put('&', (x, y))
    m.put('T', (57, 26)); m.put('x', (45, 23), (49, 23))
    # ---- the farm: the long barn is the chief's hall, the war chest in its yard
    m.put('L', (30, 12)); m.put('C', (35, 13)); m.put('B', (30, 16)); m.put('U', (24, 10), (36, 10)); m.put('u', (25, 14), (35, 14))
    m.put('8', (21, 12)); m.put('w', (40, 14))
    # ---- the press yard: the press, its barrels and apples, the souls jarred beside it
    m.put('Q', (18, 22)); m.put('Y', (22, 23)); m.put('8', (15, 25))
    m.put('J', (19, 27)); m.put('j', (16, 27), (22, 27), (17, 29), (21, 29))
    # ---- the feast fire
    m.put('O', (30, 25)); m.put('e', (26, 25), (34, 25)); m.put('I', (30, 22))
    # ---- homes south: round houses by the pond and in the west corner, a hut, the hides
    m.put('R', (8, 36), (16, 37), (40, 32)); m.put('H', (23, 38)); m.put('p', (12, 32)); m.put('D', (5, 40)); m.put('l', (36, 39))
    m.put('i', (28, 43), (34, 43))
    # ---- who lives here
    m.put('s', (28, 40), (34, 40), (56, 28), (26, 15))
    m.put('g', (9, 13), (16, 7), (17, 24), (24, 30), (31, 28), (36, 27), (46, 20), (52, 10), (11, 39), (21, 34), (41, 36), (40, 10))
    m.put('M', (10, 21), (50, 20))
    m.put('E', (31, 43))
    return m


# ============================================================================ THORNWOOD: the Thorn Goblins

FOREST = {'A': 'tree_darkoak0', 'a': 'tree_darkoak1', 'z': 'bush_dark', 'Z': 'fern', 'v': 'glowshrooms', '7': 'tree_dead0', 'q': 'web_frame',
          '5': 'saw_pit', '6': 'lumber_stack', '9': 'log_sled', 'Y': 'cocoon_rack', 'Q': 'silk_spools', 'x': 'cage_spider', '8': 'cage_beast', '&': 'stump'}


@village
def forest_thornkeep():
    """Thornkeep: the Thorn Goblins' hold on a knoll in the old wood. A ring of rock stands round the top of the knoll with one way up,
    from the south, through the gate; a log hall and the chief's stockade inside, the bunk huts and the store, the tannery racks and the
    pen where they keep the lurkers they have caught; and the dark wood right up to the rock all round."""
    m = Map('forest_thornkeep', 62, 46, 'Thornkeep', chief='f2 Warlord Briarback', legend=dict(FOREST))      # outside the rock the wood is left as it grows
    m.ell('#', 31, 21, 27, 18.5, 0.04, 2)                           # the knoll's rock ring ...
    m.ell('.', 31, 21, 24.5, 16, 0.05, 3)                           # ... and its grassy top
    m.path(':', [(31, 45), (31, 38), (31, 30), (31, 20)], 1.2)       # the way up through the gap in the rock
    m.path(',', [(31, 45), (31, 36)], 2.2)
    m.fill('o', 24, 7, 38, 15)
    m.ell(':', 31, 25, 6, 3.4); m.path(':', [(25, 25), (15, 22), (10, 18)], 0.9); m.path(':', [(37, 25), (47, 22), (51, 17)], 0.9)
    m.path(':', [(26, 29), (18, 32)], 0.8); m.path(':', [(36, 29), (44, 32)], 0.8)
    # ---- the gate in the gap, and the towers on the rock either side
    m.put('G', (31, 39)); m.put('T', (28, 36), (34, 36), (8, 21), (54, 21), (36, 7))
    # ---- the hall on its flags, the war chest, the clan's banners and totems
    m.put('L', (31, 12)); m.put('C', (36, 13)); m.put('B', (31, 16)); m.put('n', (24, 8), (38, 8)); m.put('I', (27, 16), (35, 16)); m.put('u', (25, 14), (37, 14))
    m.put('O', (31, 25)); m.put('e', (27, 25), (35, 25)); m.put('U', (26, 22), (36, 22))
    # ---- west: bunk huts, the tannery, the soul bench
    m.put('H', (12, 13), (19, 12)); m.put('R', (11, 28)); m.put('r', (10, 16), (14, 17)); m.put('D', (19, 16)); m.put('K', (22, 14)); m.put('l', (9, 24))
    m.put('J', (15, 22)); m.put('j', (12, 21), (18, 21), (13, 24), (17, 25)); m.put('8', (14, 31)); m.put('p', (16, 28))
    m.put('R', (20, 34))
    # ---- east: the store, the pen of caught lurkers, the log stack, the cages
    m.put('S', (45, 11)); m.put('y', (50, 12)); m.put('P', (49, 19)); m.put('x', (44, 21), (54, 17)); m.put('6', (51, 25))
    m.put('H', (48, 31)); m.put('R', (41, 33)); m.put('p', (45, 33))
    # ---- the wood round the knoll
    for (x, y) in ((1, 2), (6, 1), (12, 0), (19, 1), (42, 0), (49, 1), (56, 2), (60, 6), (61, 13), (60, 22), (61, 30), (59, 37), (54, 42), (47, 44), (40, 43),
                   (22, 43), (15, 44), (8, 42), (2, 37), (0, 29), (1, 21), (0, 13), (3, 7), (25, 0), (37, 1)):
        m.put('A' if (x + y) % 3 else 'a', (x, y))
    for (x, y) in ((4, 4), (58, 9), (57, 40), (5, 40), (35, 44), (27, 44), (20, 2), (44, 3)): m.put('z', (x, y))
    for (x, y) in ((3, 16), (59, 26), (10, 43), (52, 44), (28, 1), (40, 0)): m.put('v', (x, y))
    m.put('i', (29, 41), (33, 41))
    # ---- what makes it lived in: tents for those without a hut, the drill yard, wood, and what is left lying about
    m.put('N', (38, 31), (25, 33))
    # ---- who lives here
    m.put('s', (30, 36), (32, 36), (8, 23), (54, 23), (34, 7))
    m.put('g', (12, 18), (17, 26), (13, 30), (22, 32), (27, 28), (35, 28), (45, 15), (52, 22), (47, 29), (43, 35), (21, 19), (41, 23))
    m.put('M', (49, 23), (39, 20))
    m.put('E', (31, 45))
    return m


@village
def forest_logging():
    """The Loggers' Camp: a wide clear-cut in the wood, the stumps left in rows where the old trees were felled. Saw benches and stacks of
    planks along the haul road, sleds of logs waiting, the foreman's lodge on the rise to the north, the bunk huts round the cook fire,
    and a brook down the east side the logs are floated on."""
    m = Map('forest_logging', 64, 44, "The Loggers' Camp", chief='f2 Foreman Gnashtooth', legend=dict(FOREST))
    m.fill('.', 0, 0, 63, 43)
    m.ell(',', 32, 22, 29, 19, 0.06, 5)                             # the clear-cut, its ground torn up
    m.ell('.', 12, 33, 6, 4, 0.1, 1); m.ell('.', 50, 9, 5, 3, 0.1, 2)
    brook = [(56, 0), (55, 8), (57, 16), (55, 24), (56, 32), (54, 43)]
    m.path(',', brook, 2.6); m.path('~', brook, 1.2)
    m.path(':', [(31, 43), (31, 30), (30, 18), (31, 11)], 1.4)       # the haul road
    m.path(':', [(30, 22), (44, 24), (53, 25)], 1.1); m.path(':', [(30, 26), (18, 27), (9, 24)], 0.9)
    for y in (24, 25, 26): 
        for x in (54, 55, 56, 57): m.g[y][x] = '='
    m.fill('o', 24, 6, 38, 12)
    # ---- the foreman's lodge on the rise
    m.put('L', (31, 9)); m.put('C', (36, 10)); m.put('B', (31, 13)); m.put('n', (24, 6), (38, 6)); m.put('u', (25, 11), (37, 11)); m.put('I', (27, 13), (35, 13))
    # ---- along the haul road: saw benches, planks, sleds of logs
    m.put('5', (25, 18), (37, 17), (24, 32)); m.put('6', (20, 20), (41, 20), (38, 33)); m.put('9', (27, 22), (35, 23), (34, 36)); m.put('l', (20, 15), (42, 14), (45, 29), (17, 35))
    m.put('K', (23, 24), (39, 26)); m.put('c', (36, 29), (37, 30)); m.put('h', (26, 36))
    # ---- the bunk huts round the cook fire, west
    m.put('H', (8, 17), (15, 15)); m.put('R', (6, 26), (12, 30)); m.put('O', (12, 23)); m.put('e', (9, 22), (15, 22), (12, 26)); m.put('p', (18, 24)); m.put('D', (4, 21))
    m.put('b', (3, 17), (19, 17)); m.put('J', (17, 31)); m.put('j', (14, 33), (20, 33), (15, 35), (19, 35)); m.put('8', (5, 33), (8, 35)); m.put('r', (3, 29))
    # ---- east, by the brook: the store, the pen, the log landing
    m.put('S', (47, 13)); m.put('y', (51, 14)); m.put('P', (47, 36)); m.put('x', (51, 34), (52, 38)); m.put('6', (50, 21)); m.put('9', (51, 29)); m.put('l', (53, 18))
    m.put('H', (44, 9)); m.put('R', (49, 6)); m.put('p', (44, 18)); m.put('d', (42, 37))
    # ---- the wood round it
    for (x, y) in ((1, 1), (8, 0), (15, 1), (47, 0), (61, 2), (63, 10), (62, 20), (61, 30), (62, 40), (2, 40), (8, 43), (16, 42), (46, 43), (0, 9), (1, 18),
                   (0, 27), (1, 34), (60, 36), (22, 0), (40, 0), (24, 43), (38, 43)):
        m.put('A' if (x + y) % 3 else 'a', (x, y))
    for (x, y) in ((5, 3), (59, 4), (4, 38), (58, 42), (19, 41), (43, 41)): m.put('z', (x, y))
    # ---- the stumps, in the rows they were felled
    for y in range(4, 42, 4):
        for x in range(4, 52, 5):
            xx = x + (y // 4) % 2 * 2
            if abs(xx - 31) < 4 or m.g[y][xx] in ':~' or any(m.t[yy][xx2] != ' ' for yy in range(max(0, y - 2), min(m.h, y + 3)) for xx2 in range(max(0, xx - 2), min(m.w, xx + 3))): continue
            if (xx * 3 + y) % 7 in (0, 3): continue
            m.put('&', (xx, y))
    m.put('i', (29, 41), (33, 41))
    # ---- who lives here
    m.put('s', (29, 39), (33, 39), (53, 23), (27, 6))
    m.put('g', (10, 19), (16, 19), (8, 29), (17, 28), (26, 20), (36, 20), (28, 30), (40, 30), (46, 16), (49, 26), (46, 32), (22, 36), (35, 15))
    m.put('M', (47, 39), (11, 36))
    m.put('E', (31, 43))
    return m


@village
def forest_webwood():
    """The Webwood: where the goblins farm the wood's lurkers for silk, in a clearing they burned out of the trees. Web frames in long rows
    like a vineyard, the lurkers kept in cages and a great pen, racks of cocoons curing, the spinning hall where the silk is wound, and
    the dead trees round the edge hung with old web. The living wood stands back from it all round."""
    m = Map('forest_webwood', 60, 44, 'The Webwood', chief='f2 Silkmother Vesk', legend=dict(FOREST))
    m.fill('.', 0, 0, 59, 43)
    m.ell(',', 30, 22, 26, 18, 0.06, 7)                             # burned out of the wood: bare, ashy ground
    m.ell('.', 30, 22, 24, 16, 0.08, 8)
    m.fill(',', 8, 24, 26, 36)                                      # the web rows' ground
    m.path(':', [(30, 43), (30, 32), (30, 16)], 1.2); m.ell(':', 30, 19, 5, 2.6)
    m.path(':', [(25, 19), (14, 16), (8, 13)], 0.9); m.path(':', [(35, 19), (45, 17), (50, 14)], 0.9); m.path(':', [(30, 30), (40, 33), (48, 33)], 0.9)
    for x in range(10, 26, 3): m.path(':', [(x, 25), (x, 36)], 0.45)
    m.fill('o', 24, 5, 36, 11)
    # ---- the spinning hall, its yard, the war chest
    m.put('L', (30, 9)); m.put('C', (35, 10)); m.put('B', (30, 13)); m.put('Y', (23, 9), (37, 9)); m.put('Q', (25, 12), (35, 12)); m.put('u', (24, 7), (36, 7))
    m.put('O', (30, 19)); m.put('e', (26, 19), (34, 19), (30, 22)); m.put('I', (30, 16))
    # ---- the web rows, south-west
    for x in range(9, 26, 3):
        for y in (27, 31, 35): m.put('q', (x, y))
    # ---- the lurkers: cages and the great pen, east
    m.put('P', (46, 28)); m.put('x', (41, 24), (44, 23), (52, 24), (52, 31), (42, 36), (45, 37)); m.put('Y', (49, 34)); m.put('Q', (40, 30))
    # ---- homes, west and east
    m.put('H', (9, 12), (16, 9)); m.put('R', (5, 19)); m.put('p', (13, 19)); m.put('b', (4, 14), (20, 12)); m.put('D', (18, 15))
    m.put('H', (48, 13)); m.put('R', (54, 18), (43, 11)); m.put('S', (52, 8)); m.put('p', (47, 19)); m.put('k', (53, 12))
    m.put('J', (35, 25)); m.put('j', (32, 24), (38, 24), (33, 27), (37, 27)); m.put('Y', (40, 20))
    # ---- the dead trees round the clearing's edge, hung with old web, and the living wood behind them
    for (x, y) in ((6, 6), (13, 3), (48, 3), (55, 6), (57, 14), (57, 26), (55, 34), (49, 40), (12, 40), (5, 34), (3, 25), (3, 12)):
        m.put('7', (x, y))
    for (x, y) in ((8, 4), (52, 5), (56, 22), (4, 30), (51, 38), (9, 38)): m.put('q', (x, y))
    for (x, y) in ((0, 0), (5, 1), (19, 0), (26, 1), (36, 0), (42, 1), (58, 1), (59, 10), (59, 19), (58, 30), (59, 39), (55, 43), (43, 43), (18, 43), (5, 43),
                   (0, 39), (1, 30), (0, 20), (0, 8)):
        m.put('A' if (x + y) % 3 else 'a', (x, y))
    for (x, y) in ((2, 3), (57, 3), (2, 42), (57, 42), (26, 43), (34, 43)): m.put('z', (x, y))
    m.put('i', (28, 41), (32, 41)); m.put('v', (7, 22), (53, 27), (21, 5), (40, 39))
    m.put('N', (38, 39)); m.put('Q', (27, 31))
    # ---- who lives here
    m.put('s', (28, 39), (32, 39), (24, 12), (36, 13))
    m.put('g', (10, 15), (15, 18), (7, 22), (12, 29), (20, 33), (27, 24), (37, 22), (45, 16), (52, 21), (49, 32), (40, 34), (16, 37))
    m.put('M', (46, 31), (44, 26), (15, 26))
    m.put('E', (30, 43))
    return m


# ============================================================================ EMBERLEAF VALE: the Straw Reavers

AUTUMN = {'A': 'tree_autumn0', 'a': 'tree_maple0', '4': 'tree_maple1', '3': 'tree_gold0', 'z': 'bush_ember', 'Z': 'grass_russet', 'v': 'flower_r',
          '7': 'tree_charred0', '6': 'ruin_cottage', '5': 'stook', '9': 'pumpkin_pile', '0': 'pumpkin', '8': 'scarecrow_post', 'Y': 'crow_perch',
          'Q': 'mill_burnt', '2': 'd_sacks', '1': 'd_millstone', 'X': 'cart_cages', 'U': 'banner_autumn', 'I': 'scarecrow_post', '+': 'wagon',
          '&': 'fallen_log', '@': 'rowboat', 'q': 'reeds'}


@village
def autumn_hamlet():
    """The Burnt Hamlet: a farming village the reavers burned and moved into. The old manor's place is the chief's hall now, up a lane
    from the green and its well; the burnt cottages still stand in their scorched yards to the north-west, the reavers' tents pitched
    beside them; the fields to the north-east are theirs to reap, the taken stock penned to the east, the pumpkin patch to the south-east,
    and a split-rail fence along the front with the gate in it."""
    m = Map('autumn_hamlet', 64, 46, 'The Burnt Hamlet', chief='f2 Reaver-Chief Hollowgrin', legend=dict(AUTUMN))
    m.fill('.', 0, 0, 63, 45)
    m.ell(',', 13, 11, 11, 7, 0.08, 3)                                  # the burnt farm: scorched ground round the cottages
    m.ell('.', 21, 15, 4, 2.5, 0.1, 4)
    m.fill(',', 42, 4, 59, 18)                                          # the fields
    m.fill(',', 45, 36, 59, 42)                                         # the pumpkin patch
    m.fill('o', 25, 5, 39, 12)                                          # where the manor stood: its paving
    m.path(':', [(32, 45), (32, 13)], 1.4)                              # the lane up from the gate
    m.ell(':', 32, 25, 6.5, 3.6)                                        # the green
    m.path(':', [(5, 25), (20, 25.5), (32, 25), (44, 25.5), (59, 25)], 1.0)
    m.path(':', [(12, 25), (12, 18)], 0.7); m.path(':', [(50, 25), (50, 19)], 0.7); m.path(':', [(14, 25), (14, 35)], 0.7); m.path(':', [(47, 25), (47, 33)], 0.7)
    m.fill(',', 4, 43, 63, 43)
    # ---- the front fence and the gate
    for x in list(range(3, 29)) + list(range(36, 61)): m.put('f', (x, 43))
    m.put('u', (30, 43), (34, 43)); m.put('U', (29, 42), (35, 42))
    # ---- the hall where the manor stood
    m.put('L', (32, 10)); m.put('C', (37, 11)); m.put('B', (32, 13)); m.put('n', (26, 6), (38, 6)); m.put('u', (27, 12), (37, 12))
    # ---- the green: the fire, the well, the reavers' straw idol, benches
    m.put('O', (32, 25)); m.put('e', (28, 25), (36, 25)); m.put('w', (37, 22)); m.put('I', (32, 21))
    # ---- the burnt farm, north-west: the cottages, their charred trees, and the tents
    m.put('6', (8, 9), (18, 7)); m.put('7', (4, 14), (13, 13), (23, 10), (3, 5)); m.put('+', (22, 15)); m.put('2', (15, 11))
    m.put('N', (7, 19), (17, 19)); m.put('o', (12, 21)); m.put('h', (3, 19), (21, 20))
    # ---- the fields, north-east: wheat in rows, stooks, scarecrows, a fence along their foot
    for y in (6, 8, 10, 12):
        for x in range(43, 59):
            if not (x in (46, 47) and y in (10, 12)) and x != 52: m.put('!', (x, y))
    m.put('5', (44, 15), (48, 16), (55, 15), (58, 17)); m.put('8', (46, 11), (55, 5)); m.put('Y', (59, 13))
    for x in range(42, 60):
        if x not in (49, 50, 51): m.put('f', (x, 20))
    m.put('S', (40, 17)); m.put('2', (38, 18))
    # ---- the taken stock, east: the pen, the cages, the cart that hauls them
    m.put('P', (47, 31)); m.put('x', (53, 28), (55, 31)); m.put('X', (53, 35)); m.put('K', (42, 29)); m.put('r', (58, 27))
    # ---- the soul bench and its jars, west
    m.put('J', (8, 30)); m.put('j', (5, 29), (11, 29), (6, 32), (10, 32)); m.put('D', (19, 30))
    # ---- homes, south: the reavers' huts and round houses, a spit between them
    m.put('H', (6, 39), (15, 39)); m.put('R', (24, 39), (40, 39)); m.put('p', (22, 34)); m.put('h', (11, 35)); m.put('b', (27, 35), (28, 36))
    # ---- the pumpkin patch, south-east
    for y in (37, 39, 41):
        for x in range(46, 59, 2): m.put('0', (x + (y // 2) % 2, y))
    m.put('9', (56, 35)); m.put('8', (51, 39))
    # ---- the trees round it, and a few by the lanes
    for (x, y, c) in ((1, 1, 'A'), (8, 1, 'a'), (14, 2, '4'), (40, 1, 'A'), (62, 2, 'a'), (62, 10, '4'), (62, 21, 'A'), (1, 22, 'a'), (1, 34, '4'), (62, 33, 'a'),
                      (62, 44, 'A'), (1, 44, 'a'), (22, 2, '3'), (25, 30, 'a'), (39, 33, '3'), (20, 44, '4'), (44, 44, 'A')):
        m.put(c, (x, y))
    for (x, y) in ((3, 25), (60, 25), (19, 22), (44, 22), (29, 30), (36, 30)): m.put('z', (x, y))
    for (x, y) in ((10, 26), (52, 23), (27, 18), (37, 17), (5, 36), (34, 39)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (30, 41), (34, 41), (28, 12), (36, 13))
    m.put('g', (10, 22), (16, 23), (21, 28), (26, 27), (38, 27), (44, 23), (51, 22), (45, 34), (36, 36), (28, 37), (12, 34), (53, 40), (46, 14), (20, 12), (5, 27))
    m.put('M', (50, 33), (8, 16), (55, 21))
    m.put('E', (32, 45))
    return m


@village
def autumn_mill():
    """The Cinder Mill: the vale's great mill, burned, standing on its pond with its wheel still in the water. The reavers grind what they
    steal here: the mill yard is paved and heaped with sacks and millstones, the grain stores stand along its north side, the chief's
    hall looks down on it from the rise to the east, and the river runs down the west side, reeds along it and a boat drawn up."""
    m = Map('autumn_mill', 60, 44, 'The Cinder Mill', chief='f2 Miller Grist', legend=dict(AUTUMN))
    m.fill('.', 0, 0, 59, 43)
    m.ell(',', 36, 33, 13, 5, 0.06, 2)                                  # the mill yard, trodden bare
    m.fill('o', 30, 30, 42, 35)                                         # its paving
    m.fill('o', 42, 9, 56, 16)                                          # the hall's terrace
    m.path(':', [(14, 0), (16, 8), (22, 16), (28, 22), (34, 30)], 1.3)  # the lane from the gate down to the mill
    m.ell(':', 26, 20, 5.5, 3.2)                                        # the yard where they burn what they do not want
    m.path(':', [(26, 20), (36, 19), (44, 17)], 1.0); m.path(':', [(26, 20), (12, 24), (6, 28)], 0.9); m.path(':', [(36, 33), (48, 28), (54, 24)], 0.9)
    m.ell(',', 8, 33, 5, 4, 0.1, 6)                                     # the landing by the river
    # ---- the gate in a fence along the north
    for x in list(range(2, 12)) + list(range(17, 40)): m.put('f', (x, 1))
    m.put('u', (12, 2), (17, 2)); m.put('U', (11, 3), (18, 3))
    # ---- the chief's hall on the rise
    m.put('L', (49, 14)); m.put('C', (54, 15)); m.put('B', (49, 17)); m.put('n', (43, 10), (55, 10)); m.put('u', (44, 16), (54, 16))
    # ---- the mill on its pond, the yard before it
    m.put('Q', (36, 37)); m.put('2', (31, 31), (33, 30), (40, 31)); m.put('1', (42, 33), (30, 34)); m.put('+', (44, 36)); m.put('k', (29, 36)); m.put('h', (41, 35))
    # ---- the grain stores, the sacks, the burned rubbish fire
    m.put('S', (30, 12), (36, 12)); m.put('q', (33, 13)); m.put('O', (26, 20)); m.put('e', (22, 20), (30, 20)); m.put('I', (26, 17)); m.put('w', (20, 17))
    # ---- the reavers' camp, west and south-west
    m.put('N', (6, 9), (11, 13), (5, 18)); m.put('o', (9, 16)); m.put('H', (19, 26)); m.put('R', (13, 30)); m.put('p', (20, 31)); m.put('r', (4, 22))
    m.put('J', (20, 37)); m.put('j', (17, 36), (23, 36), (18, 39), (22, 39)); m.put('q', (3, 31), (4, 35), (13, 36)); m.put('@', (2, 38)); m.put('D', (29, 40))
    # ---- the taken stock, east
    m.put('P', (52, 31)); m.put('x', (47, 24), (56, 26), (57, 34)); m.put('X', (46, 39)); m.put('K', (44, 29))
    # ---- the fields above the mill, half reaped
    for y in (5, 7):
        for x in range(42, 57): m.put('!', (x, y))
    m.put('5', (44, 3), (48, 2), (53, 3)); m.put('8', (58, 6))
    # ---- trees
    for (x, y, c) in ((1, 4, 'A'), (58, 1, 'a'), (58, 13, '4'), (58, 21, 'A'), (1, 12, 'a'), (24, 3, '3'), (40, 2, 'a'), (26, 42, '7'), (31, 42, '7'), (58, 41, 'A'), (21, 9, '4')):
        m.put(c, (x, y))
    for (x, y) in ((16, 20), (38, 23), (52, 20), (24, 27)): m.put('z', (x, y))
    for (x, y) in ((13, 4), (34, 6), (40, 25), (6, 25)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (12, 4), (17, 4), (46, 17), (52, 17))
    m.put('g', (8, 12), (6, 20), (16, 13), (23, 23), (30, 23), (34, 15), (39, 28), (46, 33), (33, 37), (26, 33), (16, 32), (12, 33), (50, 25), (55, 37))
    m.put('M', (51, 35), (12, 18), (40, 9))
    m.put('E', (14, 0))
    return m


@village
def autumn_crowfields():
    """The Crowfields: open farmland the reavers keep as their own, scarecrows standing in every field and the crows that serve them on
    every perch. Their camp is in the middle where the four fields meet: the chief's hall, a great barn, the tents, the fire. A mere lies
    in the north-east corner, reeds round it."""
    m = Map('autumn_crowfields', 64, 46, 'The Crowfields', chief='f2 Old Scarrow', legend=dict(AUTUMN))
    m.fill('.', 0, 0, 63, 45)
    for (x0, y0, x1, y1) in ((3, 3, 25, 15), (39, 18, 52, 30), (3, 30, 25, 42), (39, 33, 60, 42)):
        m.fill(',', x0, y0, x1, y1)                                     # the four fields
    m.fill('o', 26, 5, 38, 11)                                          # the hall's yard
    m.path(':', [(32, 45), (32, 12)], 1.4)
    m.path(':', [(2, 24), (20, 24), (32, 24), (44, 24)], 1.0); m.ell(':', 32, 24, 6, 3.4)
    m.path(':', [(44, 24), (56, 22), (60, 17)], 0.8)
    # ---- the hall and the barn
    m.put('L', (32, 9)); m.put('C', (37, 10)); m.put('B', (32, 12)); m.put('U', (27, 6), (37, 6)); m.put('u', (28, 11), (36, 11))
    m.put('S', (42, 13), (46, 13)); m.put('2', (44, 15)); m.put('+', (49, 15))
    # ---- the camp where the fields meet
    m.put('O', (32, 24)); m.put('e', (28, 24), (36, 24)); m.put('I', (32, 20))
    m.put('N', (24, 19), (40, 30), (24, 29)); m.put('H', (17, 20)); m.put('R', (11, 20)); m.put('p', (20, 27)); m.put('o', (36, 28))
    m.put('J', (28, 31)); m.put('j', (25, 31), (31, 31), (26, 34), (30, 34)); m.put('D', (36, 33))
    # ---- the fields: wheat in rows, pumpkins, scarecrows in every one, crows on their perches
    for y in range(4, 15, 2):
        for x in range(4, 25):
            if x % 7 != 3: m.put('!', (x, y))
    for y in range(31, 42, 2):
        for x in range(4, 24, 2): m.put('0', (x + (y // 2) % 2, y))
    for y in (19, 22, 25, 28):
        for x in range(40, 52): m.put('!', (x, y))
    for y in range(34, 42, 2):
        for x in range(40, 60, 2): m.put('0', (x + (y // 2) % 2, y))
    m.put('8', (10, 9), (20, 5), (13, 36), (21, 40), (45, 20), (50, 27), (46, 37), (56, 40))
    m.put('Y', (1, 16), (26, 16), (38, 32), (61, 31), (26, 43), (1, 29))
    m.put('5', (6, 16), (10, 17), (14, 16)); m.put('9', (57, 32)); m.put('9', (6, 28))
    # ---- the taken stock
    m.put('P', (56, 28)); m.put('x', (53, 24), (59, 24)); m.put('X', (13, 44))
    # ---- the mere and its reeds, trees round the edge
    for (x, y) in ((52, 4), (51, 8), (53, 12), (55, 15), (58, 15)): m.put('q', (x, y))
    m.put('@', (53, 10))
    for (x, y, c) in ((1, 1, 'A'), (12, 0, 'a'), (36, 1, '4'), (46, 2, '3'), (1, 45, 'a'), (62, 45, '4'), (62, 20, 'A'), (45, 45, 'a'), (18, 45, 'A')):
        m.put(c, (x, y))
    for (x, y) in ((26, 2), (39, 4), (2, 23), (62, 25), (35, 41)): m.put('z', (x, y))
    # ---- who lives here
    m.put('s', (30, 43), (34, 43), (28, 11), (36, 12))
    m.put('g', (14, 22), (22, 22), (27, 27), (38, 26), (44, 22), (20, 30), (34, 34), (8, 33), (16, 12), (44, 36), (55, 30), (48, 16), (58, 21), (6, 24), (29, 16))
    m.put('M', (56, 31), (12, 6), (50, 38))
    m.put('E', (32, 45))
    return m



# ============================================================================ THE TIDELANDS: the Goblin Pirates

COAST = {'A': 'tree_palm0', 'a': 'tree_palm1', 'z': 'bush_sea', 'Z': 'drygrass', 'v': 'shell', '^': 'rock_beach', '&': 'driftwood', '6': 'ruin_wall',
         '7': 'ruin_keep', '5': 'fish_rack', '9': 'cannon', '0': 'anchor', '8': 'd_netrack', 'Y': 'try_pot', 'Q': 'beacon_false', '@': 'rowboat',
         '1': 'ship_moored', '3': 'lm_shipwreck', 'q': 'seagrass', 'U': 'banner_coast', 'I': 'anchor', '+': 'barrel_stack', '2': 'crates2'}


@village
def coast_reach():
    """Smugglers' Reach: the pirates' harbour town on a cove. A palisade on the landward sides with the gate in the north; one street
    from the gate down to the harbour, where two jetties run out into the cove and a ship lies at the longer one. The warehouses stand
    along the east side of the street with the cages of what they caught off the reef, the captain's hall on its terrace to the west,
    the crews' huts below it, and cannon on the beach facing the sea."""
    m = Map('coast_reach', 64, 46, "Smugglers' Reach", chief='f2 Captain Saltgrin', legend=dict(COAST))
    m.fill('.', 0, 0, 63, 45)
    m.shore('s', 3.2)
    m.fill('o', 14, 6, 30, 13)                                          # the captain's terrace
    m.path(':', [(36, 0), (36, 31)], 1.4)                               # the street, down to the harbour
    m.ell('s', 30, 33, 10, 3.5); m.path(':', [(22, 15), (36, 16)], 0.9); m.path(':', [(36, 22), (8, 23)], 0.9); m.path(':', [(36, 20), (56, 21)], 0.9)
    m.fill('=', 10, 33, 11, 42); m.fill('=', 20, 37, 21, 44); m.fill('=', 12, 41, 19, 41)       # the jetties, out over the cove
    # ---- the palisade, north and east, with the gate in the north
    for x in range(5, 30, 3): m.put('W', (x, 2))
    for x in range(44, 59, 3): m.put('W', (x, 2))
    m.put('T', (2, 3), (61, 3), (32, 3), (40, 3)); m.put('G', (36, 2))
    for y in range(7, 34, 3): m.put('V', (61, y))
    for y in range(7, 28, 3): m.put('V', (1, y))
    # ---- the captain's hall
    m.put('L', (22, 11)); m.put('C', (27, 12)); m.put('B', (22, 14)); m.put('n', (15, 7), (29, 7)); m.put('u', (16, 12), (28, 12)); m.put('9', (17, 14))
    # ---- warehouses and what is in them, east of the street
    m.put('S', (42, 10), (48, 10), (54, 10)); m.put('k', (45, 12), (51, 12)); m.put('+', (57, 13)); m.put('2', (40, 13)); m.put('b', (40, 7), (57, 7))
    m.put('x', (42, 25), (46, 25), (50, 25)); m.put('X', (55, 26)); m.put('P', (53, 32)); m.put('Y', (44, 18)); m.put('K', (49, 18))
    # ---- the crews' huts and tents, west, the soul bench among them
    m.put('H', (7, 19), (15, 19)); m.put('N', (26, 19), (5, 27)); m.put('R', (13, 28)); m.put('p', (22, 26)); m.put('D', (29, 25))
    m.put('J', (40, 30)); m.put('j', (37, 29), (43, 29), (38, 33), (42, 33))
    # ---- the harbour: the ship at the long jetty, boats, nets and fish drying, cannon facing the sea, the anchor
    m.put('1', (16, 43)); m.put('@', (8, 37), (24, 40)); m.put('5', (26, 31), (16, 31)); m.put('8', (31, 36), (6, 31)); m.put('9', (4, 30), (33, 39))
    m.put('0', (29, 34)); m.put('+', (13, 34)); m.put('k', (23, 35)); m.put('b', (24, 36))
    # ---- palms and beach stones
    for (x, y, c) in ((9, 9, 'A'), (4, 14, 'a'), (31, 17, 'A'), (58, 18, 'a'), (60, 38, 'A'), (47, 40, 'a'), (36, 43, 'A'), (2, 40, 'a')):
        m.put(c, (x, y))
    for (x, y) in ((28, 38), (3, 32), (40, 41), (52, 43)): m.put('^', (x, y))
    for (x, y) in ((34, 36), (45, 37), (30, 41)): m.put('&', (x, y))
    for (x, y) in ((19, 34), (39, 38), (33, 42), (7, 33)): m.put('v', (x, y))
    for (x, y) in ((11, 15), (33, 8), (57, 23), (20, 22), (48, 35)): m.put('z', (x, y))
    # ---- who lives here
    m.put('s', (34, 4), (38, 4), (19, 14), (25, 14), (11, 35))
    m.put('g', (10, 22), (18, 23), (28, 22), (40, 19), (47, 22), (54, 21), (44, 28), (32, 30), (21, 33), (27, 36), (10, 30), (50, 15), (36, 12), (5, 23))
    m.put('M', (52, 35), (17, 29), (58, 29))
    m.put('E', (36, 0))
    return m


@village
def coast_fort():
    """The Drowned Fort: an old sea fort on the shore at the mouth of Gull Sound, half fallen, the sea let into its moat (0.99.2: it
    stood inland on the north sands before, with a moat and a pond of its own and no sea near it). The sea comes in by a breach in the
    east and fills the moat round the walls, and the south-east corner has fallen into it. The pirates have made it theirs: the broken
    curtain walls still stand round the yard, the old keep in the north-west corner, a bridge over the moat to the south gate. Inside,
    the captain's hall where the barracks were, tents in the yard, the guns on what is left of the walls, the cages by the flooded corner."""
    m = Map('coast_fort', 60, 44, 'The Drowned Fort', chief='f2 Commodore Bilgewater', legend=dict(COAST))
    m.fill('.', 0, 0, 59, 43)
    m.coastline(2.4)                                                    # the sea's edge, worn into small bays and spits
    m.shore('s', 3.5)                                                   # the beach along the sea
    m.ell('s', 26, 20, 25, 19, 0.05, 2)                                 # sand blown up round the fort
    m.fill('s', 8, 6, 43, 33); m.fill('o', 10, 8, 41, 31)              # the yard: old paving, sand blown over its edges
    m.ring('~', 7, 5, 44, 34, 3.0, 4.0)                                 # the moat, all round the fort
    m.path('~', [(45, 12.5), (48.5, 14.5), (52.5, 13.2), (57, 15)], 2.1, 0.35)      # the breach in the east where the sea comes into the moat
    m.ell('~', 40, 30, 5.5, 4.5, 0.1, 3)                                # where the south-east corner fell into the sea
    m.bridge([(26.5, 38.5), (26.5, 33)], 1.6)                           # the bridge to the gate
    m.path(':', [(26.5, 43), (26.5, 38)], 1.3)
    # ---- the broken walls along the moat's inner edge
    for x in (11, 17, 23, 31, 37): m.put('6', (x, 7))
    for x in (11, 17, 35): m.put('6', (x, 33))
    for y in range(11, 32, 4): m.put('V', (8, y)); m.put('V', (43, y)) if y < 24 else None
    m.put('T', (23, 33), (30, 33)); m.put('G', (26, 33)); m.put('7', (13, 12))
    # ---- the hall where the barracks were
    m.put('L', (27, 12)); m.put('C', (32, 13)); m.put('B', (27, 15)); m.put('U', (21, 9), (33, 9)); m.put('u', (22, 14), (32, 14))
    # ---- the guns on the walls, the anchor, the yard's fire
    m.put('9', (17, 9), (39, 9), (11, 29), (40, 19)); m.put('O', (26, 21)); m.put('e', (22, 21), (30, 21)); m.put('I', (26, 18))
    # ---- the crews' tents and huts round the yard
    m.put('N', (13, 19), (17, 24), (13, 27)); m.put('H', (37, 15)); m.put('R', (19, 29)); m.put('p', (32, 25)); m.put('S', (38, 11))
    m.put('J', (17, 16)); m.put('j', (14, 15), (20, 15), (15, 18), (19, 18))
    # ---- the flooded corner: cages over the water's edge, a boat, the try-pot boiling
    m.put('x', (34, 27), (32, 29), (37, 24)); m.put('@', (41, 31)); m.put('Y', (29, 28)); m.put('8', (36, 21)); m.put('5', (11, 23))
    m.put('k', (23, 26)); m.put('+', (27, 28)); m.put('b', (33, 19), (35, 20))
    # ---- outside: the beach round the moat, palms, boats drawn up on the shore
    for (x, y, c) in ((2, 2, 'A'), (2, 19, 'a'), (2, 38, 'A'), (16, 1, 'a'), (36, 1, 'A'), (50, 8, 'a'), (50, 20, 'A'), (12, 40, 'a')):
        m.put(c, (x, y))
    m.put('@', (36, 40), (40, 36)); m.put('8', (17, 40)); m.put('^', (4, 9), (7, 41), (39, 42)); m.put('&', (51, 4), (10, 1)); m.put('v', (32, 42), (25, 1), (50, 17))
    m.put('i', (24, 39), (29, 39))
    # ---- who lives here
    m.put('s', (24, 40), (29, 40), (25, 31), (28, 31))
    m.put('g', (14, 10), (20, 12), (34, 11), (39, 14), (15, 22), (23, 24), (30, 23), (36, 17), (10, 26), (16, 31), (35, 24), (10, 16))
    m.put('M', (35, 28), (14, 30), (39, 7))
    m.put('E', (26, 43))
    return m


@village
def coast_beacon():
    """Beacon Head: the wreckers' village on the headland. At the head's end the false beacon burns over the rocks, to bring ships in
    onto them; one lies there now, broken in the shallows below. The wreckers' huts stand back from the cliff along a lane, their
    salvage heaped on the beach, the chief's hall at the top of the lane, and their boats drawn up where the beach is safe."""
    m = Map('coast_beacon', 60, 44, 'Beacon Head', chief='f2 Wrecker Mag', legend=dict(COAST))
    m.fill('.', 0, 0, 59, 43)
    m.shore('s', 3.0)
    m.ell('o', 46, 10, 4, 3)                                            # the beacon's platform at the head's end
    m.fill('o', 8, 6, 22, 13)
    m.path(':', [(30, 43), (30, 22), (40, 14), (44, 11)], 1.3)          # the lane up from the gate to the beacon
    m.path(':', [(30, 22), (15, 15)], 1.0); m.path(':', [(30, 30), (44, 34)], 0.9); m.path(':', [(30, 26), (10, 28)], 0.9)
    for (x, y) in ((53, 3), (51, 5), (54, 7), (52, 11), (54, 13), (51, 15), (50, 19), (48, 22), (46, 25), (53, 18)): m.put('^', (x, y))     # the rocks the ships are brought onto
    # ---- the false beacon, its fuel, the watchers
    m.put('Q', (46, 9)); m.put('l', (43, 12), (49, 12)); m.put('U', (42, 7)); m.put('u', (44, 14))
    # ---- the wreck in the shallows below, and what was taken off it
    m.put('3', (52, 33)); m.put('k', (40, 30), (37, 38)); m.put('+', (38, 33)); m.put('2', (38, 36)); m.put('b', (35, 33), (36, 34))
    for (x, y) in ((38, 40), (33, 42), (43, 27)): m.put('&', (x, y))
    m.put('@', (42, 40), (44, 42)); m.put('8', (36, 36)); m.put('5', (34, 39))
    # ---- the chief's hall at the top of the lane
    m.put('L', (15, 11)); m.put('C', (20, 13)); m.put('B', (15, 14)); m.put('n', (9, 7), (21, 7)); m.put('u', (10, 12), (20, 12))
    # ---- the wreckers' homes along the lanes
    m.put('H', (25, 17), (6, 22)); m.put('R', (36, 21), (17, 26), (8, 32)); m.put('N', (24, 33), (36, 27)); m.put('p', (13, 21)); m.put('S', (5, 15))
    m.put('O', (30, 24)); m.put('e', (26, 24), (34, 24)); m.put('I', (30, 21))
    m.put('J', (20, 38)); m.put('j', (17, 37), (23, 37), (18, 40), (22, 40)); m.put('x', (12, 36), (8, 40)); m.put('X', (25, 42))
    m.put('9', (40, 18), (38, 26))
    # ---- palms, grass, stones
    for (x, y, c) in ((2, 2, 'A'), (28, 2, 'a'), (38, 3, 'A'), (2, 40, 'a'), (33, 8, 'a'), (14, 43, 'A'), (2, 30, 'A')):
        m.put(c, (x, y))
    for (x, y) in ((22, 4), (4, 9), (30, 13), (12, 30), (26, 29), (6, 37)): m.put('Z', (x, y))
    for (x, y) in ((40, 22), (34, 16)): m.put('z', (x, y))
    # ---- who lives here
    m.put('s', (28, 41), (32, 41), (44, 7), (48, 12), (12, 14), (18, 14))
    m.put('g', (24, 20), (33, 19), (38, 15), (20, 24), (10, 26), (28, 28), (36, 31), (37, 35), (14, 34), (24, 36), (7, 18))
    m.put('M', (39, 31), (12, 39), (30, 9))
    m.put('E', (30, 43))
    return m



# ============================================================================ THE MIRE: the bog witches

SWAMP = {'A': 'tree_willow0', 'a': 'tree_willow1', '7': 'tree_dead0', '4': 'tree_snag0', 'z': 'bush_swamp', 'Z': 'reeds_rush', 'q': 'reeds', '0': 'lily',
         '3': 'lm_sunk_chapel', 'Y': 'lm_stilt_hut', '5': 'bottle_tree', '6': 'eel_trap', '8': 'cauldron', 'I': 'totem_swamp', '9': 'pump_rig',
         '^': 'rock_mud', 'v': 'mushrooms', '&': 'skull', '2': 'urn', 'U': 'banner_swamp', '1': 'bones', '@': 'rowboat'}


@village
def swamp_coven():
    """The Sunk Chapel: the coven's village round the old chapel, which has sunk to its sills in the bog behind it. In the middle the
    witches' circle: hex totems round a great cauldron and two smaller ones. Their huts stand on stilts at the water's edge, bottle
    trees glint everywhere, boardwalks cross the pools they have let spread, and the coven-mother's hall stands on its platform of
    planks to the east, by the north pool."""
    m = Map('swamp_coven', 60, 44, 'The Sunk Chapel', chief='f2 Mother Murkwell', legend=dict(SWAMP))
    m.fill('.', 0, 0, 59, 43)
    m.ell('~', 9, 19, 5, 3.2, 0.1, 2); m.ell('~', 45, 33, 6, 3.6, 0.1, 5)       # pools the witches let spread
    m.shore(',', 1.6)
    m.ell(',', 30, 23, 7.5, 4.5); m.ell('k', 30, 23, 4.6, 2.6)            # the circle: trodden mud, planks round the cauldrons
    m.fill('k', 46, 13, 58, 20)                                           # the hall's platform
    m.fill('r', 20, 8, 29, 12)                                            # the chapel's old floor, where it still shows
    m.path(':', [(30, 43), (30, 28)], 1.3); m.path(':', [(30, 18), (26, 13)], 1.0); m.path(':', [(36, 23), (46, 18)], 1.0)
    m.path(':', [(24, 23), (14, 20)], 0.8); m.bridge([(2, 20), (8, 18.6), (15, 19.6)], 0.75)   # the boardwalk over the west pool
    m.path(':', [(34, 26), (40, 30), (40, 33)], 0.8); m.bridge([(39, 33.4), (45, 32.4), (52, 33.6)], 0.75)  # and over the south-east one
    # ---- the chapel, sinking
    m.put('3', (24, 10)); m.put('7', (18, 11), (32, 9)); m.put('&', (21, 13), (28, 13)); m.put('1', (25, 14))
    # ---- the circle
    m.put('8', (30, 23), (27, 22), (33, 22))
    for k in range(8):
        a = k / 8 * math.tau
        m.put('I', (round(30 + math.cos(a) * 7), round(23 + math.sin(a) * 4)))
    # ---- the hall on its platform
    m.put('L', (52, 17)); m.put('C', (57, 18)); m.put('B', (52, 20)); m.put('U', (47, 14), (57, 14)); m.put('u', (48, 19))
    # ---- the witches' homes: stilt huts at the water's edge, huts, round houses
    m.put('Y', (6, 26), (36, 38), (15, 15), (42, 9)); m.put('H', (8, 33)); m.put('R', (21, 36), (52, 27)); m.put('p', (16, 26))
    m.put('J', (40, 23)); m.put('j', (37, 22), (43, 22), (38, 26), (42, 26)); m.put('r', (22, 29)); m.put('D', (47, 24))
    m.put('x', (12, 39), (17, 40)); m.put('X', (55, 37)); m.put('2', (34, 19), (26, 19)); m.put('6', (14, 23), (39, 36), (49, 30))
    # ---- bottle trees, willows, the dead wood round the edge
    m.put('5', (12, 13), (37, 15), (20, 31), (45, 27), (35, 41), (5, 39))
    for (x, y, c) in ((1, 1, 'A'), (9, 3, 'a'), (36, 3, '7'), (55, 2, 'A'), (58, 9, 'a'), (2, 12, '4'), (58, 25, '7'), (1, 29, 'a'), (58, 41, 'A'), (24, 42, '4'), (49, 42, 'a'), (11, 7, '7')):
        m.put(c, (x, y))
    for (x, y) in ((14, 8), (33, 7), (39, 12), (3, 22), (16, 17), (21, 39), (11, 30), (52, 31)): m.put('q', (x, y))
    for (x, y) in ((20, 4), (26, 2), (44, 5), (9, 18), (46, 35)): m.put('0', (x, y))
    for (x, y) in ((4, 8), (26, 33), (57, 33), (34, 13)): m.put('z', (x, y))
    m.put('i', (27, 41), (33, 41))
    # ---- who lives here
    m.put('s', (28, 39), (32, 39), (49, 21), (55, 21))
    m.put('g', (12, 22), (19, 18), (24, 26), (36, 26), (40, 18), (48, 25), (43, 29), (34, 34), (25, 37), (20, 33), (8, 29), (38, 11), (17, 12))
    m.put('M', (10, 25), (50, 38), (30, 16))
    m.put('E', (30, 43))
    return m


@village
def swamp_pumps():
    """The Sinks: where the witches are draining the great bog to get at what lives on its bed. Three pump rigs stand along the lake's
    west shore, the ground behind them dried to cracked mud; the water they pump goes down a ditch to the west pools. The witches'
    camp is behind the pumps: the hall on a rise of planks, the boiling vats, the drying racks of what the mud gave up."""
    m = Map('swamp_pumps', 64, 46, 'The Sinks', chief='f2 Sister Sludge', legend=dict(SWAMP))
    m.fill('.', 0, 0, 63, 45)
    m.shore(',', 3.0)
    m.ell(',', 27, 22, 11, 9, 0.08, 4)                                    # the dried bed behind the pumps
    m.path('~', [(30, 21), (22, 20), (14, 20)], 0.9)                       # the ditch the pumped water runs down
    m.bridge([(21.5, 16.5), (21, 20), (21.5, 23.5)], 0.75)
    m.fill('k', 6, 5, 20, 12)                                             # the hall's rise of planks
    m.path(':', [(30, 45), (30, 32), (24, 26), (13, 14)], 1.3); m.path(':', [(24, 26), (33, 16), (36, 13)], 1.0); m.path(':', [(30, 34), (36, 40), (44, 43)], 0.9)
    m.bridge([(22, 29.5), (21.4, 33.5), (22.2, 38.5)], 0.85)              # boards over the south-west pool's arm
    # ---- the pumps along the lake's shore
    m.put('9', (32, 20), (33, 27), (32, 14)); m.put('l', (28, 12), (30, 30)); m.put('K', (29, 25))
    # ---- the hall on its rise
    m.put('L', (13, 10)); m.put('C', (18, 11)); m.put('B', (13, 13)); m.put('U', (7, 6), (19, 6)); m.put('u', (8, 12))
    # ---- the vats and the racks: what the mud gave up
    m.put('8', (24, 13), (26, 16), (29, 9)); m.put('r', (20, 26), (16, 28)); m.put('D', (40, 41)); m.put('6', (44, 39), (47, 41))
    m.put('x', (10, 24), (14, 25)); m.put('X', (6, 37)); m.put('P', (6, 27))
    m.put('J', (36, 44)); m.put('j', (33, 43), (39, 43), (33, 45), (39, 45))
    # ---- homes
    m.put('Y', (2, 16), (8, 21)); m.put('H', (11, 40), (18, 42)); m.put('R', (37, 32), (24, 43)); m.put('p', (9, 35))
    m.put('I', (28, 44), (32, 44), (3, 9), (22, 3))
    # ---- willows, dead trees, reeds
    for (x, y, c) in ((1, 1, 'A'), (12, 1, 'a'), (25, 0, '7'), (1, 25, 'a'), (1, 44, 'A'), (62, 43, 'a'), (44, 44, '4'), (53, 40, '7'), (26, 7, '4')):
        m.put(c, (x, y))
    for (x, y) in ((33, 8), (36, 11), (44, 13), (34, 24), (35, 30), (38, 36), (13, 33), (24, 35), (8, 17)): m.put('q', (x, y))
    for (x, y) in ((40, 20), (50, 27), (56, 33), (44, 6)): m.put('0', (x, y))
    for (x, y) in ((34, 33), (26, 31), (2, 34), (19, 44)): m.put('^', (x, y))
    m.put('5', (17, 19), (25, 4), (5, 43))
    # ---- who lives here
    m.put('s', (28, 43), (32, 43), (10, 13), (16, 13))
    m.put('g', (22, 23), (27, 19), (30, 26), (26, 30), (17, 24), (14, 27), (12, 37), (33, 38), (40, 34), (23, 8), (36, 16), (3, 37))
    m.put('M', (25, 21), (14, 22), (42, 42))
    m.put('E', (30, 45))
    return m


@village
def swamp_stilts():
    """The Crocodile's Shallows: the witches' hunters live out over the water here, in stilt huts on the lake's west edge joined by
    boardwalks, where they set their traps for the great crocodiles. On the shore behind them: their hall, the racks where the hides are
    stretched, the cages, and the long walk of boards out to the hunters' huts."""
    m = Map('swamp_stilts', 60, 44, "The Crocodile's Shallows", chief='f2 Huntress Grimgill', legend=dict(SWAMP))
    m.fill('.', 0, 0, 59, 43)
    m.shore(',', 2.2)
    m.fill('k', 8, 5, 22, 12)
    m.path(':', [(30, 0), (30, 20), (36, 23), (43, 23)], 1.3); m.path(':', [(30, 12), (21, 10)], 1.0); m.path(':', [(30, 20), (14, 25), (8, 27)], 0.9)
    m.path(':', [(32, 21), (38, 32), (44, 34)], 0.9)
    m.bridge([(42, 23.5), (47, 23), (51.5, 23.6)], 0.8); m.bridge([(51.6, 16.5), (51.2, 23.5), (51.8, 30.6)], 0.8)      # boardwalks out over the shallows
    m.bridge([(51.5, 30.8), (47, 30.4), (45.6, 33)], 0.8); m.bridge([(45.6, 33), (46.2, 36.5), (45.8, 40)], 0.8)
    m.bridge([(51.5, 26.4), (56, 26.6), (60, 26.4)], 0.8)                  # on to the edge of the village, where the old boards to Grinjaw's isle begin
    m.bridge([(6.5, 30.8), (10, 30.2), (14.5, 30.8)], 0.75)
    # ---- the stilt huts out on the water, and the hunters' boats
    m.put('Y', (55, 18), (56, 29), (48, 29), (46, 40), (4, 32)); m.put('@', (49, 21), (54, 33)); m.put('6', (50, 28), (53, 22), (47, 37))      # (the old boards out to Grinjaw's isle run along row 26: kept clear)
    # ---- the hall
    m.put('L', (15, 10)); m.put('C', (20, 11)); m.put('B', (15, 13)); m.put('U', (9, 6), (21, 6)); m.put('u', (10, 12)); m.put('&', (12, 14), (18, 14))
    # ---- the shore: hide racks, cages, the cauldron fire, the soul bench
    m.put('D', (36, 28), (40, 17)); m.put('r', (42, 31)); m.put('x', (26, 31), (29, 33), (33, 35)); m.put('X', (21, 37))
    m.put('8', (30, 22)); m.put('e', (26, 22), (34, 22)); m.put('I', (30, 18))
    m.put('J', (24, 17)); m.put('j', (21, 16), (27, 16), (22, 19), (26, 19))
    m.put('H', (38, 9), (6, 21)); m.put('R', (44, 13), (14, 36)); m.put('p', (36, 13)); m.put('S', (26, 7))
    # ---- willows, reeds, lilies on the water
    for (x, y, c) in ((1, 1, 'A'), (8, 1, 'a'), (40, 2, '7'), (52, 3, 'A'), (58, 8, 'a'), (1, 14, '4'), (28, 42, 'a'), (40, 41, 'A'), (58, 41, '7'), (32, 3, 'a')):
        m.put(c, (x, y))
    for (x, y) in ((44, 17), (43, 26), (45, 31), (16, 28), (9, 35), (14, 40), (50, 38), (47, 13)): m.put('q', (x, y))
    for (x, y) in ((50, 19), (57, 30), (53, 37), (4, 37), (11, 40), (20, 27)): m.put('0', (x, y))
    m.put('5', (8, 16), (37, 37), (18, 24)); m.put('z', (24, 3), (3, 8), (33, 40))
    # ---- who lives here
    m.put('s', (28, 2), (32, 2), (12, 13), (18, 13), (51, 20))
    m.put('g', (22, 22), (28, 25), (36, 21), (42, 22), (34, 30), (40, 35), (24, 34), (18, 31), (10, 25), (34, 10), (42, 10), (48, 31), (52, 28))
    m.put('M', (31, 37), (28, 28), (7, 26))
    m.put('E', (30, 0))
    return m



# ============================================================================ THE SPORELANDS: the Spore Goblins

FUNGAL = {'A': 'tree_shroomtree0', 'a': 'tree_shroomtree1', '3': 'lm_giant_cap', 'z': 'bush_dark', 'Z': 'glowshrooms', 'v': 'mushrooms', 'q': 'flower_glow',
          '5': 'spore_bed', '8': 'spore_vat', 'Y': 'shroom_lamp', '6': 'cap_basket', '9': 'chain_post', '^': 'rock_glim', '4': 'lm_spore_shrine',
          'U': 'banner_fungal'}


@village
def fungal_farm():
    """The Rotters' Farm: the spore goblins' great farm, its beds laid out in long rows on either side of the lane with the vats where
    the spores are steeped at the head of each row. The spore-lord's hall, a mushroom grown hollow, stands at the top of the lane; the
    goblins live in cap houses along the cross lane, and the creatures they grow the caps on wait in cages by the pen. Lamps on stalks
    light the lanes, and giant caps grow along the edge for a hedge."""
    m = Map('fungal_farm', 64, 46, "The Rotters' Farm", chief='f2 Spore-Lord Mouldmaw', legend=dict(FUNGAL))
    m.fill('.', 0, 0, 63, 45)
    m.fill(',', 4, 16, 26, 28); m.fill(',', 38, 16, 60, 28)           # the beds, west and east of the lane
    m.fill('o', 25, 4, 39, 11)
    m.path(':', [(32, 45), (32, 12)], 1.4); m.path(':', [(4, 32), (60, 32)], 1.0); m.ell(':', 32, 32, 5.5, 3)
    m.path(':', [(15, 32), (15, 39)], 0.7); m.path(':', [(49, 32), (49, 39)], 0.7)
    # ---- the hall at the head of the lane
    m.put('L', (32, 9)); m.put('C', (37, 10)); m.put('B', (32, 12)); m.put('U', (26, 5), (38, 5)); m.put('Y', (27, 11), (37, 11))
    # ---- the beds in rows, a vat at the head of each, baskets of what was picked
    for y in (18, 21, 24, 27):
        for x in (6, 10, 14, 18, 22): m.put('5', (x, y))
        for x in (42, 46, 50, 54, 58): m.put('5', (x, y))
    for (x, y) in ((4, 14), (12, 14), (20, 14), (44, 14), (52, 14), (60, 14)): m.put('8', (x, y))
    m.put('6', (27, 18), (27, 24), (37, 20), (37, 26), (24, 14), (40, 14))
    # ---- the fire in the middle, the lamps along the lanes
    m.put('o', (32, 32)); m.put('e', (28, 32), (36, 32))
    for x in (8, 22, 42, 56): m.put('Y', (x, 30))
    for y in (16, 22, 38, 43): m.put('Y', (30, y)); m.put('Y', (34, y))
    # ---- homes along the cross lane, the soul bench, the pen and the cages
    m.put('R', (8, 37), (22, 37), (42, 37), (56, 37)); m.put('H', (15, 44)); m.put('N', (49, 43))
    m.put('J', (26, 41)); m.put('j', (23, 40), (29, 40), (24, 43), (28, 43))
    m.put('P', (5, 44)); m.put('x', (36, 40), (39, 43), (61, 41)); m.put('X', (56, 44)); m.put('r', (2, 33))
    # ---- the hedge of giant caps round it, glowing tufts
    for (x, y, c) in ((1, 1, 'A'), (7, 2, 'a'), (14, 1, 'A'), (20, 3, 'a'), (44, 2, 'A'), (50, 1, 'a'), (57, 3, 'A'), (62, 1, 'a'), (1, 9, 'a'), (62, 9, 'A'),
                      (1, 24, 'A'), (62, 22, 'a'), (62, 33, 'A'), (1, 44, 'a'), (62, 44, 'A'), (10, 44, 'A')):
        m.put(c, (x, y))
    m.put('3', (12, 7))
    for (x, y) in ((17, 9), (42, 8), (3, 29), (60, 30), (34, 36), (19, 34), (46, 34), (27, 44), (45, 44)): m.put('Z', (x, y))
    for (x, y) in ((24, 30), (40, 30), (11, 41), (53, 41)): m.put('v', (x, y))
    # ---- who lives here
    m.put('s', (30, 44), (34, 44), (29, 12), (35, 12))
    m.put('g', (8, 20), (16, 23), (24, 26), (40, 19), (48, 22), (56, 26), (12, 33), (24, 34), (40, 34), (52, 34), (32, 25), (20, 40), (44, 41), (32, 16), (8, 12))
    m.put('M', (6, 41), (58, 40), (50, 12))
    m.put('E', (32, 45))
    return m


@village
def fungal_hollow():
    """Hulk Hollow: the goblins' fort in a round hollow in the rock, its one way in a gap in the south side. A palisade of grown stalks
    rings the floor of the hollow; inside, the great chain posts where the Pale Hulk was kept before it broke loose, the cages of what
    they keep now, the spore-lord's hall at the back, and cap houses round the yard."""
    m = Map('fungal_hollow', 60, 44, 'Hulk Hollow', chief='f2 Warden Sporeknuckle', legend=dict(FUNGAL))
    m.fill('.', 0, 0, 59, 43)
    m.ell('#', 30, 21, 29, 21, 0.05, 3); m.ell('.', 30, 22, 25, 18, 0.06, 4)      # the hollow's rock rim
    m.fill('.', 27, 38, 33, 43)                                         # the gap in its south side
    m.ell(',', 30, 22, 21, 14, 0.05, 9); m.ell('.', 30, 22, 17, 11, 0.06, 2)
    m.fill('o', 23, 6, 37, 12)
    m.path(':', [(30, 43), (30, 13)], 1.3); m.ell(':', 30, 25, 7, 4)
    m.path(':', [(30, 25), (16, 22)], 0.9); m.path(':', [(30, 25), (44, 22)], 0.9)
    # ---- the stalk palisade round the floor, the gate in the south
    for x in range(18, 25, 3): m.put('W', (x, 35))
    for x in range(36, 43, 3): m.put('W', (x, 35))
    m.put('T', (27, 36), (33, 36), (15, 35), (44, 35)); m.put('G', (30, 35))
    for y in range(16, 32, 3): m.put('V', (10, y)); m.put('V', (50, y))
    # ---- the hall at the back
    m.put('L', (30, 10)); m.put('C', (35, 11)); m.put('B', (30, 13)); m.put('U', (24, 7), (36, 7)); m.put('Y', (25, 12), (35, 12))
    # ---- the yard: the chain posts round the broken pen where the Hulk was kept, the fire, the cages
    for (x, y) in ((24, 22), (36, 22), (24, 28), (36, 28)): m.put('9', (x, y))
    m.put('o', (30, 25)); m.put('8', (19, 26), (41, 26)); m.put('x', (15, 30), (19, 31), (41, 31), (45, 30)); m.put('X', (44, 16))
    m.put('J', (16, 18)); m.put('j', (13, 17), (19, 17), (14, 20), (18, 20)); m.put('r', (45, 20))
    m.put('R', (13, 25), (47, 25), (22, 16)); m.put('S', (38, 17)); m.put('6', (34, 32), (26, 32))
    # ---- the hollow's rim: giant caps on top, glowing stones
    for (x, y, c) in ((3, 3, 'A'), (12, 0, 'a'), (48, 0, 'A'), (56, 4, 'a'), (2, 38, 'a'), (57, 39, 'A'), (20, 42, 'A'), (40, 42, 'a')):
        m.put(c, (x, y))
    for (x, y) in ((12, 11), (48, 11), (11, 32), (49, 32), (21, 37), (39, 37)): m.put('Y', (x, y))
    for (x, y) in ((17, 13), (43, 13), (26, 30), (34, 18), (14, 34), (46, 34)): m.put('Z', (x, y))
    m.put('i', (28, 41), (32, 41))
    # ---- who lives here
    m.put('s', (28, 38), (32, 38), (27, 13), (33, 13))
    m.put('g', (16, 23), (22, 20), (38, 20), (44, 23), (20, 28), (40, 28), (26, 31), (34, 31), (12, 28), (48, 28), (30, 18), (22, 25))
    m.put('M', (28, 22), (32, 28), (14, 14))
    m.put('E', (30, 43))
    return m


@village
def fungal_glow():
    """The Spore Kilns: where the spores are dried and smoked over slow fires. Two long rows of kilns (vats with their fires under them)
    run down a yard of trodden earth, the drying racks between; the kilnmaster's hall stands at the yard's head, the old spore shrine the
    goblins have made theirs beside it. A glowing wood of caps and mushrooms grows all round, and lamps on stalks light the lane in."""
    m = Map('fungal_glow', 60, 44, 'The Spore Kilns', chief='f2 Kilnmaster Puffscab', legend=dict(FUNGAL))
    m.fill('.', 0, 0, 59, 43)
    m.fill(',', 16, 14, 44, 34); m.fill('o', 22, 4, 38, 11)
    m.path(':', [(30, 43), (30, 12)], 1.3); m.path(':', [(16, 24), (6, 24)], 0.9); m.path(':', [(44, 24), (54, 24)], 0.9)
    # ---- the shrine and the hall at the yard's foot
    m.put('L', (30, 9)); m.put('C', (35, 10)); m.put('B', (30, 12)); m.put('4', (11, 8)); m.put('U', (23, 5), (37, 5)); m.put('Y', (24, 11), (36, 11))
    # ---- the kilns in two rows, the racks between them
    for y in (17, 21, 25, 29): m.put('8', (19, y), (23, y), (37, y), (41, y))
    for y in (19, 27): m.put('r', (27, y)); m.put('r', (33, y))
    m.put('6', (26, 23), (34, 23), (17, 32), (43, 32)); m.put('l', (20, 33), (40, 33)); m.put('K', (17, 15))
    # ---- homes round the yard, the soul bench, the cages
    m.put('R', (8, 17), (8, 30), (52, 17), (52, 30)); m.put('H', (49, 10)); m.put('N', (11, 38)); m.put('p', (48, 37))
    m.put('J', (43, 39)); m.put('j', (40, 38), (46, 38), (41, 41), (45, 41)); m.put('x', (5, 22), (55, 26), (16, 41))
    # ---- the glowing wood round it: caps, glowshrooms, lamps along the lane in
    for y in (36, 40): m.put('Y', (28, y)); m.put('Y', (32, y))
    for (x, y, c) in ((1, 1, 'A'), (6, 3, 'a'), (20, 2, 'A'), (40, 2, 'a'), (46, 4, 'A'), (56, 2, 'a'), (2, 12, 'a'), (58, 13, 'A'), (1, 24, 'A'), (58, 22, 'a'),
                      (2, 34, 'a'), (58, 35, 'A'), (2, 42, 'A'), (57, 42, 'a'), (21, 43, 'a'), (37, 43, 'A'), (13, 26, 'a'), (47, 22, 'A')):
        m.put(c, (x, y))
    m.put('3', (18, 11)); m.put('3', (44, 13))
    for (x, y) in ((24, 5), (36, 6), (10, 21), (50, 13), (12, 33), (48, 32), (4, 7), (55, 8), (25, 41), (35, 41), (19, 37)): m.put('Z', (x, y))
    for (x, y) in ((15, 4), (44, 6), (5, 28), (54, 30)): m.put('q', (x, y))
    for (x, y) in ((8, 26), (52, 21)): m.put('v', (x, y))
    # ---- who lives here
    m.put('s', (28, 42), (32, 42), (27, 12), (33, 12))
    m.put('g', (21, 19), (39, 19), (25, 26), (35, 26), (21, 31), (39, 31), (12, 22), (48, 25), (10, 34), (50, 34), (30, 36), (44, 16))
    m.put('M', (30, 22), (6, 18), (54, 38))
    m.put('E', (30, 43))
    return m



# ============================================================================ THE WINDSTEPPE: the Hobgoblin Khan's raiders

STEPPE = {'A': 'tree_acacia0', 'z': 'bush_dry', 'Z': 'grass', 'v': 'flower_y', '5': 'tail_standard', '6': 'saddle_rail', '8': 'war_drum', '9': 'yurt_great',
          '0': 'prayer_flags', '3': 'lm_dolmen_steppe', '7': 'menhir0', '4': 'menhir1', '^': 'rock_stone', 'Y': 'standing_stone', 'Q': 'corral',
          'U': 'banner_steppe', 'I': 'tail_standard'}


@village
def steppe_stones():
    """The Howling Stones camp: the raiders' summer camp below the stones, laid out the way the horse clans camp, in a ring. The felt
    tents stand round a great open circle with the war drums and the fire in the middle; the chief's great tent faces the gate across
    it; the horse lines and the corrals are outside the ring, and the clan's standards stand at every gap."""
    m = Map('steppe_stones', 64, 46, 'The Howling Stones', chief='f2 Herd-Chief Hakkar', legend=dict(STEPPE))
    m.fill('.', 0, 0, 63, 45)
    m.ell(',', 32, 24, 17, 12, 0.04, 2); m.ell('.', 32, 24, 13, 8.6, 0.04, 3); m.ell(':', 32, 24, 7, 4.4)     # the ring of tents' trodden ground, the circle's
    m.path(':', [(32, 45), (32, 28)], 1.3); m.path(':', [(32, 20), (32, 13)], 1.1); m.path(':', [(25, 24), (8, 22)], 0.9); m.path(':', [(39, 24), (56, 22)], 0.9)
    m.fill(',', 4, 32, 16, 42); m.fill(',', 48, 32, 60, 42)            # the horse yards
    # ---- the chief's great tent at the head of the ring
    m.put('L', (32, 10)); m.put('C', (38, 11)); m.put('B', (32, 13)); m.put('U', (25, 9), (39, 9)); m.put('5', (26, 12), (38, 13))
    # ---- the circle: the fire, the drums, the standards at the gaps
    m.put('O', (32, 24)); m.put('8', (28, 22), (36, 22), (28, 27), (36, 27)); m.put('e', (32, 21))
    m.put('5', (30, 29), (34, 29), (24, 21), (40, 21), (24, 27), (40, 27))
    # ---- the tents round the ring
    for k in range(12):
        a = math.pi * (0.62 + k * 0.148)
        x, y = round(32 + math.cos(a) * 16), round(24 + math.sin(a) * 11.5)
        if abs(x - 32) <= 3 or (abs(y - 23) <= 2): continue
        m.put('R', (x, y))
    m.put('9', (11, 15)); m.put('9', (53, 15))
    # ---- outside the ring: the corrals, the saddle rails, the soul bench, the cages
    m.put('Q', (8, 38), (13, 38), (52, 38), (57, 38)); m.put('6', (10, 33), (50, 33), (56, 33)); m.put('h', (15, 41), (48, 41))
    m.put('J', (22, 40)); m.put('j', (19, 39), (25, 39), (20, 42), (24, 42)); m.put('x', (42, 40), (40, 43)); m.put('X', (45, 36))
    m.put('p', (18, 31)); m.put('D', (26, 44)); m.put('r', (6, 25)); m.put('0', (16, 6), (47, 6))
    # ---- the open steppe round it: a few acacias, stones, dry bushes
    for (x, y) in ((2, 2), (60, 3), (1, 30), (62, 28), (3, 44), (61, 44), (22, 3), (44, 2)): m.put('A', (x, y))
    for (x, y) in ((6, 9), (57, 10), (2, 18), (61, 19), (28, 41), (37, 44)): m.put('^', (x, y))
    for (x, y) in ((12, 2), (52, 1), (19, 44), (44, 44), (4, 14), (60, 14)): m.put('z', (x, y))
    for (x, y) in ((27, 5), (37, 4), (9, 27), (55, 27), (29, 36), (36, 38)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (30, 43), (34, 43), (29, 13), (35, 13))
    m.put('g', (26, 18), (38, 18), (22, 24), (42, 24), (26, 30), (38, 30), (12, 21), (52, 21), (10, 36), (54, 36), (20, 36), (44, 34), (32, 17), (18, 12), (46, 12))
    m.put('M', (10, 40), (55, 40), (32, 35))
    m.put('E', (32, 45))
    return m


@village
def steppe_warcamp():
    """The War Camp: the Khan's stockade, the heart of the raiders' power. A palisade all round with towers at the corners and the gate,
    a broad avenue lined with standards from the gate up to the Khan's great tent, and either side of it the war bands' tents in
    straight rows; the drums by the Khan's door, the training ground, the war beasts in their corrals at the back."""
    m = Map('steppe_warcamp', 64, 46, 'The War Camp', chief='f3 Khan Gorgut the Red', legend=dict(STEPPE))
    m.fill('.', 0, 0, 63, 45)
    m.fill(',', 5, 5, 58, 40); m.fill('.', 8, 8, 55, 37)
    m.fill('o', 24, 6, 40, 13)
    m.path(':', [(32, 45), (32, 14)], 1.8); m.path(':', [(8, 26), (56, 26)], 1.0); m.ell(':', 32, 18, 6, 3)
    m.fill(',', 41, 29, 55, 36)                                         # the training ground
    # ---- the palisade, towers at the corners and by the gate
    for x in range(7, 28, 3): m.put('W', (x, 40))
    for x in range(38, 57, 3): m.put('W', (x, 40))
    for x in range(7, 57, 3): m.put('W', (x, 3))
    for y in range(7, 39, 3): m.put('V', (4, y)); m.put('V', (59, y))
    m.put('T', (4, 4), (59, 4), (4, 40), (59, 40), (29, 41), (35, 41)); m.put('G', (32, 40))
    # ---- the Khan's tent and the great yurt beside it
    m.put('L', (32, 11)); m.put('C', (38, 12)); m.put('B', (32, 15)); m.put('9', (18, 11)); m.put('9', (46, 11)); m.put('8', (27, 15), (37, 15))
    # ---- the avenue of standards
    for y in range(20, 39, 4): m.put('5', (29, y)); m.put('5', (35, y))
    # ---- the war bands' tents in rows
    for y in (19, 23, 30, 34):
        for x in (9, 13, 17, 21): m.put('N', (x, y))
    for y in (19, 23):
        for x in (41, 45, 49, 53): m.put('N', (x, y))
    m.put('6', (24, 30), (24, 34)); m.put('U', (6, 8), (57, 8))
    # ---- the training ground, the forge, the war beasts at the back
    m.put('d', (44, 31), (48, 31), (52, 31), (46, 35), (50, 35)); m.put('r', (54, 34)); m.put('K', (42, 34))
    m.put('J', (12, 27)); m.put('j', (9, 26), (15, 26), (10, 28), (14, 28)); m.put('O', (32, 18)); m.put('h', (22, 7), (42, 7))
    # ---- outside the palisade
    for (x, y) in ((1, 1), (62, 1), (1, 44), (62, 44), (20, 44), (44, 44)): m.put('A', (x, y))
    for (x, y) in ((12, 43), (52, 43), (1, 22), (62, 24)): m.put('^', (x, y))
    m.put('i', (29, 44), (35, 44)); m.put('5', (26, 43), (38, 43))
    # ---- who lives here
    m.put('s', (30, 38), (34, 38), (29, 16), (35, 16), (6, 6), (57, 6))
    m.put('g', (11, 21), (19, 21), (11, 32), (19, 32), (43, 21), (51, 21), (27, 22), (37, 22), (27, 32), (37, 32), (45, 33), (49, 33), (16, 14), (48, 14), (24, 26), (40, 26))
    m.put('M', (8, 15), (55, 18), (46, 37))
    m.put('E', (32, 45))
    return m


@village
def steppe_sentinels():
    """The Sentinels: where the raiders camp among the old guardian stones, an avenue of standing stones running up to a broken dolmen
    on its knoll of rock. The raiders have made the dolmen their chief's seat, pitched their tents among the stones, and hung prayer
    flags from stone to stone; their horses graze the open ground to the west."""
    m = Map('steppe_sentinels', 60, 44, 'The Sentinels', chief='f2 Stonecaller Urza', legend=dict(STEPPE))
    m.fill('.', 0, 0, 59, 43)
    m.ell('#', 44, 9, 9, 5, 0.1, 2); m.ell('.', 44, 11, 7, 3.4, 0.1, 3)     # the knoll's rock, broken open where the dolmen stands
    m.fill('o', 38, 10, 50, 15); m.fill('r', 22, 14, 36, 34)                 # the old paving under the avenue
    m.path(':', [(30, 43), (30, 22), (36, 17), (40, 16)], 1.3); m.path(':', [(30, 26), (12, 22)], 0.9); m.path(':', [(30, 30), (48, 32)], 0.9)
    m.fill(',', 3, 28, 18, 40)
    # ---- the dolmen on the knoll, the chief's hall below it
    m.put('3', (44, 11)); m.put('L', (17, 11)); m.put('C', (22, 12)); m.put('B', (17, 14)); m.put('U', (11, 7), (23, 7)); m.put('5', (39, 15), (49, 15))
    # ---- the avenue of stones, flags hung between, the fire half way
    for y in range(16, 35, 3): m.put('Y', (23, y)); m.put('Y', (35, y))
    m.put('0', (29, 20), (29, 28)); m.put('O', (30, 32)); m.put('e', (26, 32), (34, 32)); m.put('8', (27, 24), (33, 24))
    # ---- the camp among the stones
    m.put('J', (40, 20)); m.put('j', (37, 19), (43, 19), (38, 22), (42, 22)); m.put('p', (19, 22)); m.put('D', (55, 34))
    m.put('Q', (7, 32), (13, 36)); m.put('6', (4, 39), (16, 30)); m.put('x', (25, 38), (21, 40)); m.put('h', (9, 41))
    # ---- the open ground round it
    for (x, y, c) in ((1, 2, 'A'), (30, 1, 'A'), (58, 2, '7'), (2, 13, '4'), (57, 23, '7'), (58, 41, 'A'), (34, 41, '4'), (1, 43, 'A')):
        m.put(c, (x, y))
    for (x, y) in ((8, 2), (26, 6), (54, 17), (52, 40), (19, 43)): m.put('^', (x, y))
    for (x, y) in ((14, 3), (34, 7), (4, 26), (55, 28), (44, 42)): m.put('z', (x, y))
    for (x, y) in ((28, 10), (20, 30), (38, 28), (47, 43)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (28, 41), (32, 41), (14, 14), (20, 14), (42, 15), (46, 15))
    m.put('g', (26, 18), (32, 18), (26, 28), (32, 28), (12, 24), (8, 30), (44, 28), (50, 26), (38, 34), (24, 36), (36, 39), (54, 20), (9, 14))
    m.put('M', (8, 36), (48, 36), (16, 38))
    m.put('E', (30, 43))
    return m



# ============================================================================ THE SUNSCAR DUNES: the diggers

DESERT = {'A': 'tree_palm0', 'a': 'tree_palm1', 'z': 'bush_dry', 'Z': 'drygrass', '5': 'cactus', '^': 'rock_sand', '6': 'stall_desert', '7': 'water_jars',
          '8': 'urn', '9': 'dig_pit', '0': 'd_column', '4': 'd_column_fallen', '3': 'lm_ribcage', 'Y': 'lm_obelisk', 'Q': 'bone_cart', '&': 'bone_pile',
          '1': 'bones', '2': 'skull', '+': 'winch', '-': 'spoil_heap', 'U': 'banner_desert', 'q': 'd_scaffold', 'K': 'cauldron', '%': 'stall_cages',
          '@': 'reeds'}


@village
def desert_boneyard():
    """The Boneyard: where the diggers boil down what they catch for its bones. The ribs of some great beast, long dead, arch over the
    middle of the camp, and the bone carts are unloaded under them; the boiling pots stand in a row along its side, the clean bones in
    heaps. The diggers' houses are of mud brick round a little oasis pool with palms, the chief's hall on the north side."""
    m = Map('desert_boneyard', 64, 46, 'The Boneyard', chief='f2 Bonemaster Rattlejaw', legend=dict(DESERT))
    m.fill('.', 0, 0, 63, 45)
    m.ell('~', 50, 30, 5, 3, 0.1, 4); m.ell('s', 50, 30, 7.5, 5, 0.1, 4); m.ell('~', 50, 30, 5, 3, 0.1, 4)     # the oasis
    m.ell(',', 30, 26, 13, 6, 0.05, 2)                                   # the boiling yard, trodden dark
    m.fill('o', 25, 5, 39, 12)
    m.path(':', [(32, 45), (32, 13)], 1.4); m.path(':', [(32, 34), (44, 31)], 1.0); m.path(':', [(32, 34), (14, 32)], 1.0)
    # ---- the hall
    m.put('L', (32, 10)); m.put('C', (37, 11)); m.put('B', (32, 13)); m.put('U', (26, 6), (38, 6)); m.put('u', (27, 12), (37, 12))
    # ---- the great ribs, the carts under them, the pots, the heaps
    m.put('3', (30, 24)); m.put('Q', (24, 27), (34, 28)); m.put('K', (20, 20), (24, 19), (36, 19), (40, 20)); m.put('l', (28, 19))
    m.put('&', (19, 26), (42, 26), (21, 30), (40, 30)); m.put('1', (26, 30), (36, 31)); m.put('2', (30, 30))
    # ---- the oasis: houses round it, palms, jars
    m.put('R', (44, 22), (57, 24), (56, 38), (44, 39)); m.put('7', (46, 26), (54, 34)); m.put('@', (46, 30), (55, 29))
    for (x, y, c) in ((48, 25, 'A'), (53, 26, 'a'), (47, 34, 'a'), (52, 35, 'A')): m.put(c, (x, y))
    # ---- the west side: the diggers' houses, the soul bench, the cages
    m.put('R', (8, 14), (16, 12), (7, 24)); m.put('H', (10, 40), (19, 40)); m.put('N', (24, 37)); m.put('p', (14, 20))
    m.put('J', (12, 33)); m.put('j', (9, 32), (15, 32), (10, 35), (14, 35)); m.put('x', (4, 30), (5, 35))
    m.put('r', (20, 35)); m.put('8', (24, 15), (41, 15), (22, 9), (43, 9))
    # ---- the low mud walls along the front, the dunes round it
    for x in list(range(4, 29)) + list(range(36, 60)): m.put('f', (x, 43))
    m.put('u', (30, 43), (34, 43)); m.put('i', (29, 42), (35, 42))
    for (x, y) in ((2, 2), (60, 2), (12, 1), (51, 1), (2, 44), (61, 44), (62, 14), (1, 19)): m.put('^' if (x + y) % 3 else '5', (x, y))
    for (x, y) in ((6, 6), (58, 8), (18, 4), (46, 3), (40, 36), (25, 32), (61, 32)): m.put('5', (x, y))
    for (x, y) in ((10, 26), (38, 40), (15, 7), (57, 16)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (30, 41), (34, 41), (28, 13), (36, 13))
    m.put('g', (20, 23), (40, 23), (26, 33), (38, 33), (14, 16), (10, 28), (18, 36), (44, 35), (50, 22), (58, 30), (22, 12), (42, 12), (32, 20))
    m.put('M', (6, 32), (36, 37), (52, 40))
    m.put('E', (32, 45))
    return m


@village
def desert_dig():
    """The Dig: the diggers' great excavation above the buried city. Pits sunk in a row down to the old streets, winches over them,
    scaffolds up their sides, spoil heaped round the edges; where they have dug through, the old city's paving and its fallen columns
    show. The diggers live in tents and mud houses along the north side, their chief's hall over the biggest pit."""
    m = Map('desert_dig', 64, 46, 'The Dig', chief='f2 Delvemaster Grubjaw', legend=dict(DESERT))
    m.fill('.', 0, 0, 63, 45)
    m.ell('r', 31, 30, 22, 9, 0.06, 3)                                   # the old city's paving, dug clear
    m.ell(',', 31, 30, 24, 11, 0.06, 3); m.ell('r', 31, 30, 21, 8.4, 0.06, 3)
    m.fill('o', 25, 5, 39, 12)
    m.path(':', [(32, 45), (32, 13)], 1.3); m.path(':', [(8, 17), (56, 17)], 1.0)
    # ---- the hall
    m.put('L', (32, 10)); m.put('C', (37, 11)); m.put('B', (32, 13)); m.put('U', (26, 6), (38, 6)); m.put('u', (27, 12), (37, 12))
    # ---- the pits, the winches over them, scaffolds, spoil
    for (x, y) in ((16, 28), (24, 33), (40, 33), (48, 28)): m.put('9', (x, y))
    m.put('+', (16, 24), (48, 24), (24, 38), (40, 38)); m.put('q', (20, 28), (44, 28), (28, 33), (36, 33))
    m.put('-', (8, 32), (56, 32), (11, 38), (53, 38)); m.put('0', (12, 30), (20, 35), (44, 35), (52, 30), (28, 26), (36, 26)); m.put('4', (32, 30), (25, 23))
    m.put('Y', (32, 34)); m.put('8', (18, 32), (46, 32), (30, 37), (34, 37))
    # ---- the diggers' camp along the north side
    m.put('N', (8, 12), (14, 12), (50, 12), (56, 12)); m.put('R', (19, 9), (45, 9)); m.put('H', (8, 21)); m.put('S', (56, 22))
    m.put('O', (32, 20)); m.put('e', (28, 20), (36, 20)); m.put('K', (22, 19)); m.put('7', (42, 19), (4, 16))
    m.put('J', (12, 42)); m.put('j', (9, 41), (15, 41), (10, 44), (14, 44)); m.put('x', (50, 42), (54, 43)); m.put('X', (44, 43))
    # ---- the dunes round it
    for (x, y) in ((2, 2), (61, 3), (1, 26), (62, 22), (3, 44), (60, 44), (24, 1), (40, 2)): m.put('^', (x, y))
    for (x, y) in ((5, 7), (59, 8), (21, 42), (40, 41), (62, 36), (1, 36)): m.put('5', (x, y))
    for (x, y) in ((13, 3), (50, 4), (26, 43), (5, 27)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (30, 43), (34, 43), (28, 13), (36, 13))
    m.put('g', (12, 16), (20, 16), (44, 16), (52, 16), (20, 24), (44, 24), (14, 34), (50, 34), (26, 29), (38, 29), (28, 39), (36, 39), (6, 24), (58, 26))
    m.put('M', (32, 26), (16, 37), (48, 37))
    m.put('E', (32, 45))
    return m


@village
def desert_market():
    """The Bazaar: where the diggers sell what they catch. A square of stalls under striped awnings, the cage stalls where the creatures
    are sold along one side, water jars everywhere, the pool at the north-west corner with its palms; the merchant-chief's hall on the
    north side of the square, the traders' mud houses round it, and a low wall of mud brick round the whole."""
    m = Map('desert_market', 64, 46, 'The Bazaar', chief='f2 Merchant-Chief Sabbak', legend=dict(DESERT))
    m.fill('.', 0, 0, 63, 45)
    m.fill('o', 18, 18, 46, 32)                                           # the market square
    m.fill('o', 25, 7, 39, 13)
    m.path(':', [(32, 45), (32, 33)], 1.4); m.path(':', [(32, 17), (32, 14)], 1.2); m.path(':', [(4, 25), (17, 25)], 1.0); m.path(':', [(47, 25), (60, 25)], 1.0)
    # ---- the hall on the north side of the square
    m.put('L', (32, 11)); m.put('C', (37, 12)); m.put('B', (32, 15)); m.put('U', (26, 8), (38, 8)); m.put('u', (27, 13), (37, 13))
    # ---- the stalls in rows, the cage stalls along the east side, the well in the middle
    for x in (21, 26, 38, 43): m.put('6', (x, 21)); m.put('6', (x, 29))
    m.put('%', (44, 25)); m.put('%', (20, 25)); m.put('w', (32, 25)); m.put('7', (29, 23), (35, 27), (24, 32), (40, 32)); m.put('8', (29, 27), (35, 23))
    m.put('k', (18, 18), (46, 18)); m.put('b', (19, 32), (45, 32))
    # ---- the pool, its palms
    for (x, y, c) in ((3, 12, 'A'), (9, 13, 'a'), (12, 9, 'A'), (2, 3, 'a'), (7, 2, 'A')): m.put(c, (x, y))
    # ---- the traders' houses round the square, the soul bench, the camel... the beasts' pens
    m.put('R', (10, 20), (10, 30), (54, 20), (54, 30), (20, 39), (44, 39)); m.put('H', (49, 11), (15, 15)); m.put('N', (8, 39), (56, 39))
    m.put('J', (26, 41)); m.put('j', (23, 40), (29, 40), (24, 43), (28, 43)); m.put('P', (57, 13)); m.put('x', (50, 15)); m.put('p', (14, 35))
    # ---- the low wall round it, the gate in the south
    for x in list(range(2, 30)) + list(range(35, 62)): m.put('f', (x, 44))
    for y in range(4, 44): m.put('F', (62, y))
    for x in range(14, 62): m.put('f', (x, 3))
    m.put('u', (30, 44), (34, 44)); m.put('U', (29, 43), (35, 43))
    for (x, y) in ((58, 7), (6, 25), (58, 25), (24, 4), (40, 5)): m.put('5', (x, y))
    for (x, y) in ((16, 9), (46, 5), (4, 33), (60, 34)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (31, 42), (33, 42), (28, 14), (36, 14))
    m.put('g', (22, 24), (42, 24), (25, 26), (39, 26), (29, 19), (35, 31), (14, 24), (50, 24), (16, 33), (48, 34), (8, 17), (56, 17), (40, 12), (24, 12))
    m.put('M', (57, 10), (12, 42), (50, 42))
    m.put('E', (32, 45))
    return m



# ============================================================================ THE BONE BARRENS: the bone pickers

BARRENS = {'A': 'tree_snag0', 'a': 'tree_dead0', 'z': 'bush_dry', 'Z': 'drygrass', '^': 'rock_red', '5': 'grave0', '6': 'grave1', '7': 'grave_open',
           '3': 'lm_ossuary_gate', '4': 'barrow_mound', '8': 'skull_heap', '9': 'bone_cart', '0': 'cairn', '&': 'bone_pile', '1': 'bones', '2': 'skull',
           'Y': 'lm_titan_skull', 'Q': 'lm_bone_ribs', '+': 'winch', '-': 'spoil_heap', 'q': 'd_scaffold', 'U': 'banner_barrens', 'I': 'skull_heap',
           'K': 'cauldron', '%': 'sword_grave'}


@village
def barrens_ossuary():
    """The Ossuary Fields: the bone pickers' yard among the old graves. The graves run in long rows over the field, half of them dug open;
    what comes out is carted up the lane to the ossuary gate the pickers have built at the head of the field, sorted, boiled clean and
    stacked into heaps of skulls. The pickers live in stone huts along the west side, their chief's hall beside the gate."""
    m = Map('barrens_ossuary', 64, 46, 'The Ossuary Fields', chief='f2 Picker-King Marrowgnaw', legend=dict(BARRENS))
    m.fill('.', 0, 0, 63, 45)
    m.fill(',', 34, 16, 60, 38)                                         # the grave field, dug over
    m.fill('o', 8, 5, 24, 12); m.fill('r', 36, 5, 52, 11)
    m.path(':', [(30, 45), (30, 14), (44, 12)], 1.3); m.path(':', [(30, 13), (16, 13)], 1.1)
    for y in (20, 26, 32): m.path(':', [(30, y), (60, y)], 0.6)
    m.path(':', [(30, 26), (6, 26)], 0.9)
    # ---- the ossuary gate and the chief's hall beside it
    m.put('3', (44, 9)); m.put('8', (39, 12), (49, 12)); m.put('L', (16, 10)); m.put('C', (21, 11)); m.put('B', (16, 13)); m.put('U', (9, 6), (23, 6)); m.put('u', (10, 12), (22, 12))
    # ---- the graves in rows, half dug open
    for y in (18, 23, 29, 35):
        for x in range(36, 60, 3):
            m.put('7' if (x * 7 + y) % 3 == 0 else ('5' if (x + y) % 2 else '6'), (x, y))
    m.put('9', (33, 22), (33, 30))
    # ---- the sorting yard: the pots, the heaps, the racks
    m.put('K', (24, 18), (24, 22)); m.put('&', (20, 20), (26, 30), (21, 33)); m.put('I', (28, 20)); m.put('r', (19, 24)); m.put('2', (25, 26))
    # ---- the pickers' huts along the west side, the soul bench, the cages
    m.put('R', (5, 18), (12, 18), (5, 33), (12, 36)); m.put('H', (20, 41)); m.put('N', (6, 41)); m.put('p', (10, 29))
    m.put('J', (40, 42)); m.put('j', (37, 41), (43, 41), (38, 44), (42, 44)); m.put('x', (50, 42), (54, 43)); m.put('X', (58, 42))
    # ---- the barrens round it
    for (x, y, c) in ((1, 1, 'A'), (30, 2, 'a'), (61, 2, 'A'), (1, 22, 'a'), (62, 14, 'a'), (2, 44, 'A'), (62, 44, 'a'), (26, 43, 'A')): m.put(c, (x, y))
    for (x, y) in ((5, 3), (56, 2), (62, 28), (2, 38), (34, 41), (46, 15)): m.put('^', (x, y))
    for (x, y) in ((27, 7), (34, 2), (8, 22), (17, 30), (47, 44)): m.put('Z', (x, y))
    m.put('i', (28, 43), (32, 43)); m.put('0', (26, 14), (33, 9))
    # ---- who lives here
    m.put('s', (28, 41), (32, 41), (41, 13), (47, 13), (13, 13), (19, 13))
    m.put('g', (38, 20), (46, 22), (54, 20), (40, 28), (50, 28), (58, 30), (44, 34), (54, 36), (22, 22), (28, 28), (8, 24), (16, 31), (14, 39), (26, 37))
    m.put('M', (48, 25), (10, 33), (44, 40))
    m.put('E', (30, 45))
    return m


@village
def barrens_well():
    """The Gravediggers' Well: the camp below the Last Field, round the one deep well in this part of the barrens. The diggers have dug
    into the old barrow mounds to the east, their doors propped open, and stack what they find by the well; their tents and huts ring
    the well yard, the chief's hall stands on the north side, and cairns mark the way in."""
    m = Map('barrens_well', 64, 46, "The Gravediggers' Well", chief='f2 Old Mother Shovel', legend=dict(BARRENS))
    m.fill('.', 0, 0, 63, 45)
    m.ell('o', 30, 25, 9, 5.5); m.ell(',', 50, 26, 11, 13, 0.06, 4)
    m.fill('o', 22, 6, 38, 12)
    m.path(':', [(30, 45), (30, 31)], 1.3); m.path(':', [(30, 19), (30, 13)], 1.1); m.path(':', [(39, 25), (46, 25)], 1.0); m.path(':', [(21, 25), (6, 25)], 0.9)
    # ---- the hall, the well yard
    m.put('L', (30, 10)); m.put('C', (35, 11)); m.put('B', (30, 13)); m.put('U', (23, 7), (37, 7)); m.put('u', (24, 12), (36, 12))
    m.put('w', (30, 25)); m.put('e', (26, 25), (34, 25)); m.put('K', (27, 22), (33, 28)); m.put('&', (24, 28), (36, 22)); m.put('9', (38, 29))
    # ---- the barrows they have dug into
    m.put('4', (49, 17), (55, 24), (48, 33), (57, 38)); m.put('7', (46, 21), (52, 29), (45, 37)); m.put('-', (52, 20), (59, 30))
    m.put('+', (44, 14)); m.put('%', (53, 13), (57, 15), (61, 19), (59, 33))
    # ---- the diggers' huts and tents round the yard
    m.put('R', (14, 16), (8, 30), (16, 36), (40, 40)); m.put('N', (19, 19), (21, 32), (9, 21)); m.put('H', (46, 9)); m.put('p', (13, 25))
    m.put('J', (20, 41)); m.put('j', (17, 40), (23, 40), (18, 43), (22, 43)); m.put('x', (6, 38), (9, 41)); m.put('D', (36, 35))
    # ---- cairns along the way in, the barrens round it
    m.put('0', (27, 37), (33, 37), (27, 42), (33, 42))
    for (x, y, c) in ((1, 1, 'A'), (12, 2, 'a'), (52, 2, 'A'), (62, 6, 'a'), (1, 14, 'a'), (2, 44, 'A'), (62, 44, 'a'), (44, 44, 'A')): m.put(c, (x, y))
    for (x, y) in ((6, 6), (40, 3), (62, 26), (1, 34), (12, 44), (52, 44)): m.put('^', (x, y))
    for (x, y) in ((18, 7), (42, 18), (4, 27), (38, 44)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (28, 43), (32, 43), (27, 13), (33, 13))
    m.put('g', (22, 22), (38, 22), (24, 30), (36, 30), (42, 25), (50, 22), (52, 34), (16, 22), (10, 27), (14, 33), (28, 33), (46, 13), (19, 12))
    m.put('M', (54, 28), (12, 40), (40, 34))
    m.put('E', (30, 45))
    return m


@village
def barrens_dig():
    """The Pickers' Dig: a cut into the red rock where the pickers are digging out the bones of something enormous. Its skull is half
    out of the far wall of the cut, its ribs lie along the floor, and the scaffolds and winches stand over them; the spoil is heaped
    along the cut's rim, the pickers' camp is on the flat ground in front of it, the chief's hall beside the way down."""
    m = Map('barrens_dig', 64, 46, "The Pickers' Dig", chief='f2 Digboss Skullhewer', legend=dict(BARRENS))
    m.fill('.', 0, 0, 63, 45)
    m.ell('#', 34, 12, 26, 11, 0.07, 5); m.ell(',', 34, 15, 22, 8, 0.07, 6)        # the cut into the red rock, its floor dug over
    m.fill(',', 30, 22, 38, 27)                                          # the way down into it
    m.path(':', [(34, 45), (34, 22), (34, 16)], 1.3); m.path(':', [(34, 32), (12, 32)], 1.0); m.path(':', [(34, 32), (56, 32)], 1.0)
    m.fill('o', 4, 24, 18, 30)
    # ---- the bones in the cut: the skull in the far wall, the ribs along the floor
    m.put('Y', (34, 10)); m.put('Q', (24, 16)); m.put('Q', (45, 17))
    m.put('q', (17, 13), (51, 13), (28, 19), (40, 19)); m.put('+', (20, 19), (48, 20)); m.put('-', (14, 20), (54, 21), (26, 24), (43, 23))
    m.put('&', (30, 14), (39, 14)); m.put('9', (38, 25))
    # ---- the hall beside the way down, the camp in front of the cut
    m.put('L', (11, 28)); m.put('C', (16, 29)); m.put('B', (11, 31)); m.put('U', (5, 25), (17, 25))
    m.put('O', (34, 36)); m.put('e', (30, 36), (38, 36)); m.put('I', (34, 33))
    m.put('R', (46, 27), (54, 27), (48, 38), (58, 36), (22, 40)); m.put('N', (20, 34), (6, 38)); m.put('p', (42, 36)); m.put('K', (26, 30))
    m.put('J', (52, 43)); m.put('j', (49, 42), (55, 42), (50, 45), (54, 45)); m.put('x', (14, 41), (10, 43)); m.put('X', (42, 43))
    # ---- the barrens round it
    for (x, y, c) in ((1, 1, 'A'), (62, 1, 'a'), (1, 20, 'a'), (62, 22, 'A'), (2, 44, 'a'), (62, 44, 'A'), (28, 44, 'a')): m.put(c, (x, y))
    for (x, y) in ((3, 33), (60, 30), (25, 42), (40, 44), (60, 40)): m.put('^', (x, y))
    for (x, y) in ((22, 27), (46, 34), (8, 35), (56, 33)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (32, 43), (36, 43), (32, 24), (36, 24), (8, 31), (14, 31))
    m.put('g', (22, 15), (30, 17), (38, 17), (46, 15), (18, 22), (50, 22), (28, 33), (40, 33), (24, 37), (46, 31), (54, 34), (18, 36))
    m.put('M', (34, 19), (10, 40), (58, 41))
    m.put('E', (34, 45))
    return m


# ============================================================================ EMBERFALL: the cult of the flame

VOLCANIC = {'A': 'tree_charred0', 'z': 'bush_ember', '^': 'rock_obsidian', 'Z': 'rock_ash', '5': 'vent', '6': 'brazier', '7': 'lm_obsidian_spire',
            '8': 'anvil_block', '9': 'forge_great', '0': 'slag_heap', '3': 'chained_drake', '4': 'lm_altar', '+': 'minecart', 'U': 'banner_volcanic',
            'I': 'brazier', 'Q': 'cauldron', '&': 'bone_pile', '1': 'bones'}


@village
def volcanic_roost():
    """The Drake Roost: where the cult keeps its drakes chained. Three great yards of black stone, each with a drake chained in it and
    a heap of bones to feed it from, stand along a channel of lava the drakes are watered with heat from; stone bridges cross it. The
    keepers live in stone huts behind the yards, the roost-master's hall on its platform at the north."""
    m = Map('volcanic_roost', 64, 46, 'The Drake Roost', chief='f2 Roost-Master Scorchwing', legend=dict(VOLCANIC))
    m.fill('.', 0, 0, 63, 45)
    m.path('^', [(14, 45), (18, 34), (26, 28), (40, 27), (50, 22), (63, 20)], 1.2)          # the lava channel
    m.bridge([(31, 23.5), (31, 31)], 1.3); m.bridge([(45.6, 19.5), (46.6, 27)], 1.3); m.bridge([(14.5, 35.6), (22, 35)], 1.3)
    for (cx, cy) in ((14, 23), (30, 36), (50, 34)): m.ell('o', cx, cy, 6, 3.6)              # the yards of black stone
    m.fill('o', 25, 6, 39, 13)
    m.path(':', [(31, 45), (31, 40), (31, 28), (31, 14)], 1.3); m.path(':', [(31, 20), (14, 20)], 0.9); m.path(':', [(31, 20), (54, 17)], 0.9)
    m.path(':', [(31, 41), (50, 39)], 0.9)
    # ---- the drakes, chained in their yards, bones to feed them
    m.put('3', (14, 23), (29, 37), (50, 35)); m.put('&', (9, 23), (35, 37), (55, 35)); m.put('1', (18, 25), (25, 38), (46, 36))
    m.put('6', (9, 20), (19, 20), (24, 34), (36, 34), (44, 32), (56, 32))
    # ---- the hall on its platform
    m.put('L', (32, 11)); m.put('C', (38, 13)); m.put('B', (32, 14)); m.put('U', (26, 7), (38, 7)); m.put('I', (27, 12), (37, 12))
    # ---- the keepers' huts, the soul bench, the cages, the forge where the chains are mended
    m.put('R', (8, 9), (16, 10), (48, 9), (56, 12), (23, 41)); m.put('N', (42, 15), (22, 15)); m.put('8', (52, 18)); m.put('0', (57, 18))
    m.put('J', (10, 42)); m.put('j', (7, 41), (13, 41), (8, 44), (12, 44)); m.put('x', (40, 42), (44, 43)); m.put('X', (55, 42)); m.put('Q', (20, 28))
    # ---- the burnt ground round it
    for (x, y) in ((1, 1), (62, 2), (1, 18), (62, 40), (2, 30), (24, 2), (44, 2)): m.put('A', (x, y))
    for (x, y) in ((6, 4), (58, 5), (3, 44), (61, 30), (22, 44), (38, 44)): m.put('^', (x, y))
    for (x, y) in ((12, 15), (40, 20), (26, 22), (60, 25), (18, 40)): m.put('5', (x, y))
    for (x, y) in ((4, 17), (36, 3), (48, 44), (60, 14)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (29, 43), (33, 43), (29, 14), (35, 14))
    m.put('g', (10, 26), (18, 22), (26, 38), (34, 33), (46, 37), (54, 31), (24, 19), (40, 18), (12, 12), (50, 12), (36, 41), (16, 38), (9, 31))
    m.put('M', (20, 25), (44, 40), (58, 22))
    m.put('E', (31, 45))
    return m


@village
def volcanic_forge():
    """The Cinder Forge: the cult's foundry, where a channel of lava is led round two great forges to keep them hot. The forges stand on
    an island of black stone inside the channel, the anvils and the slag heaps round them; carts of ore come in over the bridges from
    the mine road. The smiths' huts stand outside the channel, the forge-master's hall at the north."""
    m = Map('volcanic_forge', 64, 46, 'The Cinder Forge', chief='f2 Forge-Master Hammerhand', legend=dict(VOLCANIC))
    m.fill('.', 0, 0, 63, 45)
    m.ell('^', 31, 26, 15, 9.4, 0.0, 4); m.ell('o', 31, 26, 12.6, 7.2, 0.0, 4)           # the ring of lava round the forge island
    m.bridge([(31.5, 31.5), (31.5, 38)], 1.5); m.bridge([(12, 26), (21, 26)], 1.3); m.bridge([(41, 26), (50, 26)], 1.3)
    m.fill('o', 24, 5, 38, 12)
    m.path(':', [(31, 45), (31, 36)], 1.3); m.path(':', [(31, 17), (31, 13)], 1.2); m.path(':', [(15, 26), (4, 26)], 1.0); m.path(':', [(47, 26), (60, 26)], 1.0)
    m.ell('o', 31, 17, 3, 1.4)
    m.bridge([(31.5, 14), (31.5, 20.5)], 1.5)
    # ---- the forges on their island, the anvils, the slag
    m.put('9', (25, 25), (37, 25)); m.put('8', (22, 29), (28, 29), (34, 29), (40, 29)); m.put('0', (20, 24), (42, 24)); m.put('Q', (31, 23))
    m.put('+', (24, 31), (38, 31)); m.put('l', (31, 30))
    # ---- the hall
    m.put('L', (31, 10)); m.put('C', (37, 13)); m.put('B', (31, 14)); m.put('U', (25, 6), (37, 6)); m.put('I', (26, 11), (36, 11))
    # ---- the smiths' huts round the outside, the ore carts, the soul bench
    m.put('R', (7, 14), (55, 14), (8, 37), (54, 37)); m.put('H', (14, 9), (48, 9)); m.put('+', (58, 22), (5, 22)); m.put('k', (58, 30))
    m.put('J', (16, 42)); m.put('j', (13, 41), (19, 41), (14, 44), (18, 44)); m.put('x', (44, 42), (48, 43)); m.put('X', (54, 43)); m.put('p', (10, 31))
    # ---- the burnt ground round it
    for (x, y) in ((1, 1), (62, 1), (1, 44), (62, 44), (22, 44), (42, 44), (1, 30)): m.put('A', (x, y))
    for (x, y) in ((4, 5), (58, 5), (62, 34), (24, 40), (40, 39)): m.put('^', (x, y))
    for (x, y) in ((12, 22), (50, 20), (14, 33), (48, 33), (20, 4), (44, 3)): m.put('5', (x, y))
    # ---- who lives here
    m.put('s', (29, 43), (33, 43), (28, 14), (34, 14), (13, 24), (49, 24))
    m.put('g', (24, 21), (38, 21), (26, 33), (36, 33), (10, 18), (52, 18), (10, 34), (52, 34), (20, 38), (42, 38), (18, 14), (44, 14))
    m.put('M', (31, 27), (6, 26), (57, 26))
    m.put('E', (31, 45))
    return m


@village
def volcanic_cult():
    """The Ember Temple: the cult's fortress. Black walls with towers round a temple court; in the middle a pool of lava under a ring of
    obsidian spires, and on its dais the altar where they offer up what they catch, fire bowls burning all round it. The high priest's
    hall stands behind the altar, the cultists' houses along the inside of the walls."""
    m = Map('volcanic_cult', 60, 44, 'The Ember Temple', chief='f2 High Priest Ashtongue', legend=dict(VOLCANIC))
    m.fill('.', 0, 0, 59, 43)
    m.fill('o', 6, 6, 53, 37); m.fill(',', 6, 6, 53, 8)
    m.ell('^', 30, 22, 5, 3); m.ell('r', 30, 22, 9.5, 6.5); m.ell('^', 30, 22, 5, 3)          # the lava pool under the spires
    m.path(':', [(30, 43), (30, 36)], 1.3)
    # ---- the walls and towers
    for x in range(7, 26, 3): m.put('W', (x, 38))
    for x in range(36, 53, 3): m.put('W', (x, 38))
    for x in range(7, 53, 3): m.put('W', (x, 5))
    for y in range(9, 37, 3): m.put('V', (4, y)); m.put('V', (55, y))
    m.put('T', (4, 5), (55, 5), (4, 38), (55, 38), (27, 39), (33, 39)); m.put('G', (30, 38))
    # ---- the spires round the pool, the altar on its dais, fire bowls
    for k in range(8):
        a = k / 8 * math.tau + math.pi / 8
        m.put('7', (round(30 + math.cos(a) * 8), round(22 + math.sin(a) * 5.4)))
    m.put('4', (30, 14)); m.put('6', (24, 13), (36, 13), (22, 18), (38, 18), (22, 27), (38, 27)); m.put('1', (27, 15), (33, 15))
    # ---- the high priest's hall behind the altar
    m.put('L', (30, 10)); m.put('C', (35, 11)); m.put('B', (30, 17)); m.put('U', (23, 7), (37, 7))
    # ---- the cultists' houses along the walls, the soul bench, the cages, braziers
    m.put('R', (10, 12), (10, 22), (10, 32), (50, 12), (50, 22), (50, 32)); m.put('H', (17, 34)); m.put('N', (44, 34))
    m.put('J', (42, 29)); m.put('j', (39, 28), (45, 28), (40, 31), (44, 31)); m.put('x', (16, 18), (18, 22)); m.put('Q', (22, 33)); m.put('0', (38, 33))
    for (x, y) in ((25, 37), (35, 37)): m.put('I', (x, y))
    # ---- outside the walls
    for (x, y) in ((1, 1), (58, 1), (1, 42), (58, 42), (14, 41), (46, 41)): m.put('A', (x, y))
    for (x, y) in ((8, 41), (52, 41), (1, 20), (58, 24)): m.put('^', (x, y))
    for (x, y) in ((20, 41), (40, 41), (1, 12), (58, 14)): m.put('5', (x, y))
    m.put('i', (27, 42), (33, 42))
    # ---- who lives here
    m.put('s', (28, 36), (32, 36), (26, 16), (34, 16), (7, 8), (52, 8))
    m.put('g', (16, 14), (44, 14), (16, 26), (44, 24), (20, 31), (40, 34), (25, 30), (35, 31), (14, 34), (46, 18), (30, 31))
    m.put('M', (30, 28), (12, 27), (48, 27))
    m.put('E', (30, 43))
    return m



# ============================================================================ THE GLIMMER HIGHLANDS: the crystal cutters

CRYSTAL = {'A': 'tree_crystaltree0', 'z': 'glowshrooms', 'Z': 'flower_glow', '^': 'rock_glim', '5': 'crystal_c', '6': 'crystal_p', '7': 'crystal_heap',
           '8': 'claim_stake', '9': 'crane_mine', '0': 'dig_pit_slate', '3': 'lm_mine', '4': 'lm_great_crystal', '+': 'minecart', '-': 'sluice',
           'q': 'd_scaffold', 'U': 'banner_crystal', 'Y': 'winch', '&': 'bone_pile', '1': 'bones', 'I': 'lamp'}


@village
def crystal_mine():
    """The Deep Cut: the cutters' great quarry. The rock has been cut away in a deep bowl, cranes standing over its rim to lift the
    crystal out, the mine's mouth in its far wall, the cut crystal heaped on the floor; a ramp leads down from the town on the flat
    ground in front of it, where the cutters' stone houses stand along a street with the foreman's hall at its head."""
    m = Map('crystal_mine', 64, 46, 'The Deep Cut', chief='f2 Foreman Shardgrinder', legend=dict(CRYSTAL))
    m.fill('.', 0, 0, 63, 45)
    m.ell('#', 32, 11, 25, 10, 0.06, 2); m.ell(',', 32, 13, 20, 7.2, 0.06, 3)          # the cut, its floor
    m.fill(',', 29, 19, 35, 23)                                         # the ramp down into it
    m.fill('o', 6, 26, 20, 32)
    m.path(':', [(32, 45), (32, 24), (32, 16)], 1.3); m.path(':', [(32, 30), (6, 30)], 1.0); m.path(':', [(32, 30), (58, 30)], 1.0)
    # ---- the cut: the mine's mouth, the cranes on its rim, the crystal heaps, the carts
    m.put('3', (32, 8)); m.put('9', (16, 20), (50, 19)); m.put('7', (20, 14), (42, 15), (26, 17), (38, 17)); m.put('+', (28, 12), (37, 12), (24, 16))
    m.put('5', (16, 11), (47, 10), (44, 12)); m.put('6', (18, 9), (15, 14)); m.put('q', (22, 9), (42, 9))
    # ---- the street: the foreman's hall, the cutters' houses, the soul bench
    m.put('L', (13, 30)); m.put('C', (18, 31)); m.put('B', (13, 33)); m.put('U', (7, 27), (19, 27)); m.put('I', (8, 32), (18, 32))
    m.put('H', (40, 27), (48, 27), (56, 27)); m.put('R', (40, 37), (48, 37), (56, 37), (8, 40)); m.put('S', (24, 27)); m.put('-', (44, 33))
    m.put('O', (32, 35)); m.put('e', (28, 35), (36, 35)); m.put('K', (36, 26))
    m.put('J', (20, 40)); m.put('j', (17, 39), (23, 39), (18, 42), (22, 42)); m.put('x', (26, 42), (38, 43)); m.put('X', (58, 43))
    # ---- the highland round it
    for (x, y) in ((1, 1), (62, 1), (1, 22), (62, 22), (2, 44), (61, 44), (28, 44), (46, 44)): m.put('A', (x, y))
    for (x, y) in ((4, 9), (60, 10), (2, 34), (61, 34), (14, 44), (52, 42)): m.put('^', (x, y))
    for (x, y) in ((24, 24), (40, 23), (6, 18), (58, 17), (30, 40)): m.put('z', (x, y))
    for (x, y) in ((10, 24), (54, 24), (36, 41)): m.put('Z', (x, y))
    # ---- who lives here
    m.put('s', (30, 43), (34, 43), (30, 22), (34, 22), (10, 33), (16, 33))
    m.put('g', (20, 12), (26, 14), (38, 14), (44, 15), (16, 16), (48, 16), (24, 31), (40, 31), (48, 33), (54, 33), (26, 38), (44, 40), (6, 36))
    m.put('M', (32, 14), (12, 37), (56, 40))
    m.put('E', (32, 45))
    return m


@village
def crystal_claims():
    """The Geode Claims: the prospectors' claims, staked out in plots across the geode fields. Each plot has its pit, its sluice or its
    heap, a stake at its corner; the prospectors' street runs down the middle with their tents and houses, the assay hall of the boss
    at its head, and the cart road out to the east."""
    m = Map('crystal_claims', 64, 46, 'The Geode Claims', chief='f2 Claim-Boss Glintnail', legend=dict(CRYSTAL))
    m.fill('.', 0, 0, 63, 45)
    for (x0, y0) in ((4, 14), (4, 28), (42, 14), (42, 28)): m.fill(',', x0, y0, x0 + 16, y0 + 10)       # the four claims
    m.fill('o', 25, 5, 39, 12)
    m.path(':', [(32, 45), (32, 13)], 1.4); m.path(':', [(32, 26), (60, 26)], 1.0); m.path(':', [(32, 26), (4, 26)], 0.9)
    # ---- the hall
    m.put('L', (32, 10)); m.put('C', (37, 11)); m.put('B', (32, 13)); m.put('U', (26, 6), (38, 6)); m.put('I', (27, 12), (37, 12))
    # ---- the claims: pits, sluices, heaps, scaffolds, stakes at the corners
    for (x0, y0) in ((4, 14), (4, 28), (42, 14), (42, 28)):
        m.put('8', (x0, y0), (x0 + 16, y0), (x0, y0 + 10), (x0 + 16, y0 + 10))
    m.put('0', (10, 19), (48, 33)); m.put('-', (12, 34), (50, 20)); m.put('7', (16, 22), (54, 37), (17, 37), (56, 23)); m.put('Y', (6, 20), (45, 31))
    m.put('q', (16, 17), (54, 17)); m.put('5', (8, 31), (46, 18), (58, 29)); m.put('6', (18, 32), (57, 35)); m.put('+', (19, 25), (44, 25))
    # ---- the street: tents, houses, the fire, the soul bench
    m.put('N', (26, 17), (38, 17), (26, 33), (38, 33)); m.put('R', (26, 40), (38, 40)); m.put('H', (10, 8), (54, 8)); m.put('S', (20, 9))
    m.put('O', (32, 26)); m.put('e', (28, 23), (36, 23)); m.put('k', (44, 9)); m.put('b', (47, 10))
    m.put('J', (10, 42)); m.put('j', (7, 41), (13, 41), (8, 44), (12, 44)); m.put('x', (52, 42), (56, 43)); m.put('X', (46, 43))
    # ---- the fields round it
    for (x, y) in ((1, 1), (62, 1), (1, 44), (62, 44), (22, 44), (42, 44), (62, 12)): m.put('A', (x, y))
    for (x, y) in ((4, 3), (60, 4), (1, 30), (24, 26), (40, 28)): m.put('^', (x, y))
    for (x, y) in ((16, 4), (48, 4), (29, 30), (35, 37), (2, 12)): m.put('z', (x, y))
    # ---- who lives here
    m.put('s', (30, 43), (34, 43), (29, 13), (35, 13))
    m.put('g', (8, 17), (14, 21), (8, 34), (16, 30), (46, 21), (54, 20), (46, 35), (52, 30), (28, 28), (36, 28), (28, 20), (36, 20), (22, 26), (42, 26))
    m.put('M', (12, 25), (50, 25), (32, 37))
    m.put('E', (32, 45))
    return m


@village
def crystal_warrens():
    """The Ghoul Warrens: the ghouls' burrows in a rocky rise round a great crystal. The rock is riddled with the pits they live in, bones
    heaped at their mouths; the great crystal stands in the middle where they gather, and the ghoul-mother's hall is built against the
    rock's north face. They keep what they catch in cages in the hollow below."""
    m = Map('crystal_warrens', 60, 44, 'The Ghoul Warrens', chief='f2 Ghoul-Mother Hollowgut', legend=dict(CRYSTAL))
    m.fill('.', 0, 0, 59, 43)
    for (cx, cy, rx, ry) in ((10, 12, 7, 4), (48, 12, 7, 4), (8, 30, 6, 4), (51, 30, 6, 4), (30, 4, 12, 3)): m.ell('#', cx, cy, rx, ry, 0.12, cx)      # the rocky rises
    m.ell(',', 30, 22, 14, 9, 0.06, 2)
    m.fill('o', 23, 7, 37, 13)
    m.path(':', [(30, 43), (30, 14)], 1.3); m.path(':', [(30, 22), (16, 20)], 1.0); m.path(':', [(30, 22), (44, 20)], 1.0)
    # ---- the hall against the rock, the great crystal in the gathering place
    m.put('L', (30, 11)); m.put('C', (35, 12)); m.put('B', (30, 14)); m.put('U', (24, 8), (36, 8)); m.put('4', (30, 22))
    # ---- the burrows: pits with bones at their mouths
    for (x, y) in ((17, 16), (43, 16), (14, 26), (46, 26), (22, 31), (38, 31)): m.put('0', (x, y))
    m.put('&', (20, 18), (40, 18), (17, 28), (43, 28), (25, 33), (35, 33)); m.put('1', (24, 20), (36, 24), (26, 26))
    m.put('5', (8, 17), (52, 17), (12, 34), (48, 34)); m.put('6', (5, 22), (55, 22))
    # ---- the hollow below: cages, the soul bench, a fire
    m.put('x', (22, 37), (26, 39), (34, 39), (38, 37)); m.put('X', (14, 40))
    m.put('J', (46, 40)); m.put('j', (43, 39), (49, 39), (44, 42), (48, 42)); m.put('R', (6, 39), (54, 38)); m.put('p', (18, 35))
    # ---- the highland round it
    for (x, y) in ((1, 1), (58, 1), (1, 20), (58, 20), (1, 43), (58, 43), (20, 42)): m.put('A', (x, y))
    for (x, y) in ((18, 8), (42, 8), (3, 26), (56, 26), (40, 42)): m.put('^', (x, y))
    for (x, y) in ((20, 24), (40, 25), (28, 37), (32, 41), (12, 21)): m.put('z', (x, y))
    m.put('i', (28, 42), (32, 42))
    # ---- who lives here
    m.put('s', (28, 40), (32, 40), (27, 14), (33, 14))
    m.put('g', (18, 20), (42, 20), (16, 30), (44, 30), (24, 28), (36, 28), (22, 22), (38, 22), (12, 18), (48, 18), (24, 36), (36, 36))
    m.put('M', (30, 30), (10, 36), (50, 36))
    m.put('E', (30, 43))
    return m


# ============================================================================ FROSTREACH: the frost trolls

TUNDRA = {'A': 'tree_snowpine0', 'a': 'tree_snowpine1', 'z': 'bush_frost', 'Z': 'frostgrass', '^': 'rock_snow', '5': 'icespike', '6': 'sled_tundra',
          '7': 'ice_hole', '8': 'fish_rack', '9': 'try_pot', '3': 'lm_frozen_ship', '4': 'barrow_mound', '0': 'cairn', 'Q': 'lm_ice_arch', '@': 'rowboat',
          '&': 'bone_pile', '1': 'bones', 'U': 'banner_tundra', 'Y': 'barrow_niche', '+': 'barrow_slab', '-': 'standing_stone', 'I': 'brazier'}


@village
def tundra_camp():
    """The Troll Camp: the frost trolls' winter camp in a hollow among the pines, a log palisade round it. Their hide tents ring a frozen
    pond where they cut holes to fish; the chieftain's longhouse, tusks over its door, stands at the north end; sleds, fish drying, and
    the bones of what they hunted heaped by the gate."""
    m = Map('tundra_camp', 64, 46, 'The Troll Camp', chief='f2 Chieftain Grimfrost', legend=dict(TUNDRA))
    m.fill('.', 0, 0, 63, 45)
    m.ell('i', 32, 26, 9, 5.5, 0.08, 3)                                  # the frozen pond
    m.fill('o', 24, 6, 40, 12)
    m.path(':', [(32, 45), (32, 32)], 1.3); m.path(':', [(32, 20), (32, 13)], 1.2); m.ell(':', 32, 26, 13, 8.5); m.ell('i', 32, 26, 9, 5.5, 0.08, 3)
    # ---- the palisade
    for x in range(8, 29, 3): m.put('W', (x, 40))
    for x in range(38, 56, 3): m.put('W', (x, 40))
    for x in range(8, 56, 3): m.put('W', (x, 3))
    for y in range(7, 39, 3): m.put('V', (5, y)); m.put('V', (58, y))
    m.put('T', (5, 4), (58, 4), (5, 40), (58, 40), (29, 41), (35, 41)); m.put('G', (32, 40))
    # ---- the longhouse
    m.put('L', (32, 10)); m.put('C', (37, 11)); m.put('B', (32, 14)); m.put('U', (25, 7), (39, 7)); m.put('I', (26, 12), (38, 12))
    # ---- the pond: fishing holes, racks of fish, the tents round it
    m.put('7', (28, 25), (35, 27), (31, 29), (33, 23)); m.put('8', (20, 22), (44, 22), (20, 31), (44, 31))
    for k in range(10):
        a = math.tau * k / 10 + 0.3
        x, y = round(32 + math.cos(a) * 19), round(26 + math.sin(a) * 11)
        if abs(x - 32) < 5: continue
        m.put('R', (x, y))
    m.put('6', (12, 34), (50, 34)); m.put('&', (26, 37), (38, 37)); m.put('9', (11, 15)); m.put('p', (52, 15)); m.put('l', (17, 8), (47, 8))
    m.put('x', (8, 26), (8, 30)); m.put('J', (54, 27)); m.put('j', (51, 26), (57, 26), (52, 29), (56, 29))
    # ---- the pines round it
    for (x, y, c) in ((1, 1, 'A'), (12, 0, 'a'), (24, 1, 'A'), (40, 0, 'a'), (52, 1, 'A'), (62, 2, 'a'), (1, 16, 'a'), (62, 18, 'A'), (1, 32, 'A'), (62, 33, 'a'),
                      (2, 44, 'a'), (14, 44, 'A'), (24, 44, 'a'), (42, 44, 'A'), (52, 44, 'a'), (62, 44, 'A')):
        m.put(c, (x, y))
    for (x, y) in ((18, 15), (46, 15), (14, 26), (50, 25), (20, 36), (44, 36)): m.put('z', (x, y))
    m.put('0', (29, 44), (35, 44))
    # ---- who lives here
    m.put('s', (30, 38), (34, 38), (29, 14), (35, 14), (8, 6), (55, 6))
    m.put('g', (22, 18), (42, 18), (16, 24), (48, 24), (22, 33), (42, 33), (32, 18), (26, 28), (38, 28), (12, 12), (52, 12), (16, 37), (48, 37))
    m.put('M', (32, 26), (10, 20), (54, 20))
    m.put('E', (32, 45))
    return m


@village
def tundra_seals():
    """The Sealers' Shore: the trolls' sealing camp where the ice shelf meets the sea. An old ship lies frozen into the shelf, and they
    have made it their storehouse; holes are cut in the ice for the seals, the blubber pots smoke on the shore, skins hang to dry on the
    lines, and boats are drawn up at the shelf's edge. The sealers' tents and huts stand back from the shore, the headman's longhouse
    among them."""
    m = Map('tundra_seals', 64, 46, "The Sealers' Shore", chief='f2 Headman Blubberjaw', legend=dict(TUNDRA))
    m.fill('.', 0, 0, 63, 45)
    m.ell('~', 62, 10, 12, 16, 0.1, 4)                                    # the sea, let further in
    m.ell('i', 52, 9, 10, 7.5, 0.08, 6); m.ell('i', 46, 20, 7, 4, 0.1, 2)  # the ice shelf
    m.fill('o', 8, 6, 22, 13)
    m.path(':', [(30, 45), (30, 24), (40, 14), (44, 12)], 1.3); m.path(':', [(30, 24), (15, 14)], 1.0); m.path(':', [(30, 32), (50, 32)], 0.9)
    # ---- the ship frozen in the shelf, the holes, the boats at the edge
    m.put('3', (50, 9)); m.put('7', (44, 14), (55, 14), (48, 18), (42, 6)); m.put('@', (58, 19), (60, 21)); m.put('6', (40, 18))
    # ---- the shore: blubber pots, skin lines, fish racks
    m.put('9', (36, 14), (40, 22)); m.put('D', (34, 26), (44, 27)); m.put('8', (36, 30), (46, 30)); m.put('&', (52, 26)); m.put('1', (38, 10))
    # ---- the longhouse and the sealers' camp
    m.put('L', (15, 11)); m.put('C', (20, 13)); m.put('B', (15, 14)); m.put('U', (9, 7), (21, 7)); m.put('I', (10, 12), (20, 12))
    m.put('R', (6, 20), (14, 22), (22, 20), (8, 32), (20, 34), (48, 38), (56, 34)); m.put('H', (36, 40)); m.put('6', (12, 28)); m.put('p', (26, 28))
    m.put('J', (22, 42)); m.put('j', (19, 41), (25, 41), (20, 44), (24, 44)); m.put('x', (12, 40), (8, 42)); m.put('X', (58, 42))
    # ---- the shore's rocks, pines inland
    for (x, y, c) in ((1, 1, 'A'), (12, 1, 'a'), (28, 2, 'A'), (1, 15, 'a'), (1, 27, 'A'), (2, 44, 'a'), (14, 44, 'A'), (42, 44, 'a'), (62, 44, 'A'), (62, 30, 'a')):
        m.put(c, (x, y))
    for (x, y) in ((36, 4), (44, 24), (54, 28), (32, 20)): m.put('^', (x, y))
    for (x, y) in ((40, 2), (56, 24), (34, 8)): m.put('5', (x, y))
    for (x, y) in ((6, 36), (28, 37), (52, 41), (18, 18)): m.put('z', (x, y))
    # ---- who lives here
    m.put('s', (28, 43), (32, 43), (12, 14), (18, 14), (46, 12))
    m.put('g', (38, 18), (44, 20), (52, 16), (36, 24), (42, 30), (50, 30), (26, 22), (10, 24), (18, 26), (14, 34), (26, 34), (40, 36), (52, 36))
    m.put('M', (46, 10), (30, 30), (16, 38))
    m.put('E', (30, 45))
    return m


@village
def tundra_barrows():
    """The Wraith Barrows: the old barrows of the frost kings, a ring of mounds round a cairn, where the wraith-cult camps to raise what
    lies in them. The way in is under an arch of ice; standing stones mark out the processional way to the ring, and the cult's
    longhouse stands beyond it, its fires burning blue."""
    m = Map('tundra_barrows', 64, 46, 'The Wraith Barrows', chief='f2 Wraith-Caller Sleetbone', legend=dict(TUNDRA))
    m.fill('.', 0, 0, 63, 45)
    m.ell(',', 32, 22, 13, 8, 0.05, 3); m.ell('o', 32, 22, 4, 2.4)
    m.fill('o', 24, 4, 40, 10)
    m.path(':', [(32, 45), (32, 30)], 1.4); m.path(':', [(32, 14), (32, 11)], 1.2)
    # ---- the ring of barrows round the cairn, the slabs before their doors
    for k in range(8):
        a = math.tau * k / 8 + math.pi / 8
        x, y = round(32 + math.cos(a) * 11), round(22 + math.sin(a) * 6.8)
        m.put('4', (x, y))
    m.put('0', (32, 22)); m.put('+', (27, 20), (37, 20), (28, 26), (36, 26)); m.put('I', (29, 22), (35, 22))
    # ---- the processional way, the arch of ice at the way in
    for y in range(31, 40, 3): m.put('-', (29, y)); m.put('-', (35, y))
    m.put('Q', (32, 40))
    # ---- the cult's longhouse beyond the ring
    m.put('L', (32, 8)); m.put('C', (37, 9)); m.put('B', (32, 12)); m.put('U', (25, 5), (39, 5)); m.put('I', (26, 9), (38, 9))
    # ---- the cult's camp either side
    m.put('R', (8, 12), (14, 18), (8, 28), (54, 12), (50, 18), (56, 28)); m.put('N', (16, 34), (48, 34)); m.put('6', (10, 38)); m.put('p', (52, 38))
    m.put('J', (50, 8)); m.put('j', (47, 7), (53, 7), (48, 10), (52, 10)); m.put('x', (12, 24), (52, 24)); m.put('X', (14, 42))
    m.put('Y', (20, 16), (44, 16), (20, 28), (44, 28)); m.put('&', (22, 33), (42, 33)); m.put('5', (18, 22), (46, 22))
    # ---- the snowfield round it
    for (x, y, c) in ((1, 1, 'A'), (12, 1, 'a'), (52, 2, 'A'), (62, 1, 'a'), (1, 20, 'a'), (62, 20, 'A'), (2, 44, 'A'), (14, 44, 'a'), (50, 44, 'A'), (62, 44, 'a')):
        m.put(c, (x, y))
    for (x, y) in ((6, 4), (58, 6), (4, 34), (60, 36), (24, 42), (40, 42)): m.put('^', (x, y))
    for (x, y) in ((20, 6), (44, 4), (6, 18), (58, 16), (22, 39), (42, 39)): m.put('5', (x, y))
    for (x, y) in ((26, 14), (38, 14), (10, 33), (54, 33)): m.put('z', (x, y))
    # ---- who lives here
    m.put('s', (30, 43), (34, 43), (29, 12), (35, 12))
    m.put('g', (22, 18), (42, 18), (20, 25), (44, 25), (26, 30), (38, 30), (12, 15), (52, 15), (12, 30), (52, 30), (18, 38), (46, 38))
    m.put('M', (32, 18), (10, 22), (54, 22))
    m.put('E', (32, 45))
    return m



if __name__ == '__main__':
    for k in (sys.argv[1:] or MAPS.keys()):
        m = MAPS[k](); warcamp(m); m.write()
