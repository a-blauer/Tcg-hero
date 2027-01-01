"""1.28.0: the rest of the bosses (art400_great.py has the tools and the first nine): the great beasts on many legs or two, the lords of the zones that are no beasts, and what waits
at the bottom of the caves. Each is one body; what it wears, what grows on it and what is stuck in it is laid on that body and moves with it.
"""
from art400_great import *
from art400_quads import _smooth


def tuftline(b, g, A, B, ra, rb, n, L, r=.9, mat='hide', seed=1, droop=.35, stand=.45, arc=(0., 360.), tip=.16, jitter=.5):
    """Fur round a limb: tufts that lie along it, from A to B, and hang a little. The same ones in every picture."""
    m = b.m; rng = np.random.RandomState(seed); d = unit(V(B) - V(A)); e1 = unit(np.cross(d, V(0, 0, 1)) + V(1e-6, 0, 0)); e2 = np.cross(d, e1)
    for i in range(n): u = (i + rng.rand()) / n; a = math.radians(arc[0] + (arc[1] - arc[0]) * ((i * .618) % 1.)); q = e1 * math.cos(a) + e2 * math.sin(a); c = lerp(A, B, u) + q * (ra + (rb - ra) * u) * .82; l = L * (1 + (rng.rand() - .5) * jitter); m.limb(g, c, c + unit(d * .85 + q * stand + V(0, -droop, 0)) * l, r, tip, mat, k=.5)
def ball_eye(b, c, r, look=(1, 0, 0), mat='eye', pupil=.42, F=None, slit=False, lid=None, ring=None):
    """An eye in the round where it is put: a ball, a pupil toward where it looks, and a lid that comes down when it shuts."""
    m = b.m; f0 = m.f; m.on(F); g = m.group(); n = unit(V(look)); m.ball(g, c, r, mat)
    if ring: m.paint(g, V(c) + n * r * .80, r * .72, ring, only=mat)
    if pupil: m.paint(g, V(c) + n * r * .92, (r * pupil * (.5 if slit else 1.), r * pupil * (1.9 if slit else 1.), r * pupil), 'pupil', only=mat if not ring else None)
    if lid and b.p.get('shut'): m.ball(g, V(c) + V(0, r * .12, 0), r * 1.06, lid)
    m.on(f0); return g


def crystal(b, A, d, L, w, mat='shard', g=None, k=.2, low=.42):
    """A crystal: it widens a little, comes to a point, and has a dark side and a light one like anything cut."""
    m = b.m; q = m.group() if g is None else g; d = unit(V(d)); A = V(A); m.limb(q, A, A + d * L * low, w, w * 1.15, mat, k=k); m.limb(q, A + d * L * low, A + d * L, w * 1.15, .15, mat, k=k); e = np.cross(d, V(0, 0, 1)); e = unit(e if np.linalg.norm(e) > .2 else V(1, 0, 0)); f = np.cross(d, e); R = np.stack([e, d, f], 1)
    m.shade(q, A + d * L * .45 + e * w * .95, (w * .62, L * .50, w * 1.1), -1, R=R); m.shade(q, A + d * L * .45 - e * w * .55 + f * w * .8, (w * .34, L * .46, w * .5), 1, R=R); return q


# ==================================================================== on many legs
def broodmother(b, mark='mark'):
    """The Broodmother: as large as a cottage, a widow's mark on her back, thorns for a crown."""
    m = b.m; p = b.p; BU.spider(b, ab=(9.6, 8.6, 8.4), up=4.6, hr=5.0, w=1.15, legs=[((5.2, .8, 3.4), 9.4, (16.4, 9.4)), ((3.8, .8, 4.0), 10.6, (7.2, 15.0)), ((1.6, .8, 4.0), 10.6, (-3.6, 15.4)), ((-.2, .8, 3.2), 9.4, (-13.6, 10.6))]); F = b.AF; m.on(None)
    for a, c in (((-6.8, 6.4, 0), (-.8, 8.7, 0)), ((5.2, 6.8, 0), (-.8, 8.7, 0))): m.paintlimb(b.ab, F.p(*a), F.p(*c), 2.7, .55, mark, only='hide')      # the hourglass
    for s in (1, -1):
        for i in range(2): x = -5.6 + i * 4.2; q = [F.p(x, .8 - i * .3, 8.7 * s), F.p(x + 1.9, 4.2 - i * .3, 7.7 * s), F.p(x + 3.8, .5 - i * .3, 8.7 * s)]; m.paintlimb(b.ab, q[0], q[1], .9, .8, mark, only='hide'); m.paintlimb(b.ab, q[1], q[2], .8, .9, mark, only='hide')
    fur(b, 54, 2.5, .55, 'hide', (-1, -.1, 0), 2, frame=F, group=b.ab, part=None, keep=lambda q, n: q[0] < 6 and q[1] < 6.0 and not (q[1] > -.5 and abs(q[2]) > 6.4), stand=.5); fur(b, 22, 1.8, .5, 'chest', (-1, .3, 0), 5, group=b.g, part=None, keep=lambda q, n: n[1] > .1, stand=.7)
    for i, (x, z, h) in enumerate(((5.4, 0, 3.6), (4.6, 1.9, 4.6), (4.6, -1.9, 4.6), (3.0, 3.0, 5.4), (3.0, -3.0, 5.4), (1.4, 0, 6.2))): c = b.T.p(x, 3.2, z); m.limb(m.group(), c, c + b.T.R @ V(-1.4 - i * .3, h, z * .7), .95, .14, 'thorn')
    for A, K, E, s in b.lg: m.paint(b.lgg, K, 1.75, 'band', only='leg'); m.limb(b.lgg, K, K + V(-.4, 2.6, .5 * s), .9, .14, 'leg', k=.4); m.paint(b.lgg, lerp(K, E, .55), 1.2, 'band', only='leg')
    j = p['jaw']; m.on(b.T)
    for s in (1, -1): m.limb(b.g, (5.4, -1.0, 1.5 * s), (8.2, -2.6 + j * .8, (1.7 + j * .5) * s), 1.9, 1.35, 'chest', k=.6); m.chain(m.group(), [(8.3, -2.8 + j * .8, (1.7 + j * .5) * s), (9.3 + j * .8, -5.4 + j * 1.2, (1.7 + j) * s), (8.4 + j * 1.4, -7.6 + j * 1.6, (1.1 + j) * s)], [1.05, .8, .16], 'fang', kin=.4)
    m.on(None)
    for (x, y, z, r) in ((7.1, .9, 1.5, 1.3), (6.5, 2.7, .95, .9), (5.6, 1.9, 3.2, .85), (4.8, 3.5, 2.0, .62)):
        for s in (1, -1): ball_eye(b, (x, y, z * s), r, (1, .3, .4 * s), pupil=0., F=b.T)
def kingclaw(b):
    """Kingclaw: he ate the pier, and what was left of it he wears."""
    m = b.m; p = b.p; BU.crab(b, (8.8, 6.6, 9.8), 1.15, True); m.on(b.T); g = b.g
    for i in range(13): a = TAU * i / 13; m.ball(g, (math.cos(a) * 7.6, .6 + (i % 2) * .5, math.sin(a) * 8.8), (1.9, 1.5, 1.9), 'hide', k=.8)      # the knobs along the edge of his shell
    for x, z, r in ((-3.4, 5.4, 1.5), (-6.0, 2.6, 1.2), (-1.6, -6.4, 1.4), (-5.4, -4.2, 1.1), (1.8, 6.8, 1.1)): y = 6.6 * math.sqrt(max(0, 1 - (x / 8.8) ** 2 - (z / 9.8) ** 2)); q = m.group(); m.cone(q, (x, y + .5, z), .8, 1.25, .6, 'shell', sx=r, sz=r); m.paint(q, (x, y + 1.5, z), r * .55, 'dark', only='shell')      # barnacles
    k = m.group(); c = V(-1.8, 6.6, 0); m.cone(k, c, 1.2, .98, 1.06, 'crown', sx=3.9, sz=4.3, R=rot(8), r=.25); [m.limb(k, c + V(math.cos(a) * 3.8, .8, math.sin(a) * 4.2), c + V(math.cos(a) * 4.5, 4.4, math.sin(a) * 5.0), 1.15, .2, 'crown', k=.3) for a in np.linspace(0, TAU, 8)[:-1]]; m.cut(k, c + V(0, 2.2, 0), (3.1, 1.8, 3.5)); [m.ball(m.group(), c + V(math.cos(a) * 3.9, -.1 - math.cos(a) * .3, math.sin(a) * 4.3), .85, 'gem') for a in np.linspace(.45, TAU + .45, 8)[:-1]]
    pl = m.group(); m.box(pl, (-7.2, 4.6, -2.6), (.55, 4.6, 1.3), 'wood', R=rot(34, 0, 18), r=.2); an = m.group(); m.limb(an, (-4.8, 4.6, 6.0), (-8.0, 8.8, 8.6), .6, .6, 'iron'); m.ring(an, (-8.4, 9.4, 8.9), 1.1, 1.1, .4, 'iron', R=rot(90, 0, 40))
    for s in (1, -1): ball_eye(b, (6.7, 7.8, 2.6 * s), 1.75, (1, .05, .25 * s), pupil=.46, F=b.T, lid='hide'); m.on(b.T); m.limb(m.group(), (7.6, 9.4, 1.0 * s), (6.0, 10.2, 4.2 * s), .72, .55, 'hide')
    # the claw he is named for: as large as himself, carried high
    up = p['rear']; hit = max(0., -p['pitch']) / 9.; sw = p.get('swing', 0.); A = V(4.4, -.6, 7.4); E = lerp(V(5.4 - 2.0 * up, 3.2 + 1.6 * up, 13.2), V(11.0, .8, 12.4), max(hit, sw)); W = lerp(V(7.4 - 5.0 * up, 8.6 + 2.0 * up, 14.0), V(16.6, 3.4, 11.0), max(hit, sw)); c = m.group(); m.chain(c, [A, E, W], [2.0, 2.2, 2.5], 'hide', kin=.5); d = unit(lerp(V(.30 - .5 * up, 1.0, -.06), V(1., -.14, -.10), max(hit, sw))); w = unit(np.cross(V(0, 0, 1), d)); H = W + d * 4.4; R = np.stack([w, d, np.cross(w, d)], 1); m.ball(c, H, (4.6, 5.2, 3.5), 'claw', k=1.2, R=R); m.ball(c, H - d * 2.6, (3.4, 2.6, 3.0), 'claw', k=1., R=R)
    op = .30 + p['claw'] * .55
    m.chain(c, [H + d * 2.6 + w * 2.4, H + d * 8.0 + w * 3.4, H + d * 12.4 + w * .4], [2.9, 2.1, .35], 'claw', k=.7, kin=1.0); q = m.group(); B = H + d * 2.4 - w * 2.6; D = unit(d - w * op); D2 = unit(d * 1.1 + w * (.55 - op)); m.chain(q, [B, B + D * 5.2, B + D * 5.2 + D2 * 4.6], [2.3, 1.7, .3], 'claw', kin=1.0)
    for i in range(4): u = i / 3; m.ball(m.group(), H + d * (5.6 + u * 5.0) + w * (1.5 - u * .6), .72, 'under'); m.ball(m.group(), B + D * (2.6 + u * 3.4) + w * (1.2 + u * .2), .62, 'under')
    m.on(b.T); b.HF = Frame(b.T.p(8.0, -.6, 0), b.T.R); j = p['jaw']; q = m.group(); [m.limb(q, (8.0, -1.2, 2.2 * s), (9.4, -2.6 - j, (.9 + j) * s), 1.1, .5, 'under') for s in (1, -1)]; [m.limb(m.group(), (8.4, .4 - abs(z) * .1, z), (9.2, -.8 - j * .6, z * .9), .42, .16, 'fang') for z in (-1.9, -.7, .7, 1.9)]; m.on(None)
def sunscarab(b):
    """The Great Scarab: lapis and gold, and between its horns it carries a small sun of its own."""
    m = b.m; p = b.p; op = max(0., p['wing']) / 60.; BU.beetle(b, r=(10.2, 7.8, 8.2)); m.on(b.T); g = b.g; t = p['t']
    for s in (1, -1):
        for i, (x, z) in enumerate(((-8.4, 3.4), (-5.2, 5.4), (-1.6, 6.0), (2.0, 5.0), (-6.6, 1.9), (-3.0, 3.0), (.8, 2.6))): y = 7.8 * math.sqrt(max(0, 1 - ((x + 1.6) / 10.2) ** 2 - (z / 8.2) ** 2)); m.ball(m.group(), (x, y - .1, z * s), (1.15, .85, 1.15), ('gem', 'gem2', 'gem')[i % 3])
        m.paintlimb(g, (5.6, 6.4, .7 * s), (-11.4, 3.0, .7 * s), .55, .5, 'gold', only='shell'); m.paintlimb(g, (5.6, 1.6, 7.2 * s), (-10.8, 1.0, 5.0 * s), .7, .6, 'gold', only='shell')
    if op > .12:                                                     # its wing cases go up, and the wings come out from under them
        m.paint(g, (-2.0, 5.6, 0), (9.4, 6.4, 7.8), 'under', only='shell'); m.paint(g, (-2.0, 5.6, 0), (9.4, 6.4, 7.8), 'under', only='gold')
        for s in (1, -1): a = math.radians(66. * op) * s; R = rx(a) @ rot(-14. * op); q = m.group(); A = V(5.0, 5.4, 1.4 * s); c = A + R @ V(-7.6, .8, 3.4 * s); m.ball(q, c, (8.4, 1.5, 4.2), 'shell', R=R); m.paint(q, c + R @ V(0, -1.3, 0), (8, 1.0, 4), 'gold', R=R); w = m.group(); fl = 10. * math.sin(TAU * t * 2); R2 = rx(math.radians(18. * op + fl) * s); [m.limb(w, V(3.0, 4.6, 1.6 * s), V(3.0, 4.6, 1.6 * s) + R2 @ V(-5.0 - 3.4 * i, .4, (15.5 - i * 3.0) * s * min(1., op * 1.3)), 1.0, 2.6, 'wing', k=1.2) for i in range(4)]
    m.ring(m.group(), (-1.6, -1.6, 0), 10.2, 8.2, .75, 'gold'); c = m.group(); m.ball(c, (6.4, .6, 0), (3.2, 5.6, 6.6), 'gold'); m.cutbox(c, (6.4, -6.0, 0), (6, 4, 9)); [m.paintlimb(c, (8.4, 5.6 - abs(z) * .24, z), (9.6, -1.0, z * 1.1), .55, .5, 'shell', only='gold') for z in (-4.6, -2.3, 0, 2.3, 4.6)]      # the collar
    H = b.HF; m.on(H); h = m.group(); m.ball(h, (.8, .2, 0), (3.3, 2.9, 3.6), 'gold'); m.ball(h, (3.0, -1.0, 0), (2.2, 1.5, 3.0), 'gold', k=.8); [m.limb(h, (4.0, -.9, z), (5.9 - abs(z) * .3, -1.2, z * 1.35), .7, .3, 'gold', k=.3) for z in (-2.2, -.75, .75, 2.2)]
    for s in (1, -1): m.chain(m.group(), [(1.2, 2.0, 1.8 * s), (2.6, 6.4, 5.4 * s), (4.2, 11.6, 5.6 * s), (5.6, 14.8, 2.6 * s)], [1.5, 1.25, .95, .25], 'gold', kin=.8); ball_eye(b, (2.4, .9, 2.8 * s), .95, (1, .2, .8 * s), pupil=0., F=H); m.on(H)
    r = 4.4 * (1 + .04 * math.sin(TAU * t)) * (1 + .35 * p.get('glow', 0.)); u = m.group(); m.ball(u, (3.6, 9.2, 0), r, 'sun'); m.ring(m.group(), (3.6, 9.2, 0), 5.4, 5.4, .45, 'gold', R=rot(90)); m.on(None)
    BU.legs6(b, 1.5, 1.45, 6.6); [m.paint(b.lgg, K, 2.1, 'gold', only='leg') for A, K, E, s in b.lg]
def greateye(b):
    """The Great Prism Eye: an eye as large as a cart, set in a flower of crystal, on legs of the same."""
    m = b.m; p = b.p; t = p['t']; T = b.T = Frame(b.T.at, b.T.R @ rot(-p.get('tumble', 0.))); m.on(T); g = b.g; r = 7.4; jw = p['jaw']; gr = p.get('grow', 0.)
    m.ball(g, (-1.6, 0, 0), (6.6, 7.6, 7.6), 'hide'); e = b.eg = m.group(); m.ball(e, (1.6, 0, 0), (r * .94, r, r), 'white'); ry_, rz_ = p.get('look', (0., 0.)); n = unit(V(1, ry_, rz_)); c = V(1.6, 0, 0)
    m.paint(e, c + n * 6.4, (2.6, 4.7, 4.7), 'ring', only='white'); m.paint(e, c + n * 6.6, (2.4, 3.8, 3.8), 'eye', only='ring'); [m.paint(e, c + n * 6.2 + V(0, math.sin(a) * 2.7, math.cos(a) * 2.7), (2.2, 1.0, 1.0), 'eye2', only='eye') for a in np.linspace(0, TAU, 8)[:-1]]; w = 1. - .55 * p.get('narrow', 0.); m.paint(e, c + n * 7.0, (2.0, 2.4, 1.15 * w), 'pupil'); m.ball(m.group(), c + n * 6.9 + V(0, 2.4, 1.6), (.5, 1.1, 1.0), 'shine')
    for a in np.linspace(.3, TAU + .3, 7)[:-1]: m.paintlimb(e, c + V(-1.6, math.sin(a) * 7.0, math.cos(a) * 7.0), c + V(3.2, math.sin(a + .2) * 5.8, math.cos(a + .2) * 5.8), .34, .16, 'vein', only='white')
    lid = 1.0 if p.get('shut') else p.get('lids', .12); b.HF = Frame(T.p(6.0, 0, 0), T.R)
    for s in (1, -1): q = m.group(); a0 = 78 - 74 * lid; [m.ball(q, c + V(math.cos(math.radians(a0 + i * 13)) * 7.5, s * math.sin(math.radians(a0 + i * 13)) * 7.7, 0), (.9, .85, 6.1 - i * .5), 'hide', k=.6) for i in range(5)]
    for i, (a, L, w_) in enumerate(((90, 11.0, 2.7), (38, 8.6, 2.3), (142, 8.6, 2.3), (-6, 8.0, 2.2), (186, 8.0, 2.2), (-46, 6.0, 1.9), (226, 6.0, 1.9))):
        a = math.radians(a); d = V(-.30, math.sin(a), math.cos(a)); L = L * (1 + .5 * gr); A = V(-1.4, 0, 0) + unit(d) * 6.2; crystal(b, A, d, L, w_, ('shard', 'shard2')[i % 2]); crystal(b, A + V(-1.4, 0, 0), d + V(-.7, .1, .25 * (1 if i % 2 else -1)), L * .62, w_ * .7, ('shard2', 'shard')[i % 2])
    crystal(b, (-6.0, 1.0, 0), (-1, .4, 0), 9.4, 2.3); crystal(b, (-5.6, -1.6, 0), (-1, -.2, 0), 7.0, 1.8, 'shard2'); m.on(None)
    b.legs([((3.4, -5.4, 3.2), 3.4, (8.4, 7.4)), ((-.6, -5.6, 4.4), 3.8, (-.4, 10.4)), ((-4.4, -5.0, 3.4), 3.4, (-9.2, 7.6))], 'shard', w=1.55, stride=6.2, lift=3.0, tip=.3)



# ==================================================================== on two legs
def brute_head(b, k=1., skin='skin', hair='hide', fang='fang', tusks=False):
    """A great ape's face: a heavy brow, small eyes under it, a broad muzzle and what stands in it. In the head's own frame."""
    m = b.m; j = b.p['jaw']; H = b.HD; b.HF = H; m.on(H); g = m.group(); m.ball(g, V(0, .4, 0) * k, V(4.5, 4.4, 4.5) * k, hair); f = m.group(); m.ball(f, V(2.0, -.3, 0) * k, V(3.0, 3.5, 3.5) * k, skin); m.ball(f, V(4.0, -1.9, 0) * k, V(2.1, 1.6, 2.7) * k, skin, k=1.0); m.limb(f, V(4.2, 1.7, -2.4) * k, V(4.2, 1.7, 2.4) * k, 1.15 * k, 1.15 * k, skin, k=.7); [m.paint(f, V(5.9, -1.0, .75 * s) * k, .55 * k, 'dark', only=skin) for s in (1, -1)]
    l = m.group(); m.ball(l, V(3.2, -3.5 - j * 1.9, 0) * k, V(2.6, 1.2, 2.6) * k, skin); j > .15 and m.ball(m.group(), V(3.6, -2.9 - j * .7, 0) * k, V(2.0, .7 * j + .3, 2.0) * k, 'maw')
    for s in (1, -1):
        m.on(H); m.limb(m.group(), V(5.2, -3.6 - j * 1.8, 1.7 * s) * k, V(5.5, -1.5 - j * 1.0, 1.8 * s) * k, .55 * k, .15, fang); j > .15 and [m.limb(m.group(), V(5.6, -2.8, z * s) * k, V(5.7, -4.2, z * s) * k, .48 * k, .14, fang) for z in (1.3, .45)]; ball_eye(b, V(4.6, .35, 1.65 * s) * k, .82 * k, (1, -.05, .25 * s), pupil=.4, F=H, lid=skin)
    m.on(None)
def whitemane(b):
    """Old Whitemane: the avalanche itself, with everything in his coat that he has ever rolled over."""
    m = b.m; p = b.p; WA.ape(b, belly=False, r=(7.6, 7.0, 9.0), arm=(4.3, 3.8, 4.0), leg=(4.0, 3.6, 3.2), hand=4.0); g = b.g; T = b.TF
    fur(b, 90, 3.6, .95, 'hide', (-.5, -1, 0), 1, frame=T, part=None, keep=lambda q, n: -1.5 < q[1] < 15 and abs(q[2]) < 8.6, stand=.24)
    for s in (1, -1):
        j = b.j[s]; tuftline(b, g, j['sh'], j['el'], 4.0, 3.6, 16, 3.6, 1.0, 'hide', 3 + s); tuftline(b, g, j['el'], j['wr'], 3.8, 4.0, 18, 3.8, 1.0, 'hide', 5 + s, droop=.5); tuftline(b, g, j['hip'], j['ankle'], 3.6, 3.0, 14, 3.0, .9, 'hide', 7 + s)
        m.paint(None, j['wr'] + j['hand'] * 4.6, 3.7, 'skin', only='hide'); m.paint(None, j['ankle'] + V(1.8, -1.0, 0), (4.4, 1.9, 3.4), 'skin', only='hide'); c = j['wr'] + j['hand'] * 5.4; [m.limb(m.group(), c + V(1.2, 0, z), c + j['hand'] * 1.9 + V(1.6, 0, z * 1.2), .6, .16, 'claw') for z in (-2.0, 0, 2.0)]
    brute_head(b, 1.08); H = b.HD; m.on(H); g2 = m.group(); t = p['t']
    for i in range(15): a = math.radians(-120 + 240 * i / 14); q = V(-.6, math.cos(a) * 4.4 + .3, math.sin(a) * 4.6); m.limb(g2, q, q * 1.0 + V(-1.8 - .5 * (i % 2), math.cos(a) * 3.4 - 1.2, math.sin(a) * 3.0), 1.35, .18, 'hide', k=.6)      # the mane round his face
    for i, z in enumerate((-2.0, -1.0, 0, 1.0, 2.0)): m.limb(m.group(), (3.6, -4.2 - p['jaw'] * 1.8, z), (3.8 + .3 * math.sin(TAU * t + i), -8.4 - p['jaw'] * 1.8 + abs(z) * 1.1, z * 1.1), .85, .14, 'shard' if i % 2 == 0 else 'hide')      # ice in his beard
    m.on(None); [crystal(b, T.p(x, y, z), T.R @ V(-.75, 1, z * .10), L, w, 'shard') for x, y, z, L, w in ((-4.0, 12.0, 1.4, 6.2, 1.25), (-5.6, 9.4, -2.2, 6.8, 1.3), (-5.2, 8.2, 4.0, 5.2, 1.1), (-3.0, 12.6, -4.4, 4.6, 1.0))]
    e = stuck(b, (-3.0, 11.4, 4.6), (-.5, .8, .5), 8.6, .42, 'shaft', frame=T); m.ball(m.group(), e, (.9, .9, .9), 'rag'); stuck(b, (-5.0, 9.8, -4.4), (-.8, .6, -.4), 6.4, .36, 'shaft', fletch='rag', frame=T)
def furnace(b, c, r, R=None, frame=None):
    """An oven door with a fire behind it."""
    m = b.m; m.on(frame); R = rot(0) if R is None else R; q = m.group(); n = R @ V(1, 0, 0); m.ball(q, V(c), (1.4, r, r), 'glow', R=R); k = m.group(); m.ring(k, V(c) + n * .5, r * 1.08, r * 1.08, .78, 'iron', R=R @ rot(90)); [m.limb(k, V(c) + n * .9 + R @ V(0, -r * .9, z), V(c) + n * .9 + R @ V(0, r * .9, z), .42, .42, 'iron') for z in (-r * .5, 0, r * .5)]; m.on(None)
def slagheart(b):
    """The Slag Golem: what the forges threw away, still hot, with two of their chimneys and an oven door."""
    m = b.m; p = b.p; g = b.g; T = b.TF; rng = np.random.RandomState(3); t = p['t']; m.on(T); m.ball(g, (0, 2.0, 0), (6.2, 5.2, 6.4), 'hide'); m.ball(g, (.6, 8.0, 0), (8.2, 7.4, 9.2), 'hide', k=2.0)
    for i, (x, y, z, r) in enumerate(((-4.4, 11.6, 4.4, 4.2), (-4.6, 11.2, -4.8, 4.0), (3.6, 12.0, 4.6, 3.4), (3.4, 12.2, -4.4, 3.2), (-5.4, 5.0, 3.4, 3.8), (-5.0, 4.6, -4.0, 3.6), (4.4, 1.4, 4.4, 3.0), (4.2, 1.2, -4.4, 3.0), (5.2, 10.6, 0, 3.0))): WA.boulder(m, g, (x, y, z), (r, r * .88, r), 'rust' if i in (2, 5) else 'hide', rot(rng.rand() * 50 - 25, rng.rand() * 90, rng.rand() * 40 - 20), .9, 1.2)
    m.on(None); cracks(b, [((6.0, 13.6, 6.0), (7.8, 10.6, 5.4), (6.6, 8.6, 6.8), (7.4, 6.0, 5.6)), ((1.0, 11.0, 9.4), (-.6, 8.4, 9.8), (.8, 5.6, 9.0), (-.4, 3.0, 7.0)), ((-6.0, 9.4, 6.6), (-7.6, 6.8, 5.4), (-6.6, 4.4, 5.6)), ((-7.4, 12.6, 2.4), (-8.6, 9.0, 1.2), (-7.8, 6.2, 2.4))], 'glow', .52, F=T)
    for s in (1, -1):
        j = b.j[s]; m.chain(g, [j['sh'], j['el'], j['wr']], [4.2, 3.6, 3.8], 'hide', k=1.6, kin=.5); m.chain(g, [j['hip'], j['knee'], j['ankle']], [4.0, 3.6, 3.4], 'hide', k=1.6, kin=.5); aim = lambda a, c: rot(math.degrees(math.atan2((c - a)[1], (c - a)[0])) - 90, 0, 0)
        for c, r, mt in ((j['sh'] + V(0, 1.6, .6 * s), (5.2, 4.4, 4.8), 'hide'), (lerp(j['el'], j['wr'], .5), (4.4, 4.8, 4.4), 'rust' if s > 0 else 'hide'), (j['wr'] + j['hand'] * 3.4, (5.4, 4.8, 5.4), 'hide'), (j['ankle'] + V(1.0, -.2, 0), (5.0, 2.6, 4.4), 'hide')): WA.boulder(m, g, c, r, mt, aim(j['wr'], j['el']) if mt == 'rust' else rot(rng.rand() * 40 - 20, rng.rand() * 60), .8, 1.4)
        h = j['wr'] + j['hand'] * 3.4; [m.paintlimb(None, h + V(4.6, 3.2, z), h + V(5.6, -3.0, z * .8), .55, .45, 'glow', only='hide') for z in (-1.8, 1.8)]; m.paintlimb(None, j['el'] + V(1, 2.6, 3.6 * s), j['el'] + V(1.6, -3.0, 4.0 * s), .6, .4, 'glow', only='hide')
    furnace(b, (8.4, 5.4, 0), 3.4, None, T); m.on(T)
    for x, z, h, r in ((-4.2, 3.0, 19.0, 2.3), (-5.6, -2.8, 21.5, 2.5)):
        q = m.group(); R = rot(12); a = V(x, 11.0, z); c = a + R @ V(0, h - 11.0, 0); m.cone(q, (a + c) / 2, (h - 11.0) / 2, r * 1.05, r * .92, 'iron', R=R, r=.2); m.cone(q, c, .8, r * 1.25, r * 1.25, 'iron', R=R, r=.2); m.cut(q, c + R @ V(0, 1.2, 0), (r * .85, 1.6, r * .85)); m.ball(m.group(), c + R @ V(0, -.2, 0), (r * .8, .7, r * .8), 'glow')
    m.on(b.HD); b.HF = b.HD; h = m.group(); WA.boulder(m, h, (0, .4, 0), (4.4, 3.8, 4.4), 'hide', rot(8, 10), 0, 1.3); WA.boulder(m, h, (1.8, 2.4, 0), (3.6, 1.6, 4.8), 'rust', rot(-8), .5, .8); jw = p['jaw']; WA.boulder(m, m.group(), (2.2, -2.8 - jw * 1.6, 0), (3.0, 1.5, 3.6), 'hide', rot(-6 * jw), .2, .7); m.paintbox(h, (4.4, .5, 0), (1.6, .85, 3.2), 'dark'); m.ball(m.group(), (2.2, -1.4 - jw * .6, 0), (2.6, .7 + jw, 3.0), 'glow'); [m.ball(m.group(), (4.1, .5, 1.6 * s), (.7, .62, .95), 'glow') for s in (1, -1)]; m.on(None)
def rotcap(b):
    """Old Rotcap: a hill that stood up. It has logs for arms and boulders for fists, and it keeps its own weather under the cap."""
    m = b.m; p = b.p; g = b.g; T = b.TF; t = p['t']; rng = np.random.RandomState(6); m.on(T); m.ball(g, (0, 4.4, 0), (9.0, 8.8, 9.6), 'hide'); m.ball(g, (-1.0, 1.0, 0), (9.6, 5.0, 10.0), 'hide', k=3.0); m.ball(g, (.4, 10.6, 0), (6.4, 5.0, 6.8), 'hide', k=2.4)
    m.on(None); moss(b, 40, 2.1, 'moss', 5, frame=T, keep=lambda q, n: n[1] > .15 and q[1] > 0 and not (q[0] > 5.0 and abs(q[2]) < 5.2), k=.9, part=None)
    for i in range(16): a = rng.rand() * TAU; y = rng.rand() * 9 - 2; m.ball(g, T.p(math.cos(a) * 9.0 * math.sqrt(max(.1, 1 - ((y - 3) / 9.5) ** 2)), y, math.sin(a) * 9.6 * math.sqrt(max(.1, 1 - ((y - 3) / 9.5) ** 2))), .9 + rng.rand() * .8, 'stone' if i % 3 == 0 else 'hide', k=.3)
    m.on(T); b.HF = Frame(T.p(7.0, 5.0, 0), T.R); jw = p['jaw']      # the face: two holes and a hollow log
    for s in (1, -1): m.cut(g, (8.4, 7.2, 3.1 * s), (2.2, 1.7, 1.9), 'dark', k=.4); m.ball(m.group(), (7.0, 7.1, 3.0 * s), (1.0, .95, 1.05), 'eye'); m.limb(g, (8.8, 9.6, 1.2 * s), (8.2, 8.9, 5.2 * s), 1.1, .9, 'hide', k=.8)
    m.cut(g, (9.2, 1.7 - jw * .8, 0), (3.0, 1.3 + 1.5 * jw, 3.9), 'dark', k=.4); [m.limb(m.group(), (8.3 - abs(z) * .2, 3.0, z), (8.5 - abs(z) * .2, 1.6, z), .62, .4, 'wood') for z in (-2.4, -.4, 1.7)]; [m.limb(m.group(), (8.2 - abs(z) * .2, .1 - jw * 1.8, z), (8.6 - abs(z) * .2, 1.4 - jw * 1.6, z), .62, .35, 'wood') for z in (-1.3, .8, 2.7)]
    off = p.get('cap_off', 0.)
    if off < .99:
        q = m.group(); c = V(-.4, 13.0, 0); lift = p.get('cap_up', 0.); c = c + V(-1.0 * lift, 5.0 * lift, 0); R = rot(5 + 10 * p.get('cap_tilt', 0.)); m.ball(q, c, (14.6, 9.0, 14.6), 'cap', R=R); m.cutbox(q, c - R @ V(0, 9.4, 0), (30, 8.6, 30), 'gill', R=R); rng2 = np.random.RandomState(4)
        for i in range(17): a = i * 2.4; u = math.sqrt((i + .6) / 17.5); m.paint(q, c + R @ V(math.cos(a) * 14.6 * u * .95, 9.0 * math.sqrt(max(0, 1 - (u * .95) ** 2)), math.sin(a) * 14.6 * u * .95), (1.5 + rng2.rand() * 1.2,) * 3, 'spot', only='cap')
        for i in range(20): a = TAU * i / 20; m.shade(q, c + R @ V(math.cos(a) * 9.0, -.6, math.sin(a) * 9.0), (4.4, .7, .5), -1, R=R @ rot(0, math.degrees(a)), only='gill')
        [m.chain(m.group(), [c + R @ V(math.cos(a) * 13.0, -.4, math.sin(a) * 13.0), c + R @ V(math.cos(a) * 13.2, -2.6 - (i % 3), math.sin(a) * 13.2) + V(.3 * math.sin(TAU * t + i), 0, 0)], [.55, .18], 'gill') for i, a in enumerate(np.linspace(.2, TAU, 12)[:-1])]
    for x, y, z, h, r in ((-6.6, 8.6, 6.2, 3.0, 2.2), (-8.0, 6.4, -5.0, 3.6, 2.4), (6.2, 8.8, -6.6, 2.4, 1.7), (2.4, 6.0, 9.2, 2.2, 1.8), (-9.2, 3.4, 2.0, 2.4, 1.8), (5.6, 1.2, 8.0, 1.8, 1.4)): d = unit(V(x * .5, 6, z * .5)); A = V(x, y, z); C = A + d * h; m.limb(m.group(), A - d, C, .75, .6, 'gill'); q = m.group(); R2 = rot(-x * 3, 0, z * 3); m.ball(q, C, (r, r * .8, r), 'cap', R=R2); m.cutbox(q, C - R2 @ V(0, r * .95, 0), (5, r * .84, 5), 'gill', R=R2); m.paint(q, C + V(.3, r * .7, .3), r * .32, 'spot', only='cap')
    m.on(None)
    for s in (1, -1):
        j = b.j[s]; q = m.group(); m.chain(q, [j['sh'], j['el'], j['wr']], [3.1, 2.7, 2.9], 'wood', kin=.6); m.ball(g, j['sh'], (4.0, 3.6, 3.6), 'hide', k=1.6); d = unit(j['wr'] - j['el']); [m.shade(q, lerp(j['el'], j['wr'], .5) + V(math.cos(a) * 2.8, 0, math.sin(a) * 2.8), (.35, 4.4, .35), -1, R=rot(math.degrees(math.atan2(d[1], d[0])) - 90)) for a in np.linspace(0, TAU, 9)[:-1]]; m.limb(q, lerp(j['el'], j['wr'], .3), lerp(j['el'], j['wr'], .3) + V(-1.6, 2.0, 3.4 * s), 1.0, .6, 'wood', k=.4); [m.ball(m.group(), lerp(j['sh'], j['el'], .6) + V(0, 2.2, 1.4 * s), (2.4, 1.2, 2.2), 'moss')]
        c = j['wr'] + j['hand'] * 3.8; f = m.group(); WA.boulder(m, f, c, (5.0, 4.6, 5.0), 'stone', rot(12, 20), 0, 1.8); [m.shade(f, c + V(4.4, .6 - i * .2, z), (.8, 3.4, .4), -1) for i, z in enumerate((-1.7, 0, 1.7))]; m.ball(m.group(), c + V(-1.0, 4.0, 1.0 * s), (2.8, 1.2, 2.4), 'moss')
        l = m.group(); m.chain(l, [j['hip'] + V(0, -1.0, 0), j['knee'], j['ankle']], [4.2, 3.8, 3.8], 'wood', kin=.6); [m.limb(l, j['ankle'] + V(math.cos(a) * 2.6, .2, math.sin(a) * 2.6), j['ankle'] + V(math.cos(a) * 5.8, -1.0, math.sin(a) * 5.2), 1.4, .5, 'wood', k=.8) for a in np.linspace(-1.6, 1.6, 5)]
def ironwarden(b):
    """The Iron Warden: it was built to keep a door shut, and nobody told it the door is gone."""
    m = b.m; p = b.p; g = b.g; T = b.TF; m.on(T); m.ball(g, (0, 1.4, 0), (5.0, 4.4, 5.4), 'dark'); m.ball(g, (.4, 8.0, 0), (7.4, 6.8, 8.6), 'plate', k=.8); m.ball(g, (-2.6, 11.0, 0), (6.0, 5.0, 7.0), 'plate', k=2.0)
    for i in range(3): m.cone(m.group(), (.2, 4.6 - i * 2.0, 0), 1.25, 1.04, .98, 'plate2' if i % 2 else 'plate', sx=6.6 - i * .4, sz=7.2 - i * .5, r=.4)      # bands round the belly
    m.shade(g, (7.0, 9.4, 0), (1.6, 5.0, .4), -2); [m.ball(m.group(), (7.3 - abs(z) * .24, 11.6 - q * 2.4, z), .62, 'rivet') for z in (-3.6, -2.0, 2.0, 3.6) for q in (0, 1)]; furnace(b, (7.0, 6.0, 0), 2.1, None, T); m.on(T); [m.limb(m.group(), (-7.4, 8.6 - i * 2.2, z), (-9.6, 10.4 - i * 2.2, z), 1.15, 1.0, 'plate2') for z in (-2.6, 2.6) for i in range(2)]; m.on(None)
    for s in (1, -1):
        j = b.j[s]; q = m.group(); m.chain(q, [j['sh'], j['el'], j['wr']], [3.2, 2.8, 3.0], 'dark', kin=.4); m.chain(q, [j['hip'], j['knee'], j['ankle']], [3.2, 2.9, 2.8], 'dark', kin=.4)
        a = m.group(); m.ball(a, j['sh'] + V(0, 1.4, .8 * s), (5.4, 4.6, 5.0), 'plate'); m.cutbox(a, j['sh'] + V(0, -4.6, .8 * s), (8, 3.0, 8)); m.ring(m.group(), j['sh'] + V(0, -1.3, .8 * s), 5.1, 4.7, .55, 'plate2'); [m.limb(m.group(), j['sh'] + V(x, 4.6, 1.4 * s), j['sh'] + V(x * 1.2 - .4, 7.6, 2.4 * s), 1.0, .2, 'plate2') for x in (-2.4, 0, 2.4)]
        m.limb(m.group(), lerp(j['el'], j['wr'], .12), j['wr'], 3.7, 4.3, 'plate'); d = unit(j['wr'] - j['el']); [m.ring(m.group(), lerp(j['el'], j['wr'], u), r, r, .55, 'plate2', R=rot(math.degrees(math.atan2(d[1], d[0])) - 90)) for u, r in ((.18, 3.9), (.95, 4.4))]; f = m.group(); c = j['wr'] + j['hand'] * 4.2; WA.boulder(m, f, c, (4.4, 4.2, 4.6), 'plate', rot(math.degrees(math.atan2(d[1], d[0])) + 90), 0, 1.3); [m.shade(f, c + V(4.0, 0, z), (1.2, 4.4, .42), -2) for z in (-2.0, 0, 2.0)]
        m.limb(m.group(), lerp(j['knee'], j['ankle'], .05), j['ankle'], 3.3, 3.8, 'plate'); m.ball(m.group(), j['knee'] + V(1.4, .6, 0), (2.4, 2.4, 2.6), 'plate2'); WA.boulder(m, m.group(), j['ankle'] + V(1.2, -.4, 0), (4.8, 2.0, 3.9), 'plate', None, 0, .9)
    m.on(b.HD); b.HF = b.HD; h = m.group(); m.ball(h, (0, .4, 0), (4.4, 4.4, 4.3), 'plate'); m.ball(h, (1.4, -2.2 - p['jaw'] * .8, 0), (3.8, 2.6, 3.8), 'plate', k=.7); m.limb(m.group(), (-1.4, 4.6, 0), (3.6, 3.0, 0), 1.0, 1.1, 'plate2'); m.limb(m.group(), (3.4, 3.4, 0), (5.6, 7.4, 0), 1.2, .18, 'plate2'); m.paintbox(h, (4.4, .7, 0), (2.0, .95, 3.4), 'black'); m.ball(m.group(), (3.5, .7, 0), (.8, .5, 2.7), 'eye'); [m.shade(h, (4.6, -2.4, z), (1.4, 1.6, .3), -2) for z in (-1.4, -.5, .5, 1.4)]; [m.limb(m.group(), (0, 1.4, 4.0 * s), (-.6, 4.6, 6.4 * s), 1.2, .2, 'plate2') for s in (1, -1)]; m.on(None)



# ==================================================================== frogs, birds, a serpent
def greatgulper(b):
    """The Great Gulper: it swallowed the ferry, and the landing is still on its back, lantern and all."""
    m, p = b.m, b.p; g = b.g; T = b.T; ex = p['move']; j = p['jaw']; pou = p.get('pouch', 0.); t = p['t']; m.on(T); y = 5.8 * b.sy; br = math.sin(TAU * t) if p['anim'] == 'idle' else 0.
    m.ball(g, (-.6, y, 0), b.s(8.4, 5.9, 7.4), 'hide', R=rot(18 - 10 * ex)); m.ball(g, (-1.0, y - 2.2, 0), b.s(7.6, 4.0, 7.8), 'hide', k=2.4); up = 14. * j; H = b.HF = Frame(T.p(1.4 * b.sx, y + 1.2, 0), T.R @ rot(p['head'] + up)); m.on(H)
    m.ball(g, (3.2, 1.6, 0), (5.6, 3.3, 6.7), 'hide', k=2.2); q = b.jawg = m.group(); D = Frame(H.p(0, 0, 0), H.R @ rot(-up * 1.0 - 30. * j)); m.on(D); m.ball(q, (3.4, -1.6, 0), (5.5, 2.7 + .5 * max(0., br), 6.5), 'under'); m.ball(q, (1.4, -3.0 - 1.2 * pou, 0), (4.6 + 1.6 * pou, 2.6 + .7 * max(0., br) + 2.6 * pou, 5.8 + 1.8 * pou), 'under', k=1.6)
    if j > .12: m.ball(m.group(), (2.6, .1, 0), (5.2, .9 + 1.1 * j, 5.7), 'maw'); m.ball(m.group(), (4.0, .6 + .5 * j, 0), (3.4, .7, 2.3), 'tongue')
    for i in range(11): a = math.radians(-75 + 15 * i); z = math.sin(a); x = math.cos(a); m.on(H); m.limb(m.group(), (3.2 + 5.0 * x, .4, 6.1 * z), (3.2 + 5.3 * x, -1.5, 6.4 * z), .58, .16, 'fang'); m.on(D); i % 2 and m.limb(m.group(), (3.4 + 4.7 * x, .2, 5.8 * z), (3.4 + 4.9 * x, 1.7, 6.0 * z), .5, .15, 'fang')
    m.on(H)
    for s in (1, -1): m.ball(g, (2.6, 4.8, 4.0 * s), (2.7, 2.5, 2.3), 'hide', k=1.0); ball_eye(b, (3.6, 5.4, 4.5 * s), 1.95, (1, .12, .55 * s), pupil=.40, F=H, slit=False, lid='hide'); m.on(H); m.chain(m.group(), [(2.0, 7.4, 5.4 * s), (4.4, 7.0, 4.6 * s), (5.4, 6.3, 3.0 * s)], [.7, .85, .5], 'hide'); m.paint(g, (8.0, 2.6, 1.3 * s), .6, 'dark', only='hide')
    m.on(None); spots(b, 26, 1.1, 'wart', 3, frame=T, part=None, keep=lambda q_, n: n[1] > .1); rng = np.random.RandomState(8); K = skin(b, 26, 13, T, lambda q_, n: n[1] > .2, None, None); [m.ball(g, T.p(*(q_ + n * .1)), .7 + rng.rand() * .7, 'hide', k=.35) for q_, n in K]
    for s in (1, -1):
        hip = T.p(-4.2, 4.0 * b.sy, 4.4 * s); kn = lerp(T.p(.6, 5.8, 8.6 * s), T.p(-8.4, 3.2, 5.4 * s), ex); an = lerp(V(-4.6 + p['fwd'] * .2, 1.6 + p['air'], 8.6 * s), T.p(-13.6, 1.2, 5.0 * s), ex); to = lerp(an + V(4.4, -.8, 1.0 * s), an + V(-4.0, -2.0, .5 * s), ex); m.chain(g, [hip, kn, an, to], [3.6, 3.0, 1.9, 1.3], 'hide', k=2.0, kin=.8); [m.limb(g, to, to + V(2.6 if ex < .5 else -2.6, -.3, z * 1.9), .85, .5, 'hide', k=.4) for z in (-1, 0, 1)]
        A = T.p(4.0, 3.4 * b.sy, 5.6 * s); W = lerp(V(5.6 + p['fwd'] * .4, 1.1 + p['air'], 7.8 * s), T.p(7.0, 1.4, 6.6 * s), ex); m.chain(g, [A, (A + W) / 2 + V(-1.0, .5, 1.2 * s), W], [2.3, 1.9, 1.5], 'hide', k=1.6, kin=.7); [m.limb(g, W, W + V(2.4, -.5, z * 1.5), .8, .5, 'hide', k=.4) for z in (-1, 0, 1)]
    # the landing on its back
    F = Frame(T.p(-3.4, y + 4.6 * b.sy, 0), T.R @ rot(12)); m.on(F); [m.box(m.group(), (-4.4 + i * 1.75, .9 + .16 * ((i * 7) % 3), .5 * ((i * 5) % 3 - 1)), (.72, .42, 5.0 - .6 * ((i * 3) % 3)), 'wood' if i % 3 else 'wood2', r=.12) for i in range(6)]; [m.limb(m.group(), (-4.6, .3, z), (4.6, .3, z), .6, .6, 'wood2') for z in (-3.2, 3.2)]; [m.limb(m.group(), (x, -1.4, z), (x - .2, h, z * 1.05), .72, .62, 'wood') for x, z, h in ((-4.6, 4.4, 4.6), (-4.4, -4.4, 3.2), (2.8, -4.6, 2.6))]
    q = m.group(); m.limb(q, (-4.8, .4, 4.6), (-5.2, 9.4, 4.8), .72, .6, 'wood'); m.limb(q, (-5.2, 9.0, 4.8), (-1.8, 9.6, 4.8), .55, .45, 'wood'); sw = .7 * math.sin(TAU * t); m.limb(m.group(), (-2.0, 9.4, 4.8), (-2.0 + sw * .5, 7.9, 4.8), .24, .24, 'iron'); c = V(-2.0 + sw, 6.2, 4.8); m.box(m.group(), c, (1.15, 1.4, 1.15), 'lamp', r=.3); m.cone(m.group(), c + V(0, 1.7, 0), .4, 1.6, .7, 'iron', r=.1); m.cone(m.group(), c - V(0, 1.6, 0), .3, 1.4, 1.4, 'iron', r=.1)
    [m.ball(m.group(), (x, .4, z), (r, r * .5, r), 'moss') for x, z, r in ((-6.0, 0, 2.4), (4.8, 2.4, 2.2), (4.2, -3.0, 1.8), (-3.0, 5.6, 1.8))]; m.on(None)
def blackwing(b):
    """Black Wing: mother of the murder. She wears what the others bring her."""
    m = b.m; T = b.T; g = b.g; A, E = b.N; t = b.p['t']; H = b.HF; r = b.o['body']; fur(b, 40, 2.6, .62, 'hide', (-1, -.55, 0), 1, frame=T, part=None, keep=lambda q, n: q[0] > -5.0 and abs(q[2]) < 3.4 or n[1] < -.1, stand=.22); q = m.group(); d = unit(E - A)
    for i in range(16): a = TAU * i / 16; u = (i % 3) / 3; c = lerp(A, E, .35 + .5 * u); w = V(0, math.cos(a), math.sin(a)); w = unit(w - d * w.dot(d)); m.limb(q, c + w * 2.1, c + w * 3.4 - d * 3.0 + V(-.4, -1.0, 0), .95, .16, 'hide', k=.4)      # her ruff
    m.on(H); hr = b.o['hr']; [m.limb(g, (-.4 - i * .7, hr * .85, z), (-3.6 - i * .9, hr * (1.7 - i * .32), z * 2.0), .75, .14, 'hide', k=.4) for i in range(3) for z in (-.9, .9)]; m.on(None)
    for s in (1, -1): ball_eye(b, (hr * .52, hr * .22, hr * .74 * s), .82, (.4, .1, s), pupil=.42, F=H, lid='hide'); m.on(H); m.limb(m.group(), (hr * .95, hr * .42, hr * .62 * s), (hr * .1, hr * .80, hr * .88 * s), .5, .3, 'hide'); m.on(None)
    P = [T.p(r[0] * .40 + math.cos(a) * 3.6, r[1] * .10 - 2.2 + math.cos(a) * -1.0, math.sin(a) * 4.0) for a in np.linspace(-1.9, 1.9, 9)]; k = m.group(); m.chain(k, P, [.42] * 9, 'gold', kin=.2); [m.ball(m.group(), P[i] + V(.5, -1.0 - .2 * math.sin(TAU * t + i), 0), (.42, .95, .95), 'gold' if i % 2 else 'gem') for i in (2, 3, 4, 5, 6)]      # what they brought her
    for f in b.paws: [m.limb(m.group(), f + V(1.7, -.1, z), f + V(3.2, -.4, z * 1.35), .42, .12, 'claw') for z in (-1.0, 0, 1.0)]; m.ring(m.group(), f + V(-.1, 1.8, 0), .8, .8, .34, 'gold')
def lichowl(b):
    """The Lich Owl: it read every book in the vault, and went on reading after it died."""
    m = b.m; T = b.T; g = b.g; H = b.HF; hr = b.o['hr']; t = b.p['t']; m.on(H); [m.limb(g, (-.1 * hr, hr * .62, hr * .55 * s), (-.42 * hr, hr * 1.7, hr * 1.05 * s), 1.2, .2, 'hide', k=.6) for s in (1, -1)]; f = m.group()
    for s in (1, -1): m.ball(f, (hr * .60, .10 * hr, hr * .42 * s), (hr * .50, hr * .62, hr * .52), 'mask'); m.ring(m.group(), (hr * 1.04, .14 * hr, hr * .44 * s), hr * .37, hr * .37, .34, 'gold', R=rot(90, -18 * s)); ball_eye(b, (hr * .90, .14 * hr, hr * .42 * s), hr * .30, (1, 0, .2 * s), pupil=.30, F=H); m.on(H)
    m.limb(m.group(), (hr * 1.06, .14 * hr, -hr * .10), (hr * 1.06, .14 * hr, hr * .10), .3, .3, 'gold'); c = V(-.1, hr * .98, 0); q = m.group(); m.cone(q, c, .9, hr * .74, hr * .70, 'cap', r=.2); m.box(q, c + V(0, 1.2, 0), (hr * 1.02, .32, hr * 1.02), 'cap', R=rot(4, 45), r=.1); e = c + V(hr * .2, 1.4, hr * 1.36); m.limb(m.group(), c + V(0, 1.6, 0), e, .24, .24, 'gold'); m.limb(m.group(), e, e + V(.4 * math.sin(TAU * t), -2.6, 0), .3, .62, 'gold'); m.on(None)
    fur(b, 34, 2.0, .5, 'hide', (-.2, -1, 0), 1, frame=T, part=None, keep=lambda q_, n: abs(q_[2]) < 3.6, stand=.12); r = b.o['body']; k = m.group(); base = b.C + V(0, -r[1] * .55, 0)      # below the waist it is only light
    for i in range(9): a = TAU * i / 9; w = math.sin(TAU * (t * 2 + i * .29)); A = base + V(math.cos(a) * 2.8, .8, math.sin(a) * 3.0); m.chain(k, [A, A + V(-1.0 + w * .4, -3.8, math.sin(a) * .4), A + V(-2.4 + w * 1.2, -7.6 - (i % 3) * 1.4, math.sin(a) * -.4)], [1.7, 1.3, .16], 'ghost', k=1.0, kin=.6)
    op = .5 + .5 * math.sin(TAU * t); B = T.p(r[0] * .2, -r[1] * 1.0, 0); c = V(b.C[0] + 8.4, b.C[1] - 1.8 + op * .8, 0); R = rot(28, 0, 0); q = m.group(); [m.box(q, c + R @ V(0, .1, 1.9 * s), (2.5, .30, 1.9), 'book', R=R @ rx(math.radians(-16 * s)), r=.1) for s in (1, -1)]; p_ = m.group(); [m.box(p_, c + R @ V(0, .55, 1.75 * s), (2.2, .34, 1.7), 'page', R=R @ rx(math.radians(-16 * s)), r=.1) for s in (1, -1)]; [m.shade(p_, c + R @ V(1.2 - i * 1.0, .9, 1.8 * s), (.22, .6, 1.3), -2, R=R) for i in range(3) for s in (1, -1)]; m.ball(m.group(), c + V(0, 2.6 + op * .4, 0), .75, 'ghost')
def wyrm(b):
    """The Burrowing Wyrm: plate on plate, and thorns along the back of it for whoever digs from above."""
    m = b.m; SO.snake(b, 3.5, 50., 15., amp=7.2, tail=.7, n=24); g = b.g; P, R = b.P, b.Rr; n = len(P); k = m.group()
    for i in range(1, n - 2): d = unit(P[i] - P[i + 1]); up = unit(V(0, 1, 0) - d * d[1]) if abs(d[1]) < .85 else V(-1, 0, 0); m.shade(g, P[i], (.42, R[i] * 1.3, R[i] * 1.3), -1, R=rot(math.degrees(math.atan2(d[1], d[0])), 0)); i % 2 == 0 and m.paint(g, P[i] + up * R[i] * .75, (R[i] * .62, R[i] * .62, R[i] * .95), 'plate', only='hide'); i % 2 and m.limb(k, P[i] + up * R[i] * .7, P[i] + up * (R[i] + 3.2 * (1 - i / n)) - d * 1.8, 1.25 * (1 - .5 * i / n), .16, 'horn')
    for i in range(3, n - 4, 3): [m.limb(k, P[i] + V(0, .2, R[i] * .8 * s), P[i] + V(-1.6, 1.2, (R[i] + 1.8) * s), .8, .14, 'horn') for s in (1, -1)]
    H = b.HF; q = 3.5 / 3.0; m.on(H); [m.chain(m.group(), [(-.6, 1.8 * q, (1.2 + i * .5) * s), (-3.6, 3.4 * q - i * 1.4, (2.2 + i * 1.1) * s), (-6.6, 3.2 * q - i * 2.2, (2.4 + i * 1.6) * s)], [1.1, .85, .16], 'horn') for s in (1, -1) for i in range(3)]; m.limb(m.group(), (4.8 * q, 1.0, 0), (6.4 * q, 3.4, 0), .85, .14, 'horn'); j = b.p['jaw']
    [m.limb(m.group(), (x * q, -.5, z * q * s), (x * q + .1, -1.9, z * q * s), .42, .14, 'fang') for x, z in ((5.6, .8), (4.4, 1.4), (3.2, 1.7)) for s in (1, -1)]; m.on(None); [ball_eye(b, (2.9 * q, 1.3 * q, 2.3 * q * s), .95, (.7, .2, s), pupil=.42, F=H, slit=True, lid='hide') for s in (1, -1)]; [(m.on(H), m.limb(m.group(), (4.4 * q, 1.9 * q, 1.7 * q * s), (1.6 * q, 2.6 * q, 2.6 * q * s), .55, .4, 'hide'), m.on(None)) for s in (1, -1)]


# ==================================================================== what has no bones
def kingslime(b):
    """The Slime King: whoever tried to take his crown is still in there."""
    m, g, p = b.m, b.g, b.p; T = b.T; t = p['t']; S = lambda *q: T.p(*b.s(*q)); air = p['air'] > 1.
    of = max(p.get('off', 0.), min(1., p['air'] / 3.)); bx = 12.2 - 3.6 * of      # off the ground there is no puddle under him
    m.ball(g, S(0, 6.0, 0), b.s(10.6, 7.8, 10.0), 'hide'); m.ball(g, S(1.2, 11.2, 0), b.s(7.0, 5.6, 6.8), 'hide', k=3.6); m.ball(g, S(-1.0 + of, 1.6 + 1.4 * of, 0), b.s(bx, 3.2 + .8 * of, bx * .95), 'hide', k=3.2); rng = np.random.RandomState(4)
    for i in range(11): a = TAU * i / 11 + .3; w = .5 * math.sin(TAU * (t + i * .3)); m.ball(g, V(b.C[0], .9 + p['air'] + 1.6 * of, 0) + V(math.cos(a) * (bx - .2 + w) * b.sx * (1 - .16 * of), 0, math.sin(a) * (bx - .8 + w) * b.sx * (1 - .16 * of)), (2.8 + rng.rand() * 1.4, 1.5 + .6 * of, 2.8 + rng.rand() * 1.4), 'hide', k=2.0)
    for a, y, l in ((.9, 9.0, 4.6), (-1.1, 8.4, 5.4), (2.3, 9.6, 5.0), (3.6, 8.8, 4.0), (-2.4, 9.4, 5.6)): c = S(math.cos(a) * 9.4, y - 2.4, math.sin(a) * 9.0); m.limb(g, c, c + V(math.cos(a) * .6, -l * b.sy, math.sin(a) * .6), 1.5, 1.1, 'hide', k=.9)
    m.cutbox(g, (0, -4 + p['air'], 0), (40, 4.0, 40)); m.shade(g, S(1.0, 2.6, 0), b.s(9.2, 2.6, 9.4), 1); [m.shade(g, S(-1.8, 14.2, 3.6 * s), b.s(2.0, 1.3, 1.7), 2) for s in (1, -1)]; m.shade(g, S(-5.4, 9.2, 5.8), b.s(1.2, 1.0, 1.0), 2)
    [m.ball(m.group(), S(x, y + .5 * math.sin(TAU * (t + x)), z), r, 'hide') for x, y, z, r in ((-11.0, 8.6, 3.0, 1.1), (-12.4, 5.4, -2.4, .8))]      # drops that follow him about
    # a skull in him, seen through his side
    for s in (1, -1): c = S(-4.6, 6.2, 8.6 * s); q = lambda v, r_, mt, tn=None: m.paint(g, c + V(v), r_, mt, only='hide'); q((0, .8, 0), (2.1, 1.9, 2.4), 'in'); q((.2, -1.2, 0), (1.3, 1.0, 2.4), 'in'); m.paint(g, c + V(-.75, .7, 0), (.62, .7, 2.6), 'in2', only='in'); m.paint(g, c + V(1.0, .7, 0), (.62, .7, 2.6), 'in2', only='in')
    H = b.HF = Frame(S(6.4, 9.0, 0), T.R); j = p['jaw']; big = S(7.3, 12.0, 2.4); f0 = m.f
    ball_eye(b, S(7.0, 12.0, 2.7), 2.15, (1, -.05, .25), pupil=.42, lid='hide'); ball_eye(b, S(7.2, 11.6, -2.6), 1.75, (1, -.05, -.25), pupil=.42, lid='hide'); ball_eye(b, S(6.0, 14.6, .2), 1.15, (1, .12, 0), pupil=.45, lid='hide'); [m.limb(m.group(), S(8.6, 13.4, 1.1 * s), S(6.6, 14.6 + .3 * (s > 0), 4.8 * s), .9, .5, 'hide') for s in (1, -1)]
    c = S(9.6, 6.4 - j * .8, 0); m.cut(g, c, (3.2, (1.0 + 2.1 * j) * b.sy, 6.2 * b.sx), 'maw', k=.5); m.ball(m.group(), S(7.2, 6.0 - j, 0), (2.4, .7 + 1.5 * j, 5.2), 'maw')
    for i, z in enumerate(np.linspace(-4.6, 4.6, 6)): m.limb(m.group(), S(10.0 - abs(z) * .34, 7.3 + j * .8, z), S(10.2 - abs(z) * .34, 5.4 + j * .2 - (i % 2) * .5, z), .72, .16, 'fang'); i in (1, 3, 4) and m.limb(m.group(), S(9.8 - abs(z) * .32, 5.2 - j * 2.4, z + .8), S(10.0 - abs(z) * .32, 6.8 - j * 1.6, z + .8), .62, .16, 'fang')
    k = m.group(); R = T.R @ rot(9 + 3 * math.sin(TAU * t)); c = S(.4, 16.4, 0); m.cone(k, c, 1.25, 4.5, 4.9, 'crown', R=R, r=.25); [m.limb(k, c + R @ V(math.cos(a) * 4.4, 1.0, math.sin(a) * 4.4), c + R @ V(math.cos(a) * 5.4, 5.6, math.sin(a) * 5.4), 1.35, .22, 'crown', k=.3) for a in np.linspace(0, TAU, 8)[:-1]]; [m.ball(m.group(), c + R @ V(math.cos(a) * 5.4, 6.0, math.sin(a) * 5.4), .72, 'crown') for a in np.linspace(0, TAU, 8)[:-1]]; m.cut(k, c + R @ V(0, 2.4, 0), (3.7, 2.2, 3.7)); [m.ball(m.group(), c + R @ V(math.cos(a) * 4.7, -.1, math.sin(a) * 4.7), (.95, .85, .95), 'gem' if i % 2 else 'gem2') for i, a in enumerate(np.linspace(0, TAU, 7)[:-1])]
    if b.o.get('heir'): return
    a = S(-7.0, 10.6, 4.0); d = unit(V(-.62, .72, .34)); w = unit(np.cross(d, V(0, 0, 1))); m.limb(m.group(), a - d * 2, a + d * 5.6, .95, .85, 'steel'); q = m.group(); m.limb(q, a + d * 5.8 - w * 2.6, a + d * 5.8 + w * 2.6, .62, .62, 'crown'); m.limb(q, a + d * 5.8, a + d * 8.8, .6, .6, 'wood'); m.ball(q, a + d * 9.3, .9, 'crown'); stuck(b, (-3.0 * b.sx, 13.0 * b.sy, -5.6 * b.sx), (-.5, .75, -.6), 6.6, .4, 'wood', fletch='rag', frame=T)      # and what they came with
def tidemother(b):
    """The Tide Mother: older than the harbor. Her shell has a ring for every wreck."""
    m, g, p = b.m, b.g, b.p; T = b.T; t = p['t']; tuck = p.get('tuck', 0.); sp = p.get('spin', 0.) * 0.; m.on(T); c = V(-4.6, 13.2, 0); R = rot(-8); sh = m.group(); m.ball(sh, c, (10.8, 10.4, 6.0), 'shell', R=R); m.ball(sh, c + V(6.8, -5.0, 0), (6.2, 5.4, 5.9), 'shell', k=3.0, R=rot(-30)); n = 44
    for s in (1, -1):
        for i in range(n): u = i / (n - 1); a = math.radians(-40 + 800 * u); r = 10.0 * (1 - u) ** .82 + .6; x, y = math.cos(a) * r, math.sin(a) * r; z = 6.0 * math.sqrt(max(0, 1 - (x / 10.8) ** 2 - (y / 10.4) ** 2)); m.shade(sh, c + R @ V(x, y, z * s), (.75, .75, 1.1), -2 if u < .85 else -1)
        for i in range(11): a = math.radians(8 + i * 21); r0, r1 = 10.4, 6.6; P = [c + R @ V(math.cos(a + d_) * r, math.sin(a + d_) * r * .96, 6.0 * math.sqrt(max(0, 1 - (r / 10.8) ** 2)) * s) for d_, r in ((0, r0), (.10, 9.0), (.24, r1))]; m.paintlimb(sh, P[0], P[1], 1.35, 1.05, 'stripe', only='shell'); m.paintlimb(sh, P[1], P[2], 1.05, .3, 'stripe', only='shell')
    [m.ball(m.group(), c + R @ V(math.cos(a) * 10.4, math.sin(a) * 10.0, z), r, 'coral' if i % 2 else 'barn') for i, (a, z, r) in enumerate(((1.7, 1.4, 1.3), (2.2, -1.6, 1.1), (2.6, 1.6, 1.4), (1.2, -1.4, 1.0), (3.0, -.6, 1.2)))]; [m.limb(m.group(), c + R @ V(math.cos(a) * 9.8, math.sin(a) * 9.4, z), c + R @ V(math.cos(a) * 14.4, math.sin(a) * 14.0, z * 1.8), .85, .4, 'coral') for a, z in ((1.9, .6), (1.75, 1.8), (2.05, -.8))]
    # herself: a hood, two old eyes, and arms
    pull = 5.4 * tuck; hd = V(5.6 - pull, 6.6 + .8 * tuck, 0); m.ball(g, hd, (5.6, 5.0, 5.4), 'hide', R=rot(-16)); m.ball(g, hd + V(-2.4, 2.8, 0), (5.2, 3.6, 5.0), 'hood', k=1.4, R=rot(-30)); m.ball(g, hd + V(2.8, -2.0, 0), (3.8, 3.4, 4.4), 'hide', k=1.8); b.HF = Frame(T.p(*(hd + V(1.0, 0, 0))), T.R)
    for s in (1, -1): ball_eye(b, hd + V(2.5, .9, 4.0 * s), 1.9, (.75, .02, .8 * s), pupil=.36, F=T, ring='eye2', lid='hide'); m.on(T); m.chain(m.group(), [hd + V(4.6, 2.2, 3.0 * s), hd + V(3.0, 3.0, 4.8 * s), hd + V(.6, 2.6, 5.4 * s)], [.6, .8, .5], 'hood')
    for i in range(5): q = hd + V(-2.0 + i * .9, 6.0 - abs(i - 2) * .5, 0); m.limb(m.group(), q + V(-1.2, -1.6, (i - 2) * 1.5), q + V(-2.2, 2.4 - abs(i - 2) * .5, (i - 2) * 2.4), .8, .25, 'coral')      # coral for a crown
    j = p['jaw']; m.ball(m.group(), hd + V(6.0, -2.6, 0), (1.5, 1.1 + .6 * j, 1.2), 'beak'); m.on(None); reach = p.get('reach', 0.); hi = p.get('hoist', 0.)
    for i in range(8):
        s = 1 if i % 2 else -1; k = i // 2; a = math.radians((18, 44, 74, 108)[k]) * s; A = T.p(*(hd + V(4.0 - k * 1.2, -3.0, (1.2 + k * .9) * s))); wv = lambda u, i=i: math.sin(TAU * (t - u * .8 + i * .27)) * (.5 + 1.8 * u); far = (12.4 - k * 1.0) * (1 - .62 * tuck) + reach * 5.0 * (k < 2); P = []
        for q in range(8): u = q / 7; d = V(math.cos(a), 0, math.sin(a)); gy = 1.0 + 1.6 * max(0., u - .72) * 9 * (.4 + .6 * ((i * 3) % 4) / 3); y = A[1] * (1 - _smooth(min(1., u * 1.7))) + gy * _smooth(min(1., u * 1.7)) + hi * (k < 2) * 13. * _smooth(u) - 0.; P.append(V(A[0], 0, A[2]) + d * far * _smooth(min(1., u * 1.25)) * (1 - .22 * max(0., u - .7) * 3.3) + V(0, y, 0) + V(-d[2], 0, d[0]) * wv(u) * (1 - hi * .3) + V(0, max(0., wv(u)) * .3, 0))
        rr = [2.2, 2.05, 1.8, 1.5, 1.2, .95, .7, .3]; m.chain(g if k > 1 else m.group(), P, rr, 'hide', k=1.0 if k > 1 else 0., kin=.7); [m.ball(m.group(), P[q] + V(.4, -.2, .9 * rr[q] * s), rr[q] * .42, 'sucker') for q in (2, 3, 4, 5)]
def eldermorel(b):
    """The Elder Morel: it has not moved in four hundred years, and everything in the Hollows grows from its roots."""
    m, g, p = b.m, b.g, b.p; T = b.T; t = p['t']; m.on(T); rng = np.random.RandomState(5); br = 1 + .02 * math.sin(TAU * t) + p.get('puff', 0.) * .16; m.cone(g, (0, 8.0, 0), 8.0, 7.0 * br, 5.4 * br, 'hide', r=1.2); m.ball(g, (0, 3.0, 0), (8.0 * br, 4.6, 8.0 * br), 'hide', k=2.6)
    for i in range(13): a = TAU * i / 13; m.shade(g, (math.cos(a) * 6.6, 7.6, math.sin(a) * 6.6), (.55, 6.6, .55), -1); m.limb(g, (math.cos(a + .2) * 5.4, 13.0, math.sin(a + .2) * 5.4), (math.cos(a + .2) * 7.4, 1.6, math.sin(a + .2) * 7.4), .7, 1.3, 'hide', k=.9)
    b.HF = Frame(T.p(6.0, 9.4, 0), T.R); j = p['jaw']; an = p.get('glare', 0.)
    for s in (1, -1): m.cut(g, (6.6, 11.0, 2.7 * s), (1.9, 1.35, 1.7), 'dark', k=.4); m.ball(m.group(), (5.4, 10.9, 2.6 * s), (.95, .85 + .25 * an, .95), 'eye'); m.limb(g, (7.0, 12.6 - .5 * an, 1.0 * s), (5.4, 13.1, 4.9 * s), 1.05, .85, 'hide', k=.7)
    m.limb(g, (6.6, 11.0, 0), (8.0, 8.2, 0), 1.1, 1.5, 'hide', k=.8); m.cut(g, (7.6, 5.2 - j * .9, 0), (2.6, .9 + 1.9 * j, 2.9 + .5 * j), 'dark', k=.4)
    be = m.group()
    for i in range(17): z = (i - 8) * .46; l = (6.6 - abs(z) * 1.05) * (.82 + .18 * ((i * 7) % 5) / 2); w = .35 * math.sin(TAU * (t + i * .17)); A = V(8.0 - abs(z) * .40, 3.9 - j * 2.7 + (1.5 if abs(z) > 2.4 else 0.) + abs(z) * .10, z); m.chain(be, [A, A + V(.8 + w * .4, -l * .5, z * .10), A + V(.1 + w, -l, z * .16)], [.60, .50, .12], 'beard', k=.12, kin=.4)
    for s in (1, -1): m.chain(m.group(), [(8.4, 7.4, .5 * s), (8.6, 6.6, 2.4 * s), (7.6, 4.6 - .3 * math.sin(TAU * t), 4.2 * s)], [.75, .70, .14], 'beard', kin=.6)
    # the cap: pits and ridges, a light in some of the pits
    q = m.group(); c = V(0, 21.5, 0); tl = rot(p.get('sway', 0.) * 6); r = (9.6 * br, 11.0, 9.6 * br); m.ball(q, c, r, 'cap', R=tl); m.ball(q, c + V(0, -5.6, 0), (8.6 * br, 5.4, 8.6 * br), 'cap', k=2.6, R=tl); m.cutbox(q, c + V(0, -15.0, 0), (20, 5.4, 20), 'gill'); K = 7
    for k in range(K):
        la = math.radians(-34 + 108 * k / (K - 1)); nn = max(3, int(round(13 * math.cos(la)))); 
        for i in range(nn):
            a = TAU * (i + .5 * (k % 2)) / nn; d = V(math.cos(la) * math.cos(a), math.sin(la), math.cos(la) * math.sin(a)); w = c + tl @ (d * V(r)); sz = 2.0 * (.62 + .38 * math.cos(la)); m.cut(q, w + tl @ d * .9, (sz, sz * 1.18, sz), 'pit', k=.25, R=None); (i * 7 + k * 3) % 5 == 0 and m.ball(m.group(), w - tl @ d * .9, sz * .42, 'glow')
    m.on(None)
    for i in range(10): a = TAU * (i + .3) / 10; l = 12.0 + 3.0 * ((i * 5) % 4) / 3; w = math.sin(TAU * (t + i * .21)) * (.5 + 2.0 * p.get('writhe', 0.)); A = V(math.cos(a) * 6.0, 2.2, math.sin(a) * 6.0); m.chain(g, [A, V(math.cos(a + .1) * l * .66, 1.5 + max(0., w) * .6, math.sin(a + .1) * l * .66), V(math.cos(a + .22) * l, .5 + max(0., w), math.sin(a + .22) * l)], [2.3, 1.6, .3], 'hide', k=1.4, kin=1.0)
    for a, d, h, r_ in ((.7, 11.4, 2.6, 1.8), (1.3, 10.2, 3.6, 2.2), (-.9, 11.0, 3.0, 2.0), (-1.5, 12.0, 2.0, 1.5), (2.5, 11.4, 3.4, 2.1), (3.6, 11.0, 2.8, 1.8), (.1, 13.0, 1.8, 1.3)): A = V(math.cos(a) * d, .4, math.sin(a) * d); C = A + V(math.cos(a) * .5, h, math.sin(a) * .5); m.limb(m.group(), A, C, .7, .55, 'beard'); u = m.group(); m.ball(u, C, (r_, r_ * .8, r_), 'capl'); m.cutbox(u, C - V(0, r_ * .95, 0), (5, r_ * .84, 5), 'glow')



# ==================================================================== lords who stand like people
@FO.head
def h_jack(b, k):
    """A pumpkin with a fire in it, under a hat that has seen every harvest."""
    m = b.m; j = b.p['jaw']; h = m.group(); r = 5.6 * k; b.HF = b.HD; t = b.p['t']; fl = 1 + .06 * math.sin(TAU * t * 2)
    m.ball(h, (0, .2 * k, 0), (r * .98, r * .88, r * 1.04), 'gourd'); [m.shade(h, (math.cos(a) * r * .98, .2 * k, math.sin(a) * r * 1.04), (.42 * k, r * .86, .42 * k), -1) for a in np.linspace(.32, TAU + .32, 11)[:-1]]; m.ball(m.group(), (r * .30, .1 * k, 0), (r * .60, r * .66, r * .74), 'glow')
    for s in (1, -1): m.cut(h, (r * .90, 1.5 * k, 2.1 * k * s), (1.9 * k, 1.25 * k * fl, 1.25 * k), 'glow', k=.15); m.cut(h, (r * .86, 2.5 * k, 3.0 * k * s), (1.8 * k, .7 * k, .8 * k), 'glow'); m.ball(m.group(), (r * .74, 1.3 * k, 1.9 * k * s), .52 * k, 'spark')
    m.cut(h, (r * 1.0, -.2 * k, 0), (1.2 * k, .7 * k, .6 * k), 'glow'); mo = (.75 + .9 * j) * k
    for i in range(7): z = (i - 3) * .98 * k; m.cut(h, (r * .92, (-2.3 + .16 * (i - 3) ** 2) * k - j * .5 * k, z), (1.9 * k, mo * (1.15 if i % 2 else .72), .66 * k), 'glow')
    m.chain(m.group(), [(0, r * .86, 0), (-.4 * k, r * 1.15, .2 * k)], [1.2 * k, .9 * k], 'vine'); q = m.group(); hb = V(-.5 * k, 4.1 * k, 0); m.cone(q, hb, .45, 1., .97, 'hat', sx=8.6 * k, sz=8.6 * k, R=rot(9), r=.35); m.chain(q, [hb + V(-.2, .4, 0), hb + V(-1.4 * k, 5.6 * k, 0), hb + V(-5.4 * k, 9.2 * k, .6 * k)], [4.3 * k, 2.4 * k, .5], 'hat', k=.9, kin=1.4); m.cone(m.group(), hb + V(-.4 * k, 1.5 * k, 0), .8 * k, 1., .9, 'band', sx=4.5 * k, sz=4.5 * k, R=rot(11), r=.1); [m.limb(m.group(), hb + V(-1.0 * k, 1.4 * k, 4.0 * k), hb + V((-3.6 - i) * k, (6.4 - i * 1.6) * k, (5.6 + i * .5) * k), .75, .2, 'feather') for i in range(2)]
def harvest(b):
    """The Harvest Warden: a scarecrow that was left out one winter too many."""
    m = b.m; p = b.p; t = p['t']; FO.folk(b); T = b.TF; rng = np.random.RandomState(4); tor = b.o['tor']
    q = m.group(); m.on(T); [m.limb(q, (math.cos(a) * 3.2, 1.4, math.sin(a) * 3.6), (math.cos(a) * 5.4 - 1.4 + .4 * math.sin(TAU * t + i), -5.4 + rng.rand() * 2.6, math.sin(a) * 6.0), 1.7, .3, 'coat', k=1.0) for i, a in enumerate(np.linspace(.75, TAU - .75, 11))]      # the tails of his coat, in rags
    for x, y, z, r, c in ((3.2, tor * .5, 2.0, 1.3, 'patch'), (3.0, tor * .25, -2.2, 1.1, 'patch2'), (-3.0, tor * .6, 1.6, 1.4, 'patch')): m.box(m.group(), (x, y, z), (.45, r, r), c, R=rot(0, 26 if x > 0 and z > 0 else (-26 if z < 0 else 0), 14), r=.1)
    r_ = m.group(); [m.limb(r_, (math.cos(a) * 1.8, tor * 1.06, math.sin(a) * 2.4), (math.cos(a) * 4.8, tor * .92 + rng.rand() * 1.6, math.sin(a) * 5.2), .85, .22, 'straw', k=.3) for a in np.linspace(0, TAU, 17)[:-1]]; m.on(None)
    for s in (1, -1):
        j = b.j[s]; q = m.group(); d = j['hand']; [m.limb(q, j['wr'] - d * .4, j['wr'] + unit(d + V(rng.rand() - .5, rng.rand() - .5, rng.rand() - .5) * 1.5) * 3.6, .62, .2, 'straw') for _ in range(9)]; [m.limb(q, j['ankle'] + V(0, 2.4, 0), j['ankle'] + V(math.cos(a) * 2.6, .2 + rng.rand(), math.sin(a) * 2.4), .6, .2, 'straw') for a in np.linspace(0, TAU, 8)[:-1]]
    if p['anim'] in ('idle', 'walk', 'wake', 'spent'): c = b.j[-1]['sh'] + V(-.6, 3.0, -1.0); k = m.group(); m.ball(k, c, (2.2, 1.6, 1.4), 'crow', R=rot(24)); m.ball(k, c + V(2.0, 1.7, 0), 1.2, 'crow', k=.5); m.limb(m.group(), c + V(2.9, 1.7, 0), c + V(4.6, 1.3, 0), .45, .14, 'beak'); m.limb(k, c + V(-1.4, -.4, 0), c + V(-4.4, -1.6, 0), .95, .5, 'crow', k=.5)      # the one crow that is not afraid of him
def colossus(b):
    """The Buried Colossus: a king's statue, sunk to the waist. The sand is not what is holding it."""
    m = b.m; p = b.p; g = b.g; T = b.TF; t = p['t']; dp = p.get('sink', 0.); m.on(T); BX = lambda c, r, mt='hide', R=None, k=.5, rr=.8, q=None: m.box(g if q is None else q, c, r, mt, k=k, R=R, r=rr)
    BX((0, 3.0, 0), (5.2, 6.4, 7.0), k=0); BX((.4, 11.4, 0), (6.4, 5.2, 9.4), k=1.6, rr=1.6); BX((-.4, 16.0, 0), (5.4, 2.4, 8.4), k=1.4, rr=1.4); m.ball(g, (4.6, 12.0, 4.2), (3.0, 3.6, 4.2), 'hide', k=1.2); m.ball(g, (4.6, 12.0, -4.2), (3.0, 3.6, 4.2), 'hide', k=1.2)
    for y, r in ((6.6, 6.0), (4.9, 5.7)): m.paintbox(g, (0, y, 0), (9, .62, 12), 'band' if y > 6 else 'band2', only='hide')
    q = m.group(); [m.ball(q, (3.6 + 2.6 * math.cos(a), 16.6 - 1.4 * math.cos(a) * 1.0, 6.2 * math.sin(a)), (1.5, 1.2, 1.5), 'band2' if i % 2 else 'band', k=.5) for i, a in enumerate(np.linspace(-1.5, 1.5, 11))]; cracks(b, [((6.4, 15.4, 5.2), (7.2, 12.2, 6.4), (6.6, 9.4, 4.8), (5.6, 5.4, 6.0)), ((1.0, 16.6, 8.4), (-.8, 13.0, 9.6), (.8, 9.4, 9.6)), ((-5.4, 15.2, 4.6), (-6.6, 11.4, 5.4), (-5.6, 8.0, 3.2))], 'crack', .42, F=T); m.on(None)
    aim = lambda a, c: rot(math.degrees(math.atan2((c - a)[1], (c - a)[0])) - 90, 0, 0)
    for s in (1, -1):
        j = b.j[s]; q = m.group(); m.box(q, j['sh'] + V(0, .8, .8 * s), (4.6, 4.2, 4.4), 'hide', r=1.6); m.box(q, lerp(j['sh'], j['el'], .62), (3.4, b.o['ua'] * .46, 3.4), 'hide', R=aim(j['el'], j['sh']), k=.8, r=1.2); f = m.group(); m.box(f, lerp(j['el'], j['wr'], .55), (3.9, b.o['fa'] * .56, 3.9), 'hide', R=aim(j['wr'], j['el']), r=1.2); m.paintbox(f, lerp(j['el'], j['wr'], .72), (6, .95, 6), 'band2', R=aim(j['wr'], j['el']), only='hide'); m.paintbox(f, lerp(j['el'], j['wr'], .90), (6, .5, 6), 'band', R=aim(j['wr'], j['el']), only='hide')
        c = j['wr'] + j['hand'] * 3.2; w = unit(np.cross(j['hand'], V(0, 0, 1))); h = m.group(); m.box(h, c, (3.6, 3.4, 4.2), 'hide', R=aim(j['wr'], j['el']), r=1.3); [m.limb(h, c + j['hand'] * 1.8 + V(0, 0, z) - w * 1.6, c + j['hand'] * 4.6 + V(0, 0, z * 1.04) + w * .4, 1.25, 1.0, 'hide', k=.25) for z in (-2.9, -.95, .95, 2.9)]; m.limb(h, c + w * 2.6 + V(0, 0, -2.2 * s), c + w * 3.6 + j['hand'] * 3.0 + V(0, 0, -2.6 * s), 1.2, .9, 'hide', k=.4)
    H = b.HD; b.HF = H; m.on(H); h = m.group(); jw = p['jaw']; m.box(h, (0, .4, 0), (4.6, 5.0, 4.8), 'hide', r=1.6); m.box(h, (1.2, -4.0 - jw * 1.6, 0), (3.6, 1.9, 3.8), 'hide', k=.4 if jw < .2 else 0., r=1.0); m.limb(h, (4.4, 1.4, 0), (5.7, -1.4, 0), .8, 1.15, 'hide', k=.6); [m.limb(h, (4.7, 2.5, .9 * s), (4.2, 2.6, 4.0 * s), .85, .7, 'hide', k=.5) for s in (1, -1)]
    jw > .15 and m.box(m.group(), (2.0, -2.4 - jw * .6, 0), (2.4, .4 + jw, 3.0), 'dark', r=.2); [m.cut(h, (4.9, 1.2, 2.2 * s), (.9, .75, 1.35), 'dark') for s in (1, -1)]; [m.ball(m.group(), (4.25, 1.2, 2.2 * s), (.62, .5, 1.0), 'eye') for s in (1, -1)]; m.paintbox(h, (4.8, -2.9, 0), (1.6, .3, 2.0), 'dark', only='hide')
    n = m.group(); m.ball(n, (-1.2, 2.4, 0), (5.2, 5.0, 6.0), 'band'); m.cutbox(n, (6.0, 0, 0), (4.6, 9, 9)); m.cutbox(n, (0, -5.6, 0), (12, 3.0, 12)); [m.chain(n, [(-.6, 2.0, 5.2 * s), (.6, -3.4, 6.0 * s), (2.2, -7.6, 4.6 * s)], [1.9, 2.3, 1.7], 'band', k=1.0) for s in (1, -1)]; [m.paintbox(n, (0, y, 0), (12, .52, 12), 'band2', only='band') for y in (-6.6, -4.4, -2.2, 0, 2.2, 4.4)]
    c = m.group(); m.cone(c, (-.2, 5.4, 0), 1.1, .96, 1.08, 'gold', sx=5.0, sz=5.3, r=.25); [m.limb(c, (-.2 + math.cos(a) * 4.6, 6.0, math.sin(a) * 5.0), (-.2 + math.cos(a) * 5.6, 10.2 - 1.6 * (i == 5), math.sin(a) * 6.0), 1.25, .3, 'gold', k=.3) for i, a in enumerate(np.linspace(0, TAU, 8)[:-1])]; m.ball(m.group(), (5.0, 5.4, 0), (.9, 1.1, 1.1), 'crack'); [m.limb(m.group(), (3.2, -5.4 - jw * 1.6 - i * 1.7, 0), (3.2 + .3 * i, -7.0 - jw * 1.6 - i * 1.7, 0), 1.2 - .12 * i, 1.05 - .12 * i, 'band2' if i % 2 else 'band') for i in range(3)]; m.on(None)
    if dp > .02: [m.cutbox(gi, (0, -31., 0), (60, 30.6, 60)) for gi in range(m.ng)]
    # the sand it stands in
    sd = m.group(); rng = np.random.RandomState(4); bx = p['fwd'] * .15; m.ball(sd, (bx, -.6, 0), (15.0, 4.2, 14.6), 'sand'); m.ball(sd, (bx - 4.4, .8, 4.0), (6.4, 3.0, 6.0), 'sand', k=2.0); m.ball(sd, (bx + 3.0, .6, -4.6), (7.0, 3.2, 6.0), 'sand', k=2.0); m.ball(sd, (bx, 0, 0), (9.0, 3.9 + dp, 9.6), 'sand', k=2.0); m.cutbox(sd, (0, -6, 0), (40, 6, 40)); [m.box(m.group(), (bx + math.cos(a) * d, .7, math.sin(a) * d), (r, r * .8, r), 'hide', R=rot(rng.rand() * 50, rng.rand() * 90), r=.4) for a, d, r in ((.5, 13.4, 1.3), (1.9, 12.6, 1.0), (-.8, 13.0, 1.5), (-2.4, 12.4, 1.1), (2.9, 13.6, 1.2))]
@FO.head
def h_queen(b, k):
    """A face cut from one stone, and a crown that grew."""
    m = b.m; H = b.HD; b.HF = H; h = m.group(); m.ball(h, (0, .2 * k, 0), (3.5 * k, 4.0 * k, 3.3 * k), 'face'); m.ball(h, (.9 * k, -2.2 * k, 0), (2.4 * k, 2.0 * k, 2.1 * k), 'face', k=1.2); m.limb(h, (3.2 * k, .5 * k, 0), (3.7 * k, -.9 * k, 0), .45 * k, .6 * k, 'face', k=.5); m.limb(h, (-.4 * k, -3.0 * k, 0), (-.6 * k, -5.6 * k, 0), 1.5 * k, 1.6 * k, 'face', k=.6)
    for s in (1, -1): m.paint(h, (3.0 * k, .5 * k, 1.45 * k * s), (.9 * k, .62 * k, 1.0 * k), 'dark', only='face'); m.ball(m.group(), (2.75 * k, .5 * k, 1.35 * k * s), (.55 * k, .46 * k, .72 * k), 'eye'); m.limb(m.group(), (3.5 * k, 1.5 * k, .5 * k * s), (2.6 * k, 1.9 * k, 2.6 * k * s), .32 * k, .22 * k, 'shard')
    m.paint(h, (3.4 * k, -2.0 * k, 0), (.7 * k, (.34 + .9 * b.p['jaw']) * k, .85 * k), 'lip', only='face'); q = m.group(); m.ball(q, (-1.0 * k, 1.0 * k, 0), (3.8 * k, 4.2 * k, 3.9 * k), 'hair'); m.cut(q, (3.6 * k, -.8 * k, 0), (3.4 * k, 4.0 * k, 3.3 * k)); [m.chain(q, [(-1.6 * k, 0, 2.8 * k * s), (-2.4 * k, -4.4 * k, 3.6 * k * s), (-3.2 * k, -9.0 * k, 2.6 * k * s)], [1.7 * k, 1.5 * k, .3], 'hair', k=.8) for s in (1, -1)]; m.chain(q, [(-3.0 * k, 0, 0), (-4.2 * k, -5.0 * k, 0), (-4.6 * k, -10.4 * k, 0)], [2.4 * k, 2.0 * k, .4], 'hair', k=1.0)
    for i, (a, l) in enumerate(((90, 7.4), (62, 6.2), (118, 6.2), (34, 4.8), (146, 4.8), (8, 3.4), (172, 3.4))): a = math.radians(a); d = V(-.16, math.sin(a), math.cos(a)); crystal(b, V(-.2 * k, 2.6 * k, 0) + d * V(1, .9, 3.1) * k, d + V(-.05, .25, 0), l * k, .95 * k, 'shard' if i % 2 == 0 else 'shard2')
def sovereign(b):
    """The Prism Sovereign: lady of the Highlands. Nobody carved her."""
    m = b.m; p = b.p; t = p['t']; FO.folk(b); T = b.TF; o = b.o; L = o['leg']; tor = o['tor']; sp = p.get('open', 0.); m.on(None); base = V(b.P[0] * .4, 0, 0); g2 = m.group()
    m.cone(g2, base + V(-.4, L * .46, 0), L * .52, 1.16, .42, 'gown', sx=7.6, sz=7.8, r=.5)      # a gown that is a hillside of crystal
    for k, (n, r, h, w, lean) in enumerate(((13, 7.8, 9.0, 1.75, .50), (11, 6.4, 13.4, 1.65, .30), (9, 5.0, 16.4, 1.5, .16))):
        for i in range(n): a = TAU * (i + .5 * k) / n; d = V(math.cos(a), 0, math.sin(a)); H_ = h * (.82 + .3 * (((i * 5 + k * 3) % 4) / 3)) * min(1., L * 1.25 / 16.4 * (1.25 if k < 2 else 1.)); crystal(b, base + d * r * .92 + V(0, -.2, 0), V(d[0] * (lean + .5 * sp), 1, d[2] * (lean + .5 * sp)), H_, w, ('shard', 'gown2', 'shard2')[(i + k) % 3])
    m.on(T); q = m.group()
    for s in (1, -1): [crystal(b, (-1.0 - i * .5, tor * (.92 - i * .06), (o['shw'] + .4) * s), V(-.55, 1.0 - i * .22, (.62 + i * .3) * s), 6.4 - i * 1.3, 1.1 - i * .1, 'shard' if i % 2 == 0 else 'shard2') for i in range(3)]      # her collar
    m.ball(m.group(), (o['deep'] + .3, tor * .72, 0), (.8, 1.4, 1.2), 'gem'); m.on(None); u = 1. + .5 * sp
    for i in range(6): a = TAU * (t + i / 6); c = b.C + V(math.cos(a) * 11.0 * u, -1.4 + 2.2 * math.sin(a * 2 + i), math.sin(a) * 11.0 * u); q = m.group(); crystal(b, c + V(0, -2.2, 0), (0, 1, 0), 2.6, .9, 'shard' if i % 2 else 'shard2', g=q); m.limb(q, c + V(0, -2.2, 0), c + V(0, -4.4, 0), .9, .14, 'shard' if i % 2 else 'shard2')
@FO.head
def h_shade(b, k):
    """A crown, and where the face should be nothing but two lights."""
    m = b.m; b.HF = b.HD; j = b.p['jaw']; m.ball(m.group(), (0, 0, 0), (3.7 * k, 4.0 * k, 3.6 * k), 'dark'); q = m.group(); m.ball(q, (-.9 * k, .4 * k, 0), (4.6 * k, 4.9 * k, 4.6 * k), 'helm'); m.cut(q, (4.2 * k, -.9 * k, 0), (3.0 * k, 3.9 * k, 2.9 * k)); m.limb(q, (3.0 * k, 3.4 * k, 0), (4.3 * k, -.2 * k, 0), .7 * k, .3 * k, 'helm', k=.4); [m.ball(m.group(), (3.3 * k, .4 * k, 1.4 * k * s), (.62 * k, .5 * k, .85 * k), 'eye') for s in (1, -1)]; [m.limb(m.group(), (-1.0 * k, .6 * k, 4.2 * k * s), (-2.8 * k, 5.4 * k, 7.0 * k * s), 1.25 * k, .18, 'helm') for s in (1, -1)]
    c = m.group(); m.cone(c, (-.6 * k, 3.6 * k, 0), 1.05 * k, .96, 1.06, 'gold', sx=4.7 * k, sz=4.7 * k, R=rot(5), r=.2); [m.limb(c, (-.6 * k + math.cos(a) * 4.5 * k, 4.2 * k, math.sin(a) * 4.5 * k), (-.6 * k + math.cos(a) * 5.4 * k, (8.6 if i % 2 == 0 else 7.0) * k, math.sin(a) * 5.4 * k), 1.0 * k, .2, 'gold', k=.3) for i, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; m.ball(m.group(), (4.1 * k, 3.4 * k, 0), (.7 * k, .85 * k, .85 * k), 'gem')
def hollowking(b):
    """The Hollow King: everything he ever ruled is under this floor."""
    m = b.m; p = b.p; FO.folk(b); o = b.o; m.on(b.TF); tor = o['tor']; q = m.group()
    for i in range(11): a = math.radians(-150 + 30 * i); m.ball(q, (math.cos(a) * 3.3 - .6, tor * 1.02 - .4 * math.cos(a), math.sin(a) * 5.4), (1.9, 1.5, 1.9), 'collar', k=.7)
    [m.limb(m.group(), (3.2, tor * .95, .9 * s), (4.6, -6.6, 1.5 * s), .5, .62, 'gold') for s in (1, -1)]; m.ball(m.group(), (3.5, tor * .92, 0), (.9, 1.25, 1.25), 'gem'); m.on(None)
    for s in (1, -1): j = b.j[s]; a = m.group(); m.ball(a, j['sh'] + V(0, 1.0, .6 * s), (3.4, 2.6, 3.2), 'helm'); [m.limb(a, j['sh'] + V(x, 2.6, 1.4 * s), j['sh'] + V(x * 1.4 - .6, 5.6 - abs(x) * .4, 3.0 * s), .85, .15, 'helm', k=.3) for x in (-1.6, .1, 1.8)]; m.ring(m.group(), j['sh'] + V(0, -.5, .6 * s), 3.3, 3.1, .38, 'gold'); m.limb(m.group(), lerp(j['el'], j['wr'], .2), j['wr'], 1.9, 2.1, 'helm'); m.ring(m.group(), j['wr'], 2.1, 2.1, .36, 'gold', R=rot(math.degrees(math.atan2((j['wr'] - j['el'])[1], (j['wr'] - j['el'])[0])) - 90))


GREAT.update({
    'beasts/forest': (dict(make=BU.Bug, moves=BU.Bug.pose, make_body=broodmother, eye='none', high=11.4, rears=3.0, rearl=11.0, scale=3.3, name='forest'),
                      dict(hide=('obsidian', dict(shift=0)), chest='obsidian', leg='obsidian', mark=('cloth_red', dict(hi=3)), band=('cloth_red', dict(hi=3)), fang='marble', thorn='bark', eye=GLOW('petal_red'), pupil='ink')),
    'beasts/coast': (dict(make=BU.Bug, moves=BU.Bug.pose, make_body=kingclaw, eye='none', oneclaw=1, high=8.8, side=52, scale=3.3, name='coast', rears=2.),
                     dict(hide='cloth_red', claw='cloth_red', under='fur_cream', ball='fur_cream', shell='marble', dark='obsidian', crown='gold', gem='crystal_blue', wood='wood', iron='iron', fang='fur_cream', eye='petal_yellow', pupil='ink')),
    'beasts/desert': (dict(make=BU.Bug, moves=BU.Bug.pose, make_body=sunscarab, eye='none', high=9.6, scale=3.55, name='desert'),
                      dict(shell=('cloth_blue', dict(gloss=.985, shift=-1)), under='bark_dark', chest='gold', hide='gold', leg='gold', gold=('gold', dict(gloss=.985)), gem='cloth_orange', gem2='cloth_teal', sun=('petal_yellow', dict(lo=3, line=0)), wing=('ice', dict(gloss=.97)), eye=GLOW('petal_red'), pupil='ink')),
    'beasts/crystal': (dict(make=BU.Bug, moves=BU.Bug.pose, make_body=greateye, eye='none', high=13.0, scale=3.4, name='crystal', side=40),
                       dict(hide='crystal_violet', white='petal_white', vein='cloth_pink', ring='cloth_navy', eye=('magic_teal', dict(lo=2, line=0)), eye2=('magic_teal', dict(lo=3, line=0)), pupil='ink', shine='petal_white', shard=('crystal_violet', dict(gloss=.965)), shard2=('crystal_pink', dict(gloss=.965)))),
})
_BRUTE = dict(WA.ape_, build=WA.Walker, moves=WA.Walker.pose, side=22, eye='none')
GREAT.update({
    'beasts/tundra': (dict(_BRUTE, make=whitemane, leg=11.6, tor=11.4, shw=9.0, hipw=4.6, ua=8.0, fa=7.6, head_at=(4.8, 3.6, 0), lean=16., scale=3.2, hangs=14., name='tundra', grain=(1.5, (.6, 2.2, 1), .07)),
                      dict(hide=('petal_white', dict(shift=0)), skin='slate', dark='obsidian', maw='berry', fang='marble', claw='slate', shard=('crystal_blue', dict(gloss=.97)), shaft='wood', rag='cloth_red', eye=GLOW('petal_yellow'), pupil='ink')),
    'beasts/volcanic': (dict(_BRUTE, make=slagheart, leg=10.6, tor=12.0, shw=9.6, hipw=5.0, ua=8.4, fa=8.0, head_at=(5.4, 3.4, 0), lean=8., scale=3.15, name='volcanic'),
                        dict(hide='coal', rust='rust', glow=('fire', dict(lo=2, line=0)), iron='iron', dark='obsidian')),
    'beasts/fungal': (dict(_BRUTE, make=rotcap, leg=8.6, tor=11.0, shw=9.8, hipw=4.8, ua=6.9, fa=6.4, head_at=(3.0, 4.0, 0), lean=2., scale=3.35, wlean=2., side=46, name='fungal', grain=(1.6, (1, 1, 1), .08)),
                      dict(hide='bark_dark', moss='leaf_dark', stone='slate', dark='obsidian', eye=('magic_green', dict(lo=3, line=0)), wood='bark', cap=('cloth_red', dict(hi=3)), gill='fur_cream', spot='petal_white')),
    'boss_iron_warden': (dict(_BRUTE, make=ironwarden, leg=11.0, tor=11.4, shw=9.4, hipw=4.8, ua=8.8, fa=8.4, head_at=(4.8, 3.6, 0), lean=12., scale=3.1, name='boss_iron_warden'),
                         dict(plate=('slate', dict(gloss=.98)), plate2=('rust', dict(gloss=.985)), dark='coal', black='obsidian', rivet='brass', iron='iron', glow=('fire', dict(lo=2, line=0)), eye=('magic_blue', dict(lo=3, line=0)))),
})
_SOFT = dict(build=SO.Soft, moves=SO.Soft.pose, eye='none')
GREAT.update({
    'beasts/swamp': (dict(_SOFT, make=greatgulper, way='hop', more_pose=SO.leaps, scale=4.4, name='swamp', side=20),
                     dict(hide='cloth_green', under='reed', wart='leaf_dark', dark='obsidian', maw='berry', tongue='cloth_pink', fang='marble', wood='wood', wood2='wood_dark', iron='iron', lamp=('petal_yellow', dict(lo=3)), moss='leaf_dark', eye=GLOW('petal_yellow'), pupil='ink')),
    'beasts/autumn': (dict(BI.BIRDS['carrion_bird'][0], body=(8.4, 5.6, 5.0), nlen=3.6, nr=(3.7, 3.0), nang=56., neckm='hide', headm='hide', nbow=0., hr=3.5, bill=(5.4, 1.55, -.8), hook=False, more=blackwing, leg=5.6, lean=30., wing=(21., 8.4, 9), tail=(5, 7.4, 1.8, -8.), lw=.85, thigh=2.7, lz=2.4, fs=1.5, high=12., make=BI.Bird, moves=BI.Bird.pose, eye='none', scale=3.6, name='autumn', side=18),
                      dict(hide=('obsidian', dict(gloss=.98)), under='obsidian', wing=('obsidian', dict(gloss=.975)), tips='ink', bill='slate', bill2='slate', leg='coal', claw='slate', gold='gold', gem='cloth_red', eye=GLOW('petal_red'), pupil='ink')),
    'boss_lich_owl': (dict(BI.BIRDS['hollow_owl'][0], more=lichowl, eye='none', crest=(lambda b, hr: None), high=11., body=(6.8, 5.8, 5.6), hr=4.9, scale=3.8, wing=(17., 8.6, 8), make=BI.Bird, moves=BI.Bird.pose, thighm='ghost', name='boss_lich_owl', side=26),
                      dict(hide='ice', under='ice', wing='cloth_navy', tips='cloth_navy', mask='petal_white', bill='gold', bill2='gold', leg=('magic_teal', dict(lo=2)), ghost=('magic_teal', dict(lo=2, line=0)), gold='gold', cap='cloth_black', book='cloth_red', page='petal_white', eye=('magic_teal', dict(lo=3, line=0)), pupil='ink')),
    'boss_wyrm': (dict(_SOFT, make=wyrm, way='slither', tilt=38, scale=2.8, name='boss_wyrm'),
                  dict(hide='rust', plate='bark_dark', under='sandstone', horn='bark_pale', maw='berry', fang='marble', tongue='cloth_red', eye=GLOW('petal_yellow'), pupil='ink')),
    'boss_king_slime': (dict(_SOFT, make=kingslime, way='hop', spring=9., scale=4.0, name='boss_king_slime', side=24),
                        dict(hide=('leaf', dict(gloss=.985)), maw='obsidian', fang='marble', eye='petal_yellow', pupil='ink', crown='gold', gem='petal_red', gem2='crystal_blue', steel='steel', wood='wood', rag='cloth_red', **{'in': ('leaf', dict(shift=1, line=0)), 'in2': ('leaf', dict(shift=-1, line=0))})),
    'boss_coast': (dict(_SOFT, make=tidemother, way='creep', scale=3.3, name='boss_coast', side=22),
                   dict(hide='cloth_navy', hood='cloth_blue', shell='fur_cream', stripe='rust', coral='cloth_pink', barn='marble', beak='bark_dark', sucker='ice', eye=('magic_teal', dict(lo=2, line=0)), eye2=('magic_teal', dict(lo=3, line=0)), pupil='ink')),
    'boss_fungal': (dict(_SOFT, make=eldermorel, way='creep', scale=3.2, name='boss_fungal', side=46, tilt=20),
                    dict(hide='bark_pale', dark='obsidian', beard='fur_cream', cap='petal_violet', pit=('petal_violet', dict(shift=-2)), gill='bark_dark', capl='petal_violet', glow=('magic_teal', dict(lo=3, line=0)), eye=('magic_teal', dict(lo=3, line=0)))),
})
GREAT.update({
    'boss_autumn': (FO.person_(make=harvest, build=WA.Walker, moves=WA.Walker.pose, head='jack', eye='none', held=('scythe', 1.45), leg=12.4, tor=11.0, hipw=2.4, shw=5.0, ua=6.4, fa=6.0, deep=2.9, head_at=(1.2, 6.2, 0), hs=1.12, stride=10., lift=3.0, shirt='coat', sleeves=.92, sleeve='coat', cuffw=1.35, hand='straw', lr=1.55, ar=1.5, hangs=14., scale=2.8, name='boss_autumn'),
                    dict(coat='leather', patch='cloth_red', patch2='cloth_green', straw='straw', legs='bark_dark', boot='bark_dark', belt='bark', gourd='cloth_orange', glow=('magic_gold', dict(lo=3, line=0)), spark='ember', vine='leaf_dark', hat='slate', band='cloth_red', feather='obsidian', crow='obsidian', beak='brass', wood='wood', blade='steel', skin='straw')),
    'boss_desert': (dict(WA.ape_, build=WA.Walker, moves=WA.Walker.pose, make=colossus, eye='none', leg=4.4, ank=1., tor=17.4, shw=11.4, hipw=4.0, ua=8.0, fa=7.4, shy=-1.8, head_at=(3.0, 6.4, 0), lean=5., out=16., elbow=26., hangs=16., scale=3.0, side=24, name='boss_desert'),
                    dict(hide='sandstone', sand='sand', band='cloth_blue', band2='gold', gold='gold', crack=('magic_teal', dict(lo=3, line=0)), eye=('magic_teal', dict(lo=3, line=0)), dark='bark_dark')),
    'boss_crystal': (FO.person_(make=sovereign, build=WA.Walker, moves=WA.Walker.pose, head='queen', eye='none', held=('sceptre', 1.35), dress=True, skirt=3.0, skirtm='robe', flare=1.0, leg=13.0, tor=9.6, hipw=2.0, shw=4.2, ua=5.6, fa=5.2, deep=2.5, head_at=(.7, 7.2, 0), hs=1.0, shirt='robe', sleeves=.80, sleeve='robe', cuffw=1.45, belt=False, stride=1., lift=.2, bounce=.4, lr=1.2, scale=2.9, name='boss_crystal', over=.5),
                     dict(face='petal_violet', hair='crystal_pink', dark='obsidian', lip='berry', eye=('magic_teal', dict(lo=3, line=0)), robe='cloth_purple', gown='crystal_violet', gown2=('crystal_violet', dict(shift=-1, gloss=.96)), shard=('crystal_violet', dict(gloss=.96)), shard2=('crystal_pink', dict(gloss=.96)), gem='magic_teal', skin='petal_violet', trim='gold', legs='cloth_purple', boot='cloth_purple')),
    'boss_final': (FO.person_(make=hollowking, build=WA.Walker, moves=WA.Walker.pose, head='shade', eye='none', held=('sword', 2.45), dress=True, skirt=11.4, skirtm='robe', flare=2.2, hem=True, cape='capem', capel=.86, leg=13.4, tor=11.4, hipw=2.7, shw=5.6, ua=6.4, fa=6.0, deep=3.1, head_at=(1.0, 6.6, 0), hs=1.12, shirt='robe', sleeves=.95, sleeve='robe', cuffw=1.4, hand='helm', stride=9., scale=2.95, name='boss_final'),
                   dict(robe=('cloth_black', dict()), hem='gold', capem='cloth_purple', collar='obsidian', helm='obsidian', dark='obsidian', gold='gold', gem='petal_red', eye=('petal_yellow', dict(lo=3, line=0)), blade='steel', trim='gold', wood='leather', skin='obsidian', belt='gold', legs='cloth_black', boot='obsidian')),
})
_K = dict(GREAT['beasts/forest'][1])
GREAT['boss_broodmother'] = (dict(GREAT['beasts/forest'][0], name='boss_broodmother', scale=3.1), dict(_K, hide='slate', mark=('cloth_orange', dict(hi=3)), band=('cloth_orange', dict(hi=3)), eye=GLOW('petal_yellow')))
import art400_acts as AC
for n_, t_ in (('boss_final', AC.HOLLOW), ('boss_autumn', AC.HARVEST), ('boss_crystal', AC.QUEEN), ('boss_desert', AC.KING), ('boss_fungal', AC.MORELS), ('boss_coast', AC.TIDE), ('beasts/swamp', AC.GULP), ('boss_king_slime', AC.SLIME), ('beasts/crystal', AC.EYE), ('beasts/desert', AC.SUN)): GREAT[n_][0]['acts'] = t_
# the Slime King's own: how long each takes, in how many pictures (Creature.ACTS had them by hand)
GREAT['boss_king_slime'][0]['does'] = {'crouch': dict(n=4, d=.18, hold=1), 'loom': dict(n=7, d=.8, hold=1), 'spring': dict(n=4, d=.20, hold=1), 'drop': dict(n=2, d=.10, hold=1), 'hop': dict(n=9), 'bound': dict(n=7, d=.32), 'splat': dict(n=9, d=.5), 'rise': dict(n=10, d=.68), 'daze': dict(n=8, loop=1.4), 'spent': dict(n=6, loop=1.6), 'fall': dict(n=8, d=.6, hold=1)}
for n_ in GREAT:
    if 'does' not in GREAT[n_][0] and ACTS_ALL.get(n_): GREAT[n_][0]['does'] = does(n_)
# 2.1.4: what the Slime King comes apart into, and who guards his gate. Neither looks like him ("there's still mini slime king models for regular enemies... they need to look different from
# the slime king model": both were drawn as small ones of himself). Drawn like any other creature: they have no acts.
GREAT['heirs/slime'] = (dict(_SOFT, make=SO.slime_piece, way='hop', spring=7., scale=1.25, name='heirs/slime', side=20), dict(hide=('leaf', dict(gloss=.985))))
GREAT['heirs/guard'] = (dict(_SOFT, make=SO.slime_guard, way='hop', spring=6., scale=1.3, name='heirs/guard', side=22), dict(hide=('cloth_blue', dict(gloss=.985)), steel=('steel', dict(gloss=.97)), trim=('gold', dict(gloss=.97)), plume='cloth_red', wood='wood', iris='petal_yellow'))
