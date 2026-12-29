"""1.25.0: whoever has a name, and what nobody else has: the shopkeepers, the regulars at the Gilded Hand, the masters of the Ring, Wren. Read by
art360_faces.py, which paints them. FACE[name] sets what matters by hand; the rest comes from the recipe of the small figure and their own dice.

  over(F, b)     on the clothes, before the hair that falls over them        under(F, b)   on the face, before the hair
  behind(F, b)   behind the neck and the body                                extra(F, b)   last of all, on the head
"""
import math
import numpy as np
import art350_rivals as A
import art360_parts as Q
from art350_rivals import CX, FH, spl, poly, oval, box, stroke, grow, shrink, lock, braid, fur
from art360_parts import P, L, M, flow, whisk, curl, button, feather, pocket

FACE = {}


def named(name, **kw): FACE[name] = kw


def recolor(b, m, a, z):
    """What lies in m and is of ramp a becomes ramp z, as light or dark as it was."""
    q = m & b.on(a); b.r[q] = b.id(z); return q


def smudge(b, x, y, rx, ry, ramp, t, rot=0.0, thin=2):
    m = oval(x, y, rx, ry, rot) & b.face & b.on(b.skin); b.flat(m & ((A.XX.astype(int) + A.YY.astype(int)) % thin == 0), ramp, t); return m


def scar(b, pts): b.line([(x + 1.2, y + .4) for x, y in pts], -1, 1.6, 1.0, clip=b.face); b.flat(stroke(pts, 1.5, 1.0) & b.face & b.on(b.skin), b.skin, 4)


def streak(F, b, pts, w=9, s=1):
    """The white lock both the Vanes have."""
    m = L(F, b, pts, w, 3, s, 'salt'); return m


def pencil(F, b, s=1, ramp='petal_yellow'):
    """Behind the ear."""
    x = CX + s * (F.w + 1); b.part(stroke([(x - s * 9, 62), (x + s * 7, 78)], 3.6), ramp, amb=.40); b.part(stroke([(x + s * 7, 78), (x + s * 9.6, 80.6)], 3.2, 1.0), 'wood_light', amb=.5); b.px(x + s * 10, 81, 'ink', 0); b.part(stroke([(x - s * 11, 60), (x - s * 9, 62)], 3.8), 'leaf_blossom', amb=.42)


def epaulettes(F, b, ramp='gold'):
    y, w = F.sy, F.sw
    for sx in (-1, 1):
        b.part(poly([(CX + sx * w * .62, y - 1), (CX + sx * w * .98, y + 7), (CX + sx * w * 1.05, y + 16), (CX + sx * w * .66, y + 10)]), ramp, amb=.44)
        for k in range(7): x = CX + sx * (w * .68 + k * 3.6); b.part(stroke([(x, y + 10 + k * .9), (x + sx * .6, y + 18 + k * .9)], 3.0, 2.4), ramp, amb=.46)


def plate(F, b, ramp='steel'):
    """A gorget and the top of a breastplate."""
    y = F.sy; m = b.part(poly([(CX - 30, y + 2), (CX - 15, y - 3), (CX, y + 2), (CX + 15, y - 3), (CX + 30, y + 2), (CX + 27, y + 20), (CX + 20, FH + 6), (CX - 20, FH + 6), (CX - 27, y + 20)]), ramp, (CX - 12, y + 10), (44, 56), amb=.36)
    b.line([(CX, y + 12), (CX, FH)], 1, 2.0, 1.4, clip=m); b.line([(CX + 2, y + 12), (CX + 2, FH)], -1, 1.2, 1.0, clip=m); g = b.part(stroke([(CX - 21, y - 5), (CX - 13, y + 5), (CX, y + 9), (CX + 13, y + 5), (CX + 21, y - 5)], 8.6), ramp, amb=.44); b.line([(CX - 18, y - 1), (CX - 11, y + 7), (CX, y + 11), (CX + 11, y + 7), (CX + 18, y - 1)], -1, 1.1, clip=g)
    for x in (-24, 24): button(b, CX + x, y + 13, 'brass', 2.0)
    return m


def highcollar(F, b, ramp, lining, edge=None):
    """A collar that stands up behind the head."""
    y = F.sy
    for sx in (-1, 1):
        o = [(6, y + 8), (22, y - 26), (40, y - 38), (58, y - 46), (57, y - 26), (50, y - 6), (40, y + 10)]; i = [(8, y + 8), (23, y - 22), (39, y - 32), (53, y - 39), (51, y - 22), (43, y - 4), (34, y + 8)]
        b.part(poly([(CX + sx * x, yy) for x, yy in o], False), ramp, (CX - 16, y - 30), (86, 62), amb=.34); b.part(poly([(CX + sx * x, yy) for x, yy in i], False), lining, (CX - 10, y - 24), (70, 50), amb=.26)
        if edge: b.flat(stroke([(CX + sx * x, yy) for x, yy in o[1:]], 1.8, None, False), edge, 3)


# ==================================================================== the keepers of the shops
def _hesper(F, b):
    """A shawl with a fringe, a brooch, strings of beads."""
    y = F.sy
    for sx in (-1, 1):
        m = b.part(poly([(CX + sx * 15, y - 6), (CX + sx * 38, y - 1), (CX + sx * 54, y + 8), (CX + sx * 61, y + 23), (CX + sx * 46, y + 29), (CX + sx * 24, y + 27), (CX + sx * 3, y + 23), (CX + sx * 7, y + 10)]), 'cloth_purple', (CX - 18, y + 4), (78, 40), amb=.36)
        Q.pattern(F, b, m, 'cloth_purple', 'figure'); e = spl([(CX + sx * 61, y + 22), (CX + sx * 46, y + 28), (CX + sx * 24, y + 26), (CX + sx * 3, y + 22)], False, 6)
        for i, (x, yy) in enumerate(e): b.flat(stroke([(x, yy), (x + sx * .6, yy + 6)], 1.6, 1.0), 'gold', 3 if i % 2 else 2)
        b.flat(stroke([(x, yy - 1.5) for x, yy in e], 2.0, None, False), 'gold', 2)
        flow(F, b, m, [[(22, y), (34, y + 11), (36, y + 25)], [(38, y + 1), (49, y + 12), (52, y + 24)]], -1, 1.7, .8, sx)
    for r_, k, ramp in ((14, 9, 'leaf_teal'), (17, 15, 'gold')):
        q = spl([(CX - r_ - 3, y - 6), (CX - r_ * .7, y + k * .5), (CX, y + k), (CX + r_ * .7, y + k * .5), (CX + r_ + 3, y - 6)], False, 4)
        for x, yy in q: b.part(oval(x, yy, 2.3, 2.3), ramp, amb=.5)
    b.part(oval(CX, y + 25, 6.2, 5.6), 'gold', amb=.48); b.part(oval(CX, y + 25, 3.6, 3.2), 'leaf_teal', amb=.52); b.px(CX - 2, y + 23, 'petal_white', 4)


named('keeper_market', outfit='tunic', neck=None, v=1, s=1, w=29.6, jaw=.92, chin=2, eyes='narrow', brow=(7, -1.2, 2.2, 3.0, 0), brow_up=-2, nose=('hook', .95), mouth=('smirk', 9), lips=('petal_red', 1), earring=('gold', 1), over=_hesper, weave=None, turn=0, pose=(math.radians(2),), mole=False, blush=None,
      extra=lambda F, b: streak(F, b, [(-1, 38), (-13, 41), (-23, 52), (-24, 64), (-32, 77), (-31, 92)], 9))


def _nell(F, b):
    """A spoon and a whisk in the pocket, flour everywhere."""
    y = F.sy; b.part(stroke([(CX - 6, y + 38), (CX - 8, y + 22)], 2.6), 'wood_light', amb=.4); b.part(oval(CX - 8.4, y + 18, 4.2, 5.4), 'wood_light', amb=.42); b.part(stroke([(CX + 7, y + 38), (CX + 8, y + 27)], 2.4), 'silver', amb=.42)
    for d in (-3.4, 0, 3.4): b.flat(stroke([(CX + 8, y + 27), (CX + 8 + d * 1.3, y + 20), (CX + 8, y + 14)], 1.2), 'silver', 3 if d <= 0 else 2)
    pocket(F, b, CX - 15, y + 35, 30, 22, F.coat, False)
    d = np.random.RandomState(8)
    for x, yy, r in ((CX + 40, y + 22, 8), (CX - 43, y + 32, 7)):
        for _ in range(26): a, k = d.uniform(0, 6.3), d.uniform(0, 1) ** .8; b.flat(oval(x + r * k * math.cos(a), yy + r * .7 * k * math.sin(a), .9 if k > .5 else 1.3, .9 if k > .5 else 1.1) & b.on(F.shirt), 'petal_white', 3 if k < .5 else 1)


def _flour(F, b): smudge(b, CX + 19, 91, 5.6, 3.0, 'petal_white', 3, -.3); smudge(b, CX - 2, 88, 2.4, 2.0, 'petal_white', 4)


named('keeper_bakery', w=32.6, jaw=1.0, cheeks=.06, chin=-1, long=-1, eyes='round', eye_big=.94, look=(0, 0), lash=1.5, brow=(6.4, -.6, 3.0, 2.6, 1), brow_up=0, brow_y=69, nose=('button', .95), mouth=('smile', 8.8), warm=True, blush=('leaf_red', 4), weave='thin', v=5, over=_nell, extra=_flour, pose=(math.radians(-3),), turn=0, earring=None)


def _mirin(F, b):
    """A strap of small corked bottles, a sprig pinned at the shoulder."""
    y = F.sy; q = spl([(CX + 34, y + 2), (CX + 14, y + 20), (CX - 12, y + 40), (CX - 30, FH + 4)], False, 12); b.part(stroke(q, 7.6, None, False), 'leather', (CX - 6, y + 14), (48, 56), amb=.42); b.line(q, -1, 1.0, 1.0, clip=b.on('leather'), smooth=False)
    for t, ramp in ((7, 'petal_red'), (14, 'magic_green'), (21, 'crystal_blue'), (28, 'magic_gold')):
        x, yy = q[t]; b.part(oval(x, yy + 9.5, 5.0, 5.8), ramp, (x - 1.6, yy + 7), (7, 8), amb=.44); b.flat(oval(x, yy + 7.6, 3.4, 1.2), ramp, 4); b.part(poly([(x - 2.2, yy + 1), (x + 2.2, yy + 1), (x + 2.2, yy + 5), (x - 2.2, yy + 5)], False), 'silver', amb=.5); b.part(poly([(x - 2.4, yy - 2.4), (x + 2.4, yy - 2.4), (x + 2.4, yy + 1.4), (x - 2.4, yy + 1.4)], False), 'wood_light', amb=.46); b.px(x - 2, yy + 11, 'petal_white', 4)
    x0, y0 = CX - 33, y + 18; b.flat(stroke([(x0 + 2, y0 + 12), (x0, y0), (x0 - 4, y0 - 11)], 1.5), 'leaf', 1)
    for k, (dx, dy, a) in enumerate(((-5, -9, -.9), (3, -10, .7), (-6, -3, -.5), (4, -4, .5), (-4, 3, -.4), (5, 3, .4))): b.part(oval(x0 + dx, y0 + dy, 4.8, 2.3, a), 'leaf', amb=.42)
    b.part(oval(x0 + 1, y0 + 9, 2.4, 2.4), 'brass', amb=.5)


named('keeper_apoth', w=27.8, jaw=.94, chin=1, long=2, eyes='sleepy', lash=1, look=(1, 0), brow=(6.6, .3, 1.8, 2.4, 1), brow_up=0, nose=('long', .95), mouth=('smile', 7), blush=('leaf_red', 4), weave=None, s=-1, v=0, over=_mirin, earring=('silver', 0), turn=1, pose=(math.radians(3),), nw=9.6,
      extra=lambda F, b: smudge(b, CX - 17, 96, 4.4, 2.6, 'leaf', 2, .4))


def _bram(F, b):
    """Tongs in the pocket, burns in the leather."""
    y = F.sy
    for d in (-3, 3): b.part(stroke([(CX + 6 + d, y + 40), (CX + 6 + d * .4, y + 26), (CX + 6 - d * 1.2, y + 16)], 2.8), 'iron', amb=.38)
    pocket(F, b, CX - 15, y + 35, 30, 22, F.coat, False)
    for x, yy, r in ((CX - 20, y + 30, 3.6), (CX + 20, y + 44, 3), (CX - 22, y + 50, 2.6)): b.flat(oval(x, yy, r, r * .8) & b.on('leather'), 'coal', 1); b.flat(oval(x, yy, r * .5, r * .4) & b.on('coal'), 'coal', 0)


def _ring(F, b):
    """The iron ring he forged for his own beard."""
    y = 131.0; b.part(poly([(CX - 9, y), (CX + 9, y), (CX + 7, y + 12), (CX, y + 18), (CX - 7, y + 12)]), F.hr, amb=.36); b.line([(CX - 2, y + 4), (CX - 1, y + 15)], -1, 1.3, .7); b.part(poly([(CX - 9.6, y - 5), (CX + 9.6, y - 5), (CX + 9, y + 3), (CX - 9, y + 3)], False), 'iron', amb=.44); b.line([(CX - 8, y - 1), (CX + 8, y - 1)], 1, 1.4)
    scar(b, [(CX + 20, 60), (CX + 17, 70), (CX + 20, 77)]); smudge(b, CX - 20, 92, 5, 2.6, 'coal', 1, .3); smudge(b, CX + 10, 57, 6, 2.4, 'coal', 1, -.2)


named('keeper_smith', w=34.6, jaw=1.2, cheeks=.03, chin=0, long=1, sw=70, nw=17, eyes='narrow', eye_big=.96, brow=(8, .8, 1.2, 5.2, 1), brow_up=0, brow_y=71, nose=('broad', 1.32), earring=('iron', 0), v=2, weave=None, over=_bram, extra=_ring, turn=0, pose=(0,), blush=None)


def _odette(F, b):
    """Her tape round her neck, pins on her chest."""
    y = F.sy
    for sx in (-1, 1):
        m = b.part(poly([(CX + sx * 16, y - 7), (CX + sx * 22, y - 5), (CX + sx * 25, y + 20), (CX + sx * 24, FH + 4), (CX + sx * 17, FH + 4), (CX + sx * 18, y + 20)], False), 'petal_yellow', (CX - 10, y + 10), (50, 60), amb=.44)
        for k in range(12): yy = y + 2 + k * 4.4; b.flat(stroke([(CX + sx * 18, yy), (CX + sx * (20.6 if k % 3 else 23), yy)], 1.1) & shrink(m), 'ink', 1)
    for x, yy, r in ((CX + 34, y + 20, 'petal_red'), (CX + 38, y + 24, 'crystal_blue'), (CX + 33, y + 27, 'petal_white')): b.flat(stroke([(x, yy), (x + 4, yy + 5)], 1.0), 'silver', 3); b.part(oval(x, yy, 1.9, 1.9), r, amb=.54)


def _needle(F, b):
    """A needle through the bun, its thread still in it; the chain of her glasses."""
    b.flat(stroke([(CX - 21, 33), (CX + 21, 18)], 1.6, 1.0), 'silver', 4); b.flat(stroke([(CX + 19, 19), (CX + 29, 27), (CX + 25, 40), (CX + 32, 52)], 1.3, 1.0), 'petal_red', 2)
    for sx in (-1, 1):
        for x, y in spl([(CX + sx * 28, 84), (CX + sx * 33, 96), (CX + sx * 31, 110), (CX + sx * 22, 120)], False, 5): b.px(x, y, 'gold', 3 if int(y) % 2 else 1)
    for sx in (-1, 1): m = stroke([(CX + sx * 9, 76.5), (CX + sx * 15, 74), (CX + sx * 22, 76)], 2.6) & b.face & b.on(b.skin); b.flat(m, 'petal_violet', 1)


named('keeper_outfit', w=28.4, jaw=.84, chin=2, hair='bun', v=2, weave='figure', eyes='round', eye_big=.96, look=(0, 1), lash=2.5, brow=(7, -1.4, 2.8, 2.4, 0), brow_up=-3, nose=('button', .9), mouth=('lips', 9), lips=('petal_red', 2), lens=2, earring=('gold', 2, 'gold'), over=_odette, extra=_needle, turn=-1, pose=(math.radians(-3),), mole=False)


def _lumen(F, b):
    """Three cards in the breast pocket, gold along the lapels."""
    y = F.sy; x0, y0 = CX + 35, y + 30
    for a, r in ((-.35, 'petal_red'), (0.0, 'cloth_teal'), (.35, 'gold')): c, s_ = math.cos(a), math.sin(a); f = lambda u, v: (x0 + u * c - v * s_, y0 + u * s_ + v * c); b.part(poly([f(-5, -14), f(5, -14), f(5, 4), f(-5, 4)], False), 'fur_cream', amb=.5); b.flat(poly([f(-3.2, -12), f(3.2, -12), f(3.2, 2), f(-3.2, 2)], False), r, 2)
    b.part(poly([(x0 - 10, y0), (x0 + 11, y0 - 3), (x0 + 11, y0 + 3), (x0 - 10, y0 + 6)], False), F.coat, amb=.48)
    for sx in (-1, 1): b.flat(stroke([(CX + sx * 27, y - 1), (CX + sx * 33, y + 12), (CX + sx * 25, y + 15), (CX + sx * 13, y + 43)], 1.6, None, False), 'gold', 3 if sx < 0 else 2)


def _monocle(F, b):
    for sx in (-1, 1):
        for q, w in (([(24, 60), (30, 68), (29, 82)], 8), ([(26, 52), (31, 60), (30, 72)], 6)): L(F, b, q, w, 3, sx, 'hair_gray')
    x, y = CX + 15.4, 82; m = oval(x, y, 10.6, 10.4); e = m & ~shrink(m, 1); b.flat(e, 'gold', 3); b.flat(grow(e) & ~m, 'gold', 1); b.flat(stroke([(x - 5, y + 4), (x - 1, y - 3)], 1.4) & shrink(m, 2) & b.on(b.skin), 'petal_white', 4)
    for i, (u, v) in enumerate(spl([(x + 9, y + 5), (x + 19, y + 16), (x + 17, y + 30), (x + 9, y + 42)], False, 9)): b.px(u, v, 'gold', 4 if i % 3 == 0 else 2)


named('keeper_exchange', w=28.8, jaw=1.0, chin=2, long=3, neck='cravat', v=1, eyes='narrow', eye_dx=15.4, brow=(7, -.6, 2.0, 3.6, 0), brow_up=-3, s=1, nose=('hook', 1.05), mouth=('smirk', 8), weave=None, over=_lumen, extra=_monocle, turn=0, pose=(math.radians(-2),), blush=None)


def _thrum(F, b):
    """A towel on his shoulder."""
    y = F.sy; m = b.part(poly([(CX + 22, y - 3), (CX + 46, y + 4), (CX + 52, y + 22), (CX + 50, y + 50), (CX + 30, y + 52), (CX + 27, y + 24)]), 'petal_white', (CX + 30, y + 10), (24, 48), amb=.34)
    for yy in (y + 38, y + 44): b.flat(stroke([(CX + 30, yy + 2), (CX + 51, yy)], 2.0) & shrink(m), 'petal_red', 2)
    b.line([(CX + 36, y + 6), (CX + 38, y + 26), (CX + 37, y + 48)], -1, 1.6, .8, clip=m); b.line([(CX + 45, y + 12), (CX + 45, y + 34)], -1, 1.4, .7, clip=m)


def _walrus(F, b):
    smudge(b, CX, 90, 5.6, 3.8, 'leaf_red', 3); b.flat(stroke([(CX - 7, 105), (CX, 107), (CX + 7, 105)], 3.2) & b.face, 'petal_red', 0); b.flat(stroke([(CX - 5, 108.4), (CX, 109.6), (CX + 5, 108.4)], 1.8) & b.face, F.sk, 3)
    for sx in (-1, 1):
        q = P(F, b, [(-.5, 94), (9, 92), (19, 95), (28, 94), (32, 86), (34, 98), (28, 107), (19, 109), (9, 105), (0, 102)], F.hr, sx, c=(CX + sx * 12 - 5, 94), r=(26, 19), amb=.40); flow(F, b, q, [[(2, 98), (12, 101), (24, 101)], [(6, 95), (16, 98), (28, 97)], [(5, 102), (13, 105.4)]], -1, 1.3, .7, sx); flow(F, b, q, [[(8, 97.6), (18, 100), (28, 99.4)]], 1, 1.3, .6, sx)


named('keeper_tavern', w=34.2, jaw=1.1, cheeks=.07, chin=1, long=3, hair='bald', beard='none', no_mouth=True, nose_y=90, sw=68, nw=16, eyes='soft', eye_big=.92, warm=True, look=(0, 0), brow=(8, -.2, 2.0, 5.0, 1), brow_up=0, brow_y=69, nose=('broad', 1.3), blush=('leaf_red', 3), v=1, weave=None, over=_thrum, extra=_walrus, turn=0, pose=(math.radians(3),))


def _dory(F, b):
    """Steel at the throat and one shoulder, a red cloak on the other."""
    y, w = F.sy, F.sw; plate(F, b)
    o = [(26, y - 1), (w * .60, y - 1), (w * .86, y + 4), (w * 1.04, y + 14), (w * 1.09, y + 25), (w * .99, y + 32), (w * .77, y + 31), (30, y + 23), (24, y + 11)]      # the shoulder in steel: one shape round it, and the edges of its plates
    m = b.part(poly([(CX - x, yy) for x, yy in o]), 'steel', (CX - w * .72, y + 7), (44, 32), amb=.36)
    for q in ([(27, y + 8), (w * .62, y + 7), (w * .84, y + 12), (w * 1.0, y + 21)], [(29, y + 15), (w * .60, y + 15), (w * .80, y + 20), (w * .96, y + 29)]): b.line([(CX - x, yy) for x, yy in q], -2, 1.4, 1.2, clip=m); b.line([(CX - x, yy + 1.8) for x, yy in q], 1, 1.3, 1.0, clip=m)
    for x, yy in ((30, y + 4), (31, y + 12), (33, y + 19)): button(b, CX - x, yy, 'brass', 1.9)
    m = b.part(poly([(CX + 14, y - 5), (CX + 36, y - 2), (CX + w * .96, y + 8), (CX + w * 1.12, y + 24), (CX + w * 1.08, y + 31), (CX + w * .84, y + 33), (CX + w * .60, y + 31), (CX + 25, y + 26), (CX + 17, y + 14)]), 'cloth_red', (CX + 20, y + 4), (56, 40), amb=.34); flow(F, b, m, [[(22, y + 2), (28, y + 14), (30, y + 27)], [(33, y + 1), (42, y + 14), (44, y + 31)], [(43, y + 4), (54, y + 16), (56, y + 30)]], -1, 2.0, 1.0, 1); b.line([(CX + 25, y + 24), (CX + w * .60, y + 29), (CX + w * .84, y + 31), (CX + w * 1.08, y + 29)], -2, 1.2, 1.0, clip=m)
    b.part(oval(CX + 20, y + 4, 6.4, 6.4), 'gold', amb=.46); b.part(oval(CX + 20, y + 4, 3.2, 3.2), 'petal_blue', amb=.5)


named('keeper_guild', w=29.6, jaw=1.0, chin=1, neck=None, v=2, s=1, eyes='round', eye_big=.92, look=(0, 0), lash=1, brow=(7.4, .7, 1.4, 3.6, 0), brow_up=-2, nose=('long', 1.0), mouth=('smirk', 9.5), lips=None, earring=('gold', 0), weave=None, over=_dory, extra=lambda F, b: scar(b, [(CX - 22, 64), (CX - 18, 74), (CX - 19, 92), (CX - 14, 98)]), turn=0, pose=(math.radians(-2),))


def _corvin(F, b):
    """Silver thread on the lapels, a cravat with a stone in it."""
    y = F.sy
    for sx in (-1, 1):
        for q in ([(20, y + 2), (26, y + 10), (20, y + 18), (15, y + 30)], [(26, y + 10), (31, y + 9)], [(20, y + 18), (27, y + 17)]): b.flat(stroke([(CX + sx * x, yy) for x, yy in q], 1.3, 1.0), 'silver', 3 if sx < 0 else 2)


named('keeper_rival', w=27.6, jaw=.94, chin=3, long=4, hair='long', v=3, s=1, neck='cravat', scarf='cloth_gray', eyes='narrow', brow=(7.4, 1.4, 1.6, 3.2, 0), brow_up=-3, nose=('hook', 1.1), mouth=('smirk', 9), weave=None, behind=lambda F, b: highcollar(F, b, 'cloth_purple', 'cloth_black', 'silver'), over=_corvin, turn=0, pose=(math.radians(2),), blush=None, trim='silver',
      extra=lambda F, b: streak(F, b, [(0, 40), (-12, 44), (-26, 62), (-31, 84), (-34, 108)], 8))


def _tobin(F, b):
    """The strap of his bag, a whistle, a badge with wings."""
    y = F.sy; q = [(CX - 38, y + 2), (CX - 14, y + 24), (CX + 12, y + 46), (CX + 26, FH + 4)]; m = b.part(stroke(q, 7.0), 'leather', (CX - 14, y + 14), (54, 60), amb=.42); b.line(q, -1, 1.0, 1.0, clip=shrink(m))
    x, yy = CX - 27, y + 30
    for sx in (-1, 1): m = b.part(poly([(x + sx * 2, yy - 1), (x + sx * 8, yy - 6), (x + sx * 15, yy - 7), (x + sx * 13, yy - 2), (x + sx * 10, yy + 1), (x + sx * 3, yy + 3)]), 'gold', amb=.46); b.line([(x + sx * 4, yy + 1), (x + sx * 12, yy - 4)], -1, 1.0, .7, clip=m)
    b.part(oval(x, yy, 3.8, 4.4), 'gold', amb=.5); b.part(oval(x, yy, 1.8, 2.2), 'petal_blue', amb=.5)


named('keeper_stable', w=29.4, jaw=.98, chin=0, long=1, v=1, eyes='round', eye_big=1.0, look=(1, 0), brow=(6.6, -.4, 2.8, 3.2, 1), brow_up=-2, nose=('up', 1.0), mouth=('teeth', 8.6), blush=('leaf_red', 4), weave=None, over=_tobin, extra=lambda F, b: pencil(F, b, 1), turn=0, pose=(math.radians(-4),), patch=None)


def _halvard(F, b):
    """The hall's red coat: gold at the shoulders, two rows of buttons, the medal every steward has worn."""
    y = F.sy
    b.part(poly([(CX - 17, y - 5), (CX + 17, y - 5), (CX + 14, FH + 4), (CX - 14, FH + 4)], False), 'cloth_red', (CX - 8, y + 10), (36, 60), amb=.40); epaulettes(F, b)
    for sx in (-1, 1): b.flat(stroke([(CX + sx * 15.5, y + 4), (CX + sx * 13.5, FH + 4)], 1.8, None, False), 'gold', 3 if sx < 0 else 2); [button(b, CX + sx * 9, y + 18 + k * 12, 'gold', 2.4) for k in range(3)]
    b.part(stroke([(CX - 17, y - 7), (CX - 9, y + 1), (CX, y + 3), (CX + 9, y + 1), (CX + 17, y - 7)], 9.6), 'cloth_red', amb=.42); b.flat(stroke([(CX - 19, y - 9), (CX - 10, y - 2.6), (CX, y - 1), (CX + 10, y - 2.6), (CX + 19, y - 9)], 1.8, None, True), 'gold', 3); b.flat(stroke([(CX - 15, y - 1), (CX - 8, y + 5.4), (CX, y + 7), (CX + 8, y + 5.4), (CX + 15, y - 1)], 1.5), 'gold', 2)
    x, yy = CX + 33, y + 30; b.part(poly([(x - 5, yy - 9), (x + 5, yy - 10), (x + 3, yy + 1), (x - 3, yy + 1)], False), 'petal_white', amb=.5); b.flat(stroke([(x, yy - 9), (x, yy + 1)], 2.4), 'petal_blue', 2); b.part(poly([(x + (6.4 if k % 2 else 3.2) * math.sin(k * math.pi / 5), yy + 6 - (6.4 if k % 2 else 3.2) * math.cos(k * math.pi / 5)) for k in range(10)], False), 'gold', amb=.5)


named('keeper_arena', w=28.8, jaw=1.08, chin=1, long=4, hair='sidepart', v=0, s=-1, neck=None, eyes='narrow', eye_big=.94, look=(0, 0), brow=(7.6, .9, 1.4, 4.0, 1), brow_up=0, nose=('long', 1.15), weave=None, over=_halvard, turn=0, pose=(0,), blush=None)


def _odell(F, b):
    """Curls over his ears and a brooch cut like a card."""
    y = F.sy; x, yy = CX - 31, y + 26; b.part(poly([(x - 5, yy - 7), (x + 5, yy - 7), (x + 5, yy + 7), (x - 5, yy + 7)], False), 'gold', amb=.46); b.flat(poly([(x, yy - 4.6), (x + 3, yy), (x, yy + 4.6), (x - 3, yy)], False), 'petal_blue', 2)


def _sides(F, b):
    r = np.random.RandomState(4)
    for sx in (-1, 1):
        for x, y, q in ((31, 62, 7.4), (35, 72, 7.8), (35, 84, 7.6), (32, 94, 6.4)): curl(F, b, CX + sx * x * F.w / 30, y, q + r.uniform(-.6, .6), r.choice((-.4, .4)))
    whisk(F, b, 0, -1)


named('keeper_hall', w=28.4, jaw=.96, chin=1, long=3, hair='bald', v=0, s=1, neck='bow', scarf='cloth_yellow', eyes='round', eye_big=.94, look=(0, 0), brow=(7, -.8, 2.6, 3.4, 1), brow_up=-2, brow_y=67, nose=('long', 1.1), beard='moustache', no_beard=True, mouth=('smile', 8), warm=True, weave=None, over=_odell, under=_sides, turn=0, pose=(math.radians(3),))


# ==================================================================== who sits at the Gilded Hand's tables: cards in hand
def _jory(F, b):
    y = F.sy
    for x, yy, r in ((CX - 12, y + 26, 4.6), (CX + 10, y + 30, 3.4), (CX - 4, y + 22, 2.4)): m = oval(x, yy, r, r * .8) & b.on('cloth_white'); b.flat(m & ((A.XX.astype(int) + A.YY.astype(int)) % 2 == 0), 'wood', 2)


named('player_jory', w=29.4, jaw=.96, chin=-1, cheeks=.03, long=-2, sw=49, eyes='round', eye_big=1.04, look=(1, 0), brow=(6, -.6, 2.6, 2.8, 1), brow_up=-2, nose=('up', .95), mouth=('smirk', 8), blush=('leaf_red', 4), v=0, weave=None, over=_jory, turn=0, pose=(math.radians(-4),), cards=('cloth_yellow', 24, 18, 'cloth_yellow', 'cloth_green', -1, .92))
named('player_petra', w=28.0, jaw=.82, chin=2, eyes='narrow', look=(2, 0), lash=2, brow=(6.6, .6, 1.6, 2.6, 0), brow_up=-3, nose=('button', .85), mouth=('smirk', 8.6), lips=('clay', 1), v=2, s=1, weave=None, turn=0, pose=(math.radians(3),), cards=('reed', 23, 17, 'leather', 'cloth_red', -1, .90), blush=None)


def _wyn(F, b):
    """An apple in the band of his hat, a straw between his teeth."""
    x, y = CX + 25, 41; b.part(oval(x + 7, y - 6, 5.4, 2.6, -.5), 'leaf', amb=.44); b.part(oval(x, y, 6.6, 6.2), 'petal_red', (x - 2, y - 3), (9, 8.4), amb=.42); b.flat(stroke([(x, y - 5), (x + 1, y - 9)], 1.4), 'bark', 1); b.px(x - 3, y - 2, 'petal_white', 4); b.px(x - 2, y - 3, 'petal_white', 4)
    m = stroke([(CX + 7, 103), (CX + 20, 106), (CX + 36, 100)], 2.6, 2.0); b.flat(m, 'straw', 0); b.flat(stroke([(CX + 7, 103), (CX + 20, 106), (CX + 36, 100)], 1.3, 1.0), 'straw', 3); b.part(oval(CX + 38, 98.6, 6.0, 2.8, -.45), 'straw', amb=.44)


named('player_wyn', w=32.6, jaw=1.06, cheeks=.06, chin=-1, long=-1, eyes='round', eye_big=.98, look=(0, 0), brow=(7, -.4, 2.4, 3.8, 1), brow_up=0, nose=('button', 1.15), mouth=('smile', 9), warm=True, blush=('leaf_red', 4), v=3, weave='check', band='cloth_red', turn=0, extra=_wyn, pose=(math.radians(2),), cards=('cloth_blue', 28, 21, 'cloth_blue', 'cloth_orange', -1, 1.04))


def daisy(b, x, y, r=5.0, petal='petal_white', heart='petal_yellow'):
    for k in range(7): a = k * math.pi * 2 / 7 + .3; b.part(oval(x + math.cos(a) * r, y + math.sin(a) * r, r * .72, r * .46, a), petal, amb=.5)
    b.part(oval(x, y, r * .52, r * .52), heart, amb=.5)


named('player_tamsin', w=29.6, jaw=.88, chin=0, cheeks=.03, long=-1, eyes='round', eye_big=1.04, look=(0, 0), lash=1.5, brow=(6.2, -.6, 2.6, 2.6, 1), brow_up=0, nose=('up', .85), mouth=('smile', 8.4), warm=True, lips=None, blush=('leaf_red', 4), v=0, weave='dots', turn=0, pose=(math.radians(4),), earring=None, extra=lambda F, b: (daisy(b, CX - 27, 52), daisy(b, CX - 19, 43, 3.8)), cards=('cloth_yellow', 24, 17, 'cloth_white', 'cloth_teal', -1, .90))


def _garrick(F, b):
    """An anchor on his neck."""
    x, y = CX + 8, 113
    for q in ([(x, y - 5), (x, y + 4)], [(x - 4, y + 1), (x, y + 5), (x + 4, y + 1)], [(x - 2.6, y - 2.6), (x + 2.6, y - 2.6)]): b.flat(stroke(q, 1.3) & b.on(F.sk), 'cloth_navy', 0)


def _navy(F, b, m): recolor(b, m & ((A.YY.astype(int) + np.abs(A.XX.astype(int) - CX) // 6) % 12 < 5), 'cloth_white', 'cloth_navy')


named('player_garrick', cloth=_navy, w=33.0, jaw=1.24, cheeks=.02, chin=0, sw=68, nw=17, eyes='narrow', look=(0, 0), brow=(8, .9, 1.0, 4.8, 0), brow_up=0, nose=('broad', 1.25), mouth=('smirk', 10), v=3, weave=None, band='cloth_navy', over=_garrick, earring=('gold', 1, None, False), s=1, turn=0, pose=(math.radians(-2),), extra=lambda F, b: scar(b, [(CX - 24, 88), (CX - 14, 96)]), cards=('cloth_white', 31, 23, 'cloth_navy', 'cloth_red', -1, 1.10), blush=None)


def _brenna(F, b):
    """The frog that goes where she goes."""
    x, y = CX + 45, F.sy + 2; b.part(oval(x, y, 12, 8.6), 'leaf', (x - 4, y - 5), (16, 13), amb=.36); b.part(oval(x, y + 3.4, 8, 4), 'reed', amb=.5)
    for d in (-6, 6): b.part(oval(x + d, y - 8, 4.4, 4.2), 'leaf', amb=.42); b.flat(oval(x + d, y - 8.4, 2.6, 2.4), 'gold', 3); b.flat(oval(x + d, y - 8.4, 1.5, 1.0), 'ink', 0)
    b.flat(stroke([(x - 7, y - 1), (x, y + 1.4), (x + 7, y - 1)], 1.3), 'leaf', 0)
    for d in (-9, 9): b.part(oval(x + d, y + 7, 4.4, 2.4), 'leaf', amb=.44)


named('player_brenna', w=32.4, jaw=1.0, cheeks=.05, chin=0, eyes='sleepy', look=(1, 0), lash=1, brow=(7, -.2, 2.2, 3.2, 0), brow_up=0, nose=('broad', 1.0), mouth=('smile', 9), lips=('clay', 2), blush=('leaf_red', 4), v=2, weave=None, band='fur_cream', over=_brenna, turn=0, pose=(math.radians(2),), cards=('cloth_brown', 28, 21, 'reed', 'cloth_green', -1, .98))


def _fenn(F, b):
    """Small mushrooms grow on his shoulder. He says they were there when he bought the coat."""
    y = F.sy
    for x, yy, r, ramp in ((CX + F.sw * .50, y + 1, 4.4, 'leaf_teal'), (CX + F.sw * .66, y + 2, 6.6, 'petal_violet'), (CX + F.sw * .85, y + 8, 5.2, 'leaf_teal')): b.part(stroke([(x, yy + 5), (x, yy - 2)], 3.0), 'fur_cream', amb=.44); b.part(oval(x, yy - 3, r, r * .7) & (A.YY < yy), ramp, (x - 2, yy - 6), (r * 1.4, r * 1.2), amb=.44); b.px(x - 2, yy - 5, 'petal_white', 4); b.px(x + 2, yy - 4, 'petal_white', 3)


named('player_fenn', w=27.6, jaw=.88, chin=1, long=3, eyes='sleepy', look=(-1, 0), brow=(6.6, -.8, 2.0, 2.4, 1), brow_up=0, nose=('long', .95), mouth=('smile', 7), v=1, weave=None, band='fur_cream', over=_fenn, turn=0, pose=(math.radians(-3),), cards=('cloth_teal', 24, 17, 'cloth_gray', 'cloth_purple', -1, .92), blush=None)
named('player_hale', w=29.8, jaw=1.12, chin=1, long=3, eyes='narrow', eye_big=.92, look=(1, 0), brow=(7.4, .6, 1.4, 3.8, 1), brow_up=0, nose=('hook', 1.15), beard='none', no_mouth=True, v=0, s=-1, weave=None, band='bark_dark', old=1, turn=0, pose=(math.radians(2),), under=lambda F, b: Q.b_stubble(F, b), extra=lambda F, b: (b.flat(stroke([(CX - 6, 109), (CX, 110.4), (CX + 6, 109)], 2.4), 'petal_red', 0), whisk(F, b, 3), feather(F, b, CX - 24, 45, 'fur_fox', -.7, 26)), cards=('cloth_white', 27, 20, 'leather', 'cloth_brown', -1, 1.04), blush=None)


def _isolde(F, b):
    """A flake of silver on a cord."""
    y = F.sy + 27; b.flat(stroke([(CX - 13, F.sy - 2), (CX, y - 5), (CX + 13, F.sy - 2)], 1.4), 'slate', 1)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; u, v = math.cos(a), math.sin(a); b.flat(stroke([(CX, y), (CX + u * 8, y + v * 8)], 1.6), 'silver', 4 if v < .3 else 2)
        for d in (-.5, .5): b.flat(stroke([(CX + u * 5, y + v * 5), (CX + u * 5 + math.cos(a + d * 2) * 3, y + v * 5 + math.sin(a + d * 2) * 3)], 1.0), 'silver', 3)
    b.part(oval(CX, y, 2.2, 2.2), 'crystal_blue', amb=.5)


named('player_isolde', w=27.4, jaw=.84, chin=2, long=2, eyes='narrow', look=(0, 0), lash=1, brow=(6.4, -.6, 1.6, 2.2, 1), brow_up=0, nose=('long', .9), mouth=('lips', 7.6), lips=('skin_2', 1), v=0, weave=None, band='cloth_white', over=_isolde, turn=0, pose=(0,), cards=('ice', 24, 18, 'cloth_white', 'cloth_navy', -1, .90), blush=('leaf_red', 4))


named('player_dunstan', w=28.8, jaw=1.0, chin=2, long=3, hair='crew', eyes='narrow', look=(0, 0), brow=(7.6, .8, 1.6, 4.0, 0), brow_up=-2, nose=('hook', 1.1), v=1, weave='figure', stone='petal_red', earring=('gold', 1, None, False), s=1, turn=0, pose=(math.radians(-2),), cards=('cloth_orange', 27, 21, 'gold', 'cloth_teal', -1, 1.0), blush=None)


def _rurik(F, b):
    """Studs on the leather."""
    y = F.sy
    for sx in (-1, 1):
        for k in range(4): button(b, CX + sx * (20 + (k % 2) * 9), y + 22 + k * 8, 'iron', 2.2)


def _ash(F, b):
    """Three fingers of ash down each cheek, rings in his beard."""
    for sx in (-1, 1):
        for k in range(3): m = stroke([(CX + sx * (11 + k * 6), 88 - k), (CX + sx * (13 + k * 6), 97 - k * 2)], 3.0, 2.0) & b.face & b.on(b.skin); b.flat(m, 'coal', 1)
        x = CX + sx * 11; b.part(stroke([(x, 118), (x + sx * 1, 138)], 7.6, 4.6), F.hr, amb=.34); b.line([(x - 3, 122), (x + 3, 125)], -1, 1.2); b.line([(x - 3, 129), (x + 3, 132)], -1, 1.2); b.part(poly([(x - 4.4, 133), (x + 4.4, 133), (x + 4, 138), (x - 4, 138)], False), 'gold', amb=.46); b.part(oval(x + sx, 142, 3.2, 4.6), F.hr, amb=.36)


named('player_rurik', w=32.6, jaw=1.22, cheeks=.01, chin=0, sw=69, nw=17, eyes='narrow', look=(0, 0), brow=(8, 2.0, .8, 4.8, 0), brow_up=0, brow_y=72, nose=('broad', 1.25), v=2, weave=None, over=_rurik, extra=_ash, trim='gold', turn=0, pose=(math.radians(2),), cards=('cloth_gray', 31, 23, 'leather', 'cloth_red', -1, 1.10), blush=None, furr='fur_cream')


def _maeve(F, b):
    """A dark shawl, and bones on a cord."""
    y = F.sy
    for sx in (-1, 1): m = b.part(poly([(CX + sx * 12, y - 6), (CX + sx * 38, y - 1), (CX + sx * 53, y + 8), (CX + sx * 59, y + 26), (CX + sx * 30, y + 28), (CX + sx * 6, y + 21)]), 'cloth_black', (CX - 16, y + 4), (74, 40), amb=.40); flow(F, b, m, [[(22, y), (30, y + 12), (30, y + 26)], [(38, y + 1), (46, y + 13), (48, y + 26)]], -1, 1.8, .9, sx); [b.flat(stroke([(CX + sx * (10 + k * 5.6), y + 21 + min(k, 5) * 1.2), (CX + sx * (10 + k * 5.6), y + 28 + min(k, 5) * 1.2)], 1.4, .8), 'cloth_black', 1) for k in range(9)]
    for i, (x, yy) in enumerate(spl([(CX - 17, y - 4), (CX - 11, y + 9), (CX, y + 15), (CX + 11, y + 9), (CX + 17, y - 4)], False, 2)): b.part(oval(x, yy, 1.8, 4.2, (x - CX) * -.05), 'fur_cream', amb=.5)


def _crow(F, b):
    """Two crow's feathers and a pin of bone; one eye has gone white."""
    feather(F, b, CX + 24, 54, 'obsidian', .9, 34); feather(F, b, CX + 25, 60, 'obsidian', 1.35, 30); b.part(stroke([(CX + 12, 46), (CX + 34, 58)], 3.4, 2.2), 'fur_cream', amb=.46); b.part(oval(CX + 11, 45, 3.4, 3.0), 'fur_cream', amb=.5); scar(b, [(CX + 18, 66), (CX + 16, 76)]); scar(b, [(CX + 16, 90), (CX + 19, 100)])


named('player_maeve', w=27.6, jaw=.88, chin=2, long=4, eyes='narrow', look=(0, 0), lash=0, iris=('slate', 'petal_white'), brow=(7, .8, 1.4, 3.0, 0), brow_up=0, nose=('hook', 1.05), mouth=('flat', 8), lips=None, v=3, s=1, weave=None, over=_maeve, extra=_crow, earring=None, turn=0, pose=(0,), cards=('cloth_purple', 25, 18, 'cloth_black', 'cloth_gray', -1, .94), blush=None)


def _corwin(F, b):
    y = F.sy; x, yy = CX - 30, y + 24
    for dx, dy, h, w in ((0, 0, 11, 4), (-5, 3, 7, 3), (5, 3, 8, 3)): b.part(poly([(x + dx, yy + dy - h), (x + dx + w, yy + dy - h * .4), (x + dx + w * .7, yy + dy + 4), (x + dx - w * .7, yy + dy + 4), (x + dx - w, yy + dy - h * .4)], False), 'crystal_violet', amb=.46)
    b.part(poly([(x - 8, yy + 5), (x + 8, yy + 5), (x + 6, yy + 9), (x - 6, yy + 9)], False), 'silver', amb=.46)


named('player_corwin', w=27.4, jaw=.98, chin=2, long=4, neck='cravat', eyes='narrow', brow=(7, .4, 1.4, 2.8, 1), brow_up=0, brow_y=68, nose=('long', 1.05), mouth=('flat', 8), lens=3, glasses='silver', v=1, weave=None, behind=lambda F, b: highcollar(F, b, 'cloth_black', 'cloth_purple'), over=_corwin, turn=0, pose=(0,), cards=('cloth_black', 27, 20, 'cloth_purple', 'crystal_violet', -1, .98), blush=None)


def _gilded(F, b):
    """Gold thread all over a red coat."""
    y = F.sy; m = b.on('cloth_red') & (A.YY > y)
    for sx in (-1, 1):
        b.flat(stroke([(CX + sx * 27, y - 1), (CX + sx * 33, y + 12), (CX + sx * 25, y + 15), (CX + sx * 13, y + 43)], 1.8, None, False), 'gold', 3 if sx < 0 else 2)
        for q in ([(38, y + 10), (44, y + 18), (38, y + 26), (44, y + 34), (38, y + 42)], [(52, y + 16), (48, y + 24), (54, y + 32), (49, y + 42)]): b.flat(stroke([(CX + sx * x, yy) for x, yy in q], 1.5, 1.2) & m, 'gold', 3 if sx < 0 else 2)


def _mask(F, b):
    """Half a face of gold. Nobody has seen the rest."""
    k = F.w / 30; m = poly([(CX - 30 * k, 74), (CX - 26 * k, 66), (CX - 10, 67), (CX, 71), (CX + 10, 67), (CX + 26 * k, 66), (CX + 30 * k, 74), (CX + 29 * k, 88), (CX + 19, 95), (CX + 8, 94), (CX + 4, 100), (CX, 102), (CX - 4, 100), (CX - 8, 94), (CX - 19, 95), (CX - 29 * k, 88)]); h = np.zeros_like(m)
    for sx in (-1, 1): h |= poly([(CX + sx * 6.5, 84), (CX + sx * 10, 78), (CX + sx * 18, 76), (CX + sx * 25, 79), (CX + sx * 22, 87), (CX + sx * 13, 89)])
    m = m & grow(b.face, 1) & ~h; b.part(m, 'gold', (CX - 10, 76), (44, 30), amb=.44); b.flat(m & grow(h) & ~h, 'gold', 0)
    for sx in (-1, 1): b.line([(CX + sx * 6, 72), (CX + sx * 16, 70), (CX + sx * 26, 72)], 1, 1.3, .8, clip=m); b.line([(CX + sx * 9, 92), (CX + sx * 18, 92), (CX + sx * 26, 86)], -1, 1.2, .8, clip=m)
    b.line([(CX - 1, 76), (CX - 1, 96)], 1, 1.8, 1.4, clip=m); b.line([(CX + 3, 78), (CX + 4, 96)], -1, 1.2, 1.0, clip=m); b.part(poly([(CX, 66), (CX + 3.4, 71), (CX, 76), (CX - 3.4, 71)], False), 'petal_red', amb=.5)


named('player_gilded', w=29.2, jaw=1.02, chin=2, long=3, hair='long', neck='cravat', stone='petal_red', eyes='narrow', no_brow=True, eye_big=.96, nose=('button', .6), mouth=('smirk', 9.5), v=4, s=1, weave=None, band='gold', over=_gilded, extra=lambda F, b: (_mask(F, b), feather(F, b, CX + 27, 46, 'petal_red', .75, 42)), turn=0, pose=(math.radians(-2),), glove='gold', cards=('cloth_red', 28, 21, 'gold', 'cloth_black', -1, 1.02), blush=None)


# ==================================================================== the masters of the Ring
def _antlers(F, b):
    """Twigs woven into her hair."""
    for sx in (-1, 1):
        m = np.zeros((A.H, A.W), bool)
        for q, w in (([(15, 44), (25, 28), (30, 8)], 5.0), ([(24, 30), (38, 23), (45, 9)], 4.4), ([(28, 17), (22, 10), (20, 4)], 3.8), ([(37, 24), (48, 22), (54, 15)], 3.8)): m |= stroke([(CX + sx * x, y) for x, y in q], w, 2.6)
        b.part(m, 'bark_pale', (CX - 20, 10), (80, 40), amb=.36)
        for x, y, a in ((46, 8, -.9), (31, 7, -1.4), (55, 14, -.5), (19, 4, -1.9), (36, 26, .5), (24, 24, -.2)): b.part(oval(CX + sx * x, y, 4.8, 2.5, a * sx), 'leaf', amb=.44)


named('master_ashgrove', w=28.0, jaw=.84, chin=2, long=2, hair='bun', v=2, hat='circlet', stone='magic_green', eyes='narrow', look=(0, 0), lash=2, brow=(6.8, -.8, 2.0, 2.4, 1), brow_up=0, nose=('long', .9), mouth=('lips', 8.4), lips=('petal_red', 1), trim='fur_cream', weave='figure', behind=_antlers, earring=('silver', 2, 'petal_white'), turn=0, pose=(0,), blush=('leaf_red', 4))


def _suns(F, b):
    """Gold paint: a line under each eye and one down the chin."""
    for sx in (-1, 1): b.flat(stroke([(CX + sx * 7, 90), (CX + sx * 16, 92.6), (CX + sx * 27, 88)], 2.2, 1.4) & b.face & b.on(b.skin), 'gold', 3); b.flat(oval(CX + sx * 17, 96.6, 1.4, 1.4) & b.face, 'gold', 3)
    b.flat(stroke([(CX, 60), (CX, 68)], 2.2, 1.0) & b.face & b.on(b.skin), 'gold', 3)


named('master_corvane', w=28.6, jaw=1.0, chin=1, long=2, eyes='narrow', look=(0, 0), brow=(7, .5, 1.6, 3.4, 0), brow_up=-3, nose=('broad', 1.0), mouth=('smirk', 8.6), v=0, s=1, trim='gold', weave=None, earring=('gold', 1, None, False), extra=_suns, turn=0, pose=(math.radians(-4),), blush=None)


def _maelis(F, b):
    """The champion's coat: violet lapels, gold on one shoulder, the medal of the Grand Ring."""
    y = F.sy; X = A.XX.astype(int)
    for sx in (-1, 1): m = b.part(poly([(CX + sx * 12, y - 6), (CX + sx * 27, y - 2), (CX + sx * 34, y + 12), (CX + sx * 24, y + 16), (CX + sx * 13, y + 44), (CX + sx * 9, y + 14)], False), 'cloth_purple', (CX - 16, y - 2), (62, 50), amb=.42); b.flat(stroke([(CX + sx * 27, y - 1), (CX + sx * 33, y + 12), (CX + sx * 24, y + 16), (CX + sx * 13, y + 43)], 1.5, None, False), 'gold', 3 if sx < 0 else 2)
    epaulettes(F, b); q = [(CX - 12, y - 3), (CX, y + 26), (CX + 12, y - 3)]
    for a, z in ((q[0], q[1]), (q[2], q[1])): b.flat(stroke([a, z], 4.6), 'petal_violet', 2); b.flat(stroke([a, z], 1.6), 'petal_white', 4)
    b.part(oval(CX, y + 32, 9, 9), 'gold', (CX - 3, y + 28), (13, 13), amb=.44); b.part(oval(CX, y + 32, 6.2, 6.2), 'gold', (CX + 3, y + 36), (10, 10), amb=.36); b.part(poly([(CX + (4.8 if k % 2 else 2.2) * math.sin(k * math.pi / 5), y + 32 - (4.8 if k % 2 else 2.2) * math.cos(k * math.pi / 5)) for k in range(10)], False), 'gold', amb=.6, rim=False)


named('master_maelis', w=29.0, jaw=.90, chin=1, hat='circlet', stone='petal_violet', neck=None, eyes='round', eye_big=.98, look=(0, 0), lash=2, brow=(7, -.8, 2.2, 2.8, 0), brow_up=-2, nose=('broad', .9), mouth=('lips', 9.4), lips=('petal_red', 1), v=2, weave=None, trim='gold', over=_maelis, earring=('gold', 1), turn=0, pose=(math.radians(2),), blush=None)


# ==================================================================== Wren, who ran the press for your grandmother
def _wren(F, b):
    y = F.sy; b.part(poly([(CX - 3, y + 36), (CX - 6, y + 22), (CX + 5, y + 20), (CX + 8, y + 35)], False), 'fur_cream', amb=.5); b.flat(poly([(CX - 1.6, y + 34), (CX - 4, y + 24), (CX + 3.6, y + 22.4), (CX + 6, y + 33)], False), 'petal_blue', 2); b.part(oval(CX + 1, y + 28, 2.4, 2.4), 'gold', amb=.5); pocket(F, b, CX - 15, y + 34, 30, 22, F.coat, False)
    b.part(poly([(CX - 19, y - 9), (CX, y - 1), (CX + 19, y - 9), (CX + 21, y), (CX + 10, y + 7), (CX, y + 9), (CX - 10, y + 7), (CX - 21, y)]), 'cloth_red', (CX - 8, y - 6), (30, 18), amb=.40); Q.pattern(F, b, b.on('cloth_red'), 'cloth_red', 'dots')
    for sx, q in ((-1, [(2, y + 4), (13, y + 9), (18, y + 19), (9, y + 18), (2, y + 9)]), (1, [(2, y + 4), (14, y + 8), (22, y + 15), (13, y + 18), (2, y + 9)])): b.part(poly([(CX + sx * x, yy) for x, yy in q]), 'cloth_red', amb=.42)
    b.part(oval(CX, y + 6, 4.6, 4.2), 'cloth_red', amb=.48)


def _inky(F, b):
    b.part(stroke([(CX - 23, 22), (CX + 22, 32)], 3.6), 'petal_yellow', amb=.42); b.part(stroke([(CX + 22, 32), (CX + 26, 33)], 3.0, 1.0), 'wood_light', amb=.5); b.px(CX + 26, 33, 'ink', 0); smudge(b, CX + 20, 96, 4.6, 2.4, 'ink', 2, -.4); smudge(b, CX - 6, 64, 3.6, 1.8, 'ink', 2, .2)


named('wren', w=29.4, jaw=.92, chin=1, cheeks=.03, long=0, neck='collar', v=2, eyes='round', eye_big=.94, look=(0, 0), lash=1, brow=(6.8, -.8, 2.4, 2.8, 1), brow_up=0, nose=('button', 1.0), mouth=('smile', 9.4), warm=True, lips=('clay', 2), blush=('leaf_red', 3), weave='thin', over=_wren, extra=_inky, turn=0, pose=(math.radians(-3),), earring=None, old=1)


# ==================================================================== those who come to spend: rich cloth, and what is worn with it
def _piping(F, b):
    y = F.sy
    for sx in (-1, 1): b.flat(stroke([(CX + sx * 27, y - 1), (CX + sx * 33, y + 12), (CX + sx * (22 if F.v % 2 else 26), y + (18 if F.v % 2 else 14)), (CX + sx * 13, y + 43)], 1.6, None, False) & ~b.on(F.scarf), 'gold', 3 if sx < 0 else 2)


def _medals(F, b):
    _piping(F, b); y = F.sy
    for k, r in enumerate(('petal_blue', 'petal_red', 'leaf')): x = CX + F.s * (28 + k * 8); b.part(poly([(x - 3, y + 24), (x + 3, y + 24), (x + 2, y + 31), (x - 2, y + 31)], False), r, amb=.46); b.part(oval(x, y + 34.4, 3.2, 3.2), 'gold', amb=.5)


named('patron_a', weave='figure', neck='beads', scarf='petal_white', v=2, warm=True, mouth=('smile', 8.6), earring=('gold', 2, 'petal_white'), brow_up=0)
named('patron_b', weave=None, over=_medals, v=1, eyes='narrow', brow_up=-2, warm=False)
named('patron_c', weave='figure', neck='chain', v=2, warm=True, mouth=('lips', 9), lips=('petal_red', 1), earring=('gold', 1), stone='petal_red')
named('patron_d', weave='figure', neck='chain', stone='magic_green', v=0, extra=lambda F, b: b.part(poly([(CX - 6, 127), (CX + 6, 127), (CX + 5.4, 133), (CX - 5.4, 133)], False), 'gold', amb=.46))
named('patron_e', weave='figure', neck='chain', stone='petal_blue', v=2, s=1, earring=('gold', 2, 'petal_blue'), mouth=('smile', 8), eyes='round', warm=True)
named('patron_f', weave='figure', neck='chain', stone='petal_violet', v=1, warm=False)
named('patron_g', weave=None, neck='fur', furr='bark_dark', v=0, earring=('gold', 1), mouth=('smirk', 9), lips=('petal_red', 1), over=_piping)
named('collector_d', eyes='round', warm=True, mouth=('smile', 9))
named('villager_m39', earring=('gold', 1), lips=('petal_red', 1), lash=1.6)      # 1.27.0: her hair is as short as a man's
