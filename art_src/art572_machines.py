"""2.2.0: the ore drill and the garden helper, built in the round like the digging machine (art570_rigs.py), so that the three belong together.
    python3 art572_machines.py        draws them into assets/dig/things.png, where the old ones were (the same places and sizes: data/dig_things.json)
    python3 art572_machines.py look   only /tmp/machines.png
"""
import json, math, sys
import numpy as np
from PIL import Image
from art570_rigs import ALONG_X, ALONG_Z, COAT, ROOT, Model, Style, V, paint, rx, ry, rz
COAT = dict(COAT, leafy='leaf', red='petal_red', blue='petal_blue', ginger='hair_ginger', berry='berry', lamp=('magic_gold', {'lo': 2, 'hi': 4}), eye=('coal', {'flat': 0}), straw='straw', dirt='soil', light=('wood_light', {}))

def drill(f):
    """A timber derrick over the lode, a steam engine at its foot, and a bit that turns and goes down."""
    m = Model(); dy = [0, 1.6, 3.2, 1.6][f]; a0 = f / 4 * math.tau / 5
    for z in (-7.0, 7.0): m.box(m.group(), (0, 1.3, z), (14.5, 1.3, 1.5), 'iron', r=.3)
    for x in (-12.0, 12.0): m.box(m.group(), (x, 1.5, 0), (1.3, 1.1, 7.0), 'dark', r=.2)
    for sx in (-1, 1):
        for sz in (-1, 1): m.limb(m.group(), (11.5 * sx, 2.2, 7.0 * sz), (2.2 * sx, 41.0, 1.6 * sz), 1.5, 1.2, 'wood')
    for y, k in ((14.0, .70), (28.0, .36)):
        g = m.group()
        for sz in ((-1,) if y < 20 else (-1, 1)): m.limb(g, (-11.5 * k - 1.2, y, 7.0 * k * sz), (11.5 * k + 1.2, y, 7.0 * k * sz), .9, .9, 'light')
    t = m.group(); m.box(t, (0, 42.0, 0), (4.6, 1.3, 3.8), 'iron', r=.3); m.cone(m.group(), (0, 45.4, 0), .9, 3.0, 3.0, 'brass', R=ALONG_Z, r=.2); m.cone(m.group(), (0, 45.4, 0), 1.2, 1.1, 1.1, 'iron', R=ALONG_Z, r=.1)
    m.cone(m.group(), (0, 25.0, 0), 15.5, 1.3, 1.3, 'cut0', r=.1)        # the rod
    g = m.group(); y = 24.0 - dy; m.box(g, (0, y, 0), (4.6, 3.6, 4.2), 'body', r=.9); m.cone(m.group(), (0, y - 4.2, 0), .8, 3.2, 3.2, 'brass', r=.2); m.cone(m.group(), (0, y + 4.0, 0), .7, 2.6, 2.6, 'brass', r=.2); m.cone(m.group(), (0, y + .2, 4.3), .4, 1.8, 1.8, 'iron', R=ALONG_Z, r=.1)
    b = m.group(); y = 11.4 - dy; m.cone(b, (0, y, 0), 5.0, .5, 3.9, 'cut1', r=.1)      # the bit, with its screw
    for k in range(4): a = a0 * 5 + k * 2.1; yy = y - 3.2 + k * 2.3; r = .8 + (yy - y + 5.0) / 10.0 * 3.4; m.limb(m.group(), (math.cos(a) * r, yy, math.sin(a) * r), (math.cos(a + 1.6) * (r + .5), yy + .9, math.sin(a + 1.6) * (r + .5)), .75, .75, 'tip1')
    e = m.group(); x, z = 11.0, 5.5; m.cone(e, (x, 9.4, z), 6.2, 4.6, 4.6, 'body', r=.4)      # the engine: an upright boiler
    for yy in (4.6, 14.2): m.cone(m.group(), (x, yy, z), .6, 5.1, 5.1, 'iron', r=.1)
    m.ball(e, (x, 15.2, z), (4.4, 2.6, 4.4), 'iron', k=.3); c = m.group(); m.cone(c, (x + .6, 21.0, z), 4.0, 1.5, 1.5, 'iron', r=.1); m.cone(c, (x + .6, 25.4, z), 1.0, 1.5, 2.3, 'iron', r=.1); m.cone(m.group(), (x + .6, 26.3, z), .3, 1.7, 1.7, 'hole', r=.05)
    w = m.group(); q = V(-.25, 0, 1); q = q / np.linalg.norm(q); m.ball(w, V(x, 9.4, z) + q * 4.2, (2.4, 2.4, 1.2), 'brass'); m.ball(w, V(x, 9.4, z) + q * 4.9, (1.6, 1.6, 1.0), 'fire'); m.paint(w, V(x - .4, 10.0, z) + q * 5.2, 1.0, 'glow')
    wx, wy, wz = -11.0, 10.4, 7.6; fw = m.group(); m.ring(fw, (wx, wy, wz), 5.6, 5.6, 1.0, 'iron', R=ALONG_Z)      # the flywheel
    for k in range(5): a = a0 + math.tau * k / 5; m.limb(fw, (wx, wy, wz), (wx + math.cos(a) * 5.2, wy + math.sin(a) * 5.2, wz), .7, .6, 'iron')
    m.cone(m.group(), (wx, wy, wz + .6), .9, 1.6, 1.6, 'brass', R=ALONG_Z, r=.2); m.box(m.group(), (wx, 4.0, wz - 1.6), (1.6, 3.4, 1.0), 'dark', r=.2)
    return m
def helper(f):
    """A barrow with a planted box on it, a lamp for a head, and two arms that pick."""
    m = Model(); up = (0, 1.4)[f % 2]
    for s in (-1, 1): m.cone(m.group(), (-7.0, 3.6, 6.2 * s), 1.0, 3.6, 3.6, 'iron', R=ALONG_Z, r=.3); m.cone(m.group(), (-7.0, 3.6, 7.3 * s), .5, 1.4, 1.4, 'brass', R=ALONG_Z, r=.1); m.cone(m.group(), (7.0, 3.6, 6.2 * s), 1.0, 3.6, 3.6, 'iron', R=ALONG_Z, r=.3); m.cone(m.group(), (7.0, 3.6, 7.3 * s), .5, 1.4, 1.4, 'brass', R=ALONG_Z, r=.1)
    g = m.group()
    for i in range(3): t = i / 2; m.box(g, (0, 7.0 + i * 2.6, 0), (9.6 + 1.4 * t, 1.45, 5.0 + .9 * t), 'light', r=.2)
    for x in (-6.4, 0, 6.4): m.paintbox(g, (x, 10, 0), (.5, 8, 8), 'wood')
    m.box(m.group(), (0, 14.4, 0), (11.8, .8, 6.6), 'wood', r=.2); m.box(m.group(), (0, 14.9, 0), (10.6, .5, 5.4), 'dirt', r=.1)
    for x, z, r, c in ((-8.2, 1.6, 2.5, 'red'), (-4.0, 3.0, 2.3, 'leafy'), (4.2, 3.0, 2.4, 'blue'), (8.2, 1.4, 2.6, 'ginger'), (-6.2, -2.4, 2.4, 'leafy'), (6.0, -2.4, 2.5, 'berry')): m.ball(m.group(), (x, 15.6, z), (r, r * .9, r), c)
    n = m.group(); m.limb(n, (0, 14, 0), (0, 21, 0), 1.5, 1.3, 'brass'); h = m.group(); hy = 25.0; m.ball(h, (0, hy, 0), (5.0, 4.5, 4.6), 'lamp'); m.cone(m.group(), (0, hy + 3.8, 0), .8, 4.2, 3.2, 'brass', r=.2); m.cone(m.group(), (0, hy + 5.4, 0), .9, 2.6, .9, 'brass', r=.2)
    for s in (-1, 1):
        m.ball(m.group(), (1.9 * s, hy - .2, 4.0), (1.15, 1.7, 1.0), 'eye'); a = m.group(); yy = up if s < 0 else 1.4 - up
        m.chain(a, [(9.6 * s, 13.6, 1.6), (13.4 * s, 17.0 + yy, 2.6), (12.4 * s, 23.0 + yy, 3.4)], [1.1, 1.0, .9], 'brass', kin=.3); q = m.group(); hx, hy2 = 12.4 * s, 24.4 + yy
        for d in (-1, 1): m.chain(q, [(hx, hy2 - .8, 3.4), (hx + 1.9 * d, hy2 + 1.0, 3.6), (hx + 1.2 * d, hy2 + 3.0, 3.8)], [1.0, .9, .6], 'iron', kin=.3)
    return m
def draw(m, w, h, tilt): return paint(m.look(w, h, turn=0, tilt=tilt, foot=h - 5, ss=4, aor=2.6), COAT, Style(gap=1.6, line=2, rim='ink', cuts=(.24, .46, .74)))[0]
if __name__ == '__main__':
    D = [draw(drill(f), 44, 56, 20) for f in range(4)]; Hp = [draw(helper(f), 36, 38, 22) for f in range(2)]
    if 'look' in sys.argv:
        a = Image.new('RGBA', (44 * 4 + 36 * 2 + 20, 60), (70, 56, 48, 255))
        for i, q in enumerate(D): a.alpha_composite(q, (i * 44, 2))
        for i, q in enumerate(Hp): a.alpha_composite(q, (44 * 4 + 10 + i * 36, 20))
        a.resize((a.width * 6, a.height * 6), 0).save('/tmp/machines.png')
    else:
        info = json.load(open(ROOT + '/data/dig_things.json')); p = ROOT + '/assets/dig/things.png'; s = Image.open(p).convert('RGBA')
        for name, L in (('dg_drill', D), ('dg_helper', Hp)):
            x, y, w, h, n = info[name]; assert (w, h, n) == (L[0].width, L[0].height, len(L)), name
            for i, q in enumerate(L): s.paste(q, (x + i * w, y))
        s.save(p); print('the ore drill and the garden helper')
