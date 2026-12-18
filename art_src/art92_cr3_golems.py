# 0.92.0 (cr3): the Drylands' stone giants, 64 px frames. Hard things: flat faces with crisp edges, lit from the top left.
# SANDSTONE GOLEM (Sunscar Dunes): squared sandstone blocks whose courses do not quite line up, pillar legs on slab feet, a torso broader
#   at the shoulders, a small block head sunk between the shoulders with a heavy brow over a dark slot and two lit cyan eyes, long arms
#   with great square fists, a crack down the chest.
# STANDING SENTINEL (stone_sentinel, Stormcrag Steppe): a giant of rough grey standing stones: two upright slabs for legs, a slab for hips,
#   a bigger slab chest, a long LINTEL across the top overhanging both ends as shoulders, arms of two long stones each with a heavy fist
#   stone, a small upright head stone in the middle of the lintel with two glowing yellow eyes, yellow light in every seam, moss on the
#   lintel and the head.
# Both attack by slamming: the wind-up raises both fists, the strike brings them down in front. Two arms, two legs, one head; the
# stones meet (joints, seams); nothing floats. Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt,
# 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr3_rig import *

S = 64; G = 61


def block(c, x0, y0, x1, y1, mat, top=1.6, side=1.4, far=False, skew=0.0, light=1.0):
    """A stone block seen from the side and a little above: its top a lit band, its face, its right end in shade (crisp edges, no
    gradient). skew leans the block (the top shifted right by that many px)."""
    d = -0.22 if far else 0.0
    face = c.poly([(x0 + skew, y0 + top), (x1 - side + skew, y0 + top), (x1 - side, y1), (x0, y1)])
    c.face(face, mat, (-0.2, -0.1, 1.0), amb=0.32, base=d)
    if top > 0: c.face(c.poly([(x0 + skew, y0), (x1 + skew, y0), (x1 - side + skew, y0 + top), (x0 + skew, y0 + top)]), mat, (-0.3, -0.95, 0.3), amb=0.3, base=d)
    if side > 0: c.face(c.poly([(x1 - side + skew, y0 + top), (x1 + skew, y0), (x1, y1 - top), (x1 - side, y1)]), mat, (0.95, 0.1, 0.25), amb=0.26, base=d)
    return c.rect(int(x0), int(y0), int(x1 + abs(skew)) + 1, int(y1) + 1)


def seam(c, a, b, mat, light=0.32, w=1.0):
    c.fill(seg_mask(c, a, b, w), mat, light)


def golem(f, P, k=1.0, view='side', step=0, arms=(0.0, 0.0), lean=0.0, crouch=0.0, squint=False):
    """arms: (far, near): 0 hanging, 1 both fists overhead, -1 slammed down in front; lean: the upper body forward (+)."""
    side = view == 'side'; sent = P['kind'] == 'sentinel'
    ey = PAL.col(*f['eye']); glow = f.get('glow')
    layers = []
    def new_layer(seed):
        c_ = SC(S, k, seed)
        return c_, c_.mat(f['stone'], 3, f.get('first')), c_.mat(f['seam'], 2, f.get('seam_first')), (c_.mat(glow, 2, f.get('glow_first')) if glow else None)
    c, st, sm, gm = new_layer(2)
    cx = 32.0; hip_y = P['hip_y'] + crouch
    stp = [(0, 0), (3, -3), (0, 0), (-3, 3), (0, 0)][step]; up = [(0, 0), (0, 0), (0, 2), (0, 0), (2, 0)][step]
    lw = P['leg_w']; tw = P['torso_w']; ty = hip_y - P['torso_h']; lx = lean * 2.0

    def leg(xo, dx, lift, far):
        x0 = cx + xo - lw / 2.0 + dx * 0.6; foot_y = G - lift
        block(c, x0, hip_y, x0 + lw, foot_y - 2.6, st, top=0.0, side=1.2, far=far)
        block(c, x0 - 0.8 + dx * 0.4, foot_y - 3.0, x0 + lw + (2.4 if side else 0.8) + dx * 0.4, foot_y, st, top=1.0, side=1.0, far=far)   # the slab foot

    def arm(kk, raise_, far):
        sgn = -1 if kk == 0 else 1
        if side: sh = (cx + lx + (-2.6 if far else 2.6) + (P['torso_w'] * 0.25), ty + 2.0)
        else: sh = (cx + lx + sgn * (tw / 2.0 + ((P['lintel'] - tw) / 2.0 - 0.6 if sent else 1.6)), ty + (0.8 if sent else 2.4))      # 0.92.0: the sentinel's arms hang from under the lintel's ends (joined at every size)
        if raise_ >= 0:
            a = math.radians(92 - 190 * raise_)
        else:
            a = math.radians(30 + 20 * (1 + raise_))
        dirx = math.cos(a) * (1 if side else (sgn * 0.35 + (sgn * 0.8 if raise_ > 0.4 else 0))); diry = math.sin(a)
        L1, L2 = P['arm']; el = (sh[0] + dirx * L1, sh[1] + diry * L1); hand = (el[0] + dirx * L2 + (0.6 if raise_ < 0 else 0), el[1] + diry * L2)
        aw = P['arm_w']
        m = limb(c, [sh, el], [aw + 0.6, aw], st, far=far, shade='flat') | limb(c, [el, hand], [aw, aw - 0.2], st, far=far, shade='flat')
        if sent and gm is not None: c.fill(c.ellipse(el[0], el[1], aw * 0.55, aw * 0.55) & m, gm, 0.75)    # the light in the elbow seam
        fs = P['fist']; fx, fy = hand
        block(c, fx - fs / 2.0, fy - fs / 2.0, fx + fs / 2.0, fy + fs / 2.0, st, top=1.2, side=1.2, far=far)


    if side:
        leg(-2.4, stp[1], up[1], True); arm(0, arms[0], True)
        layers.append(flat(c)); c, st, sm, gm = new_layer(3)
    else:
        leg(-tw * 0.28, 0, up[0], False); leg(tw * 0.28, 0, up[1], False)
    # hips, torso (broader at the shoulders), the sentinel's lintel
    block(c, cx - tw * 0.42, hip_y - 4.0, cx + tw * 0.42, hip_y + 1.0, st, top=1.0, side=1.4)
    if sent and gm is not None: seam(c, (cx - tw * 0.42, hip_y - 4.2), (cx + tw * 0.42, hip_y - 4.2), gm, 0.75)
    tt = (cx + lx - tw / 2.0, ty)
    tor = c.poly([(cx + lx - tw / 2.0, ty), (cx + lx + tw / 2.0, ty), (cx + tw * 0.42, hip_y - 4.0), (cx - tw * 0.42, hip_y - 4.0)])
    c.face(tor, st, (-0.2, -0.1, 1.0), amb=0.32)
    c.face(c.poly([(cx + lx + tw / 2.0 - 1.4, ty), (cx + lx + tw / 2.0, ty), (cx + tw * 0.42, hip_y - 4.0), (cx + tw * 0.42 - 1.4, hip_y - 4.0)]), st, (0.95, 0.1, 0.25), amb=0.26)
    if not sent:                                                          # courses that do not quite line up, and the crack down the chest
        for j, yy in enumerate((ty + 4.6, ty + 9.4)):
            seam(c, (cx + lx * (1 - (yy - ty) / P['torso_h']) - tw / 2.0 + 0.6, yy), (cx + lx * (1 - (yy - ty) / P['torso_h']) + tw / 2.0 - 0.6, yy + (0.6 if j else -0.4)), sm, 0.36, 1.2)
        if view != 'back':
            cxx = cx + lx * 0.6 + (2.0 if side else 0.0)
            seam(c, (cxx, ty + 1.0), (cxx - 1.0, ty + 4.0), sm, 0.2); seam(c, (cxx - 1.0, ty + 4.0), (cxx + 0.6, ty + 7.4), sm, 0.2)
    else:
        L = P['lintel']; block(c, cx + lx - L / 2.0, ty - 4.6, cx + lx + L / 2.0, ty + 0.4, st, top=1.4, side=1.6)
        if gm is not None: seam(c, (cx + lx - tw / 2.0, ty + 0.6), (cx + lx + tw / 2.0, ty + 0.6), gm, 0.75)
        if f.get('moss'):
            ms = c.mat(f['moss'], 2, f.get('moss_first'))
            for dx in (-L * 0.32, L * 0.18): c.sphere(c.ellipse(cx + lx + dx, ty - 4.6, 2.6, 1.2), ms, cx + lx + dx - 0.6, ty - 5.2, 3, 1.6, amb=0.4)
    if f.get('fire_seam') and view != 'back':
        fm = c.mat(f['fire_seam'], 2, f.get('fire_seam_first')); cxx = cx + lx * 0.6 + (2.0 if side else 0.0)
        seam(c, (cxx, ty + 1.0), (cxx - 1.0, ty + 4.0), fm, 0.8); seam(c, (cxx - 1.0, ty + 4.0), (cxx + 0.6, ty + 7.4), fm, 0.8)
    if f.get('moss') and not sent:
        ms = c.mat(f['moss'], 2, f.get('moss_first'))
        for dx in (-3.0, 3.4): c.sphere(c.ellipse(cx + lx + dx, ty + 0.2, 2.2, 1.2), ms, cx + lx + dx - 0.6, ty - 0.4, 2.6, 1.6, amb=0.4)
    if side: leg(1.6, stp[0], up[0], False)
    # the head: a small block between the shoulders (on the lintel's middle for the sentinel), a heavy brow, a dark slot, two lit eyes
    hw, hh = P['head']; hx = cx + lx + (1.8 if side else 0.0); hy0 = (ty - 4.6 - hh + 0.6) if sent else (ty - hh + 2.6)
    block(c, hx - hw / 2.0, hy0, hx + hw / 2.0, hy0 + hh, st, top=1.2, side=1.2)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2, f.get('horns_first'))
        for sgn in ((-1, 1) if not side else (1,)): c.face(c.poly([(hx + sgn * 1.4 - 0.8, hy0 + 0.4), (hx + sgn * 2.6, hy0 - 2.6), (hx + sgn * 1.4 + 0.8, hy0 + 0.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('moss') and sent: c.sphere(c.ellipse(hx - 0.6, hy0 + 0.2, 1.8, 0.9), c.mat(f['moss'], 2, f.get('moss_first')), hx - 1, hy0 - 0.2, 2, 1.2, amb=0.4)
    if view != 'back':
        sy = hy0 + hh * 0.55
        c.fill(c.rect(hx - hw / 2.0 + (1.4 if side else 1.0), sy - 0.4, hx + hw / 2.0 - (0.4 if side else 1.0), sy + 1.2), sm, 0.12)       # the dark slot under the brow
        if squint:
            c.put(hx + (0.6 if side else -1.4), sy + 0.4, PAL.col(f['seam'], 1)); c.put(hx + (1.6 if side else 1.0), sy + 0.4, PAL.col(f['seam'], 1))
        else:
            for ex in ((hx + 0.4, hx + 2.2) if side else (hx - 1.6, hx + 1.0)): c.put(ex, sy, ey); c.put(ex, sy + 0.6, ey)
    # the near arm over everything (its own layer: an inner line where it lies over the body)
    layers.append(flat(c)); c, st, sm, gm = new_layer(4)
    if side: arm(1, arms[1], False)
    else: arm(0, arms[0], view == 'back'); arm(1, arms[1], view == 'back')
    layers.append(flat(c))
    return compose(layers)


def golem_frames(f, P, k=1.0):
    Gm = lambda **kw: golem(f, P, k, **kw)
    return [Gm(), Gm(crouch=0.6, arms=(0.05, 0.05)),
            Gm(step=1, arms=(0.12, -0.0)), Gm(step=2, crouch=-0.6), Gm(step=3, arms=(0.0, 0.12)), Gm(step=4, crouch=-0.6),
            Gm(arms=(0.9, 0.9), lean=-0.6, crouch=1.0),
            Gm(arms=(-0.9, -0.9), lean=1.4, crouch=2.0),
            Gm(arms=(0.25, 0.4), lean=-1.0, squint=True),
            Gm(arms=(1.05, 1.05), lean=-1.0, crouch=1.6),
            Gm(arms=(-0.5, -0.4), lean=0.8, crouch=1.0),
            Gm(view='front', step=1), Gm(view='front', step=3), Gm(view='back', step=1), Gm(view='back', step=3)]


SANDGOLEM = dict(kind='golem', hip_y=46.0, torso_h=16.0, torso_w=13.0, leg_w=5.0, arm=(7.4, 6.6), arm_w=3.6, fist=5.6, head=(7.0, 6.4))
SENTINEL = dict(kind='sentinel', hip_y=45.0, torso_h=13.0, torso_w=11.0, leg_w=4.6, arm=(8.0, 7.0), arm_w=3.2, fist=5.0, head=(5.0, 6.0), lintel=21.0)
SANDGOLEM_FORMS = [
    {'name': 'common', 'stone': 'sandstone', 'first': 2, 'seam': 'sandstone', 'seam_first': 1, 'eye': ('magic_teal', 3)},
    {'name': 'Wildmark', 'stone': 'skin_goblin', 'first': 2, 'seam': 'mud', 'seam_first': 2, 'moss': 'leaf', 'moss_first': 3, 'eye': ('magic_teal', 3)},
    {'name': 'Dusk', 'stone': 'obsidian', 'first': 2, 'seam': 'ink', 'seam_first': 1, 'eye': ('petal_blue', 4)},
    {'name': 'Bloom', 'stone': 'cloth_pink', 'first': 2, 'seam': 'cloth_pink', 'seam_first': 1, 'moss': 'leaf', 'moss_first': 3, 'eye': ('magic_green', 3)},
    {'name': 'Gilded', 'stone': 'gold', 'first': 2, 'seam': 'brass', 'seam_first': 1, 'horns': 'marble', 'horns_first': 2, 'eye': ('magic_teal', 4)},
]
SENTINEL_FORMS = [
    {'name': 'common', 'stone': 'stone', 'first': 2, 'seam': 'slate', 'seam_first': 1, 'glow': 'petal_yellow', 'glow_first': 2, 'moss': 'cloth_green', 'moss_first': 2, 'eye': ('petal_yellow', 3)},
    {'name': 'Wildmark', 'stone': 'slate', 'first': 2, 'seam': 'coal', 'seam_first': 1, 'glow': 'magic_green', 'glow_first': 2, 'moss': 'leaf_dark', 'moss_first': 3, 'eye': ('magic_green', 3)},
    {'name': 'Dusk', 'stone': 'obsidian', 'first': 2, 'seam': 'ink', 'seam_first': 1, 'glow': 'magic_violet', 'glow_first': 2, 'moss': 'crystal_violet', 'moss_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Ember', 'stone': 'rust', 'first': 1, 'seam': 'ash', 'seam_first': 1, 'glow': 'fire', 'glow_first': 3, 'moss': 'ember', 'moss_first': 2, 'eye': ('fire', 4)},
    {'name': 'Gilded', 'stone': 'gold', 'first': 2, 'seam': 'brass', 'seam_first': 1, 'glow': 'petal_white', 'glow_first': 2, 'moss': 'leaf', 'moss_first': 3, 'eye': ('petal_white', 3)},
]
SPECIES = {'sandstone_golem': (SANDGOLEM, SANDGOLEM_FORMS, golem_frames), 'stone_sentinel': (SENTINEL, SENTINEL_FORMS, golem_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    BG = {'sandstone_golem': PAL.col('desert', 4), 'stone_sentinel': PAL.col('grass_steppe', 4)}
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=BG[sid], title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=BG[sid], title=sid)
        rep = check_frames(sid, rs); print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', used_box([im for fr in rs for im in fr[:6]]))
        for r in rep:
            if not r['pass']: print(report_line(r))
