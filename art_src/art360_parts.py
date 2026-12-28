"""1.25.0: what everybody seen up close is put together from: hair, hats, beards, clothes and what is worn with them, painted with the tools of
art350_rivals.py (parts laid one over another, each lit from the top left, with a dark rim of its own). art360_faces.py says who has what.

Every part is a function of the picture b and of F, who is being painted:
  F.sk F.hr       the ramps of the skin and the hair            F.w      half the width of the head (30 is usual)
  F.s             which side the hair is parted on (1 or -1)    F.v      a number from 0 to 5 that picks one of several ways to do the same thing
  F.rnd           their own dice                                F.fem F.old F.kid
Points are given from the middle of the face: x across, for a head of w 30; y down from the top of the picture.
"""
import math
import numpy as np
import art350_rivals as A
from art350_rivals import CX, FH, spl, poly, oval, box, stroke, grow, shrink, lock, braid, fur, neck, folds

HAIR, HATS, BEARDS, OUTFITS, NECKS = {}, {}, {}, {}, {}


def reg(table, *names):
    def f(fn):
        for n in names: table[n] = fn
        return fn
    return f


def M(F, pts, s=None):
    """Points given from the middle of the face, for a head of w 30, put where they belong on this one."""
    k = F.w / 30; s = F.s if s is None else s
    return [(CX + s * x * k, y) for x, y in pts]


def P(F, b, pts, ramp, s=None, smooth=True, **kw): return b.part(poly(M(F, pts, s), smooth), ramp, **kw)


def flow(F, b, clip, qs, d=-1, w=1.4, w1=.7, s=None):
    """The way hair or cloth runs: darker lines (d -1) and lighter ones (1), kept inside one mass."""
    for q in qs: b.line(M(F, q, s), d, w, w1, clip=clip)


def L(F, b, pts, w0, w1=2.0, s=None, ramp=None, shine=True): return lock(b, M(F, pts, s), ramp or F.hr, w0, w1, shine)


SKULL = [(-30, 74), (-31, 57), (-25, 43), (-10, 35), (9, 35), (25, 43), (31, 57), (30, 74)]


def cap(F, b, inner, out=0.0, top=0.0, amb=.33, s=None, ramp=None):
    """Hair lying on the skull: out how far it stands off it at the sides, top how high above it; inner the line where the face begins, from right to left."""
    o = [(x + (out if x > 0 else -out) * min(1, abs(x) / 25), y - top * max(0, 1 - abs(x) / 34)) for x, y in SKULL]
    return P(F, b, o + inner, ramp or F.hr, s, c=(CX - 10, 46 - top * .5), r=(F.w + 16 + out, 44 + top), amb=amb)


def crown(F, b, y=47, amb=.42):
    """The top of the head laid over the roots of a fringe, so that it grows out of the crown and not out of a row of knobs."""
    m = P(F, b, [(-29, y + 3), (-25, 43), (-10, 33), (9, 33), (25, 43), (29, y + 3), (16, y), (0, y - 2), (-16, y)], F.hr, c=(CX - 9, 44), r=(F.w + 12, 34), amb=amb, rim=False)
    q = [(x, yy) for x, yy in ((-24, y + 2), (-12, y), (0, y - 1), (12, y), (24, y + 2))]; flow(F, b, m, [[(x, yy), (x * .75, 40), (x * .4, 34)] for x, yy in q], -1, 1.3, .7); flow(F, b, m, [[(x - 5, yy), (x * .75 - 4, 41), (x * .4 - 2, 36)] for x, yy in q[1:4]], 1, 1.5, .7)
    b.tone(m & ~shrink(b.r >= 0), -9)


# ==================================================================== hair. when: 'back' behind everything, 'mid' over the clothes and behind the head, 'front' on the head
@reg(HAIR, 'short', 'sidepart')
def h_short(F, b, when):
    if when != 'front': return
    c = cap(F, b, [(28, 84), (26, 70), (19, 60), (6, 55), (-9, 55), (-20, 60), (-26, 70), (-28, 84)], 1.5, 2)
    if F.v % 3 == 0:                                                   # combed over from the side
        L(F, b, [(-13, 38), (-21, 46), (-28, 63)], 14, 4); L(F, b, [(22, 42), (30, 54), (29, 71)], 12, 3)
        L(F, b, [(-14, 37), (8, 40), (27, 60)], 17, 4); L(F, b, [(-14, 38), (2, 45), (16, 62)], 15, 3); L(F, b, [(-15, 39), (-7, 48), (2, 62)], 12, 3)
    elif F.v % 3 == 1:                                                 # a straight fringe, cut short
        for x in (-22, -11, 1, 13, 23): L(F, b, [(x * .75, 42), (x * .96, 49), (x * 1.0 + 1, 62 - abs(x) * .06)], 14, 5)
        L(F, b, [(-23, 43), (-30, 55), (-29, 74)], 10, 3); L(F, b, [(23, 43), (30, 55), (29, 74)], 10, 3); crown(F, b, 45)
    else:                                                              # brushed up off the brow
        L(F, b, [(-24, 60), (-29, 48), (-22, 36)], 13, 4); L(F, b, [(26, 60), (31, 48), (26, 36)], 12, 4)
        for x0, x1, y1 in ((-16, -14, 30), (-6, -1, 27), (5, 11, 28), (16, 21, 32)): L(F, b, [(x0, 59), (x0 - 2, 45), (x1, y1)], 15, 5)
    flow(F, b, c, [[(-24, 50), (-27, 60), (-27, 74)], [(24, 50), (28, 62), (27, 76)]])


@reg(HAIR, 'crew', 'buzz', 'flattop')
def h_crew(F, b, when):
    if when != 'front': return
    t = 5 if F.hair == 'flattop' else 0
    c = cap(F, b, [(28, 82), (27, 66), (21, 58), (8, 54), (-8, 54), (-21, 58), (-27, 66), (-28, 82)], 0, t, .30)
    r = np.random.RandomState(F.v + 5)
    for _ in range(70):
        x, y = r.uniform(-28, 28), r.uniform(34 - t, 78); q = M(F, [(x, y), (x + r.uniform(-1.5, 1.5), y + r.uniform(2, 4))]); b.line(q, -1 if r.rand() < .6 else 1, 1.1, .6, clip=c)
    if F.hair == 'flattop': P(F, b, [(-26, 50), (-27, 32), (-14, 27), (12, 27), (26, 32), (26, 50), (12, 44), (-12, 44)], F.hr, amb=.38)


@reg(HAIR, 'messy', 'tousled', 'spiky', 'shaggy')
def h_messy(F, b, when):
    if when != 'front': return
    up = {0: ((-34, 60, -39, 54), (-31, 48, -38, 36), (-22, 39, -27, 25), (-10, 34, -14, 20), (4, 33, 4, 18), (16, 36, 24, 24), (27, 43, 36, 34), (32, 56, 39, 51)),
          1: ((-33, 60, -38, 60), (-30, 48, -39, 44), (-23, 38, -32, 29), (-11, 33, -19, 21), (2, 32, -4, 18), (14, 34, 13, 20), (25, 40, 30, 28), (31, 50, 39, 42), (33, 62, 39, 60))}[F.v % 2]
    if F.hair == 'spiky': up = [(x0, y0, x1 * 1.14, y1 - 8) for x0, y0, x1, y1 in up]
    else: up = [(x0, y0, x0 + (x1 - x0) * .62 + (1.5 if i % 2 else -1), y0 + (y1 - y0) * .60 - (0 if i % 2 else 1.5)) for i, (x0, y0, x1, y1) in enumerate(up)]      # tousled, not a crown of thorns
    c = cap(F, b, [(28, 84), (26, 70), (18, 61), (4, 58), (-9, 58), (-20, 61), (-26, 70), (-28, 84)], 2, 3)
    for i, (x0, y0, x1, y1) in enumerate(up): L(F, b, [(x0 * .62, y0 + 10), (x0 * .96 + (2 if i % 2 else -1), (y0 + y1) / 2 + 3), (x1, y1)], 19, 3 if F.hair == 'spiky' else 5.5)
    L(F, b, [(26, 48), (32, 62), (28, 80)], 11, 2); L(F, b, [(-26, 48), (-33, 62), (-29, 80)], 11, 2)
    for q, w in (([(14, 38), (20, 50), (25, 66)], 13), ([(-14, 38), (-20, 50), (-26, 65)], 13), ([(6, 36), (10, 50), (13, 65)], 14), ([(-8, 36), (-8, 50), (-14, 64)], 14), ([(-2, 35), (3, 50), (0, 66)], 13)): L(F, b, q, w, 2)
    for q in ([(-18, 26), (-12, 36), (-8, 48)], [(20, 26), (16, 36), (12, 46)]): flow(F, b, b.on(F.hr), [q])


@reg(HAIR, 'crest', 'undercut', 'topknot')
def h_crest(F, b, when):
    if when != 'front': return
    c = P(F, b, SKULL + [(28, 82), (27, 66), (21, 57), (8, 53), (-8, 53), (-21, 57), (-27, 66), (-28, 82)], F.sk, c=(CX - 10, 46), r=(F.w + 14, 42), amb=.30, rim=False)
    b.flat(c & ((A.XX.astype(int) + A.YY.astype(int)) % 2 == 0), F.hr, 1); b.flat(c & ~shrink(c), F.hr, 0)      # shaved at the sides: a stubble of it
    if F.hair == 'topknot':
        t = P(F, b, [(-20, 58), (-22, 44), (-10, 34), (9, 34), (22, 44), (20, 58), (0, 53)], F.hr, c=(CX - 6, 40), r=(32, 26), amb=.34); flow(F, b, t, [[(-15, 54), (-10, 42), (-2, 34)], [(-5, 53), (-3, 42), (0, 34)], [(6, 53), (4, 42), (1, 34)], [(15, 54), (11, 42), (3, 34)]])
        m = b.part(oval(CX, 21, 12, 12.4), F.hr, (CX - 4, 15), (16, 17), amb=.34); flow(F, b, m, [[(-7, 28), (-8, 17), (1, 11)], [(-2, 30), (-3, 20), (5, 14)], [(4, 30), (4, 22), (9, 18)]], -1, 1.5, .7); flow(F, b, m, [[(-5, 26), (-5, 18), (2, 14)]], 1, 1.6, .7); b.part(oval(CX, 33, 8, 3.4), F.trim, amb=.44); return
    if F.hair == 'undercut' or F.v % 3 == 2:                           # long on top, laid over to one side
        for q, w in (([(-14, 40), (14, 34), (36, 52)], 18), ([(-16, 44), (10, 42), (32, 64)], 17), ([(-18, 48), (0, 48), (18, 64)], 15), ([(-20, 50), (-10, 52), (2, 64)], 12)): L(F, b, q, w, 3)
        return
    for q, w in (([(9, 54), (17, 36), (27, 24)], 16), ([(-9, 54), (-16, 36), (-22, 22)], 16), ([(5, 55), (11, 32), (17, 13)], 17), ([(-6, 55), (-9, 32), (-9, 11)], 17), ([(0, 57), (2, 36), (4, 8)], 18), ([(-3, 60), (-5, 46), (-3, 30)], 13), ([(5, 61), (7, 48), (11, 32)], 12)): L(F, b, q, w, 2)


@reg(HAIR, 'swept', 'quiff')
def h_swept(F, b, when):
    if when != 'front': return
    c = cap(F, b, [(28, 85), (27, 70), (21, 60), (6, 56), (-10, 57), (-21, 62), (-27, 71), (-28, 85)], 1.5, 3)
    L(F, b, [(-22, 46), (-31, 56), (-29, 78)], 12, 3); L(F, b, [(24, 48), (32, 60), (29, 82)], 12, 3)
    if F.hair == 'quiff' or F.v % 3 == 0:                              # up off the brow in one wave
        for q, w in (([(24, 58), (30, 40), (18, 26)], 15), ([(14, 58), (18, 38), (6, 22)], 17), ([(2, 58), (4, 38), (-8, 22)], 18), ([(-10, 59), (-10, 42), (-22, 28)], 17), ([(-19, 61), (-22, 48), (-31, 40)], 13)): L(F, b, q, w, 4)
    elif F.v % 3 == 1:                                                 # a swoop across the brow, over one eye
        for q, w in (([(-12, 34), (18, 32), (36, 54)], 17), ([(-14, 36), (12, 40), (31, 68)], 18), ([(-16, 38), (4, 46), (24, 72)], 17), ([(-17, 40), (-4, 52), (12, 68)], 15), ([(-18, 42), (-12, 54), (-2, 65)], 12)): L(F, b, q, w, 3)
    else:                                                              # back from the brow, one lock loose
        for q, w in (([(-20, 60), (-26, 44), (-14, 32)], 14), ([(-10, 58), (-12, 42), (0, 30)], 15), ([(1, 57), (2, 42), (12, 30)], 16), ([(12, 57), (16, 44), (24, 36)], 15), ([(21, 60), (27, 50), (32, 48)], 13), ([(2, 40), (14, 50), (12, 68)], 8)): L(F, b, q, w, 3)


@reg(HAIR, 'slick', 'receding')
def h_slick(F, b, when):
    if when != 'front': return
    rec = F.hair == 'receding'
    c = cap(F, b, [(28, 84), (27, 68), (22, 55), (13, 47 if rec else 51), (0, 50 if rec else 57), (-13, 47 if rec else 51), (-22, 55), (-27, 68), (-28, 84)], 1.0, 1, .36)
    flow(F, b, c, [[(-22, 58), (-22, 46), (-13, 37)], [(-12, 51), (-13, 43), (-6, 35)], [(-4, 55), (-5, 45), (-1, 34)], [(4, 55), (5, 45), (5, 34)], [(12, 51), (14, 43), (10, 35)], [(22, 58), (23, 46), (17, 37)], [(-27, 74), (-29, 58), (-25, 46)], [(27, 74), (29, 58), (25, 46)]], -1, 1.5, .8)
    flow(F, b, c, [[(-17, 54), (-18, 45), (-10, 36)], [(-8, 52), (-8, 44), (-3, 36)], [(8, 52), (9, 44), (7, 36)]], 1, 1.8, .8)


def curl(F, b, x, y, r, turn=0.0):
    """One curl: a coil, its light on the shoulder of it, the dark in its eye."""
    m = b.part(oval(x, y, r, r * .9, turn), F.hr, (x - 2, y - 3), (r * 1.35, r * 1.3), amb=.30); s_ = 1 if turn >= 0 else -1
    q = [(x + s_ * r * k * math.cos(a), y + r * k * .86 * math.sin(a)) for a, k in ((3.5, .74), (4.6, .72), (5.7, .66), (6.8, .56), (7.9, .42), (9.0, .26))]
    b.line(q, -1, 1.7, .9, clip=m); b.line([(x + s_ * r * .86 * math.cos(a), y + r * .78 * math.sin(a)) for a in (3.6, 4.3, 5.0)], 1, 1.5, .8, clip=shrink(m)); b.line([(x + s_ * r * .42 * math.cos(a), y + r * .4 * math.sin(a)) for a in (4.4, 5.6, 6.6)], 1, 1.1, .7, clip=m)


@reg(HAIR, 'curly')
def h_curly(F, b, when):
    if when == 'mid' or (when == 'back' and not (F.fem or F.v % 2)): return
    r = np.random.RandomState(F.v + 3); j = lambda q=1.6: r.uniform(-q, q); K = F.w / 30
    if when == 'back':
        for x, y, q in ((-38, 60, 11), (38, 58, 11), (-41, 76, 12), (41, 75, 11), (-39, 92, 11), (39, 91, 12), (-31, 105, 10), (32, 106, 9.5), (-22, 108, 8), (23, 108, 8)): curl(F, b, CX + (x + j()) * K, y + j(), q + j(1), r.choice((-.4, .4)))
        return
    for a in range(-198, 20, 24): curl(F, b, CX + (34 + j()) * math.cos(math.radians(a)) * K, 60 + (31 + j()) * math.sin(math.radians(a)), 12 + j(1.8), r.choice((-.5, .5)))
    for a in range(-172, -5, 32): curl(F, b, CX + (21 + j()) * math.cos(math.radians(a)) * K, 56 + (18 + j()) * math.sin(math.radians(a)), 11 + j(1.6), r.choice((-.5, .5)))
    for x, y, q in ((-31, 75, 8), (31, 74, 8.6), (-24, 61, 9), (24, 62, 8), (-13, 55, 9), (12, 57, 9.6), (-1, 53, 8.4)): curl(F, b, CX + (x + j()) * K, y + j(), q + j(1.2), r.choice((-.5, .5)))


@reg(HAIR, 'afro')
def h_afro(F, b, when):
    r = np.random.RandomState(F.v + 11); K = F.w / 30
    if when == 'mid': return
    if when == 'back':
        m = oval(CX, 58, 45 * K, 43)
        for a in range(-215, 36, 9): d = r.uniform(.97, 1.05); m |= oval(CX + 44 * K * d * math.cos(math.radians(a)), 58 + 42 * d * math.sin(math.radians(a)), r.uniform(4.5, 7), r.uniform(4.5, 7))
        b.part(m, F.hr, (CX - 14, 38), (66, 64), amb=.28); return
    m = poly(M(F, [(-38, 78), (-42, 54), (-30, 30), (-10, 20), (12, 20), (32, 32), (42, 54), (38, 78), (31, 84), (27, 67), (18, 58), (0, 54), (-18, 58), (-27, 67), (-31, 84)]))
    for x in range(-28, 29, 7): m |= oval(CX + x * K, 58 + (abs(x) / 28) ** 2 * 11 + r.uniform(-1, 1), 4.4, 3.8)
    b.part(m, F.hr, (CX - 14, 38), (66, 64), amb=.28, rim=False); e = m & ~shrink(m) & grow(b.on(F.sk)); b.tone(e, -2); m = b.on(F.hr) & (A.YY < 104)
    for k in range(230):
        a = r.uniform(-3.7, .56); d = math.sqrt(r.uniform(.02, 1.04)); x, y = CX + 48 * d * math.cos(a) * K, 57 + 45 * d * math.sin(a); q = r.uniform(1.8, 3.0); u = r.uniform(-.6, .6); c, n = math.cos(u), math.sin(u)
        pt = lambda p, w: (x + p * c - w * n, y + p * n + w * c); b.line([pt(-q, q * .5), pt(-q * .5, -q * .6), pt(q * .5, -q * .6), pt(q, q * .5)], -1 if k % 3 else 1, 1.1, .8, clip=m)


@reg(HAIR, 'bald')
def h_bald(F, b, when):
    if when != 'front': return
    b.tone(oval(CX - 10 * F.s, 49, 8, 4.4, -.35 * F.s) & b.face, 1); b.tone(oval(CX - 12 * F.s, 48, 3.4, 1.8, -.35 * F.s) & b.face, 1)
    if F.old or F.v % 2:                                               # what is left of it, over the ears
        for sx in (-1, 1):
            for q, w in (([(27, 60), (33, 68), (32, 80)], 10), ([(27, 68), (34, 78), (30, 90)], 9)): L(F, b, q, w, 3, sx)


@reg(HAIR, 'pony')
def h_pony(F, b, when):
    s = F.s
    if when == 'back':                                                 # the tail: tied up high behind, falling past the shoulder
        for q, w in (([(24, 44), (47, 48), (52, 82), (44, 118)], 24), ([(24, 46), (42, 54), (44, 86), (36, 114)], 17), ([(28, 42), (52, 54), (57, 84), (54, 104)], 11)): L(F, b, q, w, 3)
        return
    if when != 'front': return
    c = cap(F, b, [(28, 80), (26, 66), (17, 56), (2, 53), (-14, 56), (-25, 66), (-28, 80)], .5, 2, .34)
    flow(F, b, c, [[(-26, 66), (-24, 50), (0, 38), (22, 40)], [(-14, 56), (-8, 46), (10, 40), (25, 42)], [(0, 53), (8, 47), (26, 44)], [(14, 55), (20, 50), (28, 47)], [(26, 66), (29, 58), (30, 50)]], -1, 1.5, .8); flow(F, b, c, [[(-20, 60), (-15, 48), (8, 38)], [(-6, 54), (0, 46), (18, 41)]], 1, 1.8, .8)
    b.part(oval(CX + s * 29 * F.w / 30, 43, 5.4, 6.6, .5 * s), F.trim, amb=.44)
    if F.v % 3 != 2:                                                   # some of it left out over the brow
        for q, w in (([(-8, 40), (-20, 48), (-27, 66)], 13), ([(-8, 40), (-2, 50), (6, 62)], 13), ([(-6, 40), (12, 48), (24, 64)], 13)) if F.v % 3 == 0 else (([(8, 38), (-10, 44), (-27, 64)], 16), ([(8, 40), (-2, 50), (-12, 63)], 13), ([(10, 40), (20, 48), (27, 64)], 11)): L(F, b, q, w, 3)
    L(F, b, [(-25, 58), (-31, 72), (-29, 92)], 6, 1.6); L(F, b, [(25, 58), (31, 72), (29, 88)], 6, 1.6)


@reg(HAIR, 'lowpony')
def h_lowpony(F, b, when):
    if not F.fem:                                                      # a man's: combed straight back off the brow and tied with a cord at the nape, the end of it beside his neck
        if when == 'back': L(F, b, [(10, 92), (24, 104), (31, 124), (27, 142)], 15, 4); L(F, b, [(12, 96), (30, 110), (37, 130)], 8, 2); return
        if when == 'mid': x, y = M(F, [(21, 108)])[0]; b.part(oval(x, y, 6.4, 3.0, .7 * F.s), 'leather', amb=.42); return
        if when != 'front': return
        c = cap(F, b, [(28, 88), (27, 70), (22, 57), (13, 51), (0, 55), (-13, 51), (-22, 57), (-27, 70), (-28, 88)], 1.0, 2, .35)
        flow(F, b, c, [[(-22, 58), (-22, 46), (-13, 36)], [(-12, 52), (-13, 43), (-6, 34)], [(-4, 54), (-5, 45), (-1, 33)], [(4, 54), (5, 45), (5, 33)], [(12, 52), (14, 43), (10, 34)], [(22, 58), (23, 46), (17, 36)], [(-27, 78), (-30, 60), (-25, 45)], [(27, 78), (30, 60), (25, 45)]], -1, 1.6, .8)
        flow(F, b, c, [[(-17, 54), (-18, 45), (-10, 35)], [(-8, 52), (-8, 44), (-3, 35)], [(8, 52), (9, 44), (7, 35)]], 1, 1.8, .8)
        if F.v % 2: L(F, b, [(-2, 37), (-15, 44), (-24, 62)], 7, 2); L(F, b, [(3, 37), (9, 46), (8, 60)], 6, 2)      # a strand or two come loose
        return
    if when == 'mid':
        L(F, b, [(20, 92), (33, 110), (36, 134), (28, 158)], 19, 4); L(F, b, [(24, 100), (40, 120), (40, 148)], 9, 2); x, y = M(F, [(31, 107)])[0]; b.part(oval(x, y, 10, 4.6, .5 * F.s), F.trim, amb=.44); return
    if when != 'front': return
    c = cap(F, b, [(28, 90), (27, 70), (19, 59), (8, 54), (0, 57), (-8, 54), (-19, 59), (-27, 70), (-28, 90)], 1.5, 3, .35)
    flow(F, b, c, [[(-4, 36), (-18, 46), (-28, 70)], [(-4, 36), (-24, 44), (-30, 62)], [(-4, 36), (8, 44), (26, 66)], [(-4, 36), (18, 40), (30, 62)], [(-4, 36), (2, 44), (12, 54)]], -1, 1.5, .8); flow(F, b, c, [[(-6, 38), (-18, 44), (-26, 58)], [(0, 38), (14, 42), (25, 56)]], 1, 1.8, .8)
    if F.v % 2 == 0:
        for q, w in (([(-4, 35), (-20, 41), (-31, 60), (-30, 86)], 13), ([(-4, 36), (18, 40), (31, 58), (30, 82)], 14), ([(-4, 37), (-14, 46), (-24, 62)], 11), ([(-4, 37), (10, 46), (23, 61)], 12)): L(F, b, q, w, 3)
        L(F, b, [(-26, 62), (-33, 82), (-29, 106)], 7, 1.6)


@reg(HAIR, 'long', 'curtains', 'mullet')
def h_long(F, b, when):
    ln = 150 if F.hair != 'mullet' else 122
    if when == 'back':
        P(F, b, [(-30, 44), (-39, 66), (-43, 100), (-46, ln - 12), (-36, ln + 4), (-18, ln - 4), (18, ln - 4), (36, ln + 4), (46, ln - 12), (43, 100), (39, 66), (30, 44)], F.hr, c=(CX - 14, 80), r=(60, 96), amb=.22); return
    if when == 'mid':
        if F.hair == 'curtains': return
        for sx in (-1, 1):                                             # over the shoulders
            for q, w in (([(28, 84), (35, 106), (37, 132), (31, ln)], 17), ([(33, 84), (43, 108), (45, 130), (42, ln - 10)], 12)): L(F, b, q, w, 3, sx)
        return
    part = 0 if F.v % 3 == 0 else -13
    c = cap(F, b, [(29, 92), (26, 72), (18, 60), (part + 6, 54), (part, 47), (part - 6, 54), (-20, 61), (-26, 72), (-29, 92)], 2, 3)
    if F.v % 3 == 2:                                                   # a fringe, straight across
        for sx in (-1, 1): L(F, b, [(20, 46), (34, 68), (35, 106)], 14, 6, sx)
        for x in (-23, -13, -3, 8, 19): L(F, b, [(x * .8, 43), (x * .95, 53), (x * 1.0, 67)], 15, 7)
        crown(F, b, 48)
    else:
        for sx in (-1, 1): L(F, b, [(18, 44), (34, 66), (35, 106)], 14, 6, sx)
        for q, w in (([(part, 38), (part + 16, 44), (27, 62), (29, 88)], 17), ([(part, 40), (part + 10, 50), (22, 64), (27, 78)], 12), ([(part, 38), (part - 12, 44), (-27, 62), (-29, 88)], 17), ([(part, 40), (part - 7, 50), (-21, 64), (-27, 78)], 12)): L(F, b, q, w, 5)
    flow(F, b, b.on(F.hr) & (A.YY < 100), [[(-30, 62), (-33, 78), (-33, 96)], [(30, 62), (33, 78), (33, 96)]], -1, 1.5, .8, 1)


@reg(HAIR, 'wavy')
def h_wavy(F, b, when):
    wv = lambda x0, sx: [(x0, 50), (x0 + 6, 64), (x0 + 1, 78), (x0 + 9, 92), (x0 + 3, 106), (x0 + 10, 120), (x0 + 3, 134)]
    if when == 'back':
        P(F, b, [(-28, 42), (-41, 58), (-37, 74), (-46, 90), (-41, 106), (-50, 122), (-40, 138), (-20, 132), (20, 132), (40, 138), (50, 122), (41, 106), (46, 90), (37, 74), (41, 58), (28, 42)], F.hr, c=(CX - 14, 74), r=(62, 82), amb=.24); return
    if when == 'mid':
        for sx in (-1, 1):
            for q, w in (([(38, 78), (47, 92), (43, 106), (50, 120)], 12), ([(30, 80), (39, 94), (33, 108), (42, 122), (34, 140)], 17)): L(F, b, q, w, 2.4, sx)
        return
    p = [-10, 0, 10][F.v % 3]
    c = cap(F, b, [(29, 90), (27, 74), (20, 61), (p + 7, 54), (p, 46), (p - 7, 54), (-20, 61), (-27, 74), (-29, 90)], 3, 5)
    for sx in (-1, 1): L(F, b, [(24, 46), (38, 64), (33, 79), (41, 94)], 15, 5, sx)
    for q, w in (([(p, 36), (p + 14, 38), (24, 50), (24, 62), (32, 74), (30, 90)], 17), ([(p, 40), (p + 10, 48), (19, 60), (27, 68)], 12), ([(p, 36), (p - 12, 38), (-24, 50), (-24, 62), (-32, 74), (-30, 90)], 17), ([(p, 40), (p - 8, 48), (-18, 60), (-27, 68)], 12)): L(F, b, q, w, 3)


@reg(HAIR, 'bob')
def h_bob(F, b, when):
    if when == 'back':
        P(F, b, [(-30, 42), (-39, 60), (-41, 84), (-39, 106), (-28, 113), (28, 113), (39, 106), (41, 84), (39, 60), (30, 42)], F.hr, c=(CX - 14, 66), r=(56, 60), amb=.24); return
    if when != 'front': return
    c = cap(F, b, [(29, 84), (27, 70), (20, 62), (0, 58), (-20, 62), (-27, 70), (-29, 84)], 4, 4)
    for sx in (-1, 1): L(F, b, [(20, 46), (38, 70), (38, 92), (29, 109)], 16, 6, sx)
    if F.v % 3 == 0:                                                   # a blunt fringe
        for x in (-24, -15, -5, 5, 15, 24): L(F, b, [(x * .8, 43), (x * .95, 53), (x * 1.03, 67.5)], 14, 9)
        crown(F, b, 48)
    elif F.v % 3 == 1:                                                 # parted at the side
        for q, w in (([(-14, 36), (6, 40), (24, 52), (30, 74)], 18), ([(-14, 38), (0, 48), (16, 60), (25, 70)], 14), ([(-14, 38), (-22, 48), (-29, 70)], 15)): L(F, b, q, w, 5)
    else:
        for q, w in (([(8, 35), (-12, 42), (-28, 66)], 17), ([(8, 37), (-4, 50), (-16, 65)], 14), ([(8, 37), (4, 52), (-3, 66)], 12), ([(8, 36), (20, 46), (29, 68)], 14)): L(F, b, q, w, 5)
    for sx in (-1, 1): L(F, b, [(28, 62), (33, 80), (29, 100)], 9, 3, sx)


@reg(HAIR, 'bun')
def h_bun(F, b, when):
    if when == 'back':
        y = 26 if F.v % 3 != 1 else 30; b.part(oval(CX, y, 16.5, 15), F.hr, (CX - 5, y - 7), (22, 21), amb=.32); m = oval(CX, y, 15.5, 14)
        for q in ([(-11, y + 4), (-5, y - 8), (7, y - 8), (11, y + 2)], [(-6, y + 5), (-2, y - 3), (6, y - 2), (6, y + 6)]): b.line([(CX + F.s * x, yy) for x, yy in q], -1, 1.6, .8, clip=m)
        b.line([(CX - 9, y - 4), (CX - 4, y - 11), (CX + 3, y - 12)], 1, 2.0, 1.0, clip=m); return
    if when != 'front': return
    c = cap(F, b, [(28, 80), (26, 67), (17, 57), (1, 53), (-15, 57), (-25, 67), (-28, 80)], .5, 2, .34)
    flow(F, b, c, [[(-27, 70), (-26, 52), (-5, 34)], [(-19, 58), (-16, 46), (-3, 34)], [(-8, 54), (-6, 44), (-1, 34)], [(5, 54), (5, 44), (1, 34)], [(16, 57), (15, 46), (3, 34)], [(27, 70), (26, 52), (5, 34)]], -1, 1.5, .8); flow(F, b, c, [[(-23, 60), (-20, 48), (-5, 36)], [(-12, 55), (-10, 45), (-3, 36)], [(10, 55), (10, 45), (2, 36)]], 1, 1.8, .8)
    b.part(oval(CX, 38, 10, 3.6), F.trim, amb=.44)
    if F.v % 3 == 0:
        for q, w in (([(-4, 40), (-16, 48), (-27, 66)], 13), ([(-2, 40), (12, 46), (26, 64)], 14)): L(F, b, q, w, 3)
    for sx in (-1, 1): L(F, b, [(26, 60), (32, 74), (29, 94)], 5.5, 1.4, sx)


@reg(HAIR, 'braid')
def h_braid(F, b, when):
    s, k = F.s, F.w / 30
    if when == 'mid': braid(b, M(F, [(30, 88), (38, 104), (40, 124), (33, 148)]), F.hr, 15, F.trim); return
    if when != 'front': return
    c = cap(F, b, [(29, 88), (27, 70), (19, 59), (4, 55), (-10, 57), (-21, 62), (-27, 71), (-28, 84)], 1, 3)
    if F.v % 2 == 0:
        for q, w in (([(-10, 37), (12, 42), (28, 62), (30, 84)], 17), ([(-10, 38), (2, 48), (18, 60)], 14), ([(-11, 38), (-22, 46), (-29, 66)], 15), ([(-11, 38), (-13, 50), (-20, 62)], 10)): L(F, b, q, w, 4)
    else:                                                              # a plait laid round the brow as well
        flow(F, b, c, [[(-4, 36), (-10, 44), (-14, 50)], [(4, 36), (10, 44), (14, 50)]]); q = spl(M(F, [(-28, 70), (-22, 58), (-8, 52), (8, 51), (22, 57), (29, 70)]), False, 5)
        for i, (x, y) in enumerate(q[::2]): b.part(oval(x, y + (1.6 if i % 2 else -1.6), 5.2, 4.0, .5 if i % 2 else -.5), F.hr, (x - 2, y - 2), (9, 8), amb=.36)
    L(F, b, [(-26, 60), (-32, 74), (-29, 92)], 5.5, 1.4)


@reg(HAIR, 'twin', 'pigtails')
def h_twin(F, b, when):
    if when == 'back' and F.hair == 'twin':
        for sx in (-1, 1):
            for q, w in (([(31, 58), (51, 66), (56, 96), (45, 130)], 25), ([(31, 60), (46, 74), (46, 102), (37, 126)], 15), ([(33, 56), (56, 74), (61, 100), (57, 118)], 11)): L(F, b, q, w, 3, sx)
        return
    if when == 'mid' and F.hair == 'pigtails':
        for sx in (-1, 1): braid(b, M(F, [(28, 90), (37, 106), (39, 126), (34, 146)], sx), F.hr, 13, F.trim)
        return
    if when != 'front': return
    c = cap(F, b, [(28, 84), (26, 69), (17, 59), (3, 55), (0, 48), (-3, 55), (-17, 59), (-26, 69), (-28, 84)], 1, 3)
    if F.v % 2 == 0:
        for sx in (-1, 1):
            for q, w in (([(1, 38), (14, 44), (27, 64)], 16), ([(1, 40), (8, 52), (15, 65)], 13)): L(F, b, q, w, 3, sx)
    else:
        for x in (-20, -10, 0, 10, 20): L(F, b, [(x * .8, 43), (x * .96, 53), (x * 1.05, 66)], 14, 6)
        crown(F, b, 47)
    for sx in (-1, 1):
        L(F, b, [(26, 60), (32, 74), (29, 90)], 6, 1.6, sx)
        if F.hair == 'twin': b.part(oval(CX + sx * 33 * F.w / 30, 57, 5.0, 6.6), F.trim, amb=.44)


@reg(HAIR, 'buns')
def h_buns(F, b, when):
    if when == 'back':
        for sx in (-1, 1):
            x = CX + sx * 27 * F.w / 30; m = b.part(oval(x, 35, 15, 14), F.hr, (x - 4, 29), (19, 18), amb=.34)
            for q in ([(-10, 6), (-2, 0), (9, 2)], [(-9, -4), (0, -8), (9, -4)], [(-6, 11), (3, 7), (10, 8)]): b.line([(x + u, 35 + y) for u, y in q], -1, 1.4, .7, clip=m)
        return
    if when != 'front': return
    c = cap(F, b, [(28, 80), (26, 67), (17, 58), (1, 55), (-15, 58), (-25, 67), (-28, 80)], .5, 1, .34)
    flow(F, b, c, [[(0, 36), (0, 54)], [(-6, 38), (-16, 50), (-25, 64)], [(6, 38), (16, 50), (25, 64)]], -1, 1.4, .8, 1)
    for x in (-19, -9, 1, 11, 20): L(F, b, [(x * .8, 42), (x, 52), (x * 1.04, 65)], 13, 6)
    crown(F, b, 48)
    for sx in (-1, 1): b.part(oval(CX + sx * 22 * F.w / 30, 45, 5.4, 3.2, sx * .7), F.trim, amb=.5)


@reg(HAIR, 'locs')
def h_locs(F, b, when):
    def rope(q, w=6.4, bead=False):
        q = spl(M(F, q, 1), False, 9); m = b.part(stroke(q, w, w * .78, False), F.hr, amb=.26)
        for i in range(2, len(q) - 1, 3):
            (x, y), (x1, y1) = q[i], q[i + 1]; d = math.hypot(x1 - x, y1 - y) or 1; ux, uy = (x1 - x) / d, (y1 - y) / d; b.line([(x - uy * w * .5 - ux, y + ux * w * .5 - uy), (x + uy * w * .5 + ux, y - ux * w * .5 + uy)], -1, 1.2, .9, clip=m)
        if bead: x, y = q[-4]; b.part(oval(x, y, w * .62, 2.6), F.trim, amb=.5)
    if when == 'back':
        for i, x in enumerate((-34, -26, -17, 17, 26, 34)): rope([(x * .8, 50), (x * 1.12, 78), (x * 1.24, 110), (x * 1.2, 136 - abs(x) * .2)], 7.6, i % 2 == 0)
        return
    if when == 'mid':
        for sx in (-1, 1):
            for i, x in enumerate((30, 37)): rope([(sx * x, 86), (sx * (x + 4), 108), (sx * (x + 3), 136 - i * 9)], 6.6, i == 0)
        return
    c = cap(F, b, [(28, 78), (26, 65), (17, 57), (0, 53), (-17, 57), (-26, 65), (-28, 78)], 2, 4, .30)
    for sx in (-1, 1):
        for q in ([(3, 35), (18, 40), (30, 56), (35, 82), (34, 100)], [(2, 36), (14, 44), (26, 60), (31, 80), (31, 92)], [(1, 38), (9, 47), (20, 60), (25, 70)]): rope([(sx * x, y) for x, y in q], 6.6)
    rope([(0, 34), (F.s * 3, 46), (F.s * 7, 62)], 6)


# ==================================================================== beards
@reg(BEARDS, 'stubble')
def b_stubble(F, b):
    j = b.face & (A.YY > 92) & ~oval(CX, 94, 17 * F.w / 30, 11) | b.face & (A.YY > 104) | b.face & oval(CX, 97.5, 10, 2.4)
    b.flat(j & ((A.XX.astype(int) + A.YY.astype(int)) % 2 == 0) & b.on(F.sk), F.hr, 2 if F.hr in ('hair_blond', 'fur_cream', 'salt', 'hair_gray') else 1)


def lip(F, b, dy=0.0, w=7.0):
    """The lower lip, where a beard leaves it bare."""
    b.flat(stroke([(CX - w, 104.5 + dy), (CX, 106.5 + dy), (CX + w, 104.5 + dy)], 2.6), F.sk, 1)


@reg(BEARDS, 'short')
def b_short(F, b):
    m = P(F, b, [(-31, 78), (-28, 90), (-19, 96), (-9, 95.5), (0, 94.5), (9, 95.5), (19, 96), (28, 90), (31, 78), (31, 95), (24, 107), (12, 113.5), (0, 115), (-12, 113.5), (-24, 107), (-31, 95)], F.hr, 1, c=(CX - 10, 92), r=(42, 30), amb=.32)
    flow(F, b, m, [[(-24, 94), (-20, 105)], [(-16, 98), (-13, 110)], [(-7, 107), (-5, 114)], [(7, 107), (6, 114)], [(16, 98), (13, 110)], [(24, 94), (20, 105)], [(-28, 86), (-26, 97)], [(28, 86), (26, 97)]], -1, 1.4, .7, 1); flow(F, b, m, [[(-20, 97), (-17, 107)], [(-11, 100), (-9, 111)], [(12, 100), (10, 110)]], 1, 1.3, .6, 1)
    if F.v % 2 or F.old: lip(F, b)
    else: b.flat(stroke([(CX - 8, 101.5), (CX, 103.5), (CX + 8, 101.5)], 2.0), F.sk, 0); b.flat(stroke([(CX - 5, 104.6), (CX, 105.6), (CX + 5, 104.6)], 1.8), F.sk, 2)


@reg(BEARDS, 'full', 'long')
def b_full(F, b):
    e = 0 if F.beard == 'full' else 22
    m = P(F, b, [(-32, 78), (-28, 91), (-18, 97), (0, 96), (18, 97), (28, 91), (32, 78), (34, 98), (29, 116 + e * .3), (18, 129 + e * .7), (7, 137 + e), (0, 139 + e), (-7, 137 + e), (-18, 129 + e * .7), (-29, 116 + e * .3), (-34, 98)], F.hr, 1, c=(CX - 10, 100), r=(44, 50 + e), amb=.32)
    flow(F, b, m, [[(-27, 94), (-24, 110), (-14, 126 + e * .5)], [(-17, 101), (-13, 118), (-6, 134 + e * .7)], [(27, 94), (24, 110), (14, 126 + e * .5)], [(17, 101), (13, 118), (6, 134 + e * .7)], [(0, 112), (0, 126), (1, 136 + e)], [(-31, 90), (-30, 106)], [(31, 90), (30, 106)]], -1, 1.6, .7, 1)
    flow(F, b, m, [[(-22, 98), (-19, 114), (-10, 128 + e * .5)], [(-7, 110), (-6, 126), (-3, 134 + e * .5)], [(9, 110), (8, 126), (4, 132 + e * .5)]], 1, 1.5, .7, 1)
    lip(F, b); whisk(F, b, 0 if F.v % 2 else 1)


def whisk(F, b, kind=0, y=0.0):
    """A mustache: 0 plain, 1 thick, 2 waxed up into curls, 3 hanging down past the mouth, 4 thin as a pencil line."""
    for sx in (-1, 1):
        if kind == 4: L(F, b, [(1, 98.5 + y), (8, 97.6 + y), (15, 100 + y)], 3.2, 1.2, sx, shine=False); continue
        if kind == 2: q = b.part(stroke(M(F, [(0, 98 + y), (9, 99.5 + y), (19, 102 + y), (27, 98 + y), (26, 91 + y), (21, 92.5 + y)], sx), 7.6, 1.8), F.hr, (CX + sx * 12 - 4, 95 + y), (20, 13), amb=.38)
        elif kind == 3: q = P(F, b, [(-.5, 97 + y), (8, 96 + y), (16, 100 + y), (20, 110 + y), (18, 124 + y), (13, 122 + y), (12, 110 + y), (7, 104.5 + y), (0, 103.5 + y)], F.hr, sx, amb=.38)
        else: q = P(F, b, [(-.5, 97 + y), (8, 95.6 + y), (17, 100 + y), (23 if kind else 19, 105 + y), (21 if kind else 17, 109 + y), (10, 106.5 + y), (0, 104 + y)], F.hr, sx, c=(CX + sx * 9 - 4, 97 + y), r=(18, 14), amb=.40)
        flow(F, b, q, [[(2, 100 + y), (9, 101 + y), (17, 104 + y)]], -1, 1.0, .7, sx)


@reg(BEARDS, 'moustache')
def b_moustache(F, b): whisk(F, b, [0, 2, 1][F.v % 3])


@reg(BEARDS, 'chops')
def b_chops(F, b):
    for sx in (-1, 1):
        m = P(F, b, [(27, 64), (31, 80), (31, 97), (23, 109), (14, 107), (20, 96), (23, 82), (24, 66)], F.hr, sx, amb=.36); flow(F, b, m, [[(28, 72), (28, 90), (21, 104)], [(25, 78), (25, 95), (18, 105)]], -1, 1.2, .7, sx)


@reg(BEARDS, 'goatee')
def b_goatee(F, b):
    m = P(F, b, [(-8, 105), (0, 103.5), (8, 105), (9, 113), (5, 122), (0, 126), (-5, 122), (-9, 113)], F.hr, 1, amb=.36); flow(F, b, m, [[(-4, 107), (-2, 118)], [(4, 107), (2, 118)], [(0, 106), (0, 122)]], -1, 1.2, .7, 1); whisk(F, b, 4 if F.v % 2 else 0)


# ==================================================================== hats: drawn over the hair. F.hat_r is the ramp, F.band what goes round it
def band(F, b, y, h, ramp, w=31.0, sag=4.0, clip=None):
    """A band round a hat, lower in the middle than at the sides."""
    m = P(F, b, [(-w, y), (0, y + sag), (w, y), (w, y + h), (0, y + sag + h), (-w, y + h)], ramp, 1, False, c=(CX - 12, y), r=(w + 12, h + 9), amb=.38, clip=clip); return m


@reg(HATS, 'straw')
def t_straw(F, b):
    r = F.hat_r
    br = oval(CX, 53, 58 * F.w / 30, 11.5); b.part(br, r, (CX - 14, 46), (72, 18), amb=.40); b.part(oval(CX, 50.5, 33 * F.w / 30, 5.6), 'hair_brown', amb=.1)
    cr = P(F, b, [(-30, 52), (-29, 32), (-19, 20), (0, 15), (19, 20), (29, 32), (30, 52), (0, 56)], r, 1, c=(CX - 11, 27), r=(41, 38), amb=.34)
    flow(F, b, cr, [[(-21, 24), (-24, 46)], [(-10, 18), (-12, 48)], [(0, 16), (0, 50)], [(10, 18), (12, 48)], [(21, 24), (24, 46)]], -1, 1.0, 1.0, 1); b.line(M(F, [(-27, 34), (0, 38), (27, 34)], 1), -1, 1.0, 1.0, clip=cr)
    band(F, b, 44, 8, F.band)
    for k in range(18): a = math.pi * (k + .5) / 18; b.line([(CX + math.cos(a) * 38 * F.w / 30, 55 + math.sin(a) * 5.5), (CX + math.cos(a) * 57 * F.w / 30, 54 + math.sin(a) * 10.5)], -1, 1.0, clip=br & b.on(r))
    q = [(CX + 57 * F.w / 30 * math.cos(math.radians(a)), 53 + 10.6 * math.sin(math.radians(a))) for a in range(8, 174, 6)]; b.line(q, -1, 1.2, 1.2)
    b.tone((A.YY < 72) & b.on(F.sk) & b.face, -1, 1)


@reg(HATS, 'cap')
def t_cap(F, b):
    """A flat cap: soft, full, a short peak."""
    r = F.hat_r
    c = P(F, b, [(-33, 58), (-38, 46), (-33, 30), (-17, 20), (4, 18), (24, 23), (37, 36), (38, 50), (32, 58), (0, 52)], r, F.s, c=(CX - 12, 28), r=(54, 40), amb=.35)
    flow(F, b, c, [[(2, 20), (-12, 34), (-24, 54)], [(2, 20), (2, 36), (2, 52)], [(2, 20), (17, 34), (27, 54)], [(2, 20), (-20, 26), (-35, 44)], [(2, 20), (24, 28), (37, 44)]], -1, 1.3, .9); flow(F, b, c, [[(-6, 24), (-16, 36), (-26, 50)], [(-14, 26), (-26, 36)]], 1, 1.8, .8)
    pk = P(F, b, [(-29, 53), (0, 48), (29, 53), (27, 61), (14, 66), (0, 67), (-14, 66), (-27, 61)], r, 1, c=(CX - 10, 54), r=(40, 16), amb=.42); b.line(M(F, [(-25, 60), (0, 63), (25, 60)], 1), -1, 1.0); b.line(M(F, [(-28, 54), (0, 49), (28, 54)], 1), -2, 1.4)
    b.part(oval(CX + F.s * 2, 19, 3.4, 2.4), r, amb=.46); b.tone((A.YY < 74) & b.on(F.sk) & b.face, -1, 1)


@reg(HATS, 'bandana')
def t_bandana(F, b):
    """A cloth tied over the hair, its knot at one side."""
    r = F.hat_r; s = F.s
    P(F, b, [(29, 56), (40, 53), (46, 60), (37, 66)], r, s, amb=.36); P(F, b, [(31, 62), (43, 70), (41, 82), (33, 73)], r, s, amb=.30)
    k = P(F, b, [(-34, 62), (-34, 46), (-25, 31), (-7, 24), (11, 24), (27, 33), (35, 48), (34, 62), (20, 54), (0, 51), (-20, 54)], r, 1, c=(CX - 13, 34), r=(50, 38), amb=.34)
    flow(F, b, k, [[(33, 56), (20, 46), (6, 42)], [(30, 48), (18, 38), (4, 35)], [(-31, 56), (-20, 48), (-10, 46)]], -1, 1.5, .7, s); b.line(M(F, [(-33, 58), (-19, 50.5), (0, 47.5), (19, 50.5), (33, 58)], 1), -1, 1.2, clip=k)
    if F.v % 2 == 0:
        for x, y in ((-19, 39), (-5, 31), (11, 35), (24, 46), (-27, 51), (-10, 45), (6, 45), (18, 54), (3, 26)): x_, y_ = M(F, [(x, y)], 1)[0]; b.flat(oval(x_, y_, 1.8, 1.8) & k, F.band, 4 if x < 6 else 3)


@reg(HATS, 'beanie')
def t_beanie(F, b):
    r = F.hat_r
    h = P(F, b, [(-34, 56), (-34, 41), (-26, 26), (-12, 17), (0, 15), (12, 17), (26, 26), (34, 41), (34, 56), (0, 60)], r, 1, c=(CX - 14, 28), r=(46, 42), amb=.32)
    for x0, x1 in ((-26, -20), (-18, -12), (-9, -6), (0, 0), (9, 6), (18, 12), (26, 20)): b.line(M(F, [(x0, 52), (x1, 20)], 1), -1, 1.5, .8, clip=h)
    f = P(F, b, [(-36, 50), (-24, 47), (0, 46), (24, 47), (36, 50), (37, 60), (33, 66), (18, 62), (0, 61), (-18, 62), (-33, 66), (-37, 60)], r if F.v % 2 else F.band, 1, c=(CX - 14, 48), r=(54, 22), amb=.40)
    for x in range(-34, 36, 5): b.line(M(F, [(x, 47), (x - .6, 65)], 1), -1, 1.3, clip=f)
    pm = oval(CX, 13, 9, 7.6); b.part(pm, F.band, (CX - 3, 9), (12, 11), amb=.44)
    for a in range(9): b.line([(CX + math.cos(a * .7) * 3, 13 + math.sin(a * .7) * 3), (CX + math.cos(a * .7) * 8, 13 + math.sin(a * .7) * 7)], -1, 1.1, clip=pm)


@reg(HATS, 'beret')
def t_beret(F, b):
    r = F.hat_r; s = F.s
    m = P(F, b, [(-31, 52), (-36, 40), (-26, 28), (-4, 21), (24, 22), (44, 32), (47, 44), (38, 54), (22, 54), (0, 49), (-18, 52)], r, s, c=(CX - 8, 28), r=(56, 34), amb=.36); flow(F, b, m, [[(-26, 46), (0, 40), (36, 46)], [(20, 26), (36, 36), (40, 46)]], -1, 1.6, .7); flow(F, b, m, [[(-22, 36), (-4, 28), (16, 28)]], 1, 2.2, .9)
    b.part(stroke(M(F, [(-31, 55), (-16, 51), (4, 50), (24, 54), (31, 60)]), 6.4, 5.4), r, amb=.24); x, y = M(F, [(6, 20)])[0]; b.part(stroke([(x, y + 2), (x + 2 * s, y - 5)], 3.6, 2.6), r, amb=.4)
    if F.v % 2: x, y = M(F, [(-24, 44)])[0]; b.part(oval(x, y, 4.6, 4.6), F.trim, amb=.5); b.px(x - 1, y - 2, F.trim, 4)


@reg(HATS, 'hood')
def t_hood(F, b):
    """Up over the head, open round the face, and down onto the shoulders."""
    r = F.hat_r
    o = [(-31, 112), (-43, 92), (-45, 66), (-39, 42), (-22, 24), (0, 14), (22, 24), (39, 42), (45, 66), (43, 92), (31, 112)]; i = [(24, 106), (31, 90), (31, 68), (24, 51), (0, 43), (-24, 51), (-31, 68), (-31, 90), (-24, 106)]
    m = poly(M(F, o, 1)) & ~poly(M(F, i, 1)); b.part(m, r, (CX - 16, 44), (62, 82), amb=.32); e = m & grow(poly(M(F, i, 1)), 5); b.tone(e, 1); b.tone(m & grow(poly(M(F, i, 1)), 6) & ~grow(poly(M(F, i, 1)), 5), -1)
    flow(F, b, m & ~e, [[(-20, 27), (-34, 48), (-38, 74), (-34, 100)], [(20, 27), (35, 48), (39, 74), (35, 100)], [(0, 17), (1, 38)], [(-9, 20), (-18, 38)], [(10, 20), (20, 38)]], -1, 1.7, .8, 1)
    P(F, b, [(-22, 108), (-34, 112), (-52, 126), (-44, 138), (-20, 132), (0, 136), (20, 132), (44, 138), (52, 126), (34, 112), (22, 108), (12, 118), (0, 121), (-12, 118)], r, 1, c=(CX - 18, 112), r=(66, 34), amb=.40); b.part(oval(CX, 124, 4.6, 4.6), F.trim, amb=.5)
    b.tone(b.on(F.sk) & b.face & grow(m, 4), -1, 1)


@reg(HATS, 'headscarf')
def t_headscarf(F, b):
    """Over the hair and tied under the chin."""
    r = F.hat_r
    o = [(-24, 114), (-36, 96), (-39, 70), (-35, 46), (-22, 30), (0, 24), (22, 30), (35, 46), (39, 70), (36, 96), (24, 114), (0, 120)]; i = [(16, 109), (28, 93), (30, 70), (24, 54), (0, 48), (-24, 54), (-30, 70), (-28, 93), (-16, 109)]
    m = poly(M(F, o, 1)) & ~poly(M(F, i, 1)); b.part(m, r, (CX - 14, 46), (52, 72), amb=.34); hem = m & grow(poly(M(F, i, 1)), 4); b.flat(hem & ~grow(poly(M(F, i, 1)), 2), F.band, 3); b.flat(hem & (A.XX > CX) & ~grow(poly(M(F, i, 1)), 2), F.band, 2)
    flow(F, b, m & ~hem, [[(-14, 30), (-28, 46), (-34, 70)], [(14, 30), (29, 46), (35, 70)], [(-34, 84), (-26, 104)], [(34, 84), (26, 104)]], -1, 1.6, .7, 1)
    if F.v % 2 == 0:
        for x, y in ((-26, 42), (-12, 34), (4, 31), (18, 37), (30, 50), (-34, 60), (36, 68), (-36, 78), (34, 84), (-6, 42), (12, 44)): x_, y_ = M(F, [(x, y)], 1)[0]; q = oval(x_, y_, 2.3, 2.3) & m & ~hem; b.flat(q, F.band, 3); b.px(x_, y_, F.trim, 2)
    for sx, q in ((-1, [(2, 113), (12, 116), (21, 128), (12, 131), (3, 121)]), (1, [(2, 113), (13, 115), (25, 124), (17, 130), (3, 121)])): P(F, b, q, r, sx, amb=.40)
    b.part(oval(CX, 116, 5.4, 4.8), r, amb=.44); b.tone(b.on(F.sk) & b.face & grow(m, 3), -1, 1)


@reg(HATS, 'wizard')
def t_wizard(F, b):
    r = F.hat_r; s = F.s
    br = oval(CX, 54, 60 * F.w / 30, 11, .05 * s); b.part(br, r, (CX - 16, 46), (76, 18), amb=.40); b.part(oval(CX, 51.5, 32 * F.w / 30, 6), 'ink', amb=.0)
    c = P(F, b, [(-30, 52), (-25, 36), (-15, 18), (-2, 4), (16, 1), (34, 9), (40, 19), (30, 17), (20, 16), (21, 28), (27, 42), (30, 52), (0, 57)], r, s, c=(CX - 8, 22), r=(48, 46), amb=.34)
    flow(F, b, c, [[(19, 15), (8, 20), (-3, 20)], [(21, 28), (8, 33), (-6, 32)], [(-16, 26), (-22, 44)], [(-6, 14), (-10, 28)], [(32, 12), (24, 9), (14, 8)]], -1, 1.6, .7); band(F, b, 42, 9, F.band)
    b.part(poly([(CX - 6, 44), (CX + 6, 44), (CX + 6, 56), (CX - 6, 56)], False), F.trim, amb=.44); b.flat(box(CX - 3, 47, CX + 3, 53), F.band, 1); b.tone((A.YY < 74) & b.on(F.sk) & b.face, -1, 1)


@reg(HATS, 'toque')
def t_toque(F, b):
    """A baker's cap: a tall band and a soft, puffed crown."""
    r = F.hat_r
    for x, y, q in ((-29, 34, 13), (29, 33, 13), (-15, 26, 15.5), (16, 25, 15.5), (1, 22, 15.5)): x_, y_ = M(F, [(x, y)])[0]; b.part(oval(x_, y_, q, q * .92), r, (x_ - 5, y_ - 5), (q * 1.4, q * 1.35), amb=.40)
    P(F, b, [(-33, 38), (-20, 31), (0, 28), (20, 31), (33, 38), (30, 45), (0, 48), (-30, 45)], r, 1, c=(CX - 14, 26), r=(50, 32), amb=.40, rim=False)
    flow(F, b, b.on(r) & (A.YY < 48), [[(-18, 45), (-21, 36), (-23, 29)], [(-7, 46), (-9, 35), (-8, 25)], [(5, 46), (6, 35), (8, 25)], [(17, 45), (20, 36), (23, 29)]], -1, 1.7, .7, 1); band(F, b, 42, 11, r)
    b.line(M(F, [(-30, 45), (0, 49), (30, 45)], 1), -1, 1.0)


@reg(HATS, 'drover')
def t_drover(F, b):
    """A wide hat of felt, its brim turned up at the sides, the crown dented."""
    r = F.hat_r
    br = P(F, b, [(-66, 40), (-54, 50), (-34, 58), (0, 62), (34, 58), (54, 50), (66, 40), (56, 40), (34, 47), (0, 50), (-34, 47), (-56, 40)], r, 1, c=(CX - 16, 44), r=(78, 22), amb=.42)
    c = P(F, b, [(-31, 52), (-28, 32), (-24, 18), (-11, 14), (0, 19), (11, 14), (24, 18), (28, 32), (31, 52), (0, 57)], r, 1, c=(CX - 12, 26), r=(42, 38), amb=.36); flow(F, b, c, [[(0, 20), (-1, 30), (0, 40)], [(-19, 20), (-14, 30), (-14, 40)], [(19, 20), (15, 30), (15, 40)]], -1, 2.0, .8, 1)
    band(F, b, 43, 7, F.band); b.line(M(F, [(-60, 42), (-34, 52), (0, 56), (34, 52), (60, 42)], 1), -1, 1.2, clip=br); b.tone((A.YY < 76) & b.on(F.sk) & b.face, -1, 1)


@reg(HATS, 'mushroom')
def t_mushroom(F, b):
    """A great soft hat like the cap of a mushroom, gills and all."""
    r = F.hat_r
    g = P(F, b, [(-58, 56), (-34, 63), (0, 65), (34, 63), (58, 56), (36, 50), (0, 48), (-36, 50)], F.band, 1, c=(CX, 46), r=(80, 26), amb=.2)
    for x in range(-52, 53, 6): b.line(M(F, [(x * .55, 49), (x, 63)], 1), -1, 1.1, clip=g)
    c = P(F, b, [(-60, 57), (-61, 44), (-50, 26), (-28, 12), (0, 7), (28, 12), (50, 26), (61, 44), (60, 57), (34, 53), (0, 51), (-34, 53)], r, 1, c=(CX - 20, 22), r=(76, 52), amb=.33)
    for x, y, q, h in ((-36, 34, 9, 7), (-6, 20, 10, 7), (30, 28, 8.4, 6.6), (12, 42, 7, 5), (-20, 46, 5, 3.6), (48, 46, 6, 5), (-50, 48, 5, 4.4)): x_, y_ = M(F, [(x, y)])[0]; b.part(oval(x_, y_, q, h) & c, F.band, (x_ - 2, y_ - 3), (q * 1.3, h * 1.4), amb=.42)
    b.tone((A.YY < 78) & b.on(F.sk) & b.face, -1, 1)


@reg(HATS, 'habit')
def t_habit(F, b):
    """A veil over a white band, down onto the shoulders."""
    r = F.hat_r
    m = poly(M(F, [(-52, 142), (-45, 108), (-42, 70), (-36, 44), (-20, 28), (0, 23), (20, 28), (36, 44), (42, 70), (45, 108), (52, 142), (30, 136), (31, 104), (32, 74), (25, 54), (0, 47), (-25, 54), (-32, 74), (-31, 104), (-30, 136)], 1)); b.part(m, r, (CX - 18, 48), (62, 98), amb=.34)
    flow(F, b, m, [[(-20, 32), (-34, 52), (-38, 84), (-42, 130)], [(20, 32), (35, 52), (38, 84), (42, 130)], [(-33, 90), (-36, 132)], [(34, 90), (37, 132)]], -1, 1.8, .8, 1)
    w = poly(M(F, [(-33, 76), (-30, 56), (-18, 46), (0, 43), (18, 46), (30, 56), (33, 76), (28, 70), (22, 61), (0, 56), (-22, 61), (-28, 70)], 1)); b.part(w, F.band, (CX - 12, 46), (46, 34), amb=.44)


@reg(HATS, 'wrap')
def t_wrap(F, b):
    """A length of cloth wound round and round the head, its end tucked in, and a stone at the front."""
    r = F.hat_r; s = F.s
    w = P(F, b, [(-36, 60), (-39, 42), (-28, 25), (-9, 16), (11, 16), (29, 26), (39, 43), (36, 60), (20, 54), (0, 52), (-20, 54)], r, 1, c=(CX - 14, 28), r=(54, 42), amb=.36)
    for q in ([(-36, 57), (-16, 40), (16, 19)], [(-28, 55), (-2, 41), (30, 31)], [(-8, 53), (16, 47), (37, 47)], [(-34, 44), (-22, 29), (-5, 18)], [(4, 53), (22, 52), (36, 56)]): flow(F, b, w, [q], -1, 2.0, 1.0); flow(F, b, w, [[(x, y - 2.4) for x, y in q]], 1, 1.4, .7)
    P(F, b, [(-9, 50), (-13, 36), (-4, 28), (3, 34), (5, 48)], r, s, amb=.42)
    if F.stone: b.part(oval(CX, 45, 5.4, 6.4), 'gold', amb=.44); b.part(oval(CX, 45, 3.2, 4.2), F.stone, amb=.5); b.px(CX - 1, 43, 'petal_white', 4)


@reg(HATS, 'circlet')
def t_circlet(F, b):
    """A thin ring of metal round the brow, leaves of it standing up."""
    r = F.hat_r
    b.part(stroke(M(F, [(-31, 62), (-19, 55), (0, 52), (19, 55), (31, 62)], 1), 4.0), r, amb=.46)
    for sx in (-1, 1):
        for x, y, a in ((28, 57, -.5), (22, 53, -.35), (15, 50.5, -.2), (8, 49, -.1)): x_, y_ = M(F, [(x, y - 4)], sx)[0]; b.part(oval(x_, y_, 2.6, 5.4, -a * sx * 1.4), r, amb=.44)
    b.part(oval(CX, 49, 4.2, 5.2), F.stone or 'crystal_blue', amb=.5); b.px(CX - 1, 47, 'petal_white', 4)


# ==================================================================== clothes. F.coat F.shirt F.trim F.scarf are ramps; F.sw half the width of the shoulders, F.sy how high they are
def trunk(F, b, ramp, amb=.32):
    """The body from the neck down, in one cloth, with both arms hanging at its sides: you see where each leaves the body, its own roundness and the
    creases at the elbow. (1.25.0: a shoulder with nothing under it looked like somebody without arms.)"""
    tr = A.shoulders(b, ramp, F.sw, F.sy, F.slope, amb); pattern(F, b, tr, ramp, F.weave); arms(F, b, shrink(tr)); return tr


def arms(F, b, inn, y0=19.0, at=.66):
    """The two arms of a long-sleeved body: at is where they part from it, as a share of the width of the shoulders; y0 how far down the armpit is."""
    w, y = F.sw, F.sy; X = (A.XX + .5 - CX) / w
    for sx in (-1, 1):
        ln = [(at * w, y + y0), ((at + .05) * w, y + y0 + 14), ((at + .02) * w, FH + 4)]; side = (X * sx > at + .02) & (A.YY > y + 8) & inn
        b.tone(stroke([(CX + sx * ((at - .06) * w), y + y0 + 6), (CX + sx * ((at - .03) * w), y + y0 + 20), (CX + sx * ((at - .06) * w), FH + 4)], 3.0, 7.0) & inn & ~side, -1, 1)      # the body in the shade of the arm
        mid = at + .02 + (1.0 - at) * .5; b.tone(stroke([(CX + sx * mid * w - 5, y + 24), (CX + sx * (mid + .02) * w - 5, y + 40), (CX + sx * mid * w - 5, FH + 4)], 3.0, 5.0) & side, 1); b.tone(stroke([(CX + sx * mid * w + 7, y + 26), (CX + sx * (mid + .02) * w + 8, y + 40), (CX + sx * mid * w + 7, FH + 4)], 2.4, 5.0) & side, -1, 1)      # its own light and shade
        flow(F, b, inn, [[(x, yy) for x, yy in ln]], -2, 1.3, 2.2, sx); flow(F, b, inn, [[((at - .02) * w, y + 9), (at * w, y + y0)]], -1, .9, 1.3, sx)      # where it leaves the body
        flow(F, b, side, [[(.96 * w, y + 36), (.86 * w, y + 40), (.79 * w, y + 38)], [(.98 * w, y + 44), (.88 * w, y + 46)]], -1, 1.4, .6, sx)      # the bend of the elbow


def pattern(F, b, m, ramp, kind):
    """What is woven into a cloth: stripes, checks, dots, a small figure. m is where the cloth lies."""
    m = m & b.on(ramp); X, Y = A.XX.astype(int), A.YY.astype(int)
    if kind == 'stripes': b.tone(m & ((X - CX) % 9 < 3), -1, 1)
    elif kind == 'thin': b.tone(m & ((X - CX) % 7 < 1), -1, 1)
    elif kind == 'bands': b.tone(m & (((Y + np.abs(X - CX) // 5) % 11) < 4), -1, 1)
    elif kind == 'check': b.tone(m & ((X - 5) % 15 < 4), -1, 1); b.tone(m & ((Y - 2) % 13 < 4), -1, 1); b.tone(m & ((X + 3) % 15 < 1), 1); b.tone(m & ((Y + 5) % 13 < 1), 1)
    elif kind == 'dots':
        for y in range(118, FH, 11):
            for x in range(14, 160, 13): u = x + (6 if (y // 11) % 2 else 0); b.tone(oval(u, y, 1.7, 1.7) & m, 2, 1)
    elif kind == 'figure':
        for y in range(120, FH, 14):
            for x in range(12, 162, 15): u = x + (7 if (y // 14) % 2 else 0); b.tone(((np.abs(A.XX - u) + np.abs(A.YY - y)) < 3.2) & m, 1); b.tone(((np.abs(A.XX - u) + np.abs(A.YY - y)) < 1.2) & m, -2)


def button(b, x, y, ramp, r=2.6): b.part(oval(x, y, r, r), ramp, amb=.5); b.px(x - .6, y - .8, ramp, 4)


def pocket(F, b, x, y, w, h, ramp, flap=True):
    m = b.part(poly([(x, y), (x + w, y - 1), (x + w, y + h - 2), (x + w * .5, y + h + 1), (x, y + h - 1)], False), ramp, amb=.36)
    if flap: b.part(poly([(x - 1, y - 2), (x + w + 1, y - 3), (x + w + 1, y + 3), (x + w * .5, y + 6), (x - 1, y + 4)], False), ramp, amb=.44)
    return m


@reg(OUTFITS, 'tunic')
def o_tunic(F, b):
    y = F.sy; tr = trunk(F, b, F.coat)
    if F.v % 3 == 0:                                                   # laced at the throat
        b.part(poly([(CX - 9, y - 6), (CX + 9, y - 6), (CX + 2, y + 24), (CX - 2, y + 24)], False), F.sk, (CX - 6, y), (24, 30), amb=.2, rim=False)
        for sx in (-1, 1): b.part(stroke([(CX + sx * 11, y - 6), (CX + sx * 8, y + 8), (CX + sx * 1.5, y + 27)], 4.4), F.trim, amb=.44)
        for k, yy in enumerate((y + 4, y + 11, y + 18)): b.flat(stroke([(CX - 7 + k * 2, yy), (CX + 7 - k * 2, yy + 4)], 1.5), 'fur_cream', 3); b.flat(stroke([(CX + 7 - k * 2, yy), (CX - 7 + k * 2, yy + 4)], 1.5), 'fur_cream', 2)
        b.flat(stroke([(CX, y + 26), (CX - 5, y + 34), (CX - 4, y + 40)], 1.6), 'fur_cream', 3); b.flat(stroke([(CX, y + 26), (CX + 5, y + 33), (CX + 6, y + 38)], 1.6), 'fur_cream', 2)
    elif F.v % 3 == 1:                                                 # a round neck with an edge of its own, buttons at the shoulder
        b.part(stroke([(CX - 17, y - 4), (CX - 11, y + 5), (CX, y + 8), (CX + 11, y + 5), (CX + 17, y - 4)], 6.4), F.trim, amb=.42)
        for k in range(3): button(b, CX + F.s * (19 + k * 8), y + 5 + k * 2.4, F.trim, 2.2)
    else:                                                              # closed down one side
        b.part(poly([(CX + F.s * 4, y - 4), (CX + F.s * 18, y + 1), (CX + F.s * 15, FH + 4), (CX + F.s * 5, FH + 4)], False), F.coat, amb=.44); b.part(stroke([(CX - 16, y - 3), (CX - 9, y + 5), (CX, y + 7), (CX + 9, y + 5), (CX + 16, y - 3)], 5.6), F.trim, amb=.42)
        for k in range(4): button(b, CX + F.s * 10, y + 14 + k * 12, F.trim)
    return tr


@reg(OUTFITS, 'vest', 'jerkin')
def o_vest(F, b):
    y, w = F.sy, F.sw; tr = trunk(F, b, F.shirt); b.line([(CX, y + 8), (CX, FH)], -1, 1.1)
    for yy in (y + 16, y + 28, y + 40): b.flat(oval(CX, yy, 1.4, 1.4), F.shirt, 0)
    for sx in (-1, 1):
        v = b.part(poly([(CX + sx * 15, y - 4), (CX + sx * w * .66, y + 3), (CX + sx * w * .70, y + 24), (CX + sx * w * .66, FH + 6), (CX + sx * 9, FH + 6), (CX + sx * 9, y + 36)], False), F.coat, (CX - 20, y + 4), (w + 4, 64), amb=.34)
        b.line([(CX + sx * 13.5, y), (CX + sx * 11, y + 34), (CX + sx * 11, FH)], 1, 1.3, clip=v); b.line([(CX + sx * w * .60, y + 8), (CX + sx * w * .63, y + 28), (CX + sx * w * .60, FH)], -1, 1.1, clip=v)
        if F.outfit == 'jerkin':
            for k in range(3): b.flat(stroke([(CX + sx * 13, y + 22 + k * 11), (CX, y + 26 + k * 11)], 1.6), 'fur_cream', 3 if sx < 0 else 2)
    if F.outfit == 'vest':
        for k in range(3): button(b, CX - F.s * 13, y + 30 + k * 11, F.trim)
        if F.v % 2:                                                    # a watch chain to its pocket
            pocket(F, b, CX + F.s * 20 - 7, y + 32, 14, 9, F.coat, False)
            q = spl([(CX + F.s * 11, y + 30), (CX + F.s * 16, y + 38), (CX + F.s * 23, y + 32)], False, 8); [b.px(x, yy, 'gold', 3 if i % 2 else 2) for i, (x, yy) in enumerate(q)]
    return tr


@reg(OUTFITS, 'coat')
def o_coat(F, b):
    y, w = F.sy, F.sw; tr = trunk(F, b, F.coat)
    b.part(poly([(CX - 14, y - 5), (CX + 14, y - 5), (CX + 10, FH + 4), (CX - 10, FH + 4)], False), F.shirt, (CX - 6, y + 8), (26, 54), amb=.36); b.line([(CX, y + 6), (CX, FH)], -1, 1.0)
    for sx in (-1, 1):
        lp = b.part(poly([(CX + sx * 12, y - 6), (CX + sx * 27, y - 2), (CX + sx * 34, y + 12), (CX + sx * (22 if F.v % 2 else 26), y + (18 if F.v % 2 else 14)), (CX + sx * 13, y + 44), (CX + sx * 9, y + 14)], False), F.coat, (CX - 16, y - 2), (62, 50), amb=.46); b.line([(CX + sx * 25, y + 1), (CX + sx * 30, y + 11), (CX + sx * 14, y + 38)], 1, 1.2, .8, clip=shrink(lp))
    for k in range(3): button(b, CX - F.s * 18, y + 32 + k * 12, F.trim, 2.8)
    if F.v % 3 == 0: pocket(F, b, CX + F.s * 34 - 8, y + 28, 17, 13, F.coat)
    elif F.v % 3 == 1: b.part(poly([(CX + F.s * 26, y + 26), (CX + F.s * 42, y + 23), (CX + F.s * 42, y + 28), (CX + F.s * 26, y + 31)], False), F.coat, amb=.46)
    return tr


@reg(OUTFITS, 'apron')
def o_apron(F, b):
    y, w = F.sy, F.sw; tr = trunk(F, b, F.shirt)
    bib = b.part(poly([(CX - 23, y + 13), (CX + 23, y + 13), (CX + 28, FH + 4), (CX - 28, FH + 4)], False), F.coat, (CX - 9, y + 24), (46, 58), amb=.33)
    for sx in (-1, 1): b.part(poly([(CX + sx * 17, y + 16), (CX + sx * 23, y + 16), (CX + sx * 25, y - 2), (CX + sx * 18, y - 4)], False), F.coat, amb=.38)
    b.part(poly([(CX - 24, y + 11), (CX + 24, y + 11), (CX + 24, y + 17), (CX - 24, y + 17)], False), F.coat, (CX - 8, y + 8), (54, 11), amb=.48); b.line([(CX - 22, y + 18.5), (CX + 22, y + 18.5)], -1, 1.0)
    for sx in (-1, 1): button(b, CX + sx * 20, y + 14, F.trim)
    pocket(F, b, CX - 15, y + 34, 30, 22, F.coat, False); b.line([(CX - 13, y + 36.6), (CX + 13, y + 35.6)], -1, 1.0)
    if F.v % 3 == 0:                                                   # something in the pocket: a pencil and a rule
        b.part(stroke([(CX - 4, y + 36), (CX - 6, y + 25)], 3.4), 'petal_yellow', amb=.42); b.px(CX - 6, y + 23, 'ink', 1); b.part(stroke([(CX + 5, y + 36), (CX + 6, y + 27)], 4.0), 'wood_light', amb=.42)
    elif F.v % 3 == 1: b.part(poly([(CX - 2, y + 36), (CX - 5, y + 26), (CX + 4, y + 28), (CX + 11, y + 25), (CX + 10, y + 35)], False), F.scarf or 'cloth_red', amb=.42)
    return tr


def gaps(F, b, at=.66):
    """Under the elbows the arms stand clear of the waist, and what is behind shows between them."""
    w, y = F.sw, F.sy
    for sx in ((1,) if F.holds else (-1, 1)):
        g = poly([(CX + sx * (at + .045) * w, y + 31), (CX + sx * (at + .075) * w, y + 42), (CX + sx * (at + .10) * w, FH + 8), (CX + sx * (at - .03) * w, FH + 8), (CX + sx * (at + .015) * w, y + 42)], False); b.r[g] = -1


def puffed(F, b, ramp, amb=.32):
    """The body and its short, full sleeves, cut from one cloth: one outline that swells at the shoulders, one light over all of it, a seam round the arm and
    the cloth gathered into it; and the arms themselves, bare, coming out of the lace at the end of the sleeves. (They were two balls laid on a dress, and then
    sleeves with no arms in them: the player saw both.)"""
    w, y = F.sw, F.sy; sh = F.shirt or 'cloth_white'
    for sx in (-1, 1):
        m = b.part(stroke([(CX + sx * w * .80, y + 22), (CX + sx * w * .87, y + 38), (CX + sx * w * .84, FH + 8)], 15.0, 13.0), F.sk, (CX + sx * w * .84 - 4, y + 34), (14, 34), amb=.30); b.tone(stroke([(CX + sx * w * .74, y + 30), (CX + sx * w * .90, y + 33)], 3.0) & shrink(m), -1, 1)      # the arm, in the shade of the sleeve at its top
    o = [(13, y - 5), (w * .52, y - 1), (w * .76, y + 1), (w * .96, y + 6), (w * 1.07, y + 16), (w * 1.05, y + 25), (w * .96, y + 30), (w * .80, y + 32), (w * .67, y + 28), (w * .64, y + 34), (w * .60, FH + 8)]
    tr = b.part(poly([(CX - x, yy) for x, yy in o] + [(CX + x, yy) for x, yy in o[::-1]]), ramp, (CX - 18, y + 18), (w + 28, 74), amb=amb); inn = shrink(tr)
    for sx in (-1, 1):
        cx, cy = CX + sx * w * .84, y + 15; q = oval(cx, cy, w * .27, 16) & inn; b.tone(q & ~oval(cx - 4, cy - 5, w * .27, 15), -1, 1); b.tone(oval(cx - 4, cy - 7, w * .14, 4.2, .25 * sx) & inn, 1)      # the swell of it
        flow(F, b, tr, [[(w * .56, y + 2), (w * .57, y + 15), (w * .66, y + 28)]], -1, 1.6, 1.5, sx)      # the seam round the arm
        flow(F, b, tr, [[(w * .59, y + 7), (w * .72, y + 6)], [(w * .59, y + 14), (w * .73, y + 14)], [(w * .62, y + 21), (w * .73, y + 23)]], -1, 1.4, .6, sx); flow(F, b, tr, [[(w * .80, y + 30), (w * .83, y + 21)], [(w * .91, y + 29), (w * .96, y + 20)]], -1, 1.4, .5, sx)      # gathered into it, and into the lace
        for k in range(5): b.part(oval(CX + sx * w * (.725 + k * .058), y + 31.4 - abs(k - 2) * .5 - (k - 2) * .6, 2.6, 2.4), sh, amb=.44)
    return tr


@reg(OUTFITS, 'dress')
def o_dress(F, b):
    y, w = F.sy, F.sw; tr = trunk(F, b, F.coat) if F.holds else puffed(F, b, F.coat); F.holds or pattern(F, b, tr, F.coat, F.weave); sh = F.shirt or 'cloth_white'      # (whoever holds cards has long sleeves)
    if F.v % 3 == 0:                                                   # a square neck with an edge of lace
        b.part(poly([(CX - 16, y - 6), (CX + 16, y - 6), (CX + 18, y + 14), (CX - 18, y + 14)], False), F.sk, (CX - 8, y), (32, 28), amb=.24, rim=False); b.line([(CX - 13, y + 1), (CX - 5, y + 4)], -1, 1.2, .7, clip=b.on(F.sk)); b.line([(CX + 13, y + 1), (CX + 5, y + 4)], -1, 1.2, .7, clip=b.on(F.sk))
        for q in ([(CX - 18, y - 5), (CX - 19, y + 15)], [(CX + 18, y - 5), (CX + 19, y + 15)]): b.part(stroke(q, 6.0), sh, amb=.44)
        for k in range(9): b.part(oval(CX - 18 + k * 4.5, y + 15.4, 2.9, 3.4), sh, amb=.44)
    elif F.v % 3 == 1:                                                 # laced up the front over a blouse
        b.part(poly([(CX - 15, y - 6), (CX + 15, y - 6), (CX + 12, y + 12), (CX + 8, FH + 4), (CX - 8, FH + 4), (CX - 12, y + 12)], False), sh, (CX - 6, y + 10), (26, 50), amb=.36)
        for k in range(5): b.flat(stroke([(CX - 10, y + 16 + k * 9), (CX + 10, y + 21 + k * 9)], 1.7), F.trim, 3); b.flat(stroke([(CX + 10, y + 16 + k * 9), (CX - 10, y + 21 + k * 9)], 1.7), F.trim, 2)
    else:                                                              # high to the neck, a row of small buttons
        b.part(stroke([(CX - 13, y - 5), (CX, y + 1), (CX + 13, y - 5)], 7.4), sh, amb=.44)
        for k in range(5): button(b, CX, y + 12 + k * 10, F.trim, 2.1)
        for sx in (-1, 1): b.line([(CX + sx * 10, y + 8), (CX + sx * 12, FH)], -1, 1.2)
    return tr


@reg(OUTFITS, 'robe')
def o_robe(F, b):
    y, w = F.sy, F.sw; tr = trunk(F, b, F.coat, .30); sh = F.shirt or 'fur_cream'
    b.part(poly([(CX - 14, y - 6), (CX + 14, y - 6), (CX + 1, y + 30), (CX - 1, y + 30)], False), sh, (CX - 6, y), (24, 40), amb=.34); b.part(poly([(CX - 8, y - 6), (CX + 8, y - 6), (CX, y + 10)], False), F.sk, amb=.2, rim=False)
    for sx in ((1, -1) if F.s > 0 else (-1, 1)):                       # crossed over in front, each side with a band of its own
        q = [(CX + sx * 16, y - 6), (CX + sx * 13, y + 6), (CX - sx * 1, y + 30), (CX - sx * 16, y + 56)]; b.part(stroke(q, 9.0), F.trim, (CX - 8, y + 10), (44, 60), amb=.44); b.line([(x + sx * 1.0, yy) for x, yy in q], -1, 1.0, 1.0, clip=b.on(F.trim))
    flow(F, b, tr & b.on(F.coat), [[(30, y + 10), (27, y + 30), (24, FH)], [(-30, y + 10), (-28, y + 30), (-32, FH)], [(42, y + 30), (40, FH)], [(-44, y + 30), (-42, FH)]], -1, 1.8, .9, 1)
    return tr


# ==================================================================== at the neck
@reg(NECKS, 'collar')
def n_collar(F, b):
    y = F.sy; r = F.shirt or 'cloth_white'
    for sx in (-1, 1): b.part(poly([(CX + sx * 1, y - 2), (CX + sx * 13, y - 9), (CX + sx * (24 if F.v % 2 else 20), y - 3), (CX + sx * (17 if F.v % 2 else 15), y + (13 if F.v % 2 else 9))], False), r, amb=.46)


@reg(NECKS, 'scarf')
def n_scarf(F, b):
    y, s = F.sy, F.s; r = F.scarf; m0 = b.on(r)
    P(F, b, [(8, y + 4), (20, y + 6), (24, y + 28), (21, y + 44), (11, y + 45), (9, y + 26)], r, s, c=(CX + s * 14 - 5, y + 14), r=(20, 38), amb=.32); P(F, b, [(4, y + 5), (14, y + 7), (11, y + 28), (3, y + 34), (-4, y + 30), (0, y + 18)], r, s, amb=.36)
    m = P(F, b, [(-25, y - 8), (-12, y - 3), (0, y - 1), (12, y - 3), (25, y - 8), (30, y + 1), (22, y + 10), (0, y + 15), (-22, y + 10), (-30, y + 1)], r, 1, c=(CX - 12, y - 4), r=(44, 24), amb=.38); flow(F, b, m, [[(-26, y), (-10, y + 6), (12, y + 6), (27, y)], [(-20, y - 5), (0, y + 1), (20, y - 5)], [(-16, y + 10), (0, y + 11), (12, y + 9)]], -1, 1.6, .9, 1); flow(F, b, m, [[(-22, y + 3), (-6, y + 8), (6, y + 8)]], 1, 1.8, .8, 1)
    P(F, b, [(5, y + 1), (16, y + 1), (19, y + 9), (13, y + 15), (5, y + 12)], r, s, amb=.44)
    q = ~m0 & b.on(r)
    if F.v % 3 == 0: b.tone(q & (((A.XX * .3 + A.YY).astype(int)) % 9 < 3), -1, 1)
    for k in range(4): b.flat(stroke(M(F, [(11.5 + k * 2.8, y + 43), (11 + k * 2.8, y + 48)], s), 1.4), r, 1)


@reg(NECKS, 'fur')
def n_fur(F, b): y = F.sy; fur(b, [(CX - F.sw * .72, y + 14), (CX - 28, y + 4), (CX, y + 12), (CX + 28, y + 4), (CX + F.sw * .72, y + 14)], F.trim, 13, F.v + 3)


@reg(NECKS, 'bow')
def n_bow(F, b):
    y = F.sy + 3; r = F.scarf
    for sx in (-1, 1): m = b.part(poly([(CX + sx * 2, y), (CX + sx * 15, y - 7), (CX + sx * 18, y + 1), (CX + sx * 15, y + 9), (CX + sx * 2, y + 4)]), r, amb=.42); b.line([(CX + sx * 4, y + 1), (CX + sx * 12, y + 1)], -1, 1.3, .7, clip=m)
    b.part(oval(CX, y + 1.6, 4, 4.4), r, amb=.5)


@reg(NECKS, 'cravat')
def n_cravat(F, b):
    y = F.sy; r = F.scarf
    b.part(poly([(CX - 18, y - 10), (CX, y - 3), (CX + 18, y - 10), (CX + 20, y), (CX + 9, y + 6), (CX, y + 8), (CX - 9, y + 6), (CX - 20, y)]), r, (CX - 8, y - 8), (28, 18), amb=.40); m = b.part(poly([(CX - 7, y + 3), (CX + 7, y + 3), (CX + 12, y + 20), (CX + 2, y + 30), (CX - 10, y + 22)]), r, (CX - 4, y + 6), (18, 28), amb=.38)
    for q in ([(CX - 3, y + 5), (CX - 5, y + 22)], [(CX + 3, y + 5), (CX + 5, y + 22)], [(CX, y + 6), (CX + 1, y + 27)]): b.line(q, -1, 1.3, .7, clip=m)
    b.part(oval(CX, y + 5, 3.4, 3.4), F.trim, amb=.5)


@reg(NECKS, 'beads')
def n_beads(F, b):
    y = F.sy; q = spl([(CX - 21, y - 6), (CX - 14, y + 9), (CX, y + 17), (CX + 14, y + 9), (CX + 21, y - 6)], False, 4)
    for i, (x, yy) in enumerate(q): b.part(oval(x, yy, 2.9, 2.9), F.scarf if i % 3 else F.trim, amb=.5)
    if F.v % 2: b.part(oval(CX, y + 22, 4.6, 5.6), F.trim, amb=.5); b.part(oval(CX, y + 22, 2.6, 3.4), F.stone or 'crystal_blue', amb=.5)


@reg(NECKS, 'chain')
def n_chain(F, b):
    y = F.sy; q = spl([(CX - 17, y - 6), (CX - 10, y + 12), (CX, y + 24), (CX + 10, y + 12), (CX + 17, y - 6)], False, 9); [b.px(x, yy, F.trim, 4 if i % 3 == 0 else 2) for i, (x, yy) in enumerate(q)]; [b.px(x, yy + 1, F.trim, 1) for x, yy in q]
    b.part(oval(CX, y + 28, 5.4, 6.2), F.trim, amb=.5); b.part(oval(CX, y + 28, 3.0, 3.8), F.stone or 'petal_red', amb=.5); b.px(CX - 1, y + 26, 'petal_white', 4)


# ==================================================================== the rest
def freckles(F, b, n=9, seed=0):
    r = np.random.RandomState(seed + 2); k = F.w / 30
    for sx in (-1, 1): b.dots([(CX + F.turn * 1.2 + sx * (r.uniform(9, 23)) * k, r.uniform(88.5, 95.5)) for _ in range(n // 2 + 1)], F.sk, 0 if F.sk in ('skin_1', 'skin_2') else 1)
    b.dots([(CX + F.turn * 1.6 + r.uniform(-4, 4), r.uniform(86, 89)) for _ in range(2)], F.sk, 0 if F.sk in ('skin_1', 'skin_2') else 1)


def wrinkles(F, b, n=2):
    k = F.w / 30; t = F.turn
    for sx in (-1, 1): A.lines(b, [[(CX + sx * 22.5 * k + t, 85), (CX + sx * 26.5 * k + t, 87)], [(CX + sx * 22.5 * k + t, 88.4), (CX + sx * 26 * k + t, 91)]]); A.lines(b, [[(CX + sx * 9.6 * k + t, 95), (CX + sx * 13 * k + t, 101)]], -1, 1.2)
    if n > 1 and not F.hat and F.hair in ('bald', 'receding', 'slick', 'bun', 'lowpony', 'swept', 'crew', 'braid', 'pony'): A.lines(b, [[(CX - 13 * k, 62), (CX, 60.5), (CX + 13 * k, 62)], [(CX - 10 * k, 66), (CX, 64.6), (CX + 10 * k, 66)]])
    for sx in (-1, 1): b.tone(stroke([(CX + t + sx * 10 * k, 90.6), (CX + t + sx * 15 * k, 92), (CX + t + sx * 20 * k, 90.6)], 1.2) & b.face & b.on(F.sk), -1)


def glasses(F, b, ramp, y=82.0, dx=15.0, kind=0):
    """0 round, 1 square, 2 half moons low on the nose, 3 dark round ones."""
    k = F.w / 30; t = F.turn
    if kind in (0, 3): r = 10.4
    for sx in (-1, 1):
        x = CX + t + sx * dx * k; yy = y + (6 if kind == 2 else 0)
        m = oval(x, yy, 10.4, 10.0) if kind in (0, 3) else poly([(x - 10.5, yy - 7.6), (x + 10.5, yy - 7.6), (x + 9.6, yy + 7), (x - 9.6, yy + 7)]) if kind == 1 else oval(x, yy - 2, 9.6, 8.6) & (A.YY > yy - 2)
        if kind == 3: b.flat(m, 'ink', 1); b.flat(m & (A.YY > yy + 2), 'ink', 2); b.flat(stroke([(x - 5, yy + 2), (x - 1, yy - 5)], 2.0) & m, 'slate', 4); b.flat(stroke([(x + 1, yy + 2), (x + 3.4, yy - 2.6)], 1.2) & m, 'slate', 3)
        e = m & ~shrink(m, 1); b.flat(e, ramp, 3); b.flat(e & (A.YY > yy + 3), ramp, 2)
        b.flat(stroke([(x + sx * 9.6, yy - 2), (x + sx * 17, y - 4)], 1.6), ramp, 2, clip=(b.r >= 0) & (b.face | grow(b.face, 3)))
        if kind != 3: b.flat(stroke([(x - 5, yy + 3), (x - 2.4, yy - 1)], 1.2) & shrink(m, 1) & b.on(F.sk), *A.INKS['glint'])
    b.flat(stroke([(CX + t - dx * k + 9.8, y + (5 if kind == 2 else -1.5)), (CX + t * 1.3, y + (3.4 if kind == 2 else -3.4)), (CX + t + dx * k - 9.8, y + (5 if kind == 2 else -1.5))], 1.6), ramp, 3)


def earring(F, b, ramp='gold', kind=0, stone=None, both=True):
    for sx in ((-1, 1) if both else (F.s,)):
        x, y = CX + sx * (F.w + 1.4), 93.0
        if kind == 0: b.part(oval(x, y, 2.3, 2.3), ramp, amb=.5)
        elif kind == 1: r = oval(x, y + 5, 5.2, 6.0) & ~oval(x, y + 5, 3.2, 4.0); b.flat(r, ramp, 3); b.flat(r & (A.YY > y + 6), ramp, 2); b.flat(r & (A.XX < x - 2) & (A.YY < y + 5), ramp, 4)
        else: b.flat(stroke([(x, y), (x, y + 4)], 1.4), ramp, 3); b.part(oval(x, y + 8, 2.9, 4.4), stone or ramp, amb=.5); b.px(x - 1, y + 6, 'petal_white', 4)


def patch(F, b, ramp, x=None, y=None):
    """A square of other cloth sewn on where there was a hole."""
    x = CX + F.s * F.sw * .62 if x is None else x; y = F.sy + 34 if y is None else y; m = b.part(poly([(x - 8, y - 6), (x + 7, y - 8), (x + 9, y + 6), (x - 7, y + 8)], False), ramp, amb=.40)
    for u in (-5, 0, 5): b.flat(stroke([(x + u, y - 9), (x + u + .4, y - 5.4)], 1.2), 'fur_cream', 3); b.flat(stroke([(x + u, y + 5.4), (x + u + .4, y + 9)], 1.2), 'fur_cream', 2)
    for v in (-3, 3): b.flat(stroke([(x - 10, y + v), (x - 6, y + v)], 1.2), 'fur_cream', 3); b.flat(stroke([(x + 6, y + v), (x + 10, y + v)], 1.2), 'fur_cream', 2)


def cardbox(F, b, ramp='leather'):
    """The strap of a box of cards across the chest, and a card or two looking out of a breast pocket."""
    s, y = F.s, F.sy; st = b.part(stroke([(CX - s * 34, y + 2), (CX - s * 12, y + 22), (CX + s * 14, y + 46), (CX + s * 30, FH + 4)], 7.4), ramp, (CX - 14, y + 14), (54, 60), amb=.40)
    b.line([(CX - s * 34, y + 2), (CX - s * 12, y + 22), (CX + s * 14, y + 46), (CX + s * 30, FH + 4)], -1, 1.0, 1.0, clip=shrink(st)); x, yy = CX - s * 6, y + 27.5; b.part(poly([(x - 6, yy - 6), (x + 6, yy - 6), (x + 6, yy + 6), (x - 6, yy + 6)], False), 'brass', amb=.46); b.flat(box(x - 3, yy - 3, x + 3, yy + 3), ramp, 1)


def feather(F, b, x, y, ramp, a=-.6, ln=30):
    """A feather standing in a hat band."""
    x1, y1 = x + ln * math.sin(a), y - ln * math.cos(a); mx, my = (x + x1) / 2 + ln * .16 * math.cos(a), (y + y1) / 2 + ln * .16 * math.sin(a); q = spl([(x, y), (mx, my), (x1, y1)], False, 10); m = np.zeros((A.H, A.W), bool)
    for i, (u, v) in enumerate(q): k = i / (len(q) - 1); m |= oval(u, v, 4.6 * math.sin(math.pi * min(1, k * .94 + .1)) + .8, 4.6 * math.sin(math.pi * min(1, k * .94 + .1)) + .8)
    m = b.part(m, ramp, amb=.36); b.line(q, 1, 1.2, .8, clip=m, smooth=False)
    for i in range(3, len(q) - 2, 3): u, v = q[i]; b.line([(u, v), (u - 3.5 * math.cos(a) - 2 * math.sin(a), v - 3.5 * math.sin(a) + 2 * math.cos(a))], -1, 1.1, .7, clip=m)
