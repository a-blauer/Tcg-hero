# 0.92.0 (cr2): the Tidelands' folk: the goblin and hobgoblin crews of the Saltwind Coast, the lizard folk and their goblin bog witch of
# Mirefen, and the spore goblins of Sporehollow. Built on a copy of the Greenlands' folk rig (art92_cr1_folk.py, by the region 1 helper),
# so every goblin in the game is drawn by one hand, with region 2's heads, hats, gear and tribes added.
# GOBLINS (never people): short, with a big head, long pointed ears swept back, a long hooked nose, a wide mouth, small bright eyes; a
#   small hunched body on short legs; two arms, two legs, two eyes, one weapon held in the leading hand, clear of the body.
#   REEF TEAL in sailors' rags: the GOBLIN PIRATE in a red bandana, a white shirt and blue trousers, with a cutlass; the GOBLIN HARPOONER
#   bare-chested under a straw hat with a blue band, a red neckerchief, a barbed harpoon on a line (it throws it); their HOBGOBLIN REEF
#   CAPTAIN a head taller, tusked, in a black tricorn with gold trim, a long red coat over a white shirt, a blue cape, boots and a cutlass.
#   BOG OLIVE: the GOBLIN BOG WITCH in a dark robe trimmed green and a black pointed hat bent at the tip, a staff with a green-lit orb.
#   SPORE PALE, the mushrooms have taken them: the SPORE GOBLIN with a red mushroom cap grown over its head, in a purple shirt, with a
#   club; the SPORE SHAMAN under a broad violet cap, robed, with a staff lit teal; the MOLD MOTHER, the oldest, bent double under a gold
#   cap, a wine cape over her robe, teal paint, a staff.
# LIZARD FOLK (Mirefen's own, not goblins and never people): upright lizards with a long snout, an eye at each side of the head, no ears,
#   a crest of spines from brow to nape, scaly limbs with three-clawed hands and feet, a long tail. The MIRE LIZARD in a leather harness
#   with a reed spear; the MIRE SEER older and bigger, robed, with a crest of yellow spines and a staff topped with a glowing teal stone.
# Frames: 0-1 idle, 2-5 run, 6 wind-up, 7 strike, 8 hurt, 9 guard (a deeper wind-up), 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr2_rig import *
from art92_cr2_serpents import body_tube                    # 0.92.0 (cr2): the lizard folk's tails, lit as one smooth tube

G = 45


def rot(p, a, o):
    """Rotate point p about o by a radians."""
    s, c_ = math.sin(a), math.cos(a); x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c_ - y * s, o[1] + x * s + y * c_)


# ------------------------------------------------------------------ weapons
def weapon(c, kind, hand, ang, W, far=False):
    """A weapon held at `hand`, pointing along `ang` (radians, 0 = forward/right, -pi/2 = up). Drawn on canvas c."""
    ca = math.cos(ang); sa = math.sin(ang)
    def at(d, side=0.0): return (hand[0] + ca * d - sa * side, hand[1] + sa * d + ca * side)
    wood = W.get('wood', 'wood'); steel = W.get('steel', 'steel')
    if kind == 'club': kind = 'cudgel'
    if kind == 'cudgel':
        sh = c.mat(wood, 2, 1); hd = c.mat(wood, 3, 1)
        limb(c, [at(-1.0), at(6.0)], [1.6, 2.0], sh, shade='flat', lit=0.5)
        c.sphere(c.ellipse(*at(7.4), 2.4, 2.4), hd, at(7.0)[0] - 0.8, at(7.0)[1] - 0.8, 2.8, 2.8, amb=0.3)
        for d, s_ in ((7.0, 2.4), (8.6, -1.6)): c.put(*at(d, s_), PAL.col(wood, 0))               # knots where branches were cut
    elif kind in ('blade', 'dagger'):
        L = 9.0 if kind == 'blade' else 4.6
        hl = c.mat('leather', 2, 1); bl = c.mat(steel, 2, 3); gd = c.mat(W.get('trim', 'brass'), 2, 2)
        limb(c, [at(-1.4), at(0.8)], [1.6, 1.6], hl, shade='flat', lit=0.45)
        limb(c, [at(1.2, -1.8), at(1.2, 1.8)], [1.2, 1.2], gd, shade='flat', lit=0.6)               # the crossguard
        blade_m = c.poly([at(1.6, -0.9), at(L, -0.4), at(L + 1.6, 0.0), at(L, 0.6), at(1.6, 0.9)])
        c.face(blade_m, bl, (-0.3, -0.7, 0.6), amb=0.45)
        c.thin_line([at(2.2, -0.2), at(L - 0.4, -0.2)], PAL.col(steel, -1))                        # the edge catches the light
    elif kind == 'cutlass':                                                     # 0.92.0 (cr2): a pirate's cutlass, its blade curving back to the point
        hl = c.mat('leather', 2, 1); bl = c.mat(steel, 2, 3); gd = c.mat(W.get('trim', 'brass'), 2, 2)
        limb(c, [at(-1.4), at(0.8)], [1.6, 1.6], hl, shade='flat', lit=0.45)
        limb(c, [at(0.6, -1.6), at(1.4, 1.2), at(0.4, 2.0)], [1.0, 1.0, 1.0], gd, shade='flat', lit=0.6)     # the knuckle guard
        blade_m = c.poly([at(1.6, -1.0), at(6.0, -1.2), at(9.4, -0.4), at(10.6, 0.8), at(8.6, 0.6), at(5.0, 0.8), at(1.6, 0.9)])
        c.face(blade_m, bl, (-0.3, -0.7, 0.6), amb=0.45)
        c.thin_line([at(2.2, -0.5), at(8.6, -0.3)], PAL.col(steel, -1))
    elif kind == 'harpoon':                                                     # 0.92.0 (cr2): a barbed harpoon, a coil of line at its butt
        c.thin_line([at(-7.0), at(10.4)], PAL.col(wood, 1))
        tip = c.mat(steel, 2, 3)
        c.face(c.poly([at(10.0, -1.3), at(14.2, 0.0), at(10.0, 1.3), at(10.8, 0.0)]), tip, (-0.3, -0.7, 0.6), amb=0.45)
        c.face(c.poly([at(10.6, -1.2), at(9.0, -2.4), at(9.8, -0.8)]), tip, (-0.3, -0.7, 0.6), amb=0.45)       # the barb
        rope = PAL.col(W.get('rope', 'straw'), 2)
        c.thin_line([at(-6.0), at(-7.4, 1.6), at(-6.6, 3.0), at(-5.2, 2.2)], rope)          # hung a little up the shaft, so it is never cut off by the ground
    elif kind == 'spear':
        c.thin_line([at(-8.0), at(11.0)], PAL.col(wood, 1))
        tip = c.mat(steel, 2, 3); c.face(c.poly([at(10.6, -1.2), at(14.6, 0.0), at(10.6, 1.2), at(10.0, 0.0)]), tip, (-0.3, -0.7, 0.6), amb=0.45)
        c.put(*at(10.0, 0.0), PAL.col(W.get('wrap', 'cloth_red'), 2))
    elif kind == 'staff':
        c.thin_line([at(-6.0), at(9.6)], PAL.col(wood, 1), w=1)
        orb = c.mat(W['orb'], 2, ramp_len(W['orb']) - 3)
        o = at(11.0); c.sphere(c.ellipse(o[0], o[1], 1.9, 1.9), orb, o[0] - 0.6, o[1] - 0.6, 2.2, 2.2, amb=0.5)
        if W.get('feathers'):
            fm = c.mat(W['feathers'], 2); p_ = at(9.4, 1.4); c.face(c.poly([p_, (p_[0] + 1.0, p_[1] + 3.0), (p_[0] - 0.6, p_[1] + 2.6)]), fm, (0, 0.3, 1), amb=0.4)
    elif kind == 'bow':
        # held upright in the leading hand: a curved stave and its string; `ang` is the draw (0 rest, 1 full)
        draw = ang
        top = (hand[0] - 1.2, hand[1] - 6.6); bot = (hand[0] - 1.2, hand[1] + 6.6)
        c.thin_line([top, (hand[0] + 1.4, hand[1] - 3.4), (hand[0] + 1.6, hand[1]), (hand[0] + 1.4, hand[1] + 3.4), bot], PAL.col(wood, 1), w=0.6)   # 1 px at every size, dark: it is all edge
        nock = (hand[0] - 1.2 - draw * 4.6, hand[1])
        c.thin_line([top, nock, bot], PAL.col('bark_pale', 1), w=0.6)
        if draw > 0.2:
            c.thin_line([nock, (hand[0] + 3.2, hand[1])], PAL.col(wood, 1)); c.put(hand[0] + 3.4, hand[1], PAL.col(steel, -2))
        return nock
    elif kind in ('sickle', 'scythe'):
        L = 5.0 if kind == 'sickle' else 13.0; R = 3.4 if kind == 'sickle' else 5.4
        c.thin_line([at(-2.0 if kind == 'sickle' else -6.0), at(L)], PAL.col(wood, 1), w=1)
        # the blade leaves the end of the haft and sweeps round in a hook, its bright edge on the inside
        hook = [at(L + R * math.sin(t), -R * (1 - math.cos(t)) * 1.0) for t in np.linspace(0.0, 2.3, 9)]
        c.thin_line(hook, PAL.col(steel, 0), w=2)
        c.thin_line([at(L + (R - 0.9) * math.sin(t), -(R - 0.9) * (1 - math.cos(t)) - 0.2) for t in np.linspace(0.5, 1.9, 6)], PAL.col(steel, 3))
    return None


# ------------------------------------------------------------------ the figure, side on
def arm_pts(sh, up_ang, el_ang, L1, L2):
    el = (sh[0] + math.cos(up_ang) * L1, sh[1] + math.sin(up_ang) * L1)
    hd = (el[0] + math.cos(el_ang) * L2, el[1] + math.sin(el_ang) * L2)
    return el, hd


POSES = {   # body dx, dy, lean (rad, forward +), step phase (-1..1), near arm (upper, fore) angles, far arm angles, weapon angle, head dy, flags
    'idle':   dict(),
    'idle2':  dict(dy=1, head=1),
    'run0':   dict(step=1.0, lean=0.12), 'run1': dict(dy=-1, step=0.0, lean=0.12, pass_=1), 'run2': dict(step=-1.0, lean=0.12), 'run3': dict(dy=-1, step=0.0, lean=0.12, pass_=-1),
    'wind':   dict(dx=-1, dy=1, lean=-0.15, act='wind'),
    'strike': dict(dx=0.5, lean=0.3, act='strike', step=0.6),                 # 0.92.0 (cr2): a half step less, so the weapon stays inside the frame
    'hurt':   dict(dx=-2, lean=-0.3, act='hurt', squint=True),
    'guard':  dict(dx=-1, dy=1, lean=-0.2, act='wind2'),
    'follow': dict(dx=1, lean=0.15, act='follow', step=0.4),
}


def arms_for(kind, act, P):
    """(near arm upper/fore angles, far arm, weapon angle) for a weapon kind and a moment of the attack."""
    kind = {'cutlass': 'blade', 'harpoon': 'spear', 'club': 'cudgel'}.get(kind, kind)          # 0.92.0 (cr2): region 2's weapons swing as their kin do
    d = math.radians
    rest = {'cudgel': ((d(80), d(30)), d(-20)), 'blade': ((d(85), d(20)), d(-30)), 'dagger': ((d(85), d(10)), d(-10)), 'spear': ((d(70), d(0)), d(-8)),
            'staff': ((d(80), d(-60)), d(-80)), 'bow': ((d(60), d(0)), 0.0), 'sickle': ((d(80), d(30)), d(-30)), 'scythe': ((d(80), d(-40)), d(-70)), 'none': ((d(85), d(70)), 0)}
    (u, f_), w = rest.get(kind, rest['none'])
    far = (d(100), d(110))
    if act == 'wind':
        if kind in ('cudgel', 'sickle', 'scythe'): u, f_, w = d(-150), d(-110), d(-130)
        elif kind in ('blade', 'dagger'): u, f_, w = d(150), d(170), d(175)
        elif kind == 'spear': u, f_, w = d(150), d(-10), d(-12)
        elif kind == 'staff': u, f_, w = d(-100), d(-80), d(-95)
        elif kind == 'bow': u, f_, w = d(10), d(0), 1.0
        far = (d(-30), d(-80))
    elif act == 'wind2':
        if kind in ('cudgel', 'sickle', 'scythe'): u, f_, w = d(-160), d(-130), d(-150)
        elif kind in ('blade', 'dagger'): u, f_, w = d(170), d(-170), d(-175)
        elif kind == 'spear': u, f_, w = d(160), d(0), d(-4)
        elif kind == 'staff': u, f_, w = d(-110), d(-90), d(-100)
        elif kind == 'bow': u, f_, w = d(0), d(-4), 1.0
        far = (d(-20), d(-60))
    elif act == 'strike':
        if kind in ('cudgel', 'sickle', 'scythe'): u, f_, w = d(10), d(40), d(50)
        elif kind in ('blade', 'dagger'): u, f_, w = d(10), d(0), d(0)
        elif kind == 'spear': u, f_, w = d(20), d(0), d(0)
        elif kind == 'staff': u, f_, w = d(-20), d(-10), d(-15)
        elif kind == 'bow': u, f_, w = d(0), d(0), 0.0
        far = (d(140), d(170))
    elif act == 'follow':
        if kind in ('cudgel', 'sickle', 'scythe'): u, f_, w = d(40), d(70), d(80)
        elif kind in ('blade', 'dagger'): u, f_, w = d(40), d(30), d(30)
        elif kind == 'spear': u, f_, w = d(40), d(10), d(4)
        elif kind == 'staff': u, f_, w = d(30), d(-30), d(-50)
        elif kind == 'bow': u, f_, w = d(30), d(10), 0.0
        far = (d(120), d(140))
    elif act == 'hurt':
        u, f_ = d(130), d(160); far = (d(60), d(120))
        w = {'cudgel': d(-60), 'blade': d(-70), 'dagger': d(-40), 'spear': d(-50), 'staff': d(-100), 'bow': 0.0, 'sickle': d(-60), 'scythe': d(-100)}.get(kind, 0)
    return (u, f_), far, w


def side(f, P, k=1.0, pose='idle'):
    ps = POSES[pose]; S = P.get('S', 48); U = dict(D=48, u=P.get('u', 1.0))
    dx, dy, lean = ps.get('dx', 0), ps.get('dy', 0), ps.get('lean', 0.0); step = ps.get('step', 0.0); pass_ = ps.get('pass_', 0)
    act = ps.get('act'); squint = ps.get('squint', False)
    hip = (P['hip'][0] + dx, P['hip'][1] + dy); legL = P['leg']; tw = P['torso_w']; th = P['torso_h']
    sh = (hip[0] + math.sin(lean) * th, hip[1] - math.cos(lean) * th)           # shoulders
    layers = []
    (nu, nf), (fu, ff), wang = arms_for(P['weapon'], act, P)
    # 1. the far arm and far leg, a step darker
    c0 = SC(S, k, 2, **U); sk0 = c0.mat(f['skin'], 2, f.get('skin_first')); tr0 = c0.mat(f['legs'], 2, f.get('legs_first')); bt0 = c0.mat(f['boot'], 2, f.get('boot_first'))
    cl0 = c0.mat(f['cloth'], 2, f.get('cloth_first'))
    def leg(c, tr, bt, s_, far):
        lift_ = (1.6 if pass_ * (1 if far else -1) > 0 else 0)
        foot = (hip[0] + s_ * P['stride'] + (0.6 if not far else -0.6), G - lift_)
        knee = ((hip[0] + foot[0]) / 2.0 + 1.0 + (1.0 if lift_ else 0), (hip[1] + foot[1]) / 2.0 - (0.8 if lift_ else 0))
        limb(c, [(hip[0] + (-0.8 if far else 0.8), hip[1]), knee, foot], [P['leg_w'] + 0.4, P['leg_w'], P['leg_w']], tr, far=far, shade='flat', lit=0.48)
        bm = c.ellipse(foot[0] + 1.0, foot[1] - 0.6, P['foot'] / 2.0 + 0.4, 1.3); c.fill(bm, bt, 0.42 - (0.2 if far else 0))
        if P.get('straw_feet'):
            for d_ in (-1.4, 0.0, 1.4): c.thin_line([(foot[0] + 0.6, foot[1] - 1.6), (foot[0] + 0.6 + d_, G)], PAL.col(f['straw'], 2 if not far else 1))
    leg(c0, tr0, bt0, -step, True)
    if P.get('tail'):                                                           # 0.92.0 (cr2): a lizard's long tail, from the hips back to the ground
        tl = c0.mat(f['skin'], 3, f.get('skin_first')); sw_ = {'strike': -1.2, 'hurt': 1.4, 'wind': 0.8, 'guard': 1.0}.get(pose, 0.0) + pass_ * 0.6
        tpts = bez((hip[0] - 1.2, hip[1] + 0.4), (hip[0] - 5.0, hip[1] + 3.0 - sw_), (hip[0] - P['tail'], G - 1.2 - sw_ * 0.6), 10)
        body_tube(c0, tpts, [2.4 - 1.5 * t for t in np.linspace(0, 1, 10)], tl, belly=c0.mat(f.get('belly', f['skin']), 2, f.get('belly_first', 3)) if f.get('belly') else None)
    if P.get('crossbar'):
        tilt = {'wind': -0.35, 'guard': -0.45, 'strike': 0.3, 'follow': 0.15, 'hurt': -0.2}.get(pose, 0.0)
        fhd = rot((sh[0] - 4.6, sh[1] - 0.6), tilt, (sh[0], sh[1] + 1.0))
        limb(c0, [(sh[0] - 0.6, sh[1] + 1.0), fhd], [P['arm_w'] + 0.4, P['arm_w']], cl0, far=True, shade='flat', lit=0.48)
        for d_ in (-1.0, 0.0, 1.0): c0.thin_line([fhd, (fhd[0] - 1.6, fhd[1] + d_)], PAL.col(f['straw'], 1))
    else:
        fel, fhd = arm_pts((sh[0] - 1.2, sh[1] + 1.0), fu, ff, P['arm1'], P['arm2'])
        limb(c0, [(sh[0] - 1.2, sh[1] + 1.0), fel, fhd], [P['arm_w'] + 0.4, P['arm_w'], P['arm_w']], cl0 if P.get('sleeves') else sk0, far=True, shade='flat', lit=0.48)
        c0.fill(c0.ellipse(fhd[0], fhd[1], 1.2, 1.2), sk0, 0.28)
    if P.get('cape'):                                                           # the cape hangs behind
        cp = c0.mat(f['cape'], 2, f.get('cape_first'))
        c0.sphere(c0.poly([(sh[0] - 1.6, sh[1] - 0.4), (sh[0] + 1.6, sh[1] - 0.4), (hip[0] - 1.0 - lean * 6, G - 3.0), (hip[0] - 6.0 - lean * 8 - (2 if act == 'hurt' else 0), G - 4.0)]), cp, sh[0] - 3, sh[1] + 4, 5, 9, amb=0.3)
    layers.append(flat(c0))
    # 2. the body: near leg, torso, head, near arm and weapon
    c = SC(S, k, 3, **U); sk = c.mat(f['skin'], 3, f.get('skin_first')); tr = c.mat(f['legs'], 2, f.get('legs_first')); bt = c.mat(f['boot'], 2, f.get('boot_first'))
    cl = c.mat(f['cloth'], 3, f.get('cloth_first'))
    leg(c, tr, bt, step, False)
    torso = c.poly([(hip[0] - tw / 2.0, hip[1] + 0.6), (sh[0] - tw / 2.0 + 0.4, sh[1]), (sh[0] + tw / 2.0 - 0.2, sh[1]), (hip[0] + tw / 2.0, hip[1] + 0.6)]) | c.ellipse(sh[0], sh[1] + 1.0, tw / 2.0, 1.8)
    if P.get('belly'): torso |= c.ellipse(hip[0] + 1.0, hip[1] - th * 0.35, tw / 2.0 + 0.6, th * 0.4)
    c.sphere(torso, cl if not P.get('bare') else sk, sh[0] - 1.2, sh[1] + 1, tw * 0.75, th * 0.8)
    if P.get('bare') and f.get('loin'):
        lo = c.mat(f['loin'], 2); c.sphere(c.poly([(hip[0] - tw / 2.0, hip[1] - 1.0), (hip[0] + tw / 2.0, hip[1] - 1.0), (hip[0] + tw / 2.0 - 0.6, hip[1] + 2.6), (hip[0] - tw / 2.0 + 0.6, hip[1] + 2.6)]), lo, hip[0], hip[1], 4, 3, amb=0.35)
    if P.get('belt'):
        bm_ = c.mat(f['belt'], 2); c.fill(torso & c.rect(-10, hip[1] - 1.6, 80, hip[1] - 0.4), bm_, 0.4)
    if P.get('vest'):
        vm = c.mat(f['vest'], 2); c.sphere(torso & c.poly([(sh[0] - tw / 2.0 - 1, sh[1] - 1), (sh[0] + 0.4, sh[1] - 1), (hip[0] - 0.4, hip[1] - 1.4), (hip[0] - tw / 2.0 - 1, hip[1] + 1)]), vm, sh[0] - 2, sh[1] + 2, 4, 6, amb=0.3)
    if P.get('robe'):                                                           # a robe to the shins
        rm = c.mat(f['cloth'], 3, f.get('cloth_first'))
        c.sphere(c.poly([(hip[0] - tw / 2.0 - 0.4, hip[1] - 1.0), (hip[0] + tw / 2.0 + 0.6, hip[1] - 1.0), (hip[0] + tw / 2.0 + 1.6 + step * 0.6, G - 2.6), (hip[0] - tw / 2.0 - 1.4 + step * 0.6, G - 2.6)]), rm, hip[0] - 1, hip[1] + 2, tw, 6, amb=0.3)
        if f.get('trim'): c.fill(c.rect(hip[0] - tw / 2.0 - 2, G - 3.6, hip[0] + tw / 2.0 + 3, G - 2.4) & (c.m == rm), c.mat(f['trim'], 1, 2), 0.6)
    if P.get('patch'):
        pt = c.mat(f['patch'], 2); c.fill(c.rect(sh[0] - 1.6, sh[1] + 3.0, sh[0] + 0.8, sh[1] + 5.2) & torso, pt, 0.5)
    if P.get('plate'):                                                          # steel pauldrons over the shoulders
        pl = c.mat(f['plate'], 3, f.get('plate_first'))
        c.sphere(c.ellipse(sh[0] - 0.4, sh[1] + 0.8, 2.6, 2.0), pl, sh[0] - 1.2, sh[1], 2.8, 2.2, amb=0.35)
    if P.get('straw_cuffs'):
        for (x_, y_) in ((sh[0] - tw / 2.0, sh[1] + 0.6),): pass
    # the head
    hx, hy = sh[0] + P['head'][0] + math.sin(lean) * 1.5, sh[1] + P['head'][1] + ps.get('head', 0)
    hr = P['head_r']
    kind = P.get('headkind', 'goblin')
    if kind == 'goblin':
        hm = c.ellipse(hx, hy, hr[0], hr[1]); c.sphere(hm, sk, hx - 1.0, hy - 1.4, hr[0] + 1, hr[1] + 1)
        # the ear: long and pointed, swept back
        ea = c.poly([(hx - 1.6, hy - 1.6), (hx - 1.6 - P['ear'], hy - 3.6 - P['ear'] * 0.25), (hx - 2.4, hy + 0.6)]); c.face(ea, sk, (-0.3, -0.6, 0.7), amb=0.32)
        c.fill(ea & c.poly([(hx - 2.0, hy - 1.0), (hx - 1.0 - P['ear'] * 0.8, hy - 3.0 - P['ear'] * 0.2), (hx - 2.4, hy - 0.2)]), sk, 0.22)
        # a long hooked nose and a wide mouth
        nose = c.poly([(hx + hr[0] - 1.2, hy - 0.8), (hx + hr[0] + 2.6, hy + 0.8), (hx + hr[0] + 1.6, hy + 1.6), (hx + hr[0] - 0.6, hy + 1.4)]); c.face(nose, sk, (0.1, -0.5, 0.8), amb=0.4)
        c.thin_line([(hx + 0.6, hy + 2.2), (hx + hr[0] - 0.2, hy + 2.0 + (0.6 if act == 'strike' else 0))], PAL.col(f['skin'], 0))
        if P.get('tusks'): c.put(hx + hr[0] - 0.6, hy + 1.6, PAL.col('salt', 3)); c.put(hx + hr[0] - 0.6, hy + 0.8, PAL.col('salt', 3))
        ex, ey = hx + hr[0] - 1.6, hy - 0.8
        if squint: c.put(ex - 0.6, ey + 0.4, PAL.col('ink', 1)); c.put(ex + 0.4, ey + 0.4, PAL.col('ink', 1))
        else: c.put(ex, ey, PAL.col(*f['eye'])); c.put(ex - 1, ey - 1, PAL.col(f['skin'], 0)); c.put(ex, ey - 1, PAL.col(f['skin'], 0))      # a heavy brow
        if f.get('paint'):
            c.thin_line([(ex - 1.6, ey + 1.6), (ex + 0.4, ey + 1.6)], PAL.col(f['paint'], -2))
    elif kind == 'lizard':                                                      # 0.92.0 (cr2): a lizard's head: a long snout, an eye at the side, no ears, a crest of spines
        hm = c.ellipse(hx, hy, hr[0], hr[1]); c.sphere(hm, sk, hx - 1.0, hy - 1.4, hr[0] + 1, hr[1] + 1)
        sn = P.get('snout', 4.0); gape = 1.4 if act == 'strike' else 0.0
        snout = c.poly([(hx + hr[0] - 1.6, hy - hr[1] + 0.6), (hx + hr[0] + sn, hy - 0.2), (hx + hr[0] + sn - 0.2, hy + 1.0), (hx + hr[0] - 1.4, hy + 1.2)])
        c.face(snout, sk, (0.1, -0.6, 0.8), amb=0.4)
        jaw = c.poly([(hx - 0.6, hy + 1.0), (hx + hr[0] + sn - 1.0, hy + 1.2 + gape), (hx + hr[0] + sn - 2.0, hy + 2.4 + gape), (hx - 0.4, hy + hr[1])])
        bl_ = c.mat(f.get('belly', f['skin']), 2, f.get('belly_first', 3)); c.face(jaw, bl_, (0, 0.4, 1.0), amb=0.45)
        if gape: c.fill(c.poly([(hx + 0.6, hy + 1.2), (hx + hr[0] + sn - 1.0, hy + 0.9), (hx + hr[0] + sn - 1.6, hy + 1.6 + gape)]), c.mat('cloth_red', 2, 0), 0.3)
        else: c.thin_line([(hx + 0.4, hy + 1.2), (hx + hr[0] + sn - 0.8, hy + 1.0)], PAL.col(f['skin'], 0))
        c.put(hx + hr[0] + sn - 0.8, hy - 0.4, PAL.col(f['skin'], 0))                                       # the nostril
        ex, ey = hx + hr[0] - 1.4, hy - 1.2
        if squint: c.put(ex - 0.6, ey + 0.4, PAL.col('ink', 1)); c.put(ex + 0.4, ey + 0.4, PAL.col('ink', 1))
        else: c.put(ex, ey, PAL.col(*f['eye'])); c.put(ex + 1, ey, PAL.col(*f['eye'])); c.put(ex, ey + 1, PAL.col('ink', 0))
        cr = c.mat(f['crest'], 2, f.get('crest_first', 1))                                                    # spines from the brow down the nape
        for i, (dx_, h_) in enumerate(P.get('spines', ((1.0, 2.6), (-0.8, 3.4), (-2.6, 3.0), (-4.0, 2.2)))):
            bx_ = hx + dx_; by_ = hy - hr[1] + 0.6 + max(0.0, -dx_ - 1.0) * 0.7
            c.face(c.poly([(bx_ - 0.9, by_ + 0.8), (bx_ - 1.0, by_ - h_), (bx_ + 0.9, by_ + 0.6)]), cr, (-0.3, -0.6, 0.7), amb=0.35 + 0.08 * i)
    else:   # a sack for a head, tied at the neck, straw poking out; a stitched mouth and two round glowing eyes
        hm = c.ellipse(hx, hy, hr[0], hr[1]); sa = c.mat(f['sack'], 3, f.get('sack_first')); c.sphere(hm, sa, hx - 1.0, hy - 1.4, hr[0] + 1, hr[1] + 1)
        for d_ in (-2.0, -0.6, 0.8, 2.2): c.thin_line([(hx + d_ * 0.8, hy + hr[1] - 0.4), (hx + d_ * 1.4, hy + hr[1] + 1.8)], PAL.col(f['straw'], 2))
        gl = PAL.col(f['eye'][0], f['eye'][1])
        for ex_ in (hx + 0.6, hx + hr[0] - 0.6):
            if squint: c.put(ex_ - 0.6, hy - 0.4, PAL.col('ink', 1)); c.put(ex_ + 0.4, hy - 0.4, PAL.col('ink', 1))
            else: c.fill(c.ellipse(ex_, hy - 0.6, 0.9, 0.9), c.mat('ink', 1, 1), 0.5); c.put(ex_ - 0.4, hy - 0.8, gl)
        for i in range(4): c.put(hx - 0.2 + i * 1.0, hy + 2.0 + (i % 2) * 0.0, PAL.col(f['sack'], 0))           # the stitched mouth
    # what is worn on the head
    hat = P.get('hat')
    if hat == 'hood':
        hd_ = c.mat(f['hat'], 3, f.get('hat_first'))
        c.sphere(c.poly([(hx - hr[0] - 0.8, hy + 2.6), (hx - hr[0] - 0.6, hy - 1.6), (hx - 1.0, hy - hr[1] - 1.4), (hx + hr[0] - 0.6, hy - hr[1] + 0.4), (hx + hr[0] - 0.4, hy - 1.4), (hx + 0.2, hy - 2.2), (hx - 1.2, hy + 2.8)]), hd_, hx - 1.6, hy - 2.6, 5, 5, amb=0.3)
    elif hat == 'bandana':
        bd_ = c.mat(f['hat'], 2, f.get('hat_first'))
        c.sphere(c.ellipse(hx, hy - hr[1] + 1.4, hr[0] + 0.3, 1.6) & ~c.ellipse(hx, hy + 1.2, hr[0] + 1, hr[1] - 0.8), bd_, hx - 1, hy - hr[1], hr[0], 2, amb=0.35)
        c.face(c.poly([(hx - hr[0] + 0.4, hy - hr[1] + 1.6), (hx - hr[0] - 2.6, hy - hr[1] + 3.6), (hx - hr[0] - 1.8, hy - hr[1] + 4.4), (hx - hr[0] + 0.6, hy - hr[1] + 3.0)]), bd_, (-0.3, -0.4, 0.8), amb=0.3)    # its knot's tails
    elif hat == 'straw':
        hs = c.mat(f['hat'], 3, f.get('hat_first'))
        c.sphere(c.ellipse(hx, hy - hr[1] + 0.6, hr[0] + 3.4, 1.4), hs, hx - 1, hy - hr[1], hr[0] + 3, 1.6, amb=0.35)
        c.sphere(c.ellipse(hx - 0.2, hy - hr[1] - 1.0, hr[0] - 0.8, 2.2), hs, hx - 1, hy - hr[1] - 2, hr[0], 2.4, amb=0.35)
    elif hat == 'wizard':                                                       # the Field Warden's red pointed hat, bent at the tip
        hs = c.mat(f['hat'], 3, f.get('hat_first'))
        c.sphere(c.ellipse(hx, hy - hr[1] + 0.8, hr[0] + 3.0, 1.4), hs, hx - 1, hy - hr[1], hr[0] + 3, 1.6, amb=0.3)
        c.sphere(c.poly([(hx - hr[0] + 0.4, hy - hr[1] + 0.6), (hx - 0.6, hy - hr[1] - 5.6), (hx - 2.6, hy - hr[1] - 7.6), (hx - 1.2, hy - hr[1] - 5.0), (hx + hr[0] - 0.4, hy - hr[1] + 0.6)]), hs, hx - 1, hy - hr[1] - 3, 4, 5, amb=0.3)
    elif hat == 'tricorn':                                                      # 0.92.0 (cr2): a captain's three-cornered hat, its brim turned up, gold-edged
        hs = c.mat(f['hat'], 3, f.get('hat_first')); tm_ = c.mat(f.get('hatband', 'gold'), 2, 2)
        brim = c.poly([(hx - hr[0] - 2.6, hy - hr[1] - 1.6), (hx - 1.0, hy - hr[1] + 0.8), (hx + hr[0] + 2.4, hy - hr[1] - 1.2), (hx + hr[0] + 1.2, hy - hr[1] - 2.6), (hx - 0.8, hy - hr[1] - 1.0), (hx - hr[0] - 1.6, hy - hr[1] - 3.0)])
        crown_ = c.ellipse(hx - 0.4, hy - hr[1] - 1.6, hr[0] - 0.6, 2.4) & c.rect(0, 0, c.D, hy - hr[1] - 0.4)
        c.sphere(brim | crown_, hs, hx - 1.6, hy - hr[1] - 4, hr[0] + 2, 4, amb=0.3)
        c.fill(brim & ~c.ellipse(hx - 0.6, hy - hr[1] - 1.0, hr[0] + 1.8, 1.4), tm_, 0.7)
    elif hat == 'cap':                                                          # 0.92.0 (cr2): a mushroom cap grown over the head, spotted, pale gills under its rim
        hs = c.mat(f['hat'], 3, f.get('hat_first')); gl_ = c.mat(f.get('gill', 'fur_cream'), 2, 2); W_ = P.get('cap_w', 2.4)
        cm = c.ellipse(hx - 0.4, hy - hr[1] + 1.4, hr[0] + W_, hr[1] * P.get('cap_h', 0.95)) & c.rect(0, 0, c.D, hy - hr[1] + 1.8)
        cm |= c.ellipse(hx - 0.4, hy - hr[1] + 1.4, hr[0] + W_, 1.0)
        c.sphere(cm, hs, hx - 2.0, hy - hr[1] - 2.6, hr[0] + W_ + 1, hr[1] + 1, amb=0.3)
        c.fill(c.ellipse(hx - 0.4, hy - hr[1] + 2.0, hr[0] + W_ - 0.8, 0.9) & c.rect(0, hy - hr[1] + 1.6, c.D, c.D), gl_, 0.55)
        for (dx_, dy_) in ((-2.4, -1.6), (0.6, -2.8), (2.8, -1.0)): c.put(hx + dx_, hy - hr[1] + dy_, PAL.col(f.get('capspot', 'fur_cream'), -1))
    elif hat == 'crown':                                                        # a crown of plaited straw
        hs = c.mat(f['hat'], 3, f.get('hat_first'))
        c.face(c.rect(hx - hr[0] + 0.4, hy - hr[1] - 0.6, hx + hr[0] - 0.2, hy - hr[1] + 1.2), hs, (-0.3, -0.5, 0.8), amb=0.4)
        for i in range(4):
            px_ = hx - hr[0] + 1.2 + i * (hr[0] * 2 - 2.0) / 3.0; c.face(c.poly([(px_ - 0.9, hy - hr[1] - 0.4), (px_, hy - hr[1] - 3.2), (px_ + 0.9, hy - hr[1] - 0.4)]), hs, (-0.4, -0.6, 0.6), amb=0.4)
    if P.get('neck'):                                                           # 0.92.0 (cr2): a knotted neckerchief, its tails hanging at the back
        nk = c.mat(f['neck'], 2, f.get('neck_first', 1))
        c.sphere(c.ellipse(sh[0] + 0.4, sh[1] + 0.2, tw / 2.0 + 0.2, 1.4), nk, sh[0] - 1, sh[1] - 1, tw / 2.0, 2, amb=0.35)
        c.face(c.poly([(sh[0] - tw / 2.0 + 0.4, sh[1] + 0.2), (sh[0] - tw / 2.0 - 1.8, sh[1] + 2.6), (sh[0] - tw / 2.0 - 0.6, sh[1] + 3.0)]), nk, (-0.3, -0.4, 0.8), amb=0.3)
    if P.get('coat'):                                                           # 0.92.0 (cr2): a long coat, open at the front, its skirts to the knee, gold-edged
        ct = c.mat(f['coat'], 3, f.get('coat_first', 1)); tm_ = c.mat(f.get('trim', 'gold'), 2, 2)
        cm_ = c.poly([(sh[0] - tw / 2.0 - 0.4, sh[1] + 0.2), (sh[0] + 0.2, sh[1] + 0.2), (hip[0] - 0.6, hip[1] - 1.0), (hip[0] + 0.4 + step * 0.4, G - 5.6), (hip[0] - tw / 2.0 - 2.4 + step * 0.4, G - 5.0), (hip[0] - tw / 2.0 - 0.6, hip[1])])
        c.sphere(cm_, ct, sh[0] - 3, sh[1] + 2, 5, 9, amb=0.3)
        c.fill(cm_ & ~c.poly([(sh[0] - tw / 2.0 - 2.0, sh[1] - 1.0), (sh[0] - 0.8, sh[1] - 1.0), (hip[0] - 1.6, hip[1] - 1.0), (hip[0] - 0.6 + step * 0.4, G - 6.6), (hip[0] - tw / 2.0 - 4.0 + step * 0.4, G - 4.0), (hip[0] - tw / 2.0 - 3.0, hip[1])]), tm_, 0.65)   # gold down its front edge and round its hem
    if P.get('hair') == 'topknot':
        hr_ = c.mat(f['hair'], 2); c.sphere(c.ellipse(hx - 1.4, hy - hr[1] - 1.0, 1.4, 1.8), hr_, hx - 1.8, hy - hr[1] - 1.6, 1.8, 2, amb=0.35)
    elif P.get('hair') == 'tuft':
        hr_ = c.mat(f['hair'], 2); c.face(c.poly([(hx - 1.8, hy - hr[1] + 0.8), (hx - 1.0, hy - hr[1] - 2.0), (hx + 0.6, hy - hr[1] - 0.6), (hx + 1.0, hy - hr[1] + 0.8)]), hr_, (-0.3, -0.6, 0.7), amb=0.4)
    if P.get('crest'):                                                          # a crest of red feathers
        cr = c.mat(f['crest'], 2)
        for i, (dx_, h_) in enumerate(((-1.6, 3.6), (-0.4, 4.6), (0.8, 3.8))):
            c.face(c.poly([(hx + dx_ - 0.8, hy - hr[1] + 0.8), (hx + dx_ - 1.6, hy - hr[1] - h_), (hx + dx_ + 0.8, hy - hr[1] + 0.6)]), cr, (-0.3, -0.6, 0.7), amb=0.35 + 0.1 * i)
    # the near arm and the weapon in its hand
    nel, nhd = arm_pts((sh[0] + 0.6, sh[1] + 1.0), nu, nf, P['arm1'], P['arm2'])
    if P.get('crossbar'):                                                      # the near end of the crossbar, toward us and down a little
        tilt = {'wind': -0.35, 'guard': -0.45, 'strike': 0.3, 'follow': 0.15, 'hurt': -0.2}.get(pose, 0.0)
        nhd = rot((sh[0] + 5.6, sh[1] + 2.6), tilt, (sh[0], sh[1] + 1.0)); nel = ((sh[0] + nhd[0]) / 2.0, (sh[1] + 1.0 + nhd[1]) / 2.0); nf = math.atan2(nhd[1] - sh[1] - 1.0, nhd[0] - sh[0])
    if P['weapon'] == 'bow':
        nel, nhd = arm_pts((sh[0] + 0.6, sh[1] + 1.0), math.radians(10 if act in ('wind', 'wind2', 'strike') else 40), math.radians(0 if act in ('wind', 'wind2', 'strike') else 20), P['arm1'], P['arm2'])
    c.thin_line([], 0) if False else None
    arm_m = limb(c, [(sh[0] + 0.6, sh[1] + 1.0), nel, nhd], [P['arm_w'] + 0.4, P['arm_w'], P['arm_w']], cl if P.get('sleeves') else sk, shade='flat', lit=0.52)
    if P.get('bracer'): c.fill(arm_m & c.ellipse(nhd[0], nhd[1], 1.8, 1.8) & ~c.ellipse(nhd[0], nhd[1], 0.9, 0.9), c.mat(f['bracer'], 2), 0.4)
    if P.get('straw_cuffs'):
        for d_ in (-1.2, 0.0, 1.2): c.thin_line([nhd, (nhd[0] + math.cos(nf) * 2.2 + d_ * 0.6, nhd[1] + math.sin(nf) * 2.2 + d_)], PAL.col(f['straw'], 2))
    else:
        c.sphere(c.ellipse(nhd[0], nhd[1], 1.3, 1.3), sk, nhd[0] - 0.4, nhd[1] - 0.4, 1.6, 1.6, amb=0.35)
    W = dict(f.get('weapon_cols', {}))
    if P['weapon'] == 'bow':
        weapon(c, 'bow', (nhd[0] + 0.6, nhd[1]), wang, W)
        if act in ('wind', 'wind2'):                                            # the far hand draws the string back to the cheek
            pass
    elif P['weapon'] != 'none':
        weapon(c, P['weapon'], nhd, wang, W)
    layers.append(flat(c))
    return compose(layers)


# ------------------------------------------------------------------ toward you and away
def front(f, P, k=1.0, step=0, back_view=False):
    S = P.get('S', 48); c = SC(S, k, 5 if back_view else 4, D=48, u=P.get('u', 1.0))
    sk = c.mat(f['skin'], 3, f.get('skin_first')); tr = c.mat(f['legs'], 2, f.get('legs_first')); bt = c.mat(f['boot'], 2, f.get('boot_first')); cl = c.mat(f['cloth'], 3, f.get('cloth_first'))
    mid = 24.0; hip_y = P['hip'][1]; tw = P['torso_w'] + 1.0; th = P['torso_h']; sh_y = hip_y - th
    if P.get('tail'):                                                           # 0.92.0 (cr2): the tail: behind and to one side seen from the front, toward us on the ground from behind
        tl = c.mat(f['skin'], 3, f.get('skin_first'))
        sg = 1 if step % 2 else -1
        if back_view: tpts = bez((mid, hip_y), (mid + sg * 1.0, G - 3.0), (mid + sg * 3.6, G - 0.8), 8)
        else: tpts = bez((mid + 2.0, hip_y + 1.0), (mid + 6.0, G - 2.0), (mid + 8.0 + sg * 0.6, G - 1.2), 8)
        body_tube(c, tpts, [2.3 - 1.2 * t for t in np.linspace(0, 1, 8)], tl)
    if P.get('cape') and not back_view:
        cp = c.mat(f['cape'], 2, f.get('cape_first')); c.sphere(c.poly([(mid - tw / 2.0 - 0.6, sh_y + 0.4), (mid + tw / 2.0 + 0.6, sh_y + 0.4), (mid + tw / 2.0 + 2.0, G - 4), (mid - tw / 2.0 - 2.0, G - 4)]), cp, mid, sh_y + 4, 6, 8, amb=0.25, base=-0.1)
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == bool(step % 2) else 0
        lx = mid + sgn * 1.8
        limb(c, [(lx, hip_y), (lx, G - up)], [P['leg_w'] + 0.4, P['leg_w']], tr, shade='flat', lit=0.48)
        c.fill(c.ellipse(lx + sgn * 0.3, G - 0.6 - up, P['foot'] / 2.0 - 0.2, 1.2), bt, 0.42)
        if P.get('straw_feet'):
            for d_ in (-1.0, 0.0, 1.0): c.thin_line([(lx, G - 1.6 - up), (lx + d_ * 1.2, G - up)], PAL.col(f['straw'], 2))
    torso = c.poly([(mid - tw / 2.0, hip_y + 0.6), (mid - tw / 2.0 + 0.4, sh_y), (mid + tw / 2.0 - 0.4, sh_y), (mid + tw / 2.0, hip_y + 0.6)]) | c.ellipse(mid, sh_y + 1.0, tw / 2.0, 1.8)
    if P.get('belly'): torso |= c.ellipse(mid, hip_y - th * 0.35, tw / 2.0 + 0.6, th * 0.4)
    c.sphere(torso, cl if not P.get('bare') else sk, mid - 1.6, sh_y + 1, tw * 0.75, th * 0.8)
    if P.get('robe'):
        c.sphere(c.poly([(mid - tw / 2.0 - 0.4, hip_y - 1.0), (mid + tw / 2.0 + 0.4, hip_y - 1.0), (mid + tw / 2.0 + 1.6, G - 2.6), (mid - tw / 2.0 - 1.6, G - 2.6)]), cl, mid - 1, hip_y + 2, tw, 6, amb=0.3)
        if f.get('trim'): c.fill(c.rect(mid - tw / 2.0 - 2, G - 3.6, mid + tw / 2.0 + 2, G - 2.4) & (c.m == cl), c.mat(f['trim'], 1, 2), 0.6)
    if P.get('bare') and f.get('loin'):
        lo = c.mat(f['loin'], 2); c.sphere(c.rect(mid - tw / 2.0 + 0.4, hip_y - 1.0, mid + tw / 2.0 - 0.4, hip_y + 2.4), lo, mid, hip_y, 4, 3, amb=0.35)
    if P.get('belt'): c.fill(torso & c.rect(-10, hip_y - 1.6, 80, hip_y - 0.4), c.mat(f['belt'], 2), 0.4)
    if P.get('vest') and not back_view:
        vm = c.mat(f['vest'], 2)
        for sgn in (-1, 1): c.sphere(torso & c.poly([(mid + sgn * 0.6, sh_y), (mid + sgn * (tw / 2.0 + 1), sh_y), (mid + sgn * (tw / 2.0 + 1), hip_y), (mid + sgn * 1.4, hip_y)]), vm, mid + sgn * 2, sh_y + 2, 3, 6, amb=0.3)
    if P.get('patch') and not back_view: c.fill(c.rect(mid + 0.6, sh_y + 3.0, mid + 2.8, sh_y + 5.2) & torso, c.mat(f['patch'], 2), 0.5)
    if P.get('coat'):                                                           # 0.92.0 (cr2): the long coat, open over the shirt from the front
        ct = c.mat(f['coat'], 3, f.get('coat_first', 1)); tm_ = c.mat(f.get('trim', 'gold'), 2, 2)
        for sgn in (-1, 1):
            cm_ = c.poly([(mid + sgn * 1.0, sh_y + 0.4), (mid + sgn * (tw / 2.0 + 0.6), sh_y + 0.4), (mid + sgn * (tw / 2.0 + 2.0), G - 5.0), (mid + sgn * 1.4, G - 5.6)])
            if back_view: cm_ = c.poly([(mid - sgn * 0.2, sh_y + 0.4), (mid + sgn * (tw / 2.0 + 0.6), sh_y + 0.4), (mid + sgn * (tw / 2.0 + 2.0), G - 5.0), (mid - sgn * 0.2, G - 5.4)])
            c.sphere(cm_, ct, mid - 2, sh_y + 2, tw, 9, amb=0.3 - (0.08 if sgn > 0 else 0))
            if not back_view: c.fill(c.rect(mid + sgn * 1.0 - 0.6, sh_y + 0.4, mid + sgn * 1.0 + 0.6, G - 5.6) & cm_, tm_, 0.65)
    if P.get('neck') and not back_view:
        nk = c.mat(f['neck'], 2, f.get('neck_first', 1))
        c.sphere(c.ellipse(mid, sh_y + 0.4, tw / 2.0 - 0.4, 1.4), nk, mid - 1, sh_y - 1, tw / 2.0, 2, amb=0.35)
        c.face(c.poly([(mid - 0.8, sh_y + 1.2), (mid + 0.8, sh_y + 1.2), (mid + 0.4, sh_y + 3.4), (mid - 0.6, sh_y + 3.2)]), nk, (0, -0.3, 1), amb=0.35)
    if P.get('plate'):
        pl = c.mat(f['plate'], 3, f.get('plate_first'))
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * (tw / 2.0), sh_y + 0.8, 2.4, 2.0), pl, mid + sgn * tw / 2.0 - 1, sh_y, 2.6, 2.2, amb=0.35)
    if P.get('cape') and back_view:
        cp = c.mat(f['cape'], 2, f.get('cape_first')); c.sphere(c.poly([(mid - tw / 2.0 - 0.4, sh_y + 0.4), (mid + tw / 2.0 + 0.4, sh_y + 0.4), (mid + tw / 2.0 + 1.6, G - 4), (mid - tw / 2.0 - 1.6, G - 4)]), cp, mid - 1, sh_y + 4, 6, 8, amb=0.3)
    # arms
    for sgn in (-1, 1):
        a0 = (mid + sgn * (tw / 2.0 + 0.4), sh_y + 1.2)
        if P.get('crossbar'):
            a1 = (mid + sgn * (tw / 2.0 + P['arm1'] + P['arm2'] - 0.6), sh_y + 1.6)
            limb(c, [a0, a1], [P['arm_w'] + 0.6, P['arm_w']], cl, shade='flat', lit=0.5)
            c.thin_line([(a1[0] + sgn * 0.6, a1[1] - 0.6), (a1[0] + sgn * 4.4, a1[1] - 0.6)], PAL.col(f.get('pole', 'wood'), 1))
            for d_ in (-1.0, 0.0, 1.0): c.thin_line([(a1[0], a1[1]), (a1[0] + sgn * 2.4, a1[1] + d_ * 1.2)], PAL.col(f['straw'], 2))
        else:
            a1 = (mid + sgn * (tw / 2.0 + 1.0), sh_y + 1.2 + P['arm1'] + P['arm2'] - 1.6)
            limb(c, [a0, a1], [P['arm_w'] + 0.4, P['arm_w']], cl if P.get('sleeves') else sk, shade='flat', lit=0.5 - (0.1 if sgn > 0 else 0))
            if P.get('straw_cuffs'):
                for d_ in (-1.0, 0.0, 1.0): c.thin_line([a1, (a1[0] + d_ * 1.0, a1[1] + 2.0)], PAL.col(f['straw'], 2))
            else: c.sphere(c.ellipse(a1[0], a1[1], 1.3, 1.3), sk, a1[0] - 0.4, a1[1] - 0.4, 1.6, 1.6, amb=0.35)
    # the weapon, held upright at the leading side
    W = dict(f.get('weapon_cols', {})); hand = (mid + tw / 2.0 + 1.0, sh_y + 1.2 + P['arm1'] + P['arm2'] - 1.6)
    if not P.get('crossbar') and P['weapon'] != 'none':
        if P['weapon'] == 'bow': weapon(c, 'bow', (hand[0] + 0.6, hand[1] - 1.0), 0.0, W)
        else: weapon(c, P['weapon'], hand, math.radians(-80), W)
    # the head
    hx, hy = mid, sh_y + P['head'][1] + 0.4; hr = (P['head_r'][0] + 0.4, P['head_r'][1])
    kind = P.get('headkind', 'goblin')
    if kind == 'goblin':
        hm = c.ellipse(hx, hy, hr[0], hr[1]); c.sphere(hm, sk, hx - 1.4, hy - 1.4, hr[0] + 1, hr[1] + 1)
        for sgn in (-1, 1):
            ea = c.poly([(hx + sgn * (hr[0] - 0.6), hy - 1.6), (hx + sgn * (hr[0] + P['ear']), hy - 3.2), (hx + sgn * (hr[0] - 0.4), hy + 0.8)]); c.face(ea, sk, (-0.3 * sgn, -0.6, 0.7), amb=0.32)
        if not back_view:
            c.face(c.poly([(hx - 0.8, hy - 0.8), (hx + 0.8, hy - 0.8), (hx + 1.2, hy + 1.8), (hx - 1.2, hy + 1.8)]), sk, (0, -0.2, 1), amb=0.45)
            c.thin_line([(hx - 2.0, hy + 2.8), (hx + 2.0, hy + 2.8)], PAL.col(f['skin'], 0))
            if P.get('tusks'): c.put(hx - 2.0, hy + 2.0, PAL.col('salt', 3)); c.put(hx + 1.0, hy + 2.0, PAL.col('salt', 3))
            for sgn in (-1, 1):
                ex = hx + sgn * 2.0 - (1 if sgn < 0 else 0); c.put(ex, hy - 0.6, PAL.col(*f['eye']))
                c.put(ex, hy - 1.6, PAL.col(f['skin'], 0)); c.put(ex - sgn, hy - 1.6, PAL.col(f['skin'], 0))
            if f.get('paint'):
                for sgn in (-1, 1): c.put(hx + sgn * 2.0 - (1 if sgn < 0 else 0), hy + 0.8, PAL.col(f['paint'], -2))
    elif kind == 'lizard':                                                      # 0.92.0 (cr2): the lizard's head seen from the front: the snout at us, an eye each side, the crest
        hm = c.ellipse(hx, hy, hr[0], hr[1]); c.sphere(hm, sk, hx - 1.4, hy - 1.4, hr[0] + 1, hr[1] + 1)
        cr = c.mat(f['crest'], 2, f.get('crest_first', 1))
        for i, dy_ in enumerate((0.0, 1.6, 3.2) if not back_view else (0.0, 2.0, 4.0, 6.0)):
            y_ = hy - hr[1] + 0.6 + dy_; c.face(c.poly([(hx - 1.0, y_ + 0.8), (hx, y_ - 2.6 + i * 0.4), (hx + 1.0, y_ + 0.8)]), cr, (-0.3, -0.6, 0.7), amb=0.4)
        if not back_view:
            bl_ = c.mat(f.get('belly', f['skin']), 2, f.get('belly_first', 3))
            c.sphere(c.ellipse(hx, hy + 1.4, hr[0] - 1.0, 2.2), sk, hx - 1, hy, hr[0], 3, amb=0.45)                  # the snout, foreshortened at us
            c.fill(c.ellipse(hx, hy + 2.6, hr[0] - 1.6, 1.0), bl_, 0.5)
            c.thin_line([(hx - hr[0] + 1.4, hy + 2.2), (hx + hr[0] - 1.4, hy + 2.2)], PAL.col(f['skin'], 0))
            for sgn in (-1, 1):
                ex = hx + sgn * (hr[0] - 0.8) - (1 if sgn < 0 else 0); c.put(ex, hy - 0.8, PAL.col(*f['eye'])); c.put(ex, hy - 0.2, PAL.col('ink', 0))
                c.put(hx + sgn * 0.8 - (1 if sgn < 0 else 0), hy + 1.0, PAL.col(f['skin'], 0))                       # the nostrils
    else:
        hm = c.ellipse(hx, hy, hr[0], hr[1]); sa = c.mat(f['sack'], 3, f.get('sack_first')); c.sphere(hm, sa, hx - 1.4, hy - 1.4, hr[0] + 1, hr[1] + 1)
        for d_ in (-2.0, -0.7, 0.7, 2.0): c.thin_line([(hx + d_, hy + hr[1] - 0.4), (hx + d_ * 1.5, hy + hr[1] + 1.8)], PAL.col(f['straw'], 2))
        if not back_view:
            gl = PAL.col(f['eye'][0], f['eye'][1])
            for sgn in (-1, 1):
                ex = hx + sgn * 1.8; c.fill(c.ellipse(ex, hy - 0.6, 1.0, 1.0), c.mat('ink', 1, 1), 0.5); c.put(ex - 0.4, hy - 0.8, gl)
            for i in range(5): c.put(hx - 2.0 + i * 1.0, hy + 2.2, PAL.col(f['sack'], 0))
    hat = P.get('hat')
    if hat == 'hood':
        hd_ = c.mat(f['hat'], 3, f.get('hat_first'))
        hood = c.ellipse(hx, hy - 0.6, hr[0] + 1.0, hr[1] + 1.2) & ~(c.ellipse(hx, hy + 0.8, hr[0] - 0.6, hr[1] - 0.6) if not back_view else c.blank())
        c.sphere(hood, hd_, hx - 1.6, hy - 2.6, hr[0] + 1, hr[1] + 1, amb=0.3)
    elif hat == 'bandana':
        bd_ = c.mat(f['hat'], 2, f.get('hat_first')); c.sphere(c.ellipse(hx, hy - hr[1] + 1.2, hr[0] + 0.3, 1.5) & ~c.ellipse(hx, hy + 1.6, hr[0] + 1, hr[1] - 0.6), bd_, hx - 1, hy - hr[1], hr[0], 2, amb=0.35)
    elif hat == 'straw':
        hs = c.mat(f['hat'], 3, f.get('hat_first'))
        c.sphere(c.ellipse(hx, hy - hr[1] + 0.6, hr[0] + 3.6, 1.4), hs, hx - 1, hy - hr[1], hr[0] + 3, 1.6, amb=0.35)
        c.sphere(c.ellipse(hx, hy - hr[1] - 1.0, hr[0] - 0.6, 2.2), hs, hx - 1, hy - hr[1] - 2, hr[0], 2.4, amb=0.35)
    elif hat == 'wizard':
        hs = c.mat(f['hat'], 3, f.get('hat_first'))
        c.sphere(c.ellipse(hx, hy - hr[1] + 0.8, hr[0] + 3.0, 1.4), hs, hx - 1, hy - hr[1], hr[0] + 3, 1.6, amb=0.3)
        c.sphere(c.poly([(hx - hr[0] + 0.6, hy - hr[1] + 0.6), (hx + 0.6, hy - hr[1] - 5.6), (hx + 2.8, hy - hr[1] - 7.0), (hx + 1.4, hy - hr[1] - 5.0), (hx + hr[0] - 0.6, hy - hr[1] + 0.6)]), hs, hx - 1, hy - hr[1] - 3, 4, 5, amb=0.3)
    elif hat == 'tricorn':
        hs = c.mat(f['hat'], 3, f.get('hat_first')); tm_ = c.mat(f.get('hatband', 'gold'), 2, 2)
        brim = c.poly([(hx - hr[0] - 2.8, hy - hr[1] - 2.0), (hx, hy - hr[1] + 0.8), (hx + hr[0] + 2.8, hy - hr[1] - 2.0), (hx + hr[0] + 1.0, hy - hr[1] - 3.6), (hx, hy - hr[1] - 1.2), (hx - hr[0] - 1.0, hy - hr[1] - 3.6)])
        crown_ = c.ellipse(hx, hy - hr[1] - 1.6, hr[0] - 0.4, 2.4) & c.rect(0, 0, c.D, hy - hr[1] - 0.4)
        c.sphere(brim | crown_, hs, hx - 1.6, hy - hr[1] - 4, hr[0] + 2, 4, amb=0.3)
        c.fill(brim & ~c.ellipse(hx, hy - hr[1] - 1.2, hr[0] + 2.0, 1.4), tm_, 0.7)
    elif hat == 'cap':
        hs = c.mat(f['hat'], 3, f.get('hat_first')); gl_ = c.mat(f.get('gill', 'fur_cream'), 2, 2); W_ = P.get('cap_w', 2.4)
        cm = c.ellipse(hx, hy - hr[1] + 1.4, hr[0] + W_, hr[1] * P.get('cap_h', 0.95)) & c.rect(0, 0, c.D, hy - hr[1] + 1.8)
        cm |= c.ellipse(hx, hy - hr[1] + 1.4, hr[0] + W_, 1.0)
        c.sphere(cm, hs, hx - 2.0, hy - hr[1] - 2.6, hr[0] + W_ + 1, hr[1] + 1, amb=0.3)
        if not back_view: c.fill(c.ellipse(hx, hy - hr[1] + 2.0, hr[0] + W_ - 0.8, 0.9) & c.rect(0, hy - hr[1] + 1.6, c.D, c.D), gl_, 0.55)
        for (dx_, dy_) in ((-2.6, -1.4), (0.4, -2.8), (2.8, -1.2)): c.put(hx + dx_, hy - hr[1] + dy_, PAL.col(f.get('capspot', 'fur_cream'), -1))
    elif hat == 'crown':
        hs = c.mat(f['hat'], 3, f.get('hat_first'))
        c.face(c.rect(hx - hr[0] + 0.4, hy - hr[1] - 0.6, hx + hr[0] - 0.2, hy - hr[1] + 1.2), hs, (-0.3, -0.5, 0.8), amb=0.4)
        for i in range(5):
            px_ = hx - hr[0] + 1.0 + i * (hr[0] * 2 - 1.8) / 4.0; c.face(c.poly([(px_ - 0.9, hy - hr[1] - 0.4), (px_, hy - hr[1] - 3.2), (px_ + 0.9, hy - hr[1] - 0.4)]), hs, (-0.4, -0.6, 0.6), amb=0.4)
    if P.get('hair') == 'topknot':
        hr_ = c.mat(f['hair'], 2); c.sphere(c.ellipse(hx, hy - hr[1] - 1.2, 1.5, 1.8), hr_, hx - 0.5, hy - hr[1] - 1.8, 1.8, 2, amb=0.35)
    elif P.get('hair') == 'tuft':
        hr_ = c.mat(f['hair'], 2); c.face(c.poly([(hx - 1.4, hy - hr[1] + 0.8), (hx - 0.4, hy - hr[1] - 2.0), (hx + 1.0, hy - hr[1] - 0.4), (hx + 1.4, hy - hr[1] + 0.8)]), hr_, (-0.3, -0.6, 0.7), amb=0.4)
    if P.get('crest'):
        cr = c.mat(f['crest'], 2)
        for i, (dx_, h_) in enumerate(((-1.6, 3.4), (0.0, 4.6), (1.6, 3.4))):
            c.face(c.poly([(hx + dx_ - 0.8, hy - hr[1] + 0.8), (hx + dx_ * 1.4, hy - hr[1] - h_), (hx + dx_ + 0.8, hy - hr[1] + 0.8)]), cr, (-0.3, -0.6, 0.7), amb=0.35 + 0.1 * i)
    return finish(c)


def frames(f, P, k=1.0):
    S_ = lambda p: side(f, P, k, p)
    return [S_('idle'), S_('idle2'), S_('run0'), S_('run1'), S_('run2'), S_('run3'), S_('wind'), S_('strike'), S_('hurt'), S_('guard'), S_('follow'),
            front(f, P, k, 0), front(f, P, k, 1), front(f, P, k, 0, True), front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the folk
GOB = dict(hip=(23.0, 38.4), leg=6.0, leg_w=2.2, foot=3.0, stride=2.4, torso_w=6.4, torso_h=7.0, arm1=3.4, arm2=3.2, arm_w=1.8,
           head=(1.6, -4.6), head_r=(4.0, 3.6), ear=4.4, weapon='cudgel')
HOB = dict(hip=(23.0, 35.6), leg=9.0, leg_w=2.6, foot=3.4, stride=3.0, torso_w=7.6, torso_h=9.6, arm1=4.6, arm2=4.2, arm_w=2.2,
           head=(1.6, -4.4), head_r=(3.8, 3.6), ear=3.4, tusks=True, weapon='blade')
LIZ = dict(hip=(20.0, 36.4), leg=8.0, leg_w=2.4, foot=3.4, stride=2.8, torso_w=6.6, torso_h=8.6, arm1=4.0, arm2=3.8, arm_w=2.0,
           head=(2.0, -3.8), head_r=(3.2, 2.8), headkind='lizard', snout=4.2, tail=11.0, weapon='spear')

def P_(base, **kw): d = dict(base); d.update(kw); return d

FOLK = {
    # ---- the Saltwind Coast: reef-teal goblins in sailors' rags, and their hobgoblin captain
    'foe_deckhand': (P_(GOB, hat='bandana', belt=True, sleeves=True, weapon='cutlass'),
                     {'skin': 'water_teal', 'skin_first': 3, 'cloth': 'cloth_white', 'cloth_first': 1, 'legs': 'cloth_blue', 'legs_first': 1, 'boot': 'bark_dark', 'hat': 'cloth_red', 'hat_first': 1,
                      'belt': 'cloth_black', 'eye': ('petal_yellow', 3), 'weapon_cols': {'steel': 'steel', 'trim': 'brass'}}),
    'foe_harpooner': (P_(GOB, bare=True, hat='straw', neck=True, weapon='harpoon'),
                      {'skin': 'water_teal', 'skin_first': 2, 'cloth': 'water_teal', 'cloth_first': 2, 'legs': 'cloth_navy', 'legs_first': 1, 'boot': 'bark_dark', 'loin': 'cloth_navy',
                       'hat': 'straw', 'hat_first': 2, 'neck': 'cloth_red', 'eye': ('petal_yellow', 3), 'weapon_cols': {'wood': 'wood', 'steel': 'iron', 'rope': 'straw'}}),
    'foe_reef_captain': (P_(HOB, hat='tricorn', coat=True, cape=True, belt=True, bracer=True, sleeves=True, weapon='cutlass'),
                         {'skin': 'water_teal', 'skin_first': 2, 'cloth': 'cloth_white', 'cloth_first': 1, 'legs': 'cloth_black', 'legs_first': 1, 'boot': 'coal', 'hat': 'cloth_black', 'hat_first': 1,
                          'hatband': 'gold', 'coat': 'cloth_red', 'coat_first': 1, 'trim': 'gold', 'cape': 'cloth_navy', 'cape_first': 1, 'belt': 'leather', 'bracer': 'leather',
                          'eye': ('petal_yellow', 3), 'weapon_cols': {'steel': 'steel', 'trim': 'gold'}}),
    # ---- Mirefen: the lizard folk, and the goblin bog witch who lives among them
    'foe_lizard': (P_(LIZ, belt=True, vest=True, bare=True, weapon='spear'),
                   {'skin': 'leaf_dark', 'skin_first': 2, 'belly': 'reed', 'belly_first': 3, 'cloth': 'leaf_dark', 'cloth_first': 2, 'legs': 'leaf_dark', 'legs_first': 2, 'boot': 'leaf_dark',
                    'boot_first': 1, 'loin': 'leather', 'vest': 'leather', 'belt': 'leather', 'crest': 'petal_yellow', 'eye': ('petal_yellow', 3), 'weapon_cols': {'wood': 'reed', 'steel': 'stone', 'wrap': 'leather'}}),
    'foe_bogwitch': (P_(GOB, robe=True, sleeves=True, hat='wizard', weapon='staff', torso_w=7.0),
                     {'skin': 'skin_goblin', 'skin_first': 2, 'cloth': 'grass_forest', 'cloth_first': 1, 'legs': 'grass_forest', 'legs_first': 0, 'boot': 'bark_dark', 'trim': 'leaf',
                      'hat': 'cloth_black', 'hat_first': 1, 'eye': ('magic_green', 3), 'weapon_cols': {'wood': 'wood_dark', 'orb': 'magic_green', 'feathers': 'reed'}}),
    'foe_mire_seer': (P_(LIZ, robe=True, sleeves=True, weapon='staff', torso_w=7.4, torso_h=9.4, hip=(21.0, 35.0), tail=12.0,
                         spines=((1.0, 3.2), (-0.8, 4.4), (-2.6, 4.0), (-4.2, 3.0))),
                      {'skin': 'water_teal', 'skin_first': 1, 'belly': 'snow', 'belly_first': 3, 'cloth': 'cloth_purple', 'cloth_first': 1, 'legs': 'cloth_purple', 'legs_first': 0,
                       'boot': 'water_teal', 'boot_first': 1, 'trim': 'gold', 'crest': 'petal_yellow', 'eye': ('petal_yellow', 3), 'weapon_cols': {'wood': 'bark_pale', 'orb': 'magic_teal', 'feathers': 'reed'}}),
    # ---- Sporehollow: the pale goblins the mushrooms have taken
    'foe_rotter': (P_(GOB, hat='cap', belt=True, sleeves=True, weapon='club', cap_w=2.8),
                   {'skin': 'stone_warm', 'skin_first': 3, 'cloth': 'cloth_purple', 'cloth_first': 1, 'legs': 'cloth_black', 'legs_first': 1, 'boot': 'bark_dark', 'hat': 'cloth_red', 'hat_first': 1,
                    'gill': 'fur_cream', 'capspot': 'fur_cream', 'belt': 'leather', 'eye': ('magic_teal', 3), 'weapon_cols': {'wood': 'bark'}}),
    'foe_sporepriest': (P_(GOB, robe=True, sleeves=True, hat='cap', weapon='staff', torso_w=7.0, cap_w=3.6, cap_h=1.05),
                        {'skin': 'petal_violet', 'skin_first': 2, 'cloth': 'cloth_purple', 'cloth_first': 0, 'legs': 'cloth_purple', 'legs_first': 0, 'boot': 'obsidian', 'trim': 'magic_teal',
                         'hat': 'petal_violet', 'hat_first': 1, 'gill': 'petal_white', 'capspot': 'petal_white', 'eye': ('petal_yellow', 3), 'weapon_cols': {'wood': 'bark_pale', 'orb': 'magic_teal', 'feathers': 'cloth_purple'}}),
    'foe_mold_mother': (P_(GOB, robe=True, sleeves=True, hat='cap', cape=True, weapon='staff', torso_w=7.2, cap_w=3.8, hip=(22.0, 38.8)),
                        {'skin': 'petal_white', 'skin_first': 1, 'cloth': 'cloth_black', 'cloth_first': 1, 'legs': 'cloth_black', 'legs_first': 0, 'boot': 'obsidian', 'trim': 'gold',
                         'hat': 'gold', 'hat_first': 2, 'gill': 'fur_cream', 'capspot': 'salt', 'cape': 'berry', 'cape_first': 1, 'paint': 'magic_teal', 'eye': ('magic_teal', 3),
                         'weapon_cols': {'wood': 'bark_dark', 'orb': 'magic_teal', 'feathers': 'gold'}}),
}
SPECIES = {sid: (p, [dict(fd, name='enemy')]) for sid, (p, fd) in FOLK.items()}


def rows(sid, k=1.0):
    P_x, forms = SPECIES[sid]; return [frames(f, P_x, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
