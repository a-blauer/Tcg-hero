# 0.92.0 (cr4): the folk of the High Reaches: goblins, hobgoblins and their troll kin (never humans), 48 px frames, one row each.
#   Frostreach: the FROST GOBLIN (fur-wrapped, a spear), the ICE TROLL and the TROLL CHIEFTAIN (the goblins' huge blue cousins: tusks,
#     long ears, a shock of white hair, a club; the chief crowned with ice and caped in white fur).
#   Emberfall: the ASH GOBLIN (grey, hooded and robed, ember eyes, a torch), the CINDER HOBGOBLIN (cracked cinder skin, horns, straps, an
#     axe) and the PYRE SHAMAN (a big goblin in a red robe and hood, gold horns, a fire staff).
#   Glimmer Highlands: the PRISM GHOUL (a gaunt goblin gone strange from eating glowing crystal: violet, hunched, crystals breaking out of
#     its back, long claws and a knife), the SHARD GOBLIN (a miner's cap, a vest, a pick) and the HOBGOBLIN BARON (a fine violet coat, a
#     cape, a crystal crown, a blade).
# GOBLIN (gen_goblins.py's reference): a head shorter than the hero, the head most of it: long pointed ears out to the sides, a long nose,
#   fangs, big eyes under an angry brow; hunched, a pot belly, thin arms with big hands, short bent legs, big bare feet; scraps for clothes.
# HOBGOBLIN: as tall as the hero, half again as broad: barrel chest, heavy shoulders, thick arms, straight legs in boots; a small head with
#   a heavy jaw, two tusks, a flat nose, a hard brow, short swept-back ears; real gear. TROLL: a hobgoblin's build half a head taller still,
#   longer arms, a stoop, a shock of hair, big tusks and long ears.
# Two arms, two legs, two eyes and two ears from every side; one weapon in the leading hand; nothing floats.
# Frames: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away. Feet on row 45.
from art92_cr4_rig import *

S = 48; G = 45


# ------------------------------------------------------------------ weapons
def weapon(c, f, kind, hand, ang, far=False):
    """A weapon held in `hand`, pointing at angle `ang` (degrees, 0 = forward, 90 = up): the haft as a 1-2 px line, the head drawn as
    shapes. Returns nothing; draws into c."""
    a = math.radians(ang); d = (math.cos(a), -math.sin(a)); n = (-d[1], d[0])
    hx, hy = hand
    wood = PAL.col(f.get('haft', 'wood'), f.get('haft_s', 2)); dk = PAL.col(f.get('haft', 'wood'), max(0, f.get('haft_s', 2) - 1))
    def along(t, o=0.0): return (hx + d[0] * t + n[0] * o, hy + d[1] * t + n[1] * o)
    if kind == 'spear':
        c.thin_line([along(-7), along(9)], wood, w=1)
        mt = c.mat(f.get('metal', 'steel'), 3, f.get('metal_first', 2)); tip = along(13.5)
        c.face(c.poly([along(8.6, 1.3), tip, along(8.6, -1.3), along(9.6)]), mt, (-0.4, -0.7, 0.6), amb=0.45)
    elif kind == 'club':
        c.thin_line([along(-2), along(6)], wood, w=1)
        cm = c.mat(f.get('club', 'wood_dark'), 3, f.get('club_first', 1)); e = along(8.5)
        c.sphere(c.ellipse(e[0], e[1], 2.8, 2.8) | c.ellipse(along(6.5)[0], along(6.5)[1], 2.0, 2.0), cm, e[0] - 1, e[1] - 1, 3.4, 3.4)
        if f.get('club_spikes'):
            sm = c.mat(f['club_spikes'], 2, f.get('club_spikes_first', 2))
            for o in (-1, 1): q = along(8.5, o * 2.6); c.face(c.poly([(q[0] - 0.7, q[1]), (q[0] + n[0] * o * 2.0, q[1] + n[1] * o * 2.0), (q[0] + 0.7, q[1])]), sm, (-0.4, -0.6, 0.6), amb=0.5)
    elif kind == 'axe':
        c.thin_line([along(-3), along(8)], wood, w=1)
        mt = c.mat(f.get('metal', 'iron'), 3, f.get('metal_first', 2))
        c.face(c.poly([along(5.0, 0.4), along(4.0, 4.6), along(8.2, 5.2), along(8.2, 0.4)]), mt, (-0.4, -0.6, 0.7), amb=0.45)
    elif kind == 'torch':
        c.thin_line([along(-3), along(5)], wood, w=1)
        fl = c.mat(f.get('flame', 'fire'), 4, f.get('flame_first', 1)); e = along(7.0)
        fm = flame_mask(c, (e[0], e[1] + 1.0), 4.6, 3.0, -1.0 if d[0] > 0 else 1.0)
        c.sphere(fm, fl, e[0], e[1] - 1, 2, 3, amb=0.6); c.fill(c.ellipse(e[0], e[1] + 0.2, 0.9, 1.2) & fm, fl, 1.0)
    elif kind == 'staff':
        c.thin_line([along(-9), along(8)], wood, w=1)
        fl = c.mat(f.get('flame', 'fire'), 4, f.get('flame_first', 1)); e = along(10.0)
        hm = c.mat(f.get('horn', 'gold'), 3, f.get('horn_first', 2))
        for o in (-1, 1): c.thin_line([along(7.5, o * 0.6), along(9.6, o * 2.2)], PAL.col(f.get('horn', 'gold'), 2))
        fm = flame_mask(c, (e[0], e[1] + 1.4), 5.0, 3.2, 0.0); c.sphere(fm, fl, e[0], e[1] - 1, 2, 3, amb=0.6)
    elif kind == 'pick':
        c.thin_line([along(-3), along(7.5)], wood, w=1)
        mt = c.mat(f.get('metal', 'iron'), 3, f.get('metal_first', 2)); e = along(7.6)
        c.face(c.poly([along(7.0, -4.6), along(8.4, -0.4), along(8.0, 4.6), along(6.6, 0.4)]), mt, (-0.4, -0.6, 0.7), amb=0.45)
        if f.get('pick_crystal'):
            cr = c.mat(f['pick_crystal'], 2, 2); q = along(7.2, 4.0); c.fill(c.ellipse(q[0], q[1], 1.2, 1.2), cr, 0.7)
    elif kind == 'blade':
        mt = c.mat(f.get('metal', 'steel'), 3, f.get('metal_first', 2))
        c.face(c.poly([along(1.0, 1.0), along(12.5, 0.4), along(14.0), along(12.5, -0.4), along(1.0, -1.0)]), mt, (-0.4, -0.7, 0.6), amb=0.5)
        gd = c.mat(f.get('guard', 'gold'), 2, f.get('guard_first', 2)); c.fill(c.poly([along(0.4, 2.4), along(1.4, 2.4), along(1.4, -2.4), along(0.4, -2.4)]), gd, 0.6)
        c.thin_line([along(-2.4), along(0.2)], dk)
    elif kind == 'dagger':
        mt = c.mat(f.get('metal', 'steel'), 3, f.get('metal_first', 2))
        c.face(c.poly([along(1.0, 0.9), along(6.0, 0.4), along(7.4), along(6.0, -0.4), along(1.0, -0.9)]), mt, (-0.4, -0.7, 0.6), amb=0.5)
        c.thin_line([along(-1.6), along(0.6)], dk)


def helm(c, f, hx, hy, hr, view='side'):
    """0.92.0 (cr4): a closed helm over the head (the Rust Knight, an empty suit of armor): a rounded barrel of plate with a visor slit and
    two cold points of light inside it (none from behind), a crest of plume over the top swept back. Drawn over whatever head is there."""
    hm = c.mat(f['helm'], 3, f.get('helm_first')); pl = c.mat(f['plume'], 3, f.get('plume_first'))
    if view == 'side':
        tube(c, bez((hx - 0.4, hy - hr[1] - 1.2), (hx - 3.6, hy - hr[1] - 3.6), (hx - 7.0, hy - hr[1] - 0.6), 8), 1.6, 1.0, pl, amb=0.4)
        box = c.rrect(hx - hr[0] - 0.6, hy - hr[1] - 1.2, hx + hr[0] + 1.2, hy + hr[1] + 1.6, 2)
        c.sphere(box, hm, hx - 1.6, hy - 2.0, hr[0] + 2, hr[1] + 2, amb=0.32)
        c.thin_line([(hx + 0.2, hy - 0.4), (hx + hr[0] + 1.2, hy - 0.4)], PAL.col('ink', 0))
        c.put(hx + hr[0] * 0.6, hy - 0.4, PAL.col(*f['eye']))
        c.thin_line([(hx + hr[0] - 0.4, hy + 1.4), (hx + hr[0] - 0.4, hy + 2.6)], PAL.col(f['helm'], max(0, (f.get('helm_first') or 1) - 1)))
        return
    tube(c, [(hx, hy - hr[1] - 1.0 - t * 1.0) for t in range(4)], 1.2, 1.0, pl, amb=0.45)
    box = c.rrect(hx - hr[0] - 0.8, hy - hr[1] - 1.2, hx + hr[0] + 0.8, hy + hr[1] + 1.6, 2)
    c.sphere(box, hm, hx - 1.6, hy - 2.0, hr[0] + 2, hr[1] + 2, amb=0.32)
    if view == 'front':
        c.thin_line([(hx - hr[0] + 0.2, hy - 0.4), (hx + hr[0] - 0.2, hy - 0.4)], PAL.col('ink', 0))
        c.thin_line([(hx, hy - 0.4), (hx, hy + 2.4)], PAL.col('ink', 0))
        c.put(hx - 2, hy - 0.4, PAL.col(*f['eye'])); c.put(hx + 1, hy - 0.4, PAL.col(*f['eye']))
    else:
        c.thin_line([(hx, hy - hr[1] - 0.4), (hx, hy + hr[1] + 0.8)], PAL.col(f['helm'], max(0, (f.get('helm_first') or 1) - 1)))


def rust(c, f, mask, spots):
    """0.92.0 (cr4): patches of rust on plate: spots are (x, y, w, h) in base px."""
    rm = c.mat(f['rust'], 2, f.get('rust_first'))
    for (x, y, w, h) in spots: c.fill(c.ellipse(x, y, w, h) & mask, rm, 0.5)


# ------------------------------------------------------------------ the figure, side on
def side(f, P, k=1.0, lean=0.0, dy=0, legs=(1.5, -1.5), lift=(0, 0), hand_n=(3, 8), hand_f=(-2, 8), wang=60, mouth=False, squint=False,
         head=(0, 0), cape=0.0):
    """hand_n / hand_f: where each hand is, from its shoulder (base px; + forward, + down). wang: the weapon's angle. lean: the torso pitched
    forward (+, px at the shoulders). cape: how far a cape swings back."""
    big = P['kind'] != 'gob'; layers = []
    hip = (P['cx'], G - P['leg'] + dy); sh = (hip[0] + P['hunch'] + lean, hip[1] - P['torso'])
    skin = f['skin']
    def leg(c, x, dx, up, far):
        foot = (x + dx, G - up); knee_f = 1.2 if big else 2.2
        knee = (x + dx * 0.45 + knee_f, (hip[1] + foot[1]) / 2.0 - up * 0.4)
        mat_up = c.mat(f['legs'], 3, f.get('legs_first')); mat_lo = c.mat(f.get('shin', f['legs']), 3, f.get('shin_first', f.get('legs_first')))
        limb(c, [(x, hip[1]), knee], [P['leg_w'] + 0.6, P['leg_w']], mat_up, far=far, shade='flat', lit=0.5)
        limb(c, [knee, (foot[0], foot[1] - 1.4)], [P['leg_w'], P['leg_w'] - 0.2], mat_lo, far=far, shade='flat', lit=0.5)
        fm_ = c.mat(f.get('boot', skin), 3, f.get('boot_first', f.get('skin_first')))
        if big or f.get('boot'): c.fill(c.rrect(foot[0] - 1.6, foot[1] - 2.4, foot[0] + 3.2, foot[1] + 1.0, 1), fm_, 0.45 - (0.18 if far else 0))
        else: c.fill(c.poly([(foot[0] - 1.2, foot[1] - 1.6), (foot[0] + 1.4, foot[1] - 1.4), (foot[0] + 3.8, foot[1] - 0.2), (foot[0] + 3.8, foot[1] + 1.0), (foot[0] - 1.4, foot[1] + 1.0)]), fm_, 0.45 - (0.18 if far else 0))
    def arm(c, shp, hand, far):
        hd = (shp[0] + hand[0], shp[1] + hand[1])
        el = ((shp[0] + hd[0]) / 2.0 - (0.8 if hand[1] > 0 else -0.8) * (1 if hand[0] >= 0 else -1) - 0.6, (shp[1] + hd[1]) / 2.0 + (1.0 if hand[1] > 2 else -0.4))
        sm = c.mat(f.get('sleeve', skin), 3, f.get('sleeve_first', f.get('skin_first'))); km = c.mat(skin, 3, f.get('skin_first'))
        limb(c, [shp, el], [P['arm_w'] + 0.6, P['arm_w']], sm, far=far, shade='flat', lit=0.52)
        limb(c, [el, hd], [P['arm_w'], P['arm_w'] - 0.2], km if not f.get('glove') else c.mat(f['glove'], 2, f.get('glove_first')), far=far, shade='flat', lit=0.52)
        c.fill(c.ellipse(hd[0], hd[1], P['hand'], P['hand']), km if not f.get('glove') else c.mat(f['glove'], 2, f.get('glove_first')), 0.5 - (0.18 if far else 0))
        if P.get('claws') and not far:
            for t_ in (-0.8, 0.8): c.thin_line([(hd[0] + 0.6, hd[1] + t_), (hd[0] + 2.4, hd[1] + t_ + 0.6)], PAL.col(f['claw'], 3))
        return hd
    # 1. far arm (and a weapon in it: none), far leg, the cape behind
    c0 = SC(S, k, 2)
    leg(c0, hip[0] - 1.0, legs[1], lift[1], True)
    if f.get('cape'):                                                           # a cape from the shoulders, flaring behind, its hem in points
        cm = c0.mat(f['cape'], 3, f.get('cape_first')); bot = G - 3.0 - cape * 1.5; back_x = hip[0] - 6.0 - cape * 3.0
        c0.sphere(c0.poly([(sh[0] + 0.6, sh[1] - 0.2), (sh[0] - 2.4, sh[1] + 0.6), (back_x + 1.0, (sh[1] + bot) / 2.0), (back_x, bot), (back_x + 2.0, bot - 1.2),
                                  (back_x + 3.4, bot + 0.2), (back_x + 5.0, bot - 1.4), (hip[0] - 0.4, bot - 0.6), (hip[0] + 0.6, hip[1] - 2.0), (sh[0] + 1.4, sh[1] + 2.0)]),
                   cm, sh[0] - 3, sh[1], 6, 12, amb=0.3)
    arm(c0, (sh[0] - 1.6, sh[1] + 1.0), hand_f, True)
    layers.append(flat(c0))
    # 2. the body: near leg, the torso with its clothes, the head
    c = SC(S, k, 3); sk = c.mat(skin, 3, f.get('skin_first'))
    leg(c, hip[0] + 1.0, legs[0], lift[0], False)
    tw = P['tw']; tm = c.poly([(hip[0] - tw * 0.8, hip[1] + 1.0), (sh[0] - tw, sh[1] + 1.0), (sh[0] - tw * 0.4, sh[1] - 1.0), (sh[0] + tw * 0.6, sh[1]),
                               (hip[0] + tw * (1.1 if P.get('belly') else 0.8), (hip[1] + sh[1]) / 2.0 + 1.5), (hip[0] + tw * 0.8, hip[1] + 1.0)])
    if P.get('belly'): tm |= c.ellipse(hip[0] + tw * 0.4, hip[1] - P['torso'] * 0.35, tw * 0.75, P['torso'] * 0.32)
    wear = c.mat(f['shirt'], 3, f.get('shirt_first'))
    c.sphere(tm, wear, sh[0] - 2, sh[1] + 1, tw + 2, P['torso'] + 2)
    if f.get('robe'):                                                           # a robe hangs to the shins
        rm = c.mat(f['shirt'], 3, f.get('shirt_first'))
        c.sphere(c.poly([(hip[0] - tw * 0.9, hip[1] - 1.0), (hip[0] + tw * 1.0, hip[1] - 1.0), (hip[0] + tw * 1.2 + legs[0] * 0.3, G - 3.0), (hip[0] - tw * 1.2 + legs[1] * 0.3, G - 3.0)]), rm, hip[0] - 2, hip[1], tw + 2, 6)
        if f.get('trim'): c.fill(c.poly([(hip[0] - tw * 1.2 + legs[1] * 0.3, G - 4.2), (hip[0] + tw * 1.2 + legs[0] * 0.3, G - 4.2), (hip[0] + tw * 1.2 + legs[0] * 0.3, G - 3.0), (hip[0] - tw * 1.2 + legs[1] * 0.3, G - 3.0)]), c.mat(f['trim'], 2, f.get('trim_first')), 0.6)
    if f.get('fur'):                                                            # a fur wrap over the shoulders
        fm_ = c.mat(f['fur'], 3, f.get('fur_first'))
        foliage(c, [(sh[0] - 1.5, sh[1] + 1.5, 3.0, 2.4), (sh[0] + 1.0, sh[1] + 2.0, 2.6, 2.2), (sh[0] - 3.0, sh[1] + 3.6, 2.4, 2.2)], fm_, (sh[0] - 1, sh[1] + 1), (4, 3), rim=0.14, amb=0.35)
    if f.get('vest'):
        vm = c.mat(f['vest'], 3, f.get('vest_first')); c.sphere(tm & c.rect(0, 0, sh[0] - 0.5, S), vm, sh[0] - 3, sh[1] + 1, tw + 1, P['torso'])
    if f.get('belt'):
        bm = c.mat(f['belt'], 2, f.get('belt_first')); c.fill(tm & c.rect(0, hip[1] - 2.0, S, hip[1] - 0.6), bm, 0.4)
    if f.get('strap'):
        c.thin_line([(sh[0] - tw * 0.7, sh[1] + 0.6), (hip[0] + tw * 0.7, hip[1] - 2.0)], PAL.col(f['strap'], f.get('strap_s', 1)))
    if f.get('cracks'):
        for pts in P.get('cracks', ()): c.thin_line([(hip[0] + x_, hip[1] + y_) for x_, y_ in pts], PAL.col(f['cracks'], 3))
    if f.get('rust'): rust(c, f, tm, ((sh[0] - 1.6, sh[1] + 3.0, 1.4, 1.0), (hip[0] + 1.4, hip[1] - 3.0, 1.2, 0.9)))      # 0.92.0 (cr4)
    if f.get('crystals'):                                                       # crystals breaking out of the back
        cr = c.mat(f['crystals'], 3, f.get('crystals_first'))
        for (dx_, dy_, h_, ang) in P['back_crystals']:
            a_ = math.radians(ang); b_ = (sh[0] + dx_, sh[1] + dy_); shard(c, cr, b_, (b_[0] + math.cos(a_) * h_, b_[1] - math.sin(a_) * h_), 2.4)
    # the head
    hx, hy = sh[0] + P['head_dx'] + head[0], sh[1] - P['neck'] + head[1]; hr = P['head']
    hm = c.ellipse(hx, hy, hr[0], hr[1]); c.sphere(hm, sk, hx - 1.4, hy - 1.6, hr[0] + 1, hr[1] + 1)
    # the ear: long and pointed out behind (goblin), short and swept back (hob), long and drooping (troll)
    el, ea = P['ear']; a_ = math.radians(ea)
    eb = (hx - hr[0] * 0.3, hy - hr[1] * 0.2); et = (eb[0] - math.cos(a_) * el, eb[1] - math.sin(a_) * el)
    c.face(c.poly([(eb[0] + 0.4, eb[1] - 1.4), et, (eb[0] + 0.6, eb[1] + 1.4)]), sk, (-0.3, -0.6, 0.7), amb=0.36)
    if P['kind'] == 'gob':                                                      # the long nose
        c.face(c.poly([(hx + hr[0] - 1.0, hy - 1.0), (hx + hr[0] + P['nose'], hy + 1.0), (hx + hr[0] - 0.6, hy + 1.6)]), sk, (0.2, -0.4, 0.9), amb=0.45)
    else:                                                                       # the heavy jaw jutting forward
        c.sphere(c.ellipse(hx + hr[0] * 0.45, hy + hr[1] * 0.7, hr[0] * 0.75, hr[1] * 0.45), sk, hx, hy + hr[1] * 0.5, hr[0], hr[1] * 0.6)
        tk = c.mat(f.get('tusk', 'fur_cream'), 2, f.get('tusk_first', 2))
        c.face(c.poly([(hx + hr[0] * 0.9 - 0.6, hy + hr[1] * 0.75), (hx + hr[0] * 0.9 + 0.2, hy + hr[1] * 0.75 - P.get('tusk_len', 2.2)), (hx + hr[0] * 0.9 + 0.8, hy + hr[1] * 0.75)]), tk, (0, -0.5, 0.8), amb=0.6)
    if f.get('hair'):                                                           # a shock of hair (trolls), a topknot (hobs)
        hm_ = c.mat(f['hair'], 3, f.get('hair_first'))
        foliage(c, [(hx - hr[0] * 0.5, hy - hr[1] * 0.8, 2.6, 2.2), (hx + 0.6, hy - hr[1] - 0.2, 2.4, 2.0), (hx - hr[0] - 0.4, hy - hr[1] * 0.1, 2.2, 2.4)], hm_, (hx - 1, hy - hr[1]), (4, 3), rim=0.14, amb=0.35)
    if f.get('hat'):                                                            # a hood, a cap
        hat = c.mat(f['hat'], 3, f.get('hat_first'))
        if f['hat_kind'] == 'hood':
            c.sphere(c.poly([(hx - hr[0] - 1.2, hy + hr[1] * 0.4), (hx - hr[0] - 0.6, hy - hr[1] * 0.6), (hx - hr[0] * 0.2, hy - hr[1] - 1.2), (hx + hr[0] * 0.6, hy - hr[1] - 0.8),
                                    (hx + hr[0] * 0.9, hy - hr[1] * 0.3), (hx + hr[0] * 0.1, hy - hr[1] * 0.2), (hx - hr[0] * 0.3, hy + hr[1] * 0.6)]), hat, hx - 2, hy - hr[1] - 1, hr[0] + 2, hr[1] + 2)
            c.face(c.poly([(eb[0] + 0.4, eb[1] - 1.2), et, (eb[0] + 0.6, eb[1] + 1.2)]), sk, (-0.3, -0.6, 0.7), amb=0.36)      # the ear pokes through
        else:
            c.sphere(c.ellipse(hx - 0.4, hy - hr[1] * 0.55, hr[0] + 0.4, hr[1] * 0.6) & c.rect(0, 0, S, hy - hr[1] * 0.25), hat, hx - 2, hy - hr[1], hr[0] + 1, hr[1])
            c.fill(c.poly([(hx + hr[0] * 0.2, hy - hr[1] * 0.35), (hx + hr[0] + 2.0, hy - hr[1] * 0.2), (hx + hr[0] + 1.6, hy - hr[1] * 0.0), (hx + hr[0] * 0.2, hy - hr[1] * 0.1)]), hat, 0.35)   # the peak
            if f.get('lamp'): c.fill(c.ellipse(hx + hr[0] * 0.4, hy - hr[1] * 0.75, 1.0, 1.0), c.mat(f['lamp'], 2, 3), 0.9)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, f.get('horns_first'))
        for (dx_, ln, far_) in ((-0.8, P.get('horn_len', 4.0), True), (0.8, P.get('horn_len', 4.0), False)):
            b_ = (hx + dx_, hy - hr[1] + 0.8)
            tube(c, bez(b_, (b_[0] - 1.6, b_[1] - ln * 0.6), (b_[0] - 3.0, b_[1] - ln), 6), 1.1, 0.4, hn, amb=0.3 if far_ else 0.45)
    if f.get('crown'):
        cw = c.mat(f['crown'], 3, f.get('crown_first'))
        for i, dx_ in enumerate((-2.0, 0.0, 2.0)):
            shard(c, cw, (hx + dx_ - 0.4, hy - hr[1] + 0.8), (hx + dx_ - 0.8, hy - hr[1] - 2.0 - (1.2 if i == 1 else 0)), 1.8)
    ex_, ey_ = hx + hr[0] * 0.35, hy - hr[1] * 0.2
    eyc = PAL.col(*f['eye'])
    if squint: c.thin_line([(ex_ - 1.0, ey_ + 0.4), (ex_ + 1.0, ey_ + 0.4)], PAL.col('ink', 1))
    else:
        c.put(ex_, ey_, eyc)
        if P['kind'] == 'gob': c.put(ex_ + 1, ey_, eyc)
        c.put(ex_ - 1, ey_ - 1, PAL.col('ink', 1)); c.put(ex_, ey_ - 1, PAL.col('ink', 1))           # the angry brow
    if mouth: c.thin_line([(hx + hr[0] * 0.2, hy + hr[1] * 0.5), (hx + hr[0] * 0.9, hy + hr[1] * 0.4)], PAL.col('ink', 1)); c.put(hx + hr[0] * 0.6, hy + hr[1] * 0.4 + 1, PAL.col('salt', 4))
    elif P['kind'] == 'gob': c.put(hx + hr[0] * 0.6, hy + hr[1] * 0.5, PAL.col('salt', 4))                    # a fang
    if f.get('helm'): helm(c, f, hx, hy, hr, 'side')                           # 0.92.0 (cr4)
    layers.append(flat(c))
    # 3. the near arm and the weapon in its hand
    c2 = SC(S, k, 4)
    hd = arm(c2, (sh[0] + 0.6, sh[1] + 1.2), hand_n, False)
    if f.get('pauldron'):
        pm = c2.mat(f['pauldron'], 3, f.get('pauldron_first')); c2.sphere(c2.ellipse(sh[0] + 0.4, sh[1] + 1.2, P['arm_w'] + 1.4, P['arm_w'] + 0.6), pm, sh[0] - 1, sh[1], P['arm_w'] + 2, P['arm_w'] + 1)
    weapon(c2, f, P['weapon'], hd, wang)
    layers.append(flat(c2))
    return compose(layers)


# ------------------------------------------------------------------ toward you and away
def front(f, P, k=1.0, step=0, back=False):
    big = P['kind'] != 'gob'; mid = 24.0
    hip_y = G - P['leg']; sh_y = hip_y - P['torso']; tw = P['tw'] + (0.6 if big else 0.2); skin = f['skin']
    layers = []
    c = SC(S, k, 3 if not back else 4); sk = c.mat(skin, 3, f.get('skin_first'))
    if back and f.get('cape'):
        pass
    for kk, sgn in enumerate((-1, 1)):
        up = 1 if (kk == step % 2) else 0
        lm = c.mat(f['legs'], 3, f.get('legs_first')); lo = c.mat(f.get('shin', f['legs']), 3, f.get('shin_first', f.get('legs_first')))
        x = mid + sgn * (P['leg_w'] * 0.7 + 0.6)
        limb(c, [(x, hip_y), (x, (hip_y + G) / 2.0)], [P['leg_w'] + 0.4, P['leg_w']], lm, shade='flat', lit=0.5 if sgn < 0 else 0.42)
        limb(c, [(x, (hip_y + G) / 2.0), (x, G - 1.4 - up)], [P['leg_w'], P['leg_w'] - 0.2], lo, shade='flat', lit=0.5 if sgn < 0 else 0.42)
        fm_ = c.mat(f.get('boot', skin), 3, f.get('boot_first', f.get('skin_first')))
        c.fill(c.rrect(x - 1.8, G - 2.4 - up, x + 1.8, G + 1.0 - up, 1), fm_, 0.45)
    tm = c.poly([(mid - tw * 0.9, hip_y + 1.0), (mid - tw - 0.4, sh_y + 1.5), (mid - tw * 0.6, sh_y), (mid + tw * 0.6, sh_y), (mid + tw + 0.4, sh_y + 1.5), (mid + tw * 0.9, hip_y + 1.0)])
    if P.get('belly') and not back: tm |= c.ellipse(mid, hip_y - P['torso'] * 0.35, tw * 0.9, P['torso'] * 0.32)
    wear = c.mat(f['shirt'], 3, f.get('shirt_first')); c.sphere(tm, wear, mid - 2, sh_y + 1, tw + 2, P['torso'] + 2)
    if f.get('robe'):
        c.sphere(c.poly([(mid - tw, hip_y - 1.0), (mid + tw, hip_y - 1.0), (mid + tw * 1.25, G - 3.0), (mid - tw * 1.25, G - 3.0)]), wear, mid - 2, hip_y, tw + 2, 6)
        if f.get('trim'): c.fill(c.rect(mid - tw * 1.25, G - 4.2, mid + tw * 1.25, G - 3.0), c.mat(f['trim'], 2, f.get('trim_first')), 0.6)
    if f.get('vest') and not back:
        vm = c.mat(f['vest'], 3, f.get('vest_first'))
        for sgn in (-1, 1): c.sphere(tm & c.rect(mid + (sgn * 1.0 if sgn > 0 else -tw - 2), 0, mid + (tw + 2 if sgn > 0 else -1.0), S), vm, mid - 2, sh_y + 1, tw + 1, P['torso'])
    if f.get('belt'): c.fill(tm & c.rect(0, hip_y - 2.0, S, hip_y - 0.6), c.mat(f['belt'], 2, f.get('belt_first')), 0.4)
    if f.get('strap') and not back: c.thin_line([(mid - tw * 0.8, sh_y + 0.6), (mid + tw * 0.7, hip_y - 2.0)], PAL.col(f['strap'], f.get('strap_s', 1)))
    if f.get('cracks') and not back:
        for pts in P.get('fcracks', ()): c.thin_line([(mid + x_, hip_y + y_) for x_, y_ in pts], PAL.col(f['cracks'], 3))
    if f.get('rust'): rust(c, f, tm, ((mid - 2.0, sh_y + 3.0, 1.4, 1.0), (mid + 2.2, hip_y - 3.0, 1.2, 0.9)))      # 0.92.0 (cr4)
    if f.get('fur'):
        fm_ = c.mat(f['fur'], 3, f.get('fur_first'))
        foliage(c, [(mid - tw * 0.6, sh_y + 1.4, 2.8, 2.2), (mid, sh_y + 0.8, 3.0, 2.2), (mid + tw * 0.6, sh_y + 1.4, 2.8, 2.2)], fm_, (mid, sh_y), (tw, 3), rim=0.14, amb=0.35)
    if back and f.get('cape'):
        cm = c.mat(f['cape'], 3, f.get('cape_first'))
        c.sphere(c.poly([(mid - tw - 0.4, sh_y + 0.6), (mid + tw + 0.4, sh_y + 0.6), (mid + tw + 1.6, G - 3.5), (mid - tw - 1.6, G - 3.5)]), cm, mid - 2, sh_y, tw + 3, P['torso'] + 6)
    if back and f.get('crystals'):
        cr = c.mat(f['crystals'], 3, f.get('crystals_first'))
        for (dx_, h_, ang) in ((-2.5, 4.0, 115), (0.5, 5.0, 85), (3.0, 3.6, 65)):
            a_ = math.radians(ang); b_ = (mid + dx_, sh_y + 3.0); shard(c, cr, b_, (b_[0] + math.cos(a_) * h_, b_[1] - math.sin(a_) * h_), 2.4)
    layers.append(flat(c))
    # the head
    c1 = SC(S, k, 5); sk1 = c1.mat(skin, 3, f.get('skin_first')); hr = P['head']; hy = sh_y - P['neck'] + 0.5
    el, ea = P['ear']
    for sgn in (-1, 1):                                                         # both ears out to the sides
        et = (mid + sgn * (hr[0] + el * 0.85), hy - el * 0.25 * (1 if ea > 0 else -1) - (1.0 if P['kind'] == 'gob' else 0))
        c1.face(c1.poly([(mid + sgn * (hr[0] - 0.8), hy - 1.6), et, (mid + sgn * (hr[0] - 0.6), hy + 1.2)]), sk1, (sgn * 0.4, -0.5, 0.7), amb=0.36)
    c1.sphere(c1.ellipse(mid, hy, hr[0], hr[1]), sk1, mid - 1.4, hy - 1.6, hr[0] + 1, hr[1] + 1)
    if f.get('hair'):
        hm_ = c1.mat(f['hair'], 3, f.get('hair_first'))
        foliage(c1, [(mid - hr[0] * 0.5, hy - hr[1] * 0.8, 2.6, 2.2), (mid + hr[0] * 0.5, hy - hr[1] * 0.8, 2.6, 2.2), (mid, hy - hr[1] - 0.4, 2.6, 2.0)] + ([(mid, hy, hr[0] + 0.6, hr[1] + 0.4)] if back else []), hm_, (mid, hy - hr[1]), (4, 3), rim=0.14, amb=0.35)
    if f.get('hat'):
        hat = c1.mat(f['hat'], 3, f.get('hat_first'))
        if f['hat_kind'] == 'hood':
            hood = c1.ellipse(mid, hy - 0.6, hr[0] + 1.4, hr[1] + 1.2) & ~(c1.ellipse(mid, hy + 1.0, hr[0] - 1.0, hr[1] - 0.6) if not back else c1.blank())
            c1.sphere(hood, hat, mid - 2, hy - hr[1], hr[0] + 2, hr[1] + 2)
        else:
            c1.sphere(c1.ellipse(mid, hy - hr[1] * 0.55, hr[0] + 0.6, hr[1] * 0.6) & c1.rect(0, 0, S, hy - hr[1] * 0.2), hat, mid - 2, hy - hr[1], hr[0] + 1, hr[1])
            if f.get('lamp') and not back: c1.fill(c1.ellipse(mid, hy - hr[1] * 0.75, 1.0, 1.0), c1.mat(f['lamp'], 2, 3), 0.9)
    if f.get('horns'):
        hn = c1.mat(f['horns'], 3, f.get('horns_first'))
        for sgn in (-1, 1): tube(c1, bez((mid + sgn * 1.6, hy - hr[1] + 1.0), (mid + sgn * 3.0, hy - hr[1] - 1.6), (mid + sgn * 3.6, hy - hr[1] - P.get('horn_len', 4.0)), 6), 1.1, 0.4, hn, amb=0.4)
    if f.get('crown'):
        cw = c1.mat(f['crown'], 3, f.get('crown_first'))
        for i, dx_ in enumerate((-2.2, 0.0, 2.2)): shard(c1, cw, (mid + dx_, hy - hr[1] + 1.0), (mid + dx_ * 1.2, hy - hr[1] - 2.0 - (1.2 if i == 1 else 0)), 1.8)
    if not back:
        eyc = PAL.col(*f['eye'])
        for sgn in (-1, 1):
            ex = mid + sgn * (hr[0] * 0.45) - (1 if sgn < 0 else 0) * 0
            c1.put(ex, hy - 0.2, eyc); c1.put(ex - sgn * 1, hy - 1.2, PAL.col('ink', 1)); c1.put(ex, hy - 1.2, PAL.col('ink', 1))
        if P['kind'] == 'gob': c1.face(c1.poly([(mid - 0.8, hy - 0.6), (mid + 0.8, hy - 0.6), (mid, hy + 2.4)]), sk1, (0, -0.2, 1), amb=0.55)   # the nose
        else:
            tk = c1.mat(f.get('tusk', 'fur_cream'), 2, f.get('tusk_first', 2))
            for sgn in (-1, 1): c1.face(c1.poly([(mid + sgn * 1.8 - 0.6, hy + hr[1] * 0.8), (mid + sgn * 2.0, hy + hr[1] * 0.8 - P.get('tusk_len', 2.2)), (mid + sgn * 1.8 + 0.6, hy + hr[1] * 0.8)]), tk, (0, -0.5, 0.8), amb=0.6)
        c1.thin_line([(mid - 1.4, hy + hr[1] * 0.55), (mid + 1.4, hy + hr[1] * 0.55)], PAL.col('ink', 1))
    if f.get('helm'): helm(c1, f, mid, hy, hr, 'back' if back else 'front')     # 0.92.0 (cr4)
    layers.append(flat(c1))
    # the arms and the weapon
    c2 = SC(S, k, 6)
    for kk, sgn in enumerate((-1, 1)):
        sw = (1 if kk == step % 2 else -1) * 0.8
        shp = (mid + sgn * (tw + 0.6), sh_y + 1.2); hd = (shp[0] + sgn * 1.2, shp[1] + P['arm_len'] + sw)
        sm = c2.mat(f.get('sleeve', skin), 3, f.get('sleeve_first', f.get('skin_first'))); km = c2.mat(skin, 3, f.get('skin_first'))
        el = (shp[0] + sgn * 0.8, (shp[1] + hd[1]) / 2.0)
        limb(c2, [shp, el], [P['arm_w'] + 0.6, P['arm_w']], sm, shade='flat', lit=0.52 if sgn < 0 else 0.42)
        limb(c2, [el, hd], [P['arm_w'], P['arm_w'] - 0.2], km if not f.get('glove') else c2.mat(f['glove'], 2, f.get('glove_first')), shade='flat', lit=0.52 if sgn < 0 else 0.42)
        c2.fill(c2.ellipse(hd[0], hd[1], P['hand'], P['hand']), km if not f.get('glove') else c2.mat(f['glove'], 2, f.get('glove_first')), 0.5)
        if f.get('pauldron') and sgn > 0: c2.sphere(c2.ellipse(shp[0], shp[1], P['arm_w'] + 1.4, P['arm_w'] + 0.6), c2.mat(f['pauldron'], 3, f.get('pauldron_first')), shp[0] - 1, shp[1] - 1, P['arm_w'] + 2, P['arm_w'] + 1)
        if sgn > 0: weapon(c2, f, P['weapon'], hd, 80 if P['weapon'] not in ('blade', 'dagger') else 100)
    layers.append(flat(c2))
    return compose(layers if not back else [layers[2], layers[0], layers[1]])


# ------------------------------------------------------------------ the frames, by how each attacks
def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw); A = P['attack']; carry = P.get('carry', 60)
    walk = [S_(legs=(3, -3), hand_n=(4, 7), hand_f=(-3, 7), wang=carry - 5, cape=0.2),
            S_(dy=-1, legs=(0.5, -0.5), lift=(0, 2), hand_n=(3, 8), hand_f=(-1, 8), wang=carry, cape=0.4),
            S_(legs=(-3, 3), hand_n=(1, 8), hand_f=(1, 7), wang=carry + 5, cape=0.2),
            S_(dy=-1, legs=(-0.5, 0.5), lift=(2, 0), hand_n=(3, 8), hand_f=(-1, 8), wang=carry, cape=0.4)]
    idle = [S_(hand_n=(3, 8), hand_f=(-2, 8), wang=carry), S_(dy=1, hand_n=(3, 8.5), hand_f=(-2, 8.5), wang=carry - 3, cape=0.1)]
    if A == 'thrust':                       # a spear or a blade: drawn back, then a lunge
        atk = [S_(lean=-1.0, legs=(2, -3), hand_n=(-1, 6), hand_f=(-3, 6), wang=5),
               S_(lean=2.0, legs=(5, -4), hand_n=(6, 3), hand_f=(3, 4), wang=0, mouth=True, cape=0.6),
               S_(lean=-1.5, legs=(1, -2), hand_n=(-2, 7), hand_f=(-3, 7), wang=carry + 20, squint=True, head=(-1, 0)),
               S_(lean=-2.0, legs=(3, -4), hand_n=(-3, 5), hand_f=(-4, 6), wang=0, mouth=True),
               S_(lean=1.0, legs=(4, -3), hand_n=(6, 5), hand_f=(2, 6), wang=-10, cape=0.4)]
    elif A == 'overhead':                   # a club or an axe: raised high, then brought down
        atk = [S_(lean=-1.5, legs=(2, -3), hand_n=(-1, -6), hand_f=(-2, -4), wang=150),
               S_(lean=2.5, legs=(5, -4), hand_n=(7, 5), hand_f=(3, 6), wang=-30, mouth=True, cape=0.6),
               S_(lean=-1.5, legs=(1, -2), hand_n=(-2, 7), hand_f=(-3, 7), wang=carry + 20, squint=True, head=(-1, 0)),
               S_(lean=-2.0, legs=(2, -4), hand_n=(-2, -7), hand_f=(-3, -5), wang=160, mouth=True),
               S_(lean=1.5, legs=(4, -3), hand_n=(6, 7), hand_f=(2, 7), wang=-50, cape=0.4)]
    else:                                   # 'cast': a torch or a staff raised, then thrust out at the target
        atk = [S_(lean=-1.0, legs=(2, -3), hand_n=(1, -5), hand_f=(-3, 5), wang=95),
               S_(lean=1.5, legs=(4, -3), hand_n=(8, 1), hand_f=(-2, 6), wang=20, mouth=True, cape=0.5),
               S_(lean=-1.5, legs=(1, -2), hand_n=(-2, 7), hand_f=(-3, 7), wang=carry + 15, squint=True, head=(-1, 0)),
               S_(lean=-1.8, legs=(2, -4), hand_n=(0, -7), hand_f=(-3, -2), wang=100, mouth=True),
               S_(lean=1.0, legs=(3, -3), hand_n=(6, 3), hand_f=(-2, 6), wang=35, cape=0.3)]
    return idle + walk + atk + [front(f, P, k, 0), front(f, P, k, 1), front(f, P, k, 0, back=True), front(f, P, k, 1, back=True)]


# ------------------------------------------------------------------ the folk
GOB = dict(kind='gob', cx=22.0, leg=7.0, torso=8.0, hunch=2.0, tw=3.4, leg_w=2.0, arm_w=1.8, hand=1.4, head=(4.6, 4.0), head_dx=2.4, neck=4.0, nose=3.0,
           ear=(6.0, 18), belly=True, arm_len=8.0)
HOB = dict(kind='hob', cx=22.0, leg=11.0, torso=11.0, hunch=0.8, tw=4.6, leg_w=2.8, arm_w=2.6, hand=1.8, head=(3.4, 3.4), head_dx=1.4, neck=3.4,
           ear=(3.2, -10), arm_len=10.0, tusk_len=2.2)
TROLL = dict(kind='troll', cx=22.0, leg=12.0, torso=12.0, hunch=2.4, tw=5.0, leg_w=3.0, arm_w=2.8, hand=2.2, head=(3.8, 3.6), head_dx=2.0, neck=3.0,
             ear=(5.0, -25), arm_len=12.5, tusk_len=3.2)

RIME = dict(GOB, weapon='spear', attack='thrust', carry=75)
TROLLP = dict(TROLL, weapon='club', attack='overhead', carry=55)
CHIEF = dict(TROLL, leg=13.0, torso=13.5, tw=5.6, head=(4.0, 3.8), weapon='club', attack='overhead', carry=55, horn_len=4.5)
CULT = dict(GOB, weapon='torch', attack='cast', carry=70)
CINDER = dict(HOB, weapon='axe', attack='overhead', carry=60, horn_len=4.0, cracks=(((-3, -9), (-1, -6), (-2, -3)), ((2, -8), (3, -5))), fcracks=(((-3, -9), (-1, -6), (-2, -3)), ((3, -8), (2, -4))))
PYRE = dict(GOB, leg=8.0, torso=9.0, head=(4.8, 4.2), weapon='staff', attack='cast', carry=80, horn_len=3.6)
GHOUL = dict(GOB, leg=8.0, torso=9.5, hunch=3.4, tw=3.0, head=(4.2, 3.8), weapon='dagger', attack='thrust', carry=20, claws=True, ear=(6.0, 30),
             back_crystals=((-2.6, 1.0, 4.0, 120), (-1.0, -0.4, 5.0, 100), (-3.6, 3.6, 3.4, 145)))
CUTTER = dict(GOB, weapon='pick', attack='overhead', carry=60)
BARON = dict(HOB, weapon='blade', attack='thrust', carry=70)
KNIGHT = dict(HOB, leg=7.4, torso=8.0, hunch=0.4, tw=4.2, head=(3.0, 3.0), head_dx=1.0, neck=3.2, ear=(0.1, 0), tusk_len=0.0, weapon='blade', attack='overhead', carry=40,
              arm_len=8.0)      # 0.92.0 (cr4): the Rust Knight; under 30 px tall, so the card field draws it at 2x as it did

F_RIME = {'skin': 'ice', 'skin_first': 1, 'shirt': 'cloth_blue', 'shirt_first': 1, 'legs': 'cloth_navy', 'legs_first': 2, 'fur': 'snow', 'fur_first': 5,
          'hat': 'snow', 'hat_first': 4, 'hat_kind': 'hood', 'belt': 'leather', 'belt_first': 1, 'eye': ('magic_teal', 4), 'haft': 'wood', 'haft_s': 2, 'metal': 'steel', 'metal_first': 2,
          'boot': 'leather', 'boot_first': 1}
F_TROLL = {'skin': 'water', 'skin_first': 4, 'shirt': 'leather', 'shirt_first': 1, 'legs': 'slate', 'legs_first': 2, 'hair': 'snow', 'hair_first': 5,
           'tusk': 'fur_cream', 'tusk_first': 2, 'eye': ('petal_yellow', 4), 'haft': 'wood', 'haft_s': 2, 'club': 'wood_dark', 'club_first': 1, 'belt': 'leather', 'belt_first': 0,
           'boot': 'leather', 'boot_first': 1}
F_CHIEF = {'skin': 'water', 'skin_first': 3, 'shirt': 'leather', 'shirt_first': 0, 'legs': 'slate', 'legs_first': 1, 'hair': 'snow', 'hair_first': 5, 'cape': 'ice', 'cape_first': 1,
           'horns': 'marble', 'horns_first': 2, 'crown': 'crystal_blue', 'crown_first': 2, 'tusk': 'fur_cream', 'tusk_first': 2, 'eye': ('petal_yellow', 4),
           'haft': 'wood_dark', 'haft_s': 2, 'club': 'ice', 'club_first': 1, 'club_spikes': 'foam', 'club_spikes_first': 0, 'belt': 'leather', 'belt_first': 0, 'fur': 'snow', 'fur_first': 5,
           'boot': 'leather', 'boot_first': 0}
F_CULT = {'skin': 'ash', 'skin_first': 5, 'shirt': 'obsidian', 'shirt_first': 2, 'legs': 'ink', 'legs_first': 2, 'robe': True, 'trim': 'cloth_red', 'trim_first': 2,
          'hat': 'obsidian', 'hat_first': 1, 'hat_kind': 'hood', 'eye': ('fire', 4), 'haft': 'wood_dark', 'haft_s': 2, 'flame': 'fire', 'belt': 'cloth_red', 'belt_first': 1}
F_CINDER = {'skin': 'clay', 'skin_first': 1, 'shirt': 'clay', 'shirt_first': 1, 'legs': 'ink', 'legs_first': 2, 'strap': 'ink', 'strap_s': 1, 'horns': 'ink', 'horns_first': 1,
            'cracks': 'fire', 'tusk': 'fur_cream', 'tusk_first': 2, 'eye': ('petal_yellow', 4), 'haft': 'wood_dark', 'haft_s': 2, 'metal': 'iron', 'metal_first': 2,
            'belt': 'ink', 'belt_first': 1, 'boot': 'ink', 'boot_first': 1, 'pauldron': 'iron', 'pauldron_first': 1}
F_PYRE = {'skin': 'ash', 'skin_first': 4, 'shirt': 'cloth_red', 'shirt_first': 1, 'legs': 'ink', 'legs_first': 2, 'robe': True, 'trim': 'magic_gold', 'trim_first': 1,
          'cape': 'ink', 'cape_first': 1, 'hat': 'cloth_red', 'hat_first': 1, 'hat_kind': 'hood', 'horns': 'magic_gold', 'horns_first': 1, 'eye': ('petal_yellow', 4),
          'haft': 'wood_dark', 'haft_s': 1, 'flame': 'fire', 'horn': 'magic_gold', 'horn_first': 1}
F_GHOUL = {'skin': 'petal_violet', 'skin_first': 2, 'shirt': 'cloth_purple', 'shirt_first': 0, 'legs': 'cloth_navy', 'legs_first': 1, 'hair': 'crystal_violet', 'hair_first': 1,
           'crystals': 'magic_teal', 'crystals_first': 2, 'claw': 'salt', 'eye': ('magic_teal', 4), 'metal': 'steel', 'metal_first': 2, 'haft': 'wood_dark', 'haft_s': 1}
F_CUTTER = {'skin': 'petal_violet', 'skin_first': 1, 'shirt': 'cloth_purple', 'shirt_first': 1, 'legs': 'cloth_navy', 'legs_first': 1, 'vest': 'leather', 'vest_first': 1,
            'hat': 'cloth_navy', 'hat_first': 1, 'hat_kind': 'cap', 'lamp': 'magic_teal', 'eye': ('magic_teal', 4), 'haft': 'wood', 'haft_s': 2, 'metal': 'iron', 'metal_first': 2,
            'pick_crystal': 'magic_teal', 'belt': 'leather', 'belt_first': 0}
F_BARON = {'skin': 'crystal_violet', 'skin_first': 1, 'shirt': 'petal_violet', 'shirt_first': 1, 'legs': 'cloth_navy', 'legs_first': 1, 'sleeve': 'petal_violet', 'sleeve_first': 1,
           'cape': 'cloth_purple', 'cape_first': 1, 'crown': 'magic_teal', 'crown_first': 2, 'trim': 'magic_teal', 'trim_first': 2, 'hair': 'ink', 'hair_first': 1,
           'tusk': 'fur_cream', 'tusk_first': 2, 'eye': ('magic_teal', 4), 'metal': 'mithril', 'metal_first': 2, 'guard': 'magic_teal', 'guard_first': 2,
           'belt': 'ink', 'belt_first': 1, 'boot': 'ink', 'boot_first': 1, 'glove': 'ink', 'glove_first': 1}

SPECIES = {'foe_rimestalker': (RIME, F_RIME, 'tundra'), 'foe_troll': (TROLLP, F_TROLL, 'tundra'), 'foe_troll_chief': (CHIEF, F_CHIEF, 'tundra'),
           'foe_cultist': (CULT, F_CULT, 'volcanic'), 'foe_cinder': (CINDER, F_CINDER, 'volcanic'), 'foe_pyre_priest': (PYRE, F_PYRE, 'volcanic'),
           'foe_ghoul': (GHOUL, F_GHOUL, 'crystal'), 'foe_cutter': (CUTTER, F_CUTTER, 'crystal'), 'foe_baron': (BARON, F_BARON, 'crystal')}


def rows(sid, k=1.0):
    P_, f, _ = SPECIES[sid]; return [frames(f, P_, k)]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, [{'name': 'enemy'}], SPECIES[sid][2]); summary(sid, rs)
