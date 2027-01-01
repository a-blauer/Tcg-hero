"""2.2.0: the digging machine, built in the round like the creatures (art400_clay): a boiler on two tracks, a bin for what it digs on its back, and a cutter in front. What it has been given can be seen
on it ("lets have the machine have its own upgrades"): four cutters, each larger and of a better metal, and a drum as wide as the tunnel; three bins; a larger boiler with a brass dome and two chimneys.
    python3 art570_rigs.py        writes assets/dig/rigs.png: cells of 72 x 72, twelve to a row (right, toward us, away; four of each, its cutter and tracks turning), a row for each machine there can be:
                                  cutter (0 to 4, and 4 is the wide drum) + 5 * (bin (0 to 2) + 3 * boiler (0, 1)). DigThings.rig_tex reads it
                                  and assets/dig/rig_parts.png: what it can be given, each by itself, 40 x 40: three saws, two bins, the boiler, the wide drum
    python3 art570_rigs.py look   only a few of them, large, in /tmp/rigs.png
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art400_clay import Model, Style, V, paint, rx, ry, rz
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CELL, FOOT, N, TILT, TURN = 72, 58, 4, 28.0, 0.0                                 # the size of a cell, the row it stands on, frames to a side, how far we look down on it
ALONG_X = rz(-math.pi / 2); ALONG_Z = rx(math.pi / 2)                  # turns an upright cylinder so that it lies along the machine, or across it
COAT = {'body': ('cloth_orange', {'gloss': .965}), 'cab': 'cloth_orange', 'iron': ('iron', {'gloss': .965}), 'dark': ('iron', {'shift': -1}), 'track': ('coal', {'shift': 1}), 'link': ('iron', {'shift': 0}), 'wheel': ('iron', {'shift': 1, 'hi': 5}), 'brass': ('brass', {'gloss': .95}),
        'wood': 'wood', 'hole': ('coal', {'flat': 0}), 'fire': ('fire', {'flat': 4}), 'glow': ('fire', {'flat': 5}), 'ember': ('fire', {'flat': 3}), 'stone': 'stone', 'heap': ('stone', {'shift': -1, 'hi': 2}), 'copper': 'copper', 'ore': 'gold', 'coal': ('coal', {'shift': 1}),
        'cut0': ('steel', {'gloss': .95}), 'cut1': ('silver', {'gloss': .95}), 'cut2': ('mithril', {'gloss': .95}), 'cut3': ('adamant', {'gloss': .95, 'shift': 1}), 'tip0': ('steel', {'lo': 3, 'hi': 5}), 'tip1': ('silver', {'lo': 3, 'hi': 5}), 'tip2': ('mithril', {'lo': 3, 'hi': 5}), 'tip3': ('adamant', {'lo': 3, 'hi': 5})}

def tracks(m, f):
    for s in (-1, 1):
        g = m.group(); z = 8.4 * s
        m.box(g, (-.6, 4.0, z), (8.6, 4.0, 2.7), 'track', r=.6)
        for x in (-9.2, 8.0): m.cone(g, (x, 4.0, z), 2.7, 4.0, 4.0, 'track', R=ALONG_Z, r=.3)
        for k in range(-3, 4):                                         # the links, moving along
            x = k * 5.2 - f * 5.2 / N + 1.4
            for y in (8.3, -.3): m.paintbox(g, (x, y, z), (.8, .9, 4), 'link')
        for x in (-8.8, -3.1, 2.3, 7.6): w = m.group(); m.cone(w, (x, 4.0, z + 2.6 * s), .6, 2.3, 2.3, 'wheel', R=ALONG_Z, r=.2)
def boiler(m, big):
    """The body: a cab behind, where the fire is, a round boiler, and the smokebox in front."""
    y = 13.0; r = 7.0; m.box(m.group(), (-.6, 7.0, 0), (11.6, 1.5, 6.6), 'dark', r=.4)
    g = m.group(); m.cone(g, (.4, y, 0), 6.6, r, r, 'body', R=ALONG_X, r=.4)
    for x in (-3.6, 3.6): m.cone(m.group(), (x, y, 0), .7, r + .5, r + .5, 'brass' if big else 'iron', R=ALONG_X, r=.1)
    k = m.group(); m.cone(k, (8.6, y, 0), 2.3, r - .4, r - .9, 'iron', R=ALONG_X, r=.4)
    c = m.group(); m.box(c, (-9.2, 13.6, 0), (4.2, 6.0, 7.2), 'cab', r=.9); m.box(m.group(), (-9.2, 19.8, 0), (4.9, .6, 7.9), 'brass' if big else 'iron', r=.2)
    w = m.group(); wr = 3.4 if big else 2.8                             # the window on the fire, on both sides
    for s in (-1, 1): m.cone(w, (.2, y + .6, (r - .1) * s), .7, wr + .9, wr + .9, 'brass', R=ALONG_Z, r=.2); m.cone(w, (.2, y + .6, (r + .5) * s), .4, wr - .5, wr - .5, 'fire', R=ALONG_Z, r=.1); m.paint(w, (-.4, y + 1.4, (r + .6) * s), 1.3, 'glow')
    b = m.group(); m.box(b, (-13.5, 11.0, 0), (.5, 2.6, 4.0), 'dark', r=.2)      # the door of the fire, behind: it glows through its bars
    m.paintbox(b, (-14, 11.0, 0), (1.0, 1.5, 3.0), 'ember')
    for z in (-1.1, 1.1): m.paintbox(b, (-14, 11.0, z), (1.2, 1.7, .36), 'hole')
    la = m.group(); m.ball(la, (10.4, 20.4, 0), (1.5, 1.9, 1.9), 'brass'); m.ball(la, (11.3, 20.4, 0), (1.1, 1.3, 1.3), 'glow'); m.limb(m.group(), (9.6, 17.6, 0), (9.8, 19.4, 0), .8, .8, 'iron')      # its lamp
def chimneys(m, big):
    def one(x, z, h, r):
        g = m.group(); m.cone(g, (x, 18.6 + h / 2, z), h / 2, r, r, 'iron', r=.2); m.cone(g, (x, 18.6 + h + .8, z), 1.3, r, r * 1.6, 'brass' if big else 'iron', r=.2); m.cone(m.group(), (x, 18.6 + h + 2.0, z), .4, r * 1.15, r * 1.15, 'hole', r=.1)
    if not big: one(6.6, 0, 6.0, 1.9); return
    one(7.4, 2.8, 5.6, 1.7); one(4.4, -2.8, 7.4, 1.7)
    d = m.group(); m.cone(d, (-.4, 20.2, 0), .8, 3.6, 3.4, 'brass', r=.2); m.ball(d, (-.4, 20.8, 0), (3.3, 3.2, 3.3), 'brass', k=.5)
    for s in (-1, 1): p = m.group(); m.chain(p, [(1.6, 20.6, 2.0 * s), (4.8, 18.4, 6.6 * s), (5.6, 13.0, 8.0 * s), (9.0, 11.0, 7.0 * s)], [.8] * 4, 'brass', kin=.3)      # a steam pipe down each side
def bin_(m, n):
    """What it keeps things in, on the cab: a low tray, a wooden bin, or a tall one of iron, and what is in it."""
    g = m.group(); x = [-9.0, -8.8, -8.2][n]; hx, hy, hz, mat = [(4.2, 1.3, 6.2, 'iron'), (4.8, 3.2, 7.4, 'wood'), (5.6, 4.8, 8.8, 'iron')][n]; y = 20.4 + hy
    for i in range(3): t = i / 2; m.box(g, (x, y - hy + 2 * hy * (i + .5) / 3, 0), (hx * (.84 + .16 * t), hy / 3 + .1, hz * (.84 + .16 * t)), mat, r=.2)      # wider at the top
    if n == 1:
        for q in (-.5, .5): m.paintbox(g, (x, y, hz * q), (9, 9, .7), 'iron')
    if n == 2: m.paintbox(g, (x, y - .6, 0), (12, .55, 14), 'dark')
    e = m.group(); m.box(e, (x, y + hy, 0), (hx + .6, .7, hz + .6), 'iron' if n != 2 else 'brass', r=.2); m.cutbox(e, (x, y + hy + .5, 0), (hx - .6, 2.4, hz - .6), 'hole'); m.cutbox(g, (x, y + hy + .6, 0), (hx - .6, 1.6, hz - .6), 'hole')
    m.box(m.group(), (x, y + hy - [.5, .7, .6][n], 0), (hx - .7, .5, hz - .7), 'heap', r=.1); top = y + hy; kinds = [[(-.3, -.5, 1.5, 'stone'), (.2, .1, 1.7, 'stone'), (-.1, .62, 1.5, 'copper')], [(-.35, -.6, 2.0, 'stone'), (.35, -.25, 2.1, 'copper'), (-.3, .1, 2.2, 'stone'), (.3, .5, 2.1, 'ore'), (-.4, .68, 1.8, 'stone')],
        [(-.4, -.66, 2.3, 'copper'), (.4, -.62, 2.1, 'stone'), (-.3, -.2, 2.6, 'stone'), (.4, -.05, 2.4, 'ore'), (-.4, .3, 2.3, 'copper'), (.3, .5, 2.5, 'stone'), (-.35, .72, 2.1, 'ore'), (0, .06, 2.4, 'stone')]][n]
    for i, (u, v, r, mt) in enumerate(kinds): m.ball(m.group(), (x + u * hx, top + [-.5, .1, .6][n] + (1.8 if n == 2 and i == 7 else 0), v * hz), (r, r * .8, r), mt)
def arms(m, wide):
    for s in (-1, 1): g = m.group(); z = (5.6 if not wide else 14.0) * s; m.chain(g, [(7, 8.0, 5.6 * s), (11.2, 9.0, z), (14.4 if wide else 13.4, 9.2, z)], [1.5 if wide else 1.3] * 3, 'iron', kin=.4)
def head(m, tier, f):
    """What it cuts with: round saws on one shaft, each smaller than the one behind it. The first machine has one, the best has three and a point."""
    y = 10.0; c_ = 'cut%d' % tier; rs = [[7.8], [8.4, 5.0], [9.0, 6.4, 3.8], [9.8, 7.2, 4.6]][tier]; x = 14.2
    m.cone(m.group(), (12.2, y, 0), 1.4, 3.6, 3.0, 'iron', R=ALONG_X, r=.2); m.cone(m.group(), (x + len(rs) * 1.7, y, 0), len(rs) * 1.7 + .6, 2.2, 2.0, 'iron', R=ALONG_X, r=.2)
    for q, R_ in enumerate(rs):
        n = [9, 8, 6][q] + (1 if tier == 3 and q == 0 else 0); a0 = (f / N + q * .33) * math.tau / n; g = m.group(); xx = x + q * 3.5
        m.cone(g, (xx, y, 0), .8, R_, R_ - .3, c_, R=ALONG_X, r=.2)
        if q == 0:                                                     # slots in the large one
            for k in range(4): a = a0 * n / 4 + math.tau * k / 4; m.paint(g, (xx + .8, y + math.sin(a) * R_ * .62, math.cos(a) * R_ * .62), (1.0, R_ * .13, R_ * .26), 'dark', R=rx(-a))
        for k in range(n): a = a0 + math.tau * k / n; c, s_ = math.cos(a), math.sin(a); m.limb(m.group(), (xx, y + s_ * (R_ - .5), c * (R_ - .5)), (xx + 1.1, y + s_ * (R_ + 1.9), c * (R_ + 1.9)), 1.4, .4, 'tip%d' % tier)
    xn = x + len(rs) * 3.5 - 1.6; m.cone(m.group(), (xn + (.9 if tier < 3 else 1.9), y, 0), .9 if tier < 3 else 2.2, 2.5, 1.5 if tier < 3 else .5, 'brass' if tier else 'iron', R=ALONG_X, r=.3)
def drum(m, f, L=21.5):
    """The wide one: a drum across the whole tunnel, set with rings of teeth, between brass collars."""
    x, y, R_ = 18.0, 9.2, 5.0; w = L / 21.5; m.cone(m.group(), (x, y, 0), L, R_, R_, 'cut3', R=ALONG_Z, r=.5)
    for s in (-1, 1):
        m.cone(m.group(), (x, y, L * s), 1.1, R_ + .7, R_ + .7, 'brass', R=ALONG_Z, r=.3); m.cone(m.group(), (x, y, (L + 1.3) * s), .7, 2.6, 2.6, 'iron', R=ALONG_Z, r=.2); m.cone(m.group(), (x, y, (L + 2.0) * s), .5, 1.0, 1.0, 'brass', R=ALONG_Z, r=.2)
    for k in range(7):
        z = (-16.8 + k * 5.6) * w
        for i in range(6): a = math.tau * (i / 6 + (k % 2) / 12 + f / N / 6); c, s = math.cos(a), math.sin(a); m.limb(m.group(), (x + c * (R_ - .6), y + s * (R_ - .6), z), (x + c * (R_ + 2.9), y + s * (R_ + 2.9), z), 1.8, .6, 'tip1')
def rig(cutter=0, bin__=0, big=0, f=0, side=0):
    m = Model(); tracks(m, f); boiler(m, big); chimneys(m, big); bin_(m, bin__); arms(m, cutter == 4)
    if cutter == 4: drum(m, f, 27.0 if side == 0 else 21.5)            # (from the side its length is foreshortened: a little longer, so that it covers the three tiles it digs)
    else: head(m, cutter, f)
    return m
def part(n):
    """One of the things it can be given, by itself on 40 x 40: three saws, two bins, the boiler, the wide drum."""
    m = Model(); k, turn, tilt = [(1.5, 38, 20), (1.42, 38, 20), (1.28, 38, 20), (1.75, 26, 30), (1.42, 26, 30), (1.08, 20, 24), (.92, 52, 24)][n]
    if n < 3: head(m, n + 1, 0)
    elif n < 5: bin_(m, n - 2)
    elif n == 5: boiler(m, 1); chimneys(m, 1)
    else: drum(m, 0, 17.0)
    a = paint(m.look(120, 120, turn=turn, tilt=tilt, cx=60, foot=90, ss=4, aor=2.6, k=k), COAT, Style(gap=1.6 * k, line=2, rim='ink', cuts=(.24, .46, .74)))[0]; x0, y0, x1, y1 = a.getbbox(); o = Image.new('RGBA', (40, 40))
    if max(x1 - x0, y1 - y0) > 40: print('part', n, 'is too large:', x1 - x0, y1 - y0)
    o.paste(a.crop((x0, y0, x1, y1)), ((40 - x1 + x0) // 2, (40 - y1 + y0) // 2)); return o
def draw(m, side, w=CELL, h=CELL, foot=FOOT, tilt=TILT, turn=None):
    s = m.look(w, h, turn=[TURN, 90, -90][side] if turn is None else turn, tilt=tilt, foot=foot, ss=4, aor=2.6); return paint(s, COAT, Style(gap=1.6, line=2, rim='ink', cuts=(.24, .46, .74)))[0]
def sheet(rows):
    o = Image.new('RGBA', (CELL * 3 * N, CELL * len(rows)))
    for j, (c, b, g) in enumerate(rows):
        for i in range(3 * N): o.paste(draw(rig(c, b, g, i % N, i // N), i // N), (i * CELL, j * CELL))
    return o
if __name__ == '__main__':
    if 'look' in sys.argv:
        rows = [(0, 0, 0), (1, 1, 0), (2, 1, 1), (3, 2, 1), (4, 2, 1)]; a = Image.new('RGBA', (CELL * 3, CELL * len(rows)), (70, 56, 48, 255))
        for j, (c, b, g) in enumerate(rows):
            for i in range(3): a.alpha_composite(draw(rig(c, b, g, 0, i), i), (i * CELL, j * CELL))
        b_ = Image.new('RGBA', (CELL * 7, CELL * len(rows) + 90), (70, 56, 48, 255)); b_.alpha_composite(a)
        for n in range(7): b_.alpha_composite(part(n), (n * 44 + 4, CELL * len(rows) + 4))
        for j, (c, b, g) in enumerate([(1, 0, 0), (4, 2, 1), (4, 1, 0)]):      # and how they turn
            for f in range(4): b_.alpha_composite(draw(rig(c, b, g, f, 0 if j < 2 else 1), 0 if j < 2 else 1), (CELL * (3 + f), j * CELL))
        b_.resize((b_.width * 3, b_.height * 3), 0).save('/tmp/rigs.png')
    else: o = sheet([(c, b, g) for g in range(2) for b in range(3) for c in range(5)]); o.save(ROOT + '/assets/dig/rigs.png', optimize=True); print(o.size); p = Image.new('RGBA', (280, 40)); [p.paste(part(n), (40 * n, 0)) for n in range(7)]; p.save(ROOT + '/assets/dig/rig_parts.png')
