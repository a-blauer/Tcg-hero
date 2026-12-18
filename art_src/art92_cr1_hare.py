# 0.92.0 (cr1): the Greenlands' hares, 32 px frames: the Meadow Hopper (Greenmeadow) and the Leaf Hare (Emberleaf Vale).
# A compact body with an arched back, highest over the hips; hind legs much longer and heavier than the fore: a big round thigh and a
# long foot that lies flat on the ground; short straight forelegs under the chest; a round head with a blunt muzzle and the eye on the
# SIDE of the head; two long upright ears, longer than the head, rooted close together on the crown, pale inside; a short white tuft of a
# tail; pale belly and chin. The Leaf Hare's ears are pointed LEAVES (golden inside, a dark midrib) and a fallen leaf rides on its back.
# It goes by hops: crouch, push off, fly, land (frames 2-5). Its attack is a lunge with the forepaws up.
from art92_cr1_rig import *

S = 32; G = 29


def side(f, P, k=1.0, body=(0, 0), tilt=0.0, crouch=0, hind='sit', fore='down', head=(0, 0), ears=0.0, squint=False, mouth=False):
    """tilt: the body pitched nose-up (+) or down (-); hind: 'sit' (folded under), 'push' (thrown back), 'tuck' (drawn up forward);
    fore: 'down', 'reach' (forward, off the ground), 'up' (raised to box); ears: how far they lie back (0 upright, 1 flat)."""
    bx, by = body[0], body[1] + crouch
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); bl0 = c0.mat(f['belly'], 2)
    layers = []
    hx_, hy_ = 12.0 + bx, 22.5 + by - tilt * 0.8                     # the haunch
    cx_, cy_ = 18.0 + bx, 23.0 + by - tilt * 2.0                     # the chest
    # 1. far ear and far legs
    ear_root = (20.4 + bx + head[0], 15.6 + by + head[1] - tilt * 2.6)
    def ear(c, mat, inner, root, back, far):
        L = P['ear_len']; ang = math.radians(-100 - 58 * back - (10 if far else 0))
        tip = (root[0] + math.cos(ang) * L, root[1] + math.sin(ang) * L); mid = ((root[0] + tip[0]) / 2.0, (root[1] + tip[1]) / 2.0)
        nx, ny = -math.sin(ang), math.cos(ang); w = P['ear_w']
        if P.get('leaf_ears'):
            pts = [(root[0] - nx * w * 0.5, root[1] - ny * w * 0.5), (mid[0] - nx * w * 1.15, mid[1] - ny * w * 1.15), tip, (mid[0] + nx * w * 1.15, mid[1] + ny * w * 1.15), (root[0] + nx * w * 0.5, root[1] + ny * w * 0.5)]
        else:
            pts = [(root[0] - nx * w * 0.6, root[1] - ny * w * 0.6), (mid[0] - nx * w, mid[1] - ny * w), (tip[0] - nx * w * 0.5, tip[1] - ny * w * 0.5), tip, (tip[0] + nx * w * 0.5, tip[1] + ny * w * 0.5), (mid[0] + nx * w, mid[1] + ny * w), (root[0] + nx * w * 0.6, root[1] + ny * w * 0.6)]
        m = c.poly(pts); c.face(m, mat, (-0.4, -0.6, 0.6), amb=0.3 - (0.16 if far else 0))
        if not far and inner is not None and back < 0.5:
            im_ = m & c.poly([(root[0] + nx * 0.1, root[1]), (mid[0] + nx * w * 0.35, mid[1] + ny * w * 0.35), (tip[0] + (mid[0] - tip[0]) * 0.2, tip[1] + (mid[1] - tip[1]) * 0.2), (mid[0] - nx * w * 0.1, mid[1])])
            c.fill(im_, inner, 0.6)
        return m, tip
    fear = c0.mat(f['body'], 2, f.get('first'))
    ear(c0, fear, None, (ear_root[0] - 1.2, ear_root[1] + 0.2), ears, True)
    # far forelegs and far hind foot
    def fore_leg(c, mat, x, far):
        top_ = (x, cy_ + 1.5)
        foot = {'down': (x + 0.4, G), 'reach': (x + 3.0, G - 3 - tilt), 'up': (x + 2.2, cy_ - 1.0)}[fore]
        m = limb(c, [top_, foot], [P['fore_w'] + 0.3, P['fore_w']], mat, far=far)
        return m
    def hind_leg(c, mat, x, far):
        if hind == 'sit':
            thigh = (x, hy_ + 1.4); heel = (x - 2.6, G - 1.6); toe = (x + 3.6, G - 1.0)      # the 2 px foot lies on row G (its width runs down from the line)
        elif hind == 'push':
            thigh = (x, hy_ + 1.2); heel = (x - 4.8, G - 3.0 - tilt * 0.4); toe = (x - 8.0, G - 1.0 - tilt * 0.2)
        else:  # tuck
            thigh = (x, hy_ + 1.0); heel = (x - 1.0, hy_ + 4.2); toe = (x + 4.2, hy_ + 5.0)
        foot = limb(c, [heel, toe], [P['foot_w'], P['foot_w']], mat, far=far)
        leg = limb(c, [thigh, heel], [P['foot_w'] + 0.8, P['foot_w']], mat, far=far)
        return foot | leg
    hind_leg(c0, bd0, hx_ - 1.0, True); fore_leg(c0, bd0, cx_ - 1.4, True)
    layers.append(flat(c0))
    # 2. body, near legs, head
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2)
    tl = c.mat(f['tail'], 2, ramp_len(f['tail']) - 3)
    c.sphere(c.ellipse(hx_ - 4.8, hy_ - 1.6 - tilt * 0.4, 1.9, 1.8), tl, hx_ - 5.2, hy_ - 2.4, 2.2, 2.2, amb=0.4)   # the tail tuft, under the body's edge
    body = c.ellipse(hx_, hy_, P['haunch'][0], P['haunch'][1]) | c.ellipse(cx_, cy_, P['chest'][0], P['chest'][1]) | \
           c.poly([(hx_ - 1, hy_ - P['haunch'][1] + 0.4), (cx_, cy_ - P['chest'][1] + 0.2), (cx_ + 1, cy_ + P['chest'][1] - 0.6), (hx_, hy_ + P['haunch'][1] - 0.4)])
    c.sphere(body, bd, hx_ + 1, hy_ - 3.5, 8.5, 6.5)
    c.sphere(c.ellipse(cx_ + 0.6, cy_ + 2.2, P['chest'][0] - 0.6, 2.0) & body, bl, cx_, cy_ + 1, 4, 3, amb=0.5)
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 1, 1)
        for dx_ in (-3.0, -0.6, 1.8): c.fill(c.poly([(hx_ + dx_, hy_ - P['haunch'][1] + 0.4), (hx_ + dx_ + 1.4, hy_ - P['haunch'][1] + 0.6), (hx_ + dx_ + 0.6, hy_ - 1.0)]) & body, st_, 0.4)
    hind_leg(c, bd, hx_ + 0.6, False)
    c.sphere(c.ellipse(hx_ + 0.4, hy_ + 0.6, P['thigh'][0], P['thigh'][1]) & ~c.rect(0, G, S, S), bd, hx_ - 0.8, hy_ - 1.4, P['thigh'][0] + 1.2, P['thigh'][1] + 1.2)   # the big round thigh
    if f.get('socks'):
        sk = c.mat(f['socks'], 2); c.fill((c.m == bd) & c.rect(0, G - 1, S, S + 1), sk, 0.45)
    fore_leg(c, bd, cx_ + 0.8, False)
    # the head
    hx, hy = 21.6 + bx + head[0], 17.6 + by + head[1] - tilt * 2.6
    hm = c.ellipse(hx, hy, P['head'][0], P['head'][1]); c.sphere(hm, bd, hx - 1, hy - 1.2, P['head'][0] + 0.8, P['head'][1] + 0.8)
    mz = c.ellipse(hx + P['head'][0] - 0.6, hy + 0.8, 1.9, 1.6); c.sphere(mz, bd, hx + 1, hy, 3, 2.5, amb=0.35)
    c.fill(c.ellipse(hx + 1.6, hy + 1.8, 2.2, 1.0) & (hm | mz), bl, 0.6)                                             # pale chin
    c.put(hx + P['head'][0] + 0.9, hy + 0.4, PAL.col(*f['nose']))
    if mouth: c.put(hx + P['head'][0] + 0.4, hy + 1.6, PAL.col('berry', 1))
    if squint: c.put(hx + 0.2, hy - 0.4, PAL.col('ink', 1)); c.put(hx + 1.2, hy - 0.4, PAL.col('ink', 1))
    else: c.put(hx + 0.8, hy - 1.0, PAL.col(*f['eye'])); c.put(hx + 0.8, hy, PAL.col(*f['eye']))
    inner = c.mat(f['ear_in'], 2) if f.get('ear_in') else None
    em, tip = ear(c, bd, inner, ear_root, ears, False)
    if P.get('leaf_ears'):                                                      # the leaf's midrib
        c.thin_line([ear_root, tip], PAL.col(f['dark'], 1))
    if f.get('leaf'):                                                           # a fallen leaf on its back
        lv = c.mat(f['leaf'], 2); lx, ly = hx_ + 1.4, hy_ - P['haunch'][1] - 0.2
        c.sphere(c.poly([(lx - 2.6, ly + 0.8), (lx - 0.4, ly - 1.6), (lx + 2.4, ly - 0.6), (lx + 0.6, ly + 1.2)]), lv, lx - 1, ly - 1, 3, 2, amb=0.35)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-2.4, 2.6), (0.6, 3.2)):
                xx = hx_ + dx_; yy = hy_ - P['haunch'][1] + 1.0
                c.face(c.poly([(xx - 1.2, yy), (xx, yy - h_), (xx + 1.3, yy)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx + 0.6, hy - P['head'][1] + 0.8), (hx + 1.6, hy - P['head'][1] - 1.8), (hx + 2.0, hy - P['head'][1] + 1.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    return compose(layers)


def front(f, P, k=1.0, step=0, back_view=False):
    c = SC(S, k, 5 if back_view else 4); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); dk = c.mat(f['dark'], 2)
    tl = c.mat(f['tail'], 2, ramp_len(f['tail']) - 3)
    mid = 16; up = step % 2
    for sgn in (-1, 1):                                                        # the big hind feet out at the sides
        fx = mid + sgn * 4.4
        limb(c, [(fx, G - 1.2 - (up if sgn > 0 else 0) * 0.0), (fx + (0.0), G)], [2.4, 2.4], bd, far=True)
    c.sphere(c.ellipse(mid, 23.2 + up * 0.5, 5.4, 5.4), bd, mid - 1.8, 21, 6.5, 6.5)                           # the round body
    if back_view:
        c.sphere(c.ellipse(mid, 25.4, 1.9, 1.8), tl, mid - 0.5, 24.6, 2.4, 2.4, amb=0.45)                       # the white tuft
    else:
        c.sphere(c.ellipse(mid, 24.4, 3.0, 3.8), bl, mid - 0.6, 23, 4, 4.5, amb=0.5)
        for sgn in (-1, 1): limb(c, [(mid + sgn * 1.8, 25.5), (mid + sgn * 1.9, G - (1 if (sgn > 0) == bool(up) else 0))], [1.6, 1.6], bd)   # short forelegs
    hy = 15.6 + up * 0.5
    c.sphere(c.ellipse(mid, hy, 4.0, 3.5), bd, mid - 1.4, hy - 1.4, 4.8, 4.2)
    inner = c.mat(f['ear_in'], 2) if f.get('ear_in') else None
    for sgn in (-1, 1):                                                        # two long ears, close together on the crown
        r0 = (mid + sgn * 1.4, hy - 2.6); tipx = mid + sgn * (2.6 + 0.6 * up); tipy = hy - 3.0 - P['ear_len']
        w = P['ear_w']
        if P.get('leaf_ears'): pts = [(r0[0] - w * 0.6, r0[1]), (r0[0] + sgn * 0.4 - w * 1.1, (r0[1] + tipy) / 2.0), (tipx, tipy), (r0[0] + sgn * 0.4 + w * 1.1, (r0[1] + tipy) / 2.0), (r0[0] + w * 0.6, r0[1])]
        else: pts = [(r0[0] - w * 0.7, r0[1]), (r0[0] - w, (r0[1] + tipy) / 2.0), (tipx - w * 0.5, tipy + 0.6), (tipx, tipy), (tipx + w * 0.5, tipy + 0.6), (r0[0] + w, (r0[1] + tipy) / 2.0), (r0[0] + w * 0.7, r0[1])]
        em = c.poly(pts); c.face(em, bd, (-0.3 * sgn, -0.6, 0.7), amb=0.32)
        if not back_view and inner is not None: c.fill(em & c.poly([(r0[0] - 0.3, r0[1]), (r0[0] + 0.5, r0[1]), (tipx + 0.2, tipy + 1.4), (tipx - 0.4, tipy + 1.4)]), inner, 0.6)
        if P.get('leaf_ears'): c.thin_line([(r0[0], r0[1] + 0.4), (tipx, tipy + 0.4)], PAL.col(f['dark'], 1))
    if not back_view:
        c.fill(c.ellipse(mid, hy + 1.8, 2.0, 1.2), bl, 0.6)
        c.put(mid - 1, hy + 1.0, PAL.col(*f['nose'])); c.put(mid, hy + 1.0, PAL.col(*f['nose']))
        for sgn in (-1, 1): c.put(mid + sgn * 2.6 - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye'])); c.put(mid + sgn * 2.6 - (1 if sgn < 0 else 0), hy + 0.4, PAL.col(*f['eye']))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for sgn in (-1, 1): c.face(c.poly([(mid + sgn * 3.0 - 0.8, hy - 2.0), (mid + sgn * 3.6, hy - 4.4), (mid + sgn * 3.0 + 0.8, hy - 2.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if back_view and f.get('leaf'):
        lv = c.mat(f['leaf'], 2); c.sphere(c.poly([(mid - 2.6, 20.4), (mid - 0.4, 18.4), (mid + 2.4, 19.2), (mid + 0.6, 21.0)]), lv, mid - 1, 19, 3, 2, amb=0.35)
    return finish(c)


def frames(f, P, k=1.0):
    S_ = lambda **kw: side(f, P, k, **kw)
    return [
        S_(),                                                                     # 0 sitting up, alert
        S_(head=(0, 1), ears=0.15),                                               # 1 the head dips, the ears tip back
        S_(crouch=1, tilt=-0.2, hind='sit', fore='down', ears=0.25),              # 2 hop: crouch
        S_(body=(1, -2), tilt=0.5, hind='push', fore='reach', ears=0.45),         # 3 push off, stretched out
        S_(body=(2, -3), tilt=0.0, hind='tuck', fore='reach', ears=0.55),         # 4 in the air, legs gathered
        S_(body=(1, -1), tilt=-0.4, hind='tuck', fore='down', ears=0.35),         # 5 landing on the forepaws
        S_(body=(-1, 0), crouch=2, tilt=-0.3, head=(0, 1), ears=0.7),             # 6 wind-up: low, ears back
        S_(body=(2, -2), tilt=0.7, hind='push', fore='up', mouth=True, ears=0.4), # 7 strike: springs up, forepaws out
        S_(body=(-2, 0), tilt=0.2, head=(-1, 0), squint=True, ears=0.9),          # 8 hurt
        S_(body=(-2, 0), crouch=3, tilt=-0.4, head=(0, 1), ears=0.9),             # 9 deep wind-up
        S_(body=(1, -1), tilt=0.2, hind='push', fore='down', ears=0.3),           # 10 follow-through
        front(f, P, k, 0), front(f, P, k, 1), front(f, P, k, 0, True), front(f, P, k, 1, True),
    ]


HOPPER = dict(ear_len=8.2, ear_w=1.25, haunch=(5.4, 4.8), chest=(3.6, 3.8), thigh=(3.4, 3.6), fore_w=1.6, foot_w=1.8, head=(3.4, 3.1))
LEAFH = dict(ear_len=8.0, ear_w=1.5, leaf_ears=True, haunch=(5.4, 4.8), chest=(3.6, 3.8), thigh=(3.4, 3.6), fore_w=1.6, foot_w=1.8, head=(3.4, 3.1))

HOPPER_FORMS = [
    {'name': 'common', 'body': 'wood_light', 'first': 1, 'belly': 'fur_cream', 'dark': 'wood', 'tail': 'petal_white', 'ear_in': 'cloth_pink', 'nose': ('cloth_pink', 2), 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'clay', 'first': 2, 'belly': 'fur_cream', 'dark': 'clay', 'tail': 'petal_white', 'ear_in': 'cloth_pink', 'nose': ('cloth_pink', 2), 'eye': ('ink', 0), 'stripes': 'clay', 'socks': 'cloth_brown'},
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'dark': 'stone', 'tail': 'petal_white', 'ear_in': 'cloth_pink', 'nose': ('cloth_pink', 2), 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'leaf_red', 'first': 1, 'belly': 'cloth_orange', 'dark': 'ember', 'tail': 'fire', 'ear_in': 'fire', 'nose': ('ember', 1), 'eye': ('petal_yellow', 3), 'spikes': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'dark': 'brass', 'tail': 'salt', 'ear_in': 'petal_white', 'nose': ('brass', 1), 'eye': ('ink', 0), 'horns': 'marble'},
]
LEAFH_FORMS = [
    {'name': 'common', 'body': 'fur_fox', 'first': 2, 'belly': 'fur_cream', 'dark': 'bark', 'tail': 'fur_cream', 'ear_in': 'leaf_gold', 'nose': ('cloth_pink', 1), 'eye': ('ink', 0), 'leaf': 'leaf_gold'},
    {'name': 'Wildmark', 'body': 'leaf_red', 'first': 1, 'belly': 'fur_cream', 'dark': 'bark', 'tail': 'fur_cream', 'ear_in': 'leaf_autumn', 'nose': ('cloth_pink', 1), 'eye': ('ink', 0), 'leaf': 'leaf_autumn', 'stripes': 'barrens'},
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'dark': 'stone', 'tail': 'petal_white', 'ear_in': 'leaf_blossom', 'nose': ('cloth_pink', 2), 'eye': ('petal_red', 1), 'leaf': 'leaf_blossom'},
    {'name': 'Frost', 'body': 'ice', 'belly': 'snow', 'dark': 'slate', 'tail': 'snow', 'ear_in': 'crystal_blue', 'nose': ('cloth_navy', 2), 'eye': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'dark': 'brass', 'tail': 'salt', 'ear_in': 'petal_white', 'nose': ('brass', 1), 'eye': ('ink', 0), 'leaf': 'petal_white', 'horns': 'marble'},
]
SPECIES = {'meadow_hopper': (HOPPER, HOPPER_FORMS), 'leaf_hare': (LEAFH, LEAFH_FORMS)}


def rows(sid, k=1.0):
    P_, forms = SPECIES[sid]; return [frames(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4, cols=8, bg=PAL.col('grass_meadow', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4, cols=5, bg=PAL.col('grass_meadow', 4), title=sid)
        rep = check_frames(sid, rs); b = used_box([im for fr in rs for im in fr[:6]])
        print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', b, 'field k', field_k(b))
        for r in rep:
            if not r['pass']: print(report_line(r))
