# 0.92.0: portraits of the named people (assets/portraits/<name>.png at 64 x 64, <name>_s.png at 32 x 32): head and shoulders, the same person
# as their world sprite (art92_people.py PEOPLE: the same hair, hat, beard, clothes and the same palette ramps, so the game's crowd colour
# swaps dress the portrait as they dress the sprite) at about three times its detail. Each size is drawn at its own size from the same
# shapes, never scaled. Light from the top left; clean tone shapes; a selective outline, ink where a part is light.
#   python3 art92_people_portraits.py
from art92_people import PEOPLE, KIDS, FINE, crowd
from art92_people_kit import *

NAMES = ['merchant', 'trader'] + ['villager_%s' % c for c in 'abcdefghijkl'] + ['villager_m%02d' % k for k in range(1, 49)] + sorted(FINE) + sorted(KIDS)      # 1.18.0: and the forty-eight more (crowd), for the customers' faces in windows


class Port:
    """A portrait being drawn: k scales the shapes (1 at 64 px, 0.5 at 32 px), cols names each part's ramp."""
    def __init__(s, size, cols):
        s.ax = 1.0; s.S = size; s.k = size / 64.0; s.c = Canvas(size, size, PAL); s.mat = {}; s.cols = dict(KEY); s.cols.update(cols)
    def M(s, part):
        r = s.cols.get(part, part)
        if r not in s.mat: s.mat[r] = s.c.material(r)
        return s.mat[r]
    def X(s, x): return 32 + (x - 32) * s.ax                          # 1.21.0: a child's shoulders are drawn narrower
    def E(s, cx, cy, rx, ry): k = s.k; return s.c.ellipse(s.X(cx) * k, cy * k, max(0.6, rx * s.ax * k), max(0.6, ry * k))
    def Pm(s, pts): k = s.k; return s.c.poly([(s.X(x) * k, y * k) for x, y in pts])
    def R(s, x0, y0, x1, y1): k = s.k; x0 = s.X(x0); x1 = s.X(x1); return s.c.rect(int(round(x0 * k)), int(round(y0 * k)), int(round(x1 * k)), int(round(y1 * k)))
    def ball(s, mask, part, cx, cy, rx, ry, amb=0.3):
        k = s.k; return s.c.sphere(mask, s.M(part), cx * k, cy * k, rx * k, ry * k, amb=amb)
    def cyl(s, mask, part, x0, x1, amb=0.3):
        k = s.k; return s.c.cylinder(mask, s.M(part), s.X(x0) * k, s.X(x1) * k, amb=amb)
    def px(s, x, y, part, step):
        k = s.k; s.c.put(int(x * k), int(y * k), PAL.col(s.cols.get(part, part), step))


def body(p, o):
    of = o.get('outfit', 'vest'); sleeve = 'coat' if of in ('tunic', 'coat', 'dress', 'robe') else 'shirt'
    torso = p.Pm([(6, 64), (8, 55), (14, 49), (25, 45.5), (39, 45.5), (50, 49), (56, 55), (58, 64)])
    main = 'coat' if of in ('tunic', 'coat', 'dress', 'robe', 'vest') else 'shirt'
    p.cyl(torso, main, 6, 58)
    sh = p.Pm([(6, 64), (8, 55), (14, 49), (20, 47), (17, 64)]) | p.Pm([(58, 64), (56, 55), (50, 49), (44, 47), (47, 64)])
    if of in ('vest', 'apron'):                                       # the shirt's sleeves at the shoulders
        p.cyl(torso & sh, 'shirt', 6, 58)
    if of == 'vest':
        v = p.Pm([(26, 45.5), (38, 45.5), (35, 64), (29, 64)]); p.cyl(torso & v, 'shirt', 26, 38, amb=0.5)
        for y in range(48, 64, 5): p.px(32, y, 'trim', 3)               # buttons down the shirt
    elif of == 'coat':
        v = p.Pm([(27, 45.5), (37, 45.5), (34.5, 64), (29.5, 64)]); p.cyl(torso & v, 'shirt', 27, 37, amb=0.5)
        lap = p.Pm([(25, 46), (29, 46), (30, 58), (27, 54)]) | p.Pm([(39, 46), (35, 46), (34, 58), (37, 54)])
        p.c.add(lap & torso, 0.22)
    elif of in ('tunic', 'dress', 'robe'):
        v = p.Pm([(28, 45.5), (36, 45.5), (32, 51)]); p.cyl(torso & v, 'shirt', 28, 36, amb=0.5)
        if of == 'robe': p.c.fill(p.Pm([(31, 51), (33, 51), (33.5, 64), (30.5, 64)]) & torso, p.M('trim'), 0.7)
    elif of == 'apron':
        bib = p.R(23, 53, 41, 64); p.cyl(torso & bib, 'coat', 23, 41, amb=0.4)
        for x0 in (23, 39): p.c.fill(p.R(x0, 47, x0 + 2, 53) & torso, p.M('coat'), 0.55)
    if o.get('neck') == 'scarf':
        sc = p.E(32, 46.5, 12.5, 4) | p.Pm([(34, 47), (39, 47), (40, 58), (36, 57)])
        p.ball(sc, 'scarf', 28, 44, 14, 8)
    elif o.get('neck') == 'collar':
        col = p.Pm([(24, 45), (31, 46), (27, 51)]) | p.Pm([(40, 45), (33, 46), (37, 51)])
        p.c.face(col, p.M('shirt'), (-0.2, -0.6, 0.8), amb=0.55)
    if o.get('deck'): p.c.fill(p.R(46, 57, 52, 64) & torso, p.M('cloth_purple'), 0.55)


def head(p, o):
    neck = p.R(27, 36, 37, 47.5); p.c.fill(neck, p.M('skin'), 0.38)
    ears = p.E(17, 29.5, 2.8, 3.8) | p.E(47, 29.5, 2.8, 3.8)
    p.ball(ears, 'skin', 26, 22, 26, 22, amb=0.35)
    face = p.E(32, 26, 15, 15) | p.E(32, 31, 13.2, 11)
    p.ball(face, 'skin', 27, 20, 22, 22, amb=0.42)
    return face


def features(p, o, face):
    k = p.k; big = p.S >= 64; ink = PAL.col('ink', 1); eye = PAL.col(p.cols.get('eye', 'cloth_blue'), 2); hi = PAL.col('petal_white', 4)
    hair_c = p.cols.get('hair', 'hair_brown'); brow = PAL.col(hair_c if o.get('hair', 'short') != 'bald' else p.cols['skin'], 1)
    if big:
        for ex in (24, 37):                                           # an eye: a dark oval, the iris at its foot, a glint at the top left
            for (dx, dy) in ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (3, 2), (0, 3), (3, 3), (1, 4), (2, 4)): p.c.put(ex + dx, 27 + dy, ink)
            for (dx, dy) in ((1, 3), (2, 3), (1, 2)): p.c.put(ex + dx, 27 + dy, eye)
            p.c.put(ex + 1, 28, hi)
            for dx in range(-1, 4): p.c.put(ex + dx, 24 - (1 if dx in (0, 1) else 0) + (1 if ex == 37 and dx == 3 else 0) + (1 if ex == 24 and dx == -1 else 0), brow)      # an arched brow
        sk = p.cols['skin']
        p.c.put(32, 32, PAL.col(sk, 1)); p.c.put(33, 33, PAL.col(sk, 1)); p.c.put(32, 33, PAL.col(sk, 2))       # the nose: a little shade under it
        for x in range(30, 35): p.c.put(x, 37, PAL.col(sk, 0) if x in (31, 32, 33) else PAL.col(sk, 1))     # a small, gentle mouth
        p.c.put(29, 36, PAL.col(sk, 1)); p.c.put(35, 36, PAL.col(sk, 1))
        if o.get('old'):
            for (x, y) in ((22, 30), (21, 31), (42, 30), (43, 31), (30, 20), (31, 20), (32, 20), (33, 20)): p.c.put(x, y, PAL.col(sk, 1))
        bl = BLUSH.get(p.cols['skin'], ('berry', 4))                    # 0.92.0 (round 2): cheeks, freckles and spectacles, as on the sprite
        bare = lambda x, y: p.c.m[y, x] == p.M('skin') and (x, y) not in p.c.fixed      # skin a beard or a fringe has not covered
        for (x, y) in ((21, 34), (22, 34), (23, 34), (41, 34), (42, 34), (43, 34)):
            if bare(x, y): p.c.put(x, y, PAL.col(*bl))
        if o.get('freckles'):
            for (x, y) in ((22, 32), (24, 33), (40, 32), (42, 33)): p.c.put(x, y, PAL.col(sk, 1))
        if o.get('glasses'):                                          # half-moon spectacles: a rim under each eye, a bridge over the nose
            g = o['glasses']
            for ex in (24, 37):
                for dx in range(0, 4): p.c.put(ex + dx, 33, PAL.col(g, 2))
                for (dx, dy) in ((-1, 32), (4, 32), (-1, 31), (4, 31), (-1, 30), (4, 30)): p.c.put(ex + dx, dy, PAL.col(g, 3))
            for x in range(29, 36): p.c.put(x, 30, PAL.col(g, 3))
    else:                                                             # at 32 px: the sprite's own eye (ink over iris), a brow, a nose, a mouth
        for ex in (12, 19):
            p.c.put(ex, 13, ink); p.c.put(ex, 14, eye); p.c.put(ex - (1 if ex == 12 else 0), 11, brow); p.c.put(ex + (1 if ex == 19 else 0), 11, brow)
        sk = p.cols['skin']; p.c.put(16, 16, PAL.col(sk, 1)); p.c.put(15, 18, PAL.col(sk, 0)); p.c.put(16, 18, PAL.col(sk, 0))


def hair(p, o, front=True):
    st = o.get('hair', 'short'); hr = 'hair'
    if st == 'bald': return
    if not front:                                                     # what hangs behind the head and shoulders
        if st == 'long': p.ball(p.R(13, 22, 51, 56) & ~p.R(20, 22, 44, 70), hr, 30, 30, 22, 26)
        if st == 'pony': p.ball(p.E(50, 32, 4.5, 9) | p.E(52, 42, 3.5, 6), hr, 48, 30, 8, 14)
        if st == 'braid': p.ball(p.E(47, 34, 4, 4) | p.E(48, 41, 3.6, 3.6) | p.E(48, 48, 3.2, 3.2), hr, 46, 36, 6, 14)
        if st == 'twin':
            for cx in (12, 52): p.ball(p.E(cx, 34, 5, 9) | p.E(cx, 44, 4, 6), hr, cx - 2, 30, 7, 14)
        return
    cap = p.E(32, 22, 17.5, 15.5) & p.R(0, 0, 64, 21)
    if st in ('short', 'pony', 'braid', 'twin', 'messy', 'swept', 'bun'):
        sides = p.R(14.5, 18, 19.5, 31) | p.R(44.5, 18, 49.5, 31)
        if st in ('pony', 'braid', 'twin', 'bun'): sides = p.R(14.5, 18, 19, 27) | p.R(45, 18, 49.5, 27)
        fr = p.Pm([(15, 20), (49, 20), (48, 25), (44, 22), (41, 26), (37, 22), (33, 25), (29, 21), (25, 25), (21, 21), (17, 24)])
        if st == 'swept': fr = p.Pm([(15, 20), (49, 20), (49, 24), (44, 30), (40, 25), (33, 23), (24, 23), (17, 24)])
        if st == 'messy': fr = fr | p.Pm([(20, 9), (23, 2), (26, 9)]) | p.Pm([(30, 7), (34, 0), (37, 7)]) | p.Pm([(40, 9), (45, 3), (45, 11)])
        m = cap | sides | fr
        p.ball(m, hr, 25, 12, 24, 22, amb=0.25)
        if st == 'bun':
            b = p.E(32, 6, 7, 5.5); p.ball(b, hr, 29, 4, 8, 7); p.c.fill(p.E(32, 11, 4.5, 1.2), p.M('trim'), 0.7)
        if st in ('pony', 'twin'): p.c.fill(p.E(47.5 if st == 'pony' else 15, 24, 1.6, 1.6) | (p.E(49, 24, 1.6, 1.6) if st == 'twin' else np.zeros_like(cap)), p.M('trim'), 0.7)
    elif st in ('long', 'bob'):
        low = 52 if st == 'long' else 40
        m = cap | p.R(13.5, 18, 20.5, low) | p.R(43.5, 18, 50.5, low) | p.Pm([(15, 20), (49, 20), (47, 25), (32, 22), (17, 25)])
        if st == 'bob': m = m | p.Pm([(15, 20), (49, 20), (49, 25), (15, 25)])
        p.ball(m, hr, 25, 14, 26, 30, amb=0.25)
        for x in (17, 47): p.c.add(p.R(x, 30, x + 1, low) & m, -0.18)  # a strand line down each side
    elif st == 'curly':
        m = np.zeros((p.S, p.S), bool)
        for (cx, cy, r) in ((32, 10, 8), (22, 13, 7), (42, 13, 7), (16, 21, 6), (48, 21, 6), (15, 30, 5), (49, 30, 5), (27, 7, 6), (37, 7, 6)):
            e = p.E(cx, cy, r, r); m |= e
        m &= ~p.E(32, 30, 12.5, 11) | p.R(0, 0, 64, 21)
        p.ball(m, hr, 26, 10, 26, 24, amb=0.25)
        for (cx, cy, r) in ((22, 13, 7), (42, 13, 7), (16, 21, 6), (48, 21, 6), (32, 10, 8)): p.c.add(p.E(cx + r * 0.4, cy + r * 0.4, r * 0.5, r * 0.5) & m, -0.12)
    elif st == 'crest':
        sidesm = (p.E(32, 22, 16.5, 14.5) & p.R(0, 0, 64, 22)) & ~p.R(26, 0, 38, 64)
        p.c.fill(sidesm, p.M(hr), 0.3)
        p.ball(p.Pm([(26, 14), (29, 2), (35, 0), (38, 12), (36, 20), (28, 20)]), hr, 30, 6, 10, 14)


def beard(p, o):
    st = o.get('beard', 'none')
    if st == 'none' or not st: return
    if st == 'moustache':
        p.c.fill(p.Pm([(26, 35), (38, 35), (36, 37.5), (32, 36.2), (28, 37.5)]), p.M('hair'), 0.62); return
    jaw = (p.E(32, 31, 13.2, 11) & p.R(0, 32, 64, 64)) & ~p.E(32, 33, 7, 3.6)
    if st == 'full': jaw = jaw | (p.E(32, 41, 11, 9) & ~p.E(32, 34.5, 4.5, 2.2))
    p.ball(jaw, 'hair', 28, 32, 18, 16, amb=0.3)
    p.c.fill(p.Pm([(26, 35), (38, 35), (36, 37.5), (32, 36.2), (28, 37.5)]), p.M('hair'), 0.62)      # the moustache
    for x in range(31, 34): p.c.put(int(x * p.k), int(38 * p.k), PAL.col(p.cols['hair'], 0))


def hat(p, o):
    h = o.get('hat')
    if not h: return
    if h == 'straw':
        brim = p.E(32, 17, 27, 5.5); crown = p.E(32, 11, 13, 9) & p.R(0, 0, 64, 16)
        p.ball(brim, 'hat', 26, 14, 30, 8, amb=0.35); p.ball(crown, 'hat', 28, 6, 14, 10, amb=0.35)
        p.c.fill(p.R(19, 13, 45, 16) & crown, p.M('trim'), 0.62)
    elif h == 'cap':
        crown = p.E(32, 16, 17, 11) & p.R(0, 0, 64, 20); p.ball(crown, 'hat', 26, 8, 18, 12, amb=0.3)
        vis = p.E(32, 20, 17.5, 3.6) & p.R(0, 19, 64, 64); p.c.face(vis, p.M('hat'), (0, -0.7, 0.7), amb=0.35)
        p.c.fill(p.E(32, 5.5, 2, 1.6), p.M('trim'), 0.7)
    elif h == 'wizard':
        brim = p.E(32, 16, 27, 5.2); p.ball(brim, 'hat', 26, 13, 30, 8, amb=0.35)
        cone = p.Pm([(19, 15), (45, 15), (39, 6), (34, 0), (28, 1), (24, 6)]); p.ball(cone, 'hat', 28, 4, 16, 14, amb=0.3)
        p.c.fill(p.R(19, 12, 45, 15) & cone, p.M('trim'), 0.7)
    elif h == 'hood':
        hood = (p.E(32, 25, 19.5, 20) | p.Pm([(10, 64), (14, 46), (50, 46), (54, 64)])) & ~(p.E(32, 30, 12.5, 13.5))
        p.ball(hood, 'hat', 26, 16, 24, 26, amb=0.3)
    elif h == 'bandana':
        band = p.E(32, 17, 17, 4.5) & p.R(0, 14, 64, 21); p.ball(band, 'hat', 28, 14, 18, 6, amb=0.35)
    elif h == 'headscarf':
        sc = (p.E(32, 18, 18.5, 13) & p.R(0, 0, 64, 22)) | (p.E(32, 22, 18.8, 9.5) & ~p.R(18, 0, 46, 64))      # a kerchief knotted at the nape, as on the sprite
        p.ball(sc, 'hat', 26, 10, 20, 16, amb=0.3)
        for (x, y) in ((22, 12), (32, 7), (42, 12), (27, 18), (37, 18), (16, 21), (48, 21)): p.c.fill(p.E(x, y, 1.3, 1.3) & sc, p.M('trim'), 0.72)
    elif h == 'beanie':
        cap = p.E(32, 15, 17, 12) & p.R(0, 0, 64, 20); p.ball(cap, 'hat', 26, 8, 18, 14, amb=0.3)
        fold = p.E(32, 19, 17.5, 3.4) & p.R(0, 16, 64, 23); p.c.face(fold, p.M('hat'), (0, -0.5, 0.8), amb=0.3); p.c.fill(p.E(32, 3.5, 3.4, 3), p.M('trim'), 0.7)
    elif h == 'beret':
        br = p.E(33, 12, 17, 6); p.ball(br, 'hat', 28, 8, 18, 8, amb=0.3); p.c.fill(p.E(33, 6, 1.6, 1.6), p.M('trim'), 0.7)


def portrait(name, size):
    o = PEOPLE.get(name) or FINE.get(name) or KIDS[name]; p = Port(size, o.get('cols', {})); child = o['build'] == 'child'
    hair(p, o, front=False); p.ax = 0.74 if child else 1.0; body(p, o); p.ax = 1.0; face = head(p, o); hair(p, o, True); beard(p, o); hat(p, o); features(p, o, face)
    cuts = {}
    for r, mi in p.mat.items():
        n = len(PAL.ramp(r)); cuts[mi] = ([0.42, 0.66, 0.9] if n >= 5 else [0.5, 0.8], 1)
    img = p.c.render(steps=cuts, min_patch=3 if size >= 64 else 2)
    fig = Fig(p.cols, size, size)                                     # the outline rule people use: ink where a part is light
    a = np.array(img)
    for y, x in zip(*np.nonzero(a[..., 3] > 0)):
        st = PAL.step_of(a[y, x, :3]); fig.m[y, x] = st[0] if st else 'ink'
    out = people_outline(img, fig)
    if not child: return out
    low = Image.new('RGBA', (size, size)); low.paste(out, (0, 5 * size // 64)); return low      # a child stands lower in the frame


def install(only=None):
    crowd(); out = []
    for n in only or NAMES:
        for size, suf in ((64, ''), (32, '_s')):
            im = portrait(n, size); im.save(P('assets/portraits/%s%s.png' % (n, suf))); out.append((n + suf, im))
    print('portraits written:', len(out))
    return out


if __name__ == '__main__':
    out = install(sys.argv[1:] or None)
    if os.environ.get('PREVIEW'):                                       # 0.92.0 (round 2): contact sheets only when asked for (PREVIEW=dir), never into a shared folder by default
        sheet([(n, im) for n, im in out if not n.endswith('_s')], os.path.join(PREVIEW, 'people_portraits.png'), scale=3, cols=7, bg=PAL.col('ui_walnut', 3))
        sheet([(n, im) for n, im in out if n.endswith('_s')], os.path.join(PREVIEW, 'people_portraits_small.png'), scale=4, cols=7, bg=PAL.col('ui_walnut', 3))
