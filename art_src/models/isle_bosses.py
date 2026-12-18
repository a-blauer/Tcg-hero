"""The boss at the end of each island's road: one of each, built for that island and nothing else like them."""
import math
from sculpt import *
from . import creature


def _sw(p): return math.sin(p.t * TAU) if p.t is not None else 0.0


@creature('boss_desert')
def boss_desert(m, p):
    """THE BURIED COLOSSUS - the statue of a forgotten king, risen to its waist out of the dune that covered it.
    Reference: a seated-pharaoh colossus of sandstone, seen from the waist up; everything below the waist is still under the
    sand, so it rises out of a wide low DUNE with ripples on it, and drags the dune with it. It is built of COURSED BLOCKS:
    level joints every few hand-spans, upright joints staggered. A block-square waist with a gold belt and a striped apron
    panel hanging at the front. A broad flat chest, wider than deep, with a gold-and-turquoise COLLAR lying on the shoulders
    and a turquoise SCARAB with gold wings set in the middle of the chest. Square shoulders. The near arm is whole: upper arm,
    forearm with a gold bracer, and a fist like a quarry block. The far arm is BROKEN OFF at the elbow, and sand runs out of
    the stump down to the dune. The head is a king's: a smooth flat face, a straight nose, a long narrow false BEARD on the
    chin, and the striped HEADCLOTH - wider than the head, flat on top, with two lappets hanging down in front of the
    shoulders - with a gold cobra standing on the brow. One eye is alight; the other is a dark hollow with a crack running
    down the cheek from it. Two arms (one broken), no legs to be seen, one head."""
    b = p.bob * .4; sw = _sw(p); slam = p.lunge; hx = p.lunge * 2.0 - (1.2 if p.hurt else 0); gold = '#e8b230'; glow = m.pal.get('eye') or '#6af0e0'; m.floor = 0.0
    course = where(lambda Q, N: (np.mod(Q[:, 1], 3.4) < .3) | ((np.abs(N[:, 1]) < .6) & (np.mod(Q[:, 0] + Q[:, 2] + np.floor(Q[:, 1] / 3.4) * 2.1, 5.2) < .3)), 'pat')
    worn = spots('belly', every=5.2, size=.3, top=-1.0, seed=5)
    band = where(lambda Q, N: np.mod(Q[:, 1], 1.9) < .85, gold)
    dx = hx * .3
    dune = m.ell((dx, 1.4, 0), (19.5, 5.6, 15.0), 'belly', paint=[where(lambda Q, N: np.mod(Q[:, 0] * .9 + np.sin(Q[:, 2] * .5) * 1.5, 3.1) < .36, 'acc')])
    for k in range(7):
        a = k * TAU / 7 + .4; m.ell((dx + math.cos(a) * 16.0, 1.0, math.sin(a) * 12.0), (5.2, 2.6, 4.6), 'belly', part=dune)
    W = V(hx * .5, 9.2 + b, 0); waist = m.box(W, (6.4, 4.4, 8.0), 'body', paint=[course, worn])
    m.box(W + V(.2, 3.4, 0), (6.9, 1.0, 8.5), gold, part=waist); m.box(W + V(6.6, -1.0, 0), (.7, 3.4, 2.6), 'feat', part=waist, paint=[band])      # belt and apron
    T = V(.8 + hx * .8, 19.4 + b, 0); chest = m.box(T, (7.0, 5.8, 10.2), 'body', euler(0, -4, 0), paint=[course, worn] + marks(p, every=5.0))
    m.ell(T + V(.8, 5.6, 0), (7.6, 1.5, 9.4), gold, part=chest, paint=[where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - T[0] + .01) * 2.6 + 20, 1.0) < .5, 'feat')])      # the collar
    sc = m.ell(T + V(7.3, .2, 0), (.8, 1.7, 1.3), 'feat', part=chest)                                                # the scarab, wings spread
    for z in (-1, 1): wing(m, T + V(7.3, .6, z * .9), T + V(7.2, 2.2, z * 5.0), 2.0, gold, face=(1, 0, 0), thick=.35, part=sc)
    m.line(T + V(7.3, -2.4, -6.0), T + V(7.5, -5.4, -3.6), (1, 0, 0), w=2); m.line(T + V(2.0, -1.0, 10.3), T + V(-1.0, -5.0, 10.3), (0, 0, 1), w=2); m.line(T + V(2.0, -1.0, -10.3), T + V(4.0, 3.0, -10.3), (0, 0, -1), w=2)
    for z in (-1, 1):
        S = T + V(-.2, 3.2, z * 12.6); sh = m.box(S, (4.2, 3.8, 3.6), 'body', part=chest, paint=[course, worn])
        whole = z > 0
        ang = math.radians(sw * 8 * z + ((slam * 105 if slam > 0 else slam * 150) if whole else -slam * 18)); rot = euler(0, math.degrees(ang), 0)
        d = lambda q, S=S, ang=ang, z=z: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * .6)
        arm = m.box(d(6.2), (2.7, 4.0, 2.7), 'body', rot, part=sh, paint=[worn])
        if whole:
            m.box(d(13.4), (3.0, 4.2, 3.0), 'body', rot, part=arm, paint=[worn]); m.box(d(15.6), (3.3, 1.3, 3.3), gold, rot, part=arm); m.box(d(20.2), (3.6, 3.2, 3.7), 'pat', rot, part=arm, paint=[worn])
        else:
            m.box(d(10.6), (2.2, 1.2, 2.3), 'pat', euler(18, math.degrees(ang) + 14, 10), part=arm); m.box(d(11.4) + V(.8, 0, 0), (1.2, 1.0, 1.3), 'body', euler(30, math.degrees(ang) - 20, 0), part=arm)      # the broken end
            e = d(11.6); m.limb(e, V(e[0] + .6, 4.6, e[2] + z * .6), .7, 1.7, 'belly', arm)                         # sand running out of it, down to the dune
    H = T + V(1.4 + hx * .3, 12.0, 0); neck = m.box(T + V(.8, 6.8, 0), (2.9, 1.6, 3.3), 'body', part=chest)
    cloth = m.box(H + V(-1.3, .6, 0), (3.3, 4.8, 6.3), 'feat', part=neck, paint=[band]); m.ell(H + V(-1.0, 5.0, 0), (4.2, 1.5, 6.1), 'feat', part=cloth, paint=[band])
    face = m.box(H, (3.5, 4.3, 3.5), 'body', part=cloth, paint=[worn])
    for z in (-1, 1):
        m.box(H + V(1.4, -6.9, z * 4.9), (1.0, 3.7, 1.7), 'feat', part=cloth, paint=[band])                           # the lappets
        lit = z > 0; col = glow if lit else '#2a1c12'
        m.dot(H + V(3.55, 1.0, z * 1.7), (1, 0, 0), '#2a1c12', 1.0); m.dot(H + V(3.56, 1.0, z * 1.7), (1, 0, 0), col, .62)      # the eyes, from the front
        m.dot(H + V(2.2, 1.0, z * 3.55), (0, 0, z), '#2a1c12', 1.0); m.dot(H + V(2.2, 1.0, z * 3.56), (0, 0, z), col, .62)       # and from the side
        if not lit: m.line(H + V(2.2, .2, z * 3.56), H + V(1.2, -3.6, z * 3.56), (0, 0, z), w=2); m.line(H + V(3.56, .2, z * 1.7), H + V(3.56, -3.4, z * 2.6), (1, 0, 0), w=2)
    m.box(H + V(3.9, -.4, 0), (.6, 1.5, .7), 'body', part=face); m.line(H + V(3.56, -2.6, -1.2), H + V(3.56, -2.6, 1.2), (1, 0, 0), w=2)      # nose, mouth
    m.box(H + V(3.0, -6.0, 0), (.9, 2.2, .9), 'pat', euler(0, 8, 0), part=face)                                          # the false beard
    m.chain([H + V(3.5, 3.4, 0), H + V(5.0, 4.6, 0), H + V(4.6, 6.6, 0)], [.8, .7, 1.1], gold, part=cloth)               # the cobra on the brow
    crest(m, p, [T + V(-6.4, 4.0, 0), T + V(-6.9, 0, 0), T + V(-6.4, -4.0, 0)], 1.6)


@creature('boss_tundra')
def boss_tundra(m, p):
    """THE GLACIER HEART - a beast of blue ice with something warm and red still beating inside it.
    Reference: built like a musk ox crossed with a glacier: FOUR legs like ice pillars on broad flat feet with three ice
    claws; a long heavy body, highest at the shoulder hump, sloping to the rump; the head carried LOW in front on a thick
    short neck. The ice is faceted - flat planes with pale edges - snow lies on everything that faces up, and the underside
    is deep blue. On EACH FLANK the ice is thin and clear in a round window, and through it, behind four pale ribs, a red
    HEART shows, bright in the middle. Along the back stands a range of ice SPIRES, tallest over the shoulders, leaning
    back, shortest at the rump. The head is a blunt wedge: a heavy brow, small bright eyes deep under it, a square muzzle,
    a lower jaw that drops when it strikes, two ice TUSKS that sweep forward and up from the jaw, and a beard of icicles
    under the chin. A short stump of a tail. Four legs, two tusks, one heart seen from both sides."""
    b = p.bob * .5; hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); lp = max(0.0, p.lunge); heart = m.pal['feat']; eye = m.pal.get('eye') or '#fff0a0'; m.floor = 0.0
    snow = where(lambda Q, N: N[:, 1] > .72, 'belly'); deep = where(lambda Q, N: N[:, 1] < -.35, 'pat')
    facet = where(lambda Q, N: np.mod(Q[:, 0] * .8 + Q[:, 1] * 1.1 + np.abs(Q[:, 2]) * .6 + 40, 5.0) < .34, 'acc')
    B = V(-1.0, 15.5 + b, 0); BR = (13.5, 8.6, 9.6); pulse = 1.0 + .14 * math.sin((p.t or 0) * TAU * 2) + .1 * p.breath
    def win(Q, N, r): return (np.abs(N[:, 2]) > .42) & (((Q[:, 0] - B[0] - 1.5) / r) ** 2 + ((Q[:, 1] - B[1] + .8) / r) ** 2 < 1.0)
    ribs = where(lambda Q, N: win(Q, N, 5.0) & (np.mod(Q[:, 0] - B[0] + Q[:, 1] * .25, 2.7) < .6), 'belly')
    body = m.ell(B, BR, 'body', euler(0, 4, 0), paint=[deep, facet, snow, where(lambda Q, N: win(Q, N, 5.8), 'pat'), where(lambda Q, N: win(Q, N, 5.0), '#14244a'),
        where(lambda Q, N: win(Q, N, 3.1 * pulse), heart), where(lambda Q, N: win(Q, N, 1.6 * pulse), '#ffd8c8'), ribs] + marks(p, every=5.0))
    HU = B + V(6.0, 4.0, 0); HR = (7.6, 7.2, 8.8); hump = m.ell(HU, HR, 'body', part=body, paint=[facet, snow])
    for i, (bx, bz, h, r_) in enumerate(((.25, 0, 14.0, 2.6), (.6, .5, 9.0, 2.0), (.6, -.5, 9.5, 2.0), (-.2, .45, 11.0, 2.2), (-.2, -.45, 10.5, 2.2))):      # the spires over the shoulders
        q, n = m.on(HU, HR, unit(V(bx, .8, bz))); m.limb(q - n * 1.2, q + n * h + V(-h * .32, 0, 0), r_, .15, 'acc' if i % 2 == 0 else 'body', hump, paint=[facet])
    for i, (bx, bz, h, r_) in enumerate(((-.2, 0, 9.0, 2.2), (-.5, .4, 6.6, 1.8), (-.5, -.4, 7.0, 1.8), (-.75, 0, 5.4, 1.6))):                                   # and the lower ones down the back
        q, n = m.on(B, BR, unit(V(bx, .75, bz)), euler(0, 4, 0)); m.limb(q - n * 1.2, q + n * h + V(-h * .36, 0, 0), r_, .15, 'body' if i % 2 == 0 else 'acc', body, paint=[facet])
    for z in (-1, 1):
        for i, x in enumerate((7.4, -9.6)):
            sx, sy = p.step((i * .5) + (0 if z > 0 else .5), 2.0, 1.6); f = V(x + sx, sy, z * 6.4)
            leg = m.limb((x, 12.4 + b, z * 5.8), f + V(0, 3.0, 0), 4.3, 3.5, 'body', paint=[facet, deep]); m.box(lerp(V(x, 12.4 + b, z * 5.8), f, .45) + V(2.6, 0, 0), (1.3, 2.2, 2.6), 'acc', euler(0, 8, 0), part=leg)
            ft = m.ell(f + V(.8, 1.8, 0), (4.7, 1.9, 4.5), 'pat', part=leg)
            for k in (-1, 0, 1): m.limb(f + V(4.2, 1.2, k * 2.4), f + V(6.6, .5, k * 2.9), 1.0, .15, 'acc', ft)
    Hd = V(15.0 + hx, 10.6 + b - lp * 1.4, 0); HdR = (5.4, 4.5, 4.9)
    m.limb(HU + V(4.0, -2.0, 0), Hd + V(-2.0, .8, 0), 6.6, 5.0, 'body', hump, paint=[facet, snow])
    skull = m.ell(Hd, HdR, 'body', euler(0, -14, 0), paint=[facet, snow]); m.box(Hd + V(2.6, 2.6, 0), (2.6, 1.0, 4.9), 'pat', euler(0, -14, 0), part=skull)      # the brow
    muz = m.ell(Hd + V(4.6, -1.4, 0), (3.5, 2.7, 3.5), 'body', part=skull, paint=[snow]); m.dot(Hd + V(8.0, -1.0, 1.2), (1, 0, 0), '#14244a', .5); m.dot(Hd + V(8.0, -1.0, -1.2), (1, 0, 0), '#14244a', .5)
    jaw = m.ell(Hd + V(3.6, -3.8 - lp * 1.6, 0), (3.7, 1.3, 3.1), 'pat', euler(0, -8 - lp * 20, 0), part=skull)
    for z in (-1, 1):
        q, n = m.on(Hd, HdR, unit(V(.55, .2, z * .8)), euler(0, -14, 0)); m.dot(q, n, '#14244a', 1.05); m.dot(q, n, eye, .6)
        m.chain([Hd + V(3.0, -3.4 - lp * 1.2, z * 2.8), Hd + V(6.8, -4.0 - lp * 1.2, z * 4.2), Hd + V(9.2, -.6 - lp * .6, z * 4.6)], [1.1, .85, .2], 'acc', part=jaw)      # the tusks
        m.limb(Hd + V(1.0, 3.6, z * 2.6), Hd + V(-1.2, 7.2, z * 3.6), 1.2, .15, 'acc', skull)                           # a short spire each side of the crown
    for k in range(5): m.limb(Hd + V(1.6 + k * 1.1, -4.6 - lp * 1.6, (k % 3 - 1) * 1.2), Hd + V(1.6 + k * 1.1, -6.4 - (k % 2) * 1.4 - lp * 1.6, (k % 3 - 1) * 1.2), .6, .1, 'acc', jaw)      # the icicle beard
    m.limb(B + V(-12.4, 1.0, 0), B + V(-16.6, -3.4, 0), 3.2, 1.2, 'body', body, paint=[facet, snow])                     # the stump of a tail
    crest(m, p, [B + V(-9.0, 6.2, 0), B + V(-4.0, 8.0, 0), B + V(1.0, 8.6, 0)], 1.6)


@creature('boss_swamp')
def boss_swamp(m, p):
    """OLD SNAPJAW - a snapping turtle as big as a boathouse, with half the fen growing on its back.
    Reference: an alligator snapping turtle. A broad LOW shell, wider than it is high, dark, with a rim that sticks out
    all round like the brim of a hat, and THREE KEELS running front to back along it, each a row of blunt pyramids, the
    middle row the tallest. The shell is overgrown: moss on the top faces, a stand of REEDS with brown cat-tail heads
    near the back, and bracket toadstools on one side. The HEAD is huge for the body and wedge-shaped, on a thick
    wrinkled neck: the upper jaw ends in a sharp downward HOOK like a hawk's beak, the lower jaw is a broad scoop, the
    inside of the mouth is pale, and on the floor of the mouth is a small pink worm-like LURE. Small bright eyes set far
    forward, ringed with little spikes of skin. FOUR thick bowed legs that stick out sideways from under the rim, scaly,
    each with four long pale claws. A TAIL as thick as a log at the root with a saw-ridge of plates along the top, curled
    round to one side. The jaw gapes wide when it strikes. Four legs, three keels, one tail."""
    b = p.bob * .3; hx = p.lunge * 3.4 - (1.4 if p.hurt else 0); lp = max(0.0, p.lunge); gape = .35 + lp * 1.0 - min(0.0, p.lunge) * .3; eye = m.pal.get('eye') or '#ffd75e'; m.floor = 0.0
    S = V(-3.0, 9.6 + b, 0); SR = (13.0, 7.2, 12.4)
    scute = where(lambda Q, N: ((np.mod(Q[:, 0] - S[0] + 2.6, 5.2) < .4) | (np.mod(np.abs(Q[:, 2]) + 2.75, 5.5) < .4)) & (N[:, 1] > -.1), 'body')
    moss = where(lambda Q, N: (N[:, 1] > .55) & (np.sin(Q[:, 0] * 1.3 + 2.0) * np.cos(Q[:, 2] * 1.1) + np.sin(Q[:, 0] * .5 + Q[:, 2] * .7) > .35), 'feat')
    under = m.ell(S + V(0, -3.6, 0), (12.2, 3.6, 11.4), 'belly')                                                         # the plate underneath
    rim = m.ell(S + V(0, -2.2, 0), (14.6, 2.2, 14.0), 'body', part=under, paint=[where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - S[0]) * 7.0 + 30, 1.0) < .14, 'pat')])
    shell = m.ell(S, SR, 'pat', part=rim, paint=[scute, moss] + marks(p, every=5.0))
    for kz, hh in ((0, 3.4), (-1, 2.5), (1, 2.5)):                                                                       # the three keels
        for i in range(5):
            q, n = m.on(S, SR, unit(V(-.8 + i * .4, .82 - abs(kz) * .14, kz * .5))); m.limb(q - n * 1.0, q + n * hh * (1.0 - abs(i - 2) * .14) + V(-.6, 0, 0), 2.1, .5, 'pat', shell, paint=[moss])
    for i, (rx, rz, h) in enumerate(((-.62, .3, 11.0), (-.7, .1, 13.5), (-.56, -.12, 10.0), (-.74, -.3, 12.0))):            # reeds, with their cat-tails
        q, n = m.on(S, SR, unit(V(rx, .7, rz))); tip = q + V(-.6 + i * .3, h, (i % 2 - .5) * 1.2); st = m.limb(q - n * .6, tip, .45, .3, 'feat', shell); m.limb(lerp(q, tip, .7), lerp(q, tip, .94), .95, .85, '#6a4426', st)
    for i, (rx, ry, r_) in enumerate(((.1, .25, 2.4), (-.25, .1, 2.0), (.38, .05, 1.7))):                                 # bracket toadstools on the flank
        for z in (-1, 1): q, n = m.on(S, SR, unit(V(rx, ry, z * .95))); m.ell(q + n * r_ * .5, (r_, r_ * .34, r_), '#d8b88a', euler(0, 0, z * 14), part=shell, paint=[where(lambda Q, N: N[:, 1] < -.2, 'belly')])
    for z in (-1, 1):
        for i, (hxx, fxx) in enumerate(((7.0, 11.0), (-11.0, -14.6))):
            sx, sy = p.step((i * .5) + (0 if z > 0 else .5), 2.0, 1.4); f = V(fxx + sx, sy, z * 15.6)
            leg = m.chain([S + V(hxx + 3.0, -3.0, z * 8.6), V(fxx - 1.0 + sx * .5, 5.4 + sy, z * 13.6), f + V(0, 2.0, 0)], [3.6, 3.1, 2.7], 'body', part=under, paint=[spots('pat', every=2.2, size=.3, top=-1.0, seed=4)])
            ft = m.ell(f + V(.8, 1.5, 0), (3.6, 1.5, 3.3), 'body', part=leg)
            for k in range(4): m.limb(f + V(3.2, 1.0, (k - 1.5) * 1.5), f + V(5.8, .35, (k - 1.5) * 1.9), .7, .12, 'acc', ft)
    N0 = S + V(11.0, -1.4, 0); Hd = V(16.8 + hx, 9.4 + b, 0); HdR = (6.2, 4.0, 5.4)
    neck = m.limb(N0, Hd + V(-3.0, 0, 0), 5.2, 4.4, 'body', under, paint=[where(lambda Q, N: np.mod(Q[:, 0], 1.7) < .36, 'pat')])
    head = m.ell(Hd + V(0, 1.0 + gape * .8, 0), HdR, 'body', euler(0, 6 + gape * 9, 0), part=neck, paint=[where(lambda Q, N: N[:, 1] < -.5, 'belly'), spots('pat', every=2.6, size=.3, top=.2, seed=2)])
    up = Hd + V(0, 1.0 + gape * .8, 0)
    bk = m.chain([up + V(4.6, .4 + gape * .5, 0), up + V(7.0, -.2 + gape * .9, 0), up + V(7.7, -2.6 + gape * .9, 0)], [2.7, 1.9, .3], 'body', part=head); m.limb(up + V(7.3, -1.2 + gape * .9, 0), up + V(7.7, -2.8 + gape * .9, 0), .9, .25, 'acc', bk)      # the hook
    jw = Hd + V(1.0, -2.4 - gape * 1.5, 0); jaw = m.ell(jw, (6.0, 1.4, 4.6), 'body', euler(0, -4 - gape * 15, 0), part=neck, paint=[where(lambda Q, N: N[:, 1] > .25, 'belly')])
    m.chain([jw + V(1.6, 1.0, 0), jw + V(2.4, 2.2, .5), jw + V(3.2, 1.9, -.4)], [.5, .45, .3], '#ff8aa0', part=jaw)        # the lure
    for z in (-1, 1):
        q, n = m.on(up, HdR, unit(V(.62, .34, z * .7)), euler(0, 6 + gape * 9, 0)); m.dot(q, n, '#1a1a12', 1.0); m.dot(q, n, eye, .62); m.dot(q, n, '#1a1a12', .22)
        for k in range(3): q2, n2 = m.on(up, HdR, unit(V(.3 - k * .22, .55, z * .78)), euler(0, 6 + gape * 9, 0)); m.limb(q2 - n2 * .3, q2 + n2 * 1.1, .5, .1, 'pat', head)
    tl = [S + V(-11.6, -2.4, 0), S + V(-15.6, -4.6, 3.0), S + V(-16.4, -6.6, 8.0), S + V(-12.0, -7.8, 12.6)]; tail = m.chain(tl, [3.6, 2.8, 1.9, .7], 'body', part=under)
    for i in range(3):
        for u in (.25, .75): q = lerp(tl[i], tl[i + 1], u); m.limb(q + V(0, 1.6 - i * .5, 0), q + V(-.4, 3.8 - i * .9, 0), 1.2 - i * .25, .2, 'pat', tail)
    crest(m, p, [S + V(-6.0, 6.2, 0), S + V(-1.0, 7.1, 0), S + V(4.0, 6.5, 0)], 1.6)


@creature('boss_volcanic')
def boss_volcanic(m, p):
    """THE CINDER TYRANT - a tyrant lizard of cooled lava, still molten underneath.
    Reference: a tyrannosaur. It walks on TWO great hind legs - thigh, a shin angled back, a long foot bone angled
    forward, three clawed toes - and carries its body level, balanced across the hips: the deep chest and enormous head
    out in front, a long heavy TAIL straight out behind, off the ground. The head is as long as the chest is deep: a boxy
    snout, a heavy ridge over each eye, jaws lined with long teeth, the lower jaw dropping wide when it strikes. The
    arms are absurdly SMALL, tucked under the chest, two claws each. Its hide is black basalt in rough plates, split by
    CRACKS that glow orange from the heat inside; its belly and the inside of its mouth glow brightest; its teeth, claws
    and eyes are white-hot. A row of obsidian PLATES stands along the spine from the neck to the tail's tip, and on the
    back of the skull five tall obsidian spikes make a CROWN. Two legs, two tiny arms, one tail, one crown."""
    b = p.bob * .6; sw = _sw(p); hx = p.lunge * 2.8 - (1.4 if p.hurt else 0); lp = max(0.0, p.lunge); gape = .3 + lp * 1.0 - min(0.0, p.lunge) * .25
    glow = m.pal['belly']; hot = m.pal['acc']; m.floor = 0.0
    crack = where(lambda Q, N: (np.abs(np.sin(Q[:, 0] * .9 + np.sin(Q[:, 1] * .8 + Q[:, 2] * .5) * 1.6)) < .09) | (np.abs(np.sin(Q[:, 1] * 1.0 + np.sin(Q[:, 0] * .6) * 1.5 + 1.0)) < .06), glow)
    under = where(lambda Q, N: N[:, 1] < -.5, glow); plate = spots('pat', every=3.6, size=.36, top=-1.0, seed=7)
    B = V(-1.0, 19.5 + b, 0); BR = (10.0, 7.2, 6.8); brot = euler(0, 10, 0)
    body = m.ell(B, BR, 'body', brot, paint=[plate, crack, under] + marks(p, every=5.0))
    CH = B + V(7.0, 2.2, 0); chest = m.ell(CH, (6.4, 6.6, 6.0), 'body', part=body, paint=[plate, crack, under])
    for z in (-1, 1):
        hindleg(m, p, B + V(-1.0, -1.6, z * 5.4), (1.4, 0, z * 6.6), 3.5, 'body', 0 if z > 0 else .5, 3.0, 2.4, foot_mat='pat', toes=3, paint=[crack], thigh=1.75)
        sh = CH + V(3.6, -4.4, z * 4.6); arm = m.chain([sh, sh + V(2.4, -2.6, z * .5), sh + V(4.6, -1.6, z * .3)], [1.5, 1.2, .9], 'body', part=chest)      # the little arms
        for k in (-1, 1): m.limb(sh + V(4.6, -1.6, z * .3 + k * .5), sh + V(6.0, -2.4, z * .3 + k * .7), .5, .1, hot, arm)
    Hd = V(14.6 + hx, 29.0 + b - lp * 2.4, 0); HdR = (6.0, 4.5, 4.7); hrot = euler(0, -6 - lp * 8, 0)
    neck = m.limb(CH + V(2.6, 3.4, 0), Hd + V(-3.0, -1.6, 0), 5.3, 4.5, 'body', chest, paint=[plate, crack])
    skull = m.ell(Hd, HdR, 'body', hrot, part=neck, paint=[plate, crack]); snout = m.ell(Hd + V(5.6, -.8 - lp * .6, 0), (5.0, 3.3, 3.7), 'body', hrot, part=skull, paint=[crack])
    jw = Hd + V(4.0, -3.6 - gape * 2.2 - lp * .6, 0); jaw = m.ell(jw, (6.0, 1.6, 3.5), 'pat', euler(0, -8 - gape * 22, 0), part=neck, paint=[where(lambda Q, N: N[:, 1] > .2, glow)])
    m.ell(Hd + V(4.6, -3.0 - lp * .6, 0), (5.4, 1.0, 3.3), glow, hrot, part=skull)                                        # the roof of the mouth, alight
    for z in (-1, 1):
        q, n = m.on(Hd, HdR, unit(V(.42, .3, z * .85)), hrot); m.dot(q, n, '#14080a', 1.15); m.dot(q, n, hot, .7)
        m.limb(Hd + V(1.0, 3.3, z * 3.3), Hd + V(4.8, 4.0, z * 3.0), 1.5, .9, 'pat', skull)                                  # the brow ridge
        m.dot(Hd + V(10.2, .2 - lp * .6, z * 1.4), unit(V(.8, .3, z * .5)), '#14080a', .5)
        for k in range(5):
            m.limb(Hd + V(3.0 + k * 1.6, -3.2 - lp * .6, z * 2.9), Hd + V(3.0 + k * 1.6, -5.0 - lp * .6, z * 2.9), .6, .1, hot, skull)      # teeth above
            a_ = jw + V(-1.6 + k * 1.6, 1.0 + (k - 2) * gape * .5, z * 2.8); m.limb(a_, a_ + V(0, 1.5, 0), .55, .1, hot, jaw)          # and below
    for k in range(5):                                                                                                   # the crown
        a = (k - 2) * .46; t_ = 2 - abs(k - 2); m.limb(Hd + V(-2.4, 3.0, math.sin(a) * 3.6), Hd + V(-5.6 - t_ * 1.0, 7.6 + t_ * 1.7, math.sin(a) * 6.0), 1.35, .12, 'pat', skull)
    sway = sw * 2.6; tl = [B + V(-8.6, -.6, 0), B + V(-15.5, -2.6, sway * .3), B + V(-21.5, -3.6, sway * .7), B + V(-26.0, -3.0, sway)]
    tail = m.chain(tl, [5.4, 3.9, 2.4, .7], 'body', part=body, paint=[plate, crack])
    spine = [(Hd + V(-3.6, .6, 0), 2.0), (CH + V(1.5, 6.4, 0), 3.0), (B + V(4.0, 7.6, 0), 3.8), (B + V(0, 7.6, 0), 4.2), (B + V(-4.4, 6.6, 0), 3.8), (B + V(-8.4, 4.6, 0), 3.2), (tl[1] + V(0, 3.8, 0), 2.6), (lerp(tl[1], tl[2], .5) + V(0, 3.0, 0), 2.2), (tl[2] + V(0, 2.3, 0), 1.7)]
    for q, h in spine: m.limb(q - V(0, .8, 0), q + V(-h * .45, h, 0), h * .42, .12, 'pat', body, paint=[where(lambda Q, N, q=q: Q[:, 1] < q[1] + .4, glow)])      # the plates along the spine, hot at the root
    crest(m, p, [B + V(-6.0, 5.8, 0), B + V(-2.0, 7.4, 0), B + V(2.0, 7.6, 0)], 1.5)


@creature('boss_crystal')
def boss_crystal(m, p):
    """THE PRISM SOVEREIGN - a ruler grown, not born, out of the crystal of its own cave.
    Reference: a tall crowned figure in a gown, all of it crystal. There are NO legs: from a narrow waist the body flares
    into a GOWN of long crystal shards that reach the ground all round, like the petals of a flower turned upside down,
    in amethyst, rose and pale blue by turns. A narrow waist; a slender faceted TORSO with a rose gem set in the breast.
    On each shoulder a cluster of THREE tall shards stands up and out. Two long thin arms: the near one holds a SCEPTRE
    taller than the Sovereign itself, a straight gold rod with a great double-pointed prism at its head, half blue, half
    rose; the far hand is open, its fingers long shards. Behind the head, fixed to the upper back, a HALO of nine long
    thin shards fans out like a rising sun. The HEAD is small, white and faceted, with two bright slanting eyes and no
    mouth, and on it a gold CROWN of five points. Bands of colour cross every surface where the light splits.
    Two arms, no legs, one sceptre, one crown."""
    b = p.bob * .5; sw = _sw(p); hx = p.lunge * 1.8 - (1.0 if p.hurt else 0); lp = max(0.0, p.lunge); gold = '#ffd75e'; m.floor = 0.0
    facet = where(lambda Q, N: np.mod(Q[:, 0] * 1.1 + Q[:, 1] * .7 + np.abs(Q[:, 2]) * .9 + 40, 4.2) < .3, 'acc')
    split = where(lambda Q, N: np.mod(Q[:, 1] + Q[:, 0] * .3, 6.4) < .7, 'feat'); split2 = where(lambda Q, N: np.mod(Q[:, 1] + Q[:, 0] * .3 + 2.6, 6.4) < .5, gold)
    core = m.limb((hx * .3, 15.0 + b, 0), (0, 1.2, 0), 3.8, 8.6, 'pat', paint=[facet])
    cols = ('body', 'belly', 'feat')
    for k in range(12):                                                                                                  # the gown
        a = k * TAU / 12 + .26; ca, sa = math.cos(a), math.sin(a); out = 11.8 - (k % 2) * 1.6
        m.limb(V(hx * .3 + ca * 2.6, 15.6 + b, sa * 2.6), V(ca * out, .5, sa * out * .86), 2.9, .45, cols[k % 3], core, paint=[facet, split, split2])
    waist = m.limb((hx * .4, 14.6 + b, 0), (hx * .7, 19.4 + b, 0), 3.2, 2.3, 'pat', core); m.ell((hx * .5, 16.2 + b, 0), (3.5, .9, 3.5), gold, part=waist)
    T = V(hx * .8, 22.8 + b, 0); TR = (4.2, 4.6, 5.4); torso = m.ell(T, TR, 'body', part=waist, paint=[facet, split] + marks(p, every=4.0))
    q, n = m.on(T, TR, unit(V(1, .1, 0))); m.dot(q, n, gold, 1.9); m.dot(q, n, m.pal['belly'], 1.35); m.dot(q + V(0, .4, 0), n, '#ffffff', .4)      # the gem in the breast
    NK = T + V(-.2, 4.6, 0)
    for k in range(9):                                                                                                   # the halo behind the head
        a = (k - 4) * .36; L = 12.5 - abs(k - 4) * .9; m.limb(NK + V(-2.4, .6, math.sin(a) * 2.2), NK + V(-3.6, 1.0 + math.cos(a) * L, math.sin(a) * L), 1.25, .1, cols[k % 3] if k % 2 else 'acc', torso, paint=[facet])
    for z in (-1, 1):
        S = T + V(0, 3.0, z * 5.9); sh = m.ell(S, (2.5, 2.3, 2.5), 'pat', part=torso)
        for k in range(3): m.limb(S + V(0, .6, z * .6), S + V(-1.2 + k * .9, 7.0 - k * 1.9, z * (2.6 + k * 2.0)), 1.5, .12, ('feat', 'acc', 'belly')[k], sh, paint=[facet])
        if z > 0:                                                                                                        # the sceptre arm
            tip_f = lp * 7.0 + min(0.0, p.lunge) * -3.0; hand = S + V(6.6 + lp * 2.0, -5.6 + lp * 1.6, 3.6)
            arm = m.chain([S, S + V(2.0, -4.6, 3.0), hand], [1.3, 1.05, .9], 'body', part=sh, paint=[facet])
            foot = V(hand[0] - tip_f * .55, 1.0 + lp * 3.0, hand[2] + .4); d_ = unit(hand - foot); top = hand + d_ * (17.0 + b * .0)
            rod = m.limb(foot, top, .7, .7, gold, arm); m.ell(hand, (1.3, 1.3, 1.3), 'body', part=arm)
            m.limb(top - d_ * .6, top + d_ * 5.4, 2.9, .15, 'feat', rod, paint=[facet]); m.limb(top + d_ * .2, top - d_ * 3.6, 2.9, .3, 'belly', rod, paint=[facet]); m.limb(top - d_ * .45, top + d_ * .45, 1.5, 1.5, gold, rod)
        else:                                                                                                            # the open hand
            hand = S + V(4.6, -3.0 + sw * .6, -2.6); arm = m.chain([S, S + V(1.4, -4.2, -2.2), hand], [1.3, 1.05, .9], 'body', part=sh, paint=[facet])
            for k in range(4): m.limb(hand, hand + V(1.8 + (k % 2) * .5, 1.6 - k * .9, -1.0 + k * .5), .5, .08, 'acc', arm)
    H = NK + V(.8 + hx * .2, 4.8, 0); HR = (3.1, 3.8, 3.1); m.limb(NK + V(0, -.4, 0), H + V(0, -2.2, 0), 1.5, 1.2, 'pat', torso)
    head = m.ell(H, HR, 'acc', part=torso, paint=[where(lambda Q, N: np.mod(Q[:, 0] * 1.3 + Q[:, 1] * .9 + np.abs(Q[:, 2]) + 40, 2.6) < .22, 'feat')])
    for z in (-1, 1):
        q, n = m.on(H, HR, unit(V(.7, .1, z * .62))); m.line(q + V(0, -.5, -z * .5), q + V(0, .6, z * .6), n, m.pal['belly'], w=2); m.dot(q, n, m.pal['feat'], .5)
    m.limb(H + V(0, 2.5, 0), H + V(0, 3.5, 0), 2.7, 2.9, gold, head)                                                       # the crown: a band and five points
    for k in range(5): a = k * TAU / 5; m.limb(H + V(math.cos(a) * 2.4, 3.3, math.sin(a) * 2.4), H + V(math.cos(a) * 3.3, 7.4 + (1.4 if k == 0 else 0), math.sin(a) * 3.3), .75, .08, gold, head)
    crest(m, p, [T + V(-3.8, 2.0, 0), T + V(-4.1, 0, 0), T + V(-3.8, -2.0, 0)], 1.3)


@creature('boss_coast')
def boss_coast(m, p):
    """THE TIDE MOTHER - a nautilus old enough to have a reef on her shell, guarding her clutch.
    Reference: a chambered nautilus, on the sea floor. A great SPIRAL SHELL stands on edge, higher than long and narrow
    from side to side: cream, with rust-brown tiger STRIPES that fan out from the centre of the coil over the top and
    back and fade toward the opening, and the centre of the coil showing as a dark whorl on each flank. Barnacles and a
    sprig of pink coral grow on its crown. The opening faces forward and down, and is covered by a leathery spotted HOOD.
    Under the hood, the animal: a soft head with a huge EYE on each side - pale, gold-ringed, with a dark slot of a pupil -
    and EIGHT arms spreading forward and to the sides along the ground, thick at the root, each curling up at its tip,
    paler underneath. Between the two middle arms, on the sand in front of her, lies her CLUTCH: five pearls. Two of the
    arms rise high to strike. Eight arms, two eyes, one shell."""
    b = p.bob * .5; sw = _sw(p); hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); lp = max(0.0, p.lunge); wind = max(0.0, -p.lunge); eye = m.pal.get('eye') or '#f0b040'; m.floor = 0.0
    rust = '#b8643a'; SC = V(-6.0, 18.4 + b, 0); SR = (12.6, 12.8, 7.6); U = V(SC[0] + 2.4, SC[1] - 2.2)
    def ang(Q): return np.arctan2(Q[:, 1] - U[1], Q[:, 0] - U[0])
    stripe = where(lambda Q, N: (np.mod(ang(Q) * 2.9 + np.hypot(Q[:, 0] - U[0], Q[:, 1] - U[1]) * .1, 1.0) < .46) & ((ang(Q) > .5) | (ang(Q) < -2.2)) & (np.hypot(Q[:, 0] - U[0], Q[:, 1] - U[1]) > 4.4), rust)
    pearl = where(lambda Q, N: (ang(Q) < .5) & (ang(Q) > -1.3) & (np.hypot(Q[:, 0] - U[0], Q[:, 1] - U[1]) > 9.0), 'acc')
    shell = m.ell(SC, SR, '#efe2c4', paint=[stripe, pearl] + marks(p, every=5.0))
    for z in (-1, 1):
        wh = m.ell(V(U[0], U[1], z * 7.0), (3.6, 3.6, 1.6), rust, part=shell); m.dot(V(U[0], U[1], z * 8.62), (0, 0, z), '#5a2c18', 1.5); m.dot(V(U[0] - .4, U[1] + .3, z * 8.64), (0, 0, z), '#efe2c4', .6)      # the heart of the coil
    for i, (dx_, dz_, h) in enumerate(((-.3, .2, 1.6), (.1, -.25, 1.3), (-.55, -.1, 1.8), (.35, .15, 1.2))):               # barnacles
        q, n = m.on(SC, SR, unit(V(dx_, .9, dz_))); m.limb(q - n * .4, q + n * h, 1.3, .7, '#d8d0c0', shell); m.dot(q + n * (h + .05), n, '#5a5048', .42)
    q, n = m.on(SC, SR, unit(V(-.12, .97, 0))); cb = m.limb(q - n * .4, q + n * 3.0, .7, .55, '#ff8aa8', shell)             # the coral
    for (dx_, dz_, L) in ((-1.8, .8, 2.6), (1.6, -.6, 2.8), (.2, 1.4, 2.2)): m.limb(q + n * 2.4, q + n * 2.4 + V(dx_, L, dz_), .5, .3, '#ff8aa8', cb)
    Hd = V(9.0 + hx, 8.4 + b, 0); HdR = (6.4, 5.4, 6.4)
    hood = m.ell(SC + V(11.4, -3.4, 0) + V(hx * .5, 0, 0), (5.6, 7.4, 7.2), 'pat', euler(0, -24, 0), part=shell, paint=[spots('body', every=2.6, size=.4, top=-1.0, seed=3)])
    head = m.ell(Hd, HdR, 'body', part=hood, paint=[where(lambda Q, N: N[:, 1] < -.3, 'belly'), spots('pat', every=2.8, size=.3, top=.1, seed=6)])
    for z in (-1, 1):
        q, n = m.on(Hd, HdR, unit(V(.3, .3, z * .9))); m.dot(q, n, '#fff6d8', 2.1); m.dot(q, n, eye, 1.6); m.line(q + V(-.9, 0, 0), q + V(.9, 0, 0), n, '#1a1420', w=3)
    for k in range(8):                                                                                                   # the eight arms
        a = (k - 3.5) * .44; ca, sa = math.cos(a), math.sin(a); raised = k in (2, 5); L = 13.4 - abs(k - 3.5) * .9
        up = (lp * 13.0 + wind * 16.0) if raised else 0.0; wv = math.sin((p.t or 0) * TAU + k * 1.3) * .8 if p.t is not None else 0.0
        base = Hd + V(ca * 4.2, -2.6, sa * 4.2); fwd = V(ca, 0, sa)
        pts = [base, base + fwd * L * .34 + V(0, -3.4 + up * .45, 0) + V(0, 0, wv), base + fwd * L * (.7 + lp * .2 * raised) + V(0, -4.4 + up * .9, 0), base + fwd * L * (1.0 + lp * .25 * raised) + V(0, -1.6 + up + (0 if raised else 2.4), wv * 1.5)]
        m.chain(pts, [2.9, 2.4, 1.7, .6], 'body', part=head, paint=[where(lambda Q, N: N[:, 1] < -.15, 'belly'), spots('pat', every=2.2, size=.3, top=.2, seed=k)])
    PC = V(Hd[0] + 9.6, 1.5, 0)
    for i, (dx_, dz_) in enumerate(((0, 0), (1.9, 1.5), (1.9, -1.5), (-1.7, 1.6), (-1.7, -1.6))): m.ball(PC + V(dx_, .1 + (i == 0) * 1.5, dz_), 1.55, 'acc', paint=[where(lambda Q, N: (N[:, 1] > .5) & (N[:, 0] > .1), '#ffe6f2')])      # her clutch
    crest(m, p, [SC + V(-7.0, 9.4, 0), SC + V(-2.0, 12.0, 0), SC + V(4.0, 11.2, 0)], 1.5)


def _r2(v, a):
    """A point turned in the upright plane that runs front to back."""
    c, s_ = math.cos(a), math.sin(a); return V(v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2])


@creature('boss_autumn')
def boss_autumn(m, p):
    """THE HARVEST WARDEN - what the fields put up to guard the last sheaf, and nobody took down.
    Reference: a harvest figure three times the height of a man: a wicker man with a lantern for a head. Two LEGS, each a
    thick sheaf of straw bound with rope at ankle and knee, splaying into loose ends for feet. A flaring straw kilt bound
    with a rope belt. The TORSO is an open wicker basket - upright withies and level hoops - with embers glowing in the
    gaps between them. A rough wooden BEAM runs through the shoulders from side to side, as on a scarecrow, and over it
    lies a MANTLE of dead leaves, red, orange and yellow, each leaf hanging point down. Two long arms of bound straw
    with twig fingers. The near hand grips a SCYTHE: a long wooden pole, and at its top a wide curved steel blade that
    sweeps forward and down like a crescent moon. The far hand holds up an iron LANTERN on a short chain. The head is a
    great PUMPKIN, ribbed from stem to base, with a face cut in it - two triangle eyes and a wide zigzag mouth - and
    fire inside. A crooked green stem on top. A black CROW sits on top of the pumpkin beside the stem. Two legs, two arms, one scythe."""
    b = p.bob * .6; sw = _sw(p); hx = p.lunge * 2.0 - (1.2 if p.hurt else 0); lp = max(0.0, p.lunge); wind = max(0.0, -p.lunge); glow = m.pal['belly']; wood = '#5a4030'; rope = '#e8d8a8'; m.floor = 0.0
    def strands(cx, cz, n_=15): return where(lambda Q, N, cx=cx, cz=cz: np.mod(np.arctan2(Q[:, 2] - cz, Q[:, 0] - cx) * n_ / TAU + np.sin(Q[:, 1] * .5) * .12, 1.0) < .3, 'pat')      # straws run the length of a sheaf
    strand = strands(hx * .4, 0.0, 22); face_lit = m.pal.get('eye') or '#ffe08a'
    def tie(y): return where(lambda Q, N, y=y: np.abs(Q[:, 1] - y) < .55, rope)
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 2.4, 1.8); f = V(.5 + sx, sy, z * 4.4)
        leg = m.limb((hx * .2, 17.0 + b, z * 3.4), f + V(0, 1.6, 0), 2.7, 3.1, 'body', paint=[strands(f[0], f[2], 11), tie(3.6 + sy), tie(8.4 + sy * .5)])
        for k in range(6): a = k * TAU / 6; m.limb(f + V(0, 1.8, 0), f + V(math.cos(a) * 3.6, .3, math.sin(a) * 3.2), 1.1, .3, 'body', leg)
    kilt = m.limb((hx * .4, 20.4 + b, 0), (hx * .25, 14.2 + b, 0), 4.5, 5.6, 'body', paint=[strand, where(lambda Q, N: (Q[:, 1] < 10.6 + b) & (np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx * .3) * 11 / TAU, 1.0) < .5), 'pat')]); m.ell((hx * .4, 20.6 + b, 0), (5.2, .9, 5.2), rope, part=kilt)
    T = V(hx * .7, 26.6 + b, 0); TR = (6.2, 7.0, 7.2)
    wick = where(lambda Q, N: (np.mod(Q[:, 1], 2.3) < .75) | (np.mod(np.arctan2(Q[:, 2], Q[:, 0] - T[0]) * 5.1 + 20, 1.0) < .34), 'pat')
    torso = m.ell(T, TR, glow, part=kilt, paint=[where(lambda Q, N: np.abs(N[:, 1]) > .8, 'pat'), where(lambda Q, N: (np.abs(Q[:, 1] - T[1]) < 2.0) & (np.abs(N[:, 1]) < .8), '#ffd75e'), wick] + marks(p, every=5.0))
    YK = T + V(-.2, 6.6, 0); beam = m.limb(YK + V(0, 0, -11.6), YK + V(0, 0, 11.6), 1.3, 1.3, wood, torso)
    leaves = ('#d2521e', '#e8a020', '#b02a1a', '#e8c040')
    for z in (-1, 1):
        for k in range(7):                                                                                               # the mantle of leaves
            root = YK + V(-.6 + (k % 3 - 1) * 1.5, .9, z * (1.6 + k * 1.35)); wing(m, root, root + V(-1.4 + (k % 2) * 2.6, -5.2 - (k % 3) * .9, z * 1.6), 3.0, leaves[(k + (z > 0)) % 4], face=(1, .2, 0), thick=.35, part=beam)
        S = YK + V(0, -.6, z * 9.4)
        if z > 0:
            swing = lp * 1.25 - wind * .7; hand = S + _r2(V(4.6, -6.4, 0), swing * .5) + V(0, 0, 1.4)
            arm = m.chain([S, S + _r2(V(1.6, -4.6, 0), swing * .3) + V(0, 0, 1.6), hand], [2.1, 1.8, 1.6], 'body', part=beam); m.ell(hand + V(-.5, .9, 0), (1.8, .7, 1.8), rope, part=arm)
            for k in range(3): m.limb(hand, hand + V(1.0, -1.6 + k * .5, (k - 1) * 1.0), .5, .12, wood, arm)
            p0 = hand + _r2(V(-3.2, -10.5, 0), -swing); p1 = hand + _r2(V(3.6, 14.0, 0), -swing); pole = m.limb(p0, p1, .75, .7, wood, arm)
            bl = [p1, p1 + _r2(V(5.6, 1.6, 0), -swing), p1 + _r2(V(10.6, -.8, 0), -swing), p1 + _r2(V(14.0, -5.4, 0), -swing)]
            m.chain(bl, [1.5, 1.35, .95, .12], 'acc', part=pole, paint=[where(lambda Q, N: N[:, 1] < -.2, '#8a929c')]); m.ball(p1, 1.25, '#3a3030', part=pole)
        else:
            hand = S + V(5.4, 1.8 + sw * .5, -1.6); arm = m.chain([S, S + V(2.6, -3.6, -1.8), hand], [2.1, 1.8, 1.6], 'body', part=beam); m.ell(hand + V(-.7, -.6, 0), (1.8, .7, 1.8), rope, part=arm)
            ch = m.limb(hand, hand + V(.2, -2.6, 0), .3, .3, '#3a3030', arm); L0 = hand + V(.2, -4.6, 0)
            m.box(L0, (1.5, 1.9, 1.5), '#3a3030', part=ch, paint=[where(lambda Q, N: (np.abs(N[:, 1]) < .7) & (np.abs(Q[:, 1] - L0[1]) < 1.3) & ((np.abs(Q[:, 0] - L0[0]) < 1.0) | (np.abs(Q[:, 2] - L0[2]) < 1.0)), glow)]); m.limb(L0 + V(0, 1.9, 0), L0 + V(0, 2.9, 0), 1.3, .2, '#3a3030', ch)
    H = T + V(.9 + hx * .3, 12.0, 0); HR = (5.6, 4.9, 5.6); m.limb(T + V(0, 6.6, 0), H + V(0, -3.6, 0), 2.1, 2.3, 'body', torso)
    rib = where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - H[0]) * 10.0 / TAU + .5, 1.0) < .15, '#a83c12')
    eyes = where(lambda Q, N: (N[:, 0] > -.25) & (Q[:, 1] > H[1] + .3) & (Q[:, 1] < H[1] + 2.9) & (np.abs(np.abs(Q[:, 2]) - 3.0) < (H[1] + 2.9 - Q[:, 1]) * .6), face_lit)      # set wide, so one shows from the side
    tooth = lambda zz: np.abs(np.mod(zz + 9.0, 1.8) - .9) * 1.0
    mouth = where(lambda Q, N: (N[:, 0] > -.3) & (np.abs(Q[:, 2]) < 5.0 - (H[1] - 1.0 - Q[:, 1]) * .5) & (Q[:, 1] < H[1] - .8 - tooth(Q[:, 2])) & (Q[:, 1] > H[1] - 3.3 + tooth(Q[:, 2] + .9) - lp * .8), face_lit)
    head = m.ell(H, HR, 'feat', part=torso, paint=[rib, eyes, mouth])
    st = m.chain([H + V(0, 4.5, 0), H + V(-.6, 6.4, .4), H + V(-2.2, 7.6, .6)], [1.3, 1.0, .7], '#4a6a2a', part=head); wing(m, H + V(.4, 4.8, .6), H + V(3.4, 5.6, 2.4), 2.4, '#5a8a34', face=(0, 1, 0), thick=.3, part=st)
    cq = H + V(-2.6, 3.4, 1.4); crow = m.ell(cq + V(0, 1.6, 0), (2.2, 1.6, 1.4), '#1c1a24', euler(0, 14, 0), part=head); m.ball(cq + V(1.9, 2.9, 0), 1.15, '#1c1a24', part=crow)      # the crow on its head
    m.limb(cq + V(2.8, 2.9, 0), cq + V(4.3, 2.5, 0), .45, .1, '#e8b230', crow); m.limb(cq + V(-1.8, 1.8, 0), cq + V(-4.4, 1.0, 0), .9, .3, '#1c1a24', crow); m.dot(cq + V(2.4, 3.3, .9), (.3, .2, 1), '#ffffff', .3); m.dot(cq + V(2.4, 3.3, -.9), (.3, .2, -1), '#ffffff', .3)
    crest(m, p, [T + V(-5.6, 3.0, 0), T + V(-6.1, 0, 0), T + V(-5.6, -3.0, 0)], 1.5)


@creature('boss_fungal')
def boss_fungal(m, p):
    """THE ELDER MOREL - the oldest thing in the grove, and the grove is mostly it.
    Reference: a morel mushroom as tall as a house, with a face. A thick pale STALK, wrinkled lengthwise, wider at the
    foot, where it breaks into SEVEN heavy roots that sprawl out over the ground all round. High on the front of the
    stalk an old sad FACE: two sunken hollows with a small green light deep in each, heavy drooping brow folds, a long
    knob of a nose, a down-turned mouth, and under it a BEARD of pale hanging threads. Bracket fungi grow up both sides
    of the stalk like steps. Two ARMS of twisted root come out of the stalk below the cap; each ends in a fist that is
    a cluster of three small mushrooms. The CAP is a morel's: a tall cone, taller than the stalk, rounded at the bottom
    and pointed at the top, leaning back a little; its whole surface a HONEYCOMB of pale raised ridges round deep dark
    pits, and here and there a pit glows green. Little glowing mushrooms grow on the roots. No legs: seven roots, two arms."""
    b = p.bob * .4; sw = _sw(p); hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); lp = max(0.0, p.lunge); wind = max(0.0, -p.lunge); glow = m.pal['acc']; m.floor = 0.0
    wr = where(lambda Q, N: np.mod(Q[:, 0] * 1.6 + np.sin(Q[:, 1] * .5) * 1.2 + Q[:, 2] * 1.2, 2.4) < .32, '#c4b49c'); lean = hx * .5
    stalk = m.chain([(0, 2.0, 0), (lean * .4, 9.0 + b * .5, 0), (lean, 18.0 + b, 0)], [6.8, 5.5, 5.0], 'belly', paint=[wr, where(lambda Q, N: Q[:, 1] < 3.2, '#c4b49c')])
    for k in range(7):                                                                                                   # the roots
        a = k * TAU / 7 + .3; ca, sa = math.cos(a), math.sin(a)
        rt = m.chain([V(ca * 3.6, 3.2, sa * 3.6), V(ca * 9.2, 2.8 + (k % 2) * .9, sa * 8.2), V(ca * 13.6, .6, sa * 11.6)], [2.6, 1.7, .5], 'belly', part=stalk, paint=[wr])
        if k % 2 == 0:
            q = V(ca * 9.4, 4.0 + (k % 2) * .9, sa * 8.4); s2 = m.limb(q - V(0, .8, 0), q + V(0, 2.4, 0), .6, .5, 'belly', rt); m.ell(q + V(0, 2.8, 0), (1.9, 1.2, 1.9), 'feat', part=s2, paint=[spots(glow, every=1.3, size=.3, top=.1, seed=k)])
    F = V(lean * .7, 12.4 + b * .7, 0)
    for z in (-1, 1):
        q = F + V(4.9, .8, z * 2.2); n = unit(V(1, 0, z * .4)); m.dot(q, n, '#3a2a30', 1.55); m.dot(q + V(0, -.2, 0), n, glow, .7)
        m.limb(F + V(4.6, 3.0, z * .9), F + V(4.2, 1.9, z * 4.2), 1.2, .8, 'belly', stalk, paint=[wr])                       # the drooping brow
        for i in range(3): q2 = V(lean * (.3 + i * .2), 6.0 + i * 3.6 + b * .4, z * (5.6 - i * .3)); r_ = 2.6 - i * .4; m.ell(q2 + V(-.6 + i * .4, 0, z * r_ * .4), (r_, r_ * .32, r_), '#d8a05a', euler(0, 0, z * 10), part=stalk, paint=[where(lambda Q, N: N[:, 1] < -.2, 'belly')])
        S = V(lean * .9, 15.6 + b, z * 4.6); near = z > 0; up = (lp * 1.1 - wind * 1.3) if near else 0.0
        el = S + V(2.6 - up * 1.0, -3.4 + wind * 5.0 * near, z * 4.4); hd = el + _r2(V(5.6, -2.4, 0), -up * .3 + wind * 1.4 * near) + V(0, -lp * 3.0 * near, z * 1.0)
        arm = m.chain([S, el, hd], [2.2, 1.7, 1.5], 'belly', part=stalk, paint=[wr])
        for k in range(3): c_ = hd + V(.8 + (k % 2) * 1.2, .6 + (k - 1) * 1.3, (k - 1) * 1.5 * z); m.limb(hd, c_, .7, .6, 'belly', arm); m.ell(c_ + V(.4, .5, 0), (1.9, 1.2, 1.9), 'feat', part=arm, paint=[spots(glow, every=1.3, size=.3, top=.1, seed=k)])
    m.ell(F + V(5.3, -1.2, 0), (1.3, 1.9, 1.2), 'belly', part=stalk)                                                        # the nose
    m.line(F + V(5.2, -4.0 - lp * .5, -2.0), F + V(5.4, -3.2, 0), (1, 0, 0), '#3a2a30', w=2); m.line(F + V(5.4, -3.2, 0), F + V(5.2, -4.0 - lp * .5, 2.0), (1, 0, 0), '#3a2a30', w=2)
    for k in range(7): z_ = (k - 3) * .8; m.limb(F + V(4.9 - abs(z_) * .15, -4.4, z_), F + V(5.4 - abs(z_) * .15, -8.6 + abs(z_) * 1.1, z_ * 1.15), .5, .12, '#f4ecd8', stalk)      # the beard
    C = V(lean * 1.4 - 1.0, 28.6 + b, 0); CR = (8.6, 11.6, 8.6); crot = euler(0, 5, 0)
    honey = where(lambda Q, N: (np.abs(np.sin(Q[:, 1] * 1.2 + np.sin(Q[:, 0] * .9) * .8)) < .22) | (np.abs(np.sin(np.arctan2(Q[:, 2], Q[:, 0] - C[0]) * 5.0 + Q[:, 1] * .45)) < .2), 'body')
    lit = spots(glow, every=3.6, size=.22, top=-1.0, seed=9)
    cap = m.ell(C, CR, 'pat', crot, part=stalk, paint=[lit, honey] + marks(p, every=5.0)); m.limb(C + V(-.6, 5.0, 0), C + V(-2.6, 16.6, 0), 6.6, 1.6, 'pat', cap, paint=[lit, honey])
    m.ell(C + V(.8, -9.8, 0), (7.6, 1.9, 7.6), 'body', crot, part=cap)
    crest(m, p, [C + V(-7.6, 3.0, 0), C + V(-8.4, -1.0, 0), C + V(-7.4, -5.0, 0)], 1.5)


@creature('boss_steppe')
def boss_steppe(m, p):
    """THE STORM SENTINEL - the statue of a horse-lord the riders raised on the high plain; the lightning found it.
    Reference: a centaur, carved in grey stone and dressed in bronze. The HORSE: a deep barrel, four straight legs with
    knees and hocks and big stone hooves, a blue saddle-cloth with a bronze border over its back, and where a tail
    would be, a rolling STORM CLOUD, dark underneath and pale on top. Where the horse's neck would rise, a man's body
    rises instead: a thick waist, a broad chest under a bronze BREASTPLATE with a bright disc at its centre, bronze
    shoulder plates. The far arm carries a round bronze SHIELD with a bright boss. The near arm holds a LANCE far longer
    than the Sentinel is tall: a dark wooden shaft, a long bronze head with lightning forking off its point, and a
    black horsehair tuft tied below the head. It carries the lance slanted up and forward, and levels it to strike.
    The head wears a bronze HELM with cheek plates; no face shows, only one bright slit; and from the helm two long
    ridged HORNS like an ibex's sweep up and back in a curve. A crest of storm cloud runs from the helm down the back.
    A crack shaped like a lightning bolt glows along each flank. Four legs, two arms, two horns."""
    b = p.bob * .6; sw = _sw(p); hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); lp = max(0.0, p.lunge); wind = max(0.0, -p.lunge); glow = m.pal['belly']; bronze = m.pal['acc']; cloud = m.pal['feat']; wood = '#4a3a30'; m.floor = 0.0
    tri = lambda t: np.abs(np.mod(t, 2.0) - 1.0)
    bolt = where(lambda Q, N: (np.abs(Q[:, 1] - 12.0 - b - 4.0 * tri(Q[:, 0] * .4 + .4)) < .45) & (np.abs(N[:, 2]) > .3) & (Q[:, 0] < 6.0), glow)
    weather = spots('pat', every=4.2, size=.3, top=-1.0, seed=4)
    B = V(-9.0, 15.6 + b, 0); BR = (11.4, 6.2, 6.2)                                  # set back of the middle, so the levelled lance has room in front
    cloth = where(lambda Q, N: (np.abs(Q[:, 0] - B[0] + .6) < 4.8) & (Q[:, 1] > B[1] - 3.4), '#3a5a8a')
    trim = where(lambda Q, N: (np.abs(Q[:, 0] - B[0] + .6) < 4.8) & (Q[:, 1] > B[1] - 3.4) & ((np.abs(np.abs(Q[:, 0] - B[0] + .6) - 4.3) < .5) | (Q[:, 1] < B[1] - 2.5)), bronze)
    body = m.ell(B, BR, 'body', paint=[weather, cloth, trim, bolt] + marks(p, every=5.0))
    for z in (-1, 1):
        foreleg(m, p, B + V(8.0, -2.4, z * 4.0), (.8, 0, z * 4.4), 2.2, 'body', 0 if z > 0 else .5, 2.6, 2.2, foot_mat='pat', foot_r=2.6, part=body, paint=[weather])
        hindleg(m, p, B + V(-8.0, -1.4, z * 4.2), (-15.0, 0, z * 4.6), 2.2, 'body', .5 if z > 0 else 0, 2.6, 2.2, foot_mat='pat', foot_r=2.6, part=body, paint=[weather], thigh=1.7)
    tq = [B + V(-11.0, 2.0, 0), B + V(-14.4, 1.0, sw * 1.2), B + V(-16.6, -2.2, sw * 2.0), B + V(-17.0, -5.6, sw * 2.4), B + V(-15.8, -8.4, sw * 2.2)]
    for i, q in enumerate(tq):                                                                                           # the storm for a tail: a rolling mass of cloud
        for j_, (ox, oy, oz, r_) in enumerate(((0, 0, 0, 3.6), (-1.6, 1.4, 1.8, 2.6), (-1.2, -.6, -2.0, 2.7))): m.ball(q + V(ox, oy, oz) * (1.0 - i * .1), r_ - i * .3, cloud, part=body, paint=[where(lambda Q, N: N[:, 1] > .62, '#93a2bd')])
    m.limb(tq[2] + V(-1.0, -1.0, 0), tq[2] + V(-4.4, -4.4, 1.0), .5, .08, glow, body); m.limb(tq[3] + V(0, -2.0, 0), tq[3] + V(1.6, -5.0, -1.0), .5, .08, glow, body)      # and two threads of lightning out of it
    W = B + V(9.6, 2.6, 0); T = W + V(1.4 + hx * .7, 10.6, 0); TR = (4.6, 5.2, 6.4)
    waist = m.limb(W + V(-1.6, -2.0, 0), T + V(-.4, -3.0, 0), 5.4, 4.3, 'body', body, paint=[weather])
    plate = where(lambda Q, N: (N[:, 0] > .05) & (Q[:, 1] > T[1] - 3.6), bronze)
    disc = where(lambda Q, N: (N[:, 0] > .5) & (np.hypot(Q[:, 1] - T[1] - .4, Q[:, 2]) < 1.9), glow)
    chest = m.ell(T, TR, 'body', part=waist, paint=[weather, plate, where(lambda Q, N: (N[:, 0] > .05) & (np.abs(Q[:, 1] - T[1] + 3.2) < .45), 'pat'), disc])
    NK = T + V(0, 4.6, 0); H = NK + V(.8 + hx * .2, 4.4, 0); HR = (3.2, 3.6, 3.0)
    m.limb(NK + V(0, -.6, 0), H + V(-.2, -2.4, 0), 2.2, 1.9, 'body', chest)
    helm = m.ell(H, HR, bronze, part=chest, paint=[where(lambda Q, N: (N[:, 0] > .2) & (np.abs(Q[:, 1] - H[1] - .3) < .5) & (np.abs(Q[:, 2]) < 2.6), glow), where(lambda Q, N: (N[:, 0] > .55) & (np.abs(Q[:, 2]) < .4) & (Q[:, 1] < H[1] + 2.4), 'pat')])
    m.ell(H + V(.4, -2.6, 0), (2.6, 1.6, 2.5), 'pat', part=helm)                                                             # the shadow under the helm
    for z in (-1, 1):
        m.box(H + V(1.2, -2.2, z * 2.6), (1.5, 1.7, .5), bronze, part=helm)                                                  # cheek plate
        hp = [H + V(.6, 2.8, z * 1.6), H + V(-1.6, 7.4, z * 2.7), H + V(-6.0, 9.0, z * 3.4), H + V(-9.4, 6.4, z * 3.7)]
        m.chain(hp, [1.35, 1.15, .85, .22], '#d8cfa8', part=helm, paint=[where(lambda Q, N: np.mod(np.hypot(Q[:, 0] - H[0], Q[:, 1] - H[1]) * 1.0 + np.arctan2(Q[:, 1] - H[1], Q[:, 0] - H[0]) * 4.0, 1.5) < .42, '#a89a70')])
        S = T + V(0, 2.4, z * 6.9); m.ell(S + V(0, .8, 0), (3.3, 2.5, 3.1), bronze, part=chest)
        if z > 0:
            ang = math.radians(28 + lp * 52 - wind * 30); d_ = V(math.sin(ang), math.cos(ang), 0); hand = S + V(4.6 + lp * 1.6 - wind * 2.4, -5.4 + lp * 2.6, 1.6)
            arm = m.chain([S, S + V(1.0 - wind * 1.4, -4.8, 1.8), hand], [1.9, 1.6, 1.4], 'body', part=chest, paint=[weather])
            butt = hand - d_ * 13.0; butt = V(butt[0], max(1.0, butt[1]), butt[2]); top = hand + d_ * 15.0
            sh = m.limb(butt, top, .7, .65, wood, arm); m.ball(hand, 1.7, 'body', part=arm)
            m.limb(top - d_ * .4, top + d_ * 6.4, 1.7, .12, bronze, sh)                                                         # the lance head
            m.limb(top + d_ * 5.0, top + d_ * 8.2 + V(d_[1], -d_[0], 0) * 1.8, .5, .08, glow, sh); m.limb(top + d_ * 5.0, top + d_ * 7.6 - V(d_[1], -d_[0], 0) * 1.9, .5, .08, glow, sh)      # lightning off the point
            tf = top - d_ * 1.6; m.ball(tf, 1.35, '#1c1a24', part=sh)
            for k in (-1, 0, 1): m.limb(tf, tf + V(-.8 + k * .9, -4.4, k * .7), .6, .12, '#1c1a24', sh)                       # the horsehair
        else:
            hand = S + V(3.4, -4.6, -2.0); arm = m.chain([S, S + V(.6, -4.6, -1.4), hand], [1.9, 1.6, 1.4], 'body', part=chest, paint=[weather])
            m.ell(hand + V(.6, .4, -1.4), (5.0, 5.0, .9), bronze, part=arm, paint=[where(lambda Q, N: np.abs(np.hypot(Q[:, 0] - hand[0] - .6, Q[:, 1] - hand[1] - .4) - 4.2) < .5, 'pat')]); m.dot(hand + V(.6, .4, -2.32), (0, 0, -1), glow, 1.5)
    for i in range(5): q = lerp(H + V(-3.4, 2.2, 0), T + V(-5.0, -2.6, 0), i / 4.0); m.ball(q + V(0, 0, (i % 2 - .5) * 1.6), 2.7 - abs(i - 2) * .2, cloud, part=chest, paint=[where(lambda Q, N: N[:, 1] > .62, '#93a2bd')])      # the storm crest
    crest(m, p, [B + V(-6.0, 5.4, 0), B + V(-2.0, 6.1, 0), B + V(2.0, 6.0, 0)], 1.5)


@creature('boss_barrens')
def boss_barrens(m, p):
    """THE OSSUARY WALKER - a charnel house that got up and walked, carrying its dead with it.
    Reference: a walking frame of giant bones, like a long-legged spider with four legs. The BODY is a ribcage as long
    as a boat, slung between the legs: a knobbed spine along the top and seven pairs of RIBS curving down from it,
    with dark between the ribs, and in the dark a heap of small skulls and a violet glow. FOUR stilt LEGS, each two
    long bones with knuckle ends: the upper bone climbs steeply from the body to a knee high above the spine, the
    lower drops straight to a foot of three splayed finger-bones. At the front, on a short neck of vertebrae, the SKULL
    of a great horned beast: long muzzle, a row of teeth, a jaw that drops open, deep sockets with a violet light in
    each, and two heavy HORNS that curl out, back and round. On the middle of its back it carries a small steep-roofed
    SHRINE of dark wood with a lit window. An iron lantern swings on a chain under its breastbone. The tail is a spine
    that arcs down behind and ends in a knob. Four legs, two horns, seven pairs of ribs."""
    b = p.bob * .7; sw = _sw(p); hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); lp = max(0.0, p.lunge); gape = .25 + lp * 1.0 - min(0.0, p.lunge) * .3; glow = m.pal['belly']; eye = m.pal.get('eye') or '#d8a8ff'; dark = '#241a30'; m.floor = 0.0
    B = V(-2.0, 21.0 + b, 0)
    hold = m.ell(B + V(0, -.4, 0), (10.0, 5.2, 5.4), dark, paint=[spots('acc', every=2.9, size=.44, top=-1.0, seed=3), spots(glow, every=2.9, size=.16, top=-1.0, seed=3), where(lambda Q, N: (N[:, 1] < -.1) & (np.abs(Q[:, 0] - B[0]) < 5.0), glow)] + marks(p, every=5.0))
    sp_ = [B + V(11.0, 4.4, 0), B + V(5.0, 6.0, 0), B + V(-2.0, 6.2, 0), B + V(-8.0, 5.2, 0), B + V(-12.0, 3.4, 0)]; spine = m.chain(sp_, [1.5, 1.6, 1.6, 1.5, 1.3], 'body', part=hold)
    for i in range(7):
        x = 8.6 - i * 3.2; top = B + V(x, 5.6 - abs(i - 3) * .25, 0); m.ball(top + V(0, .6, 0), 1.75, 'acc', part=spine); m.limb(top + V(0, 1.4, 0), top + V(-.9, 3.6, 0), .8, .25, 'body', spine)
        for z in (-1, 1): m.chain([top, B + V(x, 3.6, z * 5.4), B + V(x + .3, -1.6, z * 6.6), B + V(x + 1.0, -5.6, z * 3.4)], [1.05, .95, .85, .4], 'body', part=spine, paint=[where(lambda Q, N: N[:, 1] < -.3, 'pat')])
    for z in (-1, 1):
        for i, (hx_, fx_) in enumerate(((7.4, 12.0), (-9.0, -13.6))):
            sx, sy = p.step((i * .5) + (0 if z > 0 else .5), 2.6, 2.4); hip = B + V(hx_, 2.4, z * 5.6); f = V(fx_ + sx, sy, z * 13.0); knee = V(lerp(hip, f, .5)[0] + (1.6 if i == 0 else -1.6), 31.0 + b + sy * .6, z * 12.0)
            up = m.limb(hip, knee, 1.45, 1.15, 'body', spine, paint=[where(lambda Q, N: N[:, 1] < -.4, 'pat')]); m.ball(hip, 2.2, 'acc', part=up); m.ball(knee, 2.1, 'acc', part=up)
            m.limb(knee, f + V(0, 1.6, 0), 1.25, .95, 'body', up, paint=[where(lambda Q, N: N[:, 1] < -.4, 'pat')]); m.ball(f + V(0, 1.6, 0), 1.6, 'acc', part=up)
            for k in (-1, 0, 1): m.limb(f + V(0, 1.4, 0), f + V(3.0 - abs(k) * .6, .4, k * 2.4), .75, .25, 'body', up)
    Hd = V(15.6 + hx, 17.0 + b - lp * 2.0, 0); HdR = (4.8, 4.0, 4.3); nk = [B + V(10.6, 3.0, 0), lerp(B + V(10.6, 3.0, 0), Hd, .5) + V(.6, 1.2, 0), Hd + V(-3.4, .8, 0)]
    neck = m.chain(nk, [1.5, 1.4, 1.4], 'body', part=spine)
    for q in nk[:2]: m.ball(q + V(0, .5, 0), 1.9, 'acc', part=neck)
    skull = m.ell(Hd, HdR, 'acc', euler(0, -10, 0), part=neck); muz = m.ell(Hd + V(4.6, -2.0, 0), (4.4, 2.4, 2.9), 'acc', euler(0, -22, 0), part=skull)
    jw = Hd + V(3.6, -4.6 - gape * 1.8, 0); jaw = m.ell(jw, (4.6, 1.0, 2.5), 'body', euler(0, -22 - gape * 20, 0), part=neck)
    for z in (-1, 1):
        q, n = m.on(Hd, HdR, unit(V(.5, .15, z * .85)), euler(0, -10, 0)); m.dot(q, n, dark, 1.6); m.dot(q, n, eye, .8)
        m.dot(Hd + V(8.2, -3.0, z * 1.0), unit(V(.8, .2, z * .6)), dark, .6)
        for k in range(4): m.line(Hd + V(3.4 + k * 1.3, -3.6 - k * .5, z * 2.6), Hd + V(3.4 + k * 1.3, -4.6 - k * .5, z * 2.6), (0, 0, z), dark, w=1)
        hn = [Hd + V(-1.0, 2.8, z * 2.6), Hd + V(-3.6, 5.6, z * 6.4), Hd + V(-7.4, 3.6, z * 8.6), Hd + V(-7.0, -.6, z * 8.0), Hd + V(-4.0, -1.8, z * 8.6)]
        m.chain(hn, [1.9, 1.7, 1.4, 1.0, .3], 'body', part=skull, paint=[where(lambda Q, N: np.mod(Q[:, 0] * 1.4 + Q[:, 1] * 1.1, 1.7) < .4, 'pat')])
    SH = B + V(-1.0, 8.2, 0)                                                                                              # the shrine on its back
    sb = m.box(SH + V(0, 2.4, 0), (3.6, 2.6, 3.2), '#4a3a48', part=spine, paint=[where(lambda Q, N: (np.abs(N[:, 1]) < .5) & (np.abs(Q[:, 1] - SH[1] - 2.4) < 1.5) & ((np.abs(Q[:, 0] - SH[0]) < 1.2) | (np.abs(Q[:, 2]) < 1.2)), glow)])
    for z in (-1, 1): m.box(SH + V(0, 6.4, z * 1.9), (4.4, .6, 2.9), '#2e2430', euler(0, 0, z * 48), part=sb)
    m.limb(SH + V(0, 7.6, 0), SH + V(0, 10.6, 0), .5, .12, 'acc', sb)
    lq = B + V(6.4, -5.6, 0); ch = m.limb(lq, lq + V(sw * .8, -3.4, 0), .3, .3, '#3a3040', hold); L0 = lq + V(sw * .8, -5.2, 0)
    m.box(L0, (1.4, 1.8, 1.4), '#3a3040', part=ch, paint=[where(lambda Q, N: (np.abs(N[:, 1]) < .7) & (np.abs(Q[:, 1] - L0[1]) < 1.2) & ((np.abs(Q[:, 0] - L0[0]) < .9) | (np.abs(Q[:, 2] - L0[2]) < .9)), glow)])
    tl = [B + V(-12.0, 3.4, 0), B + V(-15.4, 1.0, sw * .8), B + V(-17.0, -3.4, sw * 1.4), B + V(-16.4, -7.6, sw * 1.8)]; tail = m.chain(tl, [1.3, 1.1, .9, .7], 'body', part=spine)
    for q in tl[1:]: m.ball(q, 1.5, 'acc', part=tail)
    m.ball(tl[3] + V(.2, -1.0, 0), 2.2, 'acc', part=tail)
    crest(m, p, [B + V(-7.6, 6.2, 0), B + V(-4.4, 6.8, 0), B + V(2.4, 6.9, 0)], 1.3)
