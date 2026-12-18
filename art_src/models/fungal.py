"""Sporehollow: the fungal island's creatures."""
import math
from sculpt import *
from . import creature
from .swamp import bog_toad


def _cap(m, c, r, h, mat, part=None, under='belly', paint=None):
    """A mushroom cap: a dome cut flat underneath, pale gills below."""
    c = V(*c); pt = m.ell(c, (r, h, r), mat, cut=(c[1] - h * .15, None), part=part, paint=paint); m.ell(c + V(0, -h * .2, 0), (r * .86, h * .22, r * .86), under, part=pt); return pt


@creature('glow_capling')
def glow_capling(m, p):
    """LANTERN CAPLING - a small mushroom that walks, and carries its own light.
    Reference: a mushroom the height of a hand. A stout pale STEM for a body, with its face on the stem: two dark eyes and a small
    mouth. TWO stubby legs with round feet under the stem and TWO short arms at its sides. On top, a broad round CAP, wider than
    the stem, teal, dotted with pale glowing spots, pale gills underneath. From the front edge of the cap hangs ONE small glowing
    bulb on a thin stalk, like an angler's lantern, rooted in the cap. Two arms, two legs, one cap, one lantern."""
    b = p.bob * .5; hx = p.lunge * 1.4 - (.8 if p.hurt else 0); sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    stem = m.ell((hx * .3, 4.6 + b, 0), (2.7, 3.4, 2.7), 'belly')
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.0, .9); lg = m.limb((0, 2.2 + b, z * 1.3), (.3 + sx, .9 + sy, z * 1.5), 1.0, .9, 'belly'); m.ell((.7 + sx, .6 + sy, z * 1.5), (1.4, .6, 1.1), 'belly', part=lg)
        m.limb((.4 + hx * .3, 5.0 + b, z * 2.5), (1.6 + hx * .6 + max(0.0, p.lunge) * 1.6, 3.4 + b + sw * z * .5, z * 3.4), .8, .6, 'belly', stem)
        m.eye(*m.on((hx * .3, 4.6 + b, 0), (2.7, 3.4, 2.7), (.9, .25, z * .42)), .6, 'big')
    a_, na = m.on((hx * .3, 4.6 + b, 0), (2.7, 3.4, 2.7), (1, -.15, .16)); c_, _ = m.on((hx * .3, 4.6 + b, 0), (2.7, 3.4, 2.7), (1, -.15, -.16)); m.line(a_, c_, na)
    C = V(hx * .5, 8.4 + b, 0); cap = _cap(m, C, 5.6, 4.0, 'body', paint=[spots('pat', every=2.2, size=.4, top=-.6, seed=2)] + marks(p, every=2.4))
    tip = C + V(6.6, -.6 + sw * .3, 0); st = m.chain([C + V(4.6, 1.6, 0), C + V(6.6, 2.2, 0), tip + V(0, .8, 0)], [.3, .22, .18], 'pat', part=cap); m.ball(tip, 1.05, 'feat', part=st)      # the lantern
    crest(m, p, [C + V(-1.5, 4.0, 0), C + V(1.5, 4.0, 0)], .7)


@creature('spore_slime')
def spore_slime(m, p):
    """SPORE SLIME - a slime gone to mushrooms.
    Reference: one soft dome that spreads where it meets the ground: no limbs. Two eyes on its FRONT, set wide, and a mouth
    between and below them. THREE small mushrooms grow out of the top of it, rooted in it, the middle one tallest. A darker core
    inside. Pale spores speckle its sides. It keeps its volume: when it flattens it spreads."""
    sq = (math.sin(p.t * TAU) * .16 if p.t is not None else .04 * p.breath) + (.2 * abs(p.lunge) if p.lunge < 0 else -.26 * p.lunge)
    rx, ry = 6.8 * (1 + sq), 5.0 * (1 - sq * 1.2); hop = max(0.0, -math.sin(p.t * TAU)) * 2.0 if p.t is not None else 0.0
    C = V(0, ry * .62 + hop, 0); R = (rx, ry, rx * .92); m.floor = 0.0 if hop < .1 else None
    body = m.ell(C, R, 'body', paint=[where(lambda Q, N: ((Q[:, 0] + 2.2) / 2.0) ** 2 + ((Q[:, 1] - hop - ry * .55) / 1.5) ** 2 < 1.0, 'belly'), spots('acc', every=2.0, size=.22, top=-.5, seed=9)] + marks(p, every=3.2, x0=-3, x1=3))
    for z in (-1, 1): m.eye(*m.on(C, R, (1, .16, z * .8)), 1.15, 'big')
    a_, _ = m.on(C, R, (1, -.22, .16)); b_, n_ = m.on(C, R, (1, -.22, -.16)); m.line(a_, b_, n_)
    for dx, dz, h, r_ in ((-.6, 0, 3.4, 2.0), (-2.6, 1.6, 2.0, 1.4), (1.2, -1.6, 1.8, 1.3)):
        base = C + V(dx, ry * .86, dz); st = m.limb(base, base + V(0, h, 0), .55, .45, 'acc', body); _cap(m, base + V(0, h + .2, 0), r_, r_ * .8, 'feat', part=st, under='acc')
    crest(m, p, [(-3.4, ry * 1.4 + hop, 0), (3.4, ry * 1.4 + hop, 0)], .8)


@creature('mycelid')
def mycelid(m, p):
    """MYCELID - a figure woven of fungus.
    Reference: man-shaped, but wrong: too thin, too long in the arm. TWO long legs and a narrow body of pale, stringy fungus,
    ribbed like rope. TWO arms that hang to the knees and end in a spray of three root-fingers. No neck: the head is a broad flat
    bracket-mushroom CAP, violet, tilted forward like a hat, with pale gills underneath; in the shadow under it, two dim round eyes
    and nothing else. Small violet brackets grow on one shoulder. It stoops as it walks. Two arms, two legs, one cap."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; st = max(0.0, p.lunge); hx = p.lunge * 1.8 - (1.0 if p.hurt else 0)
    rope = where(lambda Q, N: np.mod(Q[:, 1] * 1.2 + Q[:, 0] * .4, 1.5) < .3, 'belly')
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.3); f = V(.4 + sx, sy, z * 1.7)
        leg = m.chain([(-.2, 9.6 + b, z * 1.4), (.9 + sx * .5, 5.0 + sy * .4, z * 1.7), f + V(-.2, .7, 0)], [1.3, 1.0, .9], 'body', paint=[rope]); m.ell(f + V(.8, .45, 0), (1.7, .5, 1.1), 'body', part=leg)
    torso = m.chain([V(-.2, 9.4 + b, 0), V(.6 + hx * .3, 13.4 + b, 0), V(1.6 + hx * .6, 17.0 + b, 0)], [2.2, 2.0, 2.3], 'body', paint=[rope] + marks(p, every=2.6))
    for z in (-1, 1):
        S = V(1.4 + hx * .5, 16.6 + b, z * 2.6); hand = S + V(1.0 + st * 5.0 * (z > 0) + sw * z * .8, -9.4 + st * 6.0 * (z > 0), z * .8); el = lerp(S, hand, .5) + V(-.9, 0, z * .9)
        arm = m.chain([S, el, hand], [1.0, .8, .7], 'body', paint=[rope])
        for k in (-1, 0, 1): m.limb(hand, hand + V(.5 + k * .3, -1.8, k * .7), .4, .08, 'belly', arm)
    for dy, r_ in ((0, 1.7), (-1.6, 1.3)): m.ell(V(1.0 + hx * .5, 17.2 + dy + b, -3.2 - r_ * .3), (r_, .5, r_), 'acc', part=torso)      # brackets on one shoulder
    H = V(2.2 + hx, 19.6 + b, 0); m.ball(H + V(0, -.6, 0), 1.9, 'belly', part=torso)                                # the shadowed face under the cap
    for z in (-1, 1): q, n = m.on(H + V(0, -.6, 0), 1.9, (.85, -.05, z * .5)); m.dot(q, n, '#3a2a4a', .6)
    cap = m.ell(H + V(.6, .9, 0), (5.0, 1.5, 4.6), 'acc', euler(0, -14, 0), cut=None); m.ell(H + V(.7, .2, 0), (4.4, .7, 4.0), 'pat', euler(0, -14, 0), part=cap)
    crest(m, p, [(-2.0, 21.4 + b, 0)], .9)


@creature('puff_moth')
def puff_moth(m, p):
    """PUFF MOTH - a moth like a ball of down.
    Reference: an insect, on the wing. A very round, fluffy body: a small head, a round thorax and a short round abdomen, all
    downy. Two short feathery antennae. SIX thin legs tucked under the thorax. FOUR wings, all rooted on TOP of the thorax: a
    broad rounded forewing each side reaching out to the side, and a smaller rounded hindwing each side behind it reaching out and
    back. The wings are held raised in a shallow V and beat up and down; each has a pale green band across it. Cream-white.
    Four wings, six legs, two antennae."""
    fl = math.sin(p.t * TAU) if p.t is not None else .2; y0 = 8.0 + fl * -.5; hx = p.lunge * 1.8 - (.8 if p.hurt else 0); up = -.6 + fl * 3.4 - p.lunge * 1.4
    m.ball((-2.6 + hx * .5, y0 - .5, 0), 2.6, 'body', paint=marks(p, every=2.0)); th = m.ball((.6 + hx * .7, y0, 0), 2.7, 'body'); m.ball((-.9 + hx * .6, y0 + 1.4, 0), 2.0, 'acc', part=th)      # downy abdomen, thorax, and a ruff
    C = V(3.0 + hx, y0 + .2, 0); head = m.ball(C, 1.7, 'body')
    for z in (-1, 1):
        m.eye(*m.on(C, 1.7, (.55, .2, z * .8)), .62, 'round')
        ant = m.chain([C + V(.4, 1.3, z * .6), C + V(1.4, 3.0, z * 1.7), C + V(2.6, 3.4, z * 2.5)], [.22, .18, .12], 'pat')
        for k in range(3): q = lerp(C + V(.9, 2.0, z * 1.1), C + V(2.5, 3.3, z * 2.4), k / 2.0); m.limb(q, q + V(-.4, .8, z * .3), .12, .05, 'pat', ant)
        for i in range(3): a_ = V(1.6 - i * .9 + hx * .7, y0 - 2.0, z * 1.2); m.chain([a_, a_ + V(.4, -1.2, z * .8), a_ + V(.1, -2.2, z * .6)], [.2, .16, .1], 'feat')
        root = V(1.0 + hx * .7, y0 + 2.2, z * 1.1)
        fw = wing(m, root, root + V(-.6, up + 1.8, z * 8.4), 7.4, 'body', face=(0, 1, z * -.35), thick=.3, belly_at=.55)        # forewing: rooted on the thorax, out to the side
        wing(m, root + V(-.4, (up + 1.8) * .5, z * 4.2), root + V(-1.0, (up + 1.8) * .7, z * 6.2), 5.2, 'belly', face=(0, 1, z * -.35), thick=.34, part=fw)      # its band
        wing(m, root + V(-1.0, -.2, 0), root + V(-4.6, up * .8 + .4, z * 5.8), 5.4, 'acc', face=(0, 1, z * -.35), thick=.26)       # hindwing: out and back
    crest(m, p, [(-1.0, y0 + 3.0, 0)], .6)


@creature('rot_toad')
def rot_toad(m, p):
    """VEIL TOAD - a cave toad that wears a veil.
    Reference: a toad in every part: squat and wide with no neck, a very wide mouth, two eyes that bulge from the top of the head,
    a throat sac, short fore legs with the elbows out, big hind legs folded beside the body with a long foot forward. Its warts
    glow. What sets it apart: a lacy VEIL, a ring of pale scalloped skirt that hangs all the way round its body at the widest
    point, and TWO small mushrooms growing on its back, rooted there. Four legs, two eyes, no tail."""
    bog_toad(m, p)
    b = p.bob * .4; up = max(0.0, p.lunge) * 2.4
    for k in range(14):                                                                                          # the veil: a scalloped skirt right round it
        a = k * TAU / 14; x = -.8 + math.cos(a) * 5.9; z = math.sin(a) * 5.3
        if x < 3.0: m.ell((x, 3.6 + b + up, z), (1.0, 1.5, 1.0), 'belly')
    for dx, dz, h, r_ in ((-2.4, 1.2, 2.2, 1.5), (-.4, -1.6, 1.6, 1.2)):
        base = V(-.8 + dx, 8.4 + b + up, dz); st = m.limb(base, base + V(0, h, 0), .45, .38, 'belly'); _cap(m, base + V(0, h + .2, 0), r_, r_ * .8, 'feat', part=st)


@creature('stalker_spider')
def stalker_spider(m, p):
    """GILL SPIDER - a hunting spider that hides under mushroom caps.
    Reference: a spider, so TWO body parts: a small front part that carries the head and ALL the legs, and a large round abdomen
    behind it. EIGHT legs, four each side, every one joined to the front part, none to the abdomen: each rises to a high knee
    and comes down to the ground, the front pair reaching forward, the back pair reaching back. Two large eyes in front with
    two small ones outside them. Two fangs pointing down. The abdomen is shaped and coloured like a mushroom cap: domed, teal,
    with pale lines like gills round its lower half. Eight legs, two body parts, four eyes showing."""
    b = p.bob * .4 + .6; hx = p.lunge * 2.0; lp = max(0.0, p.lunge)
    ab = m.ell((-4.4, 6.2 + b, 0), (4.8, 4.2, 4.6), 'feat', euler(0, -8, 0), paint=[where(lambda Q, N: (N[:, 1] < .1) & (np.mod(np.arctan2(Q[:, 2], Q[:, 0] + 4.4) + 7, .42) < .1), 'pat'), spots('pat', every=2.4, size=.3, top=.3, seed=3)] + marks(p, every=2.6))
    C = V(1.4 + hx, 5.0 + b, 0); ct = m.ell(C, (3.0, 2.3, 2.8), 'body')
    for z in (-1, 1):
        q, n = m.on(C, (3.0, 2.3, 2.8), (.95, .25, z * .26)); m.dot(q, n, m.pal['pat'], .7); m.eye(q, n, .4, 'plain'); q2, n2 = m.on(C, (3.0, 2.3, 2.8), (.85, .3, z * .62)); m.dot(q2, n2, m.pal['pat'], .4)
        m.limb(C + V(2.6, -.8, z * .7), C + V(2.9, -2.6, z * .6), .5, .12, 'acc', ct)                               # fang
        for i, (ax, dx) in enumerate(((1.8, 5.6), (.8, 2.4), (-.2, -2.0), (-1.2, -5.8))):                           # four legs a side, all from the front part
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), 1.2, 1.0)
            a_ = C + V(ax, -.2, z * 2.2); f = V(C[0] + ax + dx + sx - hx * .6, sy, z * (7.6 + (i in (1, 2)) * 1.6)); k = lerp(a_, f, .45) + V(0, 6.4 + lp * 1.0, z * 1.4)
            m.chain([a_, k, f], [.6, .46, .2], 'body')
    crest(m, p, [(-6, 10.6 + b, 0), (-3, 10.8 + b, 0)], .8)


@creature('shelf_tortoise')
def shelf_tortoise(m, p):
    """SHELF TORTOISE - a great tortoise whose shell is a mossy log with a grove of bracket fungus on it.
    Reference: a tortoise in every part: a high domed shell, flat underneath, with a rim; FOUR thick straight legs at its
    corners, flat-footed with blunt claws; a blunt head on a wrinkled neck; a short pointed tail. The shell is brown and furrowed
    like BARK, the furrows running from front to back, with a cap of green moss on top. Shelves of BRACKET FUNGUS jut out
    sideways from the shell in tiers, three on each flank, like steps: half-round red plates with a pale rim and a pale
    underside, each rooted in the shell. Four legs, one tail."""
    b = p.bob * .3; hx = p.lunge * 3.2 - (4.0 if p.hurt else 0)
    bark = where(lambda Q, N: (np.mod(np.arctan2(Q[:, 1] - 4.0, Q[:, 2]) * 5.0 + np.sin(Q[:, 0] * .7) * .5 + 20, 1.0) < .24) & (N[:, 1] < .82), '#4a3a2a')
    moss = where(lambda Q, N: N[:, 1] > .82 + np.sin(Q[:, 0] * 1.3) * .05, 'body')
    sh = m.ell((0, 6.6 + b, 0), (10.0, 10.4, 8.4), '#7a6246', cut=(5.4 + b, None), paint=[bark, moss] + marks(p, every=4.0))
    m.ell((0, 5.4 + b, 0), (10.5, 1.3, 8.9), '#4a3a2a'); m.ell((0, 4.5 + b, 0), (8.8, 1.5, 7.2), 'belly')
    for z in (-1, 1):
        for (x, ph) in ((6.2, 0 if z > 0 else .5), (-6.2, .5 if z > 0 else 0)):
            sx, sy = p.step(ph, 1.6, 1.0); f = V(x + sx, sy, z * 5.6)
            lg = m.limb((x, 5.0 + b, z * 5.2), f + V(0, 1.7, 0), 2.3, 2.0, 'body'); m.ell(f + V(.4, 1.2, 0), (2.4, 1.2, 2.1), 'body', part=lg)
            if p.lod:
                for i in range(3): m.ball(f + V(2.4, .6, (i - 1) * 1.1), .42, 'acc', part=lg)
        for (x, y, r_) in ((4.4, 9.4, 3.3), (-.2, 12.6, 3.0), (-4.6, 9.0, 3.4)):                                       # three brackets a side, in steps
            zz = 8.4 * math.sqrt(max(.1, 1 - (x / 10.0) ** 2 - ((y - 6.6) / 10.4) ** 2))
            br = m.ell((x, y + b, z * (zz + r_ * .45)), (r_, .75, r_ * .95), 'feat', part=sh); m.ell((x, y + b - .35, z * (zz + r_ * .5)), (r_ * 1.04, .5, r_ * .98), 'acc', part=br)
    N0 = V(8.4, 6.0 + b, 0); H = V(13.6 + hx, 8.6 + b, 0)
    m.chain([N0, lerp(N0, H, .55) + V(0, .2, 0), H + V(-1.2, -.3, 0)], [2.2, 1.9, 1.8], 'body', paint=[where(lambda Q, N: np.mod(Q[:, 0], 1.3) < .3, 'dark')])
    head = m.ell(H, (2.5, 2.0, 2.1), 'body')
    for z in (-1, 1): m.eye(*m.on(H, (2.5, 2.0, 2.1), (.45, .4, z)), .45, 'dot')
    m.line(H + V(2.4, -.5, .5), H + V(.6, -.8, 1.7), (.2, -.4, 1)); m.line(H + V(2.4, -.5, -.5), H + V(.6, -.8, -1.7), (.2, -.4, -1))
    m.limb((-9.4, 5.0 + b, 0), (-11.8, 3.6 + b, 0), 1.0, .3, 'body')
    for (x, z, h, r_) in ((-2.0, 1.2, 2.4, 1.6), (1.6, -1.4, 1.6, 1.2)):                                             # two small mushrooms in the moss
        q = V(x, 16.6 + b - (x * x + z * z) * .05, z); st = m.limb(q, q + V(0, h, 0), .5, .4, 'acc', sh); _cap(m, q + V(0, h + .2, 0), r_, r_ * .8, 'feat', part=st, under='acc')
    crest(m, p, [(-5, 15.2 + b, 0), (4.5, 15.4 + b, 0)], 1.0)


@creature('elder_morel')
def elder_morel(m, p):
    """ELDER MOREL - an ancient morel, taller than a man.
    Reference: a great mushroom that walks. A thick pale STEM, wrinkled, that splits at the bottom into FOUR stubby root-feet it
    shuffles on. The stem carries the face: two glowing round eyes and a dark hollow of a mouth below them. TWO long thin arms
    of root hang from the stem at the shoulders, each ending in three rootlets. On top, a tall CAP, half the creature's height,
    cone-shaped and blunt, violet, and pitted all over like honeycomb with glowing pits. A few small mushrooms grow at its foot,
    rooted to it. Two arms, four root-feet, one tall cap."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; st = max(0.0, p.lunge); hx = p.lunge * 1.6 - (1.0 if p.hurt else 0); glow = m.pal.get('eye') or m.pal['acc']
    wr = where(lambda Q, N: np.mod(Q[:, 1] * 1.1 + np.sin(Q[:, 2] * 1.3) * .6, 2.2) < .3, 'dark')
    m.floor = 0.0
    stem = m.chain([V(0, 2.6, 0), V(.3 + hx * .3, 8.0 + b, 0), V(.8 + hx * .6, 14.0 + b, 0)], [5.6, 4.8, 4.6], 'belly', paint=[wr])
    for k in range(4):
        a = k * TAU / 4 + .78; sx, sy = p.step((k % 2) * .5, 1.0, .8); f = V(math.cos(a) * 6.6 + sx, sy, math.sin(a) * 5.8)
        m.chain([V(math.cos(a) * 2.2, 2.8, math.sin(a) * 2.0), f + V(0, 1.0, 0), f + V(math.cos(a) * 2.0, .3, math.sin(a) * 1.8)], [2.2, 1.6, .5], 'belly', part=stem)      # a root-foot
    for z in (-1, 1):
        S = V(.8 + hx * .5, 12.6 + b, z * 4.4); hand = S + V(2.4 + st * 6.0 * (z > 0), -9.0 + st * 6.0 * (z > 0) + sw * z * .6, z * 3.4); el = lerp(S, hand, .5) + V(-.4, .6, z * 2.2)
        arm = m.chain([S, el, hand], [1.6, 1.3, 1.1], 'belly', paint=[wr])
        for k in (-1, 0, 1): m.limb(hand, hand + V(.8 + k * .4, -2.6, k * 1.1), .7, .12, 'belly', arm)
        q, n = m.on(V(.45 + hx * .4, 9.4 + b, 0), 4.85, (.9, .2, z * .42)); m.dot(q, n, '#2a1c34', 1.25); m.dot(q, n, glow, .8)      # glowing eye
    q, n = m.on(V(.35 + hx * .3, 6.4 + b, 0), 5.0, (1, -.05, 0)); m.dot(q, n, '#2a1c34', 1.3)                         # the hollow mouth
    C = V(1.2 + hx * .8, 16.4 + b, 0)
    def _pit(Q, N):                                                                                           # honeycomb: round pits in staggered rows
        v = (Q[:, 1] - 16.4) / 2.3; row = np.floor(v); u = np.arctan2(Q[:, 2], Q[:, 0] - 1.2 - hx * .8) * 2.4 + row * .5
        return ((np.mod(u, 1.0) - .5) ** 2 + (np.mod(v, 1.0) - .5) ** 2 < .115) & (Q[:, 1] > 16.0 + b)
    m.chain([C, C + V(0, 3.4, 0), C + V(-.2, 8.0, 0), C + V(-.6, 12.6, 0), C + V(-.8, 15.4, 0)], [4.4, 7.0, 6.4, 4.4, 1.8], 'body', paint=[where(_pit, 'pat')] + marks(p, every=3.0))      # the tall cap
    for dx, dz, h, r_ in ((5.6, 3.0, 2.0, 1.4), (-5.2, -3.2, 2.6, 1.6)):
        base = V(dx, 1.2, dz); s2 = m.limb(base, base + V(0, h, 0), .5, .42, 'belly', stem); _cap(m, base + V(0, h + .2, 0), r_, r_ * .8, 'body', part=s2)
    crest(m, p, [C + V(-6.2, 6.0, 0), C + V(-4.6, 10.4, 0)], 1.1)
