# 0.92.0 (cr3): the Drylands' folk: the goblins and hobgoblins of the Sunscar Dunes and the Stormcrag Steppe, and the bone-folk of the
# Bone Barrens. Goblins and hobgoblins are the humanoid enemies (never humans), 48 px frames, one row each.
# GOBLIN: about two heads tall, a head shorter than the hero. The HEAD is most of it: wide and low, very long pointed EARS standing out
#   to the sides and a little back, a long pointed NOSE, a wide mouth with two small fangs, large yellow eyes under an angry brow; the
#   body hunched forward: narrow shoulders, a pot belly, long thin arms whose hands hang near the knees, short bent legs, big bare feet.
# HOBGOBLIN: the goblin's big cousin, the soldier and the boss: as tall as the hero or taller and half again as broad: a barrel chest,
#   heavy shoulders with a pauldron, thick arms, straight legs in boots; a small head with a heavy jaw that juts forward, two tusks,
#   a flat nose, a hard brow, short pointed ears swept back, a topknot or a crest; real gear and a proper weapon.
# DESERT TRIBE: ochre goblins wrapped against the sand: the DUNE GOBLIN (foe_raider: a bandana, a face cloth, a curved blade), the GOBLIN
#   HEXER (foe_hexer: a hooded robe, a staff with a fire orb that dries creatures to dust), and the HOBGOBLIN WARLORD (foe_warlord: bare
#   chested in war paint, the horns of its kills on its head, a red cape, a great axe).
# STEPPE TRIBE: tan hobgoblins who run their prey down: the STEPPE HOBGOBLIN (foe_marauder: bare chested, a topknot, red paint, an axe),
#   the HOBGOBLIN ARCHER (foe_howler: a grey bandana, a quilted coat, a recurve bow: three arrows before the first one lands) and the
#   HOBGOBLIN KHAN (foe_khan: a plate coat, a white cape, a horned helm with a red crest, a spear).
# BONE BARRENS: the BONE PICKER (foe_bonepicker: a goblin's skeleton, scavenging still: a goblin skull with its long nose bone and fangs,
#   rags, a bone club), the GRAVE WARDEN (foe_gravewarden: a goblin in a dark hooded robe and a bone mask, cold glowing eyes, its long
#   ears through the hood, a spear), the OSSUARY KNIGHT (foe_ossuary: a hobgoblin in armour of bones: a horned beast skull for a helm,
#   ribs for a breastplate, bone pauldrons, ember eyes; it thrusts a jagged bone blade).
# Two arms, two legs, two eyes, two ears from every side; one weapon in the leading hand; nothing floats. Feet on the frame's third row from the
# bottom like every creature (G = 45; they stood a row or two lower, and the lowest lost its outline at the frame's edge). Frames as Creature reads
# them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr3_rig import *

S = 48


def ik(a, b, l1, l2, bend):
    """The joint between a and b for two segments l1, l2 (base px); bend +1 puts it to the right of the a->b line (forward for a knee
    facing right), -1 to the left."""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-6, math.hypot(dx, dy)); d2 = min(d, l1 + l2 - 0.01)
    x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2); h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / d, dy / d; px, py = -uy, ux
    return (a[0] + ux * x + px * h * bend, a[1] + uy * x + py * h * bend)


# ------------------------------------------------------------------ weapons, drawn from the hand along an angle (degrees: 0 forward)
def weapon(c, kind, hand, ang, mats, far=False, glow_on=0.0, draw=0.0):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    wd, mt, gm, bnm = mats['wood'], mats['metal'], mats.get('glow'), mats.get('bone')
    hx, hy = hand
    def P_(t, s=0.0): return (hx + ux * t + px * s, hy + uy * t + py * s)
    m = c.blank()
    if kind == 'blade':                                                   # a curved desert blade
        m |= limb(c, [P_(-1.5), P_(1.4)], [1.4, 1.4], wd, far=far)
        m |= limb(c, [P_(1.0, -1.4), P_(1.0, 1.4)], [1.0, 1.0], mt, far=far)
        bl = c.poly([P_(1.6, -0.9), P_(5.0, -1.4), P_(8.6, -0.2), P_(9.8, 1.6), P_(6.0, 0.9), P_(1.6, 0.8)]); c.face(bl, mt, (-0.4, -0.7, 0.6), amb=0.45); m |= bl
    elif kind == 'staff':                                                 # a staff through the hand, its orb at the top end
        m |= limb(c, [P_(-4.4), P_(14.0)], [1.4, 1.2], wd, far=far)        # 0.92.0: its foot stops at the ground, not below it
        o = P_(15.4); om = c.ellipse(o[0], o[1], 1.9, 1.9); c.sphere(om, gm if gm is not None else mt, o[0] - 0.6, o[1] - 0.6, 2.2, 2.2, amb=0.55 + glow_on * 0.2); m |= om
        if glow_on > 0.5 and gm is not None: m |= c.ellipse(o[0], o[1], 2.6, 2.6) & ~om; c.fill(c.ellipse(o[0], o[1], 2.6, 2.6) & ~om, gm, 0.9)
    elif kind == 'axe':
        m |= limb(c, [P_(-2.0), P_(10.0)], [1.5, 1.4], wd, far=far)
        hd = c.poly([P_(7.4, -0.6), P_(6.4, -4.2), P_(9.6, -4.6), P_(11.2, -2.0), P_(10.4, 0.6)]); c.face(hd, mt, (-0.4, -0.7, 0.6), amb=0.45); m |= hd
    elif kind == 'greataxe':
        m |= limb(c, [P_(-2.6), P_(12.0)], [1.6, 1.5], wd, far=far)
        hd = c.poly([P_(8.6, 0.6), P_(7.2, -4.6), P_(11.0, -5.6), P_(13.2, -2.4), P_(12.6, 0.8)]) | c.poly([P_(9.0, 0.4), P_(8.6, 3.0), P_(11.4, 3.0), P_(12.0, 0.6)])
        c.face(hd, mt, (-0.4, -0.7, 0.6), amb=0.45); m |= hd
    elif kind == 'spear':
        m |= limb(c, [P_(-5.0), P_(11.0)], [1.3, 1.2], wd, far=far)        # 0.92.0: the butt stops at the ground, not below it
        tip = c.poly([P_(10.6, -1.3), P_(14.6, 0.0), P_(10.6, 1.3)]); c.face(tip, mt, (-0.3, -0.7, 0.6), amb=0.5); m |= tip
        if mats.get('tuft') is not None: m |= c.ellipse(*P_(9.6, 1.6), 1.0, 1.2); c.fill(c.ellipse(*P_(9.6, 1.6), 1.0, 1.2), mats['tuft'], 0.5)
    elif kind == 'bow':                                                   # a recurve bow held out in the leading hand; the string to the draw hand
        top = P_(0.0, -7.0); bot = P_(0.0, 7.0)
        arc = [P_(-0.6, -7.0), P_(1.6, -4.4), P_(2.2, 0.0), P_(1.6, 4.4), P_(-0.6, 7.0)]
        for i in range(len(arc) - 1): m |= limb(c, [arc[i], arc[i + 1]], [1.3, 1.3], wd, far=far)
        sx = -draw * 6.0
        c.thin_line([top, P_(sx, 0.0), bot], PAL.col(mats['string'], 2) if mats.get('string') else PAL.col('salt', 3))
        if draw > 0.2:
            c.thin_line([P_(sx, 0.0), P_(4.6, 0.0)], PAL.col('wood', 2)); c.thin[(int(round(c.X(P_(5.2)[0]))), int(round(c.Y(P_(5.2)[1]))))] = PAL.col('steel', 4)
    elif kind == 'boneclub':
        m |= bone_shape(c, P_(-1.0), P_(9.0), 2.2, bnm, far=far)
    elif kind == 'boneblade':
        m |= limb(c, [P_(-1.5), P_(1.4)], [1.4, 1.4], wd, far=far)
        bl = c.poly([P_(1.2, -1.2), P_(5.0, -1.6), P_(7.0, -0.8), P_(9.0, -1.2), P_(12.4, 0.2), P_(9.0, 0.9), P_(6.0, 1.4), P_(1.2, 1.2)])
        c.face(bl, bnm, (-0.4, -0.7, 0.6), amb=0.45); m |= bl
    return m


def bone_shape(c, a, b, w, mat, far=False):
    m = limb(c, [a, b], [w * 0.7, w * 0.7], mat, far=far)
    for p in (a, b):
        for s in (-1, 1):
            dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-6, math.hypot(dx, dy)); px, py = -dy / d, dx / d
            km = c.ellipse(p[0] + px * s * w * 0.45, p[1] + py * s * w * 0.45, w * 0.5, w * 0.5); c.sphere(km, mat, p[0] - 0.4, p[1] - 0.4, w, w, base=-0.2 if far else 0.0); m |= km
    return m


# ------------------------------------------------------------------ poses
def Q(bx=0.0, by=0.0, lean=0.0, feet=(1.0, 0.0, -1.0, 0.0), hand=(2.0, 8.0), fhand=(-1.0, 8.0), wa=None, expr='', head=(0.0, 0.0), glow=0.0, draw=0.0, cape=0.0):
    return dict(bx=bx, by=by, lean=lean, feet=feet, hand=hand, fhand=fhand, wa=wa, expr=expr, head=head, glow=glow, draw=draw, cape=cape)


def poses(spec):
    """The eleven side-on poses for this one's way of fighting."""
    W = spec['weapon']; A = spec['attack']; hob = spec['kind'] == 'hob'
    rest = {'blade': 36, 'staff': -80, 'axe': 60, 'greataxe': 62, 'spear': -78, 'bow': 0, 'boneclub': 28, 'boneblade': 40}[W]      # 0.92.0: blade and club tips held clear of the ground
    h0 = (2.4, 8.0) if not hob else (2.6, 9.6)
    walk = [Q(feet=(3.0, 0, -3.0, 0), hand=(h0[0] - 1.6, h0[1]), fhand=(1.6, 8.0), by=0.0), Q(feet=(1.0, 0, -1.6, 1.6), by=-1.0, hand=(h0[0] - 0.6, h0[1]), fhand=(0.4, 8.0)),
            Q(feet=(-3.0, 0, 3.0, 0), hand=(h0[0] + 1.6, h0[1]), fhand=(-1.6, 8.0)), Q(feet=(-1.6, 1.6, 1.0, 0), by=-1.0, hand=(h0[0] + 0.6, h0[1]), fhand=(-0.4, 8.0))]
    for q in walk: q['wa'] = rest
    idle = [Q(hand=h0, wa=rest), Q(by=0.6, hand=(h0[0], h0[1] + 0.6), wa=rest, head=(0, 0.4))]
    if A in ('slam',):
        atk = [Q(bx=-1.0, lean=-1.0, feet=(2.0, 0, -2.6, 0), hand=(-1.6, -5.0), fhand=(1.0, 5.0), wa=-120),
               Q(bx=1.0, lean=2.0, by=1.0, feet=(4.0, 0, -3.0, 0), hand=(7.0, 5.0), fhand=(-2.0, 6.0), wa=60, expr='grit')]
        deep = Q(bx=-2.0, lean=-1.6, by=1.0, feet=(2.0, 0, -3.0, 0), hand=(-3.0, -6.0), fhand=(1.0, 4.0), wa=-140, expr='grit')
        fol = Q(bx=1.0, lean=1.6, by=1.0, feet=(3.0, 0, -2.6, 0), hand=(6.0, 8.0), fhand=(-1.0, 7.0), wa=80)
    elif A == 'burst':
        atk = [Q(bx=-1.0, lean=-0.6, hand=(1.0, -2.0), fhand=(2.0, 4.0), wa=-95, glow=1.0),
               Q(bx=1.0, lean=1.4, feet=(3.0, 0, -2.6, 0), hand=(6.4, 1.0), fhand=(-1.0, 6.0), wa=-30, glow=1.0, expr='grit')]
        deep = Q(bx=-1.6, lean=-1.2, hand=(0.0, -4.0), fhand=(2.6, 2.0), wa=-100, glow=1.0, expr='grit')
        fol = Q(bx=0.6, lean=0.8, feet=(2.0, 0, -2.0, 0), hand=(5.0, 3.0), fhand=(-1.0, 7.0), wa=-45, glow=0.6)
    elif A == 'volley':
        atk = [Q(bx=-0.6, lean=-0.4, feet=(2.0, 0, -2.6, 0), hand=(6.0, 2.0), fhand=(1.0, 2.0), wa=0, draw=1.0),
               Q(bx=0.4, lean=0.4, feet=(2.0, 0, -2.6, 0), hand=(6.4, 2.0), fhand=(-1.0, 4.0), wa=0, draw=0.0, expr='grit')]
        deep = Q(bx=-1.0, lean=-0.8, by=0.6, feet=(2.0, 0, -3.0, 0), hand=(6.0, 1.0), fhand=(-0.6, 1.6), wa=-6, draw=1.2, expr='grit')
        fol = Q(bx=0.4, feet=(2.0, 0, -2.0, 0), hand=(6.0, 3.0), fhand=(1.0, 6.0), wa=4, draw=0.0)
    else:                                                                 # charge and sting: the weapon levelled, a lunge
        atk = [Q(bx=-1.4, lean=-0.8, by=0.6, feet=(2.0, 0, -3.0, 0), hand=(1.0, 3.0), fhand=(2.0, 4.0), wa=-10 if W in ('spear', 'boneblade') else -110),
               Q(bx=2.0, lean=2.4, by=1.0, feet=(5.0, 0, -3.6, 0), hand=(8.0, 3.0), fhand=(4.0, 4.0), wa=0 if W in ('spear', 'boneblade') else 50, expr='grit', cape=1.0)]
        deep = Q(bx=-2.4, lean=-1.2, by=1.4, feet=(2.0, 0, -3.6, 0), hand=(-0.6, 2.0), fhand=(1.4, 3.0), wa=-14 if W in ('spear', 'boneblade') else -130, expr='grit')
        fol = Q(bx=1.0, lean=1.6, by=0.6, feet=(3.0, 0, -2.6, 0), hand=(6.4, 5.0), fhand=(2.0, 6.0), wa=12 if W in ('spear', 'boneblade') else 75, cape=0.6)
    hurt = Q(bx=-2.0, lean=-1.4, feet=(2.0, 0, -1.0, 0), hand=(-1.0, 6.0), fhand=(-2.0, 6.0), wa=rest + (30 if rest < 0 else -20), expr='squint', head=(-0.6, -0.4))
    return idle + walk + [atk[0], atk[1], hurt, deep, fol]


# ------------------------------------------------------------------ the figure
def mats_of(c, spec):
    M = {}
    for key, src in (('skin', 'skin'), ('cloth', 'cloth'), ('legs', 'legs'), ('belt', 'belt'), ('hat', 'hatcol'), ('cape', 'cape'), ('plate', 'plate'), ('paint', 'paint'),
                     ('hair', 'hair'), ('horn', 'horn'), ('boot', 'boot'), ('bone', 'bone'), ('mask', 'maskcol'), ('wood', 'wood'), ('metal', 'metal'), ('glow', 'glow'), ('tuft', 'tuft')):
        if spec.get(src):
            r = spec[src]; M[key] = c.mat(r[0], r[2] if len(r) > 2 else 3, r[1])
        else: M[key] = None
    return M


def side(spec, q, k=1.0):
    hob = spec['kind'] == 'hob'; skel = spec.get('skeleton', False); G = spec['G']
    cx = 23.0 + q['bx']; by = q['by']
    if hob: hip_y, sh_y, hd_y, hr = G - 13.0, G - 23.4, G - 28.2, (3.9, 3.8)
    else: hip_y, sh_y, hd_y, hr = G - 8.6, G - 15.4, G - 20.8, (5.6, 4.9)
    hip_y += by; sh_y += by; hd_y += by + q['head'][1]
    hunch = 0.0 if hob else 2.2
    P0 = (cx, hip_y); Sh = (cx + hunch + q['lean'], sh_y); Hc = (Sh[0] + (2.0 if hob else 1.6) + q['head'][0], hd_y)
    lt, ls = (6.2, 6.6) if hob else (4.0, 4.4)
    layers = []

    def leg(c, M, near):
        fdx, lift = (q['feet'][0], q['feet'][1]) if near else (q['feet'][2], q['feet'][3])
        hip = (P0[0] + (0.8 if near else -0.8), P0[1]); foot = (P0[0] + fdx, G - 1.6 - lift)
        kn = ik(hip, foot, lt, ls, 1)
        legm = M['skin'] if (spec.get('bare_legs') or skel or M['legs'] is None) else M['legs']
        w = 3.4 if hob else 2.2
        if skel:
            bone_shape(c, hip, kn, 1.8, M['bone'], far=not near); bone_shape(c, kn, foot, 1.6, M['bone'], far=not near)
            c.fill(c.rect(foot[0] - 1.0, foot[1] + 0.4, foot[0] + 3.4, foot[1] + 1.6), M['bone'], 0.5 - (0.2 if not near else 0))
            return
        limb(c, [hip, kn], [w + 0.6, w], legm, far=not near)
        lowm = M['skin'] if (not hob and not spec.get('boots')) else (M['boot'] if M['boot'] is not None else legm)
        limb(c, [kn, foot], [w, w - 0.2], legm if hob and M['boot'] is None else lowm, far=not near)
        if hob or spec.get('boots'):
            bm = M['boot'] if M['boot'] is not None else legm
            limb(c, [(kn[0] + (foot[0] - kn[0]) * 0.45, kn[1] + (foot[1] - kn[1]) * 0.45), foot], [w + 0.4, w + 0.4], bm, far=not near)
            c.face(c.poly([(foot[0] - 1.6, foot[1] - 1.0), (foot[0] + 3.2, foot[1] - 0.6), (foot[0] + 3.4, foot[1] + 1.6), (foot[0] - 1.6, foot[1] + 1.6)]), bm, (0, -0.4, 0.9), amb=0.4, base=-0.2 if not near else 0.0)
        else:                                                             # a big bare goblin foot
            c.face(c.poly([(foot[0] - 1.4, foot[1] - 0.6), (foot[0] + 3.8, foot[1] + 0.2), (foot[0] + 4.0, foot[1] + 1.6), (foot[0] - 1.2, foot[1] + 1.6)]), M['skin'], (0, -0.4, 0.9), amb=0.4, base=-0.2 if not near else 0.0)

    def arm(c, M, near):
        hx_, hy_ = q['hand'] if near else q['fhand']
        sh = (Sh[0] + (0.4 if near else -1.0), Sh[1] + 0.8); hand = (sh[0] + hx_, sh[1] + hy_)
        la, lf = (4.6, 4.6) if hob else (3.8, 3.8)
        el = ik(sh, hand, la, lf, -1)
        w = 3.0 if hob else 1.8
        if skel:
            bone_shape(c, sh, el, 1.6, M['bone'], far=not near); bone_shape(c, el, hand, 1.4, M['bone'], far=not near)
        else:
            upm = M['cloth'] if spec.get('sleeves') else M['skin']
            limb(c, [sh, el], [w + 0.4, w], upm, far=not near)
            limb(c, [el, hand], [w, w - 0.2], M['skin'] if not spec.get('gloves') else M['belt'], far=not near)
            if spec.get('bracer') and M['belt'] is not None: limb(c, [(el[0] + (hand[0] - el[0]) * 0.4, el[1] + (hand[1] - el[1]) * 0.4), (el[0] + (hand[0] - el[0]) * 0.8, el[1] + (hand[1] - el[1]) * 0.8)], [w + 0.4, w + 0.2], M['belt'], far=not near)
        hm = c.ellipse(hand[0], hand[1], w * 0.62 + 0.4, w * 0.62 + 0.4); c.sphere(hm, M['bone'] if skel else M['skin'], hand[0] - 0.5, hand[1] - 0.5, w, w, base=-0.2 if not near else 0.0)
        return hand

    # ---- layer 1: what is behind: the cape, the far leg and far arm (and a bow's string hand)
    c1 = SC(S, k, 2); M1 = mats_of(c1, spec)
    if M1['cape'] is not None:
        cp = [(Sh[0] - 1.6, Sh[1] - 0.6), (Sh[0] - 3.4 - q['cape'] * 2.0, (Sh[1] + G) / 2.0), (P0[0] - 4.6 - q['cape'] * 3.2, G - 4.0), (P0[0] - 0.4, G - 5.0), (Sh[0] + 0.4, Sh[1] + 2.0)]
        c1.sphere(c1.poly(cp), M1['cape'], Sh[0] - 3, Sh[1] + 4, 4, 9, amb=0.3)
    leg(c1, M1, False)
    if spec['weapon'] != 'bow': arm(c1, M1, False)
    layers.append(flat(c1))
    # ---- layer 2: the body, the near leg, the head
    c = SC(S, k, 3); M = mats_of(c, spec)
    leg(c, M, True)
    if skel:
        # pelvis, spine, ribs and rags
        c.sphere(c.poly([(P0[0] - 2.4, P0[1] - 1.2), (P0[0] + 2.0, P0[1] - 1.4), (P0[0] + 1.6, P0[1] + 1.4), (P0[0] - 2.0, P0[1] + 1.4)]), M['bone'], P0[0] - 1, P0[1] - 1, 3, 2.4)
        if M['cloth'] is not None:
            c.sphere(c.poly([(P0[0] - 2.8, P0[1] - 1.0), (P0[0] + 2.6, P0[1] - 1.0), (P0[0] + 3.0, P0[1] + 3.6), (P0[0] + 0.6, P0[1] + 2.4), (P0[0] - 1.0, P0[1] + 3.8), (P0[0] - 3.0, P0[1] + 2.0)]), M['cloth'], P0[0] - 1, P0[1], 3, 3, amb=0.3)
        vertebrae_ = bez((P0[0] - 0.6, P0[1] - 1.0), (P0[0] - 1.0, (P0[1] + Sh[1]) / 2.0), (Sh[0] - 0.6, Sh[1] + 0.6), 6)
        for (x_, y_) in vertebrae_: c.sphere(c.ellipse(x_, y_, 0.9, 0.8), M['bone'], x_ - 0.3, y_ - 0.4, 1.2, 1.2)
        for i in range(3):
            y_ = Sh[1] + 1.4 + i * 1.6; c.fill(seg_mask(c, (Sh[0] - 1.0, y_), (Sh[0] + 2.6, y_ + 0.8), 1.0) | seg_mask(c, (Sh[0] + 2.6, y_ + 0.8), (Sh[0] + 3.0, y_ + 1.6), 1.0), M['bone'], 0.55)
    else:
        torso_m = M['skin'] if spec.get('bare') else M['cloth']
        if hob:
            ch = c.poly([(Sh[0] - 3.4, Sh[1] - 0.6), (Sh[0] + 3.6, Sh[1] - 0.4), (P0[0] + 3.6, P0[1] - 3.0), (P0[0] + 2.8, P0[1] + 1.0), (P0[0] - 3.0, P0[1] + 1.0), (P0[0] - 3.4, P0[1] - 3.0)])
            c.sphere(ch, torso_m, Sh[0] - 1.6, Sh[1] + 2, 5, 7)
            c.sphere(c.ellipse(Sh[0] + 0.6, Sh[1] + 3.8, 4.4, 4.2), torso_m, Sh[0] - 1, Sh[1] + 2, 5, 5)       # the barrel chest
        else:
            c.sphere(c.poly([(Sh[0] - 2.0, Sh[1] - 0.4), (Sh[0] + 1.8, Sh[1]), (P0[0] + 2.6, P0[1] - 1.0), (P0[0] - 2.4, P0[1] + 0.6)]), torso_m, Sh[0] - 1, Sh[1] + 2, 3, 4)
            c.sphere(c.ellipse(P0[0] + 1.6, P0[1] - 2.6, 3.0, 3.0), torso_m, P0[0], P0[1] - 3.6, 3.6, 3.6)     # the pot belly
        if spec.get('robe'):
            c.sphere(c.poly([(P0[0] - 3.0, P0[1] - 1.6), (P0[0] + 3.4, P0[1] - 1.6), (P0[0] + 4.2 + q['feet'][0] * 0.3, G - 3.6), (P0[0] - 3.6, G - 3.0)]), M['cloth'], P0[0] - 1, P0[1], 4, 6, amb=0.3)
        if M['plate'] is not None:
            c.sphere(c.ellipse(Sh[0] + 0.8, Sh[1] + 3.6, 3.6 if hob else 2.6, 3.4 if hob else 2.4), M['plate'], Sh[0], Sh[1] + 2, 4, 4)
        if spec.get('ribcage') and M['bone'] is not None:                    # the ossuary knight's breastplate of ribs
            for i in range(3):
                y_ = Sh[1] + 1.6 + i * 1.8; c.fill(seg_mask(c, (Sh[0] - 1.6, y_), (Sh[0] + 3.4, y_ + 0.8), 1.1) | seg_mask(c, (Sh[0] + 3.4, y_ + 0.8), (Sh[0] + 3.8, y_ + 1.8), 1.1), M['bone'], 0.6)
        if M['paint'] is not None and spec.get('bare'):
            for i in range(2): c.fill(seg_mask(c, (Sh[0] - 1.0 + i * 1.8, Sh[1] + 2.0), (Sh[0] + 0.4 + i * 1.8, Sh[1] + 5.0), 1.0), M['paint'], 0.5)
        if M['belt'] is not None:
            c.fill(c.poly([(P0[0] - 3.2, P0[1] - 1.4), (P0[0] + 3.6, P0[1] - 1.6), (P0[0] + 3.6, P0[1] - 0.2), (P0[0] - 3.2, P0[1] + 0.2)]), M['belt'], 0.45)
        if not spec.get('robe') and M['legs'] is not None and not hob:      # a loincloth flap
            c.fill(c.poly([(P0[0] - 0.4, P0[1] - 0.4), (P0[0] + 2.8, P0[1] - 0.4), (P0[0] + 2.2, P0[1] + 3.0), (P0[0] + 0.2, P0[1] + 3.0)]), M['legs'], 0.5)
        if spec.get('strap') and M['belt'] is not None:
            c.fill(seg_mask(c, (Sh[0] - 2.6, Sh[1] + 0.4), (P0[0] + 2.4, P0[1] - 1.6), 1.2), M['belt'], 0.4)
    # the head
    hx, hy = Hc
    sq = q['expr'] == 'squint'; grit = q['expr'] == 'grit'
    if skel:
        limb(c, [(Sh[0] - 0.4, Sh[1] + 0.8), (hx - 0.8, hy + 2.4)], [1.6, 1.6], M['bone'], shade='flat', lit=0.5)      # 0.92.0: the neck bones, so the skull never floats
        sk = c.ellipse(hx, hy, hr[0] * 0.9, hr[1] * 0.85); c.sphere(sk, M['bone'], hx - 1.4, hy - 1.6, hr[0], hr[1])
        c.face(c.poly([(hx + 2.4, hy - 0.6), (hx + 7.4, hy + 1.2), (hx + 2.8, hy + 1.8)]), M['bone'], (0.2, -0.4, 0.9), amb=0.45)     # the long nose bone
        c.face(c.poly([(hx - 0.6, hy + 2.2), (hx + 4.2, hy + 2.6 + (1.4 if grit else 0)), (hx + 3.6, hy + 4.0 + (1.6 if grit else 0)), (hx - 0.4, hy + 3.8)]), M['bone'], (0, 0.4, 1), amb=0.4)
        c.fill(c.ellipse(hx + 1.2, hy - 0.4, 1.6, 1.5), c.mat('ink', 2, 1), 0.4)
        if not sq: c.put(hx + 1.4, hy - 0.4, PAL.col(*spec['eye']))
        c.put(hx + 3.6, hy + 2.8, PAL.col('salt', 3))
        layers.append(flat(c))
    else:
        skin = M['skin']
        if hob:
            c.sphere(c.ellipse(hx, hy, hr[0], hr[1]), skin, hx - 1, hy - 1.4, hr[0] + 0.6, hr[1] + 0.6)
            jaw = c.poly([(hx - 1.2, hy + 1.0), (hx + 4.2, hy + 1.4 + (0.8 if grit else 0)), (hx + 4.0, hy + 3.8 + (1.0 if grit else 0)), (hx - 0.6, hy + 3.6)]); c.face(jaw, skin, (0.1, 0.3, 1), amb=0.4)
            c.face(c.poly([(hx + 2.6, hy - 1.0), (hx + 4.6, hy + 0.4), (hx + 2.8, hy + 1.0)]), skin, (0.3, -0.4, 0.9), amb=0.4)                     # flat nose
            tk = c.mat('salt', 2, 2); c.fill(c.poly([(hx + 3.0, hy + 1.6), (hx + 3.8, hy - 0.2), (hx + 3.9, hy + 1.6)]), tk, 0.6)             # the tusk
            c.face(c.poly([(hx - 2.4, hy - 0.6), (hx - 6.2, hy - 2.8), (hx - 2.8, hy + 0.8)]), skin, (-0.4, -0.6, 0.6), amb=0.3)                # short ear swept back
            bx_, by_ = hx + 1.6, hy - 0.6
            c.put(bx_ - 1, by_ - 1, PAL.col(spec['skin'][0], 0)); c.put(bx_, by_ - 1, PAL.col(spec['skin'][0], 0)); c.put(bx_ + 1, by_ - 1, PAL.col(spec['skin'][0], 0))
            if sq: c.put(bx_, by_, PAL.col('ink', 1)); c.put(bx_ + 1, by_, PAL.col('ink', 1))
            else: c.put(bx_ + 0.4, by_, PAL.col(*spec['eye']))
        else:
            c.sphere(c.ellipse(hx, hy, hr[0], hr[1]), skin, hx - 1.4, hy - 1.6, hr[0] + 0.6, hr[1] + 0.6)
            ear = c.poly([(hx - 1.4, hy - 2.2), (hx - 9.4, hy - 4.4), (hx - 8.0, hy - 3.0), (hx - 1.6, hy + 0.6)]); c.face(ear, skin, (-0.3, -0.7, 0.6), amb=0.32)
            c.fill(c.poly([(hx - 2.4, hy - 1.6), (hx - 7.6, hy - 3.4), (hx - 2.6, hy - 0.2)]), c.mat(spec['skin'][0], 2, max(1, spec['skin'][1] - 1)), 0.3)   # inside the ear
            c.face(c.poly([(hx + 3.0, hy - 1.2), (hx + 7.6, hy + 1.4), (hx + 3.6, hy + 1.8)]), skin, (0.3, -0.5, 0.8), amb=0.45)                     # long pointed nose
            mo = c.poly([(hx + 0.6, hy + 2.6), (hx + 4.4, hy + 2.4 + (1.0 if grit else 0)), (hx + 3.8, hy + 3.4 + (1.0 if grit else 0)), (hx + 0.8, hy + 3.4)])
            c.fill(mo, c.mat('ink', 2, 1), 0.4); c.put(hx + 3.4, hy + 2.6, PAL.col('salt', 3))
            ex_, ey_ = hx + 1.8, hy - 0.8
            if sq: c.put(ex_ - 1, ey_ + 0.4, PAL.col('ink', 1)); c.put(ex_, ey_ + 0.4, PAL.col('ink', 1)); c.put(ex_ + 1, ey_ + 0.4, PAL.col('ink', 1))
            else:
                c.put(ex_ - 0.6, ey_, PAL.col(*spec['eye'])); c.put(ex_ + 0.4, ey_, PAL.col(*spec['eye'])); c.put(ex_ + 0.4, ey_ + 1, PAL.col('ink', 1)); c.put(ex_ - 0.6, ey_ + 1, PAL.col(*spec['eye']))
                c.put(ex_ - 1, ey_ - 1, PAL.col(spec['skin'][0], 0)); c.put(ex_, ey_ - 1.6, PAL.col(spec['skin'][0], 0)); c.put(ex_ + 1, ey_ - 1.6, PAL.col(spec['skin'][0], 0))
        # headgear
        hat = spec.get('hat')
        if hat == 'bandana' and M['hat'] is not None:
            c.sphere(c.ellipse(hx - 0.4, hy - hr[1] * 0.55, hr[0] * 0.95, hr[1] * 0.55) & c.rect(0, 0, S, hy - 0.4), M['hat'], hx - 1.4, hy - hr[1], hr[0], hr[1] * 0.7, amb=0.32)
            tl = [(hx - hr[0] + 0.6, hy - hr[1] * 0.4), (hx - hr[0] - 2.4, hy - hr[1] * 0.2 + q['cape']), (hx - hr[0] - 3.4, hy + 0.8 + q['cape'] * 1.6)]
            limb(c, tl, [1.4, 1.2, 1.0], M['hat'])
        elif hat == 'hood' and M['hat'] is not None:
            hm = c.ellipse(hx - 0.6, hy - 0.6, hr[0] + 1.0, hr[1] + 1.2) & ~c.ellipse(hx + 2.2, hy + 0.6, hr[0] * 0.62, hr[1] * 0.8)
            c.sphere(hm, M['hat'], hx - 2, hy - 2, hr[0] + 1.4, hr[1] + 1.6, amb=0.3)
            c.sphere(c.poly([(hx - 2.0, hy + 2.6), (hx - 5.0, hy + 4.6), (hx - 1.0, hy + 5.6)]), M['hat'], hx - 3, hy + 3, 3, 3, amb=0.3)
        elif hat == 'helm' and M['hat'] is not None:
            c.sphere(c.ellipse(hx - 0.4, hy - hr[1] * 0.45, hr[0] + 0.4, hr[1] * 0.7) & c.rect(0, 0, S, hy + 0.2), M['hat'], hx - 1.4, hy - hr[1], hr[0], hr[1] * 0.8, amb=0.32)
            c.fill(c.rect(hx + 1.0, hy - 0.6, hx + hr[0] + 0.4, hy + 0.4), M['hat'], 0.3)                                                     # the cheek plate
        elif hat == 'skull' and M['bone'] is not None:                    # a beast's skull for a helm
            sk = c.poly([(hx - 3.4, hy - 1.4), (hx - 1.0, hy - 4.6), (hx + 3.0, hy - 4.2), (hx + 6.4, hy - 1.6), (hx + 5.6, hy + 0.2), (hx - 3.0, hy + 0.6)])
            c.sphere(sk, M['bone'], hx - 1, hy - 3, 5, 3)
            c.fill(c.ellipse(hx + 1.6, hy - 1.8, 1.2, 1.0), c.mat('ink', 2, 1), 0.4); c.put(hx + 1.6, hy - 1.8, PAL.col(*spec['eye']))
        if spec.get('mask') and M['mask'] is not None:                    # a face cloth below the eyes / a bone mask
            if spec['mask'] == 'cloth': c.sphere(c.poly([(hx - 0.6, hy + 0.6), (hx + 5.0, hy + 0.8), (hx + 4.2, hy + 4.2), (hx - 0.2, hy + 4.0)]), M['mask'], hx + 1, hy + 1, 3, 3, amb=0.35)
            else:
                c.sphere(c.poly([(hx + 0.2, hy - 2.6), (hx + 5.0, hy - 1.6), (hx + 4.6, hy + 3.2), (hx + 0.6, hy + 3.6)]), M['mask'], hx + 1, hy - 1, 3, 3.4, amb=0.4)
                c.fill(c.ellipse(hx + 2.6, hy - 0.6, 1.0, 0.9), c.mat('ink', 2, 1), 0.4); c.put(hx + 2.6, hy - 0.6, PAL.col(*spec['eye']))
        if spec.get('horns') and M['horn'] is not None:
            hp = bez((hx - 0.6, hy - hr[1] + 0.6), (hx - 2.4, hy - hr[1] - 3.6), (hx + 0.6, hy - hr[1] - 6.0), 7); limb(c, hp, [1.8, 1.6, 1.4, 1.2, 1.0, 0.8, 0.6], M['horn'])
        if spec.get('crest') and M['tuft'] is not None:
            c.sphere(c.poly([(hx - 1.6, hy - hr[1] - 0.4), (hx - 0.4, hy - hr[1] - 4.0), (hx + 1.4, hy - hr[1] - 3.2), (hx + 1.2, hy - hr[1] + 0.2)]), M['tuft'], hx - 1, hy - hr[1] - 2, 2, 2.4, amb=0.35)
        if spec.get('topknot') and M['hair'] is not None:
            c.sphere(c.ellipse(hx - 1.0, hy - hr[1] - 0.6, 1.6, 1.4), M['hair'], hx - 1.6, hy - hr[1] - 1, 2, 1.8)
            limb(c, [(hx - 2.0, hy - hr[1] - 0.6), (hx - 4.2, hy - hr[1] + 1.4 + q['cape'] * 0.6)], [1.4, 1.0], M['hair'])
        if M['paint'] is not None and not spec.get('mask'):
            c.fill(seg_mask(c, (hx + 0.4, hy + 0.2), (hx + 2.4, hy + 0.8), 1.0), M['paint'], 0.5)
        if spec.get('pauldron') and M['plate'] is not None:
            c.sphere(c.ellipse(Sh[0] + 0.2, Sh[1] + 0.6, 3.0, 2.2), M['plate'], Sh[0] - 1, Sh[1], 3.4, 2.6)
        if spec.get('bonepauldron') and M['bone'] is not None:
            c.sphere(c.ellipse(Sh[0] + 0.2, Sh[1] + 0.6, 3.0, 2.2), M['bone'], Sh[0] - 1, Sh[1], 3.4, 2.6)
            limb(c, [(Sh[0] - 0.6, Sh[1] - 0.8), (Sh[0] - 1.6, Sh[1] - 3.4)], [1.2, 0.8], M['bone'])
        layers.append(flat(c))
    # ---- layer 3: the near arm and the weapon
    c3 = SC(S, k, 4); M3 = mats_of(c3, spec)
    hand = arm(c3, M3, True)
    wmats = {'wood': M3['wood'], 'metal': M3['metal'], 'glow': M3['glow'], 'bone': M3['bone'], 'tuft': M3['tuft'], 'string': spec.get('string', ('salt',))[0] if spec.get('string') else None}
    if spec['weapon'] == 'bow':
        weapon(c3, 'bow', hand, q['wa'], wmats, draw=q['draw'])
        # the draw hand on the string
        dh = (hand[0] - q['draw'] * 6.0 - 0.4, hand[1]); fsh = (Sh[0] - 1.0, Sh[1] + 0.8)
        el = ik(fsh, dh, 4.6, 4.6, -1); w = 3.0
        limb(c3, [fsh, el], [w + 0.4, w], M3['cloth'] if spec.get('sleeves') else M3['skin']); limb(c3, [el, dh], [w, w - 0.2], M3['skin'])
        c3.sphere(c3.ellipse(dh[0], dh[1], 1.6, 1.6), M3['skin'], dh[0] - 0.5, dh[1] - 0.5, 2, 2)
    else:
        weapon(c3, spec['weapon'], hand, q['wa'], wmats, glow_on=q['glow'])
        c3.sphere(c3.ellipse(hand[0], hand[1], 1.5 if spec['kind'] != 'hob' else 2.0, 1.5 if spec['kind'] != 'hob' else 2.0), M3['bone'] if skel else M3['skin'], hand[0] - 0.5, hand[1] - 0.5, 2, 2)
    layers.append(flat(c3))
    return compose(layers)


def front(spec, step=0, k=1.0, back=False):
    """Toward you (or away): legs apart, arms at the sides, the weapon in the right hand (the viewer's left), ears out to both sides."""
    hob = spec['kind'] == 'hob'; skel = spec.get('skeleton', False); G = spec['G']
    c = SC(S, k, 5 if back else 4); M = mats_of(c, spec); mid = 24.0
    if hob: hip_y, sh_y, hd_y, hr = G - 13.0, G - 23.4, G - 28.2, (3.9, 3.8)
    else: hip_y, sh_y, hd_y, hr = G - 8.6, G - 15.4, G - 20.8, (5.6, 4.9)
    bob = 0.6 if step else 0.0
    tw = 5.2 if hob else 3.4
    if back and M['cape'] is not None:
        c.sphere(c.poly([(mid - tw - 1.0, sh_y), (mid + tw + 1.0, sh_y), (mid + tw + 2.0, G - 3.0), (mid - tw - 2.0, G - 3.0)]), M['cape'], mid - 2, sh_y + 4, 6, 10, amb=0.3)
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if kk == step % 2 else 0; x_ = mid + sgn * (2.4 if hob else 1.8)
        if skel:
            bone_shape(c, (x_, hip_y), (x_ + sgn * 0.4, (hip_y + G) / 2.0), 1.8, M['bone']); bone_shape(c, (x_ + sgn * 0.4, (hip_y + G) / 2.0), (x_, G - 1.6 - up), 1.6, M['bone'])
            c.fill(c.rect(x_ - 1.4, G - 1.6 - up, x_ + 1.6, G - 0.4 - up), M['bone'], 0.5)
            continue
        legm = M['skin'] if (spec.get('bare_legs') or M['legs'] is None) else M['legs']
        limb(c, [(x_, hip_y), (x_ + sgn * 0.6, (hip_y + G) / 2.0), (x_, G - 1.6 - up)], [3.6 if hob else 2.4, 3.2 if hob else 2.2, 3.0 if hob else 2.0], legm if hob or spec.get('robe') else M['skin'])
        if hob or spec.get('boots'):
            bm = M['boot'] if M['boot'] is not None else legm; c.fill(c.rect(x_ - 2.0, G - 5.0 - up, x_ + 2.0, G - 0.2 - up), bm, 0.45)
        else: c.fill(c.rect(x_ - 1.8, G - 1.8 - up, x_ + 2.0, G - 0.2 - up), M['skin'], 0.45)
    if skel:
        c.sphere(c.ellipse(mid, hip_y, 3.0, 1.6), M['bone'], mid - 1, hip_y - 1, 3, 2)
        if M['cloth'] is not None: c.sphere(c.poly([(mid - 3.4, hip_y - 1.0), (mid + 3.4, hip_y - 1.0), (mid + 3.0, hip_y + 3.0), (mid, hip_y + 2.0), (mid - 3.0, hip_y + 3.4)]), M['cloth'], mid - 1, hip_y, 4, 3, amb=0.3)
        for (x_, y_) in [(mid, hip_y - 1.6 - i * 1.6) for i in range(4)]: c.sphere(c.ellipse(x_, y_, 0.9, 0.8), M['bone'], x_ - 0.3, y_ - 0.4, 1.2, 1.2)
        for i in range(3):
            for sgn in (-1, 1): c.fill(seg_mask(c, (mid, sh_y + 1.2 + i * 1.6), (mid + sgn * 3.0, sh_y + 1.8 + i * 1.6), 1.0), M['bone'], 0.55)
    else:
        torso_m = M['skin'] if spec.get('bare') else M['cloth']
        if spec.get('robe'):
            c.sphere(c.poly([(mid - tw, sh_y), (mid + tw, sh_y), (mid + tw + 1.4, G - 3.0), (mid - tw - 1.4, G - 3.0)]), M['cloth'], mid - 1.6, sh_y + 4, 5, 9)
        c.sphere(c.poly([(mid - tw, sh_y), (mid + tw, sh_y), (mid + tw * 0.9, hip_y + 0.6), (mid - tw * 0.9, hip_y + 0.6)]), torso_m, mid - 1.6, sh_y + 3, tw + 1.6, 6)
        if not hob and not back: c.sphere(c.ellipse(mid, hip_y - 2.4, 2.8, 2.4), torso_m, mid - 1, hip_y - 3.4, 3.2, 3)
        if M['plate'] is not None and not back: c.sphere(c.ellipse(mid, sh_y + 3.4, tw * 0.7, 3.0), M['plate'], mid - 1, sh_y + 2, tw * 0.8, 3.6)
        if spec.get('ribcage') and M['bone'] is not None and not back:
            for i in range(3):
                for sgn in (-1, 1): c.fill(seg_mask(c, (mid + sgn * 0.6, sh_y + 1.6 + i * 1.8), (mid + sgn * (tw - 0.6), sh_y + 2.2 + i * 1.8), 1.1), M['bone'], 0.6)
        if M['paint'] is not None and spec.get('bare') and not back:
            for sgn in (-1, 1): c.fill(seg_mask(c, (mid + sgn * 1.6, sh_y + 2.0), (mid + sgn * 2.2, sh_y + 5.0), 1.0), M['paint'], 0.5)
        if M['belt'] is not None: c.fill(c.rect(mid - tw * 0.95, hip_y - 1.4, mid + tw * 0.95, hip_y + 0.2), M['belt'], 0.45)
        if not spec.get('robe') and M['legs'] is not None and not hob and not back:
            c.fill(c.poly([(mid - 1.4, hip_y - 0.2), (mid + 1.4, hip_y - 0.2), (mid + 1.0, hip_y + 3.2), (mid - 1.0, hip_y + 3.2)]), M['legs'], 0.5)
        if spec.get('strap') and M['belt'] is not None and not back: c.fill(seg_mask(c, (mid - tw + 0.6, sh_y + 0.4), (mid + tw - 0.6, hip_y - 1.6), 1.2), M['belt'], 0.4)
    # arms at the sides; the weapon in the right hand (on the viewer's left from the front, the right from behind)
    for sgn in (-1, 1):
        sh = (mid + sgn * (tw + (0.6 if hob else 0.4)), sh_y + 1.0); hand = (sh[0] + sgn * (1.0 if hob else 1.6), sh[1] + (8.0 if hob else 7.4) + (bob if sgn > 0 else -bob))
        w = 3.0 if hob else 1.8
        if skel: bone_shape(c, sh, ((sh[0] + hand[0]) / 2.0, (sh[1] + hand[1]) / 2.0), 1.6, M['bone']); bone_shape(c, ((sh[0] + hand[0]) / 2.0, (sh[1] + hand[1]) / 2.0), hand, 1.4, M['bone'])
        else:
            limb(c, [sh, hand], [w + 0.4, w], M['cloth'] if spec.get('sleeves') else M['skin'])
            if spec.get('bracer') and M['belt'] is not None: limb(c, [(sh[0] + (hand[0] - sh[0]) * 0.55, sh[1] + (hand[1] - sh[1]) * 0.55), (sh[0] + (hand[0] - sh[0]) * 0.85, sh[1] + (hand[1] - sh[1]) * 0.85)], [w + 0.4, w + 0.2], M['belt'])
        c.sphere(c.ellipse(hand[0], hand[1], w * 0.6 + 0.4, w * 0.6 + 0.4), M['bone'] if skel else M['skin'], hand[0] - 0.5, hand[1] - 0.5, w, w)
        wside = -1 if not back else 1
        if sgn == wside:
            wmats = {'wood': M['wood'], 'metal': M['metal'], 'glow': M['glow'], 'bone': M['bone'], 'tuft': M['tuft'], 'string': spec.get('string', ('salt',))[0] if spec.get('string') else None}
            W = spec['weapon']; ang = {'blade': 100, 'staff': -88, 'axe': 96, 'greataxe': 96, 'spear': -88, 'bow': 0, 'boneclub': 96, 'boneblade': 100}[W]
            if not hob and W in ('blade', 'boneclub'): ang = 148 if not back else 32         # 0.92.0: a goblin's short arm: the blade or club angled out, its tip clear of the ground
            if W == 'bow': weapon(c, 'bow', (hand[0] - 0.4, hand[1] - 2.0), 0 if not back else 180, wmats)
            else: weapon(c, W, hand, ang, wmats)
    if spec.get('pauldron') and M['plate'] is not None:
        c.sphere(c.ellipse(mid - tw - 0.4, sh_y + 0.6, 2.8, 2.2), M['plate'], mid - tw - 1, sh_y, 3, 2.4)
    if spec.get('bonepauldron') and M['bone'] is not None:
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * (tw + 0.2), sh_y + 0.4, 2.6, 2.0), M['bone'], mid + sgn * tw - 1, sh_y, 3, 2.4)
    # the head, the ears out to both sides
    hx, hy = mid, hd_y + (0.4 if step else 0.0)
    if skel:
        c.sphere(c.ellipse(hx, hy, hr[0] * 0.9, hr[1] * 0.85), M['bone'], hx - 1.4, hy - 1.6, hr[0], hr[1])
        if not back:
            for sgn in (-1, 1): c.fill(c.ellipse(hx + sgn * 1.9 - (0.5 if sgn > 0 else 0), hy - 0.4, 1.4, 1.4), c.mat('ink', 2, 1), 0.4); c.put(hx + sgn * 1.9 - (0.5 if sgn > 0 else 0), hy - 0.4, PAL.col(*spec['eye']))
            c.face(c.poly([(hx - 0.8, hy + 0.6), (hx + 0.8, hy + 0.6), (hx, hy + 2.6)]), M['bone'], (0, 0.2, 1), amb=0.5)
            c.fill(c.rect(hx - 2.0, hy + 2.6, hx + 2.0, hy + 3.4), c.mat('ink', 2, 1), 0.4); c.put(hx - 1.6, hy + 2.6, PAL.col('salt', 3)); c.put(hx + 1.2, hy + 2.6, PAL.col('salt', 3))
        return finish(c)
    skin = M['skin']
    if hob:
        for sgn in (-1, 1): c.face(c.poly([(hx + sgn * 3.0, hy - 1.0), (hx + sgn * 6.0, hy - 3.0), (hx + sgn * 3.4, hy + 1.0)]), skin, (-0.3, -0.6, 0.7), amb=0.3)
        c.sphere(c.ellipse(hx, hy, hr[0], hr[1]), skin, hx - 1, hy - 1.4, hr[0] + 0.6, hr[1] + 0.6)
        if not back:
            c.face(c.poly([(hx - 3.0, hy + 1.0), (hx + 3.0, hy + 1.0), (hx + 2.6, hy + 4.0), (hx - 2.6, hy + 4.0)]), skin, (0, 0.3, 1), amb=0.4)
            for sgn in (-1, 1): c.put(hx + sgn * 1.8 - (0.5 if sgn > 0 else 0), hy + 1.6, PAL.col('salt', 3)); c.put(hx + sgn * 1.8 - (0.5 if sgn > 0 else 0), hy + 0.8, PAL.col('salt', 3))
            for sgn in (-1, 1):
                ex = hx + sgn * 1.6 - (1.0 if sgn > 0 else 0); c.put(ex, hy - 0.8, PAL.col(*spec['eye'])); c.put(ex - sgn * 0.0, hy - 1.8, PAL.col(spec['skin'][0], 0))
            c.put(hx - 0.5, hy + 0.4, PAL.col(spec['skin'][0], 1))
    else:
        for sgn in (-1, 1):
            ear = c.poly([(hx + sgn * 3.6, hy - 1.8), (hx + sgn * 10.4, hy - 3.6), (hx + sgn * 9.0, hy - 2.0), (hx + sgn * 3.6, hy + 1.0)]); c.face(ear, skin, (-0.3, -0.7, 0.6), amb=0.32)
            if not back: c.fill(c.poly([(hx + sgn * 4.2, hy - 1.2), (hx + sgn * 8.8, hy - 2.8), (hx + sgn * 4.2, hy + 0.4)]), c.mat(spec['skin'][0], 2, max(1, spec['skin'][1] - 1)), 0.3)
        c.sphere(c.ellipse(hx, hy, hr[0], hr[1]), skin, hx - 1.4, hy - 1.6, hr[0] + 0.6, hr[1] + 0.6)
        if not back:
            c.face(c.poly([(hx - 0.9, hy - 0.4), (hx + 0.9, hy - 0.4), (hx + 0.4, hy + 2.6), (hx - 0.4, hy + 2.6)]), skin, (0.1, 0.1, 1), amb=0.5)
            c.fill(c.rect(hx - 2.6, hy + 2.8, hx + 2.6, hy + 3.6), c.mat('ink', 2, 1), 0.4); c.put(hx - 2.0, hy + 2.8, PAL.col('salt', 3)); c.put(hx + 1.4, hy + 2.8, PAL.col('salt', 3))
            for sgn in (-1, 1):
                ex = hx + sgn * 2.2 - (1.0 if sgn > 0 else 0)
                c.put(ex, hy - 1.0, PAL.col(*spec['eye'])); c.put(ex + (1 if sgn < 0 else 0), hy - 1.0, PAL.col(*spec['eye'])); c.put(ex + (1 if sgn < 0 else 0) - (0 if sgn < 0 else 0), hy, PAL.col('ink', 1))
                c.put(ex - sgn * 0.0, hy - 2.0, PAL.col(spec['skin'][0], 0))
    hat = spec.get('hat')
    if hat == 'bandana' and M['hat'] is not None:
        c.sphere(c.ellipse(hx, hy - hr[1] * 0.5, hr[0] * 0.98, hr[1] * 0.55) & c.rect(0, 0, S, hy - 1.0), M['hat'], hx - 1.4, hy - hr[1], hr[0], hr[1] * 0.7, amb=0.32)
        if back: limb(c, [(hx - 0.4, hy - 1.0), (hx - 1.4, hy + 3.0)], [1.4, 1.0], M['hat']); limb(c, [(hx + 0.4, hy - 1.0), (hx + 1.6, hy + 2.6)], [1.4, 1.0], M['hat'])
    elif hat == 'hood' and M['hat'] is not None:
        hm = c.ellipse(hx, hy - 0.4, hr[0] + 1.0, hr[1] + 1.2)
        if not back: hm &= ~c.ellipse(hx, hy + 0.8, hr[0] * 0.66, hr[1] * 0.82)
        c.sphere(hm, M['hat'], hx - 2, hy - 2, hr[0] + 1.4, hr[1] + 1.6, amb=0.3)
    elif hat == 'helm' and M['hat'] is not None:
        c.sphere(c.ellipse(hx, hy - hr[1] * 0.45, hr[0] + 0.4, hr[1] * 0.7) & c.rect(0, 0, S, hy + 0.2), M['hat'], hx - 1.4, hy - hr[1], hr[0], hr[1] * 0.8, amb=0.32)
        for sgn in (-1, 1): c.fill(c.rect(hx + sgn * hr[0] - (1.0 if sgn > 0 else 0), hy - 0.6, hx + sgn * hr[0] + (1.0 if sgn < 0 else 0), hy + 2.0), M['hat'], 0.3)
    elif hat == 'skull' and M['bone'] is not None:
        c.sphere(c.ellipse(hx, hy - 1.8, hr[0] + 0.8, hr[1] * 0.8), M['bone'], hx - 1, hy - 3, hr[0] + 1, hr[1])
        if not back:
            for sgn in (-1, 1): c.fill(c.ellipse(hx + sgn * 1.7 - (0.5 if sgn > 0 else 0), hy - 1.6, 1.1, 1.0), c.mat('ink', 2, 1), 0.4); c.put(hx + sgn * 1.7 - (0.5 if sgn > 0 else 0), hy - 1.6, PAL.col(*spec['eye']))
    if spec.get('mask') and M['mask'] is not None and not back:
        if spec['mask'] == 'cloth': c.sphere(c.poly([(hx - hr[0] + 0.6, hy + 0.4), (hx + hr[0] - 0.6, hy + 0.4), (hx + hr[0] - 1.4, hy + 4.2), (hx - hr[0] + 1.4, hy + 4.2)]), M['mask'], hx - 1, hy + 1, 3, 3, amb=0.35)
        else:
            c.sphere(c.poly([(hx - 3.0, hy - 2.2), (hx + 3.0, hy - 2.2), (hx + 2.4, hy + 3.8), (hx - 2.4, hy + 3.8)]), M['mask'], hx - 1, hy - 1, 3, 3.4, amb=0.4)
            for sgn in (-1, 1): c.fill(c.ellipse(hx + sgn * 1.5 - (0.5 if sgn > 0 else 0), hy - 0.6, 1.0, 0.9), c.mat('ink', 2, 1), 0.4); c.put(hx + sgn * 1.5 - (0.5 if sgn > 0 else 0), hy - 0.6, PAL.col(*spec['eye']))
    if spec.get('horns') and M['horn'] is not None:
        for sgn in (-1, 1):
            hp = bez((hx + sgn * 2.0, hy - hr[1] + 0.8), (hx + sgn * 5.4, hy - hr[1] - 1.0), (hx + sgn * 5.0, hy - hr[1] - 5.4), 7); limb(c, hp, [1.8, 1.6, 1.4, 1.2, 1.0, 0.8, 0.6], M['horn'])
    if spec.get('crest') and M['tuft'] is not None:
        c.sphere(c.poly([(hx - 1.2, hy - hr[1] - 0.2), (hx - 0.6, hy - hr[1] - 4.0), (hx + 0.8, hy - hr[1] - 4.0), (hx + 1.2, hy - hr[1] - 0.2)]), M['tuft'], hx - 1, hy - hr[1] - 2, 2, 2.4, amb=0.35)
    if spec.get('topknot') and M['hair'] is not None:
        c.sphere(c.ellipse(hx, hy - hr[1] - 0.6, 1.6, 1.4), M['hair'], hx - 0.6, hy - hr[1] - 1, 2, 1.8)
    if M['paint'] is not None and not back and not spec.get('mask'):
        for sgn in (-1, 1): c.fill(seg_mask(c, (hx + sgn * 1.4, hy + 0.2), (hx + sgn * 3.0, hy + 0.8), 1.0), M['paint'], 0.5)
    return finish(c)


def folk_frames(spec, k=1.0):
    return [side(spec, q, k) for q in poses(spec)] + [front(spec, 0, k), front(spec, 1, k), front(spec, 0, k, True), front(spec, 1, k, True)]


# ------------------------------------------------------------------ the folk (ramp, first step[, tones])
FOLK = {
    'foe_raider': dict(kind='gob', G=45, attack='slam', weapon='blade', eye=('cloth_yellow', 3), skin=('skin_hobgoblin', 2), cloth=('sand', 4), legs=('barrens', 3),
                       belt=('leather', 1), hat='bandana', hatcol=('cloth_white', 2), mask='cloth', maskcol=('barrens', 2), wood=('wood_dark', 1, 2), metal=('steel', 2)),
    'foe_hexer': dict(kind='gob', G=45, attack='burst', weapon='staff', eye=('fire', 3), skin=('skin_hobgoblin', 1), cloth=('cloth_purple', 1), robe=True, sleeves=True,
                      belt=('gold', 2, 2), hat='hood', hatcol=('cloth_purple', 1), wood=('wood_dark', 1, 2), metal=('brass', 2), glow=('fire', 2, 2)),
    'foe_warlord': dict(kind='hob', G=45, attack='charge', weapon='greataxe', eye=('cloth_yellow', 3), skin=('skin_hobgoblin', 1), cloth=('skin_hobgoblin', 1), bare=True, legs=('soil', 2),
                        belt=('cloth_red', 1), boot=('leather', 1), cape=('cloth_red', 1), paint=('cloth_yellow', 2, 2), horns=True, horn=('marble', 1), pauldron=True, strap=True, bracer=True,
                        wood=('wood_dark', 1, 2), metal=('steel', 2)),
    'foe_marauder': dict(kind='hob', G=45, attack='charge', weapon='axe', eye=('cloth_yellow', 3), skin=('skin_hobgoblin', 2), cloth=('skin_hobgoblin', 2), bare=True, legs=('leather', 2),
                         belt=('leather', 1), boot=('bark', 1), paint=('cloth_red', 1, 2), topknot=True, hair=('hair_black', 1), strap=True, bracer=True,
                         wood=('wood', 1, 2), metal=('iron', 2)),
    'foe_howler': dict(kind='hob', G=45, attack='volley', weapon='bow', eye=('cloth_yellow', 3), skin=('skin_hobgoblin', 2), cloth=('cloth_navy', 2), sleeves=True, legs=('cloth_gray', 1),
                       belt=('leather', 1), boot=('cloth_black', 1), hat='bandana', hatcol=('cloth_gray', 2), paint=('cloth_white', 2, 2), bracer=True, wood=('wood', 1, 2), metal=('steel', 2), string=('salt', 3)),
    'foe_khan': dict(kind='hob', G=45, attack='charge', weapon='spear', eye=('cloth_yellow', 3), skin=('skin_hobgoblin', 2), cloth=('leather', 2), sleeves=True, legs=('cloth_brown', 1),
                     belt=('gold', 2, 2), boot=('bark', 1), cape=('cloth_white', 2), plate=('copper', 2), pauldron=True, hat='helm', hatcol=('iron', 2), horns=True, crest=True,
                     tuft=('cloth_red', 1, 2), horn=('hair_black', 1, 2), paint=('cloth_red', 1, 2), wood=('wood_dark', 1, 2), metal=('steel', 2)),
    'foe_bonepicker': dict(kind='gob', G=45, attack='slam', weapon='boneclub', skeleton=True, eye=('fire', 3), bone=('cloth_white', 1), cloth=('cloth_brown', 1),
                           wood=('wood_dark', 1, 2), metal=('iron', 2)),
    'foe_gravewarden': dict(kind='gob', G=45, attack='charge', weapon='spear', eye=('magic_teal', 3), skin=('skin_goblin', 1), cloth=('cloth_black', 1), robe=True, sleeves=True,
                            hat='hood', hatcol=('cloth_black', 1), mask='bone', maskcol=('cloth_white', 1), belt=('cloth_purple', 1, 2), bone=('cloth_white', 1), wood=('wood_dark', 1, 2), metal=('iron', 2), cape=('cloth_purple', 1)),
    'foe_ossuary': dict(kind='hob', G=45, attack='sting', weapon='boneblade', eye=('fire', 3), skin=('skin_hobgoblin', 1), cloth=('cloth_black', 1), sleeves=True, legs=('cloth_black', 1),
                        belt=('cloth_red', 1), boot=('ash', 2), cape=('cloth_red', 1), hat='skull', bone=('cloth_white', 1), ribcage=True, bonepauldron=True, bracer=True,
                        wood=('wood_dark', 1, 2), metal=('iron', 2)),
}
SPECIES = {k_: (v, None, None) for k_, v in FOLK.items()}


def rows(sid, k=1.0):
    return [folk_frames(FOLK[sid], k)]


if __name__ == '__main__':
    import sys
    BG = {'foe_raider': PAL.col('desert', 4), 'foe_hexer': PAL.col('desert', 4), 'foe_warlord': PAL.col('desert', 4), 'foe_marauder': PAL.col('grass_steppe', 4),
          'foe_howler': PAL.col('grass_steppe', 4), 'foe_khan': PAL.col('grass_steppe', 4), 'foe_bonepicker': PAL.col('barrens', 4), 'foe_gravewarden': PAL.col('barrens', 4),
          'foe_ossuary': PAL.col('barrens', 4)}
    for sid in (sys.argv[1:] or FOLK):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
