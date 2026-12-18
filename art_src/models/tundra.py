"""Frostreach: the tundra island's creatures."""
import math
from sculpt import *
from . import creature


@creature('snow_hare')
def snow_hare(m, p):
    """SNOW HARE - an arctic hare in its winter coat.
    Reference: bigger and stockier than a rabbit, and round with fur: the body is a thick oval, highest over the hips, with a ruff of
    fur at the chest. Long hind legs ending in very large furred feet that lie flat on the snow like snowshoes; short straight forelegs.
    A broad head with a blunt muzzle; eyes large, dark, on the SIDES of the head. Two upright ears rooted close together on the crown,
    SHORTER than a rabbit's (about as long as the head is tall), each with a BLACK tip. A small round tail. White all over: only the
    ear tips, the eyes and the nose are dark. Four legs, two ears, two eyes, one tail."""
    b = p.bob * .5; hx = p.lunge * 1.6 - (1.0 if p.hurt else 0); hy = -abs(p.lunge) * .5
    P = marks(p, every=2.4, x0=-3.5, x1=2.5)
    body = m.ell((-.4, 5.7 + b, 0), (5.6, 4.3, 3.9), 'body', euler(0, -8, 0), paint=P)
    m.ell((-2.8, 6.2 + b, 0), (4.1, 4.4, 4.0), 'body', part=body, paint=P)                          # the hips: the high point of the back
    m.ell((3.2, 5.0 + b, 0), (3.2, 3.5, 3.3), 'body', part=body)                                   # the chest ruff
    m.ball((-7.0, 5.3 + b, 0), 1.7, 'belly')                                                       # tail
    for z in (-1, 1):
        hindleg(m, p, (-3.0, 5.0 + b, z * 2.9), (-1.9, 0, z * 3.1), 1.05, 'body', .5 + (.06 if z > 0 else 0), stride=1.4, lift=1.2, foot_r=1.55, thigh=2.5, toes=3)      # the snowshoe foot
        foreleg(m, p, (3.6, 4.0 + b, z * 1.8), (4.4, 0, z * 1.9), .9, 'body', 0 + (.06 if z > 0 else 0), stride=1.2, lift=1.0, foot_r=1.0, toes=3)
    H = V(6.1 + hx, 9.0 + b + hy, 0)
    m.limb((3.6, 6.8 + b, 0), H + V(-.8, -.6, 0), 2.9, 2.6, 'body', part=body)                      # neck, thick with fur
    head = m.ell(H, (3.0, 2.85, 2.8), 'body')
    m.ell(H + V(2.3, -.8, 0), (1.7, 1.45, 1.7), 'body', part=head)                                 # blunt muzzle
    for z in (-1, 1):
        m.ell(H + V(1.4, -1.0, z * 1.5), (1.4, 1.3, 1.1), 'body', part=head)                       # cheek
        root = H + V(-.8, 2.3, z * .95); tip = H + V(-1.6, 7.3, z * 1.5); R = euler(z * -16, 8, z * -6)
        ear = m.ell(lerp(root, tip, .5), (1.25, 3.0, .62), 'body', R)
        m.ell(lerp(root, tip, .42) + V(.25, 0, z * .32), (.72, 2.1, .35), 'feat', R, part=ear)     # the pale inside
        m.ell(lerp(root, tip, .93), (1.3, .85, .7), 'hoof', R, part=ear)                          # the black tip, right round the ear
        m.eye(*m.on(H, (3.0, 2.85, 2.8), (.42, .2, z)), .74, 'big')
    m.dot(H + V(4.0, -.5, 0), (1, .1, 0), '#3a3038', .3)                                           # nose
    m.line(H + V(3.6, -1.5, .5), H + V(2.7, -1.85, 1.0), (.5, -.3, 1)); m.line(H + V(3.6, -1.5, -.5), H + V(2.7, -1.85, -1.0), (.5, -.3, -1))
    if p.lod:
        for z in (-1, 1):
            for dy in (-.2, .5): m.limb(H + V(3.1, -1.0, z * 1.3), H + V(3.5, -1.3 + dy * 1.6, z * 3.5), .06, .04, 'acc')
    crest(m, p, [(-3.5, 10.4 + b, 0), (-1.2, 10.0 + b, 0), (1.2, 9.2 + b, 0)], .8)
    if p.horn > 1.25: m.limb(H + V(1.4, 2.5, 0), H + V(2.2, 4.7, 0), .5, .1, 'acc')


@creature('frost_lynx')
def frost_lynx(m, p):
    """FROST LYNX - a northern lynx.
    Reference: a medium cat built for deep snow. A short, deep body on LONG legs, the hind legs longer than the fore so the rump stands
    a little higher than the shoulder. Very large, round, furred paws. A short bobbed tail, no longer than the head, with a BLACK tip.
    A round head with a short pale muzzle and a pink nose; the eyes face forward. A ruff of long pale fur hangs from each cheek, down
    and out, like sideburns. Two triangular ears set well apart, each ending in a long thin BLACK tuft that stands straight up.
    Pale grey coat with faint darker spots, paler belly, chest and chin. Four legs, two ears, two tufts, one short tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); hy = -ch * 1.6 + (.6 if p.hurt else 0)
    P = [belly(), spots('pat', every=2.6, size=.44, top=-.1)] + marks(p, every=2.8)
    body = m.ell((0, 11.4 + b, 0), (6.6, 4.3, 3.9), 'body', euler(0, 4, 0), paint=P)                # short and deep, thick with fur
    m.ell((4.2, 11.0 + b, 0), (3.7, 4.4, 3.8), 'body', part=body, paint=[belly(front=11.4)] + P[1:])  # chest
    m.ell((-4.5, 12.2 + b, 0), (4.0, 4.6, 4.0), 'body', part=body, paint=P)                         # haunch, the high point
    tail = m.limb((-7.9, 12.8 + b, 0), (-9.7, 11.9 + b, 0), 1.15, 1.0, 'body'); m.ball((-10.2, 11.6 + b, 0), 1.1, 'hoof', part=tail)      # bobbed, black at the tip
    for z in (-1, 1):
        hindleg(m, p, (-4.9, 10.6 + b, z * 2.6), (-5.5, 0, z * 2.8), 1.45, 'body', .5 if z > 0 else 0, stride=2.2, lift=1.6, foot_r=1.9, thigh=1.9, toes=3)
        foreleg(m, p, (4.3, 9.6 + b, z * 2.4), (4.9, 0, z * 2.6), 1.45, 'body', 0 if z > 0 else .5, stride=2.2, lift=1.6, foot_r=1.9, toes=3)
    H = V(8.9 + hx, 16.2 + b + hy, 0); HR = (3.5, 3.3, 3.4)
    m.limb((5.0, 12.9 + b, 0), H + V(-1.2, -1.2, 0), 3.2, 2.9, 'body', part=body, paint=[belly(below=-.1)])          # neck
    head = m.ell(H, HR, 'body', paint=[belly(below=-.62)])
    m.ell(H + V(2.8, -1.1, 0), (1.7, 1.4, 1.8), 'belly', part=head)                                 # the short pale muzzle
    m.dot(H + V(4.45, -.7, 0), (1, .1, 0), '#d09090', .34)                                         # pink nose
    m.line(H + V(4.1, -1.7, .5), H + V(3.1, -2.2, 1.2), (.5, -.3, 1)); m.line(H + V(4.1, -1.7, -.5), H + V(3.1, -2.2, -1.2), (.5, -.3, -1))
    for z in (-1, 1):
        ruff = m.ell(H + V(-.2, -2.2, z * 2.9), (1.5, 2.4, 1.1), 'feat', euler(z * 8, 0, z * -24))      # the cheek ruff: down and out
        m.ell(H + V(-.3, -4.0, z * 3.6), (.8, .85, .6), 'pat', part=ruff)                               # its dark fringe
        root = H + V(-1.0, 2.4, z * 2.1); tip = H + V(-1.3, 5.9, z * 2.9); R = euler(z * -20, 4, z * -10)
        ear = m.limb(root + V(0, -.4, 0), tip, 1.45, .3, 'body')                                         # a triangle: broad at the root, a point at the top
        m.limb(root + V(.5, 0, z * .2), lerp(root, tip, .7) + V(.4, 0, z * .2), .8, .2, 'belly', ear)
        m.limb(tip + V(0, -.7, 0), tip + V(-.25, 2.2, z * .3), .38, .08, 'hoof', ear)                   # the black tuft, straight up from the ear tip
        m.eye(*m.on(H, HR, (.62, .2, z * .78)), .62, 'big')
    if p.lod:
        for z in (-1, 1):
            for dy in (-.3, .4): m.limb(H + V(3.6, -1.3, z * 1.5), H + V(3.8, -1.6 + dy * 1.6, z * 4.2), .06, .04, 'acc')
    crest(m, p, [(-5, 16.9 + b, 0), (-2, 16.0 + b, 0), (1, 15.6 + b, 0)], 1.0)


@creature('tusk_seal')
def tusk_seal(m, p):
    """TUSK SEAL - a walrus.
    Reference: a huge barrel of a body with no neck to speak of, thickest at the chest and tapering to the tail. It props its chest
    up on two broad FORE flippers, turned out and forward, so the back slopes down from the shoulders to the ground. Two HIND flippers
    lie flat behind it, splayed. A small rounded head with no outer ears and small eyes. The muzzle is two round bristly pads side by
    side, and from under them hang TWO long ivory tusks, pointing DOWN and a little forward, one each side, of equal length. Thick
    folded hide, grey, paler underneath. Two tusks, two fore flippers, two hind flippers, no legs."""
    b = p.bob * .4; ch = p.lunge; rear = max(0.0, ch) * 2.4; hx = ch * 1.8 - (1.0 if p.hurt else 0); hy = rear - max(0.0, -ch) * 1.5
    P = [belly(below=-.3)] + marks(p, every=3.0, x0=-6, x1=2)
    chest = m.ell((3.8, 7.6 + b + rear * .5, 0), (5.3, 5.7, 5.1), 'body', euler(0, 18, 0), paint=P)
    m.ell((-1.6, 5.7 + b, 0), (6.5, 5.1, 5.3), 'body', euler(0, 8, 0), part=chest, paint=P)                 # the barrel
    m.ell((-7.6, 3.7 + b * .5, 0), (4.7, 3.4, 4.0), 'body', euler(0, 12, 0), part=chest, paint=P)           # tapering to the tail
    for z in (-1, 1):
        wing(m, (-10.0, 2.0, z * 1.3), (-14.6, .8, z * 3.4), 3.4, 'pat', face=(0, 1, 0), thick=.65)           # hind flipper: rooted at the tail, lying back and out
        sx, sy = p.step(0 if z > 0 else .5, 1.2, .8)
        sh = V(4.4, 5.4 + b + rear * .4, z * 4.3); wrist = V(5.9 + sx, 1.3 + sy, z * 5.6)
        arm = m.limb(sh, wrist, 2.1, 1.5, 'body')                                                            # fore flipper: a short arm from the shoulder to the ground
        wing(m, wrist + V(-.8, -.2, 0), V(10.2 + sx, .7 + sy, z * 7.2), 3.8, 'pat', face=(0, 1, 0), thick=.7, part=arm)      # and the hand, flat, forward and out
    H = V(8.4 + hx, 12.4 + b + hy, 0); HR = (3.2, 3.0, 3.1)
    m.limb((5.4, 9.6 + b + rear * .6, 0), H + V(-1.0, -.9, 0), 4.3, 3.3, 'body', part=chest, paint=[belly(below=-.2)])      # the thick neck
    head = m.ell(H, HR, 'body')
    for z in (-1, 1):
        m.ell(H + V(2.6, -1.3, z * 1.2), (1.7, 1.5, 1.4), 'belly', part=head)                                # the two muzzle pads
        m.limb(H + V(2.9, -2.1, z * 1.2), H + V(3.7, -7.4, z * 1.5), .66, .24, 'acc')                        # tusk: down, a little forward
        m.eye(*m.on(H, HR, (.5, .42, z * .8)), .42, 'dot')
        if p.lod:
            for dx, dy in ((3.9, -1.0), (3.6, -1.7), (4.0, -1.6)): m.dot(H + V(dx, dy, z * 1.3), (.8, -.1, z * .6), '#5a6068', .0)
    m.dot(H + V(3.9, -.35, 0), (1, .2, 0), '#2a2a32', .34)                                                  # nose, between the pads
    m.line((6.6, 12.6 + b + rear * .8, 2.6), (7.6, 9.4 + b + rear * .7, 3.2), (.5, 0, 1)); m.line((6.6, 12.6 + b + rear * .8, -2.6), (7.6, 9.4 + b + rear * .7, -3.2), (.5, 0, -1))      # a fold of hide at the neck
    crest(m, p, [(-5, 9.2 + b, 0), (-2, 10.6 + b, 0), (1.5, 12.6 + b, 0)], 1.1)


@creature('ice_golem')
def ice_golem(m, p):
    """ICE GOLEM - a piece of glacier that stood up.
    Reference: a giant figure of hewn ice, built of blocks that sit askew on one another, as ice breaks, not as masons lay. Two column
    legs of dark old ice on block feet. A torso of three blocks, widest and palest at the chest. From each shoulder, and from the top
    of the head, sharp SPIRES of ice rise: the tallest stands on the shoulder nearest the neck. Two long arms that hang past the hips,
    each an upper block, a heavier forearm and a great square fist. A small block of a head sunk between the shoulders with a heavy
    brow, a dark slot under it and two white-lit eyes in the slot. Two arms, two legs, two eyes."""
    b = p.bob * .5; sw = math.sin(p.t * TAU) if p.t is not None else 0.0; slam = p.lunge
    glow = m.pal.get('glow') or '#ffffff'
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, 1.8, 1.2)
        m.box((sx * .6, 5.6 + sy * .5, z * 3.4), (2.3, 4.4, 2.2), 'pat', euler(z * 8, 0, z * -4))              # column leg, a little splayed
        m.box((1.0 + sx, 1.4 + sy, z * 3.6), (3.4, 1.4, 2.7), 'body', euler(z * 10, 0, 0))                      # block foot
    m.box((0, 11.0 + b, 0), (4.0, 1.8, 4.8), 'pat')                                                             # hips
    m.box((.3, 15.6 + b, 0), (4.6, 3.2, 5.6), 'body', euler(8, 4, 0))                                           # waist, turned on the hips
    m.box((.6, 21.2 + b, 0), (5.4, 3.0, 7.6), 'belly', euler(-6, -3, 0))                                        # chest, the widest and palest
    for z in (-1, 1):
        for i, (dx, h, dz) in enumerate(((-.4, 8.0, 4.6), (1.0, 5.2, 7.2), (-2.4, 4.8, 6.4))):                # spires on the shoulder, tallest by the neck
            m.limb((.6 + dx, 23.2 + b, z * dz), (.6 + dx - .7, 23.2 + b + h, z * (dz + .9)), 1.6, .12, 'feat' if i == 0 else 'body')
        ang = math.radians((sw * 16 * z) + (z > 0) * (slam * 95 if slam > 0 else slam * 150) + (z < 0) * (-slam * 20)); S = V(.5, 22.2 + b, z * 9.8)
        d = lambda L: S + V(math.sin(ang) * L, -math.cos(ang) * L, 0); dg = math.degrees(ang)
        m.box(S + V(0, .4, 0), (2.8, 2.3, 2.4), 'body', euler(0, 0, z * 14))                                    # shoulder block
        m.box(d(4.8), (1.8, 2.7, 1.8), 'pat', euler(z * 12, dg, 0)); m.box(d(9.8), (2.2, 3.0, 2.2), 'body', euler(z * -10, dg, 0)); m.box(d(14.6), (2.8, 2.5, 2.8), 'belly', euler(z * 20, dg, 0))
    H = V(1.6, 26.0 + b, 0)
    m.box(H, (2.7, 2.4, 2.7), 'body'); m.box(H + V(.8, 1.9, 0), (2.9, .8, 3.1), 'belly', euler(0, 0, 4)); m.box(H + V(2.55, -.1, 0), (.3, .72, 2.2), 'deep')      # head, brow, the dark slot
    m.limb(H + V(-.5, 2.4, .4), H + V(-1.4, 7.2, .8), 1.3, .1, 'feat')                                          # a spire on the crown
    for z in (-1, 1): m.dot(H + V(2.87, -.1, z * 1.1), (1, 0, 0), glow, .5)
    m.line((5.9, 23.4 + b, 1.6), (5.6, 20.4 + b, -.8), (1, 0, 0), '#5a9ac0', 2); m.line((5.6, 20.4 + b, -.8), (4.9, 17.6 + b, .9), (1, 0, 0), '#5a9ac0', 2)      # a flaw running down the chest
    crest(m, p, [(-2.5, 23.8 + b, 0), (-2.5, 20.8 + b, 3)], 1.2)


@creature('woolly_yak')
def woolly_yak(m, p):
    """WOOLLY YAK - a wild yak.
    Reference: massive and low-slung. The back is highest at a HUMP over the shoulders and slopes down to the rump. The head is carried
    LOW, below the hump, on a short thick neck. A long shaggy coat hangs from the flanks in a skirt that hides most of the short, stout
    legs: only the lower legs and the dark hooves show. TWO horns, one from each side of the head, that sweep OUT sideways, then curve
    UP and a little forward to a point. Small ears below the horns. A broad pale muzzle. A fringe of hair over the brow and a beard at
    the chest. A long bushy tail like a horse's. Dark brown. Four legs, two horns, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.4 - (1.2 if p.hurt else 0); hy = -ch * 2.0 + (.8 if p.hurt else 0)
    P = marks(p, every=3.2, x0=-5, x1=3)
    body = m.ell((-.5, 13.0 + b, 0), (9.6, 6.0, 5.6), 'body', paint=P)
    m.ell((5.0, 15.2 + b, 0), (5.2, 6.2, 5.4), 'body', part=body, paint=P)                                     # the hump: the high point
    m.ell((-6.2, 12.8 + b, 0), (4.8, 5.6, 5.3), 'body', part=body, paint=P)                                    # haunch
    for z in (-1, 1):
        for i in range(8):                                                                                     # the skirt of long hair down the flank
            x = -8.2 + i * 2.35; L = 5.4 - abs(i - 3.5) * .3
            m.ell((x, 8.6 + b - L * .35, z * 4.9), (1.5, L * .62, 1.25), 'belly' if i % 2 else 'dark', euler(0, (i - 3.5) * -3, z * 6), part=body)
        hindleg(m, p, (-6.4, 9.0 + b, z * 3.2), (-7.0, 0, z * 3.3), 1.5, 'dark', .5 if z > 0 else 0, stride=2.2, lift=1.4, foot_mat='hoof', foot_r=1.4, thigh=1.5, paint=[below_y(1.7, 'hoof')])
        foreleg(m, p, (5.6, 8.6 + b, z * 3.2), (6.0, 0, z * 3.3), 1.5, 'dark', 0 if z > 0 else .5, stride=2.2, lift=1.4, foot_mat='hoof', foot_r=1.4, paint=[below_y(1.7, 'hoof')])
    m.ell((8.4, 9.0 + b, 0), (2.3, 3.6, 3.3), 'belly', part=body)                                               # the beard at the chest
    tail = m.limb((-9.8, 14.2 + b, 0), (-11.4, 10.6 + b, 0), 1.0, 1.25, 'body'); m.ell((-11.8, 7.4 + b, 0), (1.7, 3.6, 1.7), 'belly', part=tail)      # a horse's tail
    H = V(11.8 + hx, 11.4 + b + hy, 0); HR = (3.6, 3.4, 3.3); R = euler(0, -28, 0)
    m.limb((7.6, 14.0 + b, 0), H + V(-1.4, .6, 0), 4.7, 3.7, 'body', part=body)                                 # short thick neck, sloping DOWN to the head
    head = m.ell(H, HR, 'body', R)
    nose = H + V(3.7, -2.7, 0); m.limb(H + V(1.4, -.9, 0), nose, 2.5, 2.0, 'feat', part=head)                   # the broad pale muzzle
    m.ell(H + V(.3, 2.9, 0), (2.3, 1.6, 2.5), 'belly', part=head)                                               # the fringe over the brow
    hs = p.horn
    for z in (-1, 1):
        m.dot(nose + V(1.6, .3, z * .8), (1, .1, z * .3), '#2a2028', .25)                                       # nostril
        m.ell(H + V(-1.7, .7, z * 3.4), (.95, .85, 1.5), 'body', euler(z * 10, 0, z * -20))                     # ear, below the horn
        m.eye(*m.on(H, HR, (.55, .22, z * .8), R), .5, 'dot')
        base = H + V(-.7, 2.3, z * 2.3); A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * hs
        m.chain([base, A(.2, .7, 3.0), A(.7, 3.2, 4.8), A(1.4, 6.4, 4.5), A(2.1, 8.6, 3.6)], [1.05, .95, .74, .5, .12], 'acc')      # horn: out, then up and a little forward
    crest(m, p, [(-6, 18.4 + b, 0), (-2, 19.0 + b, 0), (2, 20.6 + b, 0), (5, 21.6 + b, 0)], 1.2)


@creature('rime_wisp')
def rime_wisp(m, p):
    """RIME WISP - a spirit of frost, a will-o'-the-wisp of the snowfields.
    Reference: not an animal. A round core of cold light, the size of a head, that hangs in the air at chest height. Curls of rime
    rise off its crown and are swept back, and its body draws out behind and below into ONE long tapering tail of mist that curls up
    at the tip, like a comet's or a ghost's. Needles of ice grow from its back, rooted in it: nothing floats loose around it. A face
    on the front of the core: two dark eyes under slanted, angry brows, and no mouth. No arms, no legs, no wings."""
    fl = math.sin(p.t * TAU) if p.t is not None else 0.0; hx = p.lunge * 2.2 - (1.0 if p.hurt else 0); puff = 1.0 + max(0.0, p.lunge) * .22
    C = V(hx, 9.6 + fl * .7 + p.bob * .4, 0); r = 3.7 * puff
    core = m.ball(C, r, 'belly', paint=[where(lambda Q, N: N[:, 1] < -.3, 'body')] + marks(p, every=2.2))
    for dx, dy, dz, rr in ((-1.0, 3.3, 0, 1.9), (-2.7, 2.3, 1.7, 1.6), (-2.7, 2.3, -1.7, 1.6), (.7, 3.5, 1.3, 1.25), (.7, 3.5, -1.3, 1.25), (-3.6, .4, 0, 1.8)):
        m.ball(C + V(dx, dy, dz) * puff, rr, 'acc', part=core)                                                   # curls of rime, swept back off the crown
    sway = fl * 1.3
    m.chain([C + V(-2.0, -2.0, 0), C + V(-4.8, -4.4, sway * .3), C + V(-7.6, -5.6, sway * .7), C + V(-9.8, -5.0, sway), C + V(-10.8, -3.3, sway * 1.2)], [2.7, 2.0, 1.4, .9, .3], 'body', part=core,
            paint=[where(lambda Q, N: N[:, 1] > .35, 'belly')])                                                  # the one tail of mist, curling up at the tip
    for dx, dy, dz, L in ((-2.4, 2.0, 0, 4.2), (-2.9, 1.0, 1.9, 3.2), (-2.9, 1.0, -1.9, 3.2)):                    # needles of ice, rooted in its back
        m.limb(C + V(dx, dy, dz) * .8, C + V(dx, dy, dz) * .8 + unit(V(dx * 1.4, dy + 1.2, dz)) * L, .7, .06, 'pat', core)
    for z in (-1, 1):
        q, n = m.on(C, r, (.82, .08, z * .5)); m.eye(q, n, .72, 'big')
        a, na = m.on(C, r, (.74, .5, z * .78)); c_, nc = m.on(C, r, (.9, .3, z * .22)); m.line(a, c_, n, w=2)      # the brow, slanting down toward the middle
    crest(m, p, [C + V(-1.5, 4.4, 0), C + V(-3.6, 2.6, 0)], .9)


@creature('snowcap_penguin')
def snowcap_penguin(m, p):
    """SNOWCAP PENGUIN - a small penguin with a white crown.
    Reference: an upright, torpedo-shaped bird with no visible neck. It stands on TWO short legs set at the very bottom of the body,
    with orange webbed feet pointing forward, and props itself on a short stiff tail behind. TWO narrow, stiff flippers: each is rooted
    at the shoulder and hangs DOWN the side, tip toward the ground and a little back. A pointed orange beak. Dark back, head and
    flippers; white from the throat down the whole front to the feet; a white ring round each eye; and a white cap on the top of the
    head, like snow that has settled there. It rocks from side to side as it walks. Two legs, two flippers, one beak."""
    b = p.bob * .4; wad = math.sin(p.t * TAU) if p.t is not None else 0.0; st = max(0.0, p.lunge); hx = p.lunge * 1.6 - (.8 if p.hurt else 0); hy = -st * 1.2
    roll = wad * 7
    body = m.ell((0, 6.7 + b, 0), (3.9, 5.7, 3.8), 'body', euler(0, 6, roll), paint=[where(lambda Q, N: N[:, 0] > .2, 'belly')] + marks(p, every=2.4))
    m.ell((-3.0, 1.2, 0), (2.0, .8, 1.6), 'pat', euler(0, -18, 0))                                                 # the stiff tail it leans on
    for z in (-1, 1):
        sx, sy = p.step(0 if z > 0 else .5, .9, .7); f = V(.9 + sx, sy, z * 1.7)
        leg = m.limb((.2, 2.3 + b, z * 1.6), f + V(-.3, .6, 0), .72, .56, 'acc'); m.ell(f + V(.9, .38, 0), (1.75, .42, 1.25), 'acc', part=leg)      # short leg, webbed foot forward
        wing(m, (.4, 10.2 + b, z * 3.3), (-1.1 + st * 2.2, 3.6 + b + st * 3.4, z * (4.3 + st * 2.6 + abs(wad) * .5)), 2.7, 'body', face=(0, 0, z), thick=.62, belly_at=.5)      # flipper: from the shoulder, down the side
    H = V(.9 + hx, 13.2 + b + hy, wad * .5); head = m.ball(H, 3.0, 'body', paint=[where(lambda Q, N: (N[:, 0] > .3) & (N[:, 1] < -.2), 'belly')])
    m.ell(H + V(-.1, 2.15, 0), (2.3, 1.15, 2.25), 'belly', part=head)                                              # the snow cap
    m.limb(H + V(2.4, -.5, 0), H + V(4.8, -1.0, 0), 1.0, .2, 'acc', head)                                          # beak
    for z in (-1, 1):
        q, n = m.on(H, 3.0, (.62, .1, z * .78)); m.dot(q, n, '#ffffff', .62); m.eye(q, n, .42, 'dot')              # eye, in its white ring
    crest(m, p, [(-2.4, 11.6 + b, 0), (-3.0, 8.6 + b, 0)], .7)


@creature('winter_elk')
def winter_elk(m, p):
    """WINTER ELK - a bull elk in the snow.
    Reference: a very large deer. A deep chest and high shoulders on four long legs with dark hooves; the hind leg shows its hock,
    bent back, halfway down. A thick neck carried up and forward, hung underneath with a dark shaggy MANE. A long head with a dark
    nose. Two ears held out to the sides, below the antlers. TWO great antlers, one from above each eye: each main beam sweeps UP and
    BACK over the shoulders in a long curve; a brow tine points FORWARD over the face, a second above it, and two tall tines stand up
    from the beam further back. Icicles hang from the beams. A short tail on a pale rump patch. Grey coat, pale belly.
    Four legs, two antlers, two ears, one tail."""
    b = p.bob * .5; ch = max(0.0, p.lunge); hx = p.lunge * 2.2 - (1.2 if p.hurt else 0); hy = -ch * 5.5 + (1.0 if p.hurt else 0)
    P = [belly()] + marks(p, every=3.2)
    body = m.ell((0, 17.0 + b, 0), (9.0, 5.6, 4.8), 'body', paint=P)
    m.ell((5.4, 17.7 + b, 0), (5.2, 6.3, 4.9), 'body', part=body, paint=[belly(front=17.6)] + P[1:])              # the deep chest and high shoulder
    m.ell((-6.0, 17.2 + b, 0), (4.8, 5.5, 4.7), 'body', part=body, paint=P)                                      # haunch
    m.ell((-9.5, 17.6 + b, 0), (1.7, 3.1, 3.1), 'feat', part=body); m.ell((-10.7, 18.3 + b, 0), (1.0, 1.6, .9), 'feat', euler(0, 25, 0))      # pale rump patch, short tail
    for z in (-1, 1):
        hindleg(m, p, (-6.4, 14.6 + b, z * 2.9), (-7.4, 0, z * 3.0), 1.22, 'body', .5 if z > 0 else 0, stride=2.8, lift=1.9, foot_mat='hoof', foot_r=1.1, thigh=2.2, paint=[below_y(1.6, 'hoof')])
        foreleg(m, p, (5.6, 13.4 + b, z * 2.8), (6.1, 0, z * 2.9), 1.2, 'body', 0 if z > 0 else .5, stride=2.8, lift=1.9, foot_mat='hoof', foot_r=1.08, paint=[below_y(1.6, 'hoof')])
    H = V(12.8 + hx, 26.8 + b + hy, 0); nb = V(6.8, 18.6 + b, 0)
    m.limb(nb, H + V(-1.4, -1.6, 0), 4.2, 2.8, 'body', part=body)                                                 # neck
    for t in (.12, .36, .6, .84):                                                                               # the mane, under and round the neck
        q = lerp(nb, H + V(-1.4, -1.6, 0), t); m.ell(q + V(1.3, -2.3, 0), (2.4, 3.4 - t * 1.2, 3.3 - t * .9), 'pat', part=body)
    head = m.ell(H, (2.9, 2.5, 2.3), 'body', paint=[belly(below=-.5)])
    nose = H + V(5.5, -2.1, 0); m.limb(H + V(1.4, -.6, 0), nose, 1.9, 1.25, 'body', part=head, paint=[belly(below=-.35)]); m.ball(nose + V(.6, .1, 0), .76, 'hoof', part=head)
    hs = p.horn
    for z in (-1, 1):
        m.ell(H + V(-1.4, .9, z * 3.0), (.95, 1.1, 2.2), 'body', euler(z * 20, 0, z * -28))                       # ear: out to the side, below the antler
        m.eye(*m.on(H, (2.9, 2.5, 2.3), (.4, .3, z)), .55, 'dot')
        base = H + V(-.6, 2.1, z * 1.1); A = lambda dx, dy, dz: base + V(dx, dy, z * dz) * hs
        beam = m.chain([base, A(-1.2, 3.0, 1.4), A(-3.4, 6.4, 2.8), A(-6.0, 9.0, 3.6), A(-8.6, 10.4, 3.8)], [.8, .72, .62, .5, .16], 'acc')      # main beam: up and BACK
        m.limb(A(-.3, 1.2, .6), A(3.2, 2.9, 1.0), .52, .12, 'acc', beam)                                          # brow tine, forward over the face
        m.limb(A(-1.0, 2.8, 1.3), A(1.7, 5.6, 1.9), .48, .12, 'acc', beam)                                        # second tine, forward
        m.limb(A(-3.2, 6.2, 2.7), A(-2.3, 10.8, 3.2), .46, .12, 'acc', beam)                                      # a tall tine standing up from the beam
        m.limb(A(-5.6, 8.6, 3.5), A(-5.1, 12.8, 3.9), .42, .12, 'acc', beam)                                      # and another, further back
        for dx, dy, dz, L in ((-2.2, 4.7, 2.1, 2.0), (-4.6, 7.7, 3.2, 2.4), (-7.4, 9.8, 3.7, 1.8)): m.limb(A(dx, dy, dz), A(dx, dy, dz) + V(0, -L, 0), .3, .05, 'feat', beam)      # icicles, hanging from it
    m.line(nose + V(.2, -.8, .75), nose + V(-2.2, -1.0, 1.2), (.2, -.5, 1)); m.line(nose + V(.2, -.8, -.75), nose + V(-2.2, -1.0, -1.2), (.2, -.5, -1))
    crest(m, p, [(-6, 22.0 + b, 0), (-3, 21.8 + b, 0), (0, 21.8 + b, 0), (3, 22.6 + b, 0)], 1.1)
