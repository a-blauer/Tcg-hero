# 0.92.0 (cr2): the Tidelands' reptiles: the Marsh Snapper (Mirefen, 48 px), the Shelf Tortoise (Sporehollow, 64 px), the Fen Croc
# (Mirefen, 64 px) and Old Snapjaw (Mirefen's boss, 96 px).
# MARSH SNAPPER: a snapping turtle. Low and wide; a rough, fairly flat shell with THREE ridges of blunt knobs front to back (one down the
#   middle, one each side); a big head on a thick neck with a hooked beak and a hard stare, shot out to bite; FOUR stout splayed legs with
#   claws; a long thick TAIL, as long as the shell, with a row of knobs along its top. Dull green-brown, pale underneath.
# SHELF TORTOISE: a tortoise whose shell is a mossy log with a grove of bracket fungus on it: a high domed shell with a rim, brown and
#   furrowed like BARK front to back, a cap of green moss on top; shelves of BRACKET FUNGUS jut out from its flanks in tiers, half-round red
#   plates with pale rims; FOUR thick straight legs at its corners, flat-footed with blunt claws; a blunt head on a wrinkled neck; a short
#   pointed tail.
# FEN CROC: an old crocodile. Long and LOW, the belly near the ground; FOUR short legs splayed, elbows and knees bent, clawed; a long flat
#   SNOUT twice the skull, teeth along the upper jaw, the jaws gaping when it strikes; the eyes in two raised bumps on TOP of the head,
#   the nostrils in a bump at the tip; rows of square armour plates along the back; a heavy TAIL as long as the body, flattened, with a row
#   of upright plates along its top. Dark green above, pale beneath.
# OLD SNAPJAW: an alligator snapping turtle as big as a boathouse: a broad LOW shell with a brim sticking out all round and THREE KEELS of
#   blunt pyramids (the middle tallest); overgrown: moss on top, a stand of REEDS with brown cat-tails near the back, bracket toadstools on
#   one side. A HUGE wedge head on a thick wrinkled neck, the upper jaw a sharp downward HOOK, the lower jaw a broad scoop, the mouth pale
#   inside with a small pink worm of a LURE; small bright eyes ringed with little spikes; FOUR thick bowed legs out from under the brim,
#   four long pale claws each; a TAIL as thick as a log with a saw-ridge of plates, curled to one side. The jaw gapes wide as it strikes;
#   its wind-up draws the head right back into the shell and gapes the jaw (a telegraph that reads across the pool).
# Frames as Creature reads them: 0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt, 9 deep wind-up, 10 follow-through, 11-12 toward you,
# 13-14 away. Side frames face right.
from art92_cr2_rig import *


def rot_ellipse(c, cx, cy, a, b, ang, n=32):
    ca, sa = math.cos(ang), math.sin(ang)
    return c.poly([(cx + a * math.cos(t) * ca - b * math.sin(t) * sa, cy + a * math.cos(t) * sa + b * math.sin(t) * ca) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def claws(c, foot, n, col, ln=1.4, sp=1.0):
    """n pale claws pointing forward from the front of a foot (hand-placed pixels)."""
    for i in range(n):
        y = foot[1] - (n - 1 - i) * sp * 0.5
        for d in range(max(1, int(round(ln)))): c.put(foot[0] + 0.6 + d + i * 0.0, y, col)


def stout_leg(c, top, foot, w, mat, far=False, bow=0.0, shade='cyl'):
    """A stout reptile leg from under the shell (or body) to the ground: bowed out at the knee (bow: px forward), a broad foot."""
    knee = ((top[0] + foot[0]) / 2.0 + bow, (top[1] + foot[1]) / 2.0)
    m = limb(c, [top, knee, (foot[0], foot[1] - w * 0.25)], [w, w * 0.92, w * 0.95], mat, far=far, shade=shade)
    m |= c.ellipse(foot[0] + w * 0.25, foot[1] - w * 0.3 + 0.2, w * 0.7, w * 0.32 + 0.4) & c.rect(0, 0, c.D, foot[1] + 0.6)
    c._put(m, mat, np.full((c.h, c.w), 0.46 - (0.2 if far else 0.0))) if shade == 'flat' else None
    return m


# ------------------------------------------------------------------ turtles
def turtle_side(f, P, k=1.0, step=None, head_out=0.0, jaw=0.0, squint=False, bob=0.0, crouch=0.0, legs_in=0.0, lure=0.0, raise_=0.0):
    """head_out: the head shot out (+1 the strike) or drawn in (-1 into the shell); jaw: how far the jaws gape; legs_in: the legs half drawn
    in (hurt); step: (near front, near back, far front, far back) foot offsets, or None (standing)."""
    S = P['S']; G = S - 3
    L, H = P['L'], P['H']; cx = P['cx']; rim = G - P['clear'] + bob + crouch
    st = step or (0.0, 0.0, 0.0, 0.0)
    fx = cx + L * 0.30; bx = cx - L * 0.30                          # where the front and back legs come out
    lw = P['leg_w']; layers = []
    # 1. the far legs, a step darker, behind the shell
    c0 = SC(S, k, 2); bd0 = c0.mat(f['skin'], 3, f.get('skin_first'))
    for (x, dx) in ((fx + 1.6, st[2]), (bx + 1.6, st[3])):
        top = (x, rim - P['leg_up']); ft = (x + dx + P['splay'] - legs_in * 2, G - legs_in * P['clear'] * 0.5)
        stout_leg(c0, top, ft, lw * 0.9, bd0, far=True, bow=P['bow'])
    layers.append(flat(c0))
    # 2. the tail, from under the back of the shell, with its row of knobs
    c1 = SC(S, k, 3); bd1 = c1.mat(f['skin'], 3, f.get('skin_first'))
    tb = (cx - L * 0.42, rim - P['leg_up'] * 0.5); tl = P['tail']
    tpts = bez(tb, (tb[0] - tl * 0.5, tb[1] + 1.0), (tb[0] - tl, G - 1.2 - P.get('tail_lift', 0.0)), 10)
    tm = tube(c1, tpts, P['tail_w'], 1.0, bd1)
    if P.get('tail_knobs'):
        for i in range(2, 9, 2):
            x, y = tpts[i]; r = P['tail_w'] * (1 - i / 10.0) * 0.6 + 0.4
            c1.face(c1.poly([(x - r - 0.4, y - P['tail_w'] * 0.6 + 0.6), (x - 0.2, y - P['tail_w'] * (1 - i / 10.0) - r - 0.4), (x + r, y - P['tail_w'] * 0.6 + 0.6)]), bd1, (-0.5, -0.7, 0.5), amb=0.35)
    layers.append(flat(c1))
    # 3. the neck and head, coming out from under the front of the shell
    c2 = SC(S, k, 4); hs = c2.mat(f['skin'], 3, f.get('skin_first')); bk = c2.mat(f.get('beak', f['skin']), 3, f.get('beak_first', f.get('skin_first')))
    nb = (cx + L * 0.40, rim - P['neck_y'])
    reach = P['neck'] * (1.0 + P.get('strike_reach', 0.55) * head_out) if head_out >= 0 else P['neck'] * (1.0 + 0.8 * head_out)
    hc = (nb[0] + reach, nb[1] - P['head_lift'] + (0.8 * head_out if head_out > 0 else 0) - raise_)
    if reach > 0.6:
        tube(c2, bez(nb, ((nb[0] + hc[0]) / 2.0, nb[1] - 0.6), (hc[0] - P['head'][0] * 0.4, hc[1]), 6), P['neck_w'], P['neck_w'] * 0.85, hs)
        for i in (1, 2):                                                  # the wrinkles of the neck
            x = nb[0] + reach * i / 3.0
            c2.fill(c2.rect(x - 0.4, nb[1] - P['neck_w'] * 0.6, x + 0.5, nb[1] + P['neck_w'] * 0.4) & c2.ellipse(x, nb[1] - 0.4, P['neck_w'], P['neck_w']), hs, 0.3)
    HX, HY = P['head']
    skull = c2.ellipse(hc[0], hc[1], HX, HY)
    c2.sphere(skull, hs, hc[0] - HX * 0.4, hc[1] - HY * 0.8, HX * 1.3, HY * 1.4, amb=0.25)
    # the beak: the upper jaw ending in a downward hook; the lower jaw a scoop; open, they part and show the pale mouth
    ja = jaw * P['gape']
    up_tip = (hc[0] + HX + P['snout'], hc[1] + HY * 0.2 - ja * 0.5)
    upper = c2.poly([(hc[0] - HX * 0.2, hc[1] - HY * 0.7 - ja * 0.3), (up_tip[0] - 1.0, up_tip[1] - HY * 0.5), (up_tip[0] + 0.4, up_tip[1] + 0.2), (up_tip[0] - 0.4, up_tip[1] + P['hook']),
                     (up_tip[0] - 1.4, up_tip[1] + 0.6), (hc[0], hc[1] + HY * 0.25 - ja * 0.3)])
    c2.face(upper, bk, (-0.2, -0.8, 0.6), amb=0.4)
    low_tip = (hc[0] + HX + P['snout'] - 1.6, hc[1] + HY * 0.55 + ja)
    lower = c2.poly([(hc[0] - HX * 0.3, hc[1] + HY * 0.3), (low_tip[0], low_tip[1] - 0.6), (low_tip[0] - 0.4, low_tip[1] + 0.8), (hc[0] - HX * 0.2, hc[1] + HY * 0.95)])
    c2.face(lower, bk, (0, 0.4, 1.0), amb=0.32)
    if ja > 0.4:
        mo = c2.mat(f.get('mouth', 'cloth_pink'), 2, f.get('mouth_first', 2))
        inside = c2.poly([(hc[0] + HX * 0.2, hc[1] + HY * 0.35 - ja * 0.1), (up_tip[0] - 1.6, up_tip[1] + 1.0), (low_tip[0] - 0.6, low_tip[1] - 0.6)])
        c2.fill(inside, mo, 0.55)
        if P.get('lure'):                                                 # the pink worm of a lure on the floor of the mouth
            lu = c2.mat('berry', 2, 2)
            lx = (hc[0] + low_tip[0]) / 2.0 + HX * 0.15; ly = low_tip[1] - HY * 0.3 - lure * 0.6
            c2.fill(c2.ellipse(lx, ly, max(1.4, HX * 0.28), max(0.8, HY * 0.14)) & inside, lu, 0.7)
            c2.fill(c2.ellipse(lx + HX * 0.22, ly - HY * 0.08, max(0.8, HX * 0.12), max(0.7, HY * 0.1)) & inside, lu, 0.85)      # its curled tip
    else:
        mx0 = hc[0] - HX * 0.1; my0 = hc[1] + HY * 0.3
        for (x, y) in line_pts(c2.X(mx0), c2.Y(my0), c2.X(up_tip[0] - 1.2), c2.Y(up_tip[1] + 0.6)): Canvas.put(c2, x, y, PAL.col('ink', 1))
    ex, ey = hc[0] + HX * 0.35, hc[1] - HY * 0.35
    if squint:
        c2.put(ex - 0.5, ey + 0.4, PAL.col('ink', 1)); c2.put(ex + 0.5, ey + 0.4, PAL.col('ink', 1))
    else:
        c2.put(ex, ey, PAL.col(*f['eye']))
        if P.get('eye_ring'):                                            # small spikes of skin round the eye
            for (dx, dy) in ((-1.5, -1.5), (0.5, -2.0), (2.5, -1.5), (-1.5, 1.8)): c2.put(ex + dx, ey + dy, PAL.col(f['skin'], 1))
        if P['S'] >= 64: c2.put(ex + 1, ey, PAL.col(*f['eye'])); c2.put(ex, ey + 1, PAL.col('ink', 0)); c2.put(ex + 1, ey + 1, PAL.col('ink', 0))
    if f.get('horns'):
        hn = c2.mat(f['horns'], 2)
        c2.face(c2.poly([(hc[0] - HX * 0.5, hc[1] - HY * 0.6), (hc[0] - HX * 0.9, hc[1] - HY - 2.6), (hc[0] - HX * 0.1, hc[1] - HY * 0.8)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c2))
    # 4. the shell
    c3 = SC(S, k, 5); c3.dark_outline = f.get('dark_outline', False)
    sh = c3.mat(f['shell'], 4, f.get('shell_first')); rm = c3.mat(f.get('rim', f['shell']), 2, f.get('rim_first', 1))
    top = rim - H
    if P['dome'] == 'flat':
        sm = c3.ellipse(cx, rim, L / 2.0, H) & c3.rect(0, 0, S, rim + 0.5)
    else:
        sm = c3.ellipse(cx, rim + H * 0.1, L / 2.0, H * 1.1) & c3.rect(0, 0, S, rim + 0.5)
    brim = c3.ellipse(cx, rim - 0.2, L / 2.0 + P['brim'], P['rim_h'])
    c3.sphere(sm, sh, cx - L * 0.22, top - H * 0.4, L * 0.62, H * 1.6, amb=0.18)
    c3.sphere(brim & ~sm | (brim & c3.rect(0, rim - P['rim_h'] * 0.6, S, S)), rm, cx - L * 0.2, rim - 4, L * 0.7, 6, amb=0.25)
    if P.get('bark'):                                                      # furrows like bark, running front to back
        for i, dy in enumerate((0.3, 0.55, 0.78)):
            y = top + H * dy
            fm = c3.rect(cx - L * 0.44, y, cx + L * 0.44, y + 0.9) & sm
            c3.add(fm, -0.2)
    if P.get('scutes'):                                                    # the plates of the shell, a darker seam between
        for x in P['scutes']:
            c3.add(c3.rect(cx + x - 0.4, top, cx + x + 0.5, rim) & sm, -0.16)
    for (ky, kn, kr, prom) in P.get('keels', ()):                         # ridges of blunt knobs (keels), the top one standing proud
        for i in range(kn):
            t = (i + 0.5) / kn; x = cx - L * 0.40 + t * L * 0.8
            ytop = rim - H * math.sqrt(max(0.0, 1 - ((x - cx) / (L / 2.0)) ** 2)) * (1.0 if P['dome'] == 'flat' else 1.1)
            y = ytop + ky
            if prom:
                c3.face(c3.poly([(x - kr, y + 0.8), (x - 0.2, y - kr * 1.1), (x + kr, y + 0.8)]), sh, (-0.5, -0.7, 0.5), amb=0.32)
            else:
                c3.sphere(c3.ellipse(x, y, kr * 0.8, kr * 0.6) & sm, sh, x - 0.6, y - 0.8, kr, kr, amb=0.35)
    if f.get('moss') or P.get('moss_always'):
        ms = c3.mat(f.get('moss', 'leaf'), 3, f.get('moss_first', 1))
        mm = c3.ellipse(cx - L * 0.05, top + H * 0.12, L * P.get('moss_w', 0.32), H * 0.28) & sm
        for (dx, r) in ((-L * 0.25, 1.6), (-L * 0.1, 2.0), (L * 0.08, 1.8), (L * 0.22, 1.4)):
            mm |= c3.ellipse(cx + dx, top + H * 0.1 + 0.4, r * P.get('moss_k', 1.0), r * 0.8 * P.get('moss_k', 1.0)) & c3.ellipse(cx, rim, L / 2.0 + 0.4, H + 1.6)
        c3.sphere(mm, ms, cx - L * 0.2, top - 2, L * 0.5, H * 0.7, amb=0.3)
    if f.get('spikes'):
        sp = c3.mat(f['spikes'], 2)
        for x in (-L * 0.24, -L * 0.04, L * 0.16):
            y = rim - H * math.sqrt(max(0.0, 1 - (x / (L / 2.0)) ** 2))
            c3.face(c3.poly([(cx + x - 1.4, y + 1.2), (cx + x - 0.2, y - 3.0), (cx + x + 1.4, y + 1.2)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    layers.append(flat(c3))
    # 5. bracket fungus on the flank (in front of the shell): half-round plates in tiers, pale-rimmed
    if P.get('brackets'):
        c4 = SC(S, k, 6); br = c4.mat(f['bracket'], 3, f.get('bracket_first', 1)); bri = c4.mat(f['bracket_rim'], 2, f.get('bracket_rim_first', 2))
        for (dx, dy, r) in P['brackets']:
            x = cx + dx; y = rim - H * dy
            pm = c4.ellipse(x, y, r, r * 0.62) & c4.rect(x - r - 1, y - r, x + r + 1, y + 0.6)
            c4.sphere(pm, br, x - r * 0.5, y - r * 0.8, r * 1.3, r, amb=0.3)
            c4.fill(pm & ~c4.ellipse(x, y + 0.2, r - 0.7, r * 0.62 - 0.6) & c4.rect(0, y - r, c4.D, y - 0.4), bri, 0.75)   # the pale rim along its curved edge
            if S < 96:
                c4.fill(c4.rect(x - r + 0.6, y - 0.4, x + r - 0.4, y + 0.6) & c4.ellipse(x, y, r + 0.4, r), bri, 0.45)        # the pale underside
                c4.add(c4.ellipse(x, y - r * 0.2, r * 0.5, r * 0.28) & pm, -0.18)                                           # a growth ring
        layers.append(flat(c4))
    # 6. the near legs, over the shell's rim
    c5 = SC(S, k, 7); bd5 = c5.mat(f['skin'], 3 if S < 96 else 2, f.get('skin_first'))
    feet = []
    for (x, dx) in ((fx, st[0]), (bx, st[1])):
        top = (x, rim - P['leg_up']); ft = (x + dx + P['splay'] - legs_in * 2, G - legs_in * P['clear'] * 0.5)
        stout_leg(c5, top, ft, lw, bd5, bow=P['bow']); feet.append(ft)
    if P.get('scales'):                                                   # scaly legs: a row of darker scales down each
        for ft in feet:
            for j in range(3):
                c5.add(c5.ellipse(ft[0] - 0.2, ft[1] - lw * 0.6 - j * lw * 0.55, lw * 0.4, 0.5) & (c5.m == bd5), -0.15)
    for ft in feet: claws(c5, (ft[0] + lw * 0.55, ft[1] - 0.2), P['claws'], PAL.col(*f['claw']), P['claw_len'])
    layers.append(flat(c5))
    img = compose(layers, dark_outline=f.get('dark_outline', False))
    if P.get('reeds'):                                                    # the stand of reeds near the back, cat-tails at their tips
        img = _reeds(img, f, P, k, cx, L, H, rim, bob)
    return img


def _reeds(img, f, P, k, cx, L, H, rim, bob=0.0, sway=0.0):
    """Reeds rooted in the moss near the back of the shell: thin stems (their own dark line), each with a brown cat-tail head."""
    S = P['S']; c = SC(S, k, 9); a = np.array(img)
    rc = PAL.ramp(f.get('reed', 'reed')); ct = PAL.ramp(f.get('cattail', 'wood_dark'))
    for (dx, ht, lean) in P['reeds']:
        x0 = cx + dx; y0 = rim - H * math.sqrt(max(0.0, 1 - (dx / (L / 2.0)) ** 2)) * 1.0 + 1.0
        x1 = x0 + lean + sway; y1 = y0 - ht
        for (x, y) in line_pts(c.X(x0), c.Y(y0), c.X(x1), c.Y(y1)):
            if 0 <= x < a.shape[1] and 0 <= y < a.shape[0] and a[y, x, 3] == 0: a[y, x, :3] = rc[1]; a[y, x, 3] = 255
        # the cat-tail: a brown sausage near the top, 2 px wide, outlined
        for j in range(4):
            yy = int(c.Y(y1 + 1.2 + j)); xx = int(c.X(x1 - lean * 0.1 * j))
            for d in (0, 1):
                if 0 <= xx + d < a.shape[1] and 0 <= yy < a.shape[0]: a[yy, xx + d, :3] = ct[2 if (j == 0 and d == 0) else 1]; a[yy, xx + d, 3] = 255
        tipx, tipy = int(c.X(x1)), int(c.Y(y1))
        if 0 <= tipx < a.shape[1] and 0 <= tipy < a.shape[0]: a[tipy, tipx, :3] = rc[2]; a[tipy, tipx, 3] = 255
    return Image.fromarray(a, 'RGBA')


def turtle_view(f, P, k=1.0, step=0, away=False):
    """Toward you: the head out in front of the shell's dome, the front legs splayed at each side. Away: the shell's back, the tail on
    the ground under it, the back legs at each side."""
    S = P['S']; G = S - 3; mid = S / 2.0
    W = P['fw']; H = P['fh']; rim = G - P['clear']
    layers = []
    c0 = SC(S, k, 2); bd0 = c0.mat(f['skin'], 3, f.get('skin_first'))
    for s_ in (-1, 1):                                                    # the legs, splayed out at the sides
        up = 1.0 if (step and s_ > 0) else 0.0
        top = (mid + s_ * W * 0.62, rim - P['leg_up']); ft = (mid + s_ * (W * 0.78 + 1.0), G - up)
        stout_leg(c0, top, ft, P['leg_w'], bd0, bow=s_ * 0.8)
        for i in range(P['claws']): c0.put(ft[0] - 1.0 + i, ft[1] - 0.2, PAL.col(*f['claw']))
    if away:
        tb = (mid, rim - 1.0)
        tube(c0, bez(tb, (mid + (0.6 if step else -0.6), rim + 1.4), (mid + (1.2 if step else -1.2), G - 0.8), 6), P['tail_w'] * 0.8, 1.0, bd0)
    layers.append(flat(c0))
    c3 = SC(S, k, 5); c3.dark_outline = f.get('dark_outline', False)
    sh = c3.mat(f['shell'], 4, f.get('shell_first')); rm = c3.mat(f.get('rim', f['shell']), 2, f.get('rim_first', 1))
    sm = c3.ellipse(mid, rim, W, H) & c3.rect(0, 0, S, rim + 0.5)
    c3.sphere(sm, sh, mid - W * 0.4, rim - H * 1.4, W * 1.3, H * 1.8, amb=0.18)
    brim = c3.ellipse(mid, rim - 0.2, W + P['brim'], P['rim_h'])
    c3.sphere(brim, rm, mid - W * 0.3, rim - 4, W * 1.3, 6, amb=0.25)
    for (ky, kn, kr, prom) in P.get('keels', ()):
        if not prom: continue
        for s_ in ((0,) if kn < 3 else (-1, 0, 1)):
            x = mid + s_ * W * 0.42; y = rim - H * math.sqrt(max(0.0, 1 - ((x - mid) / W) ** 2)) + ky
            c3.face(c3.poly([(x - kr, y + 0.8), (x - 0.2, y - kr * 1.1), (x + kr, y + 0.8)]), sh, (-0.5, -0.7, 0.5), amb=0.32)
    if f.get('moss') or P.get('moss_always'):
        ms = c3.mat(f.get('moss', 'leaf'), 3, f.get('moss_first', 1))
        mm = (c3.ellipse(mid, rim - H + H * 0.2, W * 0.6, H * 0.3) | c3.ellipse(mid - W * 0.3, rim - H + 1, 2, 1.6) | c3.ellipse(mid + W * 0.3, rim - H + 1.2, 2, 1.6)) & c3.ellipse(mid, rim, W + 0.4, H + 1.6)
        c3.sphere(mm, ms, mid - W * 0.3, rim - H - 2, W, H * 0.7, amb=0.3)
    if f.get('spikes'):
        sp = c3.mat(f['spikes'], 2)
        for x in (-W * 0.4, 0.0, W * 0.4):
            y = rim - H * math.sqrt(max(0.0, 1 - (x / W) ** 2))
            c3.face(c3.poly([(mid + x - 1.4, y + 1.2), (mid + x, y - 3.0), (mid + x + 1.4, y + 1.2)]), sp, (-0.5, -0.7, 0.5), amb=0.4)
    if P.get('brackets'):
        br = c3.mat(f['bracket'], 3, f.get('bracket_first', 1)); bri = c3.mat(f['bracket_rim'], 2, f.get('bracket_rim_first', 2))
        for s_ in (-1, 1):
            for (dy, r) in ((0.35, P['brackets'][0][2] * 0.8), (0.65, P['brackets'][1][2] * 0.8)):
                x = mid + s_ * (W - 0.4); y = rim - H * dy
                pm = c3.ellipse(x + s_ * r * 0.5, y, r, r * 0.5) & c3.rect(0, y - r, S, y + 0.6)
                c3.sphere(pm, br, x - r * 0.5, y - r * 0.6, r * 1.3, r, amb=0.3)
                c3.fill(c3.ellipse(x + s_ * r * 0.5, y + 0.2, r * 0.95, 0.9) & c3.rect(0, y - 0.4, S, y + 1.0), bri, 0.7)
    layers.append(flat(c3))
    if not away:
        c2 = SC(S, k, 4); hs = c2.mat(f['skin'], 3, f.get('skin_first')); bk = c2.mat(f.get('beak', f['skin']), 3, f.get('beak_first', f.get('skin_first')))
        HX, HY = P['head']; hy = rim - P['neck_y'] - P['head_lift'] + 1.0 + (0.4 if step else 0)
        tube(c2, [(mid, rim - 1.0), (mid, hy + 1.0)], P['neck_w'], P['neck_w'], hs)
        hm = c2.ellipse(mid, hy, HX * 0.8, HY)
        c2.sphere(hm, hs, mid - HX * 0.4, hy - HY * 0.8, HX, HY * 1.4, amb=0.25)
        bm = c2.poly([(mid - HX * 0.5, hy + HY * 0.1), (mid + HX * 0.5, hy + HY * 0.1), (mid + 0.8, hy + HY + P['hook'] * 0.6), (mid - 0.8, hy + HY + P['hook'] * 0.6)])
        c2.face(bm, bk, (0, -0.3, 1.0), amb=0.4)
        for s_ in (-1, 1): c2.put(mid + s_ * HX * 0.5 - (1 if s_ < 0 else 0), hy - HY * 0.3, PAL.col(*f['eye']))
        if f.get('horns'):
            hn = c2.mat(f['horns'], 2)
            for s_ in (-1, 1): c2.face(c2.poly([(mid + s_ * HX * 0.4 - 1, hy - HY * 0.6), (mid + s_ * HX * 0.7, hy - HY - 2.4), (mid + s_ * HX * 0.4 + 1, hy - HY * 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
        layers.append(flat(c2))
    img = compose(layers, dark_outline=f.get('dark_outline', False))
    if P.get('reeds'):
        img = _reeds(img, f, dict(P, reeds=tuple((dx * W / (P['L'] / 2.0), ht, ln) for (dx, ht, ln) in P['reeds'])), k, mid, W * 2, H, rim)
    return img


def turtle_frames(f, P, k=1.0):
    T = lambda **kw: turtle_side(f, P, k, **kw)
    s = P['stride']
    if P['S'] >= 96:                                  # Old Snapjaw: its wind-up rears the head up with the jaws gaping on the pink lure, then the snap
        return [
            T(), T(head_out=-0.1, jaw=0.3, lure=1.0),
            T(step=(s, -s, -s, s)), T(bob=-1.0, head_out=0.05), T(step=(-s, s, s, -s)), T(bob=-1.0, head_out=0.05),
            T(head_out=-0.4, raise_=3.0, jaw=0.9, crouch=0.6, lure=1.0),                                         # 6 wind-up: rears its head, jaws open on the lure
            T(head_out=1.0, jaw=1.1, step=(s, -s * 0.4, 0, 0), raise_=-1.0),                                      # 7 strike: lunges, jaws at their widest
            T(head_out=-0.8, legs_in=0.5, squint=True, bob=1.0),                                                   # 8 hurt
            T(head_out=-0.9, raise_=5.0, jaw=1.3, crouch=1.2, lure=1.0),                                          # 9 deep wind-up: the gape at its widest, head high
            T(head_out=0.9, jaw=0.0, raise_=-1.0),                                                                 # 10 follow-through: the jaws snapped shut
            turtle_view(f, P, k, 0), turtle_view(f, P, k, 1), turtle_view(f, P, k, 0, True), turtle_view(f, P, k, 1, True)]
    return [
        T(), T(head_out=-0.15, bob=0.0, lure=1.0, jaw=P.get('idle_jaw', 0.0)),                                   # 0-1 idle: the head settles
        T(step=(s, -s, -s, s)), T(step=(0, 0, 0, 0), bob=-0.6, head_out=0.08), T(step=(-s, s, s, -s)), T(step=(0, 0, 0, 0), bob=-0.6, head_out=0.08),   # 2-5 walk: diagonal pairs
        T(head_out=-0.5, crouch=0.6, jaw=P.get('wind_jaw', 0.0)),                                               # 6 wind-up: draws the head back
        T(head_out=1.0, jaw=1.0, step=(s * 0.6, -s * 0.3, 0, 0)),                                                # 7 strike: the head shoots out, jaws wide
        T(head_out=-0.7, legs_in=0.6, squint=True, bob=0.6),                                                    # 8 hurt: pulls in
        T(head_out=-0.9, crouch=1.0, jaw=P.get('wind_jaw', 0.0) * 1.4, lure=1.0),                                # 9 deep wind-up
        T(head_out=0.55, jaw=0.35),                                                                              # 10 follow-through
        turtle_view(f, P, k, 0), turtle_view(f, P, k, 1), turtle_view(f, P, k, 0, True), turtle_view(f, P, k, 1, True),
    ]


# ------------------------------------------------------------------ the crocodile
def croc_side(f, P, k=1.0, step=None, jaw=0.0, lunge=0.0, sway=0.0, squint=False, crouch=0.0, head_up=0.0):
    """Long and low, side on, facing right. lunge: the whole croc thrown forward and the head raised (the charge); sway: the tail's
    swing; head_up: the head lifted (+) as the jaws open."""
    S = P['S']; G = S - 3
    cx = P['cx'] + lunge; by = G - P['belly'] - P['bh'] + crouch; BL = P['L']; BH = P['bh']
    st = step or (0.0, 0.0, 0.0, 0.0)
    layers = []
    fx = cx + BL * 0.32; hx = cx - BL * 0.30
    # 1. far legs
    c0 = SC(S, k, 2); bd0 = c0.mat(f['body'], 3, f.get('first'))
    for (x, dx, front) in ((fx + 1.4, st[2], True), (hx + 1.4, st[3], False)):
        top = (x, by + BH * 0.4); el = (x + (1.6 if front else -1.6) + dx * 0.3, G - 3.0); ft = (x + dx + (1.4 if front else 0.8), G - 0.8)
        limb(c0, [top, el, ft], [P['leg_w'], P['leg_w'] * 0.85, P['leg_w'] * 0.8], bd0, far=True)
    layers.append(flat(c0))
    # 2. the body, tail and head as one long shape
    c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    pl = c.mat(f.get('plates', f['body']), 3, f.get('plates_first', f.get('first')))
    body = c.ellipse(cx, by, BL / 2.0, BH)
    # the tail: from the hips back, tapering, as long as the body, swinging
    t0 = (cx - BL * 0.42, by - 0.4); TL = P['tail']
    tpts = bez(t0, (t0[0] - TL * 0.5, by + 0.6 + sway * 0.5), (t0[0] - TL, G - 1.6 - sway), 12)
    tm = tube(c, tpts, BH * 0.95, 0.9, bd)
    # the neck and head: a skull, then a long flat snout twice as long
    hb = (cx + BL * 0.44, by - 0.6 - head_up * 0.3); skull_c = (hb[0] + P['skull'] * 0.6, hb[1] - 0.4 - head_up * 0.5)
    neck = c.ellipse((cx + BL * 0.42 + skull_c[0]) / 2.0, by - 0.4 - head_up * 0.3, P['skull'] * 0.9, BH * 0.85)
    skull = c.ellipse(skull_c[0], skull_c[1], P['skull'], P['skull_h'])
    ang = -0.08 * jaw - head_up * 0.06
    sn0 = (skull_c[0] + P['skull'] * 0.6, skull_c[1] - 0.4); SN = P['snout']
    snout = c.poly([(sn0[0], sn0[1] - P['skull_h'] * 0.7), (sn0[0] + SN, sn0[1] - 0.8 + SN * ang), (sn0[0] + SN + 0.6, sn0[1] + 0.6 + SN * ang), (sn0[0], sn0[1] + P['skull_h'] * 0.55)])
    lower = c.poly([(sn0[0] - 1.0, sn0[1] + P['skull_h'] * 0.4), (sn0[0] + SN - 0.8, sn0[1] + 1.2 + jaw * 3.4), (sn0[0] + SN - 1.4, sn0[1] + 2.4 + jaw * 3.6), (sn0[0] - 1.6, sn0[1] + P['skull_h'] * 0.95)])
    whole = body | tm | neck | skull | snout | lower
    c.sphere(whole & ~lower, bd, cx - BL * 0.1, by - BH * 3.0, BL * 1.1, BH * 4.5, amb=0.22)
    c.sphere(lower, bd, sn0[0] + SN * 0.5, sn0[1] - 2, SN, 5, amb=0.18)
    # the pale belly along the underside, and the lower jaw's pale throat
    under = c.rect(0, by + BH * 0.35, S, S) & (body | neck)
    c.sphere(under, bl, cx, by - BH, BL * 0.6, BH * 2.4, amb=0.5)
    if jaw > 0.25:                                                         # the gape: dark red inside, teeth along both jaws
        mo = c.mat('cloth_red', 2, 0)
        gape = c.poly([(sn0[0] - 0.6, sn0[1] + 0.6), (sn0[0] + SN - 0.6, sn0[1] + 0.8 + SN * ang), (sn0[0] + SN - 1.2, sn0[1] + 1.6 + jaw * 3.2)])
        c.fill(gape, mo, 0.35)
    # the eye in its bump on top of the head; the nostril bump at the snout's tip
    eb = (skull_c[0] + 0.4, skull_c[1] - P['skull_h'] + 0.2)
    c.sphere(c.ellipse(eb[0], eb[1], 1.6, 1.2), bd, eb[0] - 0.6, eb[1] - 1, 2, 2, amb=0.35)
    c.sphere(c.ellipse(sn0[0] + SN - 0.6, sn0[1] - 0.8 + SN * ang, 1.1, 0.9), bd, sn0[0] + SN - 1, sn0[1] - 2, 2, 2, amb=0.35)
    if squint: c.put(eb[0], eb[1], PAL.col('ink', 1)); c.put(eb[0] + 1, eb[1], PAL.col('ink', 1))
    else: c.put(eb[0], eb[1] - 0.2, PAL.col(*f['eye'])); c.put(eb[0] + 1, eb[1] - 0.2, PAL.col('ink', 0))
    # the armour: square plates along the back (a row of raised knobs), and a row of upright plates down the tail
    for i in range(P['plates']):
        t = (i + 0.5) / P['plates']; x = cx - BL * 0.42 + t * BL * 0.84
        y = by - BH * math.sqrt(max(0.0, 1 - ((x - cx) / (BL / 2.0)) ** 2))
        c.face(c.rect(x - 1.4, y - 1.4, x + 1.4, y + 0.8), pl, (-0.3, -0.9, 0.4), amb=0.4)
    for i in range(1, 10, 2):
        x, y = tpts[i]; r = BH * 0.95 * (1 - i / 12.0) + 0.6
        c.face(c.poly([(x - 1.0, y - r * 0.6), (x - 0.2, y - r - 1.4), (x + 1.0, y - r * 0.6)]), pl, (-0.5, -0.7, 0.5), amb=0.38)
    if f.get('stripes'):
        sd = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for i in range(5):
            x = cx - BL * 0.4 + i * BL * 0.2
            c.fill(c.poly([(x, by - BH), (x + 1.4, by - BH), (x + 0.6, by + BH * 0.2), (x - 0.8, by + BH * 0.2)]) & body & ~under, sd, 0.45)
    if f.get('moss'):                                                       # Bloom: moss down the back
        ms = c.mat(f['moss'], 2)
        for i in range(4):
            x = cx - BL * 0.3 + i * BL * 0.2; y = by - BH * math.sqrt(max(0.0, 1 - ((x - cx) / (BL / 2.0)) ** 2))
            c.sphere(c.ellipse(x, y - 0.4, 2.0, 1.4), ms, x - 0.6, y - 1.6, 2.6, 2.0, amb=0.3)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        c.face(c.poly([(eb[0] - 2.2, eb[1] + 0.8), (eb[0] - 3.6, eb[1] - 2.6), (eb[0] - 1.0, eb[1] + 0.4)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c))
    # 3. teeth: placed by hand along the upper jaw (and the lower when it gapes), so none is lost to the cleanup
    img_l = layers[-1]; a = np.array(img_l); tc = PAL.col(f.get('teeth', 'bark_pale'), -1)
    for i in range(P['teeth']):
        t = (i + 0.7) / (P['teeth'] + 0.6); x = sn0[0] + t * (SN - 1.0); y = sn0[1] + 0.9 + SN * ang * t
        xx, yy = int(c.X(x)), int(c.Y(y))
        if 0 <= xx < a.shape[1] and 0 <= yy < a.shape[0] and a[yy, xx, 3]: a[yy, xx, :3] = tc
        if jaw > 0.25:
            ly = sn0[1] + 1.4 + jaw * 3.0 * t; yy2 = int(c.Y(ly))
            if 0 <= yy2 < a.shape[0] and a[yy2, xx, 3]: a[yy2, xx, :3] = tc
    l2 = Image.fromarray(a, 'RGBA'); l2.info.update(img_l.info); l2.info['fixed'] = set(img_l.info.get('fixed', set())) | {(int(c.X(sn0[0] + ((i + 0.7) / (P['teeth'] + 0.6)) * (SN - 1.0))), yy) for i in range(P['teeth']) for yy in range(c.h)}
    layers[-1] = l2
    # 4. near legs
    c5 = SC(S, k, 7); bd5 = c5.mat(f['body'], 3, f.get('first'))
    for (x, dx, front) in ((fx, st[0], True), (hx, st[1], False)):
        top = (x, by + BH * 0.3); el = (x + (1.8 if front else -1.8) + dx * 0.3, G - 3.0); ft = (x + dx + (1.6 if front else 1.0), G - 0.8)
        limb(c5, [top, el, ft], [P['leg_w'] + 0.4, P['leg_w'], P['leg_w'] * 0.85], bd5)
        claws(c5, (ft[0] + 0.8, ft[1]), 2, PAL.col(*f['claw']), 1.0)
    layers.append(flat(c5))
    return compose(layers)


def croc_view(f, P, k=1.0, step=0, away=False):
    """Toward you: the broad snout foreshortened at us, the eye bumps on top behind it, the legs splayed at the sides, the back rising
    behind. Away: the back's plates and the tail coming toward us on the ground, the hind legs splayed."""
    S = P['S']; G = S - 3; mid = S / 2.0; c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); bl = c.mat(f['belly'], 2, f.get('belly_first', ramp_len(f['belly']) - 3))
    pl = c.mat(f.get('plates', f['body']), 3, f.get('plates_first', f.get('first')))
    W = P['fw']; by = G - P['belly'] - P['bh']
    for s_ in (-1, 1):
        up = 1.0 if (step and s_ > 0) else 0.0
        top = (mid + s_ * W * 0.7, by + 1.0); el = (mid + s_ * (W + 2.6), G - 3.0 - up); ft = (mid + s_ * (W + 2.0), G - 0.8 - up)
        limb(c, [top, el, ft], [P['leg_w'] + 0.4, P['leg_w'], P['leg_w'] * 0.85], bd, far=True)
    body = c.ellipse(mid, by - 0.6, W, P['bh'] + 1.6)
    c.sphere(body, bd, mid - W * 0.4, by - P['bh'] * 2.4, W * 1.3, P['bh'] * 3, amb=0.22)
    for i in range(3):
        y = by - P['bh'] - 0.8 + i * 1.8
        for s_ in (-1, 1): c.face(c.rect(mid + s_ * 1.6 - 0.9, y - 1.0, mid + s_ * 1.6 + 0.9, y + 0.4) & body, pl, (-0.3, -0.9, 0.4), amb=0.4)
    if not away:
        hy = by + 0.6
        snout = c.poly([(mid - W * 0.62, hy - 1.0), (mid + W * 0.62, hy - 1.0), (mid + W * 0.5, hy + 3.4 + (0.4 if step else 0)), (mid - W * 0.5, hy + 3.4 + (0.4 if step else 0))])
        c.sphere(snout, bd, mid - 2, hy - 3, W, 5, amb=0.3)
        c.sphere(c.rect(mid - W * 0.5, hy + 2.0, mid + W * 0.5, hy + 3.8) & snout, bl, mid, hy - 2, W, 6, amb=0.45)
        for s_ in (-1, 1):
            ebx = mid + s_ * W * 0.42; eby = by - P['bh'] - 0.2
            c.sphere(c.ellipse(ebx, eby, 1.6, 1.3), bd, ebx - 0.6, eby - 1, 2, 2, amb=0.35)
            c.put(ebx - (0.5 if s_ < 0 else -0.5), eby - 0.2, PAL.col(*f['eye']))
        a_ = None
        for i in range(5):
            x = mid - W * 0.45 + i * W * 0.225; c.put(x, hy + 1.6, PAL.col(f.get('teeth', 'bark_pale'), -1))
    else:
        tpts = bez((mid, by + 1.0), (mid + (1.0 if step else -1.0), G - 2.4), (mid + (2.0 if step else -2.0), G - 0.6), 6)
        tube(c, tpts, P['bh'] * 0.9, 1.4, bd)
        for i in (1, 3):
            x, y = tpts[i]; c.face(c.poly([(x - 1.0, y - P['bh'] * 0.4), (x, y - P['bh'] * 0.9 - 1.2), (x + 1.0, y - P['bh'] * 0.4)]), pl, (-0.5, -0.7, 0.5), amb=0.38)
    if f.get('moss'):
        ms = c.mat(f['moss'], 2)
        for dx in (-2.4, 2.4): c.sphere(c.ellipse(mid + dx, by - P['bh'] - 1.2, 2.0, 1.4), ms, mid + dx - 0.6, by - P['bh'] - 2.4, 2.6, 2.0, amb=0.3)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        for s_ in (-1, 1): c.face(c.poly([(mid + s_ * W * 0.42 - 1, by - P['bh'] - 0.6), (mid + s_ * (W * 0.42 + 1.0), by - P['bh'] - 3.6), (mid + s_ * W * 0.42 + 1, by - P['bh'] - 0.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


def croc_frames(f, P, k=1.0):
    C = lambda **kw: croc_side(f, P, k, **kw)
    s = P['stride']
    return [
        C(), C(sway=0.8),                                                                               # 0-1 idle: the tail swings
        C(step=(s, -s, -s, s), sway=0.8), C(step=(0, 0, 0, 0), sway=0.0, crouch=-0.6), C(step=(-s, s, s, -s), sway=-0.8), C(step=(0, 0, 0, 0), sway=0.0, crouch=-0.6),   # 2-5 the high walk
        C(lunge=-0.6, crouch=0.6, sway=1.2),                                                            # 6 wind-up: draws back, low
        C(lunge=2.5, jaw=1.0, head_up=1.0, step=(s, s * 0.5, s * 0.5, 0), sway=-1.0),                   # 7 strike: the charge, jaws wide
        C(lunge=-0.8, squint=True, crouch=-0.4, sway=1.6),                                              # 8 hurt
        C(lunge=-1.0, crouch=1.0, jaw=0.4, sway=1.6),                                                   # 9 deep wind-up: jaws parting
        C(lunge=1.5, jaw=0.5, sway=-0.6),                                                               # 10 follow-through
        croc_view(f, P, k, 0), croc_view(f, P, k, 1), croc_view(f, P, k, 0, True), croc_view(f, P, k, 1, True),
    ]


# ------------------------------------------------------------------ the species
SNAPPER = dict(S=48, cx=23.0, L=21.0, H=7.0, clear=4.0, dome='flat', brim=0.6, rim_h=1.6, leg_w=3.6, leg_up=1.4, splay=1.2, bow=0.6, claws=2, claw_len=1.0,
               tail=11.0, tail_w=2.4, tail_knobs=True, neck=3.0, neck_w=2.8, neck_y=2.4, head_lift=0.8, head=(3.8, 3.0), snout=1.8, hook=1.6, gape=2.2,
               keels=((0.6, 5, 1.4, True), (2.8, 5, 1.2, False)), stride=1.6, fw=10.0, fh=6.6, eye_ring=False)
TORTOISE = dict(S=64, cx=29.0, L=32.0, H=14.0, clear=6.0, dome='dome', brim=0.8, rim_h=2.2, leg_w=6.0, leg_up=1.0, splay=0.2, bow=0.0, claws=3, claw_len=1.0,
                tail=4.6, tail_w=2.6, neck=3.4, neck_w=3.6, neck_y=3.6, head_lift=1.8, head=(4.0, 3.4), snout=1.0, hook=0.6, gape=1.8,
                bark=True, moss_always=True, moss_w=0.36, moss_k=1.4, brackets=((-15.0, 0.50, 4.6), (-7.0, 0.30, 4.0), (1.0, 0.52, 4.4), (12.4, 0.34, 3.8)), stride=1.8, fw=14.0, fh=15.0)
SNAPJAW = dict(S=96, cx=43.0, L=50.0, H=21.0, clear=7.0, dome='flat', brim=3.0, rim_h=3.8, leg_w=9.4, leg_up=2.0, splay=2.0, bow=1.6, claws=4, claw_len=2.6,
               tail=15.0, tail_w=5.6, tail_knobs=True, tail_lift=0.0, neck=5.0, neck_w=7.0, neck_y=6.0, head_lift=2.4, head=(9.6, 7.6), snout=5.4, hook=4.8, gape=7.0,
               keels=((1.0, 7, 3.6, True), (6.2, 7, 2.8, True), (11.4, 7, 2.2, False)), moss_always=True, moss_w=0.34, moss_k=2.4, lure=True, eye_ring=True,
               scutes=(-14.0, -4.0, 6.0, 15.0),
               reeds=((-15.0, 18.0, -1.2), (-11.0, 23.0, 0.6), (-7.0, 15.0, 1.6)), brackets=((10.0, 0.42, 4.8), (16.4, 0.28, 4.0)),
               stride=3.0, fw=24.0, fh=20.0, scales=False, idle_jaw=0.0, wind_jaw=0.8, strike_reach=1.0)
CROC = dict(S=64, cx=33.0, L=26.0, bh=4.2, belly=2.4, leg_w=3.0, tail=17.5, skull=3.8, skull_h=3.2, snout=10.0, plates=6, teeth=6, stride=2.2, fw=8.6)

SNAPPER_FORMS = [
    {'name': 'common', 'skin': 'grass_swamp', 'skin_first': 5, 'shell': 'bark', 'shell_first': 2, 'rim': 'bark', 'rim_first': 1, 'beak': 'grass_swamp', 'beak_first': 4, 'eye': ('petal_yellow', 2), 'claw': ('bark_pale', 3)},
    {'name': 'Wildmark', 'skin': 'leaf_dark', 'skin_first': 2, 'shell': 'grass_forest', 'shell_first': 1, 'rim': 'leaf_dark', 'rim_first': 1, 'beak': 'leaf_dark', 'beak_first': 2, 'eye': ('petal_yellow', 2), 'claw': ('bark_pale', 3), 'moss': 'moss_fungal', 'moss_first': 2},
    {'name': 'Dusk', 'skin': 'obsidian', 'skin_first': 1, 'shell': 'cloth_purple', 'shell_first': 0, 'rim': 'obsidian', 'rim_first': 1, 'beak': 'obsidian', 'beak_first': 2, 'eye': ('petal_yellow', 3), 'claw': ('magic_pink', 3)},
    {'name': 'Bloom', 'skin': 'cloth_pink', 'skin_first': 1, 'shell': 'leaf_blossom', 'shell_first': 2, 'rim': 'cloth_pink', 'rim_first': 1, 'beak': 'cloth_pink', 'beak_first': 2, 'eye': ('ink', 0), 'claw': ('fur_cream', 3), 'moss': 'leaf', 'moss_first': 2},
    {'name': 'Gilded', 'skin': 'gold', 'skin_first': 1, 'shell': 'gold', 'shell_first': 2, 'rim': 'brass', 'rim_first': 1, 'beak': 'brass', 'beak_first': 2, 'eye': ('ink', 0), 'claw': ('salt', 3), 'horns': 'marble'},
]
TORTOISE_FORMS = [
    {'name': 'common', 'skin': 'stone_warm', 'skin_first': 1, 'shell': 'bark', 'shell_first': 1, 'rim': 'bark_dark', 'rim_first': 1, 'beak': 'stone_warm', 'beak_first': 1, 'moss': 'leaf', 'moss_first': 2, 'bracket': 'cloth_red', 'bracket_first': 1, 'bracket_rim': 'fur_cream', 'eye': ('ink', 0), 'claw': ('bark_pale', 3)},
    {'name': 'Wildmark', 'skin': 'mud', 'skin_first': 3, 'shell': 'bark_dark', 'shell_first': 1, 'rim': 'bark_dark', 'rim_first': 0, 'beak': 'mud', 'beak_first': 3, 'moss': 'leaf_teal', 'moss_first': 1, 'bracket': 'rust', 'bracket_first': 1, 'bracket_rim': 'fur_cream', 'eye': ('ink', 0), 'claw': ('bark_pale', 3)},
    {'name': 'Pale', 'skin': 'salt', 'skin_first': 1, 'shell': 'bark_pale', 'shell_first': 2, 'rim': 'bark_pale', 'rim_first': 1, 'beak': 'salt', 'beak_first': 1, 'moss': 'cloth_green', 'moss_first': 3, 'bracket': 'cloth_red', 'bracket_first': 2, 'bracket_rim': 'petal_white', 'eye': ('petal_red', 1), 'claw': ('stone', 2)},
    {'name': 'Storm', 'skin': 'cloth_navy', 'skin_first': 2, 'shell': 'cloth_navy', 'shell_first': 1, 'rim': 'cloth_navy', 'rim_first': 0, 'beak': 'cloth_navy', 'beak_first': 2, 'moss': 'cloth_blue', 'moss_first': 2, 'bracket': 'petal_yellow', 'bracket_first': 1, 'bracket_rim': 'salt', 'eye': ('petal_yellow', 3), 'claw': ('petal_yellow', 3), 'spikes': 'petal_yellow'},
    {'name': 'Gilded', 'skin': 'gold', 'skin_first': 1, 'shell': 'gold', 'shell_first': 2, 'rim': 'brass', 'rim_first': 1, 'beak': 'brass', 'beak_first': 2, 'moss': 'leaf_gold', 'moss_first': 2, 'bracket': 'salt', 'bracket_first': 1, 'bracket_rim': 'petal_yellow', 'eye': ('ink', 0), 'claw': ('salt', 3), 'horns': 'marble'},
]
SNAPJAW_FORMS = [
    {'name': 'common', 'skin': 'grass_swamp', 'skin_first': 4, 'shell': 'bark_dark', 'shell_first': 1, 'rim': 'mud', 'rim_first': 2, 'beak': 'grass_swamp', 'beak_first': 3, 'mouth': 'fur_cream', 'mouth_first': 2,
     'moss': 'leaf', 'moss_first': 2, 'bracket': 'cloth_orange', 'bracket_first': 1, 'bracket_rim': 'fur_cream', 'eye': ('petal_yellow', 3), 'claw': ('bark_pale', 3)},
    {'name': 'Wildmark', 'skin': 'grass_forest', 'skin_first': 3, 'shell': 'soil', 'shell_first': 2, 'rim': 'soil', 'rim_first': 1, 'beak': 'grass_forest', 'beak_first': 3, 'mouth': 'fur_cream', 'mouth_first': 2,
     'moss': 'leaf_dark', 'moss_first': 2, 'bracket': 'leaf_autumn', 'bracket_first': 1, 'bracket_rim': 'fur_cream', 'eye': ('petal_yellow', 3), 'claw': ('bark_pale', 3)},
    {'name': 'Pale', 'dark_outline': True, 'skin': 'salt', 'skin_first': 1, 'shell': 'marble', 'shell_first': 1, 'rim': 'marble', 'rim_first': 0, 'beak': 'salt', 'beak_first': 1, 'mouth': 'cloth_pink', 'mouth_first': 2,
     'moss': 'cloth_green', 'moss_first': 3, 'bracket': 'cloth_pink', 'bracket_first': 2, 'bracket_rim': 'petal_white', 'eye': ('petal_red', 1), 'claw': ('stone', 2), 'reed': 'cloth_green', 'cattail': 'bark_pale'},
    {'name': 'Ember', 'skin': 'rust', 'skin_first': 0, 'shell': 'barrens', 'shell_first': 1, 'rim': 'rust', 'rim_first': 0, 'beak': 'rust', 'beak_first': 1, 'mouth': 'cloth_orange', 'mouth_first': 2,
     'moss': 'ember', 'moss_first': 1, 'bracket': 'fire', 'bracket_first': 2, 'bracket_rim': 'petal_yellow', 'eye': ('petal_yellow', 3), 'claw': ('fur_cream', 3), 'spikes': 'fire', 'reed': 'ember', 'cattail': 'coal'},
    {'name': 'Gilded', 'skin': 'gold', 'skin_first': 1, 'shell': 'gold', 'shell_first': 2, 'rim': 'brass', 'rim_first': 1, 'beak': 'brass', 'beak_first': 2, 'mouth': 'petal_yellow', 'mouth_first': 2,
     'moss': 'leaf_gold', 'moss_first': 2, 'bracket': 'salt', 'bracket_first': 1, 'bracket_rim': 'petal_yellow', 'eye': ('ink', 0), 'claw': ('salt', 3), 'horns': 'marble', 'reed': 'leaf_gold', 'cattail': 'brass'},
]
CROC_FORMS = [
    {'name': 'common', 'body': 'grass_forest', 'first': 2, 'belly': 'skin_goblin', 'belly_first': 2, 'plates': 'grass_forest', 'plates_first': 2, 'eye': ('petal_yellow', 3), 'claw': ('bark_pale', 3)},
    {'name': 'Wildmark', 'body': 'water_swamp', 'first': 2, 'belly': 'skin_goblin', 'belly_first': 2, 'plates': 'water_swamp', 'plates_first': 2, 'eye': ('petal_yellow', 3), 'claw': ('bark_pale', 3), 'stripes': 'water_swamp', 'stripe_first': 0},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'belly': 'ui_slate', 'belly_first': 2, 'plates': 'crystal_pink', 'plates_first': 0, 'eye': ('petal_yellow', 3), 'claw': ('magic_pink', 3)},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'belly': 'fur_cream', 'plates': 'cloth_pink', 'plates_first': 1, 'eye': ('ink', 0), 'claw': ('fur_cream', 3), 'moss': 'leaf'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'belly': 'petal_yellow', 'plates': 'brass', 'plates_first': 2, 'eye': ('ink', 0), 'claw': ('salt', 3), 'horns': 'marble'},
]

SPECIES = {'marsh_snapper': (SNAPPER, SNAPPER_FORMS, turtle_frames), 'shelf_tortoise': (TORTOISE, TORTOISE_FORMS, turtle_frames),
           'boss_swamp': (SNAPJAW, SNAPJAW_FORMS, turtle_frames), 'fen_croc': (CROC, CROC_FORMS, croc_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
