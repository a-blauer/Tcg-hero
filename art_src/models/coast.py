"""Saltwind Shore: the coast island's creatures."""
import math
from sculpt import *
from . import creature


@creature('tide_crab')
def tide_crab(m, p):
    """TIDE CRAB - a shore crab.
    Reference: a wide, flat, rounded shell, wider than it is long, with a pale underside. TWO eyes on short stalks at the front
    edge. TWO claws held out in front, the same size. EIGHT walking legs, four each side, coming out from under the sides of the
    shell, each rising to a knee and coming down to a pointed foot. It walks sideways. Orange-red. Two claws, eight legs, two eyes."""
    b = p.bob * .3; st = max(0.0, p.lunge) * 3.0; rr = max(0.0, -p.lunge) * 1.4; C = V(p.lunge * .5, 4.2 + b, 0)
    sh = m.ell(C, (4.8, 2.9, 6.6), 'body', paint=[where(lambda Q, N: N[:, 1] < -.2, 'belly'), where(lambda Q, N: (N[:, 1] > .5) & (np.mod(np.abs(Q[:, 2]) + 20, 2.4) < .3), 'pat')] + marks(p, every=2.6))
    for z in (-1, 1):
        e = C + V(4.3, 2.1, z * 1.5); m.limb(C + V(3.8, .8, z * 1.4), e, .45, .36, 'body', sh); m.ball(e + V(.1, .5, 0), .7, 'belly', part=sh); m.eye(*m.on(e + V(.1, .5, 0), .7, (.8, .1, z * .4)), .48, 'dot')
        for i, a in enumerate((58, 84, 108, 134)):
            sx, sy = p.step((i % 2) * .5 + (0 if z > 0 else .5), .9, .8); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = C + V(2.2 - i * 1.3, -1.0, z * 5.0); f = V(at[0] + ca * 4.8, sy, z * (5.0 + sa * 5.2) + sx * .6); k = V(at[0] + ca * 2.3, 5.8 + b, z * (5.0 + sa * 2.5))
            m.chain([at, k, f], [.66, .52, .2], 'acc')
        s0 = C + V(3.2, -.3, z * 4.0); el = C + V(5.8, 1.1 + rr, z * 5.6); wr = C + V(7.8 + st * .5, .9 + rr, z * 4.0)
        arm = m.chain([s0, el, wr], [.9, .8, .9], 'body'); m.ell(wr + V(1.6, .2, z * -.2), (2.2, 1.5, 1.3), 'body', part=arm)
        m.limb(wr + V(2.8, .8, 0), wr + V(5.4, .5, z * -.4), .66, .16, 'belly', arm); m.limb(wr + V(2.8, -.6, 0), wr + V(5.2, -.3 - (.6 if p.lunge > .3 else 0), z * -.4), .54, .14, 'belly', arm)
    crest(m, p, [C + V(-1.5, 3.0, 0), C + V(1.5, 3.0, 0)], .7)


@creature('salt_gull')
def salt_gull(m, p):
    """SALT GULL - a seagull.
    Reference: a stout white seabird, standing. A plump body held nearly level, a short thick neck and a round head. A strong
    yellow bill, hooked at the tip, with a red spot. TWO grey wings folded along the body from the shoulder back past the tail,
    their long tips BLACK and crossed over the tail. TWO short yellow legs under the middle of the body, with webbed feet. A short
    white tail under the wing tips. Pale eyes. Two legs, two wings."""
    b = p.bob * .5; pk = max(0.0, p.lunge); hx = p.lunge * 1.6 - (.8 if p.hurt else 0) + pk * 1.6; hy = -pk * 2.4
    body = m.ell((-.4, 6.6 + b, 0), (5.4, 3.3, 3.2), 'body', euler(0, 8, 0), paint=marks(p, every=2.4))
    m.ell((2.6, 6.2 + b, 0), (3.0, 3.1, 3.0), 'body', part=body)
    wing(m, (-4.4, 6.6 + b, 0), (-7.6, 6.0 + b, 0), 2.4, 'belly', face=(0, 1, 0), thick=.5)                         # tail
    for z in (-1, 1):
        wing(m, (2.4, 8.3 + b, z * 2.9), (-6.4, 6.6 + b, z * 3.1), 4.0, 'feat', face=(0, 0, z), thick=.7, belly_at=.5)      # wing, folded: shoulder back along the flank
        wing(m, (-4.2, 7.2 + b, z * 2.9), (-9.6, 7.0 + b, z * 1.4), 1.8, 'pat', face=(0, 0, z), thick=.45)          # its long black tip, past the tail
        sx, sy = p.step(0 if z > 0 else .5, 1.3, 1.2); f = V(.4 + sx, sy, z * 1.4)
        leg = m.limb((.1, 4.0 + b, z * 1.4), f + V(-.1, .6, 0), .5, .4, 'acc'); m.ell(f + V(.9, .32, 0), (1.6, .36, 1.2), 'acc', part=leg)      # webbed foot
    N = V(5.0 + hx, 10.8 + b + hy, 0)
    m.limb((3.2, 7.6 + b, 0), N + V(-.4, -.8, 0), 2.2, 1.8, 'body', part=body)
    head = m.ball(N, 2.1, 'body')
    bk = m.limb(N + V(1.5, -.2, 0), N + V(4.4, -.6, 0), .9, .6, 'acc', head); m.limb(N + V(4.2, -.5, 0), N + V(4.8, -1.3, 0), .56, .2, 'acc', bk); m.dot(N + V(3.6, -1.1, 0), (0, -1, 0), '#d03a2a', .3)      # the hooked bill
    for z in (-1, 1): m.dot(N + V(3.7, -.9, z * .5), (.2, -.3, z), '#d03a2a', .0); m.eye(*m.on(N, 2.1, (.5, .22, z)), .42, 'dot')
    crest(m, p, [(-3, 10.2 + b, 0), (-.5, 10.4 + b, 0)], .7)


@creature('shore_seal')
def shore_seal(m, p):
    """SHORE SEAL - a harbour seal, hauled out.
    Reference: a smooth, plump, torpedo-shaped body lying on its belly, thickest at the chest and tapering to the tail; head and
    tail both lifted a little, like a banana. A small round head with no outer ears, a short whiskered muzzle and very large dark
    eyes. TWO short fore flippers at the sides of the chest, pressed to the ground. TWO hind flippers together at the tail, pointing
    back. No tusks. Grey with darker spots, pale underneath. Two fore flippers, two hind flippers."""
    b = p.bob * .4; ch = p.lunge; rear = max(0.0, ch) * 2.2; hx = ch * 1.8 - (1.0 if p.hurt else 0)
    P = [belly(below=-.25), spots('pat', every=2.4, size=.36, top=.1)] + marks(p, every=3.0, x0=-5, x1=2)
    chest = m.ell((2.6, 4.9 + b + rear * .5, 0), (5.2, 4.3, 4.3), 'body', euler(0, 14, 0), paint=P)
    m.ell((-2.8, 3.9 + b, 0), (6.0, 3.7, 4.2), 'body', euler(0, 4, 0), part=chest, paint=P)
    m.ell((-8.2, 3.3 + b * .5, 0), (4.0, 2.4, 2.9), 'body', euler(0, -12, 0), part=chest, paint=P)                   # tapering, tail lifted
    for z in (-1, 1):
        wing(m, (-10.6, 3.2, z * .9), (-15.0, 3.8, z * 2.2), 2.8, 'pat', face=(0, 1, 0), thick=.55)                  # hind flipper, pointing back
        sx, sy = p.step(0 if z > 0 else .5, 1.0, .6)
        wing(m, (3.2, 2.6 + b * .5, z * 3.6), (5.6 + sx, .6 + sy, z * 6.6), 3.0, 'pat', face=(0, 1, 0), thick=.6)     # fore flipper, pressed to the ground
    H = V(7.6 + hx, 8.6 + b + rear, 0); HR = (3.0, 2.8, 2.9)
    m.limb((4.6, 6.2 + b + rear * .6, 0), H + V(-1.0, -.8, 0), 3.6, 2.9, 'body', part=chest, paint=P[:1])
    head = m.ell(H, HR, 'body', paint=P[1:])
    m.ell(H + V(2.4, -.9, 0), (1.6, 1.3, 1.9), 'belly', part=head); m.dot(H + V(3.9, -.5, 0), (1, .2, 0), '#2a2a32', .34)
    for z in (-1, 1):
        m.eye(*m.on(H, HR, (.62, .2, z * .72)), .8, 'big')
        if p.lod:
            for dy in (-.3, .3): m.limb(H + V(3.2, -1.1, z * 1.3), H + V(3.4, -1.3 + dy * 1.4, z * 3.6), .06, .04, 'acc')
    crest(m, p, [(-4, 7.6 + b, 0), (-1, 8.2 + b, 0), (2, 9.2 + b, 0)], 1.0)


@creature('reef_jelly')
def reef_jelly(m, p):
    """REEF JELLY - a stinging jellyfish of the shallows.
    Reference: a tall, rounded BELL, like a thimble, pink and spotted, hanging in the air. Its rim is scalloped. From under the
    middle of the bell hang FOUR long frilly ribbons, and from the rim hang EIGHT thin tentacles, longer than the bell is tall,
    evenly spaced, that trail and sway; every one is rooted in the bell. Two small eyes on the front of the bell. No lantern
    inside. No legs."""
    fl = math.sin(p.t * TAU) if p.t is not None else 0.0; pulse = 1.0 + fl * .08 + max(0.0, p.lunge) * .14; hx = p.lunge * 1.8 - (.8 if p.hurt else 0)
    C = V(hx, 13.4 + fl * .6 + p.bob * .4, 0); rx = 4.4 * pulse; ry = 5.2 / pulse
    bell = m.ell(C, (rx, ry, rx), 'body', cut=(C[1] - ry * .35, None), paint=[where(lambda Q, N: N[:, 1] > .8, 'belly'), spots('feat', every=2.0, size=.34, top=-.3, seed=7)] + marks(p, every=2.4))
    for k in range(10): a = k * TAU / 10; m.ball(C + V(math.cos(a) * rx * .9, -ry * .37, math.sin(a) * rx * .9), .9, 'belly', part=bell)      # the scalloped rim
    for k in range(4):
        a = k * TAU / 4 + .78; r0 = C + V(math.cos(a) * 1.3, -ry * .4, math.sin(a) * 1.3)
        m.chain([r0, r0 + V(fl * .3, -3.0, 0), r0 + V(-fl * .4, -6.0, 0), r0 + V(fl * .3, -8.6, 0)], [1.1, .95, .8, .35], 'belly', part=bell)      # frilly ribbons from the middle
    for k in range(8):
        a = k * TAU / 8 + .39; r0 = C + V(math.cos(a) * rx * .84, -ry * .4, math.sin(a) * rx * .84); sw = math.sin(p.t * TAU + k * .9) * .9 if p.t is not None else math.sin(k * 1.7) * .4
        m.chain([r0, r0 + V(sw * .4 - .3, -3.6, 0), r0 + V(sw - .9, -7.2, sw * .3), r0 + V(sw * .5 - 1.6, -10.6, 0)], [.42, .34, .26, .1], 'pat', part=bell)
    for z in (-1, 1): m.eye(*m.on(C, (rx, ry, rx), (.88, .02, z * .5)), .56, 'big')
    crest(m, p, [C + V(0, ry + .2, 0)], .8)


@creature('tidepool_snail')
def tidepool_snail(m, p):
    """TIDEPOOL SNAIL - a big sea snail.
    Reference: a soft flat FOOT that lies along the ground, longer than the shell, tapering to a point behind. At the front the
    foot rises into a head that carries TWO long eye-stalks, each with an eye at its tip, and two short feelers below them. On its
    back it carries ONE spiral SHELL, coiled like a whelk: a big round whorl with a smaller one on its side at the centre of the
    spiral, the opening facing down and forward. The shell is banded teal. No legs. One shell, two eye-stalks."""
    b = p.bob * .3; st = p.lunge; rt = 1.0 - max(0.0, -st) * .5 - (.5 if p.hurt else 0); sl = math.sin(p.t * TAU) * .4 if p.t is not None else 0.0
    foot = m.ell((0 + sl, 1.5, 0), (8.6 + sl, 1.6, 3.6), 'body', paint=[belly(below=-.1)] + marks(p, every=3.0)); m.limb((-6.0, 1.3, 0), (-11.0, .7, 0), 1.6, .3, 'body', foot)
    H = V(7.2 + st * 1.6 + sl, 3.6 + b, 0); m.limb((5.0, 2.0, 0), H, 2.3, 1.9, 'body', foot); head = m.ball(H, 2.0, 'body', part=foot)
    for z in (-1, 1):
        tip = H + V(1.4 * rt, 5.2 * rt + .6, z * (1.2 + rt * .9)); m.limb(H + V(.4, 1.2, z * .9), tip, .55, .4, 'body', foot); m.ball(tip, .8, 'belly', part=foot); m.eye(*m.on(tip, .8, (.7, .3, z * .4)), .5, 'dot')      # eye on its stalk
        m.limb(H + V(1.5, -.4, z * .8), H + V(3.0 * rt + .4, -.9, z * 1.3), .36, .16, 'body', foot)                  # short feeler
    S = V(-1.6, 7.6 + b, 0)
    spiral = where(lambda Q, N, c=S: np.mod(np.sqrt((Q[:, 0] - c[0]) ** 2 + (Q[:, 1] - c[1]) ** 2) * 1.0 - np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]) * .45 + 20, 2.2) < .5, 'pat')
    sh = m.ell(S, (6.0, 5.8, 4.6), 'feat', paint=[spiral])                                                        # the great whorl
    for z in (-1, 1): m.ell(S + V(-.4, .3, z * 3.6), (3.2, 3.1, 2.0), 'feat', part=sh, paint=[spiral]); m.ball(S + V(-.5, .4, z * 5.3), 1.1, 'acc', part=sh)      # the centre of the spiral, on each side
    m.ell(S + V(4.2, -3.6, 0), (2.4, 1.8, 3.4), 'belly', part=sh)                                                  # the lip of the opening
    crest(m, p, [S + V(-2, 6.0, 0), S + V(1, 6.0, 0)], .9)


@creature('surf_otter')
def surf_otter(m, p):
    """SURF OTTER - a sea otter ashore.
    Reference: a long, supple body like a thick sausage, the back arched a little, on FOUR short legs with webbed paws. A thick
    tail, about half the body's length, tapering from a broad root. A short neck and a round head, flattened on top, with a broad
    pale muzzle, a dark button nose, long whiskers and two very small round ears set low. The whole face, throat and chest are
    pale; the rest is dark brown. Four legs, one tail, two ears."""
    b = p.bob * .5; hx = p.lunge * 2.0 - (1.0 if p.hurt else 0); hy = -max(0.0, p.lunge) * .8; sw = math.sin(p.t * TAU) if p.t is not None else 0.0
    P = [belly(below=-.3)] + marks(p, every=2.6, x0=-4, x1=3)
    body = m.ell((0, 5.6 + b, 0), (7.2, 3.1, 3.0), 'body', paint=P)
    m.ell((4.2, 5.4 + b, 0), (3.4, 3.1, 3.0), 'body', part=body, paint=[belly(below=-.1, front=5.6)]); m.ell((-4.6, 5.9 + b, 0), (3.6, 3.3, 3.1), 'body', part=body, paint=P)
    m.chain([V(-7.4, 5.4 + b, 0), V(-11.0, 3.8, sw * .8), V(-14.6, 2.6, sw * 1.4)], [2.2, 1.5, .4], 'body', part=body)      # the thick tail
    for z in (-1, 1):
        hindleg(m, p, (-4.8, 4.6 + b, z * 2.2), (-4.9, 0, z * 2.5), 1.15, 'body', .5 if z > 0 else 0, stride=1.5, lift=1.0, foot_r=1.3, thigh=1.6, toes=3)
        foreleg(m, p, (4.2, 4.2 + b, z * 2.1), (4.7, 0, z * 2.4), 1.1, 'body', 0 if z > 0 else .5, stride=1.5, lift=1.0, foot_r=1.25, toes=3)
    H = V(8.4 + hx, 8.6 + b + hy, 0); HR = (3.0, 2.5, 2.9)
    m.limb((5.6, 6.6 + b, 0), H + V(-1.2, -.8, 0), 2.8, 2.5, 'body', part=body, paint=[belly(below=-.1)])
    head = m.ell(H, HR, 'body', paint=[where(lambda Q, N: (N[:, 0] > .25), 'belly')])                             # the pale face
    m.ell(H + V(2.3, -.8, 0), (1.6, 1.3, 2.0), 'belly', part=head); m.ball(H + V(3.6, -.3, 0), .55, 'hoof', part=head)
    for z in (-1, 1):
        m.ball(H + V(-.9, 1.5, z * 2.5), .8, 'body', part=head)                                                   # small round ear, set low
        m.eye(*m.on(H, HR, (.75, .25, z * .6)), .5, 'dot')
        if p.lod:
            for dy in (-.3, .3): m.limb(H + V(3.0, -1.0, z * 1.4), H + V(3.2, -1.2 + dy * 1.5, z * 3.8), .06, .04, 'acc')
    m.line(H + V(3.6, -1.2, .4), H + V(2.8, -1.6, 1.0), (.5, -.3, 1)); m.line(H + V(3.6, -1.2, -.4), H + V(2.8, -1.6, -1.0), (.5, -.3, -1))
    crest(m, p, [(-4, 9.4 + b, 0), (-1, 9.2 + b, 0), (2, 8.8 + b, 0)], .9)


@creature('sea_serpent')
def sea_serpent(m, p):
    """SEA SERPENT - the great serpent of the bay.
    Reference: no limbs. A very long, thick body. The hind part lies in a heavy coil on the ground; the front part rears up from
    the coil in a tall curve and carries the head high and forward. A long head with a long jaw, fangs, and eyes to the sides.
    Behind the head, on each side, a webbed FIN like an ear, rooted at the back of the jaw and fanning out and back. A tall webbed
    FIN-SAIL runs down the back of the raised neck, rooted along the spine. Two long whiskers at the snout. Deep blue above, pale
    plated belly; the fins are gold. The tail ends in a fluke. No legs, two ear-fins, one sail."""
    sway = math.sin(p.t * TAU) * 1.2 if p.t is not None else 0.0; b = p.bob * .5; st = p.lunge
    plates = where(lambda Q, N: (N[:, 0] > .35) & (np.mod(Q[:, 1] + 40, 1.7) < .3), 'dark')
    P = [belly(below=-.35), stripes('pat', every=3.0, width=.9, top=.3)] + marks(p, every=2.6)
    pts = []; rr = []
    for i in range(24):
        u = i / 23.0; a = math.radians(200 + u * 600); R = 9.4 - u * 4.6; pts.append(V(-3.0 + math.cos(a) * R, 2.4 + u * 2.4, math.sin(a) * R * .8)); rr.append(.5 + min(1.0, u * 3.0) * 2.2)
    body = m.chain(pts, rr, 'body', paint=P); wing(m, pts[0], pts[0] + V(4.0, .2, 2.0), 3.4, 'feat', face=(0, 1, 0), thick=.4, part=body)      # the fluke at the tail's end
    top = V(5.6 + st * 5.0 + sway * .3, 24.0 + b - max(0.0, st) * 5.0, sway)
    neck = [pts[-1], V(-2.6, 9.6, sway * .2), V(-1.6 + st * 1.4, 16.6 + b, sway * .6), V(1.6 + st * 3.0, 21.6 + b - max(0.0, st) * 2.6, sway * .9), top]
    m.chain(neck, [2.7, 2.6, 2.4, 2.1, 1.9], 'body', part=body, paint=[where(lambda Q, N: N[:, 0] > .3, 'belly'), plates] + P[1:])
    for i in range(3):                                                                                           # the sail down the back of the neck
        for t in (.2, .7): q = lerp(neck[i + 1], neck[i + 2], t) if i < 3 else top; wing(m, q + V(-1.6, 0, 0), q + V(-5.6 + i * .6, 1.6 + i * .5, 0), 3.2, 'feat', face=(0, 0, 1), thick=.3, part=body)
    H = top + V(2.2, .6, 0); HR = (3.4, 2.1, 2.4); head = m.ell(H, HR, 'body', paint=[belly(below=-.35)])
    op = euler(0, -max(0.0, st) * 24, 0)
    m.limb(H + V(1.6, .1, 0), H + V(6.6, -.5, 0), 2.0, 1.2, 'body', part=head); m.limb(H + V(1.2, -1.4, 0), H + op @ V(6.0, -1.9, 0), 1.3, .8, 'belly', part=head)      # the long jaws
    for z in (-1, 1):
        wing(m, H + V(-1.6, .2, z * 2.0), H + V(-5.6, 2.6, z * 5.4), 4.2, 'feat', face=(.5, 0, z), thick=.3, part=head)     # ear-fin: from the back of the jaw, out and back
        m.eye(*m.on(H, HR, (.4, .4, z * .9)), .6, 'slit')
        m.limb(H + V(5.2, -1.2, z * .9), H + V(5.2, -2.6, z * .9), .34, .06, 'acc', head)                            # fang
        m.chain([H + V(6.4, -.2, z * .8), H + V(8.6, .6, z * 2.2), H + V(9.6, -.8, z * 3.0)], [.22, .16, .08], 'feat', part=head)      # whisker
    crest(m, p, [(-3.0, 14.0 + b, 0), (-3.4, 11.0 + b, 0)], .9)


@creature('harbor_pelican')
def harbor_pelican(m, p):
    """HARBOR PELICAN - a white pelican.
    Reference: a big, heavy-bodied white bird on TWO short thick legs with large orange webbed feet. A long neck held in an S,
    folded back so the head rests close over the breast. An enormous BILL, longer than the head and neck: straight, flat, with a
    hooked tip, and slung under its whole length a deep orange POUCH of skin. A small tuft on the back of the head. TWO broad
    wings folded along the body from the shoulder back to the tail, dark at their tips. A short tail. Two legs, two wings, one bill."""
    b = p.bob * .5; st = max(0.0, p.lunge); hx = p.lunge * 1.4 - (.8 if p.hurt else 0)
    body = m.ell((-.8, 8.4 + b, 0), (6.6, 4.6, 4.4), 'body', euler(0, 10, 0), paint=marks(p, every=2.8))
    m.ell((3.0, 7.8 + b, 0), (3.6, 4.0, 3.8), 'body', part=body)
    wing(m, (-5.6, 8.4 + b, 0), (-9.4, 7.2 + b, 0), 3.0, 'belly', face=(0, 1, 0), thick=.5)
    for z in (-1, 1):
        wing(m, (2.6, 11.0 + b, z * 4.0), (-7.6, 7.8 + b, z * 4.3), 6.0, 'belly', face=(0, 0, z), thick=.8, belly_at=.5)      # wing, folded: shoulder to tail
        wing(m, (-4.2, 8.6 + b, z * 4.4), (-9.0, 7.4 + b, z * 3.6), 2.6, 'pat', face=(0, 0, z), thick=.5)             # its dark tip
        sx, sy = p.step(0 if z > 0 else .5, 1.3, 1.1); f = V(.4 + sx, sy, z * 2.0)
        leg = m.limb((0, 4.6 + b, z * 2.0), f + V(-.2, .7, 0), .9, .7, 'acc'); m.ell(f + V(1.2, .4, 0), (2.3, .45, 1.8), 'acc', part=leg)
    N0 = V(3.6, 10.6 + b, 0); H = V(4.6 + hx + st * 2.4, 16.6 + b - st * 1.6, 0)
    m.chain([N0, V(5.8, 12.6 + b, 0), V(3.2 + st * 1.6, 15.0 + b, 0), H + V(-.9, -.9, 0)], [2.0, 1.6, 1.4, 1.4], 'body')      # the S of the neck
    head = m.ell(H, (2.2, 1.9, 1.9), 'body'); m.limb(H + V(-1.4, .8, 0), H + V(-3.0, 1.2, 0), .7, .12, 'body', head)      # head, and its tuft
    tipb = H + V(9.6, -3.4 + st * 1.4, 0)
    bill = m.limb(H + V(1.6, -.3, 0), tipb, 1.1, .5, 'acc', head); m.limb(tipb, tipb + V(.5, -1.0, 0), .45, .16, 'acc', bill)      # the bill, hooked at the tip
    for t, r_ in ((.2, 1.5), (.45, 2.0 + st * .8), (.7, 1.6)): q = lerp(H + V(1.6, -.3, 0), tipb, t); m.ell(q + V(-.2, -1.3 - r_ * .3, 0), (1.9, r_, 1.0), 'acc', part=bill, paint=[where(lambda Q, N: N[:, 1] < .2, '#e07a2a')])      # the pouch slung under it
    for z in (-1, 1): m.eye(*m.on(H, (2.2, 1.9, 1.9), (.5, .25, z)), .42, 'dot')
    crest(m, p, [(-4, 13.4 + b, 0), (-1, 13.6 + b, 0)], .9)
