# 0.92.0 (cr4): the bosses of the deep ruins and of the Sealed Vault, which guard no island: the Broodmother, the Iron Warden, the Deep
# Wyrm, the Pale Scholar and the Hollow King. 96 px frames, 15 frames x 5 forms.
# THE BROODMOTHER: a spider the size of a cart: a great swollen abdomen marked with red and crowned with spikes, a pale egg sac bound to its
#   spinnerets, a cephalothorax with a cluster of red eyes and two white fangs; eight long jointed legs, four a side, the far four darker.
# THE IRON WARDEN: a walking prison of riveted iron: a helm with a blue-lit visor slit, a barred cage for a chest with blue light behind the
#   bars, pauldrons like bells, rust in the seams, huge gauntlets; it was built to keep something in.
# THE DEEP WYRM: an old dragon of the deep, a serpent body coiled in a pool of lava with its long neck reared in an S, a horned head with
#   swept fins, orange spines down its back, a jaw full of fire.
# THE PALE SCHOLAR: the ghost of a teacher, an owl of pale frost in a scholar's cap with a golden tassel, great round eyes that glow, a
#   heavy book held under one wing, a ragged ghostly hem below the body.
# THE HOLLOW KING: what the relics kept asleep: a tall king in black robes edged with gold, a high golden crown, a hollow face with two
#   burning golden eyes, a long golden staff topped with a ring; a crack of gold light down his breast.
from art92_cr4_rig import *

S = 96; G = 93


# ================================================================== THE BROODMOTHER
def _spider_leg(c, mat, hip, knee, foot, w, far):
    """A spider's leg: up from the body to a high knee, then down to a fine point on the ground."""
    m = limb(c, [hip, knee], [w + 1.0, w], mat, far=far, shade='flat', lit=0.5)
    m |= limb(c, [knee, ((knee[0] + foot[0]) / 2.0, (knee[1] + foot[1]) / 2.0), foot], [w, w * 0.8, w * 0.5], mat, far=far, shade='flat', lit=0.45)
    return m


def brood_side(f, k=1.0, dy=0, step=0, crouch=0.0, pounce=0.0, fangs=0.0, squint=False, rear=0.0):
    """crouch: gathered low for the leap; pounce: thrown forward, front legs reaching; rear: the front lifted (fangs bared)."""
    cx = 50.0 + pounce * 4.0; cy = 62.0 + dy + crouch * 5.0 - pounce * 4.0; layers = []
    ab = (cx - 18.0, cy - 4.0 - rear * 2.0); th = (cx + 4.0, cy + 2.0 - rear * 5.0)
    sw = (3.0 if step % 2 else -3.0) if step else 0.0
    # 1. the far legs
    c0 = SC(S, k, 2); lg0 = c0.mat(f['leg'], 3, f.get('leg_first'))
    for i, (kx, fx) in enumerate(((-8, -20), (-2, -8), (6, 12), (13, 24))):
        s_ = sw if i % 2 == 0 else -sw
        reach = pounce * (4.0 if i >= 2 else -3.0)
        _spider_leg(c0, lg0, (th[0] - 2.0 + i * 1.0, th[1] - 1.0), (th[0] + kx + s_ * 0.5 + reach * 0.5, th[1] - 14.0 + crouch * 4.0 - (rear * 6 if i >= 2 else 0)), (th[0] + fx + s_ + reach, G - (2 if s_ > 1 else 0) - (pounce * 10 if i == 3 else 0)), 2.4, True)
    layers.append(flat(c0))
    # 2. the body: the egg sac, the abdomen, the cephalothorax
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); mk = c.mat(f['mark'], 3, f.get('mark_first')); eg = c.mat(f['egg'], 3, f.get('egg_first'))
    sp = c.mat(f['spike'], 3, f.get('spike_first'))
    sac = c.ellipse(ab[0] - 15.0, ab[1] + 6.0, 7.0, 6.4); c.sphere(sac, eg, ab[0] - 17, ab[1] + 3, 8, 7, amb=0.35)
    for (dx_, dy_) in ((-17, 4), (-13, 7), (-16, 9)): c.thin_line([(ab[0] + dx_, ab[1] + dy_), (ab[0] + dx_ + 2.6, ab[1] + dy_ - 0.8)], PAL.col(f['egg'], 1))      # the silk wrapping
    abd = c.ellipse(ab[0], ab[1], 16.0, 12.0); c.sphere(abd, bd, ab[0] - 5, ab[1] - 5, 17, 13)
    for (dx_, dy_, r_) in ((-6, -4, 2.6), (0, -6, 3.0), (6, -4, 2.4), (-2, 1, 2.2), (4, 1, 2.0)):
        c.sphere(c.ellipse(ab[0] + dx_, ab[1] + dy_, r_ * 1.2, r_) & abd, mk, ab[0] + dx_ - 1, ab[1] + dy_ - 1, r_ + 1, r_ + 1, amb=0.4)
    for (dx_, h_, a_) in ((-10, 4.0, 125), (-5, 5.0, 108), (0, 5.4, 95), (5, 5.0, 82), (10, 4.0, 65)):
        b_ = (ab[0] + dx_, ab[1] - 11.0 + abs(dx_) * 0.35); ar = math.radians(a_); shard(c, sp, b_, (b_[0] + math.cos(ar) * h_, b_[1] - math.sin(ar) * h_), 2.8)
    cep = c.ellipse(th[0], th[1], 10.0, 7.5); c.sphere(cep, bd, th[0] - 3, th[1] - 4, 11, 8)
    head = c.ellipse(th[0] + 9.0, th[1] + 0.5 - rear * 1.0, 5.6, 5.0); c.sphere(head, bd, th[0] + 7, th[1] - 2, 6, 6)
    eye = PAL.col(*f['eye'])
    for (dx_, dy_) in ((8.0, -3.0), (10.0, -3.6), (12.0, -2.6), (9.0, -1.2), (11.6, -0.8)):
        if squint: c.put(th[0] + dx_, th[1] + dy_ + 1.0 - rear, PAL.col('ink', 1))
        else: c.put(th[0] + dx_, th[1] + dy_ - rear, eye)
    fg = c.mat(f['fang'], 3, f.get('fang_first'))
    for (dx_, far_) in ((11.0, True), (13.0, False)):
        a_ = math.radians(-70 - fangs * 40); b_ = (th[0] + dx_, th[1] + 3.6 - rear)
        tube(c, bez(b_, (b_[0] + 1.5, b_[1] + 2.0), (b_[0] + 1.0 + math.cos(a_) * 2.0, b_[1] + 4.0 - math.sin(a_) * 2.0 + fangs * 1.0), 5), 1.4, 0.5, fg, amb=0.35 if far_ else 0.5)
    layers.append(flat(c))
    # 3. the near legs
    c2 = SC(S, k, 4); lg = c2.mat(f['leg'], 3, f.get('leg_first'))
    for i, (kx, fx) in enumerate(((-10, -24), (-3, -10), (6, 15), (14, 27))):
        s_ = -sw if i % 2 == 0 else sw
        reach = pounce * (4.0 if i >= 2 else -3.0)
        _spider_leg(c2, lg, (th[0] - 1.0 + i * 1.5, th[1] + 1.0), (th[0] + kx + s_ * 0.5 + reach * 0.5, th[1] - 12.0 + crouch * 4.0 - (rear * 7 if i >= 2 else 0)), (th[0] + fx + s_ + reach, G - (2 if s_ > 1 else 0) - (pounce * 12 if i == 3 else 0)), 2.8, False)
    layers.append(flat(c2))
    return compose(layers)


def brood_front(f, k=1.0, step=0, back=False):
    mid = 48.0; cy = 62.0; layers = []
    c0 = SC(S, k, 2); lg0 = c0.mat(f['leg'], 3, f.get('leg_first'))
    for sgn in (-1, 1):
        for j in range(4):
            up = 2 if (step and (j + (1 if sgn > 0 else 0) + step) % 2 == 0) else 0
            _spider_leg(c0, lg0, (mid + sgn * 6.0, cy), (mid + sgn * (14.0 + j * 5.0), cy - 16.0 + j * 3.0 - up), (mid + sgn * (20.0 + j * 6.0), G - up), 2.6, j % 2 == 1)
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); mk = c.mat(f['mark'], 3, f.get('mark_first')); sp = c.mat(f['spike'], 3, f.get('spike_first')); eg = c.mat(f['egg'], 3, f.get('egg_first'))
    abd = c.ellipse(mid, cy - 9.0, 15.0, 12.0); c.sphere(abd, bd, mid - 5, cy - 14, 16, 13)
    for (dx_, h_, a_) in ((-9, 4.0, 125), (-4, 5.0, 105), (0, 5.4, 90), (4, 5.0, 75), (9, 4.0, 55)):
        b_ = (mid + dx_, cy - 20.0 + abs(dx_) * 0.3); ar = math.radians(a_); shard(c, sp, b_, (b_[0] + math.cos(ar) * h_, b_[1] - math.sin(ar) * h_), 2.8)
    if back:
        for (dx_, dy_, r_) in ((-6, -12, 2.6), (6, -12, 2.6), (0, -7, 3.0)): c.sphere(c.ellipse(mid + dx_, cy + dy_, r_ * 1.2, r_), mk, mid + dx_ - 1, cy + dy_ - 1, r_ + 1, r_ + 1, amb=0.4)
        c.sphere(c.ellipse(mid, cy + 2.0, 7.0, 6.0), eg, mid - 2, cy, 8, 7, amb=0.35)
    else:
        cep = c.ellipse(mid, cy + 3.0, 9.0, 6.5); c.sphere(cep, bd, mid - 3, cy, 10, 7)
        for (dx_, dy_) in ((-3, 0), (3, 0), (-1.4, -1.4), (1.4, -1.4), (-4.6, 1.4), (4.6, 1.4)): c.put(mid + dx_ - (0 if dx_ > 0 else 1), cy + 2 + dy_, PAL.col(*f['eye']))
        fg = c.mat(f['fang'], 3, f.get('fang_first'))
        for sgn in (-1, 1): tube(c, bez((mid + sgn * 2.4, cy + 7.0), (mid + sgn * 3.0, cy + 10.0), (mid + sgn * 1.4, cy + 12.0), 5), 1.4, 0.5, fg, amb=0.45)
    layers.append(flat(c))
    return compose(layers)


def brood_frames(f, k=1.0):
    B = lambda **kw: brood_side(f, k, **kw)
    return [B(), B(dy=1, fangs=0.4), B(step=1), B(step=0, dy=-1), B(step=2), B(step=0, dy=-1, fangs=0.3),
            B(crouch=1.0, fangs=0.6), B(pounce=1.0, fangs=1.0), B(rear=0.6, squint=True), B(crouch=1.4, rear=0.8, fangs=1.0), B(pounce=0.5, fangs=0.5),
            brood_front(f, k, 0), brood_front(f, k, 1), brood_front(f, k, 0, back=True), brood_front(f, k, 1, back=True)]


# ================================================================== THE IRON WARDEN
def warden_side(f, k=1.0, dy=0, legs=(3, -3), lift=(0, 0), arm_n=0.0, arm_f=0.0, raise_=0.0, lean=0.0, glow=0, squint=False):
    cx = 48.0 + lean * 2.0; hip_y = 64.0 + dy; sh_y = 34.0 + dy + lean; layers = []
    def leg(c, mat, x, dx, up, far):
        foot = (x + dx, G - up)
        limb(c, [(x, hip_y), (x + dx * 0.5 + 1.0, (hip_y + G) / 2.0 - up * 0.5), (foot[0], foot[1] - 4.0)], [8.0, 7.0, 7.4], mat, far=far, shade='flat', lit=0.5)
        c.fill(c.rrect(foot[0] - 5.0, foot[1] - 5.0, foot[0] + 7.0, foot[1] + 1.0, 2), mat, 0.42 - (0.18 if far else 0))
        c.fill(c.rect(x + dx * 0.5 - 3.0, (hip_y + G) / 2.0 - 2.0 - up * 0.5, x + dx * 0.5 + 5.0, (hip_y + G) / 2.0 + 1.0 - up * 0.5), mat, 0.6 - (0.18 if far else 0))   # the knee plate
    def arm(c, mat, sx, sy, swing, far):
        if raise_ > 0: el = (sx + 2.0, sy - 10.0 * raise_); hand = (sx + 4.0, sy - 22.0 * raise_)
        else:
            a = math.radians(8.0 + swing * 30.0); el = (sx + math.sin(a) * 12.0, sy + math.cos(a) * 12.0); hand = (el[0] + math.sin(a * 1.2) * 11.0, el[1] + math.cos(a * 1.2) * 11.0)
        limb(c, [(sx, sy), el, hand], [7.0, 6.0, 6.0], mat, far=far, shade='flat', lit=0.5)
        c.sphere(c.rrect(hand[0] - 5.0, hand[1] - 3.5, hand[0] + 5.0, hand[1] + 6.0, 2), mat, hand[0] - 2, hand[1] - 2, 6, 6, amb=0.3 - (0.15 if far else 0))   # the gauntlet
        return hand
    c0 = SC(S, k, 2); ir0 = c0.mat(f['body'], 3, f.get('first'))
    leg(c0, ir0, cx - 4.0, legs[1], lift[1], True); arm(c0, ir0, cx - 6.0, sh_y + 3.0, arm_f, True)
    layers.append(flat(c0))
    c = SC(S, k, 3); ir = c.mat(f['body'], 3, f.get('first')); gl = c.mat(f['glow'], 3, f.get('glow_first')); rs = c.mat(f['rust'], 2, f.get('rust_first'))
    leg(c, ir, cx + 3.0, legs[0], lift[0], False)
    c.sphere(c.rrect(cx - 11.0, hip_y - 8.0, cx + 11.0, hip_y + 3.0, 3), ir, cx - 4, hip_y - 6, 12, 6)                  # the hips
    body = c.rrect(cx - 12.0, sh_y, cx + 13.0, hip_y - 4.0, 4); c.sphere(body, ir, cx - 4, sh_y + 2, 15, 18)
    cage = c.rrect(cx + 1.0, sh_y + 7.0, cx + 12.0, hip_y - 11.0, 2); c.fill(cage, gl, 0.55 + 0.25 * glow)                  # the barred cage in its chest
    for x_ in (3.5, 6.5, 9.5): c.fill(c.rect(cx + x_, sh_y + 7.0, cx + x_ + 1.4, hip_y - 11.0), ir, 0.35)
    for (x_, y_) in ((-8, 6), (-4, 14), (-9, 20), (6, 3)): c.fill(c.ellipse(cx + x_, sh_y + y_, 1.6, 1.0) & body, rs, 0.5)            # rust in the seams
    for (x_, y_) in ((-10, 2), (-10, 26), (10, 2)): c.put(cx + x_, sh_y + y_, PAL.col(f['body'], -1))                                  # rivets
    hx, hy = cx + 3.0 + lean, sh_y - 5.0
    helm = c.rrect(hx - 6.0, hy - 7.0, hx + 6.0, hy + 5.0, 3); c.sphere(helm, ir, hx - 2, hy - 5, 7, 7)
    c.fill(c.rect(hx - 1.0, hy - 2.0, hx + 6.0, hy), gl, 0.75 + 0.2 * glow)                                                         # the visor slit
    if squint: c.fill(c.rect(hx - 1.0, hy - 1.0, hx + 6.0, hy), ir, 0.2)
    hn = c.mat(f['horn'], 3, f.get('horn_first'))
    tube(c, bez((hx - 2.0, hy - 6.0), (hx - 6.0, hy - 9.0), (hx - 8.0, hy - 14.0), 6), 1.6, 0.6, hn, amb=0.4)
    layers.append(flat(c))
    c2 = SC(S, k, 4); ir2 = c2.mat(f['body'], 3, f.get('first'))
    c2.sphere(c2.ellipse(cx - 1.0, sh_y + 3.0, 7.0, 6.0), ir2, cx - 3, sh_y, 8, 7)                                                    # the bell of a pauldron
    arm(c2, ir2, cx - 1.0, sh_y + 5.0, arm_n, False)
    layers.append(flat(c2))
    return compose(layers)


def warden_front(f, k=1.0, step=0, back=False):
    mid = 48.0; hip_y = 64.0; sh_y = 34.0; c = SC(S, k, 3)
    ir = c.mat(f['body'], 3, f.get('first')); gl = c.mat(f['glow'], 3, f.get('glow_first')); rs = c.mat(f['rust'], 2, f.get('rust_first')); hn = c.mat(f['horn'], 3, f.get('horn_first'))
    for kk, sgn in enumerate((-1, 1)):
        up = 2 if kk == step % 2 else 0; x = mid + sgn * 7.0
        limb(c, [(x, hip_y), (x, G - 4 - up)], [8.0, 7.4], ir, shade='flat', lit=0.5 if sgn < 0 else 0.42)
        c.fill(c.rrect(x - 5.0, G - 5.0 - up, x + 5.0, G + 1.0 - up, 2), ir, 0.42)
    c.sphere(c.rrect(mid - 12.0, hip_y - 8.0, mid + 12.0, hip_y + 3.0, 3), ir, mid - 4, hip_y - 6, 12, 6)
    body = c.rrect(mid - 15.0, sh_y, mid + 15.0, hip_y - 4.0, 4); c.sphere(body, ir, mid - 5, sh_y + 2, 17, 18)
    if not back:
        c.fill(c.rrect(mid - 7.0, sh_y + 7.0, mid + 7.0, hip_y - 11.0, 2), gl, 0.6 + 0.2 * step)
        for x_ in (-4.5, -1.0, 2.5): c.fill(c.rect(mid + x_, sh_y + 7.0, mid + x_ + 1.6, hip_y - 11.0), ir, 0.35)
    for (x_, y_) in ((-11, 6), (9, 14), (-8, 22)): c.fill(c.ellipse(mid + x_, sh_y + y_, 1.6, 1.0) & body, rs, 0.5)
    for kk, sgn in enumerate((-1, 1)):
        sw = (1 if kk == step % 2 else -1) * 1.0; sx = mid + sgn * 17.0
        c.sphere(c.ellipse(sx, sh_y + 3.0, 6.5, 5.5), ir, sx - 2, sh_y, 7, 6)
        limb(c, [(sx, sh_y + 6.0), (sx + sgn * 1.5, sh_y + 17.0), (sx + sgn * 1.5, sh_y + 27.0 + sw)], [7.0, 6.0, 6.0], ir, shade='flat', lit=0.5 if sgn < 0 else 0.42)
        c.sphere(c.rrect(sx + sgn * 1.5 - 5.0, sh_y + 26.0 + sw, sx + sgn * 1.5 + 5.0, sh_y + 35.0 + sw, 2), ir, sx - 1, sh_y + 27, 6, 6, amb=0.3)
    hy = sh_y - 5.0
    for sgn in (-1, 1): tube(c, bez((mid + sgn * 4.0, hy - 6.0), (mid + sgn * 8.0, hy - 9.0), (mid + sgn * 9.0, hy - 14.0), 6), 1.6, 0.6, hn, amb=0.4)
    c.sphere(c.rrect(mid - 7.0, hy - 7.0, mid + 7.0, hy + 5.0, 3), ir, mid - 2, hy - 5, 8, 7)
    if not back: c.fill(c.rect(mid - 5.0, hy - 2.0, mid + 5.0, hy), gl, 0.8)
    return finish(c)


def warden_frames(f, k=1.0):
    W = lambda **kw: warden_side(f, k, **kw)
    return [W(), W(dy=1, glow=1), W(legs=(7, -6), arm_n=-0.5, arm_f=0.5), W(dy=-1, legs=(1, -1), lift=(0, 4), glow=1), W(legs=(-6, 7), arm_n=0.5, arm_f=-0.5), W(dy=-1, legs=(-1, 1), lift=(4, 0), glow=1),
            W(raise_=0.8, lean=-1.0, glow=1), W(arm_n=1.7, arm_f=1.4, lean=1.5, legs=(7, -4)), W(lean=-1.5, squint=True, arm_n=-0.4), W(raise_=1.0, lean=-1.6, glow=1), W(arm_n=1.1, arm_f=0.9, lean=1.0),
            warden_front(f, k, 0), warden_front(f, k, 1), warden_front(f, k, 0, back=True), warden_front(f, k, 1, back=True)]


# ================================================================== THE DEEP WYRM
def wyrm_side(f, k=1.0, rise=0.0, lunge=0.0, jaw=0.0, sway=0.0, squint=False, glow=0, fire=False):
    cx = 40.0; layers = []
    c0 = SC(S, k, 2); lv = c0.mat(f['pool'], 4, f.get('pool_first'))
    pool = c0.ellipse(cx + 2.0, G - 2.4, 28.0, 4.2); c0.sphere(pool, lv, cx - 6, G - 5, 28, 5, amb=0.45 + 0.15 * glow)
    c0.thin_line([(cx - 16, G - 3), (cx - 8, G - 2)], PAL.col(f['pool'], -1)); c0.thin_line([(cx + 10, G - 2), (cx + 18, G - 3)], PAL.col(f['pool'], -1))
    layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first')); sp = c.mat(f['spike'], 3, f.get('spike_first'))
    coil = c.ellipse(cx, G - 8.0, 20.0, 7.0) | c.ellipse(cx - 6.0, G - 13.0, 12.0, 6.0)
    c.sphere(coil, bd, cx - 6, G - 16, 20, 8)
    c.thin_line([(cx - 18.0, G - 10.0), (cx - 6.0, G - 16.0), (cx + 8.0, G - 12.0)], PAL.col(f['body'], 0))
    for (x_, y_) in ((-14, -13), (-7, -18), (0, -17), (8, -14), (15, -12)): shard(c, sp, (cx + x_, G + y_ + 2.0), (cx + x_ - 1.5, G + y_ - 3.5), 3.0)
    hx = cx + 20.0 + lunge * 10.0 + sway; hy = 34.0 - rise * 8.0 + lunge * 10.0
    neck = bez((cx + 10.0, G - 12.0), (cx + 30.0 + sway - lunge * 4.0, G - 30.0 - rise * 4.0), (hx - 4.0, hy + 4.0), 16)
    nm = tube(c, neck, 6.0, 4.6, bd, amb=0.25)
    for i in range(2, len(neck) - 1, 2):
        q = neck[i]; c.fill(c.ellipse(q[0] + 2.0, q[1] + 1.0, 3.0, 2.0) & nm, bl, 0.55)
    for i in range(1, len(neck) - 2, 3):
        q = neck[i]; shard(c, sp, (q[0] - 3.0, q[1] - 2.0), (q[0] - 7.0, q[1] - 5.0), 3.0)
    layers.append(flat(c))
    ch = SC(S, k, 4); bdh = ch.mat(f['body'], 3, f.get('first')); blh = ch.mat(f['belly'], 3, f.get('belly_first')); hn = ch.mat(f['horn'], 3, f.get('horn_first')); fn = ch.mat(f['fin'], 3, f.get('fin_first'))
    ang = math.radians(-18.0 - lunge * 25.0 + rise * 15.0); d = (math.cos(ang), -math.sin(ang)); n = (-d[1], d[0])
    hs = 1.12 + 0.2 * min(rise, 1.4)                                               # 0.92.1: the head a little bigger, more so as it rears (it looked small on the thick neck)
    def P_(t, o): return (hx + (d[0] * t + n[0] * o) * hs, hy + (d[1] * t + n[1] * o) * hs)
    for (o, ln, a_) in ((-2.0, 9.0 * hs, 150), (0.0, 7.0 * hs, 165)):                # swept fins behind the head
        b_ = P_(-4, o - 3.0); ar = math.radians(a_) + ang
        ch.face(ch.poly([b_, (b_[0] + math.cos(ar) * ln, b_[1] - math.sin(ar) * ln), (b_[0] + math.cos(ar + 0.5) * ln * 0.6, b_[1] - math.sin(ar + 0.5) * ln * 0.6), P_(-2, o + 1.0)]), fn, (-0.3, -0.6, 0.7), amb=0.4)
    upper = ch.poly([P_(-6, -5.0), P_(6, -5.2), P_(15, -2.0), P_(15.6, 0.8), P_(-4, 1.6)]); ch.sphere(upper, bdh, hx - 2, hy - 4, 11, 5)
    jo = jaw * 5.5
    lower = ch.poly([P_(-4, 1.8), P_(14, 1.0 + jo), P_(13, 3.6 + jo), P_(-3, 5.0)]); ch.sphere(lower, blh, hx, hy + 2, 10, 4, amb=0.3)
    if jaw > 0.05:
        fm = ch.mat(f['maw'], 4, f.get('maw_first', 1)); ch.fill(ch.poly([P_(-2, 1.4), P_(14.5, 0.6), P_(13.4, 1.2 + jo), P_(-2, 2.8)]), fm, 0.85)
        for t_ in (3.0, 7.0, 11.0): q = P_(t_, 1.0); ch.face(ch.poly([(q[0] - 0.7, q[1] - 0.4), (q[0] + 0.7, q[1] - 0.4), (q[0] + n[0] * 1.8, q[1] + n[1] * 1.8)]), ch.mat('salt', 2, 2), (0, -0.4, 1), amb=0.6)
    if fire:
        fl = ch.mat(f['maw'], 4, f.get('maw_first', 1)); q = P_(17, 1.0 + jo * 0.5)
        fm2 = ch.poly([(q[0] - 1, q[1] - 2), (q[0] + 7, q[1] - 4), (q[0] + 11, q[1]), (q[0] + 7, q[1] + 4), (q[0] - 1, q[1] + 2)]) & ch.rect(0, 0, S - 3, S)
        ch.sphere(fm2, fl, q[0] + 2, q[1], 8, 4, amb=0.6); ch.fill(ch.ellipse(q[0] + 2.0, q[1], 2.4, 1.4) & fm2, fl, 1.0)
    for (o, l_) in ((-4.0, 8.0), (-2.0, 6.0)):
        b_ = P_(-2.0 + (o + 4.0), -5.0); tube(ch, bez(b_, (b_[0] - 3.0, b_[1] - 3.0), (b_[0] - l_, b_[1] - 4.0), 6), 1.5, 0.5, hn, amb=0.45)
    e = P_(4.0, -2.6)
    if squint: ch.thin_line([(e[0] - 1.5, e[1]), (e[0] + 1.5, e[1] + 0.5)], PAL.col('ink', 1))
    else: ch.put(e[0], e[1], PAL.col(*f['eye'])); ch.put(e[0] + 1, e[1], PAL.col(*f['eye']))
    layers.append(flat(ch))
    return compose(layers)


def wyrm_front(f, k=1.0, step=0, back=False):
    cx = 48.0; layers = []
    c0 = SC(S, k, 2); lv = c0.mat(f['pool'], 4, f.get('pool_first'))
    c0.sphere(c0.ellipse(cx, G - 2.4, 26.0, 4.2), lv, cx - 6, G - 5, 26, 5, amb=0.45 + 0.15 * step); layers.append(flat(c0))
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first')); sp = c.mat(f['spike'], 3, f.get('spike_first'))
    hn = c.mat(f['horn'], 3, f.get('horn_first')); fn = c.mat(f['fin'], 3, f.get('fin_first'))
    c.sphere(c.ellipse(cx, G - 8.0, 22.0, 7.0), bd, cx - 6, G - 14, 22, 8)
    sw = 2.0 if step else -2.0
    neck = bez((cx, G - 12.0), (cx - sw, 60.0), (cx + sw * 0.5, 36.0), 12); nm = tube(c, neck, 6.0, 5.0, bd, amb=0.25)
    if not back:
        for i in range(1, len(neck), 2): q = neck[i]; c.fill(c.ellipse(q[0], q[1], 3.4, 1.8) & nm, bl, 0.55)
    else:
        for i in range(1, len(neck) - 1, 2): q = neck[i]; shard(c, sp, (q[0], q[1]), (q[0] + (1 if i % 4 else -1), q[1] - 4.0), 3.0)
    hy = 32.0; hx = cx + sw * 0.5
    for sgn in (-1, 1):
        c.face(c.poly([(hx + sgn * 4.0, hy - 2.0), (hx + sgn * 12.0, hy - 8.0), (hx + sgn * 9.0, hy + 1.0)]), fn, (sgn * 0.4, -0.5, 0.7), amb=0.4)
        tube(c, bez((hx + sgn * 3.0, hy - 5.0), (hx + sgn * 6.0, hy - 9.0), (hx + sgn * 7.0, hy - 14.0), 6), 1.5, 0.5, hn, amb=0.45)
    c.sphere(c.ellipse(hx, hy, 7.0, 6.0), bd, hx - 2, hy - 3, 8, 7)
    if not back:
        c.face(c.poly([(hx - 4.0, hy + 2.0), (hx + 4.0, hy + 2.0), (hx + 2.6, hy + 7.0), (hx - 2.6, hy + 7.0)]), bl, (0, 0.3, 1), amb=0.45)
        for sgn in (-1, 1): c.put(hx + sgn * 3.0 - (1 if sgn < 0 else 0), hy - 1.0, PAL.col(*f['eye'])); c.put(hx + sgn * 3.0, hy - 1.0, PAL.col(*f['eye']))
    layers.append(flat(c))
    return compose(layers)


def wyrm_frames(f, k=1.0):
    Wy = lambda **kw: wyrm_side(f, k, **kw)
    return [Wy(), Wy(rise=0.3, glow=1, sway=1.0), Wy(sway=-2.0), Wy(rise=0.2, sway=0.0, glow=1), Wy(sway=2.0), Wy(rise=0.2, sway=0.0, glow=1),
            Wy(rise=1.0, jaw=0.6, glow=1, sway=-2.0), Wy(lunge=0.8, jaw=1.0, fire=True), Wy(rise=0.4, sway=-3.0, squint=True), Wy(rise=1.4, jaw=1.0, glow=1, sway=-3.0), Wy(lunge=0.5, jaw=0.6),
            wyrm_front(f, k, 0), wyrm_front(f, k, 1), wyrm_front(f, k, 0, back=True), wyrm_front(f, k, 1, back=True)]


# ================================================================== THE PALE SCHOLAR
def owl_side(f, k=1.0, dy=0, wing=0.0, book_up=0.0, squint=False, glow=0, lean=0.0, hem=0, front=False, back=False):
    """wing: the free wing raised (0 folded, 1 thrown up to cast). book_up: the book held out open."""
    cx = 48.0 + lean; cy = 50.0 + dy; layers = []
    c = SC(S, k, 3); bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['belly'], 3, f.get('belly_first')); wg = c.mat(f['wing'], 3, f.get('wing_first'))
    cap = c.mat(f['cap'], 3, f.get('cap_first')); tz = c.mat(f['tassel'], 3, f.get('tassel_first')); bk = c.mat(f['book'], 3, f.get('book_first')); pg = c.mat('ui_paper', 2, 3)
    # the ghostly hem below the body, ragged into points
    pts = [(cx - 11.0, cy + 18.0)]
    for i in range(7): pts.append((cx - 11.0 + i * 22.0 / 6.0, G - 5.0 + (3.0 if (i + hem) % 2 else 0.0)))
    pts.append((cx + 11.0, cy + 18.0))
    c.sphere(c.poly(pts), bd, cx - 3, cy + 18, 12, 10, amb=0.2)
    body = c.ellipse(cx, cy + 6.0, 12.0, 17.0); c.sphere(body, bd, cx - 4, cy - 4, 14, 18)
    if not back:
        c.sphere(c.ellipse(cx + (3.0 if not front else 0.0), cy + 9.0, 7.5 if not front else 8.0, 12.0) & body, bl, cx, cy + 4, 8, 12, amb=0.45)
        for yy in (cy + 3.0, cy + 8.0, cy + 13.0): c.thin_line([(cx - 4.0 + (3 if not front else 0), yy), (cx + 4.0 + (3 if not front else 0), yy + 1.0)], PAL.col(f['belly'], 1))     # the barred breast
    # the head: round, a face disc, great glowing eyes, a hooked beak, ear tufts, the scholar's cap
    hy = cy - 15.0; hx = cx + (2.0 if not (front or back) else 0.0)
    for sgn in ((-1, 1) if (front or back) else (-1,)):
        c.face(c.poly([(hx + sgn * 6.0 - 1.4, hy - 6.0), (hx + sgn * 8.5, hy - 12.0), (hx + sgn * 6.0 + 1.8, hy - 5.0)]), bd, (sgn * 0.3, -0.6, 0.7), amb=0.35)
    c.sphere(c.ellipse(hx, hy, 10.0, 9.0), bd, hx - 3, hy - 3, 11, 10)
    if not back:
        disc = c.ellipse(hx + (2.0 if not front else 0), hy + 1.0, 7.5 if front else 6.0, 7.0); c.sphere(disc, bl, hx, hy, 8, 8, amb=0.5)
        ey = c.mat(f['eye_ring'], 3, f.get('eye_ring_first'))
        for ex in ((hx - 3.4, hx + 3.4) if front else (hx + 4.0,)):
            c.sphere(c.ellipse(ex, hy, 2.8, 2.8), ey, ex - 1, hy - 1, 3, 3, amb=0.6 + 0.2 * glow)
            if squint: c.thin_line([(ex - 2.0, hy), (ex + 2.0, hy)], PAL.col('ink', 1))
            else: c.put(ex, hy, PAL.col(*f['eye'])); c.put(ex + 1, hy, PAL.col(*f['eye']))
        bx_ = hx + (7.6 if not front else 0.0)
        c.fill(c.poly([(bx_ - 1.4, hy + 2.0), (bx_ + 1.6, hy + 2.6), (bx_, hy + 6.0)]), c.mat(f['beak'], 2, f.get('beak_first')), 0.6)
    # the mortarboard: a square board and a cap, the gold tassel hanging
    c.sphere(c.rrect(hx - 7.0, hy - 11.0, hx + 6.0, hy - 6.0, 2), cap, hx - 2, hy - 10, 7, 4)
    c.face(c.poly([(hx - 12.0, hy - 11.0), (hx + 1.0, hy - 15.0), (hx + 12.0, hy - 11.0), (hx - 1.0, hy - 8.0)]), cap, (-0.2, -0.9, 0.4), amb=0.45)
    tz_end = (hx + 10.0 - lean, hy - 4.0 + dy * 0.5)
    c.thin_line([(hx + 1.0, hy - 12.0), (hx + 10.0, hy - 11.0), tz_end], PAL.col(f['tassel'], 2))
    c.fill(c.ellipse(tz_end[0], tz_end[1] + 1.0, 1.2, 2.0), tz, 0.6)
    layers.append(flat(c))
    c2 = SC(S, k, 4); wg2 = c2.mat(f['wing'], 3, f.get('wing_first')); bk2 = c2.mat(f['book'], 3, f.get('book_first')); pg2 = c2.mat('ui_paper', 2, 3)
    if front or back:
        for sgn in (-1, 1):
            c2.sphere(c2.poly([(cx + sgn * 9.0, cy - 6.0), (cx + sgn * 14.0, cy + 6.0 - (wing * 10 if sgn > 0 else 0)), (cx + sgn * 12.0, cy + 18.0), (cx + sgn * 8.0, cy + 14.0)]), wg2, cx + sgn * 10, cy, 5, 10, amb=0.3)
        if not back:
            c2.sphere(c2.rrect(cx - 6.0, cy + 8.0, cx + 6.0, cy + 15.0, 1), bk2, cx - 2, cy + 9, 6, 4); c2.fill(c2.rect(cx - 5.0, cy + 8.0, cx + 5.0, cy + 9.0), pg2, 0.7)
    else:
        bx0, by0 = cx + 6.0 + book_up * 6.0, cy + 6.0 - book_up * 6.0                  # the book under the near wing, held out to read from when it casts
        if book_up > 0.3:
            c2.face(c2.poly([(bx0 - 6.0, by0 - 3.0), (bx0, by0 - 1.0), (bx0, by0 + 4.0), (bx0 - 6.0, by0 + 2.0)]), pg2, (-0.3, -0.5, 0.8), amb=0.6)
            c2.face(c2.poly([(bx0, by0 - 1.0), (bx0 + 6.0, by0 - 3.0), (bx0 + 6.0, by0 + 2.0), (bx0, by0 + 4.0)]), pg2, (0.3, -0.5, 0.8), amb=0.5)
            c2.thin_line([(bx0 - 4.5, by0), (bx0 - 1.0, by0 + 1.0)], PAL.col('ink', 2)); c2.thin_line([(bx0 + 1.0, by0 + 1.0), (bx0 + 4.5, by0)], PAL.col('ink', 2))
        else:
            c2.sphere(c2.rrect(bx0 - 4.0, by0, bx0 + 5.0, by0 + 10.0, 1), bk2, bx0, by0 + 2, 5, 6); c2.fill(c2.rect(bx0 + 4.0, by0 + 1.0, bx0 + 5.0, by0 + 9.0), pg2, 0.7)
        wa = wing
        c2.sphere(c2.poly([(cx - 4.0, cy - 7.0), (cx + 6.0 - wa * 4.0, cy - 6.0 - wa * 12.0), (cx + 10.0 - wa * 2.0, cy + 6.0 - wa * 14.0), (cx + 4.0, cy + 18.0 - wa * 6.0), (cx - 6.0, cy + 14.0)]), wg2, cx, cy, 8, 12, amb=0.3)
        for yy in (cy + 4.0, cy + 9.0):
            c2.thin_line([(cx - 3.0, yy - wa * 6.0), (cx + 5.0 - wa * 2.0, yy - 2.0 - wa * 9.0)], PAL.col(f['wing'], 1))
    layers.append(flat(c2))
    return compose(layers)


def owl_frames(f, k=1.0):
    O = lambda **kw: owl_side(f, k, **kw)
    return [O(), O(dy=1, hem=1, glow=1), O(lean=1.0, hem=0), O(dy=-1, hem=1), O(lean=-1.0, hem=0), O(dy=-1, hem=1),
            O(wing=0.7, book_up=1.0, glow=1, lean=-1.0), O(wing=1.0, book_up=1.0, glow=1, lean=1.5, hem=1), O(dy=1, squint=True, lean=-2.0), O(wing=1.0, book_up=1.0, glow=1, lean=-2.0, dy=-2), O(wing=0.4, book_up=0.6, lean=0.5),
            O(front=True), O(front=True, dy=1, hem=1, glow=1), O(back=True), O(back=True, dy=1, hem=1)]


# ================================================================== THE HOLLOW KING
def king_side(f, k=1.0, dy=0, sway=0.0, staff=8.0, thrust=0.0, raise_=0.0, squint=False, blaze=0, lean=0.0, front=False, back=False):
    cx = 48.0 + lean; sh_y = 32.0 + dy; waist = 50.0 + dy; layers = []
    c0 = SC(S, k, 2); cp = c0.mat(f['cape'], 3, f.get('cape_first'))
    w_b = 17.0
    c0.sphere(c0.poly([(cx - 9.0, sh_y + 1.0), (cx + 8.0, sh_y + 1.0), (cx + w_b * 0.6 + sway, G + 0.6), (cx - w_b - sway - (3 if not (front or back) else 0), G + 0.6), (cx - w_b * 0.8, G - 6.0)]), cp, cx - 4, sh_y, 14, 30, amb=0.2)
    layers.append(flat(c0))
    c = SC(S, k, 3); rb = c.mat(f['body'], 3, f.get('first')); tr = c.mat(f['trim'], 3, f.get('trim_first')); fc = c.mat(f['face'], 2, f.get('face_first'))
    cw = c.mat(f['crown'], 3, f.get('crown_first')); gl = c.mat(f['glow'], 3, f.get('glow_first'))
    robe = c.poly([(cx - 8.0, sh_y), (cx + 7.0, sh_y), (cx + 10.0 + sway * 0.5, waist + 6.0), (cx + 13.0 + sway, G - 1.0), (cx - 13.0 - sway, G - 1.0), (cx - 10.0, waist + 6.0)])
    c.sphere(robe, rb, cx - 4, sh_y + 4, 14, 32)
    c.fill(c.poly([(cx + 13.0 + sway, G - 3.4), (cx - 13.0 - sway, G - 3.4), (cx - 13.0 - sway, G - 1.0), (cx + 13.0 + sway, G - 1.0)]), tr, 0.6)          # the gold hem
    if not back:
        mx = cx + (3.0 if not front else 0.0)
        c.fill(c.poly([(mx - 1.2, sh_y + 2.0), (mx + 1.2, sh_y + 2.0), (mx + 1.6, G - 3.4), (mx - 1.6, G - 3.4)]), tr, 0.55)                                 # the gold seam down the front
        c.fill(c.poly([(mx, sh_y + 5.0), (mx + 2.0, sh_y + 10.0), (mx, sh_y + 16.0), (mx - 2.0, sh_y + 10.0)]), gl, 0.7 + 0.2 * blaze)                         # the crack of light in his breast
    for sgn in ((-1, 1) if (front or back) else (1,)):                                                                                                  # pauldrons edged in gold
        px_ = cx + sgn * 7.0 if (front or back) else cx + 1.0
        c.sphere(c.ellipse(px_, sh_y + 2.0, 6.0, 4.0), rb, px_ - 2, sh_y, 6, 4); c.fill(c.ellipse(px_, sh_y + 4.6, 5.6, 1.2), tr, 0.6)
    hx, hy = cx + (2.0 if not (front or back) else 0.0) + lean * 0.3, sh_y - 7.0
    c.sphere(c.ellipse(hx, hy, 5.0, 6.0), rb, hx - 1, hy - 2, 6, 7)                                                                                      # the hood
    if not back:
        c.fill(c.ellipse(hx + (1.6 if not front else 0.0), hy + 1.0, 3.6, 4.4), fc, 0.2)                                                                  # the hollow face
        for ex in ((hx + 1.0, hx + 3.4) if not front else (hx - 1.8, hx + 1.8)):
            if squint: c.put(ex, hy + 0.6, PAL.col(f['glow'], 2))
            else: c.put(ex, hy, PAL.col(*f['eye'])); c.put(ex, hy + 1, PAL.col(*f['eye']))
    for (dx_, h_) in ((-4.0, 6.0), (-1.4, 8.0), (1.4, 8.0), (4.0, 6.0)):
        shard(c, cw, (hx + dx_ * 0.9, hy - 4.6), (hx + dx_ * 1.1, hy - 4.6 - h_ - blaze), 2.6)
    c.fill(c.rrect(hx - 5.0, hy - 6.0, hx + 5.0, hy - 3.6, 1), cw, 0.6)
    layers.append(flat(c))
    c2 = SC(S, k, 4); rb2 = c2.mat(f['body'], 3, f.get('first')); tr2 = c2.mat(f['trim'], 3, f.get('trim_first')); st = c2.mat(f['staff'], 3, f.get('staff_first')); gl2 = c2.mat(f['glow'], 3, f.get('glow_first'))
    if front or back:
        sx = cx + 12.0; limb(c2, [(cx + 8.0, sh_y + 2.0), (sx, sh_y + 9.0), (sx, sh_y + 15.0)], [3.6, 3.0, 2.8], rb2, shade='flat', lit=0.45)
        limb(c2, [(sx, G - 1.0), (sx, sh_y - 16.0)], [2.0, 2.0], st, shade='flat', lit=0.6)
        rc = (sx, sh_y - 19.0); c2.fill(c2.ellipse(rc[0], rc[1], 3.6, 3.6) & ~c2.ellipse(rc[0], rc[1], 1.8, 1.8), st, 0.6); c2.fill(c2.ellipse(rc[0], rc[1], 1.6, 1.6), gl2, 0.8)
        limb(c2, [(cx - 8.0, sh_y + 2.0), (cx - 11.0, sh_y + 10.0), (cx - 10.0, sh_y + 16.0)], [3.6, 3.0, 2.8], rb2, shade='flat', lit=0.5)
    else:
        if raise_ > 0: hand = (cx + 5.0, sh_y - 8.0 * raise_)
        elif thrust > 0: hand = (cx + 8.0 + 6.0 * thrust, sh_y + 4.0 - 2.0 * thrust)
        else: hand = (cx + 9.0, sh_y + 12.0)
        limb(c2, [(cx + 2.0, sh_y + 2.0), ((cx + 2.0 + hand[0]) / 2.0 + 0.5, (sh_y + 2.0 + hand[1]) / 2.0 + 1.0), hand], [3.8, 3.2, 3.0], rb2, shade='flat', lit=0.55)
        c2.fill(c2.ellipse(hand[0] - 0.6, hand[1] - 1.0, 2.6, 1.0), tr2, 0.6)
        ang = math.radians(90.0 - staff - thrust * 70.0); d = (math.cos(ang), -math.sin(ang)); up_len = 20.0 - 4.0 * raise_
        bot = (hand[0] - d[0] * 15.0, hand[1] - d[1] * 15.0); topp = (hand[0] + d[0] * up_len, hand[1] + d[1] * up_len)
        limb(c2, [bot, topp], [2.0, 2.0], st, shade='flat', lit=0.6)
        rc = (topp[0] + d[0] * 3.0, topp[1] + d[1] * 3.0)
        c2.fill(c2.ellipse(rc[0], rc[1], 3.6, 3.6) & ~c2.ellipse(rc[0], rc[1], 1.8, 1.8), st, 0.6); c2.fill(c2.ellipse(rc[0], rc[1], 1.6, 1.6), gl2, 0.8 + 0.2 * blaze)
    layers.append(flat(c2))
    return compose(layers)


def king_frames(f, k=1.0):
    K = lambda **kw: king_side(f, k, **kw)
    return [K(), K(dy=1, blaze=1), K(sway=-1.0, staff=10.0), K(dy=-1, staff=8.0), K(sway=1.0, staff=6.0), K(dy=-1, staff=8.0),
            K(raise_=0.7, lean=-1.5, blaze=1), K(thrust=1.0, lean=2.0, blaze=1, sway=-1.0), K(staff=25.0, lean=-2.0, squint=True, sway=1.0), K(raise_=1.0, lean=-2.0, blaze=1), K(thrust=0.6, lean=1.0),
            K(front=True), K(front=True, dy=1, sway=1.0, blaze=1), K(back=True), K(back=True, dy=1, sway=1.0)]


# ------------------------------------------------------------------ forms (data/creatures.json order: '', Wildmark, Pale or Dusk, an element, Gilded)
BROOD_FORMS = [
    {'name': 'common', 'body': 'obsidian', 'first': 1, 'leg': 'obsidian', 'leg_first': 1, 'mark': 'magic_red', 'mark_first': 1, 'egg': 'fur_cream', 'egg_first': 2, 'spike': 'magic_red', 'spike_first': 1, 'fang': 'salt', 'fang_first': 2, 'eye': ('magic_red', 3)},
    {'name': 'Wildmark', 'body': 'coal', 'first': 1, 'leg': 'coal', 'leg_first': 0, 'mark': 'ember', 'mark_first': 1, 'egg': 'fur_cream', 'egg_first': 2, 'spike': 'ember', 'spike_first': 1, 'fang': 'salt', 'fang_first': 2, 'eye': ('magic_red', 3)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'leg': 'petal_white', 'leg_first': 1, 'mark': 'cloth_pink', 'mark_first': 2, 'egg': 'salt', 'egg_first': 2, 'spike': 'cloth_pink', 'spike_first': 2, 'fang': 'marble', 'fang_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Ember', 'body': 'rust', 'first': 0, 'leg': 'rust', 'leg_first': 0, 'mark': 'fire', 'mark_first': 2, 'egg': 'cloth_orange', 'egg_first': 2, 'spike': 'fire', 'spike_first': 2, 'fang': 'fur_cream', 'fang_first': 2, 'eye': ('fire', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'leg': 'brass', 'leg_first': 1, 'mark': 'petal_white', 'mark_first': 2, 'egg': 'petal_white', 'egg_first': 2, 'spike': 'petal_white', 'spike_first': 2, 'fang': 'petal_white', 'fang_first': 2, 'eye': ('magic_red', 3)},
]
WARDEN_FORMS = [
    {'name': 'common', 'body': 'iron', 'first': 1, 'glow': 'magic_blue', 'glow_first': 2, 'rust': 'rust', 'rust_first': 2, 'horn': 'steel', 'horn_first': 2},
    {'name': 'Wildmark', 'body': 'slate', 'first': 2, 'glow': 'magic_teal', 'glow_first': 2, 'rust': 'rust', 'rust_first': 1, 'horn': 'slate', 'horn_first': 3},
    {'name': 'Pale', 'body': 'silver', 'first': 1, 'glow': 'cloth_pink', 'glow_first': 2, 'rust': 'clay', 'rust_first': 3, 'horn': 'marble', 'horn_first': 2},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'glow': 'petal_yellow', 'glow_first': 2, 'rust': 'adamant', 'rust_first': 2, 'horn': 'petal_yellow', 'horn_first': 2},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'glow': 'petal_white', 'glow_first': 2, 'rust': 'brass', 'rust_first': 1, 'horn': 'petal_white', 'horn_first': 2},
]
WYRM_FORMS = [
    {'name': 'common', 'body': 'rust', 'first': 1, 'belly': 'cloth_orange', 'belly_first': 2, 'spike': 'fire', 'spike_first': 2, 'horn': 'fur_cream', 'horn_first': 2, 'fin': 'ember', 'fin_first': 1,
     'pool': 'lava', 'pool_first': 2, 'maw': 'fire', 'maw_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Wildmark', 'body': 'leather', 'first': 1, 'belly': 'cloth_yellow', 'belly_first': 2, 'spike': 'leaf', 'spike_first': 3, 'horn': 'fur_cream', 'horn_first': 2, 'fin': 'leaf', 'fin_first': 2,
     'pool': 'lava', 'pool_first': 2, 'maw': 'fire', 'maw_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 2, 'belly': 'ui_slate', 'belly_first': 2, 'spike': 'magic_blue', 'spike_first': 2, 'horn': 'magic_blue', 'horn_first': 2, 'fin': 'magic_blue', 'fin_first': 1,
     'pool': 'magic_blue', 'pool_first': 1, 'maw': 'magic_blue', 'maw_first': 1, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'water', 'first': 4, 'belly': 'salt', 'belly_first': 2, 'spike': 'ice', 'spike_first': 2, 'horn': 'salt', 'horn_first': 3, 'fin': 'ice', 'fin_first': 2,
     'pool': 'ice', 'pool_first': 1, 'maw': 'ice', 'maw_first': 1, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 2, 'spike': 'petal_white', 'spike_first': 2, 'horn': 'petal_white', 'horn_first': 2, 'fin': 'brass', 'fin_first': 2,
     'pool': 'lava', 'pool_first': 2, 'maw': 'fire', 'maw_first': 1, 'eye': ('ink', 0)},
]
OWL_FORMS = [
    {'name': 'common', 'body': 'ice', 'first': 1, 'belly': 'snow', 'belly_first': 5, 'wing': 'ice', 'wing_first': 0, 'cap': 'cloth_navy', 'cap_first': 1, 'tassel': 'gold', 'tassel_first': 2,
     'book': 'cloth_navy', 'book_first': 1, 'beak': 'gold', 'beak_first': 2, 'eye_ring': 'magic_teal', 'eye_ring_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Wildmark', 'body': 'snow', 'first': 2, 'belly': 'snow', 'belly_first': 5, 'wing': 'slate', 'wing_first': 2, 'cap': 'ink', 'cap_first': 1, 'tassel': 'gold', 'tassel_first': 2,
     'book': 'cloth_red', 'book_first': 1, 'beak': 'gold', 'beak_first': 2, 'eye_ring': 'magic_teal', 'eye_ring_first': 2, 'eye': ('cloth_navy', 0)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'belly': 'salt', 'belly_first': 3, 'wing': 'petal_white', 'wing_first': 0, 'cap': 'stone', 'cap_first': 2, 'tassel': 'marble', 'tassel_first': 2,
     'book': 'stone', 'book_first': 2, 'beak': 'cloth_pink', 'beak_first': 2, 'eye_ring': 'cloth_pink', 'eye_ring_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'ground_crystal', 'first': 3, 'belly': 'cloth_blue', 'belly_first': 3, 'wing': 'cloth_navy', 'wing_first': 2, 'cap': 'ink', 'cap_first': 1, 'tassel': 'petal_yellow', 'tassel_first': 2,
     'book': 'adamant', 'book_first': 1, 'beak': 'petal_yellow', 'beak_first': 2, 'eye_ring': 'petal_yellow', 'eye_ring_first': 2, 'eye': ('ink', 0)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'belly': 'petal_yellow', 'belly_first': 3, 'wing': 'brass', 'wing_first': 1, 'cap': 'brass', 'cap_first': 0, 'tassel': 'petal_white', 'tassel_first': 2,
     'book': 'brass', 'book_first': 0, 'beak': 'petal_white', 'beak_first': 2, 'eye_ring': 'petal_white', 'eye_ring_first': 2, 'eye': ('ink', 0)},
]
KING_FORMS = [
    {'name': 'common', 'body': 'obsidian', 'first': 1, 'cape': 'ink', 'cape_first': 1, 'trim': 'magic_gold', 'trim_first': 1, 'face': 'ink', 'face_first': 0, 'crown': 'gold', 'crown_first': 2,
     'glow': 'magic_gold', 'glow_first': 2, 'staff': 'gold', 'staff_first': 2, 'eye': ('magic_gold', 3)},
    {'name': 'Wildmark', 'body': 'ink', 'first': 1, 'cape': 'cloth_navy', 'cape_first': 0, 'trim': 'gold', 'trim_first': 2, 'face': 'ink', 'face_first': 0, 'crown': 'gold', 'crown_first': 1,
     'glow': 'fire', 'glow_first': 3, 'staff': 'gold', 'staff_first': 1, 'eye': ('fire', 4)},
    {'name': 'Pale', 'body': 'petal_white', 'first': 1, 'cape': 'stone', 'cape_first': 3, 'trim': 'marble', 'trim_first': 2, 'face': 'stone', 'face_first': 1, 'crown': 'marble', 'crown_first': 2,
     'glow': 'cloth_pink', 'glow_first': 2, 'staff': 'silver', 'staff_first': 2, 'eye': ('petal_red', 1)},
    {'name': 'Storm', 'body': 'slate', 'first': 0, 'cape': 'cloth_navy', 'cape_first': 0, 'trim': 'magic_blue', 'trim_first': 2, 'face': 'ink', 'face_first': 0,      # 0.92.1: the data names this form Storm (it was drawn as Ember)
     'crown': 'petal_yellow', 'crown_first': 2, 'glow': 'petal_yellow', 'glow_first': 2, 'staff': 'steel', 'staff_first': 2, 'eye': ('petal_yellow', 4)},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'cape': 'brass', 'cape_first': 1, 'trim': 'petal_white', 'trim_first': 2, 'face': 'brass', 'face_first': 0, 'crown': 'petal_white', 'crown_first': 2,
     'glow': 'petal_white', 'glow_first': 2, 'staff': 'petal_white', 'staff_first': 2, 'eye': ('salt', 4)},
]
SPECIES = {'boss_broodmother': (BROOD_FORMS, brood_frames, 'cave'), 'boss_iron_warden': (WARDEN_FORMS, warden_frames, 'cave'), 'boss_wyrm': (WYRM_FORMS, wyrm_frames, 'cave'),
           'boss_lich_owl': (OWL_FORMS, owl_frames, 'cave'), 'boss_final': (KING_FORMS, king_frames, 'cave')}


def rows(sid, k=1.0):
    forms, fn, _ = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid); preview(sid, rs, SPECIES[sid][0], SPECIES[sid][2]); summary(sid, rs)
