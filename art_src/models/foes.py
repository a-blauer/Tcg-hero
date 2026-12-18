"""The monsters: the things on each island that hunt the creatures. Dark hides, hot eyes, spikes and teeth."""
import math
from sculpt import *
from . import creature


def _hot(m, c, r, d, size, col, part=None):
    """A hunter's eye: a dark socket with a lit point in it."""
    q, n = m.on(c, r, d); m.dot(q, n, '#16101a', size); m.dot(q + n * .02, n, col, size * .6); return q, n


@creature('foe_mauler')
def foe_mauler(m, p):
    """HEDGE MAULER - a boar gone wrong.
    Reference: a wild boar, swollen and scarred. Enormous shoulders, the highest point of it, and a back that drops away to
    small hindquarters. A huge wedge of a head carried low; a long snout with a flat nose-disc. FOUR tusks: on each side one
    great tusk rising from the lower jaw and curving up and back past the eye, and a shorter one below it jutting forward.
    Small red eyes. Two ragged pointed ears. Along the spine from the head to the rump, a row of long dark red SPINES. Four
    short thick legs, cloven hooves. A whip of a tail with a tuft. Slate-black hide. Four legs, four tusks, two ears."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 3.0 - (1.4 if p.hurt else 0); hy = -ch * 1.4 + (.6 if p.hurt else 0)
    P = [belly(below=-.4)] + marks(p, every=3.4, x0=-4, x1=3)
    body = m.ell((-.6, 10.4 + b, 0), (8.4, 5.4, 5.0), 'body', euler(0, 8, 0), paint=P)
    m.ell((4.4, 12.0 + b, 0), (5.4, 6.8, 5.5), 'body', part=body, paint=P); m.ell((-6.0, 9.4 + b, 0), (4.0, 4.6, 4.3), 'body', part=body, paint=P)
    for i, x in enumerate((8.0, 6.0, 4.0, 2.0, 0, -2.0, -4.0, -6.0)): m.limb((x, 17.6 + b - max(0, i - 1) * .62, 0), (x - 1.6, 21.6 + b - max(0, i - 1) * .95, 0), 1.1, .12, 'feat', body)      # the spines
    tl = m.chain([V(-9.6, 10.6 + b, 0), V(-11.8, 9.4 + b, 0), V(-12.6, 7.0 + b, 0)], [.6, .42, .36], 'body'); m.ball((-12.7, 6.2 + b, 0), .9, 'feat', part=tl)
    for z in (-1, 1):
        hindleg(m, p, (-6.0, 7.6 + b, z * 3.0), (-6.8, 0, z * 3.1), 1.3, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.4, foot_mat='hoof', foot_r=1.15, thigh=2.2, paint=[below_y(1.7, 'hoof')])
        foreleg(m, p, (5.0, 7.4 + b, z * 3.2), (5.4, 0, z * 3.3), 1.45, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.4, foot_mat='hoof', foot_r=1.2, paint=[below_y(1.7, 'hoof')])
    H = V(10.6 + hx, 9.4 + b + hy, 0); HR = (4.2, 3.9, 3.8)
    m.limb((7.0, 11.6 + b, 0), H + V(-1.8, .2, 0), 5.2, 4.2, 'body', part=body)
    head = m.ell(H, HR, 'body', euler(0, -20, 0)); snout = H + V(6.6, -2.8, 0)
    m.limb(H + V(1.8, -1.0, 0), snout, 2.9, 1.8, 'body', part=head); m.ell(snout + V(1.0, 0, 0), (.7, 1.7, 1.8), 'belly', part=head)
    for z in (-1, 1):
        m.dot(snout + V(1.7, .1, z * .6), (1, 0, 0), '#16101a', .26)
        m.chain([H + V(4.2, -3.4, z * 1.8), H + V(5.6, -2.0, z * 3.0), H + V(4.6, .8, z * 3.5), H + V(2.4, 2.0, z * 3.3)], [.85, .7, .5, .12], 'acc', part=head)      # the great tusk: up and back past the eye
        m.limb(H + V(5.2, -3.6, z * 1.4), H + V(7.8, -3.0, z * 2.3), .6, .1, 'acc', head)                             # the short tusk, forward
        m.limb(H + V(-1.6, 2.6, z * 2.6), H + V(-2.6, 5.6, z * 3.8), 1.3, .25, 'body', head)                          # ear
        _hot(m, H, HR, (.62, .34, z * .76), .7, m.pal['feat'])
    crest(m, p, [(-5, 13.6 + b, 0), (-2, 15.0 + b, 0)], 1.0)


@creature('foe_hornet')
def foe_hornet(m, p):
    """BLIGHT HORNET - a hornet as long as a forearm.
    Reference: an insect, on the wing: head, thorax, abdomen, with a wasp's narrow waist between the last two. The abdomen is
    long, pointed and curled DOWN and FORWARD under the body, banded black and yellow, and ends in a long red STING. A broad
    head with two big red eyes that wrap its sides, two elbowed antennae, and a pair of jaws. FOUR narrow wings, all rooted
    on TOP of the thorax: a long forewing each side and a shorter hindwing behind it, swept back and beating. SIX thin legs
    hang under the thorax, trailing. Six legs, four wings, two antennae, one sting."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 9.0 + fl * -.4; hx = p.lunge * 2.0 - (.8 if p.hurt else 0); jab = max(0.0, p.lunge); up = 1.6 + fl * 3.4
    th = m.ell((0, y0, 0), (2.6, 2.3, 2.3), 'body'); C = V(3.0 + hx * .4, y0 + .2, 0); head = m.ell(C, (1.8, 1.9, 2.2), 'body')
    bands = where(lambda Q, N: np.mod(np.hypot(Q[:, 0] + 2.0, Q[:, 1] - y0 + 1.0) * 1.0, 2.0) < .95, 'belly')
    ap = [V(-2.0, y0 - .4, 0), V(-4.6, y0 - 1.2, 0), V(-5.8, y0 - 3.6 - jab * .4, 0), V(-4.4 + jab * 1.4, y0 - 5.8 - jab * .4, 0)]
    ab = m.chain(ap, [1.0, 2.6, 2.4, 1.3], 'body', part=th, paint=[bands] + marks(p, every=2.0)); m.limb(ap[-1], ap[-1] + V(2.4 + jab * 1.6, -1.6, 0), .6, .06, 'feat', ab)      # the abdomen, curled under, and the sting
    for z in (-1, 1):
        q, n = m.on(C, (1.8, 1.9, 2.2), (.35, .25, z)); m.dot(q, n, m.pal['feat'], 1.05); m.dot(q + V(.2, .3, 0), n, '#ffd0c0', .24)
        m.chain([C + V(.9, 1.4, z * .8), C + V(2.2, 2.8, z * 1.5), C + V(3.8, 2.2, z * 1.9)], [.2, .16, .12], 'acc', part=head)      # antenna
        m.limb(C + V(1.4, -1.0, z * .7), C + V(2.5, -1.7, z * .2), .4, .1, 'acc', head)                               # jaw
        for i in range(3): a_ = V(1.2 - i * 1.0, y0 - 1.9, z * 1.2); m.chain([a_, a_ + V(-.4, -1.6, z * 1.2), a_ + V(-1.6 - i * .3, -3.4, z * 1.0)], [.26, .2, .1], 'acc', part=th)
        root = V(.6, y0 + 2.0, z * .9)
        wing(m, root, root + V(-5.6, up + 1.0, z * 7.6), 3.4, 'acc', face=(0, 1, z * -.3), thick=.24, part=th)            # forewing: rooted on the thorax, out and back
        wing(m, root + V(-.9, -.2, 0), root + V(-6.0, up * .6, z * 4.6), 2.6, 'acc', face=(0, 1, z * -.3), thick=.22, part=th)      # hindwing
    crest(m, p, [(-.6, y0 + 2.2, 0)], .6)


@creature('foe_lurker')
def foe_lurker(m, p):
    """WEB LURKER - an ambush spider.
    Reference: a spider: TWO body parts. A broad flat front part that carries the eyes, the fangs and ALL eight legs, and
    behind it a fat pointed abdomen studded with short spikes and marked with red blotches. EIGHT legs, four each side, thick
    and hairy, banded. The two FRONT pairs are much longer than the rest and are held up and forward, spread wide, ready to
    grab: each rises to a knee above the body and reaches forward to a hooked tip in the air. The two hind pairs are short
    and planted on the ground, and carry all the weight. A cluster of red eyes on the front: two big, four small. Two
    curved fangs. Eight legs, two fangs."""
    b = p.bob * .5 + .4; hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); grab = max(0.0, p.lunge); rise = max(0.0, -p.lunge)
    A = V(-5.0, 6.4 + b, 0); AR = (5.6, 4.6, 5.0); ab = m.ell(A, AR, 'body', euler(0, -14, 0), paint=[where(lambda Q, N: N[:, 1] < -.5, 'belly'), spots('pat', every=3.0, size=.6, top=.2, seed=4)] + marks(p, every=2.8))
    for i in range(7): q, n = m.on(A, AR, (math.cos(.9 + i * .34), .8, (i % 3 - 1) * .5), euler(0, -14, 0)); m.limb(q - n * .2, q + n * 1.4, .5, .08, 'feat', ab)      # spikes
    C = V(2.0 + hx, 5.2 + b + rise * 1.0, 0); CR = (3.9, 2.6, 4.0); ct = m.ell(C, CR, 'body', paint=[where(lambda Q, N: N[:, 1] < -.5, 'belly')]); m.limb(A + V(4.4, -1.0, 0), C + V(-2.6, 0, 0), 1.8, 1.7, 'body', ab)
    for z in (-1, 1):
        _hot(m, C, CR, (.94, .34, z * .26), .85, m.pal['acc'])
        for (ey, ez) in ((.56, .5), (.3, .62)): q, n = m.on(C, CR, (.9, ey, z * ez)); m.dot(q, n, m.pal['acc'], .34)
        m.chain([C + V(3.2, -.6, z * 1.1), C + V(4.2, -2.2, z * 1.2), C + V(3.8, -3.8 - grab * .4, z * .5)], [.8, .6, .1], 'belly', part=ct)      # fang
        for i, (ax, kx, ky, tx, ty, tz) in enumerate(((2.6, 6.4, 6.6, 11.6, 3.6, 5.6), (1.4, 4.6, 7.2, 8.6, 1.6, 9.6))):   # the two long front pairs, raised
            a_ = C + V(ax, .2, z * 3.0); k = C + V(kx - grab * 1.0, ky + rise * 2.0 - grab * 1.0, z * (4.6 + i * 2.2)); t_ = C + V(tx + grab * 2.4 - rise * 2.0, ty + rise * 5.0 - grab * 2.6 + (math.sin(p.t * TAU + i) * .6 if p.t is not None else 0), z * (tz - grab * 3.4))
            m.chain([a_, k, lerp(k, t_, .6) + V(.6, .8, 0), t_], [1.0, .85, .6, .14], 'body', paint=[stripes('feat', every=3.0, width=.8, top=-1.0)])
        for i, (ax, dx) in enumerate(((-.2, -1.6), (-1.6, -6.4))):                                                  # the two short hind pairs, planted
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.4, 1.0); a_ = C + V(ax, -.2, z * 3.0); f = V(2.0 + ax + dx + sx - hx * .0, sy, z * (8.6 - i * 1.4)); k = lerp(a_, f, .45) + V(0, 5.0, z * 1.2)
            m.chain([a_, k, f], [1.0, .8, .22], 'body', paint=[stripes('feat', every=3.0, width=.8, top=-1.0)])
    crest(m, p, [A + V(-2.6, 4.2, 0), A + V(.6, 4.6, 0)], .8)


@creature('foe_stump')
def foe_stump(m, p):
    """ROT STUMP - the stump of a felled tree, with something living in the hollow.
    Reference: a short, broad tree stump, wider at the foot, with thick ROOTS that spread from its base: four of them, which
    it walks on. Its top is a flat sawn cut, paler, with rings. The bark is dark and furrowed up and down. In the front of
    the trunk, a ragged dark HOLLOW, a mouth, wide as a doorway and jagged at the edges; and above it two smaller holes, each
    with an orange light in it. TWO arms: a broken branch on each side, each forking into three twig fingers. Green shoots
    with a leaf or two grow from the rim of the cut, and a shelf of fungus from one flank. Two arms, four roots."""
    b = p.bob * .4; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.4 - (.8 if p.hurt else 0); glow = m.pal['feat']
    bark = where(lambda Q, N: (np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx * .4) * 5.0 + np.sin(Q[:, 1] * .7) * .6 + 20, 1.0) < .26) & (np.abs(N[:, 1]) < .7), 'pat')
    mouth = where(lambda Q, N: (N[:, 0] > .3) & (((Q[:, 2]) / (3.6 + np.sin(Q[:, 1] * 3.0) * .5)) ** 2 + ((Q[:, 1] - 7.6 - b) / 2.6) ** 2 < 1.0), '#140e0a')
    m.floor = 0.0
    trunk = m.chain([V(hx * .2, 4.0, 0), V(hx * .4, 9.0 + b, 0), V(hx * .6, 14.6 + b, 0)], [7.4, 6.0, 5.8], 'body', paint=[bark, mouth] + marks(p, every=3.4))
    top = V(hx * .6, 17.4 + b, 0); cut_ = m.ell(top, (5.9, 3.2, 5.9), 'acc' if False else '#b89868', cut=(None, top[1] + .6), part=trunk); m.ell(top + V(0, .5, 0), (5.6, .5, 5.6), '#c8aa78', part=trunk, paint=[where(lambda Q, N: np.mod(np.hypot(Q[:, 0] - top[0], Q[:, 2]) + .2, 1.6) < .34, '#8a6e48')])      # the sawn top, with its rings
    for k in range(4):
        a = k * TAU / 4 + .78; sx, sy = p.step((k % 2) * .5, 1.2, .9); f = V(math.cos(a) * 9.4 + sx, sy, math.sin(a) * 8.4)
        m.chain([V(math.cos(a) * 4.0, 4.0, math.sin(a) * 3.6), f + V(-math.cos(a) * 2.6, 1.8, -math.sin(a) * 2.4), f + V(0, .5, 0)], [3.0, 2.0, .6], 'body', part=trunk, paint=[bark])      # a root
    for z in (-1, 1):
        q, n = m.on(V(hx * .5, 12.6 + b, 0), 5.95, (.84, .1, z * .44)); m.dot(q, n, '#140e0a', 1.4); m.dot(q + n * .02, n, glow, .8)      # an eye-hole, lit
        ang = math.radians((sw * 14 * z) + (z > 0) * (slam * 100 if slam > 0 else slam * 140) + (z < 0) * (-slam * 20) + 24); S = V(hx * .5, 12.6 + b, z * 5.4)
        d = lambda q_: S + V(math.sin(ang) * q_, -math.cos(ang) * q_ * .6 + q_ * .1, z * q_ * .62)
        arm = m.chain([S, d(4.0), d(8.0)], [1.7, 1.3, 1.0], 'body', part=trunk)
        for k in (-1, 0, 1): m.limb(d(8.0), d(11.4) + V(k * 1.2 * math.cos(ang), k * 1.2 * math.sin(ang) + k * .6, z * .8), .6, .1, 'body', arm)      # twig fingers
    for (a, h) in ((.6, 3.4), (2.6, 2.6), (4.4, 3.8)):
        q = top + V(math.cos(a) * 5.0, .4, math.sin(a) * 5.0); sh = m.limb(q, q + V(math.cos(a) * .6, h, math.sin(a) * .6), .4, .22, 'acc', trunk); wing(m, q + V(math.cos(a) * .5, h * .8, math.sin(a) * .5), q + V(math.cos(a) * 2.6, h + .8, math.sin(a) * 2.6), 1.7, 'acc', face=(0, 1, 0), thick=.24, part=sh)      # a green shoot and its leaf
    fz = m.ell(V(hx * .4 - 1.0, 10.6 + b, 6.6), (3.0, .7, 2.4), 'feat', part=trunk); m.ell(V(hx * .4 - 1.0, 10.2 + b, 6.8), (3.1, .45, 2.4), '#e8d8b0', part=fz)      # the shelf of fungus
    crest(m, p, [top + V(-3.0, .8, 0), top + V(1.0, .8, 0)], 1.0)


@creature('foe_dunestalker')
def foe_dunestalker(m, p):
    """DUNE STALKER - a horned cobra of the deep desert.
    Reference: no limbs. A heavy body lying in a coil on the sand; the front third stands up out of the coil and spreads
    below the head into a broad flat HOOD, red on its inner face, with dark bars. The head is flat and wide with a blunt
    snout; above each eye stands a single pointed HORN of scale. The mouth gapes: two long white fangs from the upper jaw,
    a dark throat, a forked tongue. A row of short spines down the back of the raised neck. Dark bands round the body.
    Sand-brown above, pale beneath. Two horns, two fangs, no legs."""
    sway = math.sin(p.t * TAU) * 1.0 if p.t is not None else 0.0; b = p.bob * .5; st = p.lunge; so = max(0.0, st)
    P = [belly(below=-.35), stripes('pat', every=3.0, width=.9, top=.1)] + marks(p, every=2.6)
    pts = []; rr = []
    for i in range(22):
        u = i / 21.0; a = math.radians(210 + u * 560); R = 8.0 - u * 4.0; pts.append(V(-2.4 + math.cos(a) * R, 2.0 + u * 1.6, math.sin(a) * R * .8)); rr.append(.4 + min(1.0, u * 3.2) * 1.7)
    body = m.chain(pts, rr, 'body', paint=P)
    top = V(2.6 + so * 5.0 + sway * .3, 16.6 + b - so * 3.6, sway); neck = [pts[-1], V(-1.6, 6.8, sway * .2), V(-.6 + so * 1.4, 11.4 + b, sway * .6), top]
    front = where(lambda Q, N: N[:, 0] > .35, 'belly'); m.chain(neck, [2.1, 2.0, 1.9, 1.7], 'body', part=body, paint=[front] + P[1:])
    Hd = lerp(neck[2], top, .5)
    m.ell(Hd, (1.0, 4.2, 5.0 + so * .8), 'body', euler(0, -10 - so * 18, 0), part=body, paint=[where(lambda Q, N: N[:, 0] > .3, 'feat'), where(lambda Q, N: (N[:, 0] > .3) & (np.mod(Q[:, 1] + 20, 2.0) < .5), 'pat'), where(lambda Q, N: (N[:, 0] > .3) & (np.abs(Q[:, 2] - Hd[2]) < 1.5), 'belly')])      # the hood
    for t in (.2, .5, .8): q = lerp(neck[1], neck[2], t); m.limb(q + V(-1.6, 0, 0), q + V(-3.2, .9, 0), .6, .08, 'pat', body)      # spines down the back of the neck
    H = top + V(1.8, .6, 0); HR = (2.8, 1.6, 2.4); head = m.ell(H, HR, 'body'); op = euler(0, -(10 + so * 26), 0)
    jaw = m.limb(H + V(.4, -1.3, 0), H + op @ V(3.4, -1.7, 0), 1.3, .8, 'belly', head); m.limb(H + V(1.0, -.9, 0), H + op @ V(2.6, -1.2, 0) + V(0, .3, 0), .8, .6, '#3a1418', jaw)      # the gape
    for z in (-1, 1):
        _hot(m, H, HR, (.5, .4, z * .9), .62, '#ffb040'); m.limb(H + V(.9, 1.2, z * 1.5), H + V(.3, 3.2 * p.horn, z * 2.1), .5, .08, 'pat', head)      # eye, and the horn above it
        m.limb(H + V(2.3, -.7, z * .8), H + V(2.5, -2.3, z * .8), .3, .05, 'acc', head)                                # fang
    if p.lod or st > .3:
        tg = m.limb(H + op @ V(3.2, -1.5, 0), H + op @ V(4.8, -1.8, 0), .16, .12, '#e05070', jaw); m.limb(H + op @ V(4.8, -1.8, 0), H + op @ V(5.5, -1.6, .4), .12, .05, '#e05070', tg); m.limb(H + op @ V(4.8, -1.8, 0), H + op @ V(5.5, -2.0, -.4), .12, .05, '#e05070', tg)
    crest(m, p, [pts[17] + V(0, 2.0, 0), pts[20] + V(0, 2.0, 0)], .6)


@creature('foe_scarab')
def foe_scarab(m, p):
    """CARRION SCARAB - a dung beetle with its ball.
    Reference: an insect: head, thorax, abdomen. A stout, domed beetle, blue-black with a metal sheen, wing-cases meeting in
    a seam down the back. A broad thorax. A flat head with ONE short curved horn rising from it. SIX legs, all from the
    thorax. In front of it, a dark BALL nearly as tall as the beetle, which it rolls ahead of itself: its two front legs are
    braced against the ball, and its horn rests against it. Gold glints at the joints of its legs. Six legs, one horn,
    one ball."""
    b = p.bob * .4 + .4; hx = p.lunge * 1.4; roll = (p.t or 0.0) * TAU
    ab = m.ell((-4.4, 4.4 + b, 0), (4.8, 3.9, 4.4), 'body', paint=[where(lambda Q, N: (np.abs(Q[:, 2]) < .3) & (N[:, 1] > .1), 'pat'), where(lambda Q, N: (N[:, 1] > .84) & (N[:, 0] > .1), 'feat')] + marks(p, every=2.6))
    th = m.ell((.4 + hx * .3, 4.2 + b, 0), (2.8, 3.2, 4.0), 'body', paint=[where(lambda Q, N: (N[:, 1] > .9), 'feat')])
    C = V(2.9 + hx * .6, 3.2 + b, 0); head = m.ell(C, (1.7, 1.3, 2.2), 'body'); hn = m.chain([C + V(.6, .9, 0), C + V(1.4, 2.6 * p.horn, 0), C + V(2.6, 3.4 * p.horn, 0)], [.6, .46, .16], 'pat', part=head)      # the horn
    Bc = V(7.4 + hx, 3.5, 0); ball = m.ball(Bc, 3.5, '#3a2a22', paint=[where(lambda Q, N: np.mod((N[:, 0] * math.cos(roll) + N[:, 1] * math.sin(roll)) * 3.0 + N[:, 2] * 2.0 + 9, 1.7) < .3, '#22160f')])      # the ball
    m.limb(C + V(1.2, .2, 0), Bc + V(-3.2, .2, 0), .8, .8, 'body', head)                                           # its face pressed to the ball
    for z in (-1, 1):
        m.eye(*m.on(C, (1.7, 1.3, 2.2), (.2, .6, z * .8)), .42, 'dot')
        fr = m.chain([V(1.6 + hx * .3, 3.0 + b, z * 2.8), V(3.6 + hx * .6, 5.4 + b, z * 3.6), Bc + V(-2.2, 1.6, z * 2.4)], [.6, .5, .3], 'body'); m.ball(V(3.6 + hx * .6, 5.4 + b, z * 3.6), .6, 'pat', part=fr)      # front leg, braced on the ball
        for i, (ax, dx) in enumerate(((.2, -.4), (-1.0, -4.6))):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.0, .8); a_ = V(ax + hx * .3, 2.6 + b, z * 3.0); f = V(ax + dx + sx, sy, z * (5.8 + (i == 0) * .8)); k = lerp(a_, f, .5) + V(0, 2.2, z * .9)
            lg = m.chain([a_, k, f], [.6, .46, .26], 'body'); m.ball(k, .55, 'pat', part=lg)
    crest(m, p, [(-6.0, 7.8 + b, 0), (-3.2, 8.2 + b, 0)], .7)


@creature('foe_yeti')
def foe_yeti(m, p):
    """SNOW YETI - the great white ape of the high snow.
    Reference: a huge shaggy man-ape, stooped. TWO short bowed legs with broad flat feet, clawed. A barrel body under long
    hanging white fur, widest at the shoulders, with a bare blue-grey chest. TWO arms so long the knuckles nearly reach the
    ground: massive shoulders, forearms thick with fur, and big bare blue-grey hands with four dark claws. A small head set
    low between the shoulders with no neck: a bare blue-grey face, a heavy brow, small lit eyes, a wide mouth with two
    fangs pointing UP from the lower jaw, and two short ice-blue horns. Icicles hang in the fur of its arms and shoulders.
    Two arms, two legs, two horns."""
    b = p.bob * .6; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.8 - (1.0 if p.hurt else 0)
    fur = where(lambda Q, N: (np.mod(Q[:, 0] * 1.5 + Q[:, 2] * 1.1 + np.sin(Q[:, 1] * .8) * .8 + 40, 2.4) < .4) & (N[:, 1] < .5), 'pat')
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 2.0, 1.4); f = V(.6 + sx, sy, z * 4.6); hip = V(-.4, 11.0 + b, z * 3.8)
        leg = m.chain([hip, lerp(hip, f, .5) + V(1.4, .6 + sy * .3, z * .8), f + V(-.4, 1.8, 0)], [3.6, 2.9, 2.4], 'body', paint=[fur]); ft = m.ell(f + V(1.4, 1.1, 0), (3.6, 1.2, 2.6), 'belly', part=leg)
        for k in (-1, 0, 1): m.limb(f + V(4.2, .9, k * 1.2), f + V(5.8, .3, k * 1.5), .6, .1, 'acc' if False else '#3a4658', ft)
    T = V(.8 + hx * .5, 21.0 + b, 0); TR = (8.0, 10.0, 9.4)
    body = m.ell(T, TR, 'body', euler(0, -12, 0), paint=[where(lambda Q, N: (N[:, 0] > .55) & (np.abs(Q[:, 2]) < 4.6) & (Q[:, 1] > T[1] - 2.0), 'belly'), fur] + marks(p, every=4.4))
    for k in range(9): a = k * TAU / 9; m.limb(T + V(math.cos(a) * 6.0, -7.0, math.sin(a) * 7.4), T + V(math.cos(a) * 6.6, -11.6 - (k % 2) * 1.2, math.sin(a) * 8.0), 2.4, .3, 'body', body)      # the hanging fur of the body
    for z in (-1, 1):
        S = T + V(1.0, 5.6, z * 9.6); sh = m.ell(S, (4.6, 4.4, 4.2), 'body', part=body, paint=[fur])
        ang = math.radians((sw * 14 * z) + (z > 0) * (slam * 105 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20) + 8); d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * (1.0 + q * .08))
        arm = m.limb(d(2.0), d(9.0), 3.2, 2.9, 'body', sh, paint=[fur]); m.limb(d(9.0), d(17.0), 3.0, 3.6, 'body', arm, paint=[fur]); hand = m.ell(d(19.4), (2.9, 2.6, 3.0), 'belly', part=arm)
        for k in range(4): m.limb(d(20.6) + V(0, 0, (k - 1.5) * 1.1), d(23.6) + V(.8 * math.cos(ang), .8 * math.sin(ang), (k - 1.5) * 1.3), .7, .12, '#3a4658', hand)      # claws
        for (q_, L) in ((4.0, 2.6), (7.0, 3.4), (12.0, 3.0), (15.0, 2.4)): m.limb(d(q_) + V(-1.2, -2.0, z * 1.6), d(q_) + V(-1.2, -2.0 - L, z * 1.7), .6, .06, 'feat', arm)      # icicles in the fur
    H = T + V(4.2 + hx * .4, 8.4, 0); HR = (4.4, 4.2, 4.2); head = m.ell(H, HR, 'body', part=body); F = H + V(1.8, -.6, 0); FR = (3.3, 3.3, 3.2); face = m.ell(F, FR, 'belly', part=head)
    m.ell(F + V(1.6, 1.5, 0), (2.0, .9, 3.0), 'body', part=face)                                                   # the brow
    jaw = m.ell(F + V(1.4, -2.2 - max(0.0, slam) * .6, 0), (2.4, 1.2, 2.5), 'belly', part=face); m.line(F + V(3.5, -1.5, -1.8), F + V(3.5, -1.5, 1.8), (1, 0, 0), '#2a3446', 2)
    for z in (-1, 1):
        _hot(m, F, FR, (.86, .2, z * .42), .7, m.pal['feat']); m.limb(F + V(2.9, -2.0 - max(0.0, slam) * .6, z * 1.3), F + V(3.2, -.2, z * 1.4), .5, .08, 'acc', jaw)      # eye, and a fang up from the lower jaw
        m.chain([H + V(.6, 3.4, z * 2.4), H + V(.2, 5.6 * p.horn + .6, z * 3.6), H + V(1.2, 7.4 * p.horn + .6, z * 4.0)], [1.0, .75, .14], 'feat', part=head)      # horn
    crest(m, p, [T + V(-6.6, 6.0, 0), T + V(-7.4, 1.0, 0), T + V(-6.6, -4.0, 0)], 1.4)


@creature('foe_chillwraith')
def foe_chillwraith(m, p):
    """CHILL WRAITH - the last breath of something that froze.
    Reference: a ghost of frost, hanging in the air. A hooded shape like a shroud thrown over a head and shoulders: a
    rounded hood, narrow shoulders, and below them the cloth simply trails away into a long ragged tail that curls to a
    point under it. Inside the hood there is no face: only dark, and two pale lights. TWO thin arms reach forward out of
    the shroud, each ending in three long icicle fingers. Icicles hang in a row from the hem of the hood and from the arms.
    Pale ice-blue, darker in the folds. Two arms, no legs."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 9.6 + fl * .6; hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); so = max(0.0, p.lunge)
    folds = where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx) * 3.0 + Q[:, 1] * .3 + 20, 1.5) < .4, 'pat')
    C = V(hx, y0 + 4.0, 0); HR = (3.8, 4.0, 3.8)
    hood = m.ell(C, HR, 'body', paint=[where(lambda Q, N: (N[:, 0] > .4) & (((Q[:, 2]) / 2.5) ** 2 + ((Q[:, 1] - C[1] + .4) / 2.8) ** 2 < 1.0), m.pal['acc']), folds] + marks(p, every=2.4))
    body = m.chain([C + V(-.4, -2.6, 0), V(hx * .7 - 1.0, y0 - 2.0, 0), V(hx * .4 - 2.6, y0 - 6.0, fl * .6), V(hx * .2 - 2.0, y0 - 8.6, fl * 1.0), V(hx * .2 + .4, y0 - 9.2, fl * 1.2)], [3.4, 3.6, 2.4, 1.2, .2], 'body', part=hood, paint=[folds])      # shoulders, and the tail it trails away into
    for z in (-1, 1):
        q, n = m.on(C, HR, (.9, .0, z * .3)); m.dot(q, n, '#e8f8ff', .6)                                             # a light in the dark of the hood
        S = V(hx * .8 + .6, y0 + .2, z * 2.9); hand = S + V(4.6 + so * 3.0, -.6 + fl * z * .5 + so * 1.4, z * .6); arm = m.chain([S, lerp(S, hand, .5) + V(0, -1.2, z * .6), hand], [1.2, .8, .6], 'body', part=body)
        for k in (-1, 0, 1): m.limb(hand, hand + V(2.2, -.5 + k * .7, k * .5), .4, .05, 'belly', arm)                  # icicle fingers
        m.limb(lerp(S, hand, .5) + V(0, -1.6, z * .6), lerp(S, hand, .5) + V(0, -3.4, z * .6), .4, .05, 'belly', arm)
    for k in range(5): a = -1.1 + k * .55; q = C + V(math.cos(a) * 3.3, -2.6, math.sin(a) * 3.3); m.limb(q, q + V(0, -1.6 - (k % 2) * .8, 0), .44, .05, 'belly', hood)      # icicles along the hem of the hood
    crest(m, p, [C + V(-2.0, 3.2, 0)], .7)


@creature('foe_gulper')
def foe_gulper(m, p):
    """BOG GULPER - a toad that is all mouth.
    Reference: a toad's body, squat and warty, but the head is most of it: the mouth splits the whole front of the animal
    from side to side, and it holds it OPEN. The upper jaw is a wide flat lid with two small eyes bulging on top of it, far
    apart. The lower jaw is a deep sack, like a pelican's. Inside, the mouth is dark red; a thick tongue lies in it. A row
    of small blunt teeth along both rims. Short fore legs braced under the jaw, elbows out, with spread toes; big hind legs
    folded beside the body, long feet forward. No neck, no tail. Dark slate skin with red warts. Four legs, two eyes."""
    b = p.bob * .4; lp = max(0.0, p.lunge); hx = p.lunge * 2.6 - (1.0 if p.hurt else 0); up = lp * 3.0; gape = 26 + lp * 26 + max(0.0, -p.lunge) * -18 + (p.breath * 3 if p.breath else 0)
    P = [belly(below=-.3), spots('pat', every=2.6, size=.42, top=.1, seed=5)] + marks(p, every=2.8)
    body = m.ell((-2.4 + hx * .4, 6.0 + b + up, 0), (6.4, 5.4, 6.6), 'body', euler(0, 14, 0), paint=P)
    for z in (-1, 1):
        hip = V(-4.6 + hx * .3, 4.6 + b + up * .6, z * 5.4); knee = hip + V(3.4, 3.0 - lp * 1.0, z * 2.6); sx, sy = p.step(.5 if z > 0 else 0, 1.2, 1.0); f = V(-.6 + sx + hx * .2, sy, z * 8.4)
        hl = m.chain([hip, knee, f + V(-2.8, 1.2, 0)], [2.7, 2.2, 1.5], 'body', paint=P); m.ell(f + V(-.2, .7, 0), (3.4, .8, 1.6), 'body', part=hl)      # hind leg, folded; long foot forward
        sx, sy = p.step(0 if z > 0 else .5, 1.0, .8); ff = V(4.6 + sx + hx * .6, sy + up * .3, z * 6.0); fl_ = m.chain([V(2.2 + hx * .5, 4.4 + b + up, z * 4.6), V(3.4 + hx * .5, 3.4 + b + up * .6, z * 6.6), ff + V(0, .7, 0)], [1.7, 1.3, 1.0], 'body')
        for k in (-1, 0, 1): m.limb(ff + V(0, .5, 0), ff + V(1.6, .15, k * 1.0), .44, .14, 'body', fl_)
    Hn = V(-1.0 + hx * .6, 7.0 + b + up, 0); R = euler(0, gape * .62, 0); Rl = euler(0, -gape * .38, 0)
    lo = m.ell(Hn + Rl @ V(5.2, -2.2, 0), (6.2, 3.4, 7.0), 'belly', Rl, part=body); m.ell(Hn + Rl @ V(5.4, -.4, 0), (5.6, 1.2, 6.2), 'acc', Rl, part=lo)      # the lower jaw: a deep sack, red inside
    upj = m.ell(Hn + R @ V(5.0, 1.4, 0), (6.4, 2.4, 7.2), 'body', R, part=body, paint=[spots('pat', every=2.6, size=.42, top=.3, seed=9)]); m.ell(Hn + R @ V(5.2, .1, 0), (5.8, 1.0, 6.4), 'acc', R, part=upj)      # the upper jaw: a lid
    m.ell(Hn + V(1.6, -.2, 0), (2.6, 2.0 + gape * .03, 5.4), '#3a1018', part=body)                                 # the back of the throat
    tg = m.chain([Hn + V(2.0, -1.0, 0), Hn + Rl @ V(6.4, .2, 0), Hn + Rl @ V(9.6 + lp * 3.0, .4, 0)], [2.0, 2.0, 1.2], '#e0607a', part=lo)
    for k in range(7):
        zz = (k - 3) * 1.75; e = math.sqrt(max(0.05, 1 - (zz / 6.4) ** 2)); m.limb(Hn + Rl @ V(5.4 + 5.2 * e, -.2, zz), Hn + Rl @ V(5.5 + 5.2 * e, 1.2, zz), .5, .12, '#f0e8d8', lo); m.limb(Hn + R @ V(5.2 + 5.4 * e, -.1, zz), Hn + R @ V(5.3 + 5.4 * e, -1.4, zz), .5, .12, '#f0e8d8', upj)      # teeth on both rims
    for z in (-1, 1): e = Hn + R @ V(3.0, 3.6, z * 4.2); m.ball(e, 1.5, 'body', part=upj); m.eye(*m.on(e, 1.5, (.6, .4, z * .5)), .8, 'slit')
    crest(m, p, [(-5.0 + hx * .4, 11.0 + b + up, 0), (-2.4 + hx * .4, 11.4 + b + up, 0)], .9)


@creature('foe_leech')
def foe_leech(m, p):
    """MIRE LEECH - a leech as thick as an arm.
    Reference: no limbs, no eyes. A fat, soft body in rings, flattened underneath, tapering toward both ends. It moves like
    an inchworm: the hind end is planted on the ground on a round SUCKER, the body arches up in a hump, and the front end
    comes down and reaches forward. The front end is a round, open MOUTH, a second sucker, red inside, ringed with tiny
    white teeth. Dark, nearly black, with a dull red stripe down each side and a paler belly."""
    ph = math.sin(p.t * TAU) if p.t is not None else 0.0; st = p.lunge; so = max(0.0, st); b = p.bob * .4; reach = 1.0 + ph * .16 + so * .34 - max(0.0, -st) * .2
    rings = where(lambda Q, N: np.mod(Q[:, 0] * 1.6 + Q[:, 1] * 1.0 + 40, 1.5) < .28, 'pat')
    side = where(lambda Q, N: (np.abs(N[:, 2]) > .6) & (np.abs(N[:, 1]) < .4), 'feat')
    pts = [V(-6.0, 1.4, 0), V(-4.6, 3.4, 0), V(-2.2 * reach, 6.6 + b - so * 1.6, 0), V(1.6 * reach, 7.4 + b - so * 2.4, 0), V(4.8 * reach, 6.0 + b * .5 - so * 1.6, 0), V(7.0 * reach, 3.8 - so * .2, 0)]
    body = m.chain(pts, [1.6, 2.4, 2.9, 2.8, 2.3, 1.9], 'body', paint=[belly(below=-.45), side, rings] + marks(p, every=2.4))
    m.ell((-6.2, .7, 0), (2.5, .7, 2.5), 'belly', part=body)                                                       # the hind sucker, planted
    d = unit(pts[-1] - pts[-2]); upv = unit(np.cross(np.cross(d, V(0, 1, 0)), d)); sd = V(0, 0, 1); Mo = pts[-1] + d * 1.2
    m.ell(Mo, (.8, 2.2, 2.2), 'belly', np.stack([d, upv, sd], 1), part=body); m.ell(Mo + d * .4, (.6, 1.6, 1.6), 'feat', np.stack([d, upv, sd], 1), part=body)      # the mouth: a sucker, red inside
    for k in range(8): a = k * TAU / 8; e = upv * math.cos(a) + sd * math.sin(a); m.limb(Mo + d * .6 + e * 1.7, Mo + d * 1.5 + e * 1.0, .3, .06, 'acc', body)
    crest(m, p, [pts[2] + V(0, 2.7, 0), pts[3] + V(0, 2.6, 0)], .7)


@creature('foe_magmahound')
def foe_magmahound(m, p):
    """MAGMA HOUND - a hunting dog made of cooling lava.
    Reference: a lean, deep-chested hound, like a greyhound gone feral: a tucked-up belly, long legs, a long neck. The hide
    is black crust, split by glowing orange CRACKS; the belly and the insides of the legs glow. A long narrow head with the
    jaws OPEN: the inside of the mouth is the brightest thing on it, and it has long teeth. Two tall pointed ears, laid
    back. A row of short black spikes along the spine. The tail is not a tail but a long FLAME, rooted at the rump, that
    streams out behind and flickers. Clawed feet. Four legs, two ears, one flame."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 3.0 - (1.2 if p.hurt else 0); hy = -ch * 1.4 + (.6 if p.hurt else 0); fl = math.sin(p.t * TAU) if p.t is not None else 0.0; glow = m.pal.get('glow') or m.pal['belly']
    cracks = where(lambda Q, N: (np.mod(Q[:, 0] * .8 + np.sin(Q[:, 1] * 1.3 + Q[:, 2] * .9) * 1.2 + 40, 3.0) < .32) & (N[:, 1] > -.4), 'feat')
    P = [where(lambda Q, N: N[:, 1] < -.4, 'belly'), cracks] + marks(p, every=3.0)
    body = m.ell((0, 11.6 + b, 0), (7.2, 3.3, 2.9), 'body', paint=P); m.ell((4.4, 11.2 + b, 0), (3.8, 4.4, 3.3), 'body', part=body, paint=P); m.ell((-4.8, 12.0 + b, 0), (3.2, 3.2, 2.8), 'body', part=body, paint=P)
    for i, x in enumerate((5.0, 3.0, 1.0, -1.0, -3.0, -5.0)): m.limb((x, 14.4 + b + (.6 if i == 0 else 0), 0), (x - 1.0, 16.6 + b, 0), .7, .1, 'pat', body)      # spikes
    tp = [V(-7.4, 12.6 + b, 0), V(-11.0, 14.0 + b, fl * .8), V(-14.6, 14.4 + b, -fl * 1.2), V(-17.6, 16.6 + b, fl * 1.6)]
    tail = m.chain(tp, [1.3, 2.3, 1.7, .2], 'feat', part=body); m.chain([tp[0] + V(-1.0, .2, 0), tp[1] + V(-.6, .3, 0), tp[2] + V(.6, .2, 0)], [1.0, 1.5, .5], glow, part=tail)      # the flame of a tail, and its bright heart
    for z in (-1, 1):
        hindleg(m, p, (-5.0, 10.4 + b, z * 2.0), (-5.8, 0, z * 2.1), .9, 'body', .5 if z > 0 else 0, stride=2.8, lift=1.7, foot_r=.9, thigh=2.3, toes=3, paint=[where(lambda Q, N, zz=z: N[:, 2] * zz < -.3, 'belly'), cracks])
        foreleg(m, p, (4.4, 9.0 + b, z * 2.1), (5.0, 0, z * 2.2), .88, 'body', 0 if z > 0 else .5, stride=2.8, lift=1.7, foot_r=.88, toes=3, paint=[where(lambda Q, N, zz=z: N[:, 2] * zz < -.3, 'belly'), cracks])
    H = V(10.0 + hx, 16.6 + b + hy, 0); HR = (2.7, 2.3, 2.3)
    m.limb((6.2, 13.0 + b, 0), H + V(-1.2, -1.0, 0), 2.7, 2.0, 'body', part=body, paint=[cracks])
    head = m.ell(H, HR, 'body'); nose = H + V(5.6, -.9, 0); op = euler(0, -(16 + ch * 22), 0)
    m.limb(H + V(1.2, -.1, 0), nose, 1.7, .9, 'body', part=head); jaw = m.limb(H + V(.8, -1.4, 0), H + op @ V(5.0, -1.6, 0), 1.2, .6, 'body', head)
    m.limb(H + V(1.4, -.9, 0), H + op @ V(4.0, -1.1, 0) + V(0, .5, 0), 1.0, .7, glow, jaw)                             # the bright mouth
    for z in (-1, 1):
        for k in range(3): u = .4 + k * .22; q = lerp(H + V(1.2, -.7, 0), nose + V(0, -.6, 0), u) + V(0, 0, z * (1.0 - u * .5)); m.limb(q, q + V(0, -1.1, 0), .3, .05, 'acc', head)
        m.limb(H + V(-1.0, 1.4, z * 1.5), H + V(-3.6, 4.4, z * 2.2), 1.1, .15, 'body', head)                           # ear, laid back
        _hot(m, H, HR, (.6, .3, z * .8), .6, glow)
    crest(m, p, [(-4, 15.0 + b, 0), (-1, 14.8 + b, 0)], .8)


@creature('foe_slaggolem')
def foe_slaggolem(m, p):
    """SLAG GOLEM - a heap of furnace slag that stands up.
    Reference: a hulking man-shape of black, glassy, broken rock: angular BLOCKS and shards, not rounded boulders, fused
    together with seams of orange glow. TWO short legs, each two blocks. A body of three big blocks: hips, a wider chest,
    and a slab across the shoulders. TWO enormous arms, longer than the legs, each three blocks ending in a fist-block as
    big as its head. A small wedge of a head sunk in the shoulder slab, with two orange eyes. Jagged shards of slag stand
    up along the shoulders and the back like broken glass. Two arms, two legs."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.4 - (.8 if p.hurt else 0); glow = m.pal['acc']
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2)
        m.box((sx * .6, 6.0 + sy * .5, z * 3.9), (2.9, 3.4, 2.8), 'body', euler(z * 6, 4, 0)); m.box((sx * .3, 9.7 + b * .5 + sy * .3, z * 3.8), (2.3, .4, 2.3), glow); m.box((.8 + sx, 1.5 + sy, z * 4.0), (3.9, 1.5, 3.2), 'pat', euler(0, 0, z * -6))      # shin block, seam, foot block
    m.box((hx * .2, 12.4 + b, 0), (4.6, 2.4, 6.6), 'pat', euler(3, 0, 4)); m.box((.2 + hx * .4, 15.1 + b, 0), (3.8, .4, 5.4), glow)
    chest = m.box((.5 + hx * .6, 19.6 + b, 0), (5.4, 4.2, 7.6), 'body', euler(-4, -3, -3), paint=marks(p, every=4.0)); m.box((.7 + hx * .7, 24.0 + b, 0), (4.6, .4, 6.6), glow)
    L = V(.8 + hx * .8, 26.0 + b, 0); slab = m.box(L, (5.0, 1.9, 10.4), 'pat', euler(3, 0, -2))
    for (dx, dz, h, tl) in ((-2.6, 7.6, 5.6, 20), (-3.0, 3.6, 4.2, -12), (-3.4, -1.0, 6.4, 8), (-2.8, -5.4, 4.6, -22), (-2.2, -8.6, 3.6, 16), (.6, 8.4, 3.2, 26)):
        m.limb(L + V(dx, 1.2, dz), L + V(dx - 1.6, 1.2 + h, dz + math.sin(math.radians(tl)) * h * .5), 1.9, .12, 'body', slab)      # a shard of slag
    for z in (-1, 1):
        ang = math.radians((sw * 14 * z) + (z > 0) * (slam * 100 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20) + 6); S = L + V(.4, -1.6, z * 10.6)
        d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * q * .05)
        m.box(d(.4), (2.2, .4, 2.2), glow, euler(0, math.degrees(ang), 0)); m.box(d(4.6), (3.0, 4.0, 3.0), 'body', euler(z * 5, math.degrees(ang), 0)); m.box(d(9.0), (2.2, .4, 2.2), glow, euler(0, math.degrees(ang), 0))
        m.box(d(12.4), (2.8, 3.2, 2.8), 'pat', euler(z * -6, math.degrees(ang) + 5, 0)); m.box(d(16.0), (2.4, .4, 2.4), glow, euler(0, math.degrees(ang), 0)); m.box(d(20.0), (4.0, 3.8, 4.0), 'body', euler(z * 8, math.degrees(ang) - 6, z * 10))      # upper block, fore block, fist block, seams between
    H = L + V(2.2 + hx * .2, 3.2, 0); m.box(L + V(1.8, 1.9, 0), (2.4, .4, 2.6), glow); m.box(H, (3.0, 2.3, 3.0), 'body', euler(0, -8, 0))
    for z in (-1, 1): m.dot(H + V(3.0, .2 - .42, z * 1.3), unit(V(1, -.14, 0)), glow, .72)
    m.line((5.95 + hx * .6, 22.0 + b, -3.0), (5.9 + hx * .6, 19.6 + b, -.6), (1, 0, 0), glow, 2); m.line((5.9 + hx * .6, 19.6 + b, -.6), (5.8 + hx * .6, 17.0 + b, -2.2), (1, 0, 0), glow, 2); m.line((5.9 + hx * .6, 19.6 + b, -.6), (5.9 + hx * .6, 18.6 + b, 2.6), (1, 0, 0), glow, 2)      # glowing cracks across the chest
    crest(m, p, [(-4.9 + hx * .6, 21.6 + b, 0), (-4.9 + hx * .6, 18.6 + b, 3)], 1.2)


@creature('foe_shardstalker')
def foe_shardstalker(m, p):
    """SHARD STALKER - a scorpion armoured in stolen crystal.
    Reference: a scorpion. A flat, long body in plates. EIGHT walking legs, four each side, each up to a knee and down. In
    front, TWO big pincer-arms held out and open, each with a fixed and a moving finger. Behind, the body narrows into a
    TAIL of five bead-like segments that rises and curls up and FORWARD over the back, so that its tip hangs above the head:
    and the tip is a long, clear CRYSTAL sting. Crystals of several sizes stand on its back like a ridge. Small eyes on top
    of the head. Dark violet shell, pale cyan and violet crystal. Eight legs, two pincers, one tail."""
    b = p.bob * .4; st = max(0.0, p.lunge); hx = p.lunge * 1.6 - (.8 if p.hurt else 0); rr_ = (1.0 if p.lunge < 0 else 0); fl = math.sin(p.t * TAU) if p.t is not None else 0.0
    C = V(hx * .4, 3.6 + b, 0); sh = m.ell(C, (6.4, 2.3, 4.6), 'body', paint=[where(lambda Q, N: N[:, 1] < -.2, 'belly'), stripes('pat', every=2.2, width=.4, top=.1)] + marks(p, every=3.0))
    for i, (dx, dz, h, mat) in enumerate(((1.6, 0, 3.6, 'acc'), (-.4, 1.4, 2.6, 'feat'), (-.6, -1.5, 3.0, 'acc'), (-2.6, .4, 2.2, 'feat'), (3.2, -.8, 2.0, 'feat'))):
        m.limb(C + V(dx, 1.4, dz), C + V(dx - .5, 1.4 + h, dz * 1.3), 1.0, .1, mat, sh)                                 # the crystals on its back
    tp = [C + V(-5.6, .6, 0), C + V(-8.4, 2.6, 0), C + V(-9.6, 6.0, 0), C + V(-8.4, 9.4 - st * 1.0, 0), C + V(-5.4 + st * 3.0, 11.0 - st * 2.0 + fl * .3, 0), C + V(-2.6 + st * 5.4, 10.2 - st * 3.4 + fl * .4, 0)]
    prev = sh
    for i in range(len(tp) - 1): prev = m.limb(tp[i], tp[i + 1], 1.7 - i * .14, 1.5 - i * .14, 'body', prev); m.ball(tp[i + 1], 1.5 - i * .12, 'pat', part=prev)      # the tail, bead by bead
    dT = unit(tp[-1] - tp[-2]); m.limb(tp[-1], tp[-1] + dT * 1.4 + V(.8, -3.6, 0), 1.2, .06, 'acc', prev)             # the crystal sting
    for z in (-1, 1):
        m.eye(*m.on(C + V(4.6, .8, 0), (1.6, 1.4, 2.6), (.5, .6, z * .5)), .4, 'dot')
        for i, a in enumerate((60, 84, 106, 130)):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .9, .8); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = C + V(2.6 - i * 1.6, -.6, z * 3.6); f = V(at[0] + ca * 4.4, sy, z * (3.6 + sa * 4.8) + sx * .6); k = V(at[0] + ca * 2.2, 5.0 + b, z * (3.6 + sa * 2.3)); m.chain([at, k, f], [.66, .5, .18], 'body')
        s0 = C + V(5.0, 0, z * 2.6); el = C + V(7.6, 1.2 + rr_, z * 5.0); wr = C + V(10.0 + st * 1.6, 1.0 + rr_, z * 3.4)
        arm = m.chain([s0, el, wr], [.9, .8, .9], 'body'); m.ell(wr + V(1.5, .2, 0), (2.0, 1.4, 1.3), 'body', part=arm)
        m.limb(wr + V(2.6, .8, 0), wr + V(5.0, .5, z * -.4), .62, .12, 'feat', arm); m.limb(wr + V(2.6, -.5, 0), wr + V(4.8, -.3 - (.5 if p.lunge > .3 else 0), z * -.4), .5, .1, 'feat', arm)
    crest(m, p, [C + V(-3.6, 2.0, 0), C + V(4.4, 1.6, 0)], .7)


@creature('foe_prismeye')
def foe_prismeye(m, p):
    """PRISM EYE - an eye in a shell of crystal, adrift.
    Reference: ONE great eyeball, hanging in the air: a white globe with a wide cyan iris and a narrow upright pupil, set
    looking forward. It sits in a socket of dark violet crystal that covers the back half of it like the cup of an acorn.
    From the rim of that cup, SIX long crystal shards grow, raking back and outward like the points of a crown lying on its
    side; each is rooted in the cup. Beneath, the cup draws out into a tail of three smaller crystals, each hanging from
    the last, point down. It has no limbs and no mouth. One eye, six shards."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 11.0 + fl * .7; hx = p.lunge * 2.0 - (1.0 if p.hurt else 0); so = max(0.0, p.lunge)
    C = V(hx, y0, 0); eye = m.ball(C, 4.6, '#f2f0f6')
    q, n = m.on(C, 4.6, (1, .04, 0)); m.dot(q, n, m.pal['acc'], 2.9 + so * .4); m.dot(q + n * .02, n, '#2a8aa8', 2.9 + so * .4 if False else 2.0); m.dot(q + n * .03, n, m.pal['acc'], 1.6); m.line(q + n * .05 + V(0, 1.7, 0), q + n * .05 + V(0, -1.7, 0), n, '#101018', 3); m.dot(q + n * .06 + V(0, 1.1, .9), n, '#ffffff', .4)      # iris, and the upright pupil
    cup = m.ell(C + V(-1.2, 0, 0), (4.6, 5.0, 5.0), 'body', cut=None, part=eye, paint=[where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 1] - y0) * 3.0 + 20, 1.6) < .5, 'belly')] + marks(p, every=3.0))
    for k in range(6):
        a = k * TAU / 6 + .5; out = V(0, math.cos(a), math.sin(a)); base = C + V(-.6, 0, 0) + out * 4.4; m.limb(base, base + V(-4.6 - so * 1.4, 0, 0) + out * (4.6 + (k % 2) * 1.6 + so * 1.4), 1.6, .1, 'acc' if k % 2 else 'feat', cup)      # a shard, raking back and out
    t0 = C + V(-2.6, -4.2, 0); prev = cup
    for i in range(3): t1 = t0 + V(-.9 - fl * .3 * i, -3.2 + i * .5, 0); prev = m.limb(t0, t1, 1.5 - i * .35, .3, 'belly' if i % 2 else 'body', prev); t0 = t1 + V(.1, .5, 0)      # the tail: crystal hanging from crystal
    crest(m, p, [C + V(-3.6, 3.6, 0)], .8)


@creature('foe_snapper')
def foe_snapper(m, p):
    """REEF SNAPPER - a crab with one claw as big as itself.
    Reference: a crab: a wide, low shell with a row of blunt spines along its front edge. EIGHT walking legs, four a side.
    Two eyes on stalks. TWO claws, and they do not match: the right is small and neat, held close; the LEFT is ENORMOUS, as
    long as the whole shell, a great club with a hooked upper finger and a thick lower one, pale at the tips, which it
    carries raised in front of it and brings down like a hammer. Dark red, darker on the legs. Eight legs, two claws."""
    b = p.bob * .4; st = max(0.0, p.lunge); hx = p.lunge * 1.4 - (.8 if p.hurt else 0); rr_ = max(0.0, -p.lunge) * 5.0 - st * 3.0 + 2.6
    C = V(hx * .4, 4.6 + b, 0); sh = m.ell(C, (5.2, 3.0, 7.6), 'body', paint=[where(lambda Q, N: N[:, 1] < -.2, 'belly'), spots('pat', every=2.6, size=.4, top=.3, seed=3)] + marks(p, every=3.0))
    for k in range(7): zz = (k - 3) * 2.0; m.limb(C + V(4.4 - abs(zz) * .2, .8, zz), C + V(6.0 - abs(zz) * .24, 1.4, zz * 1.06), .7, .1, 'feat', sh)      # spines along the front edge
    for z in (-1, 1):
        e = C + V(4.4, 2.4, z * 1.7); m.limb(C + V(3.9, 1.0, z * 1.6), e, .5, .4, 'body', sh); m.ball(e + V(.2, .5, 0), .8, 'acc', part=sh); m.eye(*m.on(e + V(.2, .5, 0), .8, (.8, .1, z * .4)), .5, 'dot')
        for i, a in enumerate((58, 84, 108, 134)):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .9, .8); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = C + V(2.2 - i * 1.3, -1.0, z * 5.4); f = V(at[0] + ca * 4.8, sy, z * (5.4 + sa * 5.2) + sx * .6); k = V(at[0] + ca * 2.3, 5.8 + b, z * (5.4 + sa * 2.5)); m.chain([at, k, f], [.72, .56, .2], 'feat')
    s0 = C + V(3.2, -.3, -4.2); wr = C + V(6.6, .6, -3.4); arm = m.chain([s0, C + V(5.2, 1.0, -5.4), wr], [.8, .7, .8], 'body'); m.ell(wr + V(1.2, .1, 0), (1.6, 1.2, 1.1), 'body', part=arm); m.limb(wr + V(2.2, .6, 0), wr + V(4.0, .4, .3), .5, .1, 'acc', arm); m.limb(wr + V(2.2, -.5, 0), wr + V(3.8, -.3, .3), .4, .1, 'acc', arm)      # the small claw
    s0 = C + V(3.0, .2, 4.4); el = C + V(5.6, 2.4 + rr_ * .5, 6.6); wr = C + V(8.6 + st * 1.6, 3.0 + rr_, 4.6)
    arm = m.chain([s0, el, wr], [1.5, 1.4, 1.7], 'body'); club = m.ell(wr + V(3.6, .4, 0), (5.0, 3.4, 2.9), 'body', part=arm, paint=[spots('pat', every=2.6, size=.4, top=-.2, seed=6)])      # the great claw
    m.chain([wr + V(6.6, 2.0, 0), wr + V(10.4, 2.2, 0), wr + V(12.6, .4, 0)], [1.9, 1.4, .2], 'acc', part=club); m.chain([wr + V(6.4, -1.6, 0), wr + V(9.8, -2.2 - (1.0 if p.lunge < 0 else 0), 0), wr + V(12.0, -1.2, 0)], [1.5, 1.1, .2], 'acc', part=club)      # hooked upper finger, lower finger
    crest(m, p, [C + V(-2.4, 2.6, 2.4), C + V(-2.4, 2.6, -2.4)], .8)


@creature('foe_brineeel')
def foe_brineeel(m, p):
    """BRINE EEL - a moray that comes ashore, with a storm in it.
    Reference: no limbs. A long, thick, slippery body, deeper than it is wide. The hind part lies in a loose coil; the front
    rears up from it and leans forward, mouth open. A continuous FIN runs along the whole of its back like a ribbon, yellow.
    The head is blunt and heavy-jawed, with a small round eye set far forward and a wide gape full of needle teeth, the
    lower jaw jutting. A row of bright yellow spots runs down each side like portholes. Dark sea-blue above, pale beneath.
    One fin, no legs."""
    sway = math.sin(p.t * TAU) * 1.0 if p.t is not None else 0.0; b = p.bob * .5; st = p.lunge; so = max(0.0, st)
    lights = where(lambda Q, N: (np.abs(N[:, 2]) > .55) & (np.abs(N[:, 1]) < .32) & (np.mod(Q[:, 0] * .9 + Q[:, 1] * .9 + 40, 2.6) < .7), 'acc')
    P = [belly(below=-.4), lights] + marks(p, every=2.6)
    pts = []; rr = []
    for i in range(20):
        u = i / 19.0; a = math.radians(200 + u * 470); R = 8.0 - u * 3.4; pts.append(V(-3.0 + math.cos(a) * R, 2.2 + u * 1.4, math.sin(a) * R * .8)); rr.append(.5 + min(1.0, u * 3.0) * 1.8)
    body = m.chain(pts, rr, 'body', paint=P)
    top = V(5.0 + so * 5.6 + sway * .3, 14.0 + b - so * 4.0, sway); neck = [pts[-1], V(-2.4, 6.6, sway * .2), V(-.4 + so * 1.6, 11.0 + b, sway * .6), top]
    m.chain(neck, [2.3, 2.3, 2.2, 2.1], 'body', part=body, paint=[where(lambda Q, N: N[:, 0] > .4, 'belly'), lights])
    for i in range(3):                                                                                           # the fin along the back, in overlapping pieces
        for t in (.0, .34, .67):
            q = lerp(neck[i], neck[i + 1], t); bk = unit(np.cross(V(0, 0, 1), neck[i + 1] - neck[i])); tn = unit(neck[i + 1] - neck[i]); m.ell(q + bk * 2.7, (1.5, 1.6, .2), 'feat', np.stack([bk, tn, V(0, 0, 1)], 1), part=body)
    for i in (6, 9, 12, 15, 18): q = pts[i]; m.ell(q + V(0, rr[i] + .5, 0), (1.4, 1.3, .22), 'feat', euler(0, 0, math.degrees(math.atan2(-(q[2]), q[0] + 3.0)) + 90), part=body)
    H = top + V(2.0, .5, 0); HR = (3.0, 2.2, 2.2); head = m.ell(H, HR, 'body'); op = euler(0, -(14 + so * 24), 0)
    m.limb(H + V(1.4, .1, 0), H + V(4.6, -.3, 0), 2.0, 1.4, 'body', part=head); jaw = m.limb(H + V(.6, -1.6, 0), H + op @ V(5.0, -1.7, 0), 1.5, 1.1, 'belly', head); m.limb(H + V(1.2, -1.0, 0), H + op @ V(3.8, -1.2, 0) + V(0, .5, 0), .9, .7, '#12202a', jaw)
    for z in (-1, 1):
        for k in range(4): u = .3 + k * .2; q = lerp(H + V(1.4, -.8, 0), H + V(4.8, -1.2, 0), u) + V(0, 0, z * (1.3 - u * .5)); m.limb(q, q + V(.1, -1.2, 0), .26, .04, '#f4f0e0', head)
        for k in range(3): u = .5 + k * .2; q = lerp(H + V(.6, -1.0, 0), H + op @ V(5.0, -1.0, 0), u) + V(0, 0, z * (1.0 - u * .3)); m.limb(q, q + V(.1, 1.1, 0), .24, .04, '#f4f0e0', jaw)
        q, n = m.on(H + V(2.4, .3, 0), (2.2, 1.7, 1.8), (.3, .5, z)); m.dot(q, n, m.pal['acc'], .6); m.dot(q + n * .02, n, '#0c1418', .3)
    crest(m, p, [pts[14] + V(0, 2.3, 0), pts[17] + V(0, 2.3, 0)], .6)


@creature('foe_gourd')
def foe_gourd(m, p):
    """GOURD FIEND - a pumpkin that grew in the wrong field.
    Reference: one great PUMPKIN, wider than tall, deeply ribbed from stem to base, with nothing under it but a mat of short
    vine-roots it bounces on. A carved face fills its front, lit from inside: two slanted triangular eyes, a triangle of a
    nose, and a wide jagged grin from cheek to cheek. A thick twisted green STEM on top, bent over. From beside the stem,
    TWO long vine tendrils whip out, one each side, each ending in a curled tip and carrying one broad leaf. No legs:
    it hops, and squashes when it lands. Two tendrils, one stem."""
    sq = (math.sin(p.t * TAU) * .14 if p.t is not None else .03 * p.breath) + (.18 * abs(p.lunge) if p.lunge < 0 else -.22 * p.lunge)
    rx, ry = 8.6 * (1 + sq), 6.6 * (1 - sq * 1.2); hop = max(0.0, -math.sin(p.t * TAU)) * 2.6 if p.t is not None else 0.0; hx = max(0.0, p.lunge) * 1.6; glow = m.pal['acc']; sw = math.sin(p.t * TAU + 1) if p.t is not None else 0.0
    C = V(hx, ry + 1.2 + hop, 0); R = (rx, ry, rx * .96)
    ribs = where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx) + 7, .5) < .1, 'belly')
    body = m.ell(C, R, 'body', paint=[ribs] + marks(p, every=3.4))
    for k in range(8): a = k * TAU / 8 + .3; m.limb(C + V(math.cos(a) * 3.4, -ry * .86, math.sin(a) * 3.2), V(hx + math.cos(a) * 5.6, hop * .5 + .3, math.sin(a) * 5.2), .9, .2, 'feat', body)      # the vine-roots under it
    for z in (-1, 1):
        a_, na = m.on(C, R, (.84, .34, z * .2)); c_, _ = m.on(C, R, (.7, .42, z * .62)); e_, _ = m.on(C, R, (.78, .1, z * .5))
        for q0, q1 in ((a_, c_), (c_, e_), (e_, a_)): m.line(q0, q1, na, glow, 3)
        m.dot(lerp(lerp(a_, c_, .5), e_, .4), na, glow, 1.25)                                                      # a slanted eye
    n0, nn_ = m.on(C, R, (1, .06, 0)); m.dot(n0, nn_, glow, .7)
    pts = [m.on(C, R, (.82, -.2 - (.16 if i % 2 else 0) - .1 * (1 - abs(i - 4) / 4.0), (i - 4) * .19))[0] for i in range(9)]
    for i in range(8): m.line(pts[i], pts[i + 1], (1, -.2, 0), glow, 3)                                             # the jagged grin
    T = C + V(-.4, ry * .94, 0); st = m.chain([T, T + V(-.2, 2.6, 0), T + V(-1.8, 3.8, .4), T + V(-3.2, 2.8, .8)], [1.5, 1.1, .8, .5], 'feat', part=body)
    for z in (-1, 1):
        tp = [T + V(.2, .4, z * 1.6), T + V(1.0, 2.4 + sw * z * .6, z * 5.6), T + V(3.6 + max(0.0, p.lunge) * 3.0, 1.0 - sw * z * .8, z * 9.0), T + V(5.0 + max(0.0, p.lunge) * 4.0, -1.6, z * 9.6), T + V(4.2 + max(0.0, p.lunge) * 4.0, -2.4, z * 8.6)]
        td = m.chain(tp, [.8, .65, .5, .36, .2], 'feat', part=body); wing(m, tp[1], tp[1] + V(-2.6, 1.6, z * 2.4), 3.2, 'feat', face=(0, 1, 0), thick=.3, part=td)      # a tendril, and its leaf
    crest(m, p, [C + V(-4.0, ry * .78, 0), C + V(3.0, ry * .86, 0)], .9)


@creature('foe_murdercrow')
def foe_murdercrow(m, p):
    """MURDER CROW - a carrion crow, too big and too bold.
    Reference: a crow on the ground, leaning forward to peck. A sleek black body held at a slant, head low and forward. A
    heavy, straight, dagger of a BEAK, as long as the head, gold at the base. A red eye. Shaggy throat feathers. TWO wings
    folded along the back, their long tips crossing over the base of the tail. A long wedge of a TAIL. TWO black legs,
    three toes forward and one back. All black, with a blue gloss on the wings. Two legs, two wings."""
    b = p.bob * .5; hx = p.lunge * 2.6 - (1.0 if p.hurt else 0); hy = -max(0.0, p.lunge) * 2.2; op = max(0.0, -p.lunge) * 1.6
    body = m.ell((0, 6.6 + b, 0), (5.0, 3.1, 3.0), 'body', euler(0, 16, 0), paint=marks(p, every=2.4)); m.ell((2.8, 7.4 + b, 0), (2.8, 2.9, 2.8), 'body', part=body)
    tl = wing(m, (-3.6, 5.8 + b, 0), (-9.4, 3.8 + b, 0), 3.0, 'feat', face=(0, 1, 0), thick=.5)                         # the tail
    for z in (-1, 1):
        wing(m, (2.6, 9.0 + b, z * (2.6 + op)), (-7.0, 5.0 + b, z * (2.2 + op * 2.4)), 4.2, 'belly', face=(0, .3, z), thick=.7, belly_at=.5)      # wing, folded: shoulder back past the tail
        sx, sy = p.step(0 if z > 0 else .5, 1.4, 1.2); f = V(.6 + sx, sy, z * 1.5); leg = m.chain([V(.2, 4.4 + b, z * 1.5), V(-.4 + sx * .5, 2.4 + sy * .5, z * 1.5), f + V(0, .5, 0)], [.9, .5, .4], 'feat')
        for tx, tz in ((2.0, 0), (1.6, .9), (1.6, -.9), (-1.2, 0)): m.limb(f + V(0, .4, 0), f + V(tx, .12, tz), .34, .08, 'feat', leg)
    H = V(5.6 + hx, 9.4 + b + hy, 0); HR = (2.3, 2.1, 2.0); m.limb((3.4, 8.0 + b, 0), H + V(-.8, -.6, 0), 2.3, 1.9, 'body', part=body)
    head = m.ell(H, HR, 'body'); bk = m.limb(H + V(1.4, -.2, 0), H + V(5.8, -1.2, 0), 1.25, .2, 'feat', head); m.limb(H + V(1.4, .1, 0), H + V(3.0, -.2, 0), 1.1, .8, 'acc', bk)      # the dagger of a beak
    for k in range(3): m.limb(H + V(.2, -1.6, (k - 1) * .8), H + V(.8, -3.0, (k - 1) * 1.1), .6, .08, 'body', head)     # shaggy throat
    for z in (-1, 1): q, n = m.on(H, HR, (.5, .3, z)); m.dot(q, n, m.pal['pat'], .5); m.dot(q + n * .02, n, '#16101a', .22)
    crest(m, p, [(-2.6, 9.0 + b, 0), (0, 9.8 + b, 0)], .7)


@creature('foe_sporehulk')
def foe_sporehulk(m, p):
    """SPORE HULK - a whole colony of fungus, walking as one.
    Reference: a giant put together out of mushrooms. Its body is a great fat STEM, pale and ribbed, split at the bottom
    into TWO short stump legs. Its head is the biggest mushroom: a wide, low, dark red CAP that overhangs its shoulders like
    a helmet, spotted pale, with gills underneath; under the rim, in the shadow, two round glowing eyes and no other face.
    TWO massive arms, each a bundle of fused stems, each ending in a FIST that is itself a round mushroom cap. A smaller
    cap sits on each shoulder like a pauldron, and little ones sprout in a line down its back. Vents on the big cap leak a
    haze: three short pale chimneys. Two arms, two legs, one great cap."""
    b = p.bob * .6; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge; hx = p.lunge * 1.6 - (.8 if p.hurt else 0); glow = m.pal['acc']
    rib = where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0] - hx * .4) * 4.0 + 20, 1.2) < .22, 'dark')
    def cap(c, r, h, part=None, spots_=True):
        c = V(*c); pt = m.ell(c, (r, h, r), 'body', cut=(c[1] - h * .12, None), part=part, paint=([spots('pat', every=3.4, size=.34, top=-.2, seed=int(r * 7))] if spots_ else []) + marks(p, every=3.6)); m.ell(c + V(0, -h * .16, 0), (r * .88, h * .2, r * .88), 'pat', part=pt); return pt
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2); f = V(.4 + sx, sy, z * 4.0); m.limb((0, 10.0 + b, z * 3.4), f + V(0, 2.2, 0), 3.6, 3.2, 'belly', paint=[rib]); m.ell(f + V(.6, 1.4, 0), (4.0, 1.5, 3.6), 'belly')
    T = V(.4 + hx * .5, 18.0 + b, 0); torso = m.chain([V(hx * .2, 10.0 + b, 0), T, T + V(.4, 7.0, 0)], [6.4, 7.4, 6.2], 'belly', paint=[rib])
    for i in range(4): cap(T + V(-6.6 + i * .2, 5.0 - i * 3.4, (i % 2) * 2.0 - 1.0), 2.0 - i * .2, 1.6, torso, False)      # little caps down its back
    for z in (-1, 1):
        S = T + V(.4, 5.6, z * 8.0); pd = cap(S + V(0, 1.6, z * .8), 4.2, 3.2, torso)
        ang = math.radians((sw * 14 * z) + (z > 0) * (slam * 105 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20) + 6); d = lambda q: S + V(math.sin(ang) * q, -math.cos(ang) * q, z * (1.0 + q * .06))
        arm = m.limb(d(1.0), d(8.0), 2.9, 2.6, 'belly', torso, paint=[rib]); m.limb(d(8.0), d(14.6), 2.6, 3.0, 'belly', arm, paint=[rib])
        fist = m.ell(d(17.6), (4.4, 3.8, 4.4), 'body', part=arm, paint=[spots('pat', every=3.0, size=.3, top=-1.0, seed=4)])      # the fist: a round cap
    H = T + V(1.0 + hx * .3, 10.4, 0); m.limb(T + V(.4, 7.0, 0), H + V(0, -1.0, 0), 4.6, 4.4, 'belly', torso)
    for z in (-1, 1): q, n = m.on(T + V(.36, 5.4, 0), 6.55, (.92, .08, z * .34)); m.dot(q, n, '#241418', 1.7); m.dot(q + n * .02, n, glow, 1.05)      # eyes, in the shadow under the rim
    big = cap(H + V(.2, .4, 0), 12.4, 6.0)
    for (dx, dz, h) in ((-2.0, 3.0, 2.6), (1.6, -2.6, 2.2), (-.6, -.4, 3.0)): q = H + V(.2 + dx, 6.2 - (dx * dx + dz * dz) * .03, dz); vt = m.limb(q, q + V(0, h, 0), 1.2, .9, 'pat', big); m.ell(q + V(0, h, 0), (1.1, .4, 1.1), '#241418', part=vt)      # vents
    crest(m, p, [T + V(-6.8, 2.0, 0), T + V(-6.0, -3.0, 0)], 1.2)


@creature('foe_moldcrawler')
def foe_moldcrawler(m, p):
    """MOLD CRAWLER - the husk of a big ant, driven by the mold that ate it.
    Reference: an ant's body: a head, a narrow thorax, a round abdomen, with thin waists between. SIX long thin legs, all
    from the thorax, each bent sharply up at a knee. Two long jaws. Two bent antennae. It is dead: the eyes are dull, and
    the whole back is furred with pale green MOLD in soft lumps. Growing straight up out of the head, the thorax and the
    abdomen are thin fungus STALKS, five of them, each ending in a small glowing knob; the tallest stands from the back of
    the head. Six legs, two antennae, five stalks."""
    b = p.bob * .4 + .6; hx = p.lunge * 1.8 - (.8 if p.hurt else 0); bite = max(0.0, p.lunge); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    mold = where(lambda Q, N: (N[:, 1] > .3 + np.sin(Q[:, 0] * 2.1 + Q[:, 2] * 1.7) * .2), 'feat')
    ab = m.ell((-4.6, 4.8 + b, 0), (3.8, 3.0, 3.1), 'body', euler(0, -8, 0), paint=[mold] + marks(p, every=2.4)); th = m.ell((.2 + hx * .3, 4.4 + b, 0), (2.4, 1.9, 1.9), 'body', paint=[mold]); m.limb((-1.6, 4.4 + b, 0), (-2.0, 4.5 + b, 0), 1.0, 1.0, 'body', th)
    C = V(3.4 + hx, 4.8 + b, 0); head = m.ell(C, (1.9, 1.8, 2.0), 'body', paint=[mold]); m.limb((1.8 + hx * .5, 4.5 + b, 0), C + V(-1.2, 0, 0), .9, .9, 'body', th)
    for (base, h, part_) in ((C + V(-.6, 1.5, 0), 5.2, head), (C + V(.5, 1.4, .8), 2.6, head), (V(.2 + hx * .3, 6.0 + b, -.4), 3.6, th), (V(-4.0, 7.4 + b, .6), 4.2, ab), (V(-5.8, 7.0 + b, -.6), 2.8, ab)):
        tip = base + V(sw * .3 - .3, h, 0); st = m.limb(base, tip, .3, .2, 'feat', part_); m.ball(tip, .62, 'acc', part=st)      # a stalk and its glowing knob
    for (x, z_, r_) in ((-5.6, 1.2, 1.2), (-3.4, -1.0, 1.4), (-.2, .6, 1.0)): m.ball((x, 6.9 + b - abs(x + 3) * .1, z_), r_, 'feat', part=ab)      # lumps of mold
    for z in (-1, 1):
        q, n = m.on(C, (1.9, 1.8, 2.0), (.5, .2, z)); m.dot(q, n, '#8a947a', .5)
        m.chain([C + V(1.4, -.6, z * .9), C + V(3.0, -.9, z * (1.6 - bite * .8)), C + V(4.0, -1.0, z * (.4 - bite * .2))], [.44, .34, .1], 'pat', part=head)      # jaw
        m.chain([C + V(.8, 1.2, z * 1.0), C + V(2.4, 2.8, z * 1.8), C + V(4.2, 1.8, z * 2.4)], [.2, .16, .1], 'body', part=head)
        for i, (ax, dx) in enumerate(((1.2, 3.4), (.2, .2), (-.8, -4.2))):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.2, 1.0); a_ = V(ax + hx * .3, 3.8 + b, z * 1.4); f = V(ax + dx + sx, sy, z * (5.6 + (i == 1) * .8)); k = lerp(a_, f, .45) + V(0, 4.2, z * .8)
            m.chain([a_, k, f], [.42, .32, .14], 'body')
    crest(m, p, [(-5.4, 7.6 + b, 0), (-3.2, 7.8 + b, 0)], .6)


@creature('foe_dusthyena')
def foe_dusthyena(m, p):
    """DUST HYENA - a striped hyena, gaunt and grinning.
    Reference: built downhill like every hyena: high shoulders, a back that slopes steeply down to low hindquarters, long
    forelegs and shorter hind legs. What marks this one: a tall shaggy MANE standing straight up along the whole neck and
    back, dark-tipped; dark vertical STRIPES down its flanks and bars across its legs; TWO big pointed ears, upright; a
    black muzzle, the jaws hanging open in a grin that shows the teeth, tongue out. A bushy tail, dark at the end. Gaunt:
    the belly is tucked up and the hip bone shows. Dun coloured. Four legs, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.8 - (1.2 if p.hurt else 0); hy = -ch * 1.2 + (.6 if p.hurt else 0)
    P = [belly(below=-.4), stripes('pat', every=2.6, width=.7, top=-.3)] + marks(p, every=3.0)
    body = m.ell((-.4, 11.6 + b, 0), (7.0, 3.6, 3.3), 'body', euler(0, 14, 0), paint=P)
    m.ell((4.2, 13.4 + b, 0), (3.9, 4.8, 3.8), 'body', part=body, paint=P); m.ell((-5.2, 9.8 + b, 0), (3.0, 3.3, 3.0), 'body', part=body, paint=P)
    for i, x in enumerate((8.4, 6.8, 5.2, 3.6, 2.0, .4, -1.2, -2.8, -4.4)):
        y = 17.6 - max(0, i - 2) * .86 + (i < 2) * (i - 2) * -.2; mn = m.limb((x, y + b - 1.0, 0), (x - 1.0, y + b + 3.2 - i * .16, 0), 1.2, .3, 'body', body); m.limb((x - .7, y + b + 1.8 - i * .1, 0), (x - 1.1, y + b + 3.6 - i * .16, 0), .7, .1, 'feat', mn)      # the mane, dark at the tips
    tl = m.chain([V(-7.6, 9.8 + b, 0), V(-9.6, 7.6 + b, 0), V(-10.2, 5.0 + b, 0)], [1.0, 1.5, 1.3], 'body'); m.ell((-10.4, 3.6 + b, 0), (1.2, 1.9, 1.2), 'feat', part=tl)
    bars = stripes('pat', every=2.4, width=.6, axis=1, top=-2)
    for z in (-1, 1):
        hindleg(m, p, (-5.4, 8.4 + b, z * 2.2), (-6.0, 0, z * 2.3), .9, 'body', .5 if z > 0 else 0, stride=2.4, lift=1.5, foot_r=.95, thigh=2.0, toes=3, paint=[bars])
        foreleg(m, p, (4.6, 10.4 + b, z * 2.4), (5.2, 0, z * 2.5), 1.0, 'body', 0 if z > 0 else .5, stride=2.4, lift=1.5, foot_r=1.0, toes=3, paint=[bars])
    H = V(10.0 + hx, 16.4 + b + hy, 0); HR = (3.0, 2.7, 2.7)
    m.limb((6.4, 14.4 + b, 0), H + V(-1.4, -.6, 0), 3.2, 2.6, 'body', part=body, paint=[stripes('pat', every=2.6, width=.7, top=-.3)])
    head = m.ell(H, HR, 'body'); nose = H + V(4.6, -1.5, 0); m.limb(H + V(1.4, -.5, 0), nose, 2.0, 1.4, 'feat', part=head); m.ball(nose + V(.8, .4, 0), .5, 'dark', part=head)
    op = euler(0, -(18 + ch * 20), 0); jaw = m.limb(H + V(.8, -1.8, 0), H + op @ V(4.6, -2.2, 0), 1.3, .8, 'feat', head); m.limb(H + V(1.6, -1.3, 0), H + op @ V(4.0, -1.6, 0) + V(0, .4, 0), .8, .6, '#3a1418', jaw)
    m.chain([H + op @ V(3.0, -1.6, .6), H + op @ V(5.2, -1.9, .9), H + op @ V(5.8, -3.4, 1.0)], [.6, .55, .4], '#e0607a', part=jaw)      # tongue, lolling
    for z in (-1, 1):
        for k in range(3): u = .45 + k * .2; q = lerp(H + V(1.4, -1.1, 0), nose + V(0, -1.0, 0), u) + V(0, 0, z * (1.3 - u * .5)); m.limb(q, q + V(0, -1.0, 0), .3, .05, 'acc', head)
        ear = m.limb(H + V(-1.2, 2.0, z * 2.0), H + V(-2.0, 5.8, z * 3.2), 1.3, .2, 'body', head); m.limb(H + V(-1.0, 2.4, z * 2.2), H + V(-1.7, 4.8, z * 3.1), .7, .12, 'feat', ear)
        _hot(m, H, HR, (.6, .3, z * .78), .6, '#ffd75e')
    crest(m, p, [(-5.4, 12.6 + b, 0), (-3.0, 13.4 + b, 0)], .8)


@creature('foe_vulture')
def foe_vulture(m, p):
    """BONE VULTURE - a vulture that has stopped waiting.
    Reference: a huge vulture, standing with its wings RAISED and half open, the way they do to make themselves bigger and
    drive others off a kill. A dark body held upright. TWO wings, each rooted at the shoulder and lifted up and out to the
    side, bent at the wrist so the long dark flight feathers hang down from it like fingers. A long bare neck in an S,
    thrust forward. The head is bare and pale as a SKULL, with a heavy hooked beak and a deep-set eye. A ruff of pale
    feathers round the base of the neck. TWO thick pale legs with big talons, one foot forward. A short tail. Two wings,
    two legs."""
    b = p.bob * .5; hx = p.lunge * 3.0 - (1.2 if p.hurt else 0); hy = -max(0.0, p.lunge) * 2.0; fl = math.sin(p.t * TAU) if p.t is not None else 0.0; lift = fl * 1.6 + max(0.0, -p.lunge) * 2.4 - max(0.0, p.lunge) * 3.0
    body = m.ell((-.6, 9.0 + b, 0), (4.6, 5.6, 4.2), 'body', euler(0, 20, 0), paint=[where(lambda Q, N: (N[:, 0] > .55) & (N[:, 1] < .1), 'pat')] + marks(p, every=2.8))
    m.ell((-4.6, 5.0 + b, 0), (1.9, 2.8, 2.5), 'feat', euler(0, -30, 0), part=body)
    for z in (-1, 1):
        S = V(.2, 13.4 + b, z * 3.6); Wr = S + V(-1.6, 6.0 + lift, z * 7.6)
        arm = m.limb(S, Wr, 1.6, 1.1, 'body', body); wing(m, S + V(-.6, -.6, 0), Wr + V(-1.2, -.8, 0), 5.6, 'body', face=(.3, .4, z * -1), thick=.5, part=arm)      # the inner wing: shoulder up and out to the wrist
        for k in range(5): q = lerp(S, Wr, .45 + k * .14); wing(m, q, q + V(-2.6 - k * .5, -7.6 + k * .5 - lift * .3, z * (1.0 + k * .9)), 2.4, 'feat', face=(.3, .2, z * -1), thick=.4, part=arm)      # the long feathers, hanging from it like fingers
        sx, sy = p.step(0 if z > 0 else .5, 1.3, 1.1); f = V(.8 + sx + (.8 if z > 0 else 0), sy, z * 2.0); leg = m.limb((.2, 4.6 + b, z * 2.0), f + V(-.1, .8, 0), 1.2, .7, 'belly', body, paint=[where(lambda Q, N: Q[:, 1] > 3.4, 'body')])
        for tx, tz in ((2.4, 0), (2.0, 1.2), (2.0, -1.2), (-1.4, 0)): t_ = m.limb(f + V(0, .6, 0), f + V(tx * .7, .3, tz * .7), .5, .36, 'belly', leg); m.limb(f + V(tx * .7, .3, tz * .7), f + V(tx, .1, tz), .36, .06, 'pat', t_)
    N0 = V(1.8, 13.0 + b, 0); H = V(7.0 + hx, 13.0 + b + hy, 0); HR = (2.1, 1.9, 1.8)
    for k in range(7): a = k * TAU / 7; m.ball(N0 + V(.4 + math.cos(a) * .6, .2 + math.sin(a) * 1.6, math.sin(a + 1.2) * 2.1), 1.5, 'belly', part=body)      # the ruff
    m.chain([N0, N0 + V(2.8 + hx * .4, -1.8 + hy * .3, 0), H + V(-1.8, -1.6, 0), H + V(-.6, -.4, 0)], [1.3, 1.05, 1.0, 1.2], 'belly', part=body)
    head = m.ell(H, HR, 'belly'); bk = m.limb(H + V(1.2, -.2, 0), H + V(3.8, -.7, 0), 1.1, .85, 'acc', head); m.limb(H + V(3.6, -.5, 0), H + V(3.9, -2.2, 0), .75, .14, 'pat', bk)      # the skull of a head, the hooked beak
    for z in (-1, 1): _hot(m, H, HR, (.4, .22, z), .62, '#ffd75e')
    crest(m, p, [(-3.6, 13.6 + b, 0), (-4.6, 10.4 + b, 0)], .9)


@creature('foe_bonehound')
def foe_bonehound(m, p):
    """BONE HOUND - the skeleton of a big dog, still running.
    Reference: a dog with nothing left but bone, every bone joined to the next. A long SKULL with eye sockets, a row of
    teeth and a loose lower jaw; a blue light burns in each socket. In its jaws it carries a long bone, crosswise, like a
    stick. A SPINE of knobbly vertebrae from skull to tail-tip. Hanging from the spine, a cage of RIBS: six curved ribs
    each side, open underneath. Shoulder blades and a pelvis. FOUR legs of long bones with a knob at every joint: upper
    bone, lower bone, a small foot of toe-bones. A tail of dwindling vertebrae, carried up, wagging. Four legs,
    twelve ribs, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 3.0 - (1.2 if p.hurt else 0); hy = -ch * 1.6 + (.6 if p.hurt else 0); wag = math.sin(p.t * TAU * 2) * 1.6 if p.t is not None else .6; glow = m.pal['feat']
    sp = [V(-6.4 + i * 1.6, 12.6 + b + math.sin(i / 8.0 * math.pi) * .8, 0) for i in range(9)]
    spine = m.chain(sp, [.9] * 9, 'body', paint=marks(p, every=2.6))
    for q in sp[::2]: m.limb(q, q + V(-.3, 1.4, 0), .5, .16, 'acc', spine)                                           # the knobs of the spine
    for i in range(6):
        x = 5.4 - i * 1.7; w = 3.2 - abs(i - 2) * .3
        for z in (-1, 1): m.chain([V(x, 12.8 + b, z * .5), V(x + .2, 12.0 + b, z * w), V(x + .5, 9.0 + b, z * w * .95), V(x + .9, 7.2 + b, z * 1.6)], [.44, .42, .38, .26], 'body', part=spine)      # a rib
    m.ell((5.6, 12.2 + b, 0), (1.4, 2.4, 3.0), 'pat', part=spine); pel = m.ell((-5.8, 11.8 + b, 0), (2.0, 1.9, 2.6), 'belly', part=spine)      # shoulder blades, pelvis
    tp = [sp[0], V(-8.6, 13.6 + b, wag * .3), V(-10.6, 15.4 + b, wag * .7), V(-11.6, 17.8 + b, wag)]
    m.chain(tp, [.8, .65, .5, .3], 'body', part=spine)
    def bone(a, c, r, part): pt = m.limb(a, c, r, r * .9, 'body', part); m.ball(a, r * 1.5, 'acc', part=pt); m.ball(c, r * 1.5, 'acc', part=pt); return pt
    for z in (-1, 1):
        for (hipx, hipy, ph, bend, part_) in ((-5.8, 11.4, .5 if z > 0 else 0, -1.4, pel), (5.4, 11.0, 0 if z > 0 else .5, .9, spine)):
            sx, sy = p.step(ph, 2.6, 1.6); f = V(hipx + (.4 if bend > 0 else -.6) + sx, sy, z * 2.3); hip = V(hipx, hipy + b, z * 2.2); knee = lerp(hip, f, .5) + V(bend, .4 + sy * .3, 0)
            lg = bone(hip, knee, .62, part_); bone(knee, f + V(-.2, .9, 0), .54, lg)
            for k in (-1, 0, 1): m.limb(f + V(0, .7, 0), f + V(1.5, .2, k * .6), .34, .1, 'acc', lg)
    H = V(9.8 + hx, 15.2 + b + hy, 0); HR = (2.6, 2.2, 2.2); m.chain([sp[-1], V(8.0 + hx * .5, 14.2 + b + hy * .5, 0), H + V(-1.4, -.6, 0)], [.9, .85, .8], 'body', part=spine)
    skull = m.ell(H, HR, 'acc'); nose = H + V(5.2, -1.2, 0); m.limb(H + V(1.2, -.3, 0), nose, 1.6, 1.0, 'acc', part=skull)
    op = euler(0, -(12 + ch * 18), 0); jaw = m.limb(H + V(.4, -1.7, 0), H + op @ V(4.6, -1.9, 0), .9, .55, 'body', skull)
    for z in (-1, 1):
        q, n = m.on(H, HR, (.55, .25, z * .85)); m.dot(q, n, '#2a2430', 1.0); m.dot(q + n * .02, n, glow, .55)        # socket, and the light in it
        for k in range(4): u = .35 + k * .18; q = lerp(H + V(1.2, -.9, 0), nose + V(0, -.7, 0), u) + V(0, 0, z * (1.1 - u * .45)); m.limb(q, q + V(0, -.9, 0), .26, .05, 'belly', skull)
    Bm = lerp(H + V(3.6, -1.4, 0), H + op @ V(3.6, -1.6, 0), .5); st = bone(Bm + V(0, 0, -4.4), Bm + V(0, 0, 4.4), .6, jaw)      # the bone it carries, crosswise in its jaws
    crest(m, p, [sp[2] + V(0, 1.0, 0), sp[5] + V(0, 1.0, 0)], .8)


@creature('foe_gravewisp')
def foe_gravewisp(m, p):
    """GRAVE WISP - a corpse-light with a skull in it.
    Reference: a ball of pale green fire hanging in the air, and in the middle of the fire, a small SKULL: a round pale
    cranium, two big dark eye sockets with a point of light deep in each, a dark triangle for a nose, and a short jaw
    with a row of teeth. The fire wraps the skull from behind and above: it rises off the top of it in THREE tall tongues,
    the middle one tallest, leaning back, and trails below it in one long tail that thins to a point. Nothing else: no
    body, no limbs. One skull, one flame."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 9.6 + fl * .6; hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); so = max(0.0, p.lunge); lean = 1.2 + fl * .6 + so * 1.6
    C = V(hx, y0, 0); fire = m.ell(C + V(-1.0, .2, 0), (4.6 + so * .6, 4.8 + so * .6, 4.6 + so * .6), 'body', paint=marks(p, every=2.6))
    for (dz, h, r_) in ((0, 7.6, 2.6), (2.4, 5.0, 2.0), (-2.4, 5.4, 2.0)):
        t0 = C + V(-1.2, 3.0, dz); m.chain([t0, t0 + V(-lean * .5, h * .5, dz * .2), t0 + V(-lean * 1.3, h, dz * .1 + fl * .5)], [r_, r_ * .7, .15], 'feat' if dz else 'body', part=fire)      # a tongue of fire
    m.chain([C + V(-1.6, -3.4, 0), C + V(-2.6 - hx * .3, -6.4, fl * .5), C + V(-2.0 - hx * .5, -8.8, fl * .9)], [2.6, 1.5, .15], 'feat', part=fire)      # the tail of it
    S = C + V(1.2, .2, 0); SR = (3.3, 3.2, 3.1); skull = m.ell(S, SR, 'belly', part=fire); jaw = m.ell(S + V(1.0, -2.6 - so * .6, 0), (2.0, 1.2, 2.0), 'belly', part=skull)
    for z in (-1, 1): q, n = m.on(S, SR, (.84, .12, z * .46)); m.dot(q, n, m.pal['acc'], 1.15); m.dot(q + n * .02, n, m.pal['body'], .36)
    q, n = m.on(S, SR, (1, -.28, 0)); m.dot(q, n, m.pal['acc'], .5)
    for k in range(5): zz = (k - 2) * .7; m.line(S + V(2.9, -2.1 - so * .3, zz), S + V(2.9, -2.9 - so * .5, zz), (1, 0, 0), m.pal['acc'], 1)      # teeth
    crest(m, p, [C + V(-3.6, 3.4, 0)], .7)
