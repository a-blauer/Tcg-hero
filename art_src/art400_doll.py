"""1.28.0: the people of the game, modeled in the round on the clay kit (art400_clay.py): slim limbs, a big head, clear eyes. The user chose this look out of nine.

One body is posed for every picture of a sheet and dressed; the head is modeled by itself, once for each side it is seen from, and set on the neck to the whole pixel,
so that a face never swims while somebody walks. What comes out is a Pic: for every pixel what it is made of, how light it is and how near. Colors come last, so
the hero's parts can be painted in the player's own.

A picture is 32 x 40, the soles on row 37, the figure's middle on column 15 (art92_people_body.py had it between 15 and 16; the odd width gives both eyes the
same room). Views: 's' facing right, turned a little toward us; 'f' facing us; 'b' with its back to us; and since 1.29.0 the two between them: 'q' coming toward us at a slant,
to the right, and 'r' going away at a slant. The other three of the eight ways are 's', 'q' and 'r' turned round.
"""
import math, sys
import numpy as np
from art400_clay import *
from art400_clay import _near
from art92_common import PAL, luma, rgbhex

W, H, GROUND = 32, 40, 37
CX = 15.5
VIEWS = ['s', 'f', 'b', 'q', 'r']
TURN = {'s': 13, 'f': 90, 'b': -90, 'q': 50, 'r': -42}               # how far each view is turned toward us
HTURN = {'s': 24, 'f': 90, 'b': -90, 'q': 58, 'r': -40}              # the head side on looks a little toward us
SOLE = {'s': .42, 'f': .001, 'b': .001, 'q': .25, 'r': .12}          # (the soles come out level with the ground in every view)
TILT = 9
LIGHT = unit((-.42, .74, .52))
LW, LX = 48, 20.5                                                    # somebody lying down is drawn upright on a larger square, lit from what will be above, and then laid on their back
LAID = unit((.74, .42, .52))

# ==================================================================== colors
WINDOW = {6: [0, 1, 2, 3, 5], 7: [0, 2, 3, 4, 6], 8: [0, 2, 4, 5, 7]}      # the five steps of a longer ramp a part is painted in
STEPS = {'adamant': [1, 2, 3, 4, 5], 'gold': [0, 1, 2, 3, 4], 'stone_warm': [0, 1, 2, 3, 4]}
_T = {}
def tones(ramp):
    """What a part is painted in: line, shade, middle, light, highlight."""
    if ramp not in _T: r = PAL.ramp(ramp); _T[ramp] = [tuple(int(v) for v in r[min(i, len(r) - 1)][:3]) for i in STEPS.get(ramp, WINDOW.get(len(r), list(range(5))))]
    return _T[ramp]
INK = tuple(int(v) for v in PAL.col('ink', 1)[:3]); INK0 = tuple(int(v) for v in PAL.col('ink', 0)[:3])
def edges(ramp):
    """The outline round a part: its own darkest tone, and a lighter one where the light falls on it from above. A pale part has an outline mixed with ink, or it would be lost on pale ground."""
    t = tones(ramp); mix = lambda c, k: tuple(int(u * k + w * (1 - k)) for u, w in zip(c, INK)); a = t[0] if sum(t[0]) <= 230 else mix(t[0], .34); b = t[1] if sum(t[1]) <= 330 else mix(t[1], .42)
    if sum(t[0]) <= 230 and sum(t[1]) <= 330: b = tuple((u + w) // 2 for u, w in zip(t[0], t[1]))
    return [a, b]


# ==================================================================== a picture before it has colors
CUTS = (.30, .52, .90)
HOW = {'skin': dict(cuts=(.14, .34, .80)), 'hair': dict(band=1), 'beard': dict(band=1), 'metal': dict(cuts=(.34, .58, .82), gloss=.975)}
class Pic:
    """m: what each pixel is made of; t: how light (0 to 4; EDGE and LIT for the outline); z: how near; g: which part of the figure it belongs to."""
    EDGE, LIT = -1, -2
    def __init__(s, w=W, h=H): s.w, s.h = w, h; s.m = np.full((h, w), '', object); s.t = np.zeros((h, w), int); s.z = np.full((h, w), -1e9); s.g = np.full((h, w), -1); s.line = np.zeros((h, w), bool)
    def copy(s): c = Pic(s.w, s.h); c.m, c.t, c.z, c.g, c.line = s.m.copy(), s.t.copy(), s.z.copy(), s.g.copy(), s.line.copy(); return c
    @property
    def full(s): return s.m != ''
    @staticmethod
    def of(shot, how=None, grp=0, anchor=None):
        """A shot of a model, with its light and no color. how: a material's own settings: cuts, shift, lo, hi, gloss, band (hair), flat."""
        s = Pic(shot.w, shot.h); full = shot.full; names = shot.model.mats; nl = np.clip((shot.nor * shot.L).sum(2), 0, 1); sh = 1 - .55 * (1 - np.clip(shot.val['lit'], 0, 1)); ao = 1 - .70 * (1 - shot.val['ao'])
        v = (.30 + .10 * shot.nor[..., 1] + .82 * nl * sh) * ao; half = unit(shot.L + np.array([0, 0, 1.0])); spec = np.clip((shot.nor * half).sum(2), 0, 1); ny = shot.nor[..., 1]; strands = None
        for i, n in enumerate(names):
            q = full & (shot.mat == i)
            if not q.any(): continue
            o = dict(HOW.get(n, {})); o.update((how or {}).get(n, {})); vv = v
            if o.get('band'):                                                    # the shine that goes round a head of hair, and its strands
                if strands is None: strands = grain(shot, 1.3, (.7, 3.2, .7), .10)
                vv = v + np.where((ny > .44) & (ny < .64), .40, 0) - np.where(ny < .1, .10, 0) + strands
            t = np.ones((s.h, s.w), int)
            for k in o.get('cuts', CUTS): t += vv > k
            t += np.round(shot.val['ton']).astype(int) + o.get('shift', 0)
            if o.get('gloss'): t = np.where(spec > o['gloss'], 4, t)
            if o.get('rows') or o.get('scales'):                                 # mail lies in rows of rings, scales in rows that overlap: they go with the body
                yy, xx = np.mgrid[0:s.h, 0:s.w]; ax, ay = (int(math.floor(anchor[0])), int(math.floor(anchor[1]))) if anchor is not None else (0, 0); r_ = (yy - ay) % 2 == 0; t = t - ((r_ & ((xx - ax + (yy - ay) // 2) % 2 == 0)) if o.get('scales') else r_).astype(int)
            t = np.clip(t, o.get('lo', 1), o.get('hi', 4))
            if 'flat' in o: t[:] = o['flat']
            s.t[q] = t[q]; s.m[q] = n
        s.t = tidy(s.t, shot.key, full); s.z = np.where(full, shot.dep, -1e9); s.g = np.where(full, shot.grp + grp, -1); return s
    def lay(s, q, dx=0, dy=0, dz=0.0, over=False):
        """Another picture set into this one, dx to the right and dy down: whatever is nearer shows. over: all of it, whatever is behind."""
        x0, y0, x1, y1 = max(0, dx), max(0, dy), min(s.w, q.w + dx), min(s.h, q.h + dy)
        if x1 <= x0 or y1 <= y0: return s
        A = (slice(y0, y1), slice(x0, x1)); B = (slice(y0 - dy, y1 - dy), slice(x0 - dx, x1 - dx)); k = q.m[B] != ''
        if not over: k = k & (q.z[B] + dz > s.z[A])
        for a, b in ((s.m, q.m), (s.t, q.t), (s.g, q.g), (s.line, q.line)): a[A][k] = b[B][k]
        s.z[A][k] = q.z[B][k] + dz; return s
    def laid(s):
        """Turned a quarter, onto the back, the head to the left, and set into a picture of the usual size."""
        r = Pic(LW, LW); r.m, r.t, r.z, r.g, r.line = (np.rot90(a).copy() for a in (s.m, s.t, s.z, s.g, s.line))
        return Pic().lay(r, -3, GROUND - 2 - (LW - 1 - int(LX - 3.6)), 0.0, over=True)      # (the back lies on the ground)
    def put(s, x, y, mat, tone, free=False):
        """One pixel set by hand, on what is there (free: beside it as well)."""
        if 0 <= x < s.w and 0 <= y < s.h and (free or s.m[y, x] != ''): s.m[y, x] = mat; s.t[y, x] = tone; s.line[y, x] = False; s.z[y, x] = max(s.z[y, x], 0)
    def stamp(s, art, x, y, key, free=False):
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch not in '. ': s.put(x + i, y + j, *key[ch], free=free)
        return s
    def lines(s, gap=1.5, by=2):
        """A line on whatever lies behind, where one part passes in front of another."""
        f = s.full; b = np.zeros_like(f)
        for dx, dy in SIDES: b |= f & _near(f, dx, dy, False) & (_near(s.z, dx, dy, -1e9) - s.z > gap)
        b &= ~s.line; s.t[b] = np.maximum(0, s.t[b] - by); s.line |= b; return s
    def rim(s):
        """The outline: one pixel round the whole figure, in the color of what it goes round."""
        f = s.full; ring = grow(f) & ~f; out = []
        for y, x in zip(*np.nonzero(ring)):
            best = None
            for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < s.h and 0 <= xx < s.w and f[yy, xx]:
                    k = (s.LIT if dy == 1 and s.t[yy, xx] >= 3 else s.EDGE); w = (0 if k == s.EDGE else 1, 1 if s.m[yy, xx] == 'skin' else 0)      # the darker of two; the hair or the cloth before the skin
                    if best is None or w < best[0]: best = (w, 'skin' if s.m[yy, xx] in ('eye', 'lip', 'salt') else s.m[yy, xx], k)      # (the edge of a face stays the skin's where an eye comes right up to it)
            if best: out.append((y, x, best[1], best[2]))
        for y, x, m, k in out: s.m[y, x] = m; s.t[y, x] = k; s.z[y, x] = -1e8
        return s
    def image(s, ramps, blush=None):
        """With colors: ramps says which ramp of the palette each material is (a material without one is a ramp's own name). A tone can also be ('hex')."""
        a = np.zeros((s.h, s.w, 4), np.uint8)
        for y, x in zip(*np.nonzero(s.full)): a[y, x] = (*shade(ramps.get(s.m[y, x], s.m[y, x]), int(s.t[y, x])), 255)
        return Image.fromarray(a, 'RGBA')
# the blush on the cheeks of each skin
BLUSH = {'skin_1': ('cloth_pink', 4), 'skin_2': ('berry', 4), 'skin_3': ('cloth_red', 4), 'skin_hobgoblin': ('leaf_red', 4), 'skin_4': ('berry', 3), 'skin_5': ('rust', 3), 'skin_6': ('clay', 3), 'stone_warm': ('cloth_pink', 3), 'skin_goblin': ('leaf_red', 4), 'adamant': ('magic_pink', 4)}
_S = {}
def shade(ramp, t):
    k = (ramp, t)
    if k not in _S: _S[k] = tuple(int(v) for v in PAL.col(*BLUSH.get(ramp, ('berry', 4)))[:3]) if t == 5 else (tones(ramp)[min(t, 4)] if t >= 0 else edges(ramp)[0 if t == Pic.EDGE else 1])
    return _S[k]


# ==================================================================== who they are: the builds
# chest, waist, hip: half the width there. dep: half how deep the trunk is. lr, ar: how thick a leg, an arm is. leg: how high the hips are. tor: from the hips to the shoulders. hs: how large the head is
BUILDS = {
    'a':       dict(leg=10.9, tor=7.3, chest=4.0, waist=3.25, hip=2.95, dep=2.6, lr=1.60, ar=1.32, ua=3.8, fa=3.5, hand=1.22, foot=2.45, hs=1.0),
    'f':       dict(leg=10.9, tor=7.1, chest=3.35, waist=2.55, hip=3.2, dep=2.3, lr=1.48, ar=1.12, ua=3.7, fa=3.4, hand=1.08, foot=2.2, hs=1.0, fem=1, bust=1),
    'stout':   dict(leg=10.0, tor=7.6, chest=4.5, waist=4.9, hip=4.1, dep=3.4, lr=1.95, ar=1.62, ua=3.8, fa=3.4, hand=1.35, foot=2.7, hs=1.0, belly=1.3),
    'stout_f': dict(leg=10.0, tor=7.4, chest=4.0, waist=4.2, hip=4.5, dep=3.1, lr=1.85, ar=1.48, ua=3.7, fa=3.3, hand=1.22, foot=2.5, hs=1.0, fem=1, bust=1, belly=.7),
    'thin':    dict(leg=11.7, tor=7.4, chest=3.45, waist=2.6, hip=2.55, dep=2.15, lr=1.35, ar=1.12, ua=4.0, fa=3.7, hand=1.15, foot=2.4, hs=.97),
    'tall':    dict(leg=12.2, tor=7.9, chest=4.0, waist=3.2, hip=2.95, dep=2.55, lr=1.58, ar=1.32, ua=4.1, fa=3.8, hand=1.22, foot=2.5, hs=.97),
    'child':   dict(leg=6.6, tor=5.4, chest=2.85, waist=2.6, hip=2.6, dep=2.05, lr=1.35, ar=1.05, ua=2.7, fa=2.4, hand=1.0, foot=2.05, hs=.95, child=1),
}
HEAD = V(6.2, 6.15, 6.6)                                             # half how deep, how high and how wide a head is
NECK = .95


# ==================================================================== how they stand and move
def foot(ph, S, h, duty=.58, toe=16, heel=38):
    """Where a foot is in a step: ahead, how high, and how it is tipped. ph 0: the heel touches the ground ahead."""
    ph %= 1.0
    if ph < duty: u = ph / duty; return S * (1 - 2 * u), max(0.0, u - .72) * 2.4, toe * max(0.0, 1 - u * 5) - heel * max(0.0, (u - .66) / .34)
    u = (ph - duty) / (1 - duty); v = u * u * (3 - 2 * u); return -S + 2 * S * v, .7 * (1 - u) + h * math.sin(math.pi * u) ** .9, -heel * (1 - u) ** 1.4 + toe * u ** 2
def Q(feet=((.6, 0, 0), (-.6, 0, 0)), y=0.0, x=0.0, lean=0.0, twist=0.0, tip=0.0, arms=((5, 12, 9), (5, 12, 9)), head=(0, 0), nod=0, expr='', swing=0, wide=0.0, side=0.0, sit=0.0, prop=None, lie=0):
    """feet: for the right leg and the left: ahead, up, tipped. y, x: how far the hips sink and shift. lean: the trunk forward. twist: the shoulders turned. arms: for the right and
    the left: the upper arm forward, how far the elbow bends, how far it is held out. head: moved by whole pixels. nod: 1 looking down. swing: what hangs trails behind.
    sit: how high the seat is they sit on. prop: what is in their hands (art400_props.py)."""
    return dict(feet=feet, y=y, x=x, lean=lean, twist=twist, tip=tip, arms=arms, head=head, nod=nod, expr=expr, swing=swing, wide=wide, side=side, sit=sit, prop=prop, lie=lie)
def walk(i, n=12, S=5.2, h=2.8, A=28, k=1.0):
    """A step of the walk. Whole pixels up and down for the body: it sinks as a foot comes down and rises over it."""
    ph = i / n; f = [foot(ph, S, h, .56), foot(ph + .5, S, h, .56)]; c = math.cos(TAU * ph); s = math.sin(TAU * ph); down = 1 if (i % (n // 2)) < n // 4 else 0
    return Q(f, y=down, lean=4, twist=9 * c, side=-.55 * s, arms=((-A * c * k, 14 + 9 * max(0, -c), 8), (A * c * k, 14 + 9 * max(0, c), 8)), swing=1 if down else 0)
def run(i, n=8, S=7.2, h=5.2, A=56, duty=.27, lean=19, bend=82, swing=3, rise=1.3):
    """Running. Only one foot is ever on the ground, and twice in each pair of steps neither is. ph 0: the right foot comes down ahead."""
    ph = i / n; f = [foot(ph, S, h, duty, 8, 52), foot(ph + .5, S, h, duty, 8, 52)]; c = math.cos(TAU * ph); s = math.sin(TAU * ph); u = (ph * 2) % 1.0; up = rise * math.sin(math.pi * max(0.0, (u - .5) / .5)) if u > .5 else -.9 * math.sin(math.pi * u / .5)
    return Q([(x, y + max(0.0, up) * .7, a) for x, y, a in f], y=.7 - round(up), x=.2, lean=lean, twist=13 * c, side=-.4 * s, arms=((-A * c - 4, bend, 10), (A * c - 4, bend, 10)), swing=swing)
def jog(i): return run(i, S=5.9, h=3.9, A=40, duty=.33, lean=10, bend=66, swing=2, rise=1.1)
POSES = [Q(), Q(y=0, head=(0, 1), arms=((4, 16, 11), (4, 16, 11)), swing=0)] + [walk(2 * i) for i in range(6)] + [
    Q(((-5.0, 1.2, -40), (-9.0, 2.4, -62)), y=2.6, x=-3.6, lean=31, arms=((-62, 12, 12), (-52, 16, 14)), swing=3),                                          # 8 a dash: low and forward, the legs trailing
    Q(((4.4, .5, 18), (.2, 0, 0)), y=1.0, x=.8, lean=-13, arms=((52, 52, 26), (44, 60, 26)), expr='squint', swing=-1),                                # 9 hurt: flinching back
    Q(((5.0, 0, 0), (-4.2, .8, -30)), y=2.0, x=1.3, lean=14, twist=12, arms=((86, 12, 6), (-34, 28, 14)), expr='grit', swing=1),                           # 10 a blow, the right foot ahead
    Q(((-4.2, .8, -30), (5.0, 0, 0)), y=2.0, x=1.3, lean=14, twist=-8, arms=((86, 12, 6), (-34, 28, 14)), expr='grit', swing=1),                           # 11 the other
    Q(((3.0, 0, 0), (-3.4, 0, -8)), y=1.6, x=-1.0, lean=-3, twist=-10, arms=((48, 92, 12), (42, 88, 14))),                                                # 12 on guard, the weight back
    Q(((1.2, 0, 0), (-1.8, 0, -8)), y=0, lean=-4, arms=((98, 26, 32, 20), (92, 30, 34, 22))), Q(((1.2, 0, 0), (-1.8, 0, -8)), y=0, lean=-5, head=(0, 0), arms=((104, 22, 34, 24), (98, 26, 36, 26)), swing=1),      # 13, 14 a spell, the hands up
    Q(((1.0, 0, 0), (-1.0, 0, 0)), y=.6, x=.3, lean=12, nod=1, arms=((52, 36, 7), (40, 44, 7))), Q(((1.0, 0, 0), (-1.0, 0, 0)), y=.6, x=.3, lean=13, nod=1, arms=((38, 46, 7), (54, 32, 7)))]      # 15, 16 at work over a bench
SEAT = 5.3                                                          # how high a chair is; where the hips of somebody sitting are in the picture: column 15, row 32 (HIP)
HIP = (15, 32)
def sit(**k): return Q(**{**dict(feet=((4.6, 0, 0), (4.3, 0, 0)), sit=SEAT, arms=((34, 50, 5), (30, 54, 5))), **k})
MORE = [walk(2 * i + 1) for i in range(6)] + [run(i) for i in range(8)] + [Q(((.5, 0, 0), (-.5, 0, 0)), arms=((180, 0, 64, 40), (180, 0, 64, 40))), sit(), sit(arms=((52, 40, 6), (44, 50, 6)))]      # 14 cheering; 15 sitting; 16 sitting, a hand held out
COLS = 17


GROUND_ = ((4.4, 0, 0), (-1.6, .9, -58))                              # one knee on the ground
LAST = [jog(i) for i in range(8)] + [
    Q(((1.6, .6, -50), (-2.4, .8, -62)), y=5.6, x=-.6, lean=16, nod=1, arms=((14, 10, 8), (10, 12, 8)), expr='squint', swing=1),                              # 8 falling to the knees
    Q(((-1.3, 8.8, -90), (-1.3, 9.6, -90)), lie=1, arms=((-26, 24, 16), (38, 50, 10)), expr='shut'),                                                                          # 9 lying on the ground
    Q(GROUND_, y=5.0, x=-.2, lean=24, nod=1, arms=((46, 14, 6), (30, 30, 6))), Q(GROUND_, y=5.2, x=-.2, lean=27, nod=1, arms=((30, 24, 6), (46, 12, 6))),     # 10, 11 on one knee, busy with something on the ground
    Q(arms=((44, 84, 10), (4, 12, 9))), Q(arms=((34, 78, 26, 40), (30, 80, 28, 44)), head=(0, 0)),                                                              # 12 talking, a hand raised; 13 both
    Q(y=0, lean=-5, arms=((26, 96, 8), (6, 14, 10)), expr='shut', head=(0, 0)),                                                                                 # 14 laughing
    Q(arms=((-22, 78, 34, -52), (-22, 78, 34, -52))),                                                                                                           # 15 hands on the hips
    Q(arms=((178, 6, 58, 34), (4, 12, 9)))]                                                                                                                     # 16 waving
# ==================================================================== the body
# 1.29.0: an arm hangs beside the body, not before it: seen from the front or from behind the shoulders sit a little lower, farther out and on the far side of the trunk, so that
# the clothes come round in front of the arm: (ahead, up, out)
BESIDE = {'s': (0, 0, 0), 'f': (-1.1, -.35, .62), 'b': (1.1, -.35, .62), 'q': (-.5, -.2, .3), 'r': (.5, -.2, .3)}
SLEEVE = {'tunic': 'coat', 'coat': 'coat', 'robe': 'coat', 'jerkin': 'skin'}
class Doll:
    """The body of somebody in one pose, dressed, and where the head goes."""
    def __init__(d, o, q, arms=True, legs=True, view='s'):
        d.o, d.q = o, q; d.view = view; d.how = {}; d.emblem = None; d.bn = o.get('build', 'a'); B = d.B = dict(BUILDS[d.bn]); m = d.m = Model(); d.fem = bool(B.get('fem')); d.child = bool(B.get('child')); d.of = o.get('outfit', 'vest'); d.old = o.get('old', 0)
        lean = q['lean'] + (7 if d.old else 0); up = B['leg'] - q['y'] if not q['sit'] else q['sit'] + .4; d.P = V(q['x'], up, q['side']); d.R = R = rot(-lean, q['twist']); d.T = Frame(d.P, R)              # the trunk's own place: y along the spine
        d.C = d.T.p(0, B['tor'], 0); d.neck = d.C + rot(-lean * .7) @ V(.35, NECK, 0); d.H = d.neck + rot(-lean * .25) @ V(.35, HEAD[1] * B['hs'] * .84, 0)
        d.legs = m.group(); d.body = m.group(); d.feet = []
        if legs:
            for i, s in enumerate((1, -1)): d.leg(i, s)
        d.trunk(d.body, 0.0, 'coat' if d.of in ('tunic', 'dress', 'robe', 'jerkin') else 'shirt', hips='coat' if d.of in ('dress', 'robe') else 'legs')
        m.on(None); m.limb(d.body, d.C - V(0, .8, 0), d.neck + V(.2, 1.6, 0), B['ar'] * 1.06, B['ar'] * 1.0, 'skin', k=.5)
        ax, ay, az = BESIDE[view]; d.sh = [d.T.p(ax, B['tor'] - 1.35 + ay, (B['chest'] - .62 + az) * s) for s in (1, -1)]; d.hands = [None, None]
        d.fists = [None, None]                                       # (the middle of each fist)
        for i, s in enumerate((1, -1)):                              # arms: True for both, 'main' or 'off' for one of them
            if arms is True or arms == ('main', 'off')[i]: d.arm(i, s)
        d.dress()
        if q.get('prop'): import art400_props; art400_props.prop(d, q['prop'])

    def leg(d, i, s):
        m, B, q = d.m, d.B, d.q; fx, fy, ft = q['feet'][i]; hw = B['hip'] * .54; lk = 1.0 if q['sit'] or q['lie'] else B['leg'] / 10.9; fx, fy = fx * lk, fy * lk;      # (steps as long as the legs that take them)
        fy = max(fy, q['sit'] - (B['leg'] - 1.7) / 2 - 1.2) if q['sit'] else fy; hip = d.P + V(0, .2, hw * s); F = V(fx, fy, (hw + .12 + q['wide']) * s + q['side'] * .35); R = rot(ft); ank = F + R @ V(-.35, 2.1, 0); r = B['lr']
        l1 = l2 = (B['leg'] - 1.7) / 2; kn, ank = ik(hip, ank, l1, l2, (1, 0, .10 * s)); F = ank - R @ V(-.35, 2.1, 0); d.feet.append((F, kn))
        m.chain(d.legs, [hip, kn, ank], [r * 1.10, r * .98, r * .84], 'coat' if d.of in ('dress', 'robe') else 'legs', k=1.0, kin=.8); boot = 'boot'; top = lerp(ank, kn, .58 if not d.child else .42)      # (under a long skirt a knee is cloth where it shows)
        g_ = int(d.o.get('boots', 0)); fin = None
        if g_: import art400_armor as AR; boot, fin, tr, ac = AR.boots(g_); d.how[boot] = AR.how(boot); d.how[tr] = AR.how(tr); top = lerp(ank, kn, .82 if fin in ('plate', 'spike', 'wrap') else .60)
        m.limb(d.legs, F + R @ V(-.35, 1.5, 0), top, r * .92, r * (1.0 if not fin else 1.10), 'coat' if d.of in ('dress', 'robe') and not d.o.get('barelegs') else boot, k=.5, near=.4); fr = B['foot']; m.ball(d.legs, F + R @ V(fr * .42, 1.25, 0), (fr, 1.42, fr * .62), boot, k=1.0, R=R, near=.45)
        if fin:                                                      # what a grade of boots or a zone's adds: plates over the knee, a cuff, bands, fur
            u = unit(top - ank)
            if fin in ('plate', 'spike'): g = m.group(); m.ball(g, kn + V(r * .45, .1, 0), (r * .95, r * 1.05, r * 1.0), tr, near=.4); m.shade(d.legs, lerp(ank, kn, .4) + V(r, 0, 0), (r * .5, 2.4, .35), 1)
            if fin == 'spike': m.limb(m.group(), kn + V(r * .8, .3, 0), kn + V(r * 2.0, 1.9, .3 * s), .75, .2, tr, near=.4)
            if fin == 'cuff': m.limb(m.group(), top - u * .5, top + u * .35, r * 1.32, r * 1.42, tr, near=.3)
            if fin == 'fur': g = m.group(); m.limb(g, top - u * .9, top + u * .5, r * 1.45, r * 1.55, 'fur_cream' if boot != 'fur_cream' else 'snow', near=.3)
            if fin == 'wrap':
                for w in (.30, .62, .92): m.paintbox(d.legs, lerp(ank, top, w), (r * 2, .42, r * 2), tr, R=rot(math.degrees(math.atan2(-u[0], u[1])) * -1), only=boot)
        if fy < .3 and not q['lie']: m.cutbox(d.legs, F + V(0, -2.86, 0), (6, 3, 3))      # a boot stands flat

    def trunk(d, g, more, mat, low=0.0, k0=0.0, to=1.0, hips=None):
        """Hips, waist and chest, one flowing into the next. more: how much fuller than the body (cloth over it). to: how far up it goes."""
        m, B = d.m, d.B; t = B['tor']; e = B['dep']; b = B.get('belly', 0) * .9; m.on(d.T)
        m.ball(g, (0, .35 - low, 0), (e + more, 2.2 + more * .5, B['hip'] + more), hips or mat, k=k0)
        m.ball(g, (b * .55, t * .40, 0), (e * .96 + more + b * .5, 2.9, B['waist'] + more), mat, k=2.0)
        m.ball(g, (.2, t - 2.05, 0), (e * 1.02 + more, 2.65 + more * .3, B['chest'] * .95 + more), mat, k=2.2)
        if B.get('bust') and not d.child: m.ball(g, (1.35, t - 2.7, 0), (1.45 + more, 1.35, B['chest'] * .74 + more * .5), mat, k=1.5)
        m.on(None); return g

    def arm_way(d, a, bend, out, s, out2=None):
        """Which way the upper arm and the forearm go: a forward (180: up), the elbow bent by bend, held out by out (the forearm by out2, or a third of it)."""
        a, b, o = math.radians(a), math.radians(a + bend), math.radians(out); o2 = o * .35 if out2 is None else math.radians(out2)
        return d.R @ V(math.sin(a) * math.cos(o), -math.cos(a) * math.cos(o), math.sin(o) * s), d.R @ V(math.sin(b) * math.cos(o2), -math.cos(b) * math.cos(o2), math.sin(o2) * s)
    def arm(d, i, s):
        m, B = d.m, d.B; pose = d.q['arms'][i]; sh = d.sh[i]; r = B['ar']; ua, fa = B['ua'], B['fa']
        if not isinstance(pose[0], str):
            if d.view in 'fb' and pose[2] <= 14: pose = (*pose[:2], max(1, pose[2] - 6), *pose[3:])      # (with the shoulders farther out it hangs straight down)
            u, f = d.arm_way(*pose[:3], s, *pose[3:]); el = sh + u * ua; ha = el + f * fa
        else: ha = d.T.p(*pose[1]) if pose[0] == 'at' else V(pose[1]); el, ha = ik(sh, ha, ua, fa, d.R @ V(-.8, -.5, .9 * s)); f = unit(ha - el)      # ('at', a place on the trunk) or ('to', a place on the ground)
        d.hands[i] = ha; sl = SLEEVE.get(d.of, 'shirt'); g = d.body; bare = sl == 'skin'
        if d.of == 'dress': m.chain(g, [sh, lerp(sh, el, .72)], [r * 1.42, r * 1.12], 'shirt', k=1.2); m.chain(g, [lerp(sh, el, .6), el, ha], [r * .84, r * .80, r * .70], 'skin', k=.4, kin=.4)
        elif bare: m.chain(g, [sh, el, ha], [r * 1.04, r * .92, r * .76], 'skin', k=1.2, kin=.5)
        else: wr = r * (1.45 if d.of == 'robe' else .92); m.chain(g, [sh, el, lerp(el, ha, .94)], [r * 1.06, r * .98, wr], sl, k=1.3, kin=.5)
        h = B['hand']; d.fists[i] = ha + f * h * .55; m.ball(g, ha + f * h * .55, (h, h, h * .94), 'glove' if d.o.get('gloves') else 'skin', k=.2, near=.25)

    # ---------------------------------------------------------------- what they wear
    def shell(d, more, mat, low=0.0): return d.trunk(d.m.group(), more, mat, low)
    def belt(d, mat='belt', y=1.35, h=.52, buckle='trim', more=.32):
        m, B = d.m, d.B; m.on(d.T); g = m.group(); b = B.get('belly', 0); m.cone(g, (b * .25, y, 0), h, 1, 1, mat, sx=B['dep'] + more + b * .4, sz=(B['hip'] * .5 + B['waist'] * .5) + more + .12, r=.15, near=.25)
        if buckle: m.box(g, (B['dep'] + more + b * .62 + .15, y, 0), (.4, h * 1.05, .62), buckle, r=.1, near=.5)
        m.on(None)
    def skirt(d, mat, top, long, flare, hem=None, folds=6, open_=0.0, back=False, deep=None):
        """What hangs from the waist: long is how far down it goes, by the share of the way to the ground. It swings with the legs."""
        m, B, q = d.m, d.B, d.q; g = m.group()
        if q['sit'] or q['lie']:                                     # sitting: the cloth lies over the lap and hangs from the knees
            kn = [f[1] for f in d.feet]; w = B['hip'] + .35; k0 = (kn[0] + kn[1]) / 2; lo = max(1.0, k0[1] - max(0.0, long - .35) * 8.5) if not q['lie'] else k0[1] - .6
            for s in (1, -1): m.limb(g, d.P + V(-.4, .5, w * .45 * s), k0 + V(.3, .4, w * .42 * s), 2.3, 1.95, mat, k=1.2)
            if long > .4: [m.limb(g, k0 + V(.5, 0, z), V(k0[0] + .7, lo, z * 1.15), 1.7, 1.5, mat, k=1.2) for z in (-w * .55, 0, w * .55)]
            if hem and long > .4: m.paintbox(g, (0, lo - 1.0, 0), (30, .7, 30), hem)
            if open_: m.cutbox(g, d.P + V(4, 1.5, 0), (9, 1.6, .5))
            d.sk = g; return g
        y0 = d.P[1] + top; y1 = d.P[1] * (1 - long); w = B['hip'] + .5; e = B['dep'] + .5; sw = -.35 * q['swing'] * (1 if long < .5 else 1.5); fx = [f[0][0] for f in d.feet] or [0, 0]; mid = (max(fx) + min(fx)) / 2; half = max(0.0, (max(fx) - min(fx)) / 2 - .6)
        c0 = V(d.P[0], y0, d.P[2]); c1 = V(lerp(d.P[0], mid + .5, long * .9) + sw * .6, y1, d.P[2] * .6); r1x = e + (flare if deep is None else deep) * .8 + half * long * (.95 if long > .5 else .7); r1z = w + flare
        for t0, t1 in ((0, .5), (.5, 1)):
            a, b = lerp(c0, c1, t0), lerp(c0, c1, t1); ra, rb = (lerp((e, w), (r1x, r1z), t0 ** .85), lerp((e, w), (r1x, r1z), t1 ** .85)); m.cone(g, (a + b) / 2, (a[1] - b[1]) / 2 + .25, 1.0, ra[1] / rb[1], mat, k=.5 if t0 else 0, sx=rb[0], sz=rb[1], r=.3)
        for i in range(folds):
            a = TAU * (i + .5) / folds; c, s = math.cos(a), math.sin(a)
            if back and c > .3: continue
            m.limb(g, c0 + V(c * e * .7, -.6, s * w * .7), c1 + V(c * r1x * .97, .4, s * r1z * .97), .4, .85, mat, k=.9)
        if open_: m.cutbox(g, (d.P[0] + 6.2, (y0 + y1) / 2, d.P[2]), (6, 20, open_))
        if hem: m.paintbox(g, (0, y1 + .3, 0), (14, .72, 14), hem)
        d.sk = g; return g
    def dress(d):
        m, B, of, o = d.m, d.B, d.of, d.o; t = B['tor']; ch = B['chest']; e = B['dep']; k = .72 if d.child else 1.0
        if of.startswith('a') and of[1:].isdigit(): import art400_armor; art400_armor.body(d, int(of[1:]))
        elif of == 'vest':
            g = d.shell(.42, 'coat', .2); m.on(d.T); m.cutbox(g, (4.4, t - 3.2, 0), (4.0, 8, .95 * k)); m.cut(g, (1.4, t + .1, 0), (2.2, 2.2, 1.9 * k)); m.cutbox(g, (0, -8.3, 0), (9, 10, 9))
            for s in (1, -1): m.cut(g, (0, t - 1.3, (ch + .95) * s), (2.4, 3.0, 1.35))
            m.on(None); d.belt()
        elif of == 'tunic':
            d.shell(.30, 'coat'); d.skirt('coat', 1.4, .34 if not d.child else .40, 1.05, 'trim'); d.belt(y=1.75, more=.62); m.on(d.T); m.paint(None, (e + .3, t - .4, 0), (1.6, 1.5, 1.15), 'shirt', only='coat'); m.on(None)
        elif of == 'coat':
            g = d.shell(.40, 'coat'); m.on(d.T); m.cutbox(g, (4.6, t - 3.6, 0), (4.0, 9, .8 * k)); m.cut(g, (1.5, t + .1, 0), (2.2, 2.0, 1.7 * k)); m.on(None); d.belt(more=.20); g = d.skirt('coat', 1.9, .66 if not d.child else .60, 1.3, None, 6, open_=1.0)
            m.on(d.T)
            for s in (1, -1): m.limb(m.group(), (.4, t + .15, 1.5 * s * k), (e + .75, t - 3.3, 1.35 * s * k), .75, .42, 'coat', near=.2, tone=1)
            m.on(None)
        elif of == 'dress':
            g = d.shell(.22, 'coat'); m.on(d.T); m.cut(g, (e + .3, t + .1, 0), (2.0, 1.7, 1.7 * k)); m.on(None); d.skirt('coat', 1.7, .74, 2.2 if not d.child else 1.7, 'shirt', 7); d.belt('shirt', 1.75, .5, None, .28)
        elif of == 'apron':
            d.belt(more=.15); f = B['dep']; g = m.group(); b = B.get('belly', 0); m.on(d.T); m.box(g, (f + .35 + b * .75, t - 3.5, 0), (.45, 2.0, 1.75 * k), 'coat', r=.25, near=.3)
            for s in (1, -1): m.limb(m.group(), (f + .3 + b * .3, t - 1.6, 1.5 * s * k), (.2, t + .15, 1.9 * s * k), .42, .42, 'coat', near=.3)
            m.on(None); g = d.skirt('coat', 1.9, .62 if not d.child else .56, .75, None, 0); m.cutbox(g, (d.P[0] - 4.1, 6, 0), (4.6, 30, 30)); d.pocket = 1
        elif of == 'robe':
            d.shell(.45, 'coat'); d.skirt('coat', 1.8, .90, 1.15, 'trim', 6); d.belt('trim', 1.5, .5, None, .5); m.on(d.T); m.paintlimb(None, (e, t + .4, 0), (e + 1.2, t - 5, 0), .62, .62, 'trim', only='coat'); m.on(None)
        elif of == 'jerkin':
            g = d.shell(.42, 'coat'); d.skirt('coat', 1.4, .20, .55, None, 0); d.belt(y=1.75, more=.62); m.on(d.T); m.cut(g, (e + .4, t, 0), (1.7, 1.9, 1.15)); m.on(None)
        n = o.get('neck')
        if n == 'scarf' and of not in ('dress', 'robe'): d.scarf()
        elif n == 'collar' and of != 'robe':
            m.on(d.T)
            for s in (1, -1): m.limb(m.group(), (1.0, t + .55, 1.35 * s), (e + .55, t - .75, .72 * s), .72, .45, 'shirt', near=.35, tone=1)
            m.on(None)
        elif n == 'fur': g = m.group(); m.on(d.T); m.ring(g, (0, t - .15, 0), 2.1, ch - .5, 1.35, 'fur_cream', near=.2); m.on(None)
        d.extras(o.get('named') or {})
        if o.get('mask'): m.on(d.T); g = m.group(); m.ball(g, (e + 1.0, t - 2.6, 0), (.9, 1.2, 1.7), 'cloth_teal', near=.3); [m.ball(m.group(), (e + 1.1, t - 3.1, 1.6 * s), (.7, .8, .8), 'iron', near=.4) for s in (1, -1)]; m.on(None)
        if o.get('rope'):
            for i in range(9): u = i / 8; w = math.sqrt(max(0, 1 - ((u - .5) * 1.7) ** 2)); d.wrap(u, .62, 'straw')
        if o.get('deck'): m.on(d.T); g = m.group(); m.box(g, (-.7, .35, -(B['hip'] + .95)), (1.35, 1.15, .72), 'cloth_purple', r=.2, near=.35); m.on(None)
    def wrap(d, u, r, mat, back=False, side=1):
        """A point on a strap across the chest, from one shoulder (u 0) to the other hip (1), and its fellow behind."""
        m, B = d.m, d.B; m.on(d.T); t = B['tor']; z = lerp(B['chest'] * .72, -B['hip'] * .95, u) * side; y = lerp(t - .3, 1.2, u); wide = lerp(B['chest'], B['hip'], u) + .6; x = B['dep'] * math.sqrt(max(0.0, 1 - (z / wide) ** 2)) + .75
        g = getattr(d, 'st', None)
        if g is None or getattr(d, 'st_mat', '') != mat: g = d.st = m.group(); d.st_mat = mat
        for f in (1, -1): m.ball(g, (x * f, y, z), (r * .8, r * 1.15, r * 1.15), mat, k=.5, near=.2)
        m.on(None)
    def extras(d, n):
        """What is somebody's own, on the body."""
        m, B = d.m, d.B; t, ch, e = B['tor'], B['chest'], B['dep']
        if n.get('stripes'):
            m.on(d.T)
            for y in (1.9, 3.7, 5.5): m.paintbox(None, (0, y, 0), (9, .44, 9), n['stripes'], only='coat')
            m.on(None)
        if n.get('sash'):
            for i in range(10): d.wrap(i / 9, .62, n['sash'])
        if n.get('shawl'):
            m.on(d.T); g = m.group(); m.cone(g, (0, t - 1.35, 0), 1.75, 1.0, .62, n['shawl'], sx=e + 1.5, sz=ch + 1.25, r=.7); m.cut(g, (1.2, t + .6, 0), (2.0, 1.5, 1.5)); m.paintbox(g, (0, t - 3.05, 0), (12, .5, 12), n.get('fringe', n['shawl'])); m.ball(m.group(), (e + 1.2, t - 1.2, 0), (.5, .7, .7), 'gold', near=.5); m.on(None)
        if n.get('plate'):
            m.on(d.T); g = d.shell(.55, 'steel'); m.on(d.T); m.cutbox(g, (0, -7.4, 0), (9, 9.4, 9)); m.cut(g, (1.4, t + .2, 0), (2.0, 1.5, 1.7)); sh = V(0, t - .8, ch * .95); m.ball(m.group(), sh, (1.9, 1.5, 1.7), 'steel', near=.1); c = m.group()
            for a in (100, 140, 180, 220): z, x = math.sin(math.radians(a)), math.cos(math.radians(a)); m.limb(c, (x * e * .8, t - .5, -ch * .35 - abs(z) * ch * .6), (x * (e + 1.4) - .3, -2.6, -ch * .5 - abs(z) * (ch * .75)), .9, 1.25, 'cloth_red', k=1.4)
            m.limb(c, (e * .5, t - .2, -ch * .7), (-e * .4, t - .2, -ch * .95), 1.0, 1.1, 'cloth_red', k=1.2); m.on(None)
        if n.get('epaulettes'):
            m.on(d.T)
            for s in (1, -1): g = m.group(); m.ball(g, (0, t - .55, (ch + .15) * s), (1.5, .75, 1.35), 'gold', near=.4); m.ball(g, (0, t - 1.4, (ch + .75) * s), (1.2, .8, .6), 'gold', k=.4, near=.3)
            m.on(None)
        if n.get('medal'): m.on(d.T); m.ball(m.group(), (e + .7, t - 3.0, -1.5), (.5, .75, .75), 'gold', near=.6); m.ball(m.group(), (e + .7, t - 2.0, -1.5), (.4, .55, .55), 'cloth_red', near=.6); m.on(None)
    def scarf(d, mat='scarf'):
        m, B = d.m, d.B; k = .85 if d.child else 1.0; g = m.group(); m.on(d.T); c = V(.3, B['tor'] + .35, 0); m.ring(g, c, 2.0 * k, 2.3 * k, .92 * k, mat, R=rot(-8, 0, 4), near=.1); m.ring(g, c + V(.05, .75, 0), 1.75 * k, 2.0 * k, .8 * k, mat, k=.4, R=rot(-6))
        a = c + V(2.25 * k, -.4, -.85 * k); s = d.q['swing']; m.ball(g, a, .95 * k, mat, k=.3); m.chain(g, [a, a + V(.55, -1.9 * k, -.4), a + V(.35 - .3 * max(0, s), -3.7 * k, -.7)], [.80 * k, .92 * k, .74 * k], mat, k=.3); m.on(None)

    def shot(d, view, w=W, h=H):
        if d.q['lie']: return d.m.look(LW, LW, turn=TURN['s'], tilt=0, cx=LX, foot=GROUND + 1, ss=4, light=LAID)      # (drawn upright and turned over by Pic.laid)
        return d.m.look(w, h, turn=TURN[view], tilt=TILT, cx=CX, foot=GROUND + 1 - SOLE[view], ss=4, light=LIGHT)


# ==================================================================== the whole figure
def figure(o, view, q, parts=None, marks=True):
    """Somebody, in one pose, from one side: a Pic. parts: what of the head is drawn (the hero's layers leave some out)."""
    import art400_heads as HD
    if q['lie']: view = 's'
    d = Doll(o, q, arms=o.get('arms', True), view=view); sh = d.shot(view); p = Pic.of(sh, d.how, anchor=sh.at(d.T.p(0, 0, 0)))
    if marks: trimmings(p, d, sh, view)
    if not o.get('headless'): dx, dy, z = head_at(sh, d, view, q); p.lay(HD.head(o, view, q, parts), dx, dy, z)
    p.lines()
    if q['lie']: p = p.laid()
    return p.rim() if o.get('rim', True) else p
def head_at(sh, d, v, q):
    """Where the head's picture goes: whole pixels across and down, and how near."""
    import art400_heads as HD
    x, y, z = sh.at(d.H); return int(math.floor(x - HD.AT[0] + .5)) + (q['head'][0] if v in 'sqr' else 0), int(math.floor(y - HD.AT[1] + .5)) + q['head'][1], z
def trimmings(p, d, sh, view):
    """What is set on the clothes pixel by pixel: buttons, a buckle, lacing."""
    if not d.q['lie']: p.m[GROUND + 1:] = ''; p.z[GROUND + 1:] = -1e9      # nobody stands lower than the ground
    def at(x, y, z): c = sh.at(d.T.p(x, y, z)); return int(math.floor(c[0])), int(math.floor(c[1]))
    if d.emblem: import art400_armor; art400_armor.emblem(p, d, sh, view)
    if view in 'fq' and d.of == 'apron':
        x, y = at(d.B['dep'] + 1, -1.2, 0)
        for i in (-1, 0, 1) if view == 'f' else (0, 1): p.put(x + i, y, 'coat', 3); p.put(x + i, y + 1, 'coat', 1)
SETS = (POSES, MORE, LAST)
ALL = [(v, q) for P_ in SETS for v in 'sfb' for q in P_] + [(v, q) for P_ in SETS for v in 'qr' for q in P_]      # every picture of a sheet: fifteen rows of seventeen (1.29.0: the last six are the two slants)
ROWS = 15
def sheet_of(o, parts=None): L = [figure(o, v, q, parts) for v, q in ALL]; return [L[i:i + COLS] for i in range(0, len(L), COLS)]
def shoulders(build):
    """Where the two arms hang from in every picture, for the arms the game draws: [row][column] = [main x, y, other x, y]: x the left pixel of an arm two pixels wide from the
    figure's middle (the line between columns 15 and 16), y from the row of the soles."""
    out = []
    for v, q in ALL:
        d = Doll(dict(build=build, outfit='vest'), q, arms=False, legs=False, view=v); M = rx(math.radians(TILT)) @ ry(math.radians(TURN[v])); r = []
        if q['lie']: out.append([-4, -3, -4, -3]); continue           # (nobody holds anything lying down)
        for p in d.sh: c = M @ p; r += [int(math.floor(c[0] + CX - .5)) - 16, int(math.floor(GROUND + 1 - SOLE[v] - c[1] - .2)) - GROUND]
        out.append(r)
    return [out[i:i + COLS] for i in range(0, len(out), COLS)]
def fists(build):
    """Where the two fists are in every picture, for what is carried in them: [row][column] = [main x, y, other x, y]: the pixel in the middle of a fist, counted as in shoulders()."""
    out = []
    for v, q in ALL:
        if q['lie']: out.append([-4, -3, -4, -3]); continue
        d = Doll(dict(build=build, outfit='vest'), q, legs=False, view=v); M = rx(math.radians(TILT)) @ ry(math.radians(TURN[v])); r = []
        for p in d.fists: c = M @ p; r += [int(math.floor(c[0] + CX)) - 16, int(math.floor(GROUND + 1 - SOLE[v] - c[1])) - GROUND]
        out.append(r)
    return [out[i:i + COLS] for i in range(0, len(out), COLS)]
def paste(rows, ramps):
    """Pics in rows, colored, as one sheet."""
    out = Image.new('RGBA', (W * max(len(r) for r in rows), H * len(rows)))
    for j, r in enumerate(rows):
        for i, p in enumerate(r): out.paste(p.image(ramps), (i * W, j * H))
    return out
