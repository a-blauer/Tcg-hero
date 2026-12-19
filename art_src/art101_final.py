"""1.0: THE HOLLOW KING (144 px frames): what the twelve relics were made to keep asleep.

A king twice the height of a man with nothing inside his clothes. A great black cloak falls from his shoulders to the ground, where it
does not end but frays into tendrils of shadow that crawl over the floor and smoke upward; above it, black plate shoulders with long
spikes, and a deep hood with no face in it, only two gold eyes. His crown floats a hand's breadth over the hood, black iron with gold
points, turning slowly. From each wrist hangs a broken chain. He carries a greatsword as long as he is tall, black iron with a vein
of gold down it, and to strike he lifts it over his head and brings it down.

Frames (the game's): 0-1 standing, the shadows smoking; 2-5 gliding; 6 the sword lifting; 9 the sword high; 7 the blow, the sword
down before him; 10 lifting it again; 8 hurt; 11-12 toward you; 13-14 away."""
import math
import numpy as np
from art101_rig import Canvas, R, shift, forms, rot, add, lerp, ik, blade, eye, seams, top_light, main

S = 144; G = 141.0
FORMS = forms(dict(cloak=['ink:0', 'obsidian:0', 'obsidian:1', 'obsidian:2', 'obsidian:3', 'obsidian:4'],
                   armor=['ink:0', 'coal:1', 'coal:2', 'coal:3', 'coal:4', 'neutral:4'],
                   gold=['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4', 'gold:5'],
                   glow=['gold:0', 'magic_gold:0', 'magic_gold:1', 'magic_gold:2', 'magic_gold:3', 'magic_gold:4']),
              ['', 'Wildmark', 'Pale', 'Storm', 'Gilded'], dict(cloak='dark', armor='main', glow='glow', gold='accent'))
SHADOW = R(['ink:0', 'shadow:0', 'shadow:1', 'shadow:2'])


def sword(C, fm, grip, ang, far=False):
    """The greatsword through the grip, ang = the blade's direction (0 = straight down)."""
    AR, GD, GL = fm['armor'], fm['gold'], fm['glow']
    d = (math.sin(ang), math.cos(ang)); n = (d[1], -d[0])
    tip = add(grip, (d[0] * 52, d[1] * 52)); base = add(grip, (d[0] * 6, d[1] * 6)); pom = add(grip, (-d[0] * 8, -d[1] * 8))
    bl = C.poly([add(base, (n[0] * 4.5, n[1] * 4.5)), add(tip, (n[0] * 1.5, n[1] * 1.5)), add(tip, (d[0] * 4, d[1] * 4)), add(tip, (-n[0] * 1.5, -n[1] * 1.5)), add(base, (-n[0] * 4.5, -n[1] * 4.5))]) & (C.yy < G) & (C.yy > 1)
    C.paint(bl, AR, v=0.5, steps=[2, 3], mix=0.0)
    C.set(bl & C.poly([base, add(base, (n[0] * 4.5, n[1] * 4.5)), add(tip, (n[0] * 1.5, n[1] * 1.5)), tip]), 4, AR)
    C.flat(C.cap(lerp(base, tip, 0.05), lerp(base, tip, 0.8), 0.6) & bl, GL, 3, glow=True)          # the vein of gold
    C.paint(C.cap(add(base, (n[0] * 9, n[1] * 9)), add(base, (-n[0] * 9, -n[1] * 9)), 1.8), GD, steps=[2, 3, 4], mix=0.0)
    for s_ in (1, -1): blade(C, GD, add(base, (n[0] * 9 * s_, n[1] * 9 * s_)), add(base, (n[0] * 12 * s_ - d[0] * 4, n[1] * 12 * s_ - d[1] * 4)), 1.4)
    C.paint(C.cap(base, pom, 1.8), AR, steps=[1, 3], mix=0.0)                    # 1.0.1: the hilt in grey iron, so the grip in the hand shows
    C.paint(C.ell(*pom, 2.6, 2.6), GD, steps=[2, 4], mix=0.0)


def chain(C, fm, at, ph, n=4):
    p = at
    for i in range(n):
        q = add(p, (math.sin(ph + i) * 1.5, 4.5))
        ln = C.ell(*lerp(p, q, 0.5), 1.5 + (i % 2) * 0.5, 2.6 - (i % 2) * 0.8) & ~C.ell(*lerp(p, q, 0.5), 0.5, 1.2) & (C.yy < G)
        C.paint(ln & ~C.op.copy(), fm['armor'], steps=[2, 4], mix=0.0, edge=False); p = q


def plate_arm(C, fm, pts, far=False):
    """1.0.1: an arm in black plate (the old ones were sticks): a pauldron-shadowed upper arm, a couter at the elbow, a vambrace
    banded in gold, and a gauntlet."""
    AR, GD = fm['armor'], fm['gold']
    sh, el, hand = pts
    up = C.limb([sh, el], [6.0, 5.2]); C.paint(up, AR, steps=[1, 2, 3] if far else [1, 2, 3, 4], mix=0.35)
    fo = C.limb([el, hand], [5.6, 6.4]); C.paint(fo, AR, steps=[1, 2, 3] if far else [2, 3, 4], mix=0.35)
    C.paint(C.ell(*el, 5.0, 5.0), AR, steps=[2, 3] if far else [2, 3, 4], mix=0.2)          # the couter
    C.paint(C.cap(lerp(el, hand, 0.55), lerp(el, hand, 0.68), 6.6) & fo, GD, steps=[1, 2] if far else [2, 3], mix=0.2, edge=False)
    g = C.ell(*hand, 5.2, 4.6); C.paint(g, AR, steps=[1, 2] if far else [2, 3, 4], mix=0.2)
    return g


def draw(fm, view='side', bob=0.0, lift=0.0, blow=0.0, hurt=False, ph=0.0, glow=0.5, lean=0.0):
    C = Canvas(S); CL, AR, GD, GL = fm['cloak'], fm['armor'], fm['gold'], fm['glow']
    front = view != 'side'; back = view == 'back'
    cx = 66.0 if not front else 72.0; sy = 50.0 + bob
    cloak_pts = [(cx - 14, sy), (cx + 14, sy - 2), (cx + 24, sy + 30), (cx + 36, G - 4), (cx - 36, G - 4), (cx - 26, sy + 30)]
    C.body_light(C.poly(cloak_pts), flat=0.3, top=0.3)
    # shadow tendrils crawling from the hem
    for k in range(7):
        a0 = (cx - 34 + k * 11, G - 4); sw = math.sin(ph + k * 1.3)
        tend = C.limb([a0, (a0[0] + sw * 6 - 4 + (k - 3) * 2, G - 2), (a0[0] + sw * 10 + (k - 3) * 6, G - 3 - (k % 2) * 2)], [3.5, 2.2, 0.8]) & (C.yy < G)
        C.paint(tend, SHADOW, steps=[1, 2], mix=0.0)
    for k in range(5):                                                # and smoking upward
        x = cx - 30 + k * 15 + math.sin(ph + k) * 3; y = G - 14 - ((ph * 6 + k * 9) % 26)
        C.paint(C.ell(x, y, 3 - ((ph * 6 + k * 9) % 26) / 13, 2.2) & ~C.op.copy(), SHADOW, steps=[1, 2], mix=0.0, edge=False)
    if not front:                                                    # the far arm, under the cloak's edge
        plate_arm(C, fm, [(cx - 12, sy + 6), (cx - 20, sy + 28), (cx - 16, sy + 50)], far=True)
        chain(C, fm, (cx - 16, sy + 52), ph)
    # the cloak: long folds, a ragged hem
    cloak = C.poly(cloak_pts)
    for k in range(10): cloak |= C.tri((cx - 36 + k * 7.2, G - 5), (cx - 32 + k * 7.2, G - 5), (cx - 34 + k * 7.2 + math.sin(ph + k), G - 1))
    cloak &= (C.yy < G)
    C.paint(cloak, CL, steps=[1, 2, 3, 4], mix=0.6, pw=1.2)
    for k in range(6):
        x0 = cx - 10 + k * 4; x1 = cx - 32 + k * 13
        C.set(C.cap((x0, sy + 10), (x1, G - 6), 0.6) & cloak, 1, CL)
        C.set(C.cap((x0 + 1.5, sy + 12), (x1 + 2, G - 6), 0.5) & cloak & (C.body > 0.4), 3, CL)
    C.paint(cloak & C.cap((cx - 38, G - 8), (cx + 38, G - 8), 1.5), GD, steps=[1, 2, 3], mix=0.3, edge=False)       # gold at the hem
    # shoulders: black plate, long spikes
    for sgn, far in ((-1, True), (1, False)) if not front else ((-1, False), (1, False)):
        sx = cx + sgn * (14 if front else (8 if not far else 5))      # 1.0.1: side on, the far shoulder sits behind, mostly hidden
        pd = C.ell(sx, sy + 2, 11, 8); C.paint(pd, AR, steps=[1, 2, 3] if far else [2, 3, 4], mix=0.4)
        C.paint(pd & C.cap((sx - 12, sy + 7), (sx + 12, sy + 7), 1.3), GD, steps=[2, 3], mix=0.0, edge=False)
        for k in range(3): blade(C, AR, (sx + sgn * (k * 3 - 2), sy - 4), (sx + sgn * (6 + k * 5), sy - 16 - k * 3), 2.2, far=far)
    # the hood with nothing in it but two eyes
    hc = (cx + (4 if not front else 0) + lean * 6, sy - 12)
    hood = C.blob([(hc[0] - 12, hc[1] + 10), (hc[0] - 12, hc[1] - 4), (hc[0] - 4, hc[1] - 14), (hc[0] + 8, hc[1] - 12), (hc[0] + 12, hc[1] + 2), (hc[0] + 10, hc[1] + 12)], 2)
    C.paint(hood, CL, steps=[1, 2, 3, 4], mix=0.5)
    if not back:
        vx = hc[0] + (3 if not front else 0)
        void = C.blob([(vx - 6, hc[1] - 5), (vx + 6, hc[1] - 6), (vx + 7, hc[1] + 6), (vx, hc[1] + 10), (vx - 7, hc[1] + 6)], 2) & hood
        C.flat(void, R(['ink:0']), 0)
        for dx in (-3, 3):
            e = C.poly([(vx + dx - 2.5, hc[1] - 0.5 + (0.8 if dx < 0 else -0.8) * 0), (vx + dx + 2.5, hc[1] - 1.5 * (1 if dx < 0 else -1) + 0.5), (vx + dx + 2, hc[1] + 1.2), (vx + dx - 2, hc[1] + 1.2)])
            if hurt: e = C.cap((vx + dx - 2, hc[1] + 0.5), (vx + dx + 2, hc[1] + 0.5), 0.5)
            C.flat(e, GL, 2 + int(glow > 0.7), glow=True); C.flat(e & C.ell(vx + dx, hc[1], 1.0, 0.8), GL, 4, glow=True)
    # the crown floating over it
    cc = (hc[0] + (1 if not front else 0), hc[1] - 8); tl = -0.06 if not front else 0.0      # 1.0.1: the crown sits on the hood, not floating over it
    Q = lambda dx, dy: add(cc, rot((dx, dy), tl))
    band = C.poly([Q(-11, 0), Q(11, 0), Q(10, -5), Q(-10, -5)]); C.paint(band, AR, steps=[1, 2, 3], mix=0.0)
    C.paint(C.cap(Q(-11, -2.5), Q(11, -2.5), 0.9), GD, steps=[3, 4], mix=0.0, edge=False)
    for k, (dx, h) in enumerate(((-9, 6), (-4.5, 9), (0, 12), (4.5, 9), (9, 6))):
        blade(C, GD, Q(dx, -4), Q(dx, -4 - h), 2.2)
    C.flat(C.ell(*Q(0, -2.5), 1.6, 1.4), GL, 5, glow=True)
    # the near arm and the sword
    if front:
        ws = 1 if back else -1                                        # 1.0.1: the sword is in his right hand: on our left as he faces us, on our right from behind
        grip = (cx + ws * 22, sy + 50); sword(C, fm, grip, 0.05)
        for sgn in (-1, 1):
            sh = (cx + sgn * 14, sy + 6); hand = (cx + ws * 22, sy + 48) if sgn == ws else (cx - ws * 18, sy + 48)
            plate_arm(C, fm, [sh, add(lerp(sh, hand, 0.5), (sgn * 4, 0)), hand]); chain(C, fm, add(hand, (0, 5)), ph)
    else:
        sh = (cx + 10, sy + 6)
        if lift > 0: grip = lerp((cx + 26, sy + 44), (cx + 14, sy + 4), lift); ang = 0.12 + lift * (math.pi - 0.75)
        elif blow > 0: grip = (cx + 28, sy + 48); ang = 0.72
        else: grip = (cx + 26, sy + 44); ang = 0.12
        sword(C, fm, grip, ang)
        el = ik(sh, grip, 22, 22, 1 if lift < 0.4 else -1)
        plate_arm(C, fm, [sh, el, grip])
        for k in range(3): blade(C, AR, add(grip, (2 + k, 1)), add(grip, (5 + k * 1.5, 5)), 0.9, glint=False)
        chain(C, fm, add(lerp(el, grip, 0.8), (0, 3)), ph)
    if blow > 0:
        for dx in (-10, -3, 4, 11):
            p = (cx + 34 + 46 * math.sin(0.9) * 0 + dx + 20, G - 3)
            C.paint(C.tri((p[0] - 2, p[1]), (p[0] + 2, p[1]), (p[0] + dx * 0.3, p[1] - 9)) & ~C.op.copy(), SHADOW, steps=[1, 2, 3], mix=0.0)
    top_light(C, [CL, AR])
    return C.image()


def frames(fm):
    D = lambda **k: draw(fm, **k)
    return [D(ph=0.0), D(ph=0.8, bob=-1, glow=0.6),
            D(ph=1.6, lean=0.4), D(ph=2.4, bob=-1), D(ph=3.2, lean=-0.3), D(ph=4.0, bob=-1),
            D(lift=0.45, glow=0.7, ph=0.4),                                                         # 6 sword lifting
            D(blow=1.0, glow=1.0, ph=0.8, lean=0.8, bob=2),                                         # 7 the blow
            D(hurt=True, glow=0.2, lean=-0.8, ph=1.2),                                              # 8 hurt
            D(lift=1.0, glow=0.9, ph=0.6, bob=-2),                                                  # 9 sword high
            D(lift=0.2, glow=0.6, ph=1.0),                                                          # 10 lifting again
            D(view='front', ph=0.0), D(view='front', ph=1.5, bob=-1), D(view='back', ph=0.0), D(view='back', ph=1.5, bob=-1)]


if __name__ == '__main__':
    main('boss_final', frames, FORMS)
