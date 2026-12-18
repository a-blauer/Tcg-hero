# 0.92.0 (cr2): the Tidelands' birds: the Salt Gull (Saltwind Coast, 32 px), the Reed Heron (Mirefen, 48 px) and the Harbor Pelican
# (Saltwind Coast, 48 px).
# SALT GULL: a stout white seabird, standing. A plump body held nearly level, a short thick neck, a round head; a strong yellow bill
#   hooked at the tip with a red spot; TWO grey wings folded along the body from the shoulder back past the tail, their long tips BLACK
#   and crossed over the tail; TWO short yellow legs under the middle of the body, webbed feet; a short white tail; pale eyes.
# REED HERON: a tall wader. A smallish oval body carried high on TWO very long thin legs, each bending BACKWARD at the ankle halfway down,
#   three long toes forward and one back; a long neck held in an S; a small head with a long straight dagger of a yellow bill; a dark
#   stripe over the eye ending in a thin dark plume off the back of the head; wings folded along the body, dark at the tips; a short tail.
#   Grey back, white neck and front. It stabs.
# HARBOR PELICAN: a big heavy white bird on TWO short thick legs with large orange webbed feet; a long neck folded back in an S so the
#   head rests over the breast; an enormous BILL, longer than head and neck, straight and flat with a hooked tip, a deep orange POUCH of
#   skin slung under its whole length; a small tuft on the back of the head; TWO broad wings folded along the body, dark at their tips;
#   a short tail. It throws up a fish.
# Frames as Creature reads them: 0-1 idle, 2-5 walk (legs in turn, the head bobbing), 6 wind-up (draws its neck back), 7 strike (the
# stab, the peck, the toss), 8 hurt (wings flared, eye shut), 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr2_rig import *


def rot_ellipse(c, cx, cy, a, b, ang, n=28):
    """An ellipse a by b turned by ang (radians, + clockwise on screen), as a mask (base coordinates)."""
    ca, sa = math.cos(ang), math.sin(ang)
    return c.poly([(cx + a * math.cos(t) * ca - b * math.sin(t) * sa, cy + a * math.cos(t) * sa + b * math.sin(t) * ca) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def bird_leg(c, top, foot, col, toe_col=None, back=1.2, w=1, webbed=False, toes=2.4, P=None):
    """A bird's leg seen from the side: down from the body to the ankle, which bends BACKWARD, then down to the foot; toes forward and
    one back (or a webbed paddle). Thin legs are their own dark line (ART_GUIDE 4)."""
    ank = ((top[0] + foot[0]) / 2.0 - back, (top[1] + foot[1]) / 2.0 + 0.3)
    c.thin_line([top, ank], col, w=w); c.thin_line([ank, foot], col, w=w)
    tc = toe_col or col
    if webbed:
        c.thin_line([(foot[0] - 1.0, foot[1]), (foot[0] + toes, foot[1])], tc, w=1)
        c.thin_line([(foot[0] - 0.2, foot[1] - 1), (foot[0] + toes * 0.7, foot[1] - 1)], tc, w=1)
    else:
        c.thin_line([foot, (foot[0] + toes, foot[1])], tc, w=1)
        c.thin_line([foot, (foot[0] - 1.2, foot[1])], tc, w=1)


def bird_side(f, P, k=1.0, bob=0.0, head=(0.0, 0.0), neck_k=1.0, step=None, lean=0.0, crouch=0.0, wings=0.0, squint=False,
              beak_open=0.0, pouch=0.0, fish=False, stab=0.0):
    """A standing bird side on, facing right. head: an offset for the head (a bob or a thrust); neck_k: how far the neck reaches
    (< 1 drawn back, > 1 thrust out); step: (near foot dx, far foot dx, near lift, far lift) or None (standing); wings: 0 folded .. 1
    flared (hurt); stab: the bill thrust forward (the heron's strike)."""
    S = P['S']; G = S - 3; c = SC(S, k, 3); c.dark_outline = f.get('dark_outline', False)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    wg = c.mat(f['wing'], 3, f.get('wing_first')); wt = c.mat(f['tip'], 2, f.get('tip_first', 1)); bk = c.mat(f['beak'], 3, f.get('beak_first', 1))
    hd_ = c.mat(f.get('head', f['body']), 3, f.get('head_first', f.get('first')))
    bx = P['body'][0] + lean; by = G - P['leg_h'] - P['body'][3] + bob + crouch
    RX, RY, ang = P['body'][2], P['body'][3], P['tilt'] - crouch * 0.04
    legc = PAL.col(f['legs'], f.get('leg_step', 2)); toec = PAL.col(f['legs'], f.get('leg_step', 2))
    hip = (bx + P['hip'], by + RY * 0.7)
    st = step or (0.0, 0.0, 0.0, 0.0)
    # far leg first: it shows under the body, a step darker (drawn before the body so the body covers its top)
    bird_leg(c, (hip[0] - 0.8, hip[1] - 1), (hip[0] + st[1] - 0.6, G - st[3]), PAL.col(f['legs'], max(0, f.get('leg_step', 2) - 1)), w=P['leg_w'],
             webbed=P.get('webbed', False), toes=P['toes'], back=P['ankle_back'])
    # the tail, short, behind and under the wing tips
    tx = bx - RX * math.cos(ang) * 0.95; ty = by - RX * math.sin(ang) * 0.95 + 0.6
    tm = c.poly([(tx + 2.4, ty - 1.4), (tx - P['tail'], ty + 0.2 + P['tail'] * math.sin(ang) * 0.6), (tx - P['tail'] + 0.4, ty + 1.6), (tx + 2.4, ty + 1.8)])
    c.sphere(tm, bd, tx, ty - 2, 4, 3, amb=0.3)
    # the body
    body = rot_ellipse(c, bx, by, RX, RY, ang)
    c.sphere(body, bd, bx - RX * 0.3, by - RY * 1.3, RX * 1.3, RY * 2.0, amb=0.22)
    c.sphere(body & rot_ellipse(c, bx + RX * 0.18, by + RY * 0.5, RX * 0.8, RY * 0.6, ang), bl, bx, by - RY, RX, RY * 2, amb=0.45)    # pale breast and belly
    # the neck: a tube from the breast to the head, in an S for the heron and the pelican
    hx = bx + P['neck'][-1][0] * neck_k + head[0]; hy = by + P['neck'][-1][1] + head[1] + (1 - neck_k) * P.get('neck_drop', 2.0)
    npts = [(bx + x * (neck_k if i else 1.0) + (head[0] * i / (len(P['neck']) - 1)), by + y + (head[1] + (1 - neck_k) * P.get('neck_drop', 2.0)) * i / (len(P['neck']) - 1)) for i, (x, y) in enumerate(P['neck'])]
    nm = tube(c, bez(npts[0], npts[1], npts[2], 9), P['neck_w'][0], P['neck_w'][1], hd_ if P.get('neck_pale') else bd)
    if P.get('neck_pale'):
        c.sphere(nm, hd_, npts[1][0] - 2, npts[1][1] - 2, 4, 6, amb=0.35)
    # the head
    hm = c.ellipse(hx, hy, P['head_r'][0], P['head_r'][1])
    c.sphere(hm, hd_, hx - 1.0, hy - 1.4, P['head_r'][0] + 1, P['head_r'][1] + 1, amb=0.3)
    # the bill: from the face forward; a pelican's enormous, with its pouch slung under it
    bl0 = (hx + P['head_r'][0] * 0.6, hy + P['bill_dy']); L = P['bill'] + stab
    bang = P.get('bill_ang', 0.06) + head[2] if len(head) > 2 else P.get('bill_ang', 0.06)
    ux, uy = math.cos(bang), math.sin(bang)
    tip = (bl0[0] + ux * L, bl0[1] + uy * L)
    bh = P['bill_h']
    upper = c.poly([(bl0[0] - 0.4, bl0[1] - bh), (tip[0], tip[1] - 0.4), (tip[0] - 0.2, tip[1] + 0.8), (bl0[0] - 0.4, bl0[1] + 0.4)])
    c.face(upper, bk, (-0.2, -0.8, 0.6), amb=0.45)
    if P.get('hook'): c.put(tip[0] - 0.6, tip[1] + 0.8, PAL.col(f['beak'], f.get('beak_first', 1)))          # the hooked tip
    if P.get('pouch'):
        pd = P['pouch'] + pouch * 2.4
        pm = c.poly([(bl0[0] - 0.6, bl0[1] + 0.2), (tip[0] - 1.0, tip[1] + 0.8), (tip[0] - 3.0, tip[1] + 1.4 + pd * 0.3), (bl0[0] + L * 0.45, bl0[1] + pd), (bl0[0] - 0.2, bl0[1] + pd * 0.6)])
        po = c.mat(f['pouch'], 3, f.get('pouch_first', 1))
        c.sphere(pm, po, bl0[0] + L * 0.3, bl0[1] - 1, L * 0.6, pd + 2, amb=0.3)
        if fish:                                                       # the fish it is about to throw, its tail out of the bill
            fm = c.ellipse(tip[0] + 1.4, tip[1] - 0.2, 2.2, 1.0)
            c.sphere(fm, c.mat('silver', 2, 2), tip[0] + 1, tip[1] - 1, 3, 2, amb=0.4)
    elif beak_open > 0:
        lower = c.poly([(bl0[0] - 0.4, bl0[1] + 0.6), (tip[0] - 0.6, tip[1] + 0.8 + beak_open * 2.0), (bl0[0] - 0.4, bl0[1] + 1.4)])
        c.face(lower, bk, (0, 0.3, 1.0), amb=0.35)
    else:
        lower = c.poly([(bl0[0] - 0.4, bl0[1] + 0.4), (tip[0] - 0.4, tip[1] + 0.6), (bl0[0] - 0.4, bl0[1] + 1.2)])
        c.face(lower, bk, (0, 0.3, 1.0), amb=0.35)
    if P.get('bill_spot'):                                            # the gull's red spot near the tip of its bill
        c.put(tip[0] - 1.6, tip[1] + 0.6, PAL.col(*f.get('spot', ('cloth_red', 2))))
    # the eye, and the heron's dark stripe and plume; the pelican's tuft
    ex, ey = hx + P['eye'][0], hy + P['eye'][1]
    if P.get('stripe'):
        sm = c.mat(f['stripe'], 2, f.get('stripe_first', 0))
        c.fill(c.poly([(ex + 1.2, ey - 1.2), (hx - P['head_r'][0] - 0.2, hy - 1.6), (hx - P['head_r'][0] - 0.2, hy - 0.4), (ex + 1.0, ey - 0.2)]) & hm, sm, 0.4)
    if squint:
        c.put(ex - 1, ey + 0.4, PAL.col('ink', 1)); c.put(ex, ey + 0.4, PAL.col('ink', 1))
    else:
        c.put(ex, ey, PAL.col(*f['eye']))
        if P.get('eye2'): c.put(ex, ey + 1, PAL.col(*f['eye']))
    # the wing, folded along the body from the shoulder back past the tail, its long tips dark and crossed over the tail
    sh = (bx + RX * 0.55 * math.cos(ang), by - RY * 0.55 + RX * 0.55 * math.sin(ang))
    wend = (bx - RX * 1.05 * math.cos(ang) - P['wing_over'], by + RY * 0.1 - RX * 1.05 * math.sin(ang) + 0.4)
    if wings <= 0.0:
        wm = c.poly([(sh[0] + 1.0, sh[1] - 0.4), (sh[0] - RX * 0.2, sh[1] - 1.4), (wend[0] + 2.4, wend[1] - 1.6), (wend[0] - 0.6, wend[1] - 0.2), (wend[0] + 2.0, wend[1] + 0.8),
                     (bx - RX * 0.2, by + RY * 0.55), (sh[0] - 0.6, by + RY * 0.25)])
        c.sphere(wm, wg, bx - RX * 0.4, by - RY * 1.2, RX * 1.2, RY * 1.6, amb=0.25)
        c.fill(wm & c.rect(wend[0] - 1, wend[1] - 3, wend[0] + P['tip_len'] + 0.4, wend[1] + 2), wt, 0.5)   # the long dark tips, crossed over the tail
        if f.get('bars'):                                                  # Wildmark: dark bars across the folded wing
            br = c.mat(f['bars'], 1, f.get('bar_first', 1))
            for t in (0.3, 0.55):
                x = sh[0] + (wend[0] - sh[0]) * t; y = sh[1] + (wend[1] - sh[1]) * t
                c.fill(wm & c.rect(x - 0.6, y - 2.4, x + 0.6, y + 2.4), br, 0.45)
    else:                                                                  # flared: the wing lifted off the back, feathers spread
        wm = c.poly([(sh[0] + 0.6, sh[1]), (sh[0] - RX * 0.4, sh[1] - RY * 1.6 - 2.0 * wings), (wend[0] - 1.0, sh[1] - RY * 2.2 - 2.4 * wings), (wend[0] + 1.0, sh[1] - RY * 0.8), (bx - RX * 0.2, by)])
        c.sphere(wm, wg, bx - RX * 0.4, by - RY * 2.4, RX * 1.2, RY * 2.0, amb=0.25)
        c.fill(wm & c.ellipse(wend[0], sh[1] - RY * 1.8 - 2.0 * wings, 3.0, 2.4), wt, 0.5)
    if f.get('crest'):                                                     # element crest / gilded horns
        cr = c.mat(f['crest'], 2)
        c.face(c.poly([(hx - 1.6, hy - P['head_r'][1] + 0.8), (hx - 1.0, hy - P['head_r'][1] - 2.4), (hx + 0.4, hy - P['head_r'][1] + 0.6)]), cr, (-0.5, -0.6, 0.6), amb=0.45)
    img_mats = None
    # the near leg, over the body's underside
    bird_leg(c, hip, (hip[0] + st[0], G - st[2]), legc, w=P['leg_w'], webbed=P.get('webbed', False), toes=P['toes'], back=P['ankle_back'])
    img = finish(c)
    if P.get('plume') and not squint:                                      # the heron's thin dark plume off the back of its head
        a = np.array(img)
        for (x, y) in line_pts(c.X(hx - P['head_r'][0] + 0.2), c.Y(hy - 0.6), c.X(hx - P['head_r'][0] - P['plume']), c.Y(hy + 1.6)):
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3] == 0: a[y, x, :3] = PAL.col(f['stripe'], 1); a[y, x, 3] = 255
        img = Image.fromarray(a, 'RGBA')
    return img


def bird_front(f, P, k=1.0, step=0, away=False):
    """Toward you: the breast, the head over it with the bill pointing at us, an eye each side, the wings folded at the sides, two legs.
    Away: the back, the folded wings meeting over it with their dark tips crossed over the tail, the back of the head."""
    S = P['S']; G = S - 3; c = SC(S, k, 4); c.dark_outline = f.get('dark_outline', False)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    wg = c.mat(f['wing'], 3, f.get('wing_first')); wt = c.mat(f['tip'], 2, f.get('tip_first', 1)); bk = c.mat(f['beak'], 3, f.get('beak_first', 1))
    hd_ = c.mat(f.get('head', f['body']), 3, f.get('head_first', f.get('first')))
    mid = S / 2.0; FW = P['front_w']; by = G - P['leg_h'] - P['body'][3]; RY = P['body'][3] + 0.6
    legc = PAL.col(f['legs'], f.get('leg_step', 2))
    for s_ in (-1, 1):                                               # the legs
        up = 1.0 if (step and s_ > 0) else 0.0
        top = (mid + s_ * FW * 0.35, by + RY * 0.6); ft = (mid + s_ * FW * 0.4, G - up)
        c.thin_line([top, ft], legc, w=P['leg_w'])
        if P.get('webbed'): c.thin_line([(ft[0] - 1.4, ft[1]), (ft[0] + 1.4, ft[1])], legc, w=1)
        else: c.thin_line([(ft[0] - 1.0, ft[1]), (ft[0] + 1.0, ft[1])], legc, w=1)
    body = c.ellipse(mid, by, FW, RY)
    c.sphere(body, bd, mid - FW * 0.4, by - RY * 1.2, FW * 1.2, RY * 1.8, amb=0.22)
    if away:
        for s_ in (-1, 1):                                           # the folded wings meeting over the back
            wm = c.ellipse(mid + s_ * FW * 0.45, by - 0.4, FW * 0.62, RY * 0.95) & body
            c.sphere(wm, wg, mid - FW * 0.5, by - RY * 1.2, FW * 1.2, RY * 1.8, amb=0.25 if s_ < 0 else 0.15)
        tm = c.poly([(mid - 2.0, by + RY * 0.6), (mid + 2.0, by + RY * 0.6), (mid + 1.0, by + RY + 2.4), (mid - 1.0, by + RY + 2.4)])
        c.fill(tm & ~body | (c.ellipse(mid, by + RY * 0.7, 2.4, 1.8)), wt, 0.45)
    else:
        c.sphere(c.ellipse(mid, by + RY * 0.15, FW * 0.62, RY * 0.8) & body, bl, mid - 1, by - RY * 0.6, FW, RY * 1.6, amb=0.45)
        for s_ in (-1, 1):                                           # the folded wings at the sides
            wm = c.ellipse(mid + s_ * (FW - 0.6), by + 0.4, 1.8, RY * 0.9) & body
            c.sphere(wm, wg, mid + s_ * FW - 1, by - RY, 3, RY * 1.6, amb=0.3)
    # the neck and head over the breast
    hy = by - RY - P['front_neck']; hr = P['head_r']
    if P['front_neck'] > 1.0:
        nm = c.rect(mid - P['neck_w'][1], hy, mid + P['neck_w'][1], by - RY + 2)
        c.cylinder(nm, hd_ if P.get('neck_pale') else bd, mid - P['neck_w'][1], mid + P['neck_w'][1], amb=0.35)
    hm = c.ellipse(mid, hy, hr[0] * 0.95, hr[1])
    c.sphere(hm, hd_, mid - 1.0, hy - 1.4, hr[0] + 1, hr[1] + 1, amb=0.3)
    if not away:
        for s_ in (-1, 1): c.put(mid + s_ * (hr[0] * 0.55) - (0 if s_ > 0 else 1), hy - 0.6, PAL.col(*f['eye']))
        if P.get('stripe'):
            sm = c.mat(f['stripe'], 2, f.get('stripe_first', 0))
            for s_ in (-1, 1): c.fill(c.rect(mid + s_ * hr[0] * 0.3 - (1 if s_ < 0 else 0), hy - 1.8, mid + s_ * hr[0] * 0.9 + (0 if s_ < 0 else 0), hy - 1.0) & hm, sm, 0.4)
        # the bill pointing at us: a short wedge down from the face; the pelican's pouch under it
        bw = P['front_bill']
        bmk = c.poly([(mid - bw, hy + 0.4), (mid + bw, hy + 0.4), (mid + 0.6, hy + hr[1] + P['bill'] * 0.35), (mid - 0.6, hy + hr[1] + P['bill'] * 0.35)])
        c.face(bmk, bk, (0, -0.4, 1.0), amb=0.45)
        if P.get('pouch'):
            po = c.mat(f['pouch'], 3, f.get('pouch_first', 1))
            pm = c.ellipse(mid, hy + hr[1] + P['bill'] * 0.3, bw + 0.8, P['pouch'] * 0.7)
            c.sphere(pm, po, mid - 1, hy + hr[1], bw + 2, P['pouch'], amb=0.3)
    else:
        if P.get('stripe'):
            sm = c.mat(f['stripe'], 2, f.get('stripe_first', 0)); c.fill(c.rect(mid - 0.6, hy - hr[1] + 1, mid + 0.6, hy + 1) & hm, sm, 0.4)
    if f.get('crest'):
        cr = c.mat(f['crest'], 2)
        c.face(c.poly([(mid - 1.0, hy - hr[1] + 0.8), (mid, hy - hr[1] - 2.4), (mid + 1.0, hy - hr[1] + 0.8)]), cr, (-0.5, -0.6, 0.6), amb=0.45)
    img = finish(c)
    if P.get('plume') and away:
        a = np.array(img)
        for (x, y) in line_pts(c.X(mid), c.Y(hy + 0.4), c.X(mid + 0.6), c.Y(hy + P['plume'] + 1.0)):
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x, :3] = PAL.col(f['stripe'], 1); a[y, x, 3] = 255
        img = Image.fromarray(a, 'RGBA')
    return img


def bird_frames(f, P, k=1.0):
    B = lambda **kw: bird_side(f, P, k, **kw)
    W = P['stride']
    walk = [B(step=(W, -W, 0, 0)), B(step=(0, 0.4, 0, 1.6), bob=-0.6, head=(0.8, 0.4)), B(step=(-W, W, 0, 0)), B(step=(0.4, 0, 1.6, 0), bob=-0.6, head=(0.8, 0.4))]
    atk = P['attack']
    if atk == 'stab':                                                         # the heron: the neck coils back, then shoots out, the bill a spear
        wind = B(neck_k=0.75, head=(-1.0, 1.0), crouch=0.6); wind2 = B(neck_k=0.6, head=(-2.0, 1.6), crouch=1.2)
        strike = B(neck_k=1.25, head=(1.4, 2.4, 0.18), stab=1.0, lean=0.8); follow = B(neck_k=1.15, head=(1.0, 1.4, 0.1), lean=0.6)
    elif atk == 'toss':                                                       # the pelican: draws its head back, then throws up the fish from its pouch
        wind = B(neck_k=0.85, head=(-1.2, 0.6, -0.06), pouch=1.0, crouch=0.6); wind2 = B(neck_k=0.75, head=(-2.2, 0.0, -0.18), pouch=1.0, crouch=1.0)
        strike = B(neck_k=1.05, head=(0.2, -0.6, -0.36), beak_open=1.0, pouch=0.4, fish=True, lean=0.2); follow = B(neck_k=1.05, head=(0.6, -0.2, -0.12), lean=0.3)
    else:                                                                     # the gull: a peck, bill open
        wind = B(head=(-1.0, -0.6), crouch=0.6, lean=-0.6); wind2 = B(head=(-1.6, -1.0), crouch=1.2, lean=-1.0, wings=0.15)
        strike = B(head=(2.0, 1.4, 0.2), beak_open=1.0, lean=1.2); follow = B(head=(1.0, 0.6, 0.1), lean=0.6)
    hurt = B(wings=P.get('hurt_wings', 1.0), squint=True, head=(-1.4, -0.4), lean=-1.0)     # the wings flare (no higher than its head: the cards crop at its box)
    return [B(), B(head=(0.0, 0.6), bob=0.4)] + walk + [wind, strike, hurt, wind2, follow,
            bird_front(f, P, k, 0), bird_front(f, P, k, 1), bird_front(f, P, k, 0, True), bird_front(f, P, k, 1, True)]


# ------------------------------------------------------------------ the species
GULL = dict(S=32, hurt_wings=0.3, body=(14.6, 0, 6.0, 3.5), tilt=0.02, leg_h=4.0, hip=0.6, leg_w=1, ankle_back=0.4, toes=1.6, webbed=True, tail=2.2,
            neck=((3.8, -1.8), (4.8, -3.0), (5.6, -3.8)), neck_w=(2.4, 2.4), head_r=(2.8, 2.6), bill_dy=0.4, bill=3.4, bill_h=0.9, hook=True,
            bill_spot=True, eye=(0.8, -0.8), wing_over=1.6, tip_len=2.6, stride=1.6, attack='peck', front_w=4.6, front_neck=1.0, front_bill=0.8)
HERON = dict(S=48, body=(21.0, 0, 6.0, 3.6), tilt=-0.32, leg_h=15.0, hip=0.2, leg_w=1, ankle_back=1.4, toes=2.6, tail=2.4,
             neck=((4.4, -3.0), (2.0, -9.0), (6.4, -12.4)), neck_w=(1.6, 1.6), neck_pale=True, neck_drop=3.0, head_r=(2.6, 2.2), bill_dy=0.2, bill=7.6, bill_h=0.9,
             eye=(0.6, -0.8), stripe=True, plume=4.0, wing_over=1.2, tip_len=2.8, stride=2.6, attack='stab', front_w=4.4, front_neck=8.0, front_bill=0.6)
PELICAN = dict(S=48, hurt_wings=0.6, body=(19.0, 0, 8.6, 5.4), tilt=-0.12, leg_h=4.2, hip=1.0, leg_w=2, ankle_back=0.4, toes=3.4, webbed=True, tail=2.6,
               neck=((6.0, -4.0), (3.0, -9.2), (6.8, -10.4)), neck_w=(2.4, 2.2), neck_pale=True, neck_drop=1.6, head_r=(2.8, 2.6), bill_dy=0.6, bill=13.6, bill_h=1.1, hook=True,
               pouch=4.0, bill_ang=0.36, eye=(0.4, -0.8), wing_over=1.4, tip_len=3.0, stride=2.2, attack='toss', front_w=7.0, front_neck=2.0, front_bill=1.2, tuft=True)

GULL_FORMS = [
    {'name': 'common', 'dark_outline': True, 'body': 'salt', 'first': 1, 'belly': 'petal_white', 'head': 'salt', 'head_first': 1, 'wing': 'cloth_gray', 'wing_first': 1, 'tip': 'cloth_black', 'beak': 'petal_yellow', 'legs': 'petal_yellow', 'leg_step': 0, 'eye': ('petal_yellow', 3)},
    {'name': 'Wildmark', 'dark_outline': True, 'body': 'marble', 'first': 0, 'belly': 'salt', 'head': 'marble', 'head_first': 0, 'wing': 'slate', 'wing_first': 1, 'tip': 'cloth_black', 'beak': 'petal_yellow', 'legs': 'petal_yellow', 'leg_step': 0, 'eye': ('petal_yellow', 3), 'bars': 'cloth_black', 'bar_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'head': 'obsidian', 'head_first': 1, 'wing': 'cloth_navy', 'wing_first': 1, 'tip': 'petal_yellow', 'tip_first': 1, 'beak': 'brass', 'legs': 'brass', 'leg_step': 1, 'eye': ('petal_yellow', 2), 'spot': ('petal_violet', 2)},
    {'name': 'Ember', 'body': 'barrens', 'first': 2, 'belly': 'fur_cream', 'head': 'barrens', 'head_first': 2, 'wing': 'rust', 'wing_first': 0, 'tip': 'coal', 'beak': 'petal_yellow', 'legs': 'cloth_orange', 'leg_step': 0, 'eye': ('petal_yellow', 3), 'crest': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'head': 'gold', 'head_first': 2, 'wing': 'brass', 'wing_first': 1, 'tip': 'salt', 'tip_first': 2, 'beak': 'salt', 'legs': 'brass', 'leg_step': 1, 'eye': ('ink', 0), 'crest': 'marble'},
]
HERON_FORMS = [
    {'name': 'common', 'body': 'slate', 'first': 2, 'belly': 'salt', 'head': 'salt', 'head_first': 1, 'wing': 'slate', 'wing_first': 1, 'tip': 'coal', 'beak': 'petal_yellow', 'legs': 'brass', 'leg_step': 1, 'stripe': 'coal', 'eye': ('petal_yellow', 3)},
    {'name': 'Wildmark', 'body': 'stone', 'first': 1, 'belly': 'salt', 'head': 'marble', 'head_first': 1, 'wing': 'cloth_navy', 'wing_first': 2, 'tip': 'coal', 'beak': 'petal_yellow', 'legs': 'brass', 'leg_step': 1, 'stripe': 'coal', 'eye': ('petal_yellow', 3), 'bars': 'coal', 'bar_first': 1},
    {'name': 'Pale', 'dark_outline': True, 'body': 'snow', 'first': 3, 'belly': 'petal_white', 'head': 'petal_white', 'head_first': 1, 'wing': 'snow', 'wing_first': 2, 'tip': 'stone', 'tip_first': 2, 'beak': 'petal_yellow', 'legs': 'stone', 'leg_step': 2, 'stripe': 'stone', 'stripe_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'belly': 'petal_blue', 'belly_first': 2, 'head': 'cloth_blue', 'head_first': 2, 'wing': 'cloth_navy', 'wing_first': 1, 'tip': 'petal_yellow', 'tip_first': 1, 'beak': 'petal_yellow', 'legs': 'cloth_navy', 'leg_step': 2, 'stripe': 'petal_yellow', 'stripe_first': 1, 'eye': ('petal_yellow', 3), 'crest': 'petal_yellow'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'head': 'petal_yellow', 'head_first': 2, 'wing': 'gold', 'wing_first': 1, 'tip': 'salt', 'tip_first': 2, 'beak': 'salt', 'legs': 'brass', 'leg_step': 1, 'stripe': 'brass', 'stripe_first': 1, 'eye': ('ink', 0), 'crest': 'marble'},
]
PELICAN_FORMS = [
    {'name': 'common', 'dark_outline': True, 'body': 'cloth_white', 'first': 1, 'belly': 'petal_white', 'head': 'cloth_white', 'head_first': 2, 'wing': 'cloth_white', 'wing_first': 2, 'tip': 'cloth_black', 'beak': 'cloth_orange', 'beak_first': 2, 'pouch': 'cloth_orange', 'pouch_first': 1, 'legs': 'cloth_orange', 'leg_step': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'stone_warm', 'first': 2, 'belly': 'salt', 'head': 'stone_warm', 'head_first': 3, 'wing': 'stone_warm', 'wing_first': 1, 'tip': 'cloth_black', 'beak': 'cloth_orange', 'beak_first': 2, 'pouch': 'cloth_orange', 'pouch_first': 1, 'legs': 'cloth_orange', 'leg_step': 1, 'eye': ('ink', 0), 'bars': 'bark', 'bar_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'head': 'obsidian', 'head_first': 2, 'wing': 'obsidian', 'wing_first': 1, 'tip': 'petal_blue', 'tip_first': 1, 'beak': 'petal_blue', 'beak_first': 1, 'pouch': 'magic_blue', 'pouch_first': 0, 'legs': 'petal_blue', 'leg_step': 0, 'eye': ('petal_yellow', 2)},
    {'name': 'Bloom', 'body': 'leaf_blossom', 'first': 3, 'belly': 'fur_cream', 'head': 'leaf_blossom', 'head_first': 4, 'wing': 'leaf_blossom', 'wing_first': 2, 'tip': 'leaf', 'tip_first': 2, 'beak': 'cloth_orange', 'beak_first': 2, 'pouch': 'cloth_orange', 'pouch_first': 1, 'legs': 'cloth_orange', 'leg_step': 1, 'eye': ('ink', 0), 'crest': 'leaf'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'head': 'gold', 'head_first': 2, 'wing': 'gold', 'wing_first': 1, 'tip': 'salt', 'tip_first': 2, 'beak': 'salt', 'beak_first': 1, 'pouch': 'petal_yellow', 'pouch_first': 1, 'legs': 'brass', 'leg_step': 1, 'eye': ('ink', 0), 'crest': 'marble'},
]

SPECIES = {'salt_gull': (GULL, GULL_FORMS, bird_frames), 'reed_heron': (HERON, HERON_FORMS, bird_frames), 'harbor_pelican': (PELICAN, PELICAN_FORMS, bird_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
