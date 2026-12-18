# 0.92.0 (cr1): the Greenlands' birds: the Bramble Hen (Greenmeadow, 32 px), the Hollow Owl (Thornwood, 48 px), the Russet Owl
# (Emberleaf Vale, 48 px) and the Murder Crow (the vale's enemy crow, 32 px).
# HEN: a plump body, deep in the breast, the back rising to a fan of tail feathers held up at the rear; a small head on a short upright
#   neck; a red comb of three points along the top of the head and a red wattle under a short pointed beak; wings folded flat; TWO yellow
#   legs under the middle of the body, three toes forward. OWL: upright and barrel-bodied, a very large round head and no neck; a flat
#   pale facial disc with two big round eyes side by side, both facing forward, and a small hooked beak between and below them; two ear
#   tufts set wide; wings folded down the sides nearly to the short tail; TWO short feathered legs with curved talons; a pale barred breast.
#   Seen side on it is drawn three-quarters, the face turned toward us, as owls are. CROW: a sleek black body held at a slant, head low; a
#   heavy straight beak as long as the head, gold at the base; a red eye; shaggy throat; wings folded along the back, the tips crossing over
#   a long wedge of a tail; TWO black legs.
from art92_cr1_rig import *


# ------------------------------------------------------------------ hen
def hen_side(f, k=1.0, body=(0, 0), head=(0, 0), step=0, peck=0, puff=0, squint=False, mouth=False, wings=0):
    S = 32; G = 29; bx, by = body
    c0 = SC(S, k, 2); lg0 = c0.mat(f['leg'], 2); layers = []
    cx, cy = 15.0 + bx, 22.0 + by
    def legs(c, lg, far):
        x = cx + (0.2 if far else 1.6); sw = (1.6 if step == 1 else (-1.6 if step == 2 else 0)) * (-1 if far else 1)
        top_ = (x, cy + 3.6); foot = (x + sw, G - (1 if (step == 1 and not far) or (step == 2 and far) else 0))
        for (a, b) in ((top_, foot),): c.thin_line([a, b], PAL.col(f['leg'], 0 if far else 1))
        c.thin_line([(foot[0] - 1.0, foot[1]), (foot[0] + 2.2, foot[1])], PAL.col(f['leg'], 0 if far else 1))     # three toes forward
    legs(c0, lg0, True); layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); wg = c.mat(f['wing'], 2, f.get('wing_first'))
    cm = c.mat(f['comb'], 2); bk = c.mat(f['beak'], 2)
    # the tail fan, up at the rear
    tf = c.poly([(cx - 4.0, cy - 1.0), (cx - 8.6, cy - 7.6 - puff), (cx - 6.6, cy - 8.6 - puff), (cx - 4.4, cy - 6.6), (cx - 2.6, cy - 2.0)])
    c.sphere(tf, wg, cx - 6.5, cy - 7, 4, 5, amb=0.3)
    body_m = c.ellipse(cx, cy, 5.8 + puff * 0.4, 4.6 + puff * 0.4) | c.ellipse(cx + 3.0, cy + 0.6, 3.6, 4.0)
    c.sphere(body_m, bd, cx - 1, cy - 2.5, 7, 6)
    c.sphere(c.ellipse(cx + 3.2, cy + 1.6, 2.8, 3.0) & body_m, bl, cx + 2.5, cy + 0.5, 3.4, 3.6, amb=0.45)        # the pale breast
    wm = c.ellipse(cx - 1.0, cy - 0.4 - wings, 4.2, 2.8 + wings * 0.5); c.sphere(wm, wg, cx - 2, cy - 2 - wings, 4.6, 3.4, amb=0.25)   # the folded wing
    if f.get('spots'):
        sp_ = c.mat(f['spots'], 1, 1)
        for (dx_, dy_) in ((-2.4, -0.6), (0.2, 0.2), (-1.0, 1.4)): c.fill(c.ellipse(cx + dx_, cy + dy_ - wings, 0.9, 0.6) & wm, sp_, 0.4)
    # neck and head
    hx, hy = cx + 4.6 + head[0] + peck * 2, cy - 5.8 + head[1] + peck * 3
    c.sphere(c.poly([(cx + 1.6, cy - 2.6), (hx - 1.6, hy + 0.4), (hx + 1.4, hy + 1.4), (cx + 5.4, cy - 0.6)]), bd, hx - 1, hy, 3, 4)
    c.sphere(c.ellipse(hx, hy, 2.4, 2.2), bd, hx - 0.8, hy - 1, 2.8, 2.6)
    for i, dx_ in enumerate((-1.6, -0.4, 0.8)):                                     # the comb: three points front to back
        c.sphere(c.ellipse(hx + dx_, hy - 2.4 - (0.4 if i == 1 else 0), 0.9, 1.1), cm, hx + dx_ - 0.3, hy - 2.8, 1.2, 1.2, amb=0.4)
    c.sphere(c.ellipse(hx + 1.6, hy + 2.0, 0.8, 1.0), cm, hx + 1.4, hy + 1.6, 1.2, 1.2, amb=0.4)                 # the wattle
    bm = c.poly([(hx + 1.8, hy - 0.8), (hx + 4.0 + (0.4 if mouth else 0), hy + 0.0), (hx + 1.8, hy + 0.8 + (0.8 if mouth else 0))]); c.face(bm, bk, (0.2, -0.5, 0.8), amb=0.45)
    if squint: c.put(hx + 0.4, hy - 0.2, PAL.col('ink', 1)); c.put(hx + 1.2, hy - 0.2, PAL.col('ink', 1))
    else: c.put(hx + 0.6, hy - 0.4, PAL.col(*f['eye']))
    for dec in ('crystals', 'spikes'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-2.6, 2.4), (0.0, 2.8)): c.face(c.poly([(cx + dx_ - 1.1, cy - 3.4), (cx + dx_, cy - 3.4 - h_), (cx + dx_ + 1.2, cy - 3.4)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    legs(c, None, False)
    layers.append(flat(c))
    return compose(layers)


def hen_front(f, k=1.0, step=0, back_view=False):
    S = 32; G = 29; c = SC(S, k, 5 if back_view else 4)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); wg = c.mat(f['wing'], 2, f.get('wing_first'))
    cm = c.mat(f['comb'], 2); bk = c.mat(f['beak'], 2); mid = 16
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == bool(step % 2) else 0
        c.thin_line([(mid + sgn * 1.6, 24.0), (mid + sgn * 1.6, G - up)], PAL.col(f['leg'], 1))
        c.thin_line([(mid + sgn * 1.6 - 1.0, G - up), (mid + sgn * 1.6 + 1.0, G - up)], PAL.col(f['leg'], 1))
    if back_view:
        c.sphere(c.poly([(mid - 3.4, 20), (mid - 2.4, 12.0), (mid + 2.4, 12.0), (mid + 3.4, 20)]), wg, mid - 1, 15, 4, 5, amb=0.3)   # the tail fan, toward us
    body_m = c.ellipse(mid, 21.0, 5.2, 4.6); c.sphere(body_m, bd, mid - 1.5, 19, 6, 5.5)
    for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 4.2, 21.0, 1.8, 3.4), wg, mid + sgn * 4.2 - 0.5, 20, 2.4, 3.8, amb=0.25)    # wings at the sides
    if not back_view: c.sphere(c.ellipse(mid, 22.2, 3.0, 3.2), bl, mid - 0.6, 21, 3.4, 3.6, amb=0.45)
    hy = 14.6
    c.sphere(c.ellipse(mid, hy, 2.6, 2.4), bd, mid - 0.8, hy - 1, 3, 2.8)
    for i, dy_ in enumerate((-2.8, -3.6, -2.8)): c.sphere(c.ellipse(mid - 0.5 + (i - 1) * 0.0, hy + dy_ + (0 if i != 1 else 0), 0.9, 1.0), cm, mid - 0.8, hy - 3.4, 1.2, 1.2, amb=0.4)
    if not back_view:
        c.face(c.poly([(mid - 1.0, hy + 0.6), (mid + 1.0, hy + 0.6), (mid, hy + 2.6)]), bk, (0, 0.2, 1), amb=0.5)
        c.sphere(c.ellipse(mid - 0.5, hy + 2.8, 0.9, 0.9), cm, mid - 0.8, hy + 2.4, 1.2, 1.2, amb=0.4)
        for sgn in (-1, 1): c.put(mid + sgn * 1.8 - (1 if sgn < 0 else 0), hy - 0.4, PAL.col(*f['eye']))
    return finish(c)


def hen_frames(f, k=1.0):
    S_ = lambda **kw: hen_side(f, k, **kw)
    return [S_(), S_(head=(0, 1), peck=0.4),
            S_(step=1, head=(1, 0)), S_(body=(0, -1), step=0, head=(0, -1)), S_(step=2, head=(1, 0)), S_(body=(0, -1), step=0, head=(0, -1)),
            S_(body=(-1, 0), head=(-2, -1), puff=1.0, wings=0.6),                  # 6 wind-up: draws back, feathers up
            S_(body=(1, 0), peck=1.0, mouth=True),                                   # 7 strike: the peck
            S_(body=(-1, 0), head=(-1, -1), squint=True, puff=1.4, wings=1.0),       # 8 hurt: ruffled
            S_(body=(-2, 1), head=(-2, 0), puff=1.4, wings=1.2),                     # 9 deep wind-up: wings half open
            S_(body=(1, 0), peck=0.5),                                               # 10 follow-through
            hen_front(f, k, 0), hen_front(f, k, 1), hen_front(f, k, 0, True), hen_front(f, k, 1, True)]


# ------------------------------------------------------------------ owls
def owl_side(f, P, k=1.0, body=(0, 0), lean=0.0, step=0, wings=0.0, squint=False, mouth=False, crouch=0, tufts_back=0.0):
    """Three-quarters, facing right. wings: 0 folded, 1 half open, 2 spread wide (the swoop)."""
    S = 48; G = 45; bx, by = body[0], body[1] + crouch; U = dict(D=48, u=P['u'])
    cx, cy = 23.5 + bx + lean * 2, 35.0 + by; layers = []
    c0 = SC(S, k, 2, **U); wg0 = c0.mat(f['wing'], 2, f.get('wing_first'))
    def wing(c, wg, sgn, far):
        if wings < 0.5:
            return
        sp = wings
        root = (cx + sgn * 2.2, cy - 3.6)
        tip = (cx + sgn * (6.0 + 3.6 * sp), cy - 3.4 - 5.0 * (sp - 0.5))
        m = c.poly([root, (root[0] + sgn * 2.4, root[1] - 2.6 * sp), tip, (tip[0] - sgn * 1.0, tip[1] + 2.6), (cx + sgn * 4.4, cy + 2.0), (cx + sgn * 1.6, cy + 1.0)])
        c.sphere(m, wg, root[0], root[1] - 1, 8, 5, amb=0.3, base=-(0.16 if far else 0))
        for i in range(3):                                                             # the long flight feathers along the trailing edge
            t_ = 0.3 + 0.25 * i; ex = root[0] + (tip[0] - root[0]) * t_; ey = root[1] + (tip[1] - root[1]) * t_ + 3.2
            c.fill(c.ellipse(ex, ey, 1.3, 1.0) & m, wg, 0.25 - (0.16 if far else 0))
    wing(c0, wg0, -1, True); layers.append(flat(c0))
    c = SC(S, k, 3, **U); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); wg = c.mat(f['wing'], 2, f.get('wing_first'))
    dk = c.mat(f['dark'], 2); bk = c.mat(f['beak'], 2); ft = c.mat(f['feet'], 2)
    # feet first: two short feathered legs, talons
    for i, sgn in enumerate((-1, 1)):
        up = 1 if (step == 1 and sgn > 0) or (step == 2 and sgn < 0) else 0
        lx = cx + sgn * 2.0
        c.sphere(c.ellipse(lx, G - 1.6 - up, 1.6, 1.6), bl, lx - 0.4, G - 2.2 - up, 2, 2, amb=0.35)
        for d in (-1, 0, 1): c.put(lx + d + 0.6, G - up, PAL.col(f['feet'], 1))
    c.sphere(c.poly([(cx - 3.4, cy + 6.5), (cx - 6.6, cy + 9.4), (cx - 4.0, cy + 9.6), (cx - 1.4, cy + 7.0)]), wg, cx - 4, cy + 8, 3, 2, amb=0.3)     # the short tail
    body_m = c.ellipse(cx, cy + 1.6, 5.2, 6.8); c.sphere(body_m, bd, cx - 1.8, cy - 1, 6, 7.5)
    c.sphere(c.ellipse(cx + 1.4, cy + 2.6, 3.4, 5.0) & body_m, bl, cx + 0.8, cy + 1.5, 4, 5.5, amb=0.5)               # the pale breast, turned to us
    if wings < 0.5:                                                                     # the folded near wing down the side
        wm = c.poly([(cx - 4.8, cy - 3.0), (cx - 1.2, cy - 2.6), (cx - 0.6, cy + 5.4), (cx - 4.0, cy + 7.6), (cx - 5.6, cy + 4.0)])
        c.sphere(wm, wg, cx - 4, cy - 1, 4, 6, amb=0.3)
        if f.get('spots'):
            sp_ = c.mat(f['spots'], 1, f.get('spots_first', ramp_len(f['spots']) - 2))
            for (dx_, dy_) in ((-3.2, -0.6), (-2.0, 1.8), (-3.4, 3.6)): c.fill(c.ellipse(cx + dx_, cy + dy_, 0.8, 0.6) & wm, sp_, 0.6)
    else:
        wing(c, wg, 1, False)
    # the big round head with its facial disc, turned three-quarters to us
    hx, hy = cx + 0.8 + lean * 1.5, cy - 8.6 + lean * 0.5
    hm = c.ellipse(hx, hy, P['head'][0], P['head'][1]); c.sphere(hm, bd, hx - 1.4, hy - 1.6, P['head'][0] + 1, P['head'][1] + 1)
    for sgn, tl in ((-1, 0.18), (1, 0.0)):                                              # the ear tufts, set wide, leaning out
        tx0 = hx + sgn * (P['head'][0] - 1.6) + 0.6
        tm = c.poly([(tx0 - 1.2, hy - P['head'][1] + 1.6), (tx0 + sgn * 1.6 - tufts_back * 2.4, hy - P['head'][1] - P['tuft'] + tufts_back * 2.4), (tx0 + 1.0, hy - P['head'][1] + 1.2)])
        c.face(tm, wg, (-0.3, -0.6, 0.7), amb=0.32 - tl)
    disc = c.ellipse(hx + 1.2, hy + 0.6, P['head'][0] - 1.4, P['head'][1] - 1.2)
    c.sphere(disc, bl, hx + 0.8, hy, P['head'][0] - 0.6, P['head'][1] - 0.8, amb=0.5)
    c.fill(c.ellipse(hx + 1.2, hy - 0.6, 0.9, 3.0) & disc, bd, 0.55)                     # the ridge between the eyes
    for sgn, ex in ((-1, hx - 1.4), (1, hx + 3.4)):                                       # both eyes face forward
        if squint:
            c.put(ex - 1, hy + 0.2, PAL.col('ink', 1)); c.put(ex, hy + 0.2, PAL.col('ink', 1)); c.put(ex + 1, hy + 0.2, PAL.col('ink', 1))
        else:
            c.fill(c.ellipse(ex + 0.5, hy + 0.2, 1.5, 1.5), c.mat(f['eye'][0], 1, f['eye'][1]), 0.6)
            c.put(ex + (0.6 if sgn > 0 else 0.2), hy + 0.0, PAL.col('ink', 1)); c.put(ex + (0.6 if sgn > 0 else 0.2), hy + 1.0, PAL.col('ink', 1))
    c.face(c.poly([(hx + 0.8, hy + 1.6), (hx + 2.4, hy + 1.6), (hx + 1.6, hy + 3.6 + (0.6 if mouth else 0))]), bk, (0, 0.2, 1), amb=0.45)
    for dec in ('crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for (dx_, h_) in ((-2.8, 2.6), (0.0, 3.2), (2.8, 2.6)): c.face(c.poly([(hx + dx_ - 1.1, hy - P['head'][1] + 0.6), (hx + dx_, hy - P['head'][1] - h_), (hx + dx_ + 1.2, hy - P['head'][1] + 0.6)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for (dx_, dy_) in ((-3.6, -4.4), (-1.6, -5.4)): c.sphere(c.ellipse(cx + dx_, cy + dy_ + 2, 1.8, 1.2), ms, cx + dx_ - 0.5, cy + dy_ + 1.5, 2.2, 1.6, amb=0.25)
    layers.append(flat(c))
    return compose(layers)


def owl_front(f, P, k=1.0, step=0, back_view=False):
    S = 48; G = 45; c = SC(S, k, 5 if back_view else 4, D=48, u=P['u'])
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first')); wg = c.mat(f['wing'], 2, f.get('wing_first')); bk = c.mat(f['beak'], 2)
    mid = 24; cy = 35.0 + (step % 2) * 0.5
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == bool(step % 2) else 0
        c.sphere(c.ellipse(mid + sgn * 2.2, G - 1.6 - up, 1.6, 1.6), bl, mid + sgn * 2.2 - 0.4, G - 2.2 - up, 2, 2, amb=0.35)
        for d in (-1, 0, 1): c.put(mid + sgn * 2.2 + d, G - up, PAL.col(f['feet'], 1))
    body_m = c.ellipse(mid, cy + 1.6, 5.6, 6.8); c.sphere(body_m, bd, mid - 2, cy - 1, 6.5, 7.5)
    if back_view:
        c.sphere(c.poly([(mid - 2.0, cy + 6.0), (mid + 2.0, cy + 6.0), (mid + 1.2, cy + 9.2), (mid - 1.2, cy + 9.2)]), wg, mid, cy + 7, 3, 2, amb=0.3)
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 2.6, cy + 1.8, 3.0, 5.8) & body_m, wg, mid + sgn * 2.6 - 0.8, cy, 3.4, 6, amb=0.3)
    else:
        c.sphere(c.ellipse(mid, cy + 2.6, 3.6, 5.2) & body_m, bl, mid - 0.6, cy + 1.5, 4, 5.5, amb=0.5)
        for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 4.8, cy + 1.8, 1.8, 5.4), wg, mid + sgn * 4.8 - 0.5, cy, 2.4, 6, amb=0.28)
    hy = cy - 8.6
    hm = c.ellipse(mid, hy, P['head'][0] + 0.4, P['head'][1]); c.sphere(hm, bd, mid - 1.6, hy - 1.6, P['head'][0] + 1.2, P['head'][1] + 1)
    for sgn in (-1, 1):
        tx0 = mid + sgn * (P['head'][0] - 1.4)
        tm = c.poly([(tx0 - 1.2, hy - P['head'][1] + 1.6), (tx0 + sgn * 1.6, hy - P['head'][1] - P['tuft']), (tx0 + 1.2, hy - P['head'][1] + 1.6)]); c.face(tm, wg, (-0.3 * sgn, -0.6, 0.7), amb=0.3)
    if not back_view:
        for sgn in (-1, 1):
            disc = c.ellipse(mid + sgn * 2.4, hy + 0.4, 2.8, 2.8); c.sphere(disc, bl, mid + sgn * 2.4 - 0.5, hy, 3, 3, amb=0.5)
        for sgn in (-1, 1):
            ex = mid + sgn * 2.4
            c.fill(c.ellipse(ex, hy + 0.2, 1.5, 1.5), c.mat(f['eye'][0], 1, f['eye'][1]), 0.6)
            c.put(ex - (1 if sgn < 0 else 0), hy, PAL.col('ink', 1)); c.put(ex - (1 if sgn < 0 else 0), hy + 1, PAL.col('ink', 1))
        c.face(c.poly([(mid - 0.9, hy + 1.8), (mid + 0.9, hy + 1.8), (mid, hy + 3.8)]), bk, (0, 0.2, 1), amb=0.45)
    else:
        c.fill(c.ellipse(mid, hy + 0.6, 3.4, 2.6) & hm, bd, 0.42)
    return finish(c)


def owl_frames(f, P, k=1.0):
    S_ = lambda **kw: owl_side(f, P, k, **kw)
    return [S_(), S_(body=(0, 1), tufts_back=0.2),
            S_(step=1, lean=0.2), S_(body=(0, -1), lean=0.1), S_(step=2, lean=0.2), S_(body=(0, -1), lean=0.1),
            S_(body=(-1, 1), lean=-0.4, wings=1.0, crouch=1, tufts_back=0.6),               # 6 wind-up: crouches, wings lift
            S_(body=(2, -2), lean=0.8, wings=2.0, mouth=True),                               # 7 strike: the swoop, wings wide
            S_(body=(-1, 0), lean=-0.5, squint=True, wings=1.0, tufts_back=1.0),             # 8 hurt
            S_(body=(-2, 1), lean=-0.6, wings=1.6, crouch=2, tufts_back=0.8),                # 9 deep wind-up
            S_(body=(1, -1), lean=0.4, wings=1.0),                                           # 10 follow-through
            owl_front(f, P, k, 0), owl_front(f, P, k, 1), owl_front(f, P, k, 0, True), owl_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ crow
def crow_side(f, k=1.0, body=(0, 0), head=(0, 0), step=0, wings=0.0, squint=False, mouth=False, peck=0.0):
    S = 32; G = 29; bx, by = body; cx, cy = 14.5 + bx, 22.2 + by; layers = []
    c0 = SC(S, k, 2)
    def legs(c, far):
        x = cx + (0.4 if far else 1.8); sw = (1.4 if step == 1 else (-1.4 if step == 2 else 0)) * (-1 if far else 1)
        up = 1 if (step == 1 and not far) or (step == 2 and far) else 0
        col = PAL.col(f['leg'], 0 if far else 1)
        c.thin_line([(x, cy + 2.6), (x + sw, G - up)], col); c.thin_line([(x + sw - 1.0, G - up), (x + sw + 1.6, G - up)], col)
    legs(c0, True); layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); wg = c.mat(f['wing'], 2, f.get('wing_first')); bk = c.mat(f['beak'], 2)
    tl = c.poly([(cx - 4.0, cy - 1.0), (cx - 10.4, cy + 1.4 - wings), (cx - 10.0, cy + 3.0 - wings), (cx - 3.6, cy + 2.4)]); c.sphere(tl, wg, cx - 7, cy, 6, 3, amb=0.28)   # the wedge tail
    body_m = c.ellipse(cx, cy, 5.6, 3.8) | c.ellipse(cx + 3.4, cy - 1.6, 3.0, 3.0); c.sphere(body_m, bd, cx - 1, cy - 2, 6.5, 4.5)
    if wings < 0.5:
        wm = c.poly([(cx - 3.6, cy - 3.0), (cx + 2.6, cy - 2.6), (cx + 1.0, cy + 1.6), (cx - 7.4, cy + 1.4)]); c.sphere(wm, wg, cx - 2, cy - 2.5, 5, 3, amb=0.3)
    else:
        wm = c.poly([(cx - 1.0, cy - 2.4), (cx - 3.4, cy - 7.0 - wings * 1.6), (cx - 7.2, cy - 6.0 - wings * 2.0), (cx - 5.2, cy - 1.0)]); c.sphere(wm, wg, cx - 3, cy - 5, 4, 4, amb=0.3)
    hx, hy = cx + 5.6 + head[0] + peck * 1.6, cy - 3.2 + head[1] + peck * 1.6
    c.sphere(c.ellipse(hx, hy, 2.6, 2.3), bd, hx - 0.8, hy - 1, 3, 2.8)
    c.sphere(c.ellipse(hx - 0.6, hy + 2.0, 1.8, 1.3), bd, hx - 1, hy + 1.5, 2, 1.8, amb=0.2)                          # the shaggy throat
    bl_ = 5.0
    bm = c.poly([(hx + 1.6, hy - 1.0), (hx + 1.6 + bl_, hy + 0.2), (hx + 1.6, hy + 1.2 + (0.8 if mouth else 0))]); c.face(bm, bk, (0.2, -0.5, 0.8), amb=0.45)
    if mouth: c.fill(c.poly([(hx + 1.6, hy + 0.4), (hx + 1.6 + bl_ - 1.6, hy + 1.2), (hx + 1.6, hy + 1.6)]), c.mat('berry', 1, 1), 0.3)
    c.put(hx + 1.8, hy - 0.2, PAL.col(f['beak'], -1)); c.put(hx + 2.4, hy - 0.2, PAL.col(f['beak'], -1))           # gold at the base
    if squint: c.put(hx, hy - 0.6, PAL.col('ink', 1)); c.put(hx + 1, hy - 0.6, PAL.col('ink', 1))
    else: c.put(hx + 0.6, hy - 0.6, PAL.col(*f['eye']))
    layers.append(flat(c))
    return compose(layers)


def crow_front(f, k=1.0, step=0, back_view=False):
    S = 32; G = 29; c = SC(S, k, 5 if back_view else 4); bd = c.mat(f['body'], 3, f.get('first')); wg = c.mat(f['wing'], 2, f.get('wing_first')); bk = c.mat(f['beak'], 2)
    mid = 16
    for sgn in (-1, 1):
        up = 1 if (sgn > 0) == bool(step % 2) else 0
        c.thin_line([(mid + sgn * 1.4, 24.0), (mid + sgn * 1.4, G - up)], PAL.col(f['leg'], 1)); c.thin_line([(mid + sgn * 1.4 - 1, G - up), (mid + sgn * 1.4 + 1, G - up)], PAL.col(f['leg'], 1))
    if back_view: c.sphere(c.poly([(mid - 1.6, 24.0), (mid + 1.6, 24.0), (mid + 2.2, G - 0.4), (mid - 2.2, G - 0.4)]), wg, mid, 26, 3, 3, amb=0.3)
    c.sphere(c.ellipse(mid, 21.6, 4.4, 4.4), bd, mid - 1.4, 20, 5, 5)
    for sgn in (-1, 1): c.sphere(c.ellipse(mid + sgn * 3.6, 21.6, 1.6, 3.6), wg, mid + sgn * 3.6 - 0.5, 20.5, 2, 4, amb=0.28)
    hy = 15.8; c.sphere(c.ellipse(mid, hy, 2.6, 2.4), bd, mid - 0.8, hy - 1, 3, 2.8)
    if not back_view:
        c.face(c.poly([(mid - 1.0, hy + 0.4), (mid + 1.0, hy + 0.4), (mid + 0.4, hy + 4.0), (mid - 0.4, hy + 4.0)]), bk, (0, 0.2, 1), amb=0.45)
        for sgn in (-1, 1): c.put(mid + sgn * 1.6 - (1 if sgn < 0 else 0), hy - 0.6, PAL.col(*f['eye']))
    return finish(c)


def crow_frames(f, k=1.0):
    S_ = lambda **kw: crow_side(f, k, **kw)
    return [S_(), S_(head=(0, 1)), S_(step=1), S_(body=(0, -1)), S_(step=2), S_(body=(0, -1)),
            S_(body=(-1, 0), head=(-1, -1), wings=1.0), S_(body=(1, 0), peck=1.0, mouth=True), S_(body=(-1, 0), head=(-1, -1), squint=True, wings=1.4),
            S_(body=(-2, 1), head=(-2, 0), wings=1.6), S_(body=(1, 0), peck=0.5),
            crow_front(f, k, 0), crow_front(f, k, 1), crow_front(f, k, 0, True), crow_front(f, k, 1, True)]


HEN_FORMS = [
    {'name': 'common', 'body': 'clay', 'first': 2, 'belly': 'fur_cream', 'wing': 'bark', 'wing_first': 2, 'comb': 'cloth_red', 'beak': 'petal_yellow', 'leg': 'petal_yellow', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'leaf_red', 'first': 1, 'belly': 'fur_cream', 'wing': 'bark', 'wing_first': 1, 'comb': 'cloth_red', 'beak': 'petal_yellow', 'leg': 'petal_yellow', 'eye': ('ink', 0), 'spots': 'fur_cream'},
    {'name': 'Pale', 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'wing': 'cloth_white', 'wing_first': 1, 'comb': 'cloth_pink', 'beak': 'wheat', 'leg': 'wheat', 'eye': ('petal_red', 1)},
    {'name': 'Frost', 'body': 'ice', 'belly': 'snow', 'wing': 'water', 'wing_first': 4, 'comb': 'crystal_blue', 'beak': 'snow', 'leg': 'snow', 'eye': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'wing': 'brass', 'wing_first': 2, 'comb': 'salt', 'beak': 'salt', 'leg': 'brass', 'eye': ('ink', 0)},
]
OWL = dict(head=(5.6, 5.0), tuft=3.4, u=0.84)
HOWL_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'first': 1, 'belly': 'wood_light', 'belly_first': 2, 'wing': 'bark', 'wing_first': 2, 'dark': 'bark_dark', 'beak': 'petal_yellow', 'feet': 'petal_yellow', 'eye': ('petal_yellow', 2), 'spots': 'fur_cream', 'bars': 'hair_brown'},
    {'name': 'Wildmark', 'body': 'grass_swamp', 'first': 3, 'belly': 'reed', 'belly_first': 2, 'wing': 'leaf_dark', 'wing_first': 2, 'dark': 'leaf_dark', 'beak': 'petal_yellow', 'feet': 'petal_yellow', 'eye': ('petal_yellow', 2), 'spots': 'reed', 'bars': 'grass_swamp'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'wing': 'cloth_navy', 'wing_first': 1, 'dark': 'coal', 'beak': 'petal_blue', 'feet': 'petal_blue', 'eye': ('petal_yellow', 2), 'bars': 'obsidian'},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'belly': 'petal_white', 'belly_first': 2, 'wing': 'leaf_blossom', 'wing_first': 1, 'dark': 'berry', 'beak': 'leaf', 'feet': 'leaf', 'eye': ('leaf', 4), 'moss': 'leaf'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'belly_first': 2, 'wing': 'brass', 'wing_first': 2, 'dark': 'brass', 'beak': 'salt', 'feet': 'salt', 'eye': ('salt', 3)},
]
EOWL_FORMS = [
    {'name': 'common', 'body': 'fur_fox', 'first': 1, 'belly': 'fur_cream', 'belly_first': 2, 'wing': 'barrens', 'wing_first': 2, 'dark': 'bark', 'beak': 'petal_yellow', 'feet': 'petal_yellow', 'eye': ('leaf_gold', 3), 'bars': 'fur_fox'},
    {'name': 'Wildmark', 'body': 'grass_autumn', 'first': 3, 'belly': 'wheat', 'belly_first': 3, 'wing': 'mud', 'wing_first': 3, 'dark': 'mud', 'beak': 'petal_yellow', 'feet': 'petal_yellow', 'eye': ('leaf_gold', 3), 'bars': 'mud', 'spots': 'wheat'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'wing': 'cloth_navy', 'wing_first': 1, 'dark': 'coal', 'beak': 'crystal_blue', 'feet': 'crystal_blue', 'eye': ('petal_yellow', 2), 'bars': 'obsidian'},
    {'name': 'Ember', 'body': 'leaf_red', 'first': 1, 'belly': 'cloth_orange', 'belly_first': 2, 'wing': 'ember', 'wing_first': 1, 'dark': 'ember', 'beak': 'fire', 'feet': 'fire', 'eye': ('fire', 4), 'spikes': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'belly': 'petal_yellow', 'belly_first': 2, 'wing': 'brass', 'wing_first': 2, 'dark': 'brass', 'beak': 'salt', 'feet': 'salt', 'eye': ('salt', 3)},
]
CROW_FORMS = [{'name': 'enemy', 'body': 'cloth_black', 'first': 1, 'wing': 'cloth_navy', 'wing_first': 1, 'beak': 'brass', 'leg': 'coal', 'eye': ('magic_red', 2)}]

SPECIES = {'bramble_hen': (None, HEN_FORMS, lambda f, P, k: hen_frames(f, k)), 'hollow_owl': (OWL, HOWL_FORMS, owl_frames),
           'ember_owl': (OWL, EOWL_FORMS, owl_frames), 'foe_murdercrow': (None, CROW_FORMS, lambda f, P, k: crow_frames(f, k))}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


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
