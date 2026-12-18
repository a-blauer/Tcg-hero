"""Thornwood: the forest's creatures."""
import math
from sculpt import *
from . import creature


@creature('moss_wolf')
def moss_wolf(m, p):
    """MOSS WOLF - a grey wolf with moss grown into its coat.
    Reference: bigger and deeper in the chest than a fox, on longer, stronger legs. A broad head with a muzzle shorter and blunter
    than a fox's, a black nose, pale cheeks and throat. Two ears, upright, shorter and rounder at the tip than a fox's. A thick ruff
    at the neck. A bushy tail that HANGS, down behind the hocks, not held out. A darker saddle along the spine, and here tufts of
    green moss down the back from the withers. Four legs with four-toed paws, two ears, one tail."""
    b = p.bob * .5; hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -max(0.0, p.lunge) * 1.6 + (.7 if p.hurt else 0)
    P = [belly(), where(lambda Q, N: N[:, 1] > .8, 'pat')] + marks(p, every=3.0, x0=-5, x1=3)
    body = m.ell((0, 11.5 + b, 0), (8.2, 4.2, 3.6), 'body', paint=P)
    m.ell((5.2, 11.3 + b, 0), (4.3, 4.9, 3.8), 'body', part=body, paint=[belly(front=11.6)] + P[1:])
    m.ell((-5.6, 11.6 + b, 0), (4.0, 4.4, 3.7), 'body', part=body, paint=P)
    sw = math.sin(p.t * TAU) * .7 if p.t is not None else 0
    m.chain([(-8.4, 12.2 + b, 0), (-11.4, 9.8 + b, sw), (-12.5, 6.0 + b, sw * 1.5), (-12.0, 3.4 + b, sw * 2)], [1.3, 2.0, 1.9, .8], 'body', paint=[where(lambda Q, N: Q[:, 1] < 4.6, 'pat')])
    for z in (-1, 1):
        hindleg(m, p, (-6.0, 10.2 + b, z * 2.3), (-7.0, 0, z * 2.4), 1.0, 'body', .5 if z > 0 else 0, stride=2.6, lift=1.7, foot_r=1.0, thigh=2.1, toes=4)
        foreleg(m, p, (5.4, 9.0 + b, z * 2.1), (5.9, 0, z * 2.2), .95, 'body', 0 if z > 0 else .5, stride=2.6, lift=1.7, foot_r=.98, toes=4)
    H = V(11.8 + hx, 16.2 + b + hy, 0)
    m.limb((6.8, 13.0 + b, 0), H + V(-1.2, -.8, 0), 3.3, 2.8, 'body', part=body, paint=[belly(below=-.25)])              # the ruff
    head = m.ell(H, (3.1, 2.8, 2.9), 'body', paint=[belly(below=-.35)])
    tip = H + V(5.5, -1.6, 0); m.limb(H + V(1.8, -.8, 0), tip, 1.75, 1.15, 'body', part=head, paint=[belly(below=-.1)]); m.ball(tip + V(.5, .25, 0), .72, 'eye', part=head)
    for z in (-1, 1):
        m.ell(H + V(.7, -1.1, z * 1.8), (1.7, 1.4, 1.2), 'belly', part=head)
        ear = m.ell(H + V(-.9, 3.2, z * 1.9), (1.25, 2.0, .65), 'body', euler(z * -58, 5, z * 10))
        m.ell(H + V(-.6, 3.1, z * 2.0), (.75, 1.4, .4), 'belly', euler(z * -58, 5, z * 10), part=ear)
        m.eye(*m.on(H, (3.1, 2.8, 2.9), (.74, .3, z * .7)), .55, 'dot')
    m.line(tip + V(-.2, -.95, .7), tip + V(-3.2, -1.3, 1.3), (.2, -.5, 1)); m.line(tip + V(-.2, -.95, -.7), tip + V(-3.2, -1.3, -1.3), (.2, -.5, -1))
    if p.lod and p.lunge > .5:
        for z in (-1, 1): m.limb(tip + V(-.6, -1.0, z * .8), tip + V(-.5, -2.0, z * .8), .28, .08, 'acc')                 # bared fangs
    for i in range(5): m.ell((4.4 - i * 2.3, 15.7 + b - abs(i - 1.2) * .22, (i % 2 - .5) * 1.0), (1.6, .85, 1.5), 'feat')   # moss
    crest(m, p, [(-6, 16.0 + b, 0), (-3.5, 16.2 + b, 0)], .9)


@creature('capling')
def capling(m, p):
    """CAPLING - a toadstool that walks.
    Reference: a fly agaric given feet. A thick pale stalk for a body, wider at the foot; a broad red cap like a shallow dome sitting
    on top, wider than the stalk, with raised white warts scattered over it and pale gills under its rim. Its face is on the FRONT of
    the stalk under the cap's brim: two dark eyes and a small mouth. Two stubby arms from the sides of the stalk, two short feet under
    it. Nothing else: no ears, no tail."""
    b = p.bob * .5; tilt = p.lunge * 14 - (8 if p.hurt else 0); R = euler(0, -tilt, 0)
    st = m.ell((0, 5.0 + b, 0), (3.4, 4.9, 3.4), 'belly', paint=[where(lambda Q, N: Q[:, 1] > 8.0, 'acc')])
    m.ell((0, 2.6 + b, 0), (3.9, 2.4, 3.9), 'belly', part=st)
    cc = V(0, 8.6 + b, 0) + R @ V(0, .2, 0)
    m.ell(cc, (7.4, .8, 7.4), 'pat', R)                                                                              # gills, under the brim
    m.ell(cc + R @ V(0, -.4, 0), (7.8, 5.6, 7.8), 'body', R, cut=(float(cc[1]) - 1.2, None), paint=[spots('pat', every=3.4, size=.44, top=.05, seed=3)] + marks(p, every=3.0))
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.1, 1.0)
        m.ell((.5 + sx, 1.0 + sy, z * 1.7), (1.9, 1.0, 1.4), 'acc')                                                   # foot
        m.limb((.6, 5.2 + b, z * 3.0), (2.2 + p.lunge * 1.5, 3.6 + b + max(0.0, p.lunge) * 2.0, z * 4.4), .85, .65, 'belly')   # arm
        m.eye(*m.on((0, 5.0 + b, 0), (3.4, 4.9, 3.4), (1, .2, z * .5)), .75, 'big')
    a_, n_ = m.on((0, 5.0 + b, 0), (3.4, 4.9, 3.4), (1, -.25, .2)); b_, _ = m.on((0, 5.0 + b, 0), (3.4, 4.9, 3.4), (1, -.25, -.2)); m.line(a_, b_, n_)
    crest(m, p, [(-2.5, 13.4 + b, 0), (0, 14.0 + b, 0), (2.5, 13.4 + b, 0)], .8)
    if p.horn > 1.25: m.limb(cc + V(0, 5.0, 0), cc + V(.6, 7.4, 0), .6, .12, 'acc')


@creature('bark_stumpkin')
def bark_stumpkin(m, p):
    """BARK STUMPKIN - a tree stump that got up.
    Reference: a short, wide stump: a barrel of furrowed bark, sawn flat on top so the pale wood and its growth rings show. Thick
    roots splay from its foot, and it walks on them. Two bare twigs stand from the rim of the cut, like antlers, each forked. A
    cushion of moss on the cut top. Two short branch-stub arms. Its face is on the front of the trunk: two dark knot-hole eyes and a
    split of a mouth."""
    b = p.bob * .4; lean = p.lunge * 10
    bark = [where(lambda Q, N: np.mod(np.arctan2(Q[:, 2], Q[:, 0]) * 4.2 + Q[:, 1] * .12, 1.0) < .22, 'dark')] + marks(p, every=3.0)
    tr = m.ell((0, 7.0 + b, 0), (5.3, 9.0, 5.3), 'body', cut=(1.6, 11.6 + b), paint=bark)
    m.ell((0, 11.6 + b, 0), (4.75, .55, 4.75), 'pat', paint=[where(lambda Q, N: np.mod(np.sqrt(Q[:, 0] ** 2 + Q[:, 2] ** 2), 1.5) < .42, 'belly')])      # the cut, with its rings
    m.ell((-.8, 12.2 + b, .4), (2.9, .95, 2.7), 'feat'); m.ell((1.6, 12.1 + b, -1.2), (1.6, .8, 1.5), 'feat')              # moss
    for i, a in enumerate((35, 145, 215, 325, 90, 270)):                                                             # roots: the four at the corners step, the two at the sides brace
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); sx, sy = p.step((i % 2) * .5, 1.0, .9) if i < 4 else (0, 0)
        m.chain([(ca * 3.4, 2.6 + b, sa * 3.4), (ca * 5.6 + sx * .5, 1.4 + sy, sa * 5.6), (ca * 7.6 + sx, .5 + sy, sa * 7.6)], [1.7, 1.2, .55], 'body', paint=bark[:1])
    for z in (-1, 1):
        m.limb((.4, 7.2 + b, z * 4.9), (2.6 + p.lunge * 2, 5.6 + b + max(0, p.lunge) * 2.5, z * 7.4), 1.0, .55, 'body')     # arm
        base = V(-.6, 11.6 + b, z * 3.2); A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * p.horn
        tw = m.chain([base, A(-.4, 2.6, .8), A(-1.0, 5.0, 1.8)], [.7, .5, .18], 'acc')
        m.limb(A(-.4, 2.6, .8), A(1.0, 4.6, 1.4), .4, .12, 'acc', tw); m.limb(A(-.7, 3.8, 1.3), A(-2.2, 5.0, 2.4), .34, .12, 'acc', tw)
        m.eye(*m.on((0, 7.0 + b, 0), (5.3, 9.0, 5.3), (1, .04, z * .42)), .9, 'dot')
    a_, n_ = m.on((0, 7.0 + b, 0), (5.3, 9.0, 5.3), (1, -.26, .3)); b_, _ = m.on((0, 7.0 + b, 0), (5.3, 9.0, 5.3), (1, -.26, -.3)); m.line(a_, b_, n_, w=2)
    crest(m, p, [(-2, 12.6 + b, 0), (1.5, 12.6 + b, 0)], .8)


@creature('hollow_owl')
def hollow_owl(m, p):
    """HOLLOW OWL - an eared owl.
    Reference: an upright, barrel-bodied bird with a very large round head and no visible neck. The face is a flat pale disc with
    two big round eyes side by side, BOTH facing forward, yellow with a dark pupil, and a small hooked beak between and below them
    pointing down. Two feather tufts on top of the head, set wide and leaning outward. Wings folded down the sides, reaching nearly
    to the short tail. TWO short feathered legs with curved talons. Pale breast, barred darker."""
    b = p.bob * .5; hx = p.lunge * 1.6 - (.8 if p.hurt else 0); hy = -max(0.0, p.lunge) * 1.4
    body = m.ell((0, 6.9 + b, 0), (4.3, 5.6, 4.2), 'body', euler(0, 10, 0), paint=[where(lambda Q, N: N[:, 0] > .15, 'belly'), where(lambda Q, N: (N[:, 0] > .15) & (np.mod(Q[:, 1], 1.7) < .5) & (np.abs(Q[:, 2]) < 3.2), 'pat')] + marks(p, every=2.6))
    m.ell((-3.3, 2.7 + b, 0), (1.7, 2.6, 2.2), 'pat', euler(0, -32, 0))                                              # tail
    op = max(0.0, p.lunge) * 30
    for z in (-1, 1):
        wing(m, (.6, 11.6 + b, z * (3.9 + op * .03)), (-2.6, 2.4 + b, z * (3.9 + op * .08)), 5.0, 'feat', face=(0, 0, z), thick=.9, belly_at=.5)      # wing, folded: from the shoulder down the flank to the tail
        sx, sy = p.step(0 if z > 0 else .5, 1.0, 1.0); f = V(.9 + sx, sy, z * 1.7)
        leg = m.limb((.5, 2.6 + b, z * 1.7), f + V(0, .8, 0), 1.0, .8, 'body')
        for tx, tz in ((1.7, -.7), (1.8, .1), (1.4, .9), (-.9, 0)): m.limb(f + V(0, .5, 0), f + V(tx, .2, tz), .34, .16, 'acc', leg)
    H = V(.9 + hx, 13.0 + b + hy, 0)
    head = m.ball(H, 3.95, 'body', paint=marks(p, every=2.6))
    for z in (-1, 1):
        m.ell(H + V(2.9, .2, z * 1.7), (1.2, 2.3, 2.0), 'belly', euler(z * -14, 0, 0), part=head)                      # the facial disc, one half each side
        m.eye(*m.on(H + V(2.9, .2, z * 1.7), (1.2, 2.3, 2.0), (1, .12, z * .1), euler(z * -14, 0, 0)), 1.0, 'ring')
        m.limb(H + V(-.4, 3.2, z * 2.3), H + V(-1.0, 5.6, z * 3.5), .95, .2, 'feat')                                   # ear tuft
    m.limb(H + V(3.9, -.5, 0), H + V(4.3, -1.9, 0), .62, .2, 'acc', head)                                             # beak, hooked down
    crest(m, p, [(-3.4, 11.0 + b, 0), (-2.8, 8.6 + b, 0)], .7)


@creature('thorn_spider')
def thorn_spider(m, p):
    """THORN SPIDER - a briar spider.
    Reference: a spider, so TWO body parts: a small front part (head and thorax in one) and a large round abdomen behind, joined by a
    narrow waist. EIGHT legs, four each side, and all eight joined to the FRONT part, none to the abdomen. Each leg climbs to a knee
    higher than the body and comes down to the ground well out from it: the first two pairs reach forward, the last two back. Two
    fangs under the front, two short feelers beside them. A cluster of eyes on the front of the head: two large, two small above.
    Thorns stand along the top of the abdomen."""
    b = p.bob * .4; rear = max(0.0, -p.lunge) * 1.6; fw = max(0.0, p.lunge) * 2.2
    ab = m.ell((-4.8 + fw * .4, 6.6 + b + rear, 0), (5.2, 4.4, 4.6), 'feat', paint=[spots('pat', every=2.6, size=.4, top=-.2, seed=5), belly(below=-.6)] + marks(p, every=2.6))
    C = V(2.2 + fw, 5.6 + b + rear * 1.4, 0); ce = m.ell(C, (3.2, 2.5, 3.0), 'body')
    for i in range(5): m.limb((-7.6 + i * 1.7 + fw * .4, 10.4 + b + rear - abs(i - 2) * .5, 0), (-8.2 + i * 1.7 + fw * .4, 12.6 + b + rear - abs(i - 2) * .6, 0), .62, .1, 'pat')      # thorns
    for z in (-1, 1):
        for i, a in enumerate((32, 68, 112, 150)):                                                                   # four legs a side, all from the front part
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.1, 1.0); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = C + V(1.4 - i * .9, -.4, z * 2.3); reach = 8.6 if i in (0, 3) else 7.6; lift = rear * (2.5 if i == 0 else 0)
            f = V(at[0] + ca * reach + sx, sy + lift, z * (2.3 + sa * reach)); k = V(at[0] + ca * reach * .46, 9.6 + b + lift * .6, z * (2.3 + sa * reach * .46))
            m.chain([at, k, lerp(k, f, .55) + V(0, .4, 0), f], [.55, .46, .36, .22], 'body')
        m.limb(C + V(2.6, -.9, z * .7), C + V(3.3, -2.6 + rear * .5, z * .55), .52, .14, 'acc')                        # fang
        m.limb(C + V(2.4, -.3, z * 1.5), C + V(3.9, -1.2, z * 1.7), .4, .3, 'body')                                    # feeler
        q, n = m.on(C, (3.2, 2.5, 3.0), (1, .3, z * .34)); m.dot(q, n, m.pal['pat'], .42)
        q, n = m.on(C, (3.2, 2.5, 3.0), (1, .7, z * .62)); m.dot(q, n, m.pal['pat'], .22)
    crest(m, p, [(-6.5, 11.0 + b, 0), (-3.5, 11.0 + b, 0)], .7)


@creature('fern_raptor')
def fern_raptor(m, p):
    """FERN RAPTOR - a small running dinosaur, fronded like bracken.
    Reference: it goes on TWO legs. The body is carried level, balanced over the hips by a long stiff tail held straight out behind.
    The hind legs are long and strong: thigh, shin, a long foot bone carried off the ground, then three clawed toes, the inner one
    raised with a larger claw. TWO small arms held in to the chest, each with three clawed fingers. A long neck in an S-curve, a long
    narrow head with toothed jaws, the eye high and to the side. A crest of fern-like spines from the crown down the neck and back.
    Dark stripes over the back and tail, pale underside."""
    b = p.bob * .5; hx = p.lunge * 3.0 - (1.2 if p.hurt else 0); hy = -max(0.0, p.lunge) * 3.0 + (1.0 if p.hurt else 0); op = max(0.0, p.lunge) * 1.6 + (.3 if p.lod else 0)
    P = [belly(below=-.2), stripes('pat', every=2.8, width=.7, top=.1)] + marks(p, every=3.2)
    body = m.ell((0.4, 14.6 + b, 0), (6.2, 3.8, 3.2), 'body', euler(0, 12, 0), paint=P)
    sw = math.sin(p.t * TAU) * .8 if p.t is not None else 0
    m.chain([(-4.6, 14.2 + b, 0), (-10, 14.6 + b, sw * .5), (-15, 14.0 + b, sw), (-19.6, 13.0 + b, sw * 1.6)], [2.7, 1.8, 1.05, .35], 'body', part=body, paint=P)
    for z in (-1, 1):
        lg = hindleg(m, p, (-1.2, 13.2 + b, z * 2.2), (.2, 0, z * 2.5), 1.25, 'body', 0 if z > 0 else .5, stride=3.2, lift=2.4, foot_r=1.0, thigh=2.2, toes=3, hock=.3, paint=[belly(below=-.5)])
        m.chain([(4.8, 14.8 + b, z * 2.4), (5.6, 12.4 + b, z * 2.8), (7.4 + p.lunge * 1.5, 12.0 + b + max(0, p.lunge), z * 2.6)], [.75, .58, .42], 'body')      # arm
        if p.lod:
            for i in range(3): m.limb((7.4 + p.lunge * 1.5, 12.0 + b + max(0, p.lunge), z * 2.6), (8.3 + p.lunge * 1.5, 11.2 + b + max(0, p.lunge) + i * .35, z * (2.2 + i * .4)), .2, .06, 'acc')
    H = V(10.6 + hx, 24.4 + b + hy, 0)
    m.chain([(5.0, 16.6 + b, 0), (7.4 + hx * .4, 20.4 + b + hy * .4, 0), H + V(-1.4, -1.2, 0)], [2.5, 1.9, 1.7], 'body', part=body, paint=[belly(below=-.1)])
    head = m.ell(H, (2.7, 2.1, 2.0), 'body', paint=[belly(below=-.6)])
    m.limb(H + V(1.5, -.2, 0), H + V(6.2, -.9, 0), 1.7, 1.0, 'body', part=head)                                       # upper jaw
    m.limb(H + V(.8, -1.5, 0), H + V(5.6, -2.0 - op, 0), 1.0, .6, 'belly', part=head)                                 # lower jaw
    if p.lod:
        for i in range(4):
            for z in (-1, 1): m.limb(H + V(2.6 + i * .9, -1.1, z * .8), H + V(2.6 + i * .9, -1.75, z * .8), .16, .05, 'acc')
    for z in (-1, 1): m.eye(*m.on(H, (2.7, 2.1, 2.0), (.3, .5, z)), .55, 'slit')
    fr = [(H + V(.4, 1.9, 0), 2.4), (H + V(-1.2, 1.7, 0), 2.9), (V(7.0 + hx * .4, 21.6 + b + hy * .4, 0), 2.7), (V(5.2, 18.6 + b, 0), 2.4), (V(2.4, 18.0 + b, 0), 2.2), (V(-.6, 17.6 + b, 0), 1.9), (V(-3.4, 16.8 + b, 0), 1.5)]
    for q, ln in fr:                                                                                             # fern fronds: a spine each, feathered
        fr_ = m.limb(q, q + V(-ln * .7, ln * 1.25, 0), .5, .12, 'feat')
        m.ell(q + V(-ln * .3, ln * .55, 0), (.95, ln * .62, .32), 'feat', euler(0, 28, 0), part=fr_)
    crest(m, p, [(-7, 16.4 + b, 0), (-10, 16.2 + b, 0)], .8)


@creature('elder_bear')
def elder_bear(m, p):
    """ELDER BEAR - an old brown bear, mossed over.
    Reference: massive. On all fours the highest point is the hump of muscle over the shoulders; the rump is lower and round. Four
    thick legs that end FLAT on the ground, heel and all, in broad paws with five long claws. A big wide head with a short, paler
    muzzle and a black nose; small eyes set close and forward; two small round ears set wide apart on top of the head. A stub of a
    tail, nearly hidden. Moss over the hump and along the back."""
    b = p.bob * .5; hx = p.lunge * 2.6 - (1.2 if p.hurt else 0); hy = -max(0.0, p.lunge) * 1.4 + (.8 if p.hurt else 0) + max(0.0, -p.lunge) * 1.6
    P = [belly()] + marks(p, every=4.0, x0=-7, x1=4)
    body = m.ell((0, 14.4 + b, 0), (11.0, 7.0, 6.2), 'body', paint=P)
    m.ell((5.6, 17.4 + b, 0), (5.8, 5.6, 5.5), 'body', part=body, paint=P)                                            # the hump
    m.ell((-6.6, 14.4 + b, 0), (5.8, 6.4, 5.9), 'body', part=body, paint=P)
    m.ball((-12.0, 15.2 + b, 0), 1.5, 'body', part=body)
    for z in (-1, 1):
        hindleg(m, p, (-7.0, 11.0 + b, z * 3.7), (-6.6, 0, z * 3.9), 2.1, 'body', .5 if z > 0 else 0, stride=2.8, lift=1.6, foot_r=2.1, thigh=1.5, toes=4, hock=.14)
        foreleg(m, p, (6.2, 10.6 + b, z * 3.6), (6.9, 0, z * 3.8), 2.0, 'body', 0 if z > 0 else .5, stride=2.8, lift=1.6, foot_r=2.1, toes=4)
    H = V(15.0 + hx, 16.2 + b + hy, 0)
    m.limb((8.6, 16.4 + b, 0), H + V(-1.6, .2, 0), 5.5, 4.5, 'body', part=body, paint=P)
    head = m.ell(H, (4.6, 4.2, 4.4), 'body')
    tip = H + V(7.0, -2.0, 0); m.limb(H + V(3.0, -1.2, 0), tip, 2.35, 1.8, 'belly', part=head); m.ball(tip + V(.9, .5, 0), .95, 'eye', part=head)
    for z in (-1, 1):
        m.ell(H + V(-1.2, 3.7, z * 3.3), (1.2, 1.55, 1.5), 'body')                                                    # round ear, set wide
        m.eye(*m.on(H, (4.6, 4.2, 4.4), (.82, .32, z * .5)), .55, 'dot')
    m.line(tip + V(.2, -1.5, 1.0), tip + V(-3.0, -1.8, 1.9), (.2, -.5, 1)); m.line(tip + V(.2, -1.5, -1.0), tip + V(-3.0, -1.8, -1.9), (.2, -.5, -1))
    for i in range(6): m.ell((7.4 - i * 3.0, 22.6 + b - (0 if i < 2 else 1.4 + (i - 2) * .2) - abs(i - .8) * .3, (i % 2 - .5) * 2.4), (2.3, 1.1, 2.3), 'feat')      # moss
    crest(m, p, [(-9, 20.4 + b, 0), (-6, 20.8 + b, 0)], 1.2)


@creature('gloom_bat')
def gloom_bat(m, p):
    """GLOOM BAT - a small forest bat, on the wing.
    Reference: a furry body no bigger than a fist with a small fox-like head, a short snout and two large pointed ears. TWO wings:
    each is an arm (shoulder, elbow, wrist) with the finger bones drawn out long and a membrane of skin stretched between them and
    back to the ankle, scalloped between the fingertips along its trailing edge. It hangs in the air with its wings raised. Two
    small feet tucked under the tail end. Two small eyes (here they shine red). No tail to speak of."""
    fl = math.sin(p.t * TAU) if p.t is not None else (.25 if p.breath else 0.0); up = math.radians(42 + fl * 34 - p.lunge * 20)      # how far the wings are raised
    y0 = 8.0 + fl * -.6 + (0 if p.t is None else 0); hx = p.lunge * 1.6
    body = m.ell((hx * .5, y0, 0), (2.5, 3.0, 2.5), 'body', euler(0, 25, 0), paint=[belly(below=-.1)] + marks(p, every=2.0))
    H = V(1.8 + hx, y0 + 2.3, 0); head = m.ball(H, 2.3, 'body')
    m.ball(H + V(1.9, -.5, 0), .95, 'belly', part=head)
    for z in (-1, 1):
        ear = m.ell(H + V(-.2, 2.9, z * 1.5), (.95, 2.2, .5), 'feat', euler(z * -45, 5, z * 16))
        q, n = m.on(H, 2.3, (.8, .28, z * .6)); m.dot(q, n, m.pal['acc'], .46)
        m.limb((-1.4 + hx * .5, y0 - 2.6, z * .8), (-1.6 + hx * .5, y0 - 3.9, z * .9), .35, .25, 'pat')               # foot
        o = V(0, math.sin(up), z * math.cos(up)); c = V(math.cos(.5), math.sin(.5), 0); n = unit(np.cross(c, o)); S = V(.4 + hx * .5, y0 + 1.2, z * 2.0)
        W = lambda f, out: S + c * f + o * out                                                                        # a point on the wing: how far forward along its chord, how far out along its span
        R = np.stack([c, n, o], 1)                                                                                    # the wing's own plane: it is pitched, leading edge up, so it shows from the front as well as the side
        arm = m.chain([W(0, 0), W(1.3, 3.4), W(.7, 6.2)], [.55, .42, .36], 'body')
        for (f, out) in ((-.2, 11.6), (-3.3, 9.6), (-4.8, 6.4), (-4.2, .6)): m.limb(W(.7, 6.2) if out > 1 else W(0, 0), W(f, out), .3, .16, 'body', arm)      # three long fingers, and the edge that runs back to the ankle
        for (f, out, rc, ro) in ((-1.9, 2.6, 2.9, 2.9), (-1.9, 5.4, 3.0, 2.6), (-1.5, 8.2, 2.3, 2.6), (-.7, 10.2, 1.1, 1.6)): m.ell(W(f, out), (rc, .2, ro), 'feat', R)      # the membrane between them
    if p.lod:
        for z in (-1, 1): m.limb(H + V(2.2, -1.0, z * .4), H + V(2.3, -1.7, z * .4), .14, .05, 'acc')
