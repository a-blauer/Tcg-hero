# 0.92.0 (cr2): the Tidelands' furred, finned and many-legged: the Surf Otter (32 px) and the Shore Seal (48 px) of the Saltwind Coast,
# and Sporehollow's Puff Moth (32 px), Gill Spider (48 px) and Mold Crawler (its lesser monster, an enemy, 32 px).
# SURF OTTER: a long supple body like a thick sausage, the back arched a little, on FOUR short legs with webbed paws; a thick tail half the
#   body's length tapering from a broad root; a short neck, a round head flat on top, a broad pale muzzle, a dark button nose, long
#   whiskers, two very small round ears set low. Face, throat and chest pale; the rest dark brown.
# SHORE SEAL: a smooth plump torpedo of a body lying on its belly, thickest at the chest, tapering to the tail, head and tail both lifted a
#   little like a banana; a small round head with no outer ears, a short whiskered muzzle, very large dark eyes; TWO short fore flippers at
#   the sides of the chest pressed to the ground; TWO hind flippers together at the tail pointing back. Grey with darker spots, pale
#   underneath. It humps along (the galumph) and slams down with its fore flipper.
# PUFF MOTH: a moth like a ball of down, on the wing: a small head, a round thorax and a short round abdomen, all downy; two short feathery
#   antennae; SIX thin legs tucked under the thorax; FOUR wings rooted on TOP of the thorax (a broad rounded forewing and a smaller
#   hindwing each side) held in a shallow V and beating; a pale green band across each. Cream-white. It hovers low: drawn off the ground.
# GILL SPIDER: two body parts: a small front part carrying the head and ALL EIGHT legs, a large round abdomen behind shaped and coloured
#   like a mushroom cap (domed, teal, pale gill lines round its lower half). Each leg rises to a high knee and comes down to the ground, the
#   front pair reaching forward, the back pair back. Two large eyes in front, two small ones outside them; two fangs pointing down.
# MOLD CRAWLER: the husk of a big ant driven by the mold that ate it: a head, a narrow thorax, a round abdomen, thin waists; SIX long thin
#   legs from the thorax, bent sharply up at the knee; two long jaws; two bent antennae; dull eyes; its back furred with soft lumps of pale
#   green mold; five thin fungus STALKS growing straight up out of it, each with a small glowing knob, the tallest from the back of its head.
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away. Side frames face right.
from art92_cr2_rig import *
from art92_cr2_serpents import body_tube


# ------------------------------------------------------------------ surf otter (32)
def otter_side(f, k=1.0, step=None, bob=0.0, lean=0.0, head=(0.0, 0.0), mouth=False, squint=False, crouch=0.0, arch=0.0, tail=0.0):
    S = 32; G = 29; layers = []
    cx = 15.0 + lean; by = G - 5.2 + bob + crouch
    st = step if step is not None else None
    def legs(c, mat, far):
        out = []
        for j, (hx, ph) in enumerate(((cx + 5.6, 0.0), (cx - 4.6, 0.5))):
            if far: hx += 1.2; ph += 0.5
            if st is None: dx, up = (0.6 if j == 0 else -0.4), 0.0
            else: a = (st + ph) * 2 * math.pi; dx = math.cos(a) * 1.6; up = max(0.0, math.sin(a)) * 1.2
            top = (hx, by + 1.6); ft = (hx + dx, G - 0.6 - up)
            limb(c, [top, ft], [2.2, 2.0], mat, far=far)
            c._put(c.ellipse(ft[0] + 0.8, ft[1], 1.3, 0.7) & c.rect(0, 0, S, G + 0.6), mat, np.full((c.h, c.w), 0.42 - (0.2 if far else 0)))
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first')); legs(c0, bd0, True); layers.append(flat(c0))
    c = SC(S, k, 4)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['pale'], 2, f.get('pale_first', ramp_len(f['pale']) - 3))
    # the thick tail tapering from a broad root, then the sausage of a body, the back arched a little
    tpts = bez((cx - 6.0, by + 0.2), (cx - 9.0, by + 1.0 - tail), (cx - 12.0, G - 2.0 - tail * 1.4), 8)
    body_tube(c, tpts, [2.2 - 1.3 * t for t in np.linspace(0, 1, 8)], bd)
    spine = [(cx - 6.0 + 12.0 * t, by - (1.0 + arch) * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]
    body_tube(c, spine, [3.0 + 0.3 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)], bd, belly=None)
    hx, hy = cx + 8.4 + head[0], by - 2.6 + head[1]
    body_tube(c, [(cx + 5.4, by - 0.6), (hx - 1.0, hy + 0.6)], [2.8, 2.4], bd)
    hm = c.ellipse(hx, hy, 3.0, 2.6)
    c.sphere(hm, bd, hx - 1.0, hy - 1.6, 3.6, 3.2, amb=0.3)
    # the pale face, throat and chest
    c.sphere((c.ellipse(hx + 1.4, hy + 0.8, 2.4, 1.8) | c.ellipse(cx + 5.4, by + 1.0, 2.2, 2.0)) & (hm | c.ellipse(cx + 5.4, by, 3.4, 3.4)), bl, hx, hy - 1, 4, 4, amb=0.5)
    c.put(hx - 1.4, hy - 2.4, PAL.col(f['body'], 1)); c.put(hx - 0.4, hy - 2.6, PAL.col(f['body'], 1))     # the tiny round ear, set low
    c.put(hx + 3.0, hy + 0.2, PAL.col('ink', 0))                                                           # the button nose
    if mouth: c.put(hx + 2.4, hy + 1.8, PAL.col('berry', 1)); c.put(hx + 1.6, hy + 1.8, PAL.col('ink', 1))
    if squint: c.put(hx + 0.6, hy - 0.6, PAL.col('ink', 1)); c.put(hx + 1.4, hy - 0.6, PAL.col('ink', 1))
    else: c.put(hx + 1.0, hy - 0.8, PAL.col(*f['eye']))
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for x in (cx - 3.4, cx, cx + 3.4): c.fill(c.poly([(x, by - 3.6), (x + 1.4, by - 3.6), (x + 0.6, by + 0.4), (x - 0.8, by + 0.4)]) & c.ellipse(cx, by - 0.4, 7, 3.4), sd, 0.45)
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2)
        for x in (cx - 3.0, cx + 0.6): c.face(c.poly([(x - 1.0, by - 2.6), (x, by - 5.6), (x + 1.2, by - 2.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 1.6, hy - 1.8), (hx - 2.4, hy - 4.6), (hx - 0.4, hy - 2.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    c2 = SC(S, k, 5); bd2 = c2.mat(f['body'], 3, f.get('first')); legs(c2, bd2, False); layers.append(flat(c2))
    img = compose(layers)
    a = np.array(img); wc = PAL.col(f['pale'], -1)                       # long whiskers from the muzzle
    for (dy, ln) in ((0.6, 2), (1.4, 2)):
        x0, y0 = int(c.X(hx + 3.2)), int(c.Y(hy + dy))
        for i in range(1, ln + 1):
            if 0 <= x0 + i < a.shape[1] and a[y0, x0 + i, 3] == 0: a[y0, x0 + i, :3] = wc; a[y0, x0 + i, 3] = 255
    return Image.fromarray(a, 'RGBA')


def otter_view(f, k=1.0, step=0, away=False):
    """Toward you: sitting up low, a round head on a pear of a body, small ears at its sides, a pale muzzle and chest, dark eyes just
    above the muzzle, a dark nose; away: the brown back, the ears, the thick tail out behind on the ground. No taller than it is side on."""
    S = 32; G = 29; c = SC(S, k, 4)
    bd = c.mat(f['body'], 3, f.get('first')); bl = c.mat(f['pale'], 2, f.get('pale_first', ramp_len(f['pale']) - 3))
    mid = 15.0; up = 1.0 if step else 0.0
    by = G - 4.2; hy = G - 10.0 - up * 0.3
    for s_ in (-1, 1):                                                   # short legs, the feet turned out
        lift = 1.0 if (step and s_ > 0) else 0.0
        limb(c, [(mid + s_ * 2.0, by + 1.6), (mid + s_ * 2.8, G - 0.6 - lift)], [2.2, 2.0], bd, far=away)
    if away:                                                             # the tail first: out behind it, on the ground
        body_tube(c, [(mid, by + 1.0), (mid + (1.2 if step else -1.2), G - 1.6), (mid + (3.4 if step else -3.4), G - 0.8)], [2.6, 1.8, 1.0], bd)
    body = c.ellipse(mid, by, 4.4, 4.0)
    c.sphere(body, bd, mid - 1.6, by - 2.6, 5, 5, amb=0.3)
    for s_ in (-1, 1): c.sphere(c.ellipse(mid + s_ * 3.0, hy - 1.8, 1.2, 1.1), bd, mid + s_ * 3.0 - 0.4, hy - 2.4, 1.4, 1.4, amb=0.25)     # the ears
    hm = c.ellipse(mid, hy, 3.6, 3.0)
    c.sphere(hm, bd, mid - 1.2, hy - 2.0, 4.0, 3.6, amb=0.3)
    if not away:
        c.sphere(c.ellipse(mid, by + 0.4, 2.6, 3.2) & body, bl, mid - 1, by - 1.6, 3, 4, amb=0.5)            # the pale chest
        c.sphere(c.ellipse(mid, hy + 1.2, 2.6, 1.7) & hm, bl, mid - 0.6, hy, 3, 2.2, amb=0.5)               # the muzzle
        for ex in (mid - 2.0, mid + 1.0): c.put(ex, hy - 0.8, PAL.col(*f['eye']))
        c.put(mid - 0.5, hy + 0.4, PAL.col('ink', 0))                                                     # the nose
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 1.2 - 0.8, hy - 2.4), (mid + s_ * 1.6, hy - 4.2), (mid + s_ * 1.2 + 0.8, hy - 2.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def otter_frames(f, k=1.0):
    O = lambda **kw: otter_side(f, k, **kw)
    return [O(), O(head=(0.0, 0.6), tail=0.6),
            O(step=0.0, arch=0.4), O(step=0.25, bob=-0.6, arch=0.8, tail=0.6), O(step=0.5, arch=0.4), O(step=0.75, bob=-0.6, arch=0.8, tail=0.6),
            O(crouch=1.0, head=(-1.0, 1.0), lean=-0.4, arch=1.0, tail=0.8), O(lean=0.4, head=(1.0, -0.4), mouth=True, arch=-0.4), O(lean=0.0, head=(-1.0, -0.6), squint=True, tail=1.2),
            O(crouch=1.6, head=(-1.4, 1.4), lean=0.0, arch=1.4, tail=1.0), O(lean=0.0, head=(0.6, 0.0), mouth=True),
            otter_view(f, k, 0), otter_view(f, k, 1), otter_view(f, k, 0, True), otter_view(f, k, 1, True)]


# ------------------------------------------------------------------ shore seal (48)
def seal_side(f, k=1.0, hump=0.0, front_up=0.0, rear_up=0.0, head=(0.0, 0.0), squint=False, slap=0.0, lean=0.0, mouth=False):
    """hump: the middle of the body raised (the galumph); front_up / rear_up: the chest or the tail end lifted; slap: the fore flipper
    thrown out and down."""
    S = 48; G = 46; c = SC(S, k, 3)                                    # G one below the feet row: its belly (not an outline) lies on row 44, as its front view does
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    fl = c.mat(f.get('flipper', f['body']), 3, f.get('flipper_first', f.get('first')))
    x0 = 8.0 + lean; x1 = 33.6 + lean
    spine = []
    for t in np.linspace(0, 1, 14):
        x = x0 + (x1 - x0) * t
        y = G - 4.4 - 2.6 * (t ** 2.2) * 1.0 - 1.4 * ((1 - t) ** 3) - hump * math.sin(math.pi * t) - front_up * t ** 2 - rear_up * (1 - t) ** 2
        spine.append((x, y))
    radii = [1.8 + 4.0 * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.8 for t in np.linspace(0, 1, 14)]
    radii = [min(r, max(1.0, G - 0.6 - y)) for r, (x, y) in zip(radii, spine)]          # lying on its belly, never through the ground
    # the hind flippers together at the tail, pointing back
    tx, ty = spine[0]
    c.face(c.poly([(tx + 1.0, ty - 0.4), (tx - 4.6, ty - 2.6 - rear_up * 0.4), (tx - 3.6, ty + 0.2), (tx - 4.8, ty + 2.4), (tx + 1.0, ty + 1.4)]), fl, (-0.3, -0.5, 0.8), amb=0.35)
    body_tube(c, spine, radii, bd, belly=bl, belly_k=0.45)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, f.get('spot_first', 1))
        for (i, dy, r) in ((4, -0.5, 1.1), (6, -0.7, 0.9), (8, -0.4, 1.2), (10, -0.8, 0.9), (5, 0.4, 0.8)):
            x, y = spine[i]; c.fill(c.ellipse(x, y - radii[i] * (0.5 - dy * 0.4), r, r * 0.8) & c.ellipse(x, y, radii[i], radii[i]), sp, 0.45)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for i in (4, 7, 10): x, y = spine[i]; c.fill(c.rect(x - 0.8, y - radii[i], x + 0.6, y) & c.ellipse(x, y, radii[i], radii[i]), sd, 0.45)
    # the head: small and round, no ears, a short whiskered muzzle, very large dark eyes
    hx, hy = x1 + 2.4 + head[0], spine[-1][1] - 1.6 + head[1]
    hm = c.ellipse(hx, hy, 4.4, 3.8)
    c.sphere(hm, bd, hx - 1.6, hy - 2.4, 5, 4.6, amb=0.3)
    c.sphere(c.ellipse(hx + 3.2, hy + 1.0, 2.2, 1.6), bl, hx + 2, hy, 3, 2.4, amb=0.5)
    c.put(hx + 5.0, hy + 0.4, PAL.col('ink', 0))
    if mouth: c.put(hx + 3.6, hy + 2.6, PAL.col('berry', 1)); c.put(hx + 4.4, hy + 2.4, PAL.col('berry', 1))
    ex, ey = hx + 1.4, hy - 1.4
    if squint: c.put(ex - 1, ey + 0.6, PAL.col('ink', 1)); c.put(ex, ey + 0.6, PAL.col('ink', 1)); c.put(ex + 1, ey + 0.6, PAL.col('ink', 1))
    else:
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, PAL.col(*f['eye']))
        c.put(ex, ey, PAL.col('foam', 1))
    if f.get('fins'):
        fn = c.mat(f['fins'], 2)
        for i in (6, 9): x, y = spine[i]; c.face(c.poly([(x - 2.0, y - radii[i] + 0.6), (x + 0.6, y - radii[i] - 3.0), (x + 1.6, y - radii[i] + 0.6)]), fn, (-0.4, -0.7, 0.5), amb=0.45)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 1.4, hy - 3.0), (hx - 2.6, hy - 6.4), (hx + 0.2, hy - 3.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    # the near fore flipper at the side of the chest, pressed to the ground (or thrown out in the slap)
    i = 10; fx_, fy_ = spine[i]
    if slap <= 0: tip = (fx_ - 3.4, G - 1.0)
    else: tip = (fx_ + 4.0 * slap, G - 1.0 - 3.0 * (1 - slap))
    fm = c.poly([(fx_ - 1.4, fy_ + 0.6), (fx_ + 1.6, fy_ + 1.0), (tip[0] + 1.0, tip[1] + 0.4), (tip[0] - 1.6, tip[1])])
    c.face(fm, fl, (-0.2, -0.4, 0.9), amb=0.32)
    img = finish(c)
    a = np.array(img); wc = PAL.col(f.get('whisker', 'salt'), 2)
    for (dy, ln) in ((0.6, 3), (1.6, 3)):
        x0_, y0_ = int(c.X(hx + 5.2)), int(c.Y(hy + dy))
        for j in range(1, ln + 1):
            if 0 <= x0_ + j < a.shape[1] and 0 <= y0_ < a.shape[0] and a[y0_, x0_ + j, 3] == 0: a[y0_, x0_ + j, :3] = wc; a[y0_, x0_ + j, 3] = 255
    return Image.fromarray(a, 'RGBA')


def seal_view(f, k=1.0, step=0, away=False):
    S = 48; G = 45; c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3)); fl = c.mat(f.get('flipper', f['body']), 3, f.get('flipper_first', f.get('first')))
    mid = 24.0; up = 1.0 if step else 0.0
    for s_ in (-1, 1):                                                   # the fore flippers out at the sides, pressed to the ground
        c.face(c.poly([(mid + s_ * 5.0, G - 5.0), (mid + s_ * 10.0, G - 1.6 - (up if s_ > 0 else 0)), (mid + s_ * 9.0, G - 0.6), (mid + s_ * 4.0, G - 2.4)]), fl, (-0.3 * s_, -0.5, 0.8), amb=0.32)
    body = c.ellipse(mid, G - 6.0 - up * 0.6, 7.6, 6.4) & c.rect(0, 0, S, G + 0.5)
    c.sphere(body, bd, mid - 3, G - 12, 9, 8, amb=0.25)
    if away:
        c.face(c.poly([(mid - 1.0, G - 3.0), (mid - 5.0, G - 0.6), (mid, G - 1.6), (mid + 5.0, G - 0.6), (mid + 1.0, G - 3.0)]), fl, (0, -0.5, 0.9), amb=0.35)
        if f.get('spots'):
            sp = c.mat(f['spots'], 1, f.get('spot_first', 1))
            for (dx, dy) in ((-3, -9), (2, -10), (-1, -6), (4, -6)): c.fill(c.ellipse(mid + dx, G + dy, 1.1, 0.9) & body, sp, 0.45)
    else:
        c.sphere(c.ellipse(mid, G - 4.0, 4.8, 3.6) & body, bl, mid, G - 7, 5, 4, amb=0.5)
        hm = c.ellipse(mid, G - 13.0 - up * 0.6, 4.6, 4.0); c.sphere(hm, bd, mid - 1.6, G - 15.6, 5, 4.6, amb=0.3)
        c.sphere(c.ellipse(mid, G - 11.4, 2.6, 1.8) & hm, bl, mid, G - 12.6, 3, 2.4, amb=0.5)
        for s_ in (-1, 1):
            ex = mid + s_ * 2.2 - (1 if s_ < 0 else 0); ey = G - 14.6
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, PAL.col(*f['eye']))
            c.put(ex, ey, PAL.col('foam', 1))
        c.put(mid - 0.5, G - 12.2, PAL.col('ink', 0))
    if away:
        hm = c.ellipse(mid, G - 13.0, 4.4, 3.8); c.sphere(hm, bd, mid - 1.6, G - 15.6, 5, 4.6, amb=0.3)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 2.0 - 0.9, G - 16.4), (mid + s_ * 2.6, G - 19.4), (mid + s_ * 2.0 + 0.9, G - 16.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def seal_frames(f, k=1.0):
    E = lambda **kw: seal_side(f, k, **kw)
    return [E(), E(head=(0.0, 0.8), front_up=-0.4),
            E(front_up=3.6, lean=0.0), E(hump=2.4, front_up=0.6, lean=0.6), E(rear_up=1.6, lean=1.2), E(lean=1.0, front_up=0.4),   # the galumph: the chest heaved up, a hump, the tail end up
            E(front_up=3.8, head=(-1.0, -0.6), lean=-0.6), E(slap=1.0, head=(1.0, 1.4), mouth=True, lean=1.0), E(squint=True, head=(-1.6, -0.6), rear_up=1.0, lean=-1.0),
            E(front_up=4.6, head=(-1.4, -0.8), lean=-1.0, mouth=True), E(slap=0.6, head=(0.6, 0.8), lean=0.6),       # reared no higher than the galumph lifts it, so the cards show its head
            seal_view(f, k, 0), seal_view(f, k, 1), seal_view(f, k, 0, True), seal_view(f, k, 1, True)]


# ------------------------------------------------------------------ puff moth (32): on the wing, low over the ground
def moth(f, k=1.0, beat=0.0, bob=0.0, lean=0.0, squint=False, view='side', curl=0.0):
    """beat: the wings' stroke (1 up .. -1 down); lean: tips toward where it flies."""
    S = 32; G = 29; c = SC(S, k, 3)
    bd = c.mat(f['body'], 3, f.get('first')); wg = c.mat(f['wing'], 3, f.get('wing_first')); bn = c.mat(f['band'], 2, f.get('band_first', 2))
    cx = 15.0 + lean; cy = G - 9.0 + bob
    legc = PAL.col(f['legs'], f.get('leg_step', 1))
    if view == 'side':
        # three layers: the far wings (darker), the round downy body with its legs, the near wings raised in a shallow V; each wing a
        # broad rounded fan rooted on top of the thorax, a pale green band across it
        def wings(cc, far):
            wg_ = cc.mat(f['wing'], 3, f.get('wing_first')); bn_ = cc.mat(f['band'], 2, f.get('band_first', 2))
            root = (cx + 0.4 - (1.2 if far else 0.0), cy - 2.0)
            up = beat
            tip = (root[0] - 4.4 - (0.8 if far else 0.0), root[1] - 7.0 * up - 1.0 + (1.2 if far else 0.0))
            fwm = cc.poly([(root[0] + 1.2, root[1] + 0.4), (root[0] + 1.6, root[1] - 1.0), tip, (tip[0] - 3.0, tip[1] + 2.4 + 1.2 * up), (root[0] - 2.4, root[1] + 1.2)])
            fwm |= cc.ellipse(tip[0] - 0.6, tip[1] + 1.4, 3.2, 2.6)
            hw_tip = (root[0] - 6.4, root[1] + 2.6 - 1.6 * up)
            hwm = cc.poly([(root[0] - 0.6, root[1] + 0.8), hw_tip, (root[0] - 3.4, root[1] + 3.4)]) | cc.ellipse(hw_tip[0] + 1.2, hw_tip[1], 2.4, 1.8)
            cc.sphere(hwm, wg_, root[0] - 5, root[1] - 2, 6, 6, amb=0.25)
            cc.sphere(fwm, wg_, tip[0] - 1, tip[1] - 2, 7, 7, amb=0.3)
            band = seg_mask(cc, (root[0] - 1.4, root[1] - 0.6 - 2.0 * up), (tip[0] - 1.6, tip[1] + 2.2), 1.6) & fwm
            cc.fill(band, bn_, 0.55)
            return flat(cc)
        layers = [wings(SC(S, k, 2), True)]
        for i in range(3):                                                # six thin legs tucked under the thorax (three show)
            x = cx + 0.8 - i * 1.2; c.thin_line([(x, cy + 2.0), (x - 0.8 + curl, cy + 3.6), (x + 0.4, cy + 4.4)], legc, w=1)
        c.sphere(c.ellipse(cx - 2.6, cy + 0.6, 3.0, 2.6), bd, cx - 4, cy - 1.4, 3.6, 3.2, amb=0.35)            # abdomen
        c.sphere(c.ellipse(cx + 0.4, cy - 0.2, 3.2, 3.0), bd, cx - 1, cy - 2.2, 4, 3.6, amb=0.35)             # thorax
        c.sphere(c.ellipse(cx + 3.2, cy + 0.4, 1.9, 1.8), bd, cx + 2.4, cy - 0.6, 2.4, 2.4, amb=0.35)          # head
        if squint: c.put(cx + 3.6, cy + 0.2, PAL.col('ink', 1)); c.put(cx + 4.4, cy + 0.2, PAL.col('ink', 1))
        else: c.put(cx + 4.0, cy, PAL.col(*f['eye'])); c.put(cx + 4.0, cy + 1, PAL.col(*f['eye']))
        if f.get('crest'):
            cr = c.mat(f['crest'], 2)
            c.face(c.poly([(cx - 3.0, cy - 1.4), (cx - 2.4, cy - 4.0), (cx - 1.4, cy - 1.4)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
        layers.append(flat(c))
        layers.append(wings(SC(S, k, 4), False))
        img = compose(layers)
        a = np.array(img); ac = PAL.col(f['legs'], f.get('leg_step', 1))
        for s_ in (0, 1):                                                 # two short feathery antennae
            pts = line_pts(c.X(cx + 4.0 + s_ * 0.6), c.Y(cy - 1.2), c.X(cx + 6.4 + s_ * 0.6), c.Y(cy - 4.0 - s_ * 0.4))
            for (x, y) in pts:
                if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3] == 0: a[y, x, :3] = ac; a[y, x, 3] = 255
        return Image.fromarray(a, 'RGBA')
    # toward you / away: the wings spread to both sides in a V, the round body between
    mid = 14.5                                                          # over the middle of its side-on box, so the cards show it whole
    for s_ in (-1, 1):
        root = (mid + s_ * 1.6, cy - 1.0); tip = (mid + s_ * 8.0, cy - 3.4 - 3.6 * beat)
        fwm = c.poly([root, (root[0] + s_ * 2.0, root[1] - 2.4 - 1.6 * beat), (tip[0], tip[1] - 1.6), (tip[0] + s_ * 0.8, tip[1] + 1.4), (root[0] + s_ * 2.0, root[1] + 1.6)]) | c.ellipse(tip[0] - s_ * 0.6, tip[1], 2.4, 2.2)
        c.sphere(fwm, wg, mid + s_ * 3 - 2, cy - 5, 7, 6, amb=0.28)
        c.fill(fwm & c.ellipse((root[0] + tip[0]) / 2.0, (root[1] + tip[1]) / 2.0, 1.4, 1.4), bn, 0.6)
        hwm = c.poly([(root[0], root[1] + 0.8), (mid + s_ * 6.0, cy + 2.4), (mid + s_ * 3.0, cy + 3.0)]) | c.ellipse(mid + s_ * 5.2, cy + 2.2, 1.8, 1.4)
        c.sphere(hwm, wg, mid + s_ * 3 - 2, cy - 2, 6, 5, amb=0.22)
    c.sphere(c.ellipse(mid, cy + 0.2, 2.8, 3.4), bd, mid - 1, cy - 1.6, 3.4, 4, amb=0.35)
    for i in (-1, 1):
        c.thin_line([(mid + i * 1.0, cy + 3.0), (mid + i * 1.6, cy + 4.8)], legc, w=1)
    if view == 'front':
        c.sphere(c.ellipse(mid, cy - 2.6, 1.9, 1.7), bd, mid - 0.6, cy - 3.6, 2.4, 2.4, amb=0.35)
        c.put(mid - 1, cy - 2.8, PAL.col(*f['eye'])); c.put(mid + 1, cy - 2.8, PAL.col(*f['eye']))
    img = finish(c)
    a = np.array(img); ac = PAL.col(f['legs'], f.get('leg_step', 1))
    for s_ in (-1, 1):
        for (x, y) in line_pts(c.X(mid + s_ * 0.8), c.Y(cy - 4.0), c.X(mid + s_ * 2.6), c.Y(cy - 7.0)):
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3] == 0: a[y, x, :3] = ac; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def moth_frames(f, k=1.0):
    M = lambda **kw: moth(f, k, **kw)
    return [M(beat=0.8), M(beat=0.3, bob=0.6),
            M(beat=1.0, lean=0.6), M(beat=0.2, bob=-0.6, lean=0.8), M(beat=-0.6, bob=-1.0, lean=0.8), M(beat=0.2, bob=-0.4, lean=0.6),
            M(beat=0.9, lean=-1.0, bob=-0.6, curl=0.6), M(beat=-0.5, lean=1.3, bob=-0.6), M(beat=0.4, lean=-1.4, squint=True, bob=0.4, curl=1.0),
            M(beat=0.9, lean=-1.4, bob=-0.6, curl=0.8), M(beat=-0.4, lean=0.8),
            M(view='front', beat=0.8), M(view='front', beat=-0.4, bob=-0.6), M(view='back', beat=0.8), M(view='back', beat=-0.4, bob=-0.6)]


# ------------------------------------------------------------------ the many-legged: gill spider (48) and mold crawler (32)
def spider(f, k=1.0, step=None, bob=0.0, lean=0.0, crouch=0.0, rear=0.0, squint=False, fangs=0.0, view='side'):
    """step: the walk (0..1, two sets of legs in turn); rear: the front legs raised (the leap's wind-up and the strike); fangs: out."""
    S = 48; G = 45; c = SC(S, k, 3)
    bd = c.mat(f['body'], 3, f.get('first')); ab = c.mat(f['abdomen'], 4, f.get('ab_first')); gl = c.mat(f['gill'], 2, f.get('gill_first', ramp_len(f['gill']) - 3))
    legc = [PAL.col(f['legs'], f.get('leg_step', 1)), PAL.col(f['legs'], f.get('leg_step', 1) + 1)]
    cx = 26.0 + lean; cy = G - 8.6 + bob + crouch
    st = 0.0 if step is None else step
    if view == 'side':
        # legs: eight, all from the front part; each rises to a high knee and comes down to the ground. Far legs first, darker.
        for far in (True, False):
            for i in range(4):
                ph = (0.0 if (i % 2 == 0) == far else 0.5)
                a = (st + ph) * 2 * math.pi; mv = step is not None
                up = (max(0.0, math.sin(a)) * 1.8 if mv else 0.0)
                spread = (-2.4 + i * 1.6)                             # the front pair reaches forward, the back pair back
                hip = (cx + 1.6 - i * 0.6 + (0.6 if far else 0.0), cy + 0.6)
                ft = (cx + 10.0 - i * 6.6 + (math.cos(a) * 1.4 if mv else 0.0) + (1.4 if far else 0.0), G - up)
                if rear > 0 and i == 0: ft = (cx + 9.0, cy - 4.0 * rear); up = 0
                knee = ((hip[0] + ft[0]) / 2.0 + (1.0 if i < 2 else -1.0), min(hip[1], ft[1]) - 6.0 - (1.4 if far else 0.0) + i * 0.4)
                col = legc[0] if far else legc[1]
                c.thin_line([hip, knee], col, w=1); c.thin_line([knee, ft], col, w=1)
        # the abdomen: domed like a mushroom cap, teal, pale gill lines round its lower half
        ax, ay = cx - 8.0, cy - 2.6 - rear * 0.6
        am = c.ellipse(ax, ay, 8.0, 7.2)
        c.sphere(am, ab, ax - 3, ay - 4.6, 9.6, 8.6, amb=0.2)
        for i in range(-3, 4):                                         # gill lines, fanning round the lower half
            x = ax + i * 2.0
            c.fill(seg_mask(c, (x, ay + 1.8), (x + i * 0.5, ay + 6.6), 0.9) & am, gl, 0.6)
        if f.get('crystals'):
            cr = c.mat(f['crystals'], 2)
            for dx in (-3.0, 0.6): c.face(c.poly([(ax + dx - 1.2, ay - 6.0), (ax + dx, ay - 9.6), (ax + dx + 1.4, ay - 6.0)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2); c.face(c.poly([(cx + 0.4, cy - 2.6), (cx - 0.6, cy - 6.0), (cx + 1.8, cy - 2.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        # the front part with the head: two large eyes in front, two small ones outside, two fangs down
        fm = c.ellipse(cx + 1.2, cy - 0.4 - rear * 1.2, 4.4, 3.4)
        c.sphere(fm, bd, cx, cy - 3, 5, 4, amb=0.3)
        ex, ey = cx + 3.8, cy - 1.6 - rear * 1.2
        if squint: c.put(ex, ey + 0.6, PAL.col('ink', 1)); c.put(ex + 1, ey + 0.6, PAL.col('ink', 1))
        else:
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx, ey + dy, PAL.col(*f['eye']))
            c.put(ex + 1, ey, PAL.col('foam', 1)); c.put(ex - 1.4, ey - 1.0, PAL.col(*f['eye']))
        img = finish(c)
        a = np.array(img); fc = PAL.col(f.get('fang', 'bark_pale'), 2)
        for d in (0, 1.4):
            for j in range(2 + int(fangs * 2)):
                x, y = int(c.X(cx + 4.0 + d)), int(c.Y(cy + 1.8 - rear * 1.2 + j))
                if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x, :3] = fc; a[y, x, 3] = 255
        return Image.fromarray(a, 'RGBA')
    mid = 24.0; up_ = 1.0 if step else 0.0
    for s_ in (-1, 1):
        for i in range(4):
            hip = (mid + s_ * 2.0, cy + 0.6)
            ft = (mid + s_ * (6.0 + i * 3.0), G - (up_ if (i + (s_ > 0)) % 2 else 0.0) - i * 0.6)
            knee = (mid + s_ * (4.0 + i * 2.2), cy - 6.0 + i * 0.6)
            col = legc[1] if i < 2 else legc[0]
            c.thin_line([hip, knee], col, w=1); c.thin_line([knee, ft], col, w=1)
    am = c.ellipse(mid, cy - 4.6, 7.2, 6.6)
    c.sphere(am, ab, mid - 3, cy - 9, 9, 8, amb=0.2)
    if view == 'back':
        for i in range(-3, 4):
            x = mid + i * 1.8; c.fill(seg_mask(c, (x, cy - 1.2), (x + i * 0.4, cy + 1.6), 0.9) & am, gl, 0.6)
    else:
        fm = c.ellipse(mid, cy, 4.0, 3.0); c.sphere(fm, bd, mid - 1, cy - 2, 5, 4, amb=0.3)
        for s_ in (-1, 1):
            ex = mid + s_ * 1.4 - (1 if s_ < 0 else 0)
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): c.put(ex + dx - (0 if s_ > 0 else 0), cy - 1.2 + dy, PAL.col(*f['eye']))
            c.put(mid + s_ * 3.4 - (1 if s_ < 0 else 0), cy - 1.6, PAL.col(*f['eye']))
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * 2.0 - 0.9, cy - 10.0), (mid + s_ * 2.6, cy - 13.0), (mid + s_ * 2.0 + 0.9, cy - 10.0)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    img = finish(c)
    if view == 'front':
        a = np.array(img); fc = PAL.col(f.get('fang', 'bark_pale'), 2)
        for s_ in (-0.6, 0.6):
            for j in range(2):
                x, y = int(c.X(mid + s_)), int(c.Y(cy + 2.4 + j))
                if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x, :3] = fc; a[y, x, 3] = 255
        img = Image.fromarray(a, 'RGBA')
    return img


def spider_frames(f, k=1.0):
    P = lambda **kw: spider(f, k, **kw)
    return [P(), P(bob=0.6),
            P(step=0.0), P(step=0.25, bob=-0.6), P(step=0.5), P(step=0.75, bob=-0.6),
            P(crouch=1.6, lean=-1.0, rear=0.4), P(lean=2.0, rear=1.0, fangs=1.0, bob=-2.0), P(lean=-1.6, squint=True, crouch=0.6),
            P(crouch=2.4, lean=-1.6, rear=0.8, fangs=0.5), P(lean=1.0, rear=0.4, fangs=0.6, bob=-0.6),
            P(view='front'), P(view='front', step=1, bob=-0.6), P(view='back'), P(view='back', step=1, bob=-0.6)]


def crawler(f, k=1.0, step=None, bob=0.0, lean=0.0, crouch=0.0, jaws=0.0, squint=False, rear=0.0, view='side'):
    S = 32; G = 29; c = SC(S, k, 3)
    bd = c.mat(f['body'], 3, f.get('first')); mo = c.mat(f['mold'], 2, f.get('mold_first', 2))
    legc = [PAL.col(f['body'], 0), PAL.col(f['body'], 1)]
    cx = 16.0 + lean; cy = G - 5.4 + bob + crouch
    st = 0.0 if step is None else step
    glow = PAL.col(f['glow'], -1); stalk_c = PAL.col(f['stalk'], f.get('stalk_step', 2))
    if view == 'side':
        for far in (True, False):                                      # six legs from the thorax, each bent sharply up at the knee
            for i in range(3):
                ph = 0.0 if ((i % 2 == 0) == far) else 0.5; a = (st + ph) * 2 * math.pi; mv = step is not None
                up = max(0.0, math.sin(a)) * 1.2 if mv else 0.0
                hip = (cx + 0.6 - i * 0.6 + (0.6 if far else 0.0), cy + 0.6)
                ft = (cx + 6.0 - i * 5.6 + (math.cos(a) * 1.2 if mv else 0.0) + (1.0 if far else 0.0), G - up)
                knee = ((hip[0] + ft[0]) / 2.0 + (0.6 if i == 0 else -0.6), cy - 3.0 - (0.8 if far else 0))
                col = legc[0] if far else legc[1]
                c.thin_line([hip, knee], col, w=1); c.thin_line([knee, ft], col, w=1)
        ab = c.ellipse(cx - 6.4, cy - 1.2, 4.6, 3.6); c.sphere(ab, bd, cx - 8, cy - 4, 5, 4, amb=0.3)     # abdomen
        c.sphere(c.ellipse(cx - 2.2, cy - 0.6, 1.2, 1.0), bd, cx - 3, cy - 1.6, 2, 2, amb=0.3)               # waist
        th = c.ellipse(cx + 0.6, cy - 0.4, 2.8, 1.9); c.sphere(th, bd, cx - 0.6, cy - 2, 3.4, 2.6, amb=0.3)   # thorax
        hx, hy = cx + 5.0, cy - 1.8 - rear * 1.6
        hm = c.ellipse(hx, hy, 2.4, 2.1); c.sphere(hm, bd, hx - 1, hy - 1.6, 3, 2.6, amb=0.3)                # head
        # the mold: soft pale-green lumps furring the back
        for (x, y, r) in ((cx - 7.6, cy - 4.2, 1.8), (cx - 5.0, cy - 4.4, 1.6), (cx + 0.2, cy - 2.0, 1.3), (hx - 1.0, hy - 1.8, 1.2)):
            c.sphere(c.ellipse(x, y, r, r * 0.8), mo, x - 0.6, y - 1, r + 0.6, r, amb=0.35)
        if f.get('horns'):
            hn = c.mat(f['horns'], 2); c.face(c.poly([(hx - 0.6, hy - 1.6), (hx - 1.4, hy - 4.2), (hx + 0.4, hy - 1.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        if squint: c.put(hx + 1.0, hy - 0.4, PAL.col('ink', 1))
        else: c.put(hx + 1.0, hy - 0.6, PAL.col(*f['eye']))
        img = finish(c)
        a = np.array(img); jc = PAL.col(f['body'], 1)
        def line(p0, p1, col, only_empty=False):
            for (x, y) in line_pts(int(c.X(p0[0])), int(c.Y(p0[1])), int(c.X(p1[0])), int(c.Y(p1[1]))):
                if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and (not only_empty or a[y, x, 3] == 0): a[y, x, :3] = col; a[y, x, 3] = 255
        line((hx + 2.0, hy + 0.6), (hx + 3.8 + jaws, hy + 1.2 - jaws * 0.6), jc)                             # two long jaws
        line((hx + 2.0, hy + 1.2), (hx + 3.6 + jaws, hy + 2.0 + jaws * 0.8), jc)
        line((hx + 0.6, hy - 1.6), (hx + 2.4, hy - 3.8), jc, True); line((hx + 2.4, hy - 3.8), (hx + 4.2, hy - 3.6), jc, True)     # a bent antenna
        # five thin fungus stalks straight up, each with a glowing knob; the tallest from the back of the head
        for (x, y, h) in ((hx - 1.6, hy - 1.6, 6.0), (cx + 0.6, cy - 2.2, 3.6), (cx - 4.4, cy - 4.2, 3.0), (cx - 7.0, cy - 4.8, 4.4), (cx - 9.4, cy - 3.6, 2.6)):
            line((x, y), (x + 0.2, y - h), stalk_c, True)
            gx, gy = int(c.X(x + 0.2)), int(c.Y(y - h))
            for (dx, dy) in ((0, 0), (0, -1)):
                if 0 <= gx + dx < a.shape[1] and 0 <= gy + dy < a.shape[0]: a[gy + dy, gx + dx, :3] = glow; a[gy + dy, gx + dx, 3] = 255
        return Image.fromarray(a, 'RGBA')
    mid = 16.0; up_ = 1.0 if step else 0.0
    for s_ in (-1, 1):
        for i in range(3):
            hip = (mid + s_ * 1.6, cy); knee = (mid + s_ * (4.0 + i * 1.6), cy - 3.4 + i * 0.4); ft = (mid + s_ * (5.0 + i * 2.2), G - (up_ if (i + (s_ > 0)) % 2 else 0) - i * 0.5)
            c.thin_line([hip, knee], legc[1], w=1); c.thin_line([knee, ft], legc[1], w=1)
    if view == 'front':
        c.sphere(c.ellipse(mid, cy - 1.4, 3.4, 2.6), bd, mid - 1, cy - 3.4, 4, 3.2, amb=0.3)
        hm = c.ellipse(mid, cy - 3.0, 2.4, 2.0); c.sphere(hm, bd, mid - 1, cy - 4.6, 3, 2.6, amb=0.3)
        c.put(mid - 1.4, cy - 3.4, PAL.col(*f['eye'])); c.put(mid + 1.0, cy - 3.4, PAL.col(*f['eye']))
    else:
        c.sphere(c.ellipse(mid, cy - 1.8, 4.2, 3.4), bd, mid - 1.4, cy - 4.4, 5, 4, amb=0.3)
    for (x, y, r) in ((mid - 2.4, cy - 4.4, 1.6), (mid + 1.8, cy - 4.6, 1.4)): c.sphere(c.ellipse(x, y, r, r * 0.8), mo, x - 0.6, y - 1, r + 0.6, r, amb=0.35)
    img = finish(c)
    a = np.array(img)
    for (x, y, h) in ((mid - 0.4, cy - 4.6, 6.0), (mid - 3.4, cy - 4.0, 3.4), (mid + 3.0, cy - 4.0, 3.0)):
        for (xx, yy) in line_pts(int(c.X(x)), int(c.Y(y)), int(c.X(x)), int(c.Y(y - h))):
            if a[yy, xx, 3] == 0: a[yy, xx, :3] = stalk_c; a[yy, xx, 3] = 255
        gx, gy = int(c.X(x)), int(c.Y(y - h)); a[gy, gx, :3] = glow; a[gy - 1, gx, :3] = glow; a[gy - 1, gx, 3] = 255
    return Image.fromarray(a, 'RGBA')


def crawler_frames(f, k=1.0):
    C = lambda **kw: crawler(f, k, **kw)
    return [C(), C(bob=0.6, jaws=0.6),
            C(step=0.0), C(step=0.25, bob=-0.6), C(step=0.5), C(step=0.75, bob=-0.6),
            C(crouch=1.0, lean=-1.0, jaws=1.0, rear=0.6), C(lean=1.6, jaws=1.6, rear=-0.4), C(lean=-1.4, squint=True, crouch=0.6),
            C(crouch=1.6, lean=-1.6, jaws=1.4, rear=1.0), C(lean=0.8, jaws=0.6),
            C(view='front'), C(view='front', step=1, bob=-0.6), C(view='back'), C(view='back', step=1, bob=-0.6)]


# ------------------------------------------------------------------ the species
OTTER_FORMS = [
    {'name': 'common', 'body': 'hair_brown', 'first': 1, 'pale': 'fur_cream', 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'mud', 'first': 3, 'pale': 'reed', 'pale_first': 3, 'eye': ('ink', 0), 'stripes': 'mud', 'stripe_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'pale': 'petal_blue', 'pale_first': 2, 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'mithril', 'first': 1, 'pale': 'snow', 'pale_first': 4, 'eye': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'pale': 'petal_yellow', 'eye': ('ink', 0), 'horns': 'marble'},
]
SEAL_FORMS = [
    {'name': 'common', 'body': 'stone', 'first': 1, 'belly': 'salt', 'flipper': 'stone', 'flipper_first': 1, 'spots': 'stone', 'spot_first': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'stone_warm', 'first': 1, 'belly': 'fur_cream', 'flipper': 'stone_warm', 'flipper_first': 1, 'spots': 'bark_dark', 'spot_first': 1, 'stripes': 'bark_dark', 'stripe_first': 1, 'eye': ('ink', 0)},
    {'name': 'Pale', 'body': 'salt', 'first': 0, 'belly': 'petal_white', 'flipper': 'salt', 'flipper_first': 0, 'spots': 'stone', 'spot_first': 3, 'eye': ('petal_red', 1), 'whisker': 'stone'},
    {'name': 'Storm', 'body': 'cloth_navy', 'first': 1, 'belly': 'petal_blue', 'belly_first': 2, 'flipper': 'cloth_navy', 'flipper_first': 1, 'eye': ('petal_yellow', 3), 'fins': 'petal_yellow'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'flipper': 'brass', 'flipper_first': 1, 'spots': 'brass', 'spot_first': 1, 'eye': ('ink', 0), 'horns': 'marble'},
]
MOTH_FORMS = [
    {'name': 'common', 'body': 'fur_cream', 'first': 1, 'wing': 'cloth_white', 'wing_first': 1, 'band': 'magic_green', 'band_first': 2, 'legs': 'bark_pale', 'leg_step': 1, 'eye': ('ink', 0)},
    {'name': 'Wildmark', 'body': 'stone_warm', 'first': 2, 'wing': 'stone_warm', 'wing_first': 2, 'band': 'magic_pink', 'band_first': 1, 'legs': 'bark_dark', 'leg_step': 1, 'eye': ('ink', 0)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'wing': 'cloth_purple', 'wing_first': 1, 'band': 'leaf', 'band_first': 3, 'legs': 'obsidian', 'leg_step': 0, 'eye': ('petal_yellow', 2)},
    {'name': 'Ember', 'body': 'barrens', 'first': 2, 'wing': 'leaf_autumn', 'wing_first': 1, 'band': 'fire', 'band_first': 3, 'legs': 'rust', 'leg_step': 0, 'eye': ('ink', 0), 'crest': 'fire'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'wing': 'petal_yellow', 'wing_first': 1, 'band': 'salt', 'band_first': 2, 'legs': 'brass', 'leg_step': 0, 'eye': ('ink', 0)},
]
SPIDER_FORMS = [
    {'name': 'common', 'body': 'moss_fungal', 'first': 2, 'abdomen': 'water_teal', 'ab_first': 3, 'gill': 'fur_cream', 'legs': 'moss_fungal', 'leg_step': 0, 'eye': ('magic_teal', 3)},
    {'name': 'Wildmark', 'body': 'slate', 'first': 1, 'abdomen': 'cloth_blue', 'ab_first': 1, 'gill': 'snow', 'legs': 'slate', 'leg_step': 0, 'eye': ('magic_teal', 3)},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'abdomen': 'cloth_purple', 'ab_first': 0, 'gill': 'berry', 'gill_first': 2, 'legs': 'obsidian', 'leg_step': 0, 'eye': ('petal_yellow', 3)},
    {'name': 'Frost', 'body': 'slate', 'first': 2, 'abdomen': 'ice', 'ab_first': 0, 'gill': 'foam', 'legs': 'slate', 'leg_step': 1, 'eye': ('magic_blue', 3), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'brass', 'first': 1, 'abdomen': 'gold', 'ab_first': 1, 'gill': 'salt', 'legs': 'brass', 'leg_step': 0, 'eye': ('ink', 0), 'horns': 'marble'},
]
CRAWLER_FORMS = [
    {'name': 'enemy', 'body': 'bark_dark', 'first': 1, 'mold': 'cloth_green', 'mold_first': 3, 'stalk': 'fur_cream', 'stalk_step': 1, 'glow': 'magic_green', 'eye': ('stone', 3)},
]

SPECIES = {'surf_otter': (None, OTTER_FORMS, lambda f, P, k=1.0: otter_frames(f, k)), 'shore_seal': (None, SEAL_FORMS, lambda f, P, k=1.0: seal_frames(f, k)),
           'puff_moth': (None, MOTH_FORMS, lambda f, P, k=1.0: moth_frames(f, k)), 'stalker_spider': (None, SPIDER_FORMS, lambda f, P, k=1.0: spider_frames(f, k)),
           'foe_moldcrawler': (None, CRAWLER_FORMS, lambda f, P, k=1.0: crawler_frames(f, k))}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
