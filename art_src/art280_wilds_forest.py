"""1.18.0: Thornwood's small places: see art280_wilds_a.py."""
from art280_wilds_a import *
zone('forest')
D_, W_, L_ = ('wood_dark', 2), ('wood', 3), ('wood_light', 3)


# ------------------------------------------------------------------ the Clubhouse
@piece('wa_treehouse', (1, 1), 'lamp', (37, 60), .9)
def _():
    """A plank house up in an oak: a rope ladder, a lamp, a bucket on a rope, a flag."""
    r = random.Random(3); back = tree(124, 136, TR.ball_ring(r, 62, 36, 52, 30, 14, 14), 'leaf_dark', 'bark_dark', cx=64, tw=17, top=50, seed=9, moss='grass_forest', limbs=((62, 96, 22, 62, 8, 4), (66, 92, 104, 58, 8, 4), (64, 84, 62, 40, 8, 5)))
    v = Vox(5, 2, 52); v.box(4, 8, 6, 76, 30, 9, W_, seam=('x', 7)); v.box(4, 29, 5, 76, 31, 9, D_)
    H = 34; v.box(18, 9, 9, 62, 24, H, ('wood', 3), seam=('x', 6)); v.box(18, 23, 9, 20, 25, H, D_); v.box(60, 23, 9, 62, 25, H, D_); v.box(34, 23, 9, 46, 25, 28, ('wood_dark', 2)); v.box(35, 24, 9, 45, 25, 27, ('light_warm', 1), glow=True); v.box(35, 24, 9, 40, 26, 27, ('cloth_green', 2)); v.box(39, 26, 17, 40, 27, 19, ('brass', 4))
    v.ycyl(23, 26, 53.5, 22, 4.4, D_); v.ycyl(24, 27, 53.5, 22, 3.2, ('light_warm', 2), glow=True); v.box(53, 26, 18, 54, 27, 26, D_); v.box(49, 26, 22, 58, 27, 23, D_); v.box(22, 24, 15, 31, 26, 25, D_); v.box(23, 25, 16, 30, 26, 24, ('light_warm', 2), glow=True); v.box(26, 26, 16, 27, 27, 24, D_); v.box(48, 24, 12, 58, 25, 16, ('wood_light', 3)); v.box(20, 24, 28, 32, 25, 32, ('wood_light', 2))
    slope(v, 14, 66, 28, H - 3, 15, H + 9, 3, ('cloth_red', 2)); slope(v, 14, 66, 4, H - 3, 15, H + 9, 3, ('cloth_red', 2))
    for x in range(14, 66, 6): slope(v, x + 5, x + 6, 28, H - 3, 15, H + 9, 3, ('cloth_red', 1))
    v.box(56, 12, H, 58, 14, H + 17, W_)
    for x in (6, 72): v.box(x, 28, 9, x + 2, 30, 18, W_)
    v.box(6, 28, 17, 26, 30, 18, L_); v.box(54, 28, 17, 74, 30, 18, L_)
    p = Pic(124, 136); p.put(back, 0, 0); q = Pic(124, 136); [q.line([(64, 104), (x, 88)], 'wood:2', w=4) for x in (34, 93)]; q.edge('wood:0'); p.put(q, 0, 0); h = done(v, shadow=False); p.put(h, 22, 90 - h.h + 3)
    for b in ([(24, 30, 12, 9), (14, 40, 9, 7), (30, 22, 9, 7)], [(100, 32, 12, 9), (110, 42, 9, 7)], [(52, 17, 11, 8), (66, 15, 11, 8)]): leafy(p, b, 'leaf_dark', 12, line=False, bias=.05)
    f = Pic(124, 136); f.box(80, 6, 82, 34, 'wood:3'); f.poly([(82, 7), (98, 10), (93, 14), (98, 19), (82, 19)], 'cloth_yellow:3'); f.poly([(82, 15), (95, 17), (98, 19), (82, 19)], 'cloth_yellow:2'); f.px([(86, 11), (87, 11), (90, 12), (91, 12), (87, 14), (88, 14), (89, 14), (88, 15)], 'ink:1'); f.edge('wood:0'); p.put(f, 0, 0)
    q = Pic(124, 136)                                                     # the rope ladder, a little crooked
    for i in range(0, 42): y = 88 + i; x = 79 + math.sin(i * .11) * 1.6; q.px([(x, y), (x + 9, y)], 'straw:3'); (q.box(x, y, x + 10, y + 2, 'wood_light:3') if i % 6 == 3 else None)
    q.edge('wood:0'); p.put(q, 0, 0); q = Pic(124, 136); q.line([(27, 86), (27, 106)], 'straw:2'); q.box(23, 106, 32, 113, 'wood:3'); q.box(23, 106, 32, 107, 'wood:4'); q.box(23, 109, 32, 110, 'iron:3'); q.edge('wood:0'); p.put(q, 0, 0); p.shade(65, 131.5, 22, 3); return p.trim()
@piece('wa_keepout', (1, 1))
def _():
    """A sign: grown-ups, crossed out."""
    v = Vox(1, 1, 30); v.box(7, 8, 0, 10, 10, 17, W_); v.box(1, 9, 11, 15, 11, 26, L_); v.box(1, 9, 25, 15, 11, 26, ('wood_light', 4)); p = done(v); x, y = spot(v, p, 2, 10, 24)
    p.put(asc("""
r...hh....r
.r.hhhh..r.
..rhhhh.r..
...rhh.r...
....rrr....
...hrrrh...
..hrhhhrh..
..rhhhhhr..
.r.hhhhh.r.
r..hh.hh..r
""", {'h': 'ink:2', 'r': 'cloth_red:3'}), x + 1, y + 1); return p.trim()


# ------------------------------------------------------------------ the Quiet Library
@piece('wa_library', (5, 1), 'candle', (30, 82))
def _():
    """Shelves of books built between two old oaks that have grown together overhead."""
    p = Pic(128, 138); r = random.Random(8); b = Pic(128, 138); b.box(24, 58, 104, 130, 'wood_dark:1')
    BK = ('cloth_red', 'cloth_blue', 'cloth_green', 'cloth_yellow', 'cloth_purple', 'cloth_teal', 'leather', 'cloth_navy', 'cloth_brown', 'cloth_white', 'cloth_orange')
    for k in range(5):                                                    # five shelves: books upright, leaning, lying, and a gap or two
        y1 = 72 + k * 14; b.box(24, y1, 104, y1 + 3, 'wood:3'); b.box(24, y1, 104, y1 + 1, 'wood:4'); b.box(24, y1 + 2, 104, y1 + 3, 'wood:1'); x = 25
        while x < 102:
            q = r.random(); c = r.choice(BK); h = r.randrange(7, 11); w = r.randrange(2, 5)
            if q < .07: x += r.randrange(3, 7); continue
            if q < .16 and x < 92:
                for j in range(r.randrange(2, 4)): c2 = r.choice(BK); b.box(x, y1 - 2 - j * 2, x + 10 - j, y1 - j * 2, (c2, 3)); b.box(x, y1 - 1 - j * 2, x + 10 - j, y1 - j * 2, (c2, 1))
                x += 12; continue
            b.box(x, y1 - h, x + w, y1, (c, 2)); b.box(x, y1 - h, x + 1, y1, (c, 3)); b.box(x, y1 - h, x + w, y1 - h + 1, (c, 4))
            if w > 2: b.box(x, y1 - h + 3, x + w, y1 - h + 4, 'gold:3' if r.random() < .5 else (c, 4))
            b.px([(x + w - 1, yy) for yy in range(y1 - h + 1, y1)], (c, 1)); x += w
    b.edge('wood_dark:0'); p.put(b, 0, 0); q = Pic(128, 138); ladder(q, 78, 133, 72, 64, w=9, c='wood_light', gap=6); p.put(q, 0, 0)
    lt = tree(128, 138, [], 'leaf_dark', 'bark_dark', cx=17, tw=17, top=34, seed=4, moss='grass_forest', limbs=((17, 62, 52, 34, 9, 5), (15, 56, 6, 34, 6, 4))); rt = tree(128, 138, [], 'leaf_dark', 'bark_dark', cx=111, tw=16, top=34, seed=6, moss='grass_forest', limbs=((111, 60, 76, 32, 9, 5), (113, 56, 122, 34, 6, 4)))
    p.put(lt, 0, 0); p.put(rt, 0, 0); leafy(p, TR.ball_ring(random.Random(11), 64, 30, 60, 26, 17, 13), 'leaf_dark', 7)
    for x, y0, n in ((34, 54, 12), (47, 57, 7), (92, 55, 14), (84, 57, 6), (26, 50, 20)): p.px([(x + (i // 3) % 2, y0 + i) for i in range(n)], 'leaf:2'); p.px([(x + 1 - (i // 3) % 2, y0 + i) for i in range(1, n, 3)], 'leaf:4')      # ivy down from the leaves
    for x, y in ((29, 82), (99, 96)): p.box(x - 1, y, x + 3, y + 5, 'cloth_white:3'); p.box(x, y - 3, x + 1, y, 'fire:4'); p.px([(x, y - 4)], 'fire:5'); p.box(x - 2, y + 5, x + 4, y + 6, 'brass:3')
    p.shade(64, 133.5, 56, 3); return p.trim()
@piece('wa_readchair', (1, 1))
def _():
    v = Vox(2, 1, 38); G, g = ('cloth_red', 3), ('cloth_red', 2); [v.box(x, y, 0, x + 3, y + 3, 4, D_) for x in (4, 25) for y in (3, 12)]; v.box(4, 1, 4, 28, 14, 9, g); v.box(6, 1, 8, 26, 4, 30, G); v.box(5, 1, 29, 27, 4, 31, D_); v.box(8, 4, 9, 24, 15, 13, ('cloth_red', 4)); v.box(3, 3, 4, 8, 15, 18, G); v.box(24, 3, 4, 29, 15, 18, G); v.box(3, 14, 4, 8, 16, 18, D_); v.box(4, 15, 5, 7, 16, 17, g); v.box(24, 14, 4, 29, 16, 18, D_); v.box(25, 15, 5, 28, 16, 17, g); v.box(3, 1, 16, 7, 5, 26, G); v.box(25, 1, 16, 29, 5, 26, G)
    for x, z in ((11, 26), (16, 26), (21, 26), (13, 22), (19, 22)): v.box(x, 3, z, x + 1, 5, z + 1, ('gold', 3), flat=True)
    p = done(v); x, y = spot(v, p, 11, 12, 13); q = Pic(p.w, p.h); q.poly([(x, y - 5), (x + 5, y - 4), (x + 5, y + 2), (x, y + 1)], 'ui_paper:4'); q.poly([(x + 5, y - 4), (x + 10, y - 5), (x + 10, y + 1), (x + 5, y + 2)], 'ui_paper:3'); q.px([(x + 1, y - 3), (x + 2, y - 3), (x + 3, y - 3), (x + 1, y - 1), (x + 2, y - 1), (x + 7, y - 3), (x + 8, y - 3), (x + 7, y - 1)], 'ui_paper:0'); q.edge('cloth_navy:1'); p.put(q, 0, 0); return p.trim()
@piece('wa_readlamp', (1, 1), 'lamp', (11, 12), .8)
def _():
    p = Pic(24, 56); p.box(11, 16, 13, 51, 'brass:3'); p.box(12, 16, 13, 51, 'brass:2'); p.mask(p.ell(12, 51, 6, 2.6), 'brass:2'); p.mask(p.ell(11, 50, 4, 1.6), 'brass:4'); p.box(11, 30, 14, 32, 'brass:4'); p.edge('brass:0'); q = Pic(24, 56); q.poly([(7, 3), (17, 3), (22, 17), (2, 17)], 'cloth_yellow:4'); q.poly([(14, 3), (17, 3), (22, 17), (16, 17)], 'cloth_yellow:3'); q.poly([(7, 3), (9, 3), (6, 17), (2, 17)], 'cloth_yellow:3'); q.mask(q.ell(11.5, 13, 5, 5), 'light_warm:2', over=True); q.mask(q.ell(11.5, 13, 2.6, 3), 'fire:5', over=True)
    q.box(6, 3, 18, 5, 'cloth_red:3'); q.box(2, 16, 23, 18, 'cloth_red:3'); q.px([(x, 18) for x in range(2, 23, 2)] + [(x, 19) for x in range(2, 23, 2)], 'gold:3'); q.edge('cloth_red:0'); p.put(q, 0, 0); p.shade(12, 52, 7, 2); return p.trim()
@piece('wa_bookpile', (1, 1), solid=False)
def _():
    v = Vox(2, 1, 20); r = random.Random(3); z = 0
    for k, c in enumerate(('cloth_blue', 'leather', 'cloth_red', 'cloth_teal', 'cloth_yellow')): dx, dy = r.randrange(-2, 3), r.randrange(-1, 2); w = 16 - k; v.box(8 + dx, 4 + dy, z, 8 + dx + w, 14 + dy, z + 3, (c, 3)); v.box(9 + dx, 13 + dy, z + 1, 8 + dx + w, 14 + dy, z + 2, ('ui_paper', 3), flat=True); z += 3
    v.box(22, 6, 0, 29, 15, 2, ('cloth_purple', 3)); v.box(22, 14, 1, 29, 15, 2, ('ui_paper', 3), flat=True); return done(v).trim()
@flat('wa_rug_moss')
def _():
    p = Pic(120, 64); x, y = p.grid(); th = np.arctan2((y - 32) / 30, (x - 60) / 58); rim = np.sin(th * 9) * .025 + np.sin(th * 17 + 1) * .015; d0 = np.hypot((x - 60) / 58, (y - 32) / 30); d = np.where(d0 > .84, d0 + rim, d0)
    for k, c in ((1, 'cloth_green:0'), (.965, 'cloth_green:1'), (.86, 'gold:2'), (.83, 'cloth_green:2'), (.6, 'cloth_yellow:1'), (.57, 'cloth_red:1'), (.34, 'gold:2'), (.30, 'cloth_green:1')): p.mask(d < k, c)
    p.mask((d < .80) & (d > .64) & (np.sin(th * 14) > .72), 'cloth_yellow:2'); p.mask((d < .53) & (d > .38) & (np.sin(th * 8) > .6), 'cloth_red:3'); lf = TR.leaf_field(120, 64, 6, (4, 2), 700); p.mask((d < 1) & (d > .8) & (lf > .62), 'leaf_dark:3'); p.mask((d < 1) & (d > .87) & (lf < -.5), 'leaf_dark:2'); return p.trim(False)      # the moss has begun to take its edge


# ------------------------------------------------------------------ the Night Council
OWLS = ((26, 40, 'hollow_owl', 0, 11), (48, 26, 'hollow_owl', 2, 0), (92, 32, 'ember_owl', 0, 11), (70, 26, 'hollow_owl', 0, 11), (12, 62, 'ember_owl', 0, 0), (110, 54, 'hollow_owl', 2, 11), (36, 72, 'ember_owl', 1, 11), (86, 70, 'hollow_owl', 0, 11), (60, 56, 'hollow_owl', 0, 11))
@piece('wa_owltree', (1, 1))
def _():
    """A dead oak with nine owls on it, all looking at you."""
    p = tree(124, 134, [], 'leaf_dark', 'bark_dark', cx=62, tw=18, top=38, seed=5, moss='grass_forest', limbs=((62, 96, 14, 72, 8, 3), (62, 100, 34, 82, 5, 3), (64, 92, 112, 64, 8, 3), (66, 98, 88, 80, 5, 3), (60, 70, 28, 50, 7, 3), (64, 66, 94, 42, 7, 3), (61, 50, 48, 36, 6, 3), (63, 46, 72, 20, 6, 3), (14, 72, 6, 64, 3, 2), (112, 64, 120, 54, 3, 2), (28, 50, 14, 46, 3, 2), (94, 42, 106, 30, 3, 2), (72, 20, 80, 10, 3, 2), (48, 36, 38, 24, 3, 2)))
    p.mask(p.ell(62, 106, 5, 7.5), 'ink:0'); p.mask(p.ell(62.5, 107, 4, 6.4), 'ink:1'); r = random.Random(2)
    for x, y in ((21, 74), (100, 73), (82, 48), (40, 58)): p.px([(x + (i // 3) % 2, y + i) for i in range(8)], 'grass_forest:4'); p.px([(x + 1, y + i) for i in range(1, 8, 3)], 'grass_forest:5')
    for x, foot, who, look_, fr in sorted(OWLS, key=lambda o: o[1]): p.stand(beast(who, fr, look_, flip=x > 62 and fr == 0), x, foot + 8)
    p.shade(63, 129.5, 21, 3); return p.trim()
@move('wa_owlblink', [[1, 3.4], [0, .16], [1, 1.9], [0, .12], [1, .1], [0, .12], [1, 4.2]])
def _():
    """Two eyelids: laid over an owl's eyes for a moment."""
    a = Pic(10, 4)
    for x in (0, 6): a.box(x, 0, x + 4, 4, 'bark:4'); a.box(x, 3, x + 4, 4, 'bark:1')
    return [a, Pic(10, 4)]


# ------------------------------------------------------------------ the Bath
@piece('wa_bearbath', (3, 1), 'campfire', (33, 74), .6)
def _():
    """A bear in a tub, a folded towel on his head, a duck, a small fire to keep it warm."""
    BR = rr('bark', 0, 5); DK = rr('bark_dark', 0, 4)
    def f(c):
        for x in (24, 46): c.paint(c.ell(x, 17, 6, 6), BR, steps=[1, 2, 3], mix=0.); c.paint(c.ell(x, 18, 3.2, 3.4), BR, steps=[1], mix=0., line=None, cast=False)
        b = c.blob([(12, 58), (12, 42), (20, 32), (35, 30), (50, 32), (58, 42), (58, 58)], 3); c.paint(b, BR, steps=[1, 2, 3, 4]); h = c.blob([(19, 34), (18, 24), (24, 15), (35, 12), (46, 15), (52, 24), (51, 34), (44, 41), (35, 43), (26, 41)], 3); c.paint(h, BR, steps=[2, 3, 3, 4], k=1.3)
        m = c.ell(35, 34, 9, 6.6); c.paint(m, BR, steps=[4, 5], mix=0., line=2); c.set(c.ell(35, 30.4, 3.4, 2.4), 0, BR); c.set(c.ell(34, 29.8, 1.2, .8), 2, BR); c.set(c.limb([(30, 36), (33, 38.4), (35, 37), (37, 38.4), (40, 36)], [.7] * 5), 0, BR)
        for x in (26, 44): c.set(c.limb([(x - 3.4, 27.6), (x, 25.8), (x + 3.4, 27.6)], [.8, .9, .8]), 0, BR); c.set(c.ell(x, 32.4, 2.4, 1.4), 4, BR)
    b = grown(70, 62, f); p = Pic(70, 92); p.put(b, 0, 10); w = Pic(70, 92); x, y = w.grid(); w.mask(w.ell(35, 58, 30, 8), 'wood:1'); w.mask(w.ell(35, 58, 27, 6.4), 'water:5'); w.mask(w.ell(35, 58, 27, 6.4) & (np.sin(x * .5 + y * .9) > .55), 'water:6'); w.mask(w.ell(35, 58, 27, 6.4) & (np.sin(x * .5 + y * .9) < -.86), 'foam:0')
    a = np.array(w.im); inb = np.array(p.im)[..., 3] > 0; front = y > 56; a[inb & ~front] = 0; w.im = Image.fromarray(a); p.put(w, 0, 0)
    for cx in (18, 52): q = Pic(70, 92); q.mask(q.ell(cx, 55, 7, 4.4), 'bark:3'); q.mask(q.ell(cx - 1, 54, 5, 2.6), 'bark:4'); q.edge('bark:0'); q.px([(cx - 3, 58), (cx, 58), (cx + 3, 58)], 'ink:1'); p.put(q, 0, 0)      # his paws on the rim
    t = Pic(70, 92); m = (x > 4) & (x < 66) & (y > 58 + 8 * np.sqrt(np.clip(1 - ((x - 35) / 31) ** 2, 0, 1)) - 1.5) & (y < 76 + 7 * np.sqrt(np.clip(1 - ((x - 35) / 31) ** 2, 0, 1))); u = (x - 35) / 31; t.mask(m, 'wood:3'); t.mask(m & (u < -.55), 'wood:4'); t.mask(m & (u > .25), 'wood:2'); t.mask(m & (u > .78), 'wood:1'); th = np.arcsin(np.clip(u, -1, 1)); t.mask(m & (np.mod(th * 5.2, 1) < .11), 'wood:1'); e = 8 * np.sqrt(np.clip(1 - u * u, 0, 1)); t.mask(m & (y > 62 + e) & (y < 65 + e), 'iron:3'); t.mask(m & (y > 62 + e) & (y < 63 + e), 'iron:5'); t.mask(m & (y > 71 + e) & (y < 74 + e), 'iron:2'); t.edge('wood:0'); p.put(t, 0, 0)
    for cx in (18, 52): q = Pic(70, 92); q.mask(q.ell(cx, 63.5, 6.4, 4.6), 'bark:3'); q.mask(q.ell(cx - 1, 62.4, 4.4, 2.8), 'bark:4'); q.edge('bark:0'); q.px([(cx - 3, 67), (cx - 3, 66), (cx, 67), (cx, 66), (cx + 3, 67), (cx + 3, 66)], 'ink:1'); p.put(q, 0, 0)
    q = Pic(70, 92); q.box(27, 15, 44, 19, 'cloth_white:4'); q.box(26, 18, 45, 22, 'cloth_white:3'); q.box(27, 18, 44, 19, 'cloth_white:1'); q.box(32, 15, 35, 22, 'cloth_red:3'); q.edge('cloth_white:0'); p.put(q, 0, 0)
    p.put(asc("""
..yyy...
..y#yoo.
..yyyo..
y.yyyyy.
yyyyyyyy
.yyyyyy.
""", {'y': 'petal_yellow:3', 'o': 'cloth_orange:2'}, 'cloth_yellow:0'), 30, 53); fire = Image.fromarray(np.array(Image.open(P('assets/world/props.png')).convert('RGBA'))[0:1, 0:1])
    for x0, h in ((28, 6), (33, 9), (38, 7), (43, 5)): p.poly([(x0 - 2, 90), (x0 + 1, 90 - h), (x0 + 4, 90)], 'fire:3'); p.poly([(x0 - .5, 90), (x0 + 1, 91 - h * .6), (x0 + 2.6, 90)], 'fire:4')
    p.box(20, 88, 32, 91, 'bark:3'); p.box(38, 88, 52, 91, 'bark:2'); p.box(20, 88, 32, 89, 'bark:4'); p.edge('wood:0'); p.shade(35, 90, 30, 3); return p.trim()
@piece('wa_bathstool', (1, 1))
def _():
    """What a bath needs: a brush, soap, a bottle, a folded towel."""
    v = Vox(2, 1, 28); [v.box(x, y, 0, x + 2, y + 2, 9, D_) for x in (5, 25) for y in (4, 12)]; v.box(3, 3, 9, 29, 15, 11, L_); v.box(5, 5, 11, 14, 13, 14, ('cloth_white', 4)); v.box(5, 5, 14, 14, 13, 17, ('cloth_teal', 4)); v.box(16, 9, 11, 21, 13, 13, ('cloth_pink', 4)); v.cyl(25, 7, 2, 11, 18, ('cloth_blue', 3)); v.box(24, 6, 18, 26, 8, 20, ('wood_light', 4)); v.rod((17, 6, 12), (22, 5, 22), .8, W_); v.box(20, 4, 20, 25, 7, 25, ('straw', 3)); return done(v).trim()


# ------------------------------------------------------------------ a Slow Game
@piece('wa_stumpchess', (3, 1))
def _():
    """A great stump with a board cut into it, acorns against pine cones."""
    p = Pic(84, 66); x, y = p.grid(); BK, ST = 'bark:%d', 'wood_light:%d'; side = p.im.copy(); q = Pic(84, 66); q.poly(chaikin([(1, 62), (8, 54), (9, 30), (75, 30), (76, 54), (83, 62), (72, 60), (62, 64), (50, 60), (40, 64), (28, 60), (18, 65), (10, 61)], 2), 'bark:3'); m = q.solid(); u = (x - 42) / 36; g = np.sin(x * .9 + np.sin(y * .22 + x * .1) * 1.4)
    q.mask(m & (u < -.55), BK % 4); q.mask(m & (u > .25), BK % 2); q.mask(m & (u > .8), BK % 1); q.mask(m & (g > .8), BK % 1); q.mask(m & (g < -.86) & (u < .3), BK % 4); q.mask(m & (y < 42) & (y > 36), BK % 1, over=True) if False else None; q.edge('bark:0'); p.put(q, 0, 0)
    t = Pic(84, 66); d = np.hypot((x - 42) / 39, (y - 25) / 22) + np.sin(np.arctan2(y - 25, x - 42) * 7) * .012; t.mask(d < 1, BK % 2); t.mask((d < 1) & (d > .94) & (y < 25), BK % 4); t.mask(d < .94, ST % 3); [t.mask((d < k) & (d > k - .03), ST % 2) for k in (.88, .80)]; t.mask((d < .94) & (d > .84) & (x + y < 46), ST % 4)
    for i in range(6):
        for j in range(6): t.box(18 + i * 8, 10 + j * 5, 26 + i * 8, 15 + j * 5, 'wood_light:4' if (i + j) % 2 == 0 else 'bark:2')
    b = Pic(84, 66); b.box(17, 9, 67, 41, 'bark:0'); b.im.alpha_composite(Image.new('RGBA', (84, 66))); a = np.array(b.im); a[10:40, 18:66] = 0; b.im = Image.fromarray(a); t.put(b, 0, 0); t.edge('bark:0'); p.put(t, 0, 0)
    A = asc("""
..b..
.bBb.
bbbbb
oOooo
oOooo
.ooo.
..o..
""", {'b': 'bark:1', 'B': 'bark:3', 'o': 'gold:2', 'O': 'gold:4'}, 'ink:1'); C_ = asc("""
..c..
.cCc.
cCcCc
CcCcc
cCcCc
.cCc.
.ccc.
""", {'c': 'bark:2', 'C': 'bark:4'}, 'ink:1')
    for i, j, q in ((0, 0, C_), (2, 0, C_), (3, 0, C_), (5, 0, C_), (1, 1, C_), (4, 1, C_), (3, 2, C_), (2, 3, A), (0, 4, A), (4, 4, A), (1, 5, A), (3, 5, A), (5, 5, A)): p.put(q, 18 + i * 8 + 1, 10 + j * 5 - 4)
    p.shade(42, 61, 36, 3); return p.trim()
@piece('wa_squirrelseat', (1, 1))
def _():
    """The other player: a squirrel on a log, thinking."""
    v = Vox(2, 1, 16); v.cyl(16, 8, 9, 0, 9, ('bark', 3), ry=6.4); v.cyl(16, 8, 9, 8, 9, ('wood_light', 3), ry=6.4); p = done(v); q = Pic(40, 48); q.put(p, 3, 48 - p.h); s = beast('acorn_squirrel', 0, flip=True); q.stand(s, 19, 48 - 13); return q.trim()


# ------------------------------------------------------------------ the Lost and Found
@piece('wa_lostweb', (5, 1))
def _():
    """A web between two leaning birches with everything in it that anybody ever dropped in this wood. The clerk sits at the top, in glasses."""
    p = Pic(128, 112); BP = TR.ramp('bark_pale')
    t = TR.Pic(128, 112); [TR.limb(t, *q, BP, 1, 3) for q in ((12, 106, 34, 8, 11, 5), (116, 106, 92, 6, 11, 5), (30, 30, 12, 14, 4, 2), (97, 28, 118, 12, 4, 2), (24, 56, 8, 46, 4, 2), (106, 60, 124, 50, 4, 2), (34, 12, 40, 2, 4, 2), (92, 10, 86, 1, 4, 2))]; t.outline({1: BP[0]}, {1: BP[1]}); tr = Pic(0, 0, Image.fromarray(t.a))
    r = random.Random(4)
    for k in range(9): y = 20 + k * 10; [tr.px([(cx + i, y + (i > 2)) for i in range(4)], 'bark_dark:0') for cx in ((12 + (106 - y) * .22 - 4, 116 - (106 - y) * .24 + 1) if k % 2 else (12 + (106 - y) * .22, 116 - (106 - y) * .24 - 3))]
    cx, cy = 64, 50; A = [(24, 60), (31, 24), (62, 10), (96, 22), (104, 58), (92, 92), (64, 100), (36, 92)]; w = Pic(128, 112); n = len(A); W1, W2 = 'cloth_white:2', 'cloth_white:4'
    ends = []
    for i in range(n): a, b = A[i], A[(i + 1) % n]; ends += [a, ((a[0] + b[0]) / 2 + (cx - (a[0] + b[0]) / 2) * .10, (a[1] + b[1]) / 2 + (cy - (a[1] + b[1]) / 2) * .10)]
    for e in ends: w.line([(cx, cy), e], W1)
    for k in range(1, 8):
        f = k / 7.6
        for i in range(len(ends)): a, b = ends[i], ends[(i + 1) % len(ends)]; P0 = (cx + (a[0] - cx) * f, cy + (a[1] - cy) * f); P1 = (cx + (b[0] - cx) * f, cy + (b[1] - cy) * f); m = ((P0[0] + P1[0]) / 2 + (cx - (P0[0] + P1[0]) / 2) * .10, (P0[1] + P1[1]) / 2 + (cy - (P0[1] + P1[1]) / 2) * .10); w.line([P0, m, P1], W2 if (i + k) % 3 else W1)
    p.put(w, 0, 0); p.put(tr, 0, 0)
    def hung(im, x, y): im.edge('ink:1'); q = Pic(128, 112); q.put(im, x - im.w / 2, y); q.box(x - 1, y - 2, x + 1, y + 1, W2); q.box(x + im.w / 2 - 3, y + im.h - 4, x + im.w / 2 + 1, y + im.h, 'ui_paper:4'); q.px([(x + im.w / 2 - 2, y + im.h - 3)], 'cloth_red:2'); p.put(q, 0, 0)      # each has its tag
    h = Pic(24, 12); h.mask(h.ell(12, 8, 10, 3), 'straw:3'); h.mask(h.ell(12, 6, 5.4, 4), 'straw:4'); h.box(7, 6, 17, 8, 'cloth_red:3'); hung(h, 44, 28)
    u = Pic(14, 28); u.poly([(7, 2), (12, 18), (2, 18)], 'cloth_blue:3'); u.poly([(7, 2), (7, 18), (2, 18)], 'cloth_blue:4'); u.box(6, 18, 8, 24, 'wood:3'); u.px([(8, 24), (9, 24), (10, 23), (10, 22)], 'wood:4'); hung(u, 84, 24)
    b = Pic(16, 18); b.box(3, 2, 9, 12, 'leather:3'); b.box(3, 11, 14, 15, 'leather:3'); b.box(3, 2, 5, 14, 'leather:4'); b.box(3, 14, 14, 16, 'leather:1'); b.box(3, 2, 9, 4, 'leather:4'); hung(b, 38, 60)
    l = Pic(16, 30); l.mask(l.ell(8, 20, 6, 7), 'wood:3'); l.mask(l.ell(7, 19, 4, 5), 'wood:4'); l.mask(l.ell(8, 19, 2, 2), 'ink:1'); l.box(7, 3, 9, 14, 'wood:1'); l.box(6, 1, 10, 4, 'wood:2'); hung(l, 88, 60)
    e = Pic(18, 13); e.box(1, 1, 17, 12, 'ui_paper:4'); e.line([(1, 1), (9, 7), (16, 1)], 'ui_paper:1'); e.box(8, 6, 11, 9, 'cloth_red:3'); hung(e, 64, 74)
    q = Pic(18, 22); q.mask(q.ell(9, 6, 5, 4.6), 'fur_fox:4'); q.mask(q.ell(9, 14, 5.6, 6), 'fur_fox:3'); q.px([(7, 6), (11, 6)], 'ink:0'); q.mask(q.ell(5, 2.6, 1.8, 1.8) | q.ell(13, 2.6, 1.8, 1.8), 'fur_fox:3'); q.box(7, 13, 11, 16, 'cloth_white:4'); q.box(2, 12, 4, 15, 'fur_fox:3'); q.box(14, 12, 16, 15, 'fur_fox:3'); hung(q, 62, 42)
    s = Pic(128, 112); X, Y = 62, 16                                      # the clerk
    for sd in (-1, 1):
        for a, b_, c in (((4, 0), (11, -7), (14, 2)), ((5, 1), (13, -3), (17, 6)), ((5, 3), (12, 2), (15, 11)), ((4, 4), (9, 6), (10, 14))): s.line([(X + sd * a[0], Y + a[1]), (X + sd * b_[0], Y + b_[1]), (X + sd * c[0], Y + c[1])], 'cloth_purple:1')
    s.mask(s.ell(X, Y - 3, 7, 6), 'cloth_purple:2'); s.mask(s.ell(X - 1.5, Y - 5, 4, 3), 'cloth_purple:3'); s.mask(s.ell(X, Y + 4, 5, 4.4), 'cloth_purple:3'); s.edge('ink:0'); [s.mask(s.ell(X + d, Y + 4, 2.6, 2.6), 'gold:4') or s.mask(s.ell(X + d, Y + 4, 1.7, 1.7), 'cloth_white:4') or s.px([(X + d, Y + 4)], 'ink:0') for d in (-3, 3)]; s.px([(X, Y + 4)], 'gold:4'); s.px([(X - 2, Y + 9), (X - 1, Y + 9), (X + 1, Y + 9), (X + 2, Y + 9), (X - 2, Y + 10), (X + 2, Y + 10), (X, Y + 9)], 'cloth_red:3'); p.put(s, 0, 0)
    for x_, y_ in ((50, 90), (76, 88), (30, 44), (98, 44), (58, 62)): p.px([(x_, y_)], 'foam:2'); p.px([(x_ + 1, y_), (x_, y_ + 1)], 'ice:3')      # dew
    p.shade(13, 107, 9, 2.4); p.shade(116, 107, 9, 2.4); return p.trim()
@piece('wa_ticketdesk', (1, 1))
def _():
    """A counter with a bell and a sign: an umbrella, a boot, a hat."""
    v = Vox(2, 1, 40); v.box(2, 4, 0, 30, 14, 13, ('wood', 2), seam=('x', 7)); v.box(1, 3, 13, 31, 16, 15, L_); v.box(4, 5, 15, 6, 7, 33, W_); v.box(26, 5, 15, 28, 7, 33, W_); v.box(2, 4, 26, 30, 7, 38, ('wood_light', 3)); v.cyl(16, 10, 3.6, 15, 16, ('wood_dark', 3)); v.ell(16, 10, 16, 3, 3, 3, ('gold', 3)); v.box(16, 10, 19, 17, 11, 20, ('gold', 4)); v.box(22, 9, 15, 28, 13, 17, ('ui_paper', 4)); p = done(v); x, y = spot(v, p, 3, 6, 37)
    p.put(asc("""
...#..............ss....
.#####....##.....ssss...
#######...##....sssssss.
...#......##............
...#......####..rrr.r...
...#......####....r.....
..##............rr......
""", {'s': 'ink:2', 'r': 'cloth_red:2'}), x + 1, y + 2); return p.trim()


# ------------------------------------------------------------------ the Coach That Never Arrived
def wheel(r, spokes=8, rim='wood', a0=.2, hub='gold'):
    p = Pic(int(r * 2 + 4), int(r * 2 + 4)); c = r + 2; x, y = p.grid(); d = np.hypot(x - c, y - c)
    for k in range(spokes): a = a0 + k * 2 * math.pi / spokes; p.line([(c, c), (c + math.cos(a) * (r - 2), c + math.sin(a) * (r - 2))], (rim, 3), w=2 if r > 12 else 1)
    p.mask((d < r) & (d > r - 3), (rim, 3)); p.mask((d < r) & (d > r - 3) & (x + y < c * 2 - 4), (rim, 4)); p.mask((d < r) & (d > r - 3) & (x + y > c * 2 + 6), (rim, 2)); p.mask(d < r * .24, (hub, 3)); p.mask((d < r * .24) & (x + y < c * 2), (hub, 4)); return p.edge((rim, 0))
@piece('wa_coach', (5, 1))
def _():
    p = Pic(128, 104); C1, GD = 'fur_cream', 'gold'; b = Pic(128, 104); x, y = b.grid()                                                    # the body, sunk on the corner that lost its wheel
    b.poly(chaikin([(30, 34), (36, 26), (62, 22), (88, 26), (96, 34), (98, 56), (90, 70), (70, 76), (52, 76), (36, 70), (28, 56)], 3), (C1, 3)); m = b.solid(); b.mask(m & (x < 42), (C1, 4)); b.mask(m & (x > 82), (C1, 2)); b.mask(m & (y > 66), (C1, 1)); b.mask(m & (y < 30), (C1, 4)); b.edge('ink:1')
    for q in (((29, 48), (98, 48)), ((52, 24), (50, 75)), ((76, 24), (78, 75))): b.line(q, (GD, 3), w=2); b.line([(q[0][0], q[0][1]), (q[1][0], q[1][1])], (GD, 4))
    b.poly([(54, 28), (74, 28), (75, 46), (53, 46)], 'ink:1'); b.poly([(54, 28), (62, 28), (56, 46), (53, 46)], 'cloth_red:2'); b.poly([(54, 28), (58, 28), (54, 44)], 'cloth_red:3'); b.poly([(34, 34), (46, 31), (46, 45), (33, 45)], 'ink:1'); b.poly([(82, 31), (92, 34), (94, 45), (82, 45)], 'ink:1'); b.poly([(82, 31), (86, 32), (84, 45), (82, 45)], 'cloth_red:2')
    b.poly([(54, 50), (75, 50), (76, 72), (53, 72)], 'cloth_teal:2'); b.poly([(54, 50), (75, 50), (75, 52), (54, 52)], 'cloth_teal:4'); b.mask(b.ell(64.5, 61, 6, 7), (GD, 3)); b.mask(b.ell(64.5, 61, 4.4, 5.4), 'cloth_red:2'); b.px([(62, 59), (64, 58), (66, 59), (62, 60), (63, 60), (64, 60), (65, 60), (66, 60), (62, 61), (64, 61), (66, 61)], (GD, 4)); b.px([(72, 60), (72, 61), (72, 62)], (GD, 5))
    f = Pic(0, 0, beast('burrow_fox', 11)); fh = Pic(0, 0, f.im.crop((0, 0, f.w, 17))); q = Pic(128, 104); q.put(fh, 64 - f.w / 2 + 1, 31); a = np.array(q.im); a[46:] = 0; a[:, 75:] = 0; a[:, :54] = 0; q.im = Image.fromarray(a); b.put(q, 0, 0)      # the passenger
    b.poly([(30, 34), (36, 25), (62, 21), (88, 25), (96, 34), (99, 32), (90, 21), (62, 16), (36, 21), (27, 32)], (GD, 3)); b.line([(28, 32), (36, 22), (62, 17), (89, 22), (98, 32)], (GD, 5)); [b.mask(b.ell(cx, cy, 2.4, 2.4), (GD, 4)) for cx, cy in ((28, 31), (98, 31), (44, 19), (82, 19))]; b.poly([(57, 16), (56, 9), (60, 12), (62, 7), (64, 7), (66, 12), (70, 9), (69, 16)], (GD, 4)); b.px([(61, 13), (65, 13)], 'petal_red:3'); b.edge('ink:1')
    s = Pic(128, 104); s.poly([(4, 60), (22, 60), (30, 70), (96, 80), (112, 76), (112, 80), (96, 85), (26, 76), (18, 66), (4, 64)], 'wood:2'); s.line([(4, 60), (22, 60), (30, 70), (96, 80), (112, 76)], 'wood:4'); s.box(6, 46, 24, 50, 'cloth_red:3'); s.box(6, 49, 24, 53, 'cloth_red:1'); s.box(4, 38, 8, 54, 'wood:3'); s.poly([(8, 53), (22, 53), (26, 62), (10, 62)], 'wood:3'); s.box(100, 60, 112, 72, 'leather:3'); s.box(100, 60, 112, 62, 'leather:4'); s.box(105, 60, 107, 72, 'brass:3'); s.edge('ink:1')
    p.put(s, 0, 0); im = b.im.rotate(-4, Image.NEAREST, center=(64, 60)); p.put(im, 0, 2); w = wheel(17, 10); p.put(w, 82, 60); fw = wheel(11, 8, a0=.5); a = np.array(fw.im); xx, yy = fw.grid(); a[(xx + yy > 30) & (np.sin(xx * 1.7) * 2 + yy > 15)] = 0; fw.im = Image.fromarray(a); p.put(fw, 14, 72)      # what is left of the front one
    for q, sd in (([(40, 24, 9, 6), (32, 30, 7, 5), (50, 21, 8, 5)], 3), ([(88, 26, 9, 6), (96, 33, 7, 5), (80, 22, 6, 4)], 4)): leafy(p, q, 'leaf_dark', sd)
    for X, Y0, n in ((31, 34, 26), (37, 30, 15), (94, 37, 24), (100, 38, 12), (84, 28, 10), (46, 26, 9)): p.px([(X + (i // 3) % 2, Y0 + i) for i in range(n)], 'leaf:2'); p.px([(X + 1 - (i // 3) % 2, Y0 + i) for i in range(1, n, 3)], 'leaf:4'); p.px([(X - 1 + (i // 4) % 2 * 3, Y0 + i) for i in range(2, n, 5)], 'leaf:3')
    for X, Y in ((36, 21), (45, 20), (89, 23), (97, 30), (31, 27)): p.px([(X, Y), (X + 1, Y), (X, Y + 1)], 'petal_white:4'); p.px([(X + 1, Y + 1)], 'petal_yellow:3')
    leafy(p, [(108, 95, 9, 6), (116, 97, 6, 4)], 'leaf_dark', 8, rough=.3); leafy(p, [(12, 96, 7, 4)], 'leaf_dark', 6, rough=.3); leafy(p, [(62, 97, 6, 3)], 'leaf_dark', 9, rough=.3)
    p.shade(62, 98, 54, 3); return p.trim()
@piece('wa_wheel_off', (1, 1), solid=False)
def _(): w = wheel(11, 8, a0=.1); p = Pic(34, 30); p.im = w.im.resize((w.w, 12), Image.NEAREST).crop((0, 0, w.w, 12)); p.w, p.h = p.im.size; q = Pic(30, 18); q.put(p, 1, 3); q.edge('wood:0'); return q.trim()
@piece('wa_luggage', (1, 1), solid=False)
def _():
    """Hatboxes and a trunk, fallen off the back; a silk scarf still hangs out of it."""
    v = Vox(2, 1, 22); v.box(2, 4, 0, 19, 14, 9, ('leather', 3)); v.box(2, 4, 9, 19, 14, 12, ('leather', 4)); [v.box(x, 3, 0, x + 2, 15, 12, ('brass', 3)) for x in (4, 15)]; v.box(9, 14, 7, 12, 15, 10, ('gold', 4)); v.box(11, 13, 8, 14, 16, 9, ('cloth_pink', 3)); v.box(12, 14, 1, 14, 16, 8, ('cloth_pink', 4)); v.cyl(25, 9, 5, 0, 7, ('cloth_blue', 3)); v.cyl(25, 9, 5.4, 6, 8, ('cloth_white', 4)); v.box(24, 14, 1, 26, 15, 7, ('cloth_white', 4), flat=True); return done(v).trim()


# ------------------------------------------------------------------ the Candle Stump
def candle(p, x, foot, h, w=4, c='cloth_white', drip=1):
    """A candle, wax down its sides, lit."""
    x = int(x); q = Pic(p.w, p.h); q.box(x, foot - h, x + w, foot, (c, 3)); q.box(x, foot - h, x + 1, foot, (c, 4)); q.box(x + w - 1, foot - h + 1, x + w, foot, (c, 2)); q.box(x, foot - h, x + w, foot - h + 1, (c, 4)); q.box(x - 1, foot - 2, x + w + 1, foot, (c, 3)); q.px([(x - 1, foot - h + 2 + i) for i in range(drip * 2 + 1)], (c, 4)); q.edge('ink:1'); p.put(q, 0, 0)
    m = x + w // 2; p.px([(m - (w % 2 == 0), foot - h - 1), (m, foot - h - 1)], 'fire:3'); p.px([(m - 1, foot - h - 2), (m, foot - h - 2), (m - 1, foot - h - 3), (m, foot - h - 3)], 'fire:4'); p.px([(m - 1, foot - h - 2), (m, foot - h - 2)], 'fire:5'); p.px([(m - (x % 2), foot - h - 4)], 'fire:4'); return p
@piece('wa_candlestump', (3, 1), 'campfire', (42, 34), .95)
def _():
    """What is left of a very old tree, and a candle for everybody who ever stopped here."""
    p = Pic(88, 84); x, y = p.grid(); BK = 'bark_dark:%d'; q = Pic(88, 84)
    q.poly(chaikin([(2, 78), (10, 68), (12, 46), (14, 26), (17, 10), (21, 20), (26, 5), (31, 18), (37, 9), (43, 24), (50, 16), (56, 30), (63, 30), (72, 44), (76, 66), (86, 78), (70, 76), (58, 80), (44, 77), (30, 81), (16, 77)], 1), BK % 2); m = q.solid(); u = (x - 42) / 36; g = np.sin(x * .8 + np.sin(y * .16 + x * .12) * 1.5); q.mask(m & (u < -.35), BK % 3); q.mask(m & (u < -.72), BK % 4); q.mask(m & (u > .35), BK % 1); q.mask(m & (g > .82), BK % 0); q.mask(m & (g < -.84) & (u < .4), BK % 3); q.mask(m & (g < -.9) & (u < -.3), BK % 4)
    h = q.ell(43, 47, 24, 10) & m; q.mask(h | ((np.abs(x - 43) < 20) & (y > 24) & (y < 47) & m & (y > 20 + np.abs(x - 40) * .2)), BK % 1); q.mask(q.ell(44, 48, 21, 7), BK % 3); q.mask(q.ell(44, 48, 18, 5), BK % 2); q.edge('bark_dark:0'); p.put(q, 0, 0)      # the hollow heart of it, a floor for the candles
    leafy(p, [(12, 70, 7, 5), (20, 74, 6, 4)], 'grass_forest', 3, rough=.3, line=False); leafy(p, [(72, 72, 7, 4)], 'grass_forest', 4, rough=.3, line=False)
    p.mask(p.ell(44, 50, 19, 5) & (np.sin(x * .7) > -.2), 'cloth_white:3', over=True); R_, B_, Y_ = 'cloth_red', 'cloth_blue', 'cloth_yellow'
    for a in ((30, 40, 13, 4), (38, 39, 18, 5, R_), (47, 40, 11, 4), (55, 42, 15, 4, Y_), (26, 47, 9, 4, R_), (34, 47, 13, 5), (43, 48, 20, 5), (52, 48, 9, 4, B_), (59, 49, 12, 4), (30, 53, 7, 4), (38, 54, 11, 4, Y_), (47, 55, 8, 5, R_), (55, 54, 6, 4), (15, 13, 5, 3), (24, 8, 5, 3, R_), (36, 12, 6, 3), (62, 32, 8, 4, R_), (70, 46, 9, 4)): candle(p, *a)
    for X, Y0, n in ((29, 53, 14), (33, 54, 8), (42, 55, 17), (50, 55, 10), (57, 54, 13)): p.px([(X, Y0 + i) for i in range(n)], 'cloth_white:4'); p.px([(X + 1, Y0 + i) for i in range(n - 2)], 'cloth_white:3')      # wax run down the front
    for a in ((8, 79, 11, 4), (15, 81, 7, 4, B_), (66, 81, 13, 4), (74, 80, 8, 4, R_), (80, 81, 5, 4)): candle(p, *a)
    p.shade(43, 80, 40, 3); return p.trim()
def cluster(L):
    p = Pic(34, 34); p.mask(p.ell(17, 30, 13, 3), 'cloth_white:3'); p.edge('cloth_white:0')
    for a in L: candle(p, *a)
    return p.trim()
@piece('wa_candles_a', (1, 1), 'candle', (15, 8), solid=False)
def _(): return cluster(((8, 28, 14, 4), (15, 27, 19, 5, 'cloth_red'), (22, 28, 10, 4), (12, 31, 7, 4, 'cloth_yellow'), (20, 31, 5, 4)))
@piece('wa_candles_b', (1, 1), 'candle', (14, 8), solid=False)
def _(): return cluster(((10, 28, 9, 4, 'cloth_blue'), (17, 28, 15, 4), (13, 31, 6, 4), (22, 30, 6, 4, 'cloth_red')))


# ------------------------------------------------------------------ the Tree That Won
def axe(p, x, y, a, side=1, c='wood_light'):
    """An axe stuck in something at x, y: its head in, the handle out at the angle a."""
    q = Pic(p.w, p.h); dx, dy = math.cos(a) * side, math.sin(a); q.line([(x + dx * 3, y + dy * 3), (x + dx * 23, y + dy * 23)], (c, 3), w=2); q.line([(x + dx * 3, y + dy * 3), (x + dx * 23, y + dy * 23)], (c, 4)); hx, hy = x + dx * 4, y + dy * 4; q.poly([(hx - dx * 1 - 2 * side, hy - 6), (hx + 4 * side, hy - 4), (hx + 4 * side, hy + 4), (hx - 2 * side, hy + 7), (hx - 4 * side, hy)], 'steel:3'); q.line([(hx - 2 * side, hy - 5), (hx + 3 * side, hy - 4)], 'steel:5'); q.edge('ink:1'); return p.put(q, 0, 0)
@piece('wa_axetree', (3, 1))
def _():
    """An oak with seven axes in it and most of a saw. If you look at it long enough it is smiling."""
    r = random.Random(12); p = tree(124, 138, TR.ball_ring(r, 62, 38, 56, 34, 16, 15), 'leaf_dark', 'bark_dark', cx=62, tw=34, top=56, seed=13, moss='grass_forest', limbs=((54, 80, 20, 54, 11, 5), (70, 78, 106, 52, 11, 5)))
    s = Pic(124, 138); s.poly([(28, 113), (92, 110), (118, 108), (118, 113), (92, 116), (28, 119)], 'steel:3'); s.line([(28, 113), (92, 110), (118, 108)], 'steel:5'); [s.px([(k, 119 - (k - 28) * .06), (k + 1, 119 - (k - 28) * .06), (k + 1, 120 - (k - 28) * .06)], 'steel:2') for k in range(28, 116, 3)]; s.box(116, 100, 119, 120, 'wood:3'); s.box(116, 100, 117, 120, 'wood:4'); s.edge('ink:1'); a = np.array(s.im); a[:, 45:80] = 0; s.im = Image.fromarray(a); p.put(s, 0, 0); p.line([(45, 114), (52, 113.6)], 'ink:0'); p.line([(71, 112), (80, 111.6)], 'ink:0')
    for x, y in ((55, 90), (70, 90)): p.mask(p.ell(x, y, 3.6, 2.6), 'ink:0'); p.px([(x - 4, y - 3), (x - 3, y - 4), (x - 2, y - 4), (x - 1, y - 4), (x, y - 4), (x + 1, y - 4), (x + 2, y - 3)], 'bark_dark:4')
    p.curve([(53, 98), (58, 102), (66, 102), (73, 97)], 'ink:0'); p.curve([(54, 99), (58, 103), (66, 103), (72, 98)], 'bark_dark:4')
    for q in ((47, 106, .4, -1), (79, 104, .3, 1, 'wood'), (46, 89, .02, -1, 'wood'), (80, 87, -.1, 1), (47, 72, -.4, -1), (78, 71, -.5, 1, 'wood'), (60, 122, .9, 1)): axe(p, *q)
    p.shade(63, 133.5, 30, 3); return p.trim()
@flat('wa_axebits')
def _():
    """Handles without heads, heads without handles."""
    p = Pic(54, 26)
    for q, c in ((((4, 16), (20, 8)), 'wood_light'), (((26, 20), (44, 16)), 'wood'), (((16, 21), (24, 12)), 'wood_light')): p.line(q, (c, 3), w=2); p.line(q, (c, 4))
    for x, y in ((34, 7), (10, 21), (46, 9)): p.poly([(x - 4, y - 3), (x + 3, y - 2), (x + 3, y + 2), (x - 4, y + 4)], 'steel:3'); p.line([(x - 4, y - 3), (x + 3, y - 2)], 'steel:5')
    return p.edge('ink:1').trim(False)


# ------------------------------------------------------------------ the Ship in the Woods
@piece('wa_ark', (7, 1))
def _():
    """A ship on its stocks, a long way from any water: planked as far as the middle, bare ribs from there on."""
    p = Pic(148, 116); x, y = p.grid(); W0, W1, W2, W3, W4 = ['wood:%d' % i for i in range(5)]
    top = 46 - 9 * ((x - 74) / 60) ** 2 * np.where(x < 74, 1.5, 1.0); keel = 98 - np.clip((30 - x) / 20, 0, 1) ** 2 * 40 - np.clip((x - 112) / 24, 0, 1) ** 1.6 * 50; hull = (y > top) & (y < keel) & (x > 11) & (x < 137)
    b = Pic(148, 116); fr = hull & (x > 72)                               # the far ribs, then the near ones
    for k in range(9): X = 76 + k * 7; b.mask(hull & (np.abs(x - X - (y - 46) * .02 + 2) < 1.3), W1)
    b.mask(hull & (np.abs(y - top - 18) < 1.6) & (x > 72), W1); b.edge('wood:0'); p.put(b, 0, 0); b = Pic(148, 116)
    for k in range(9): X = 74 + k * 7.4; m = hull & (np.abs(x - X + (y - 70) ** 2 * .0016) < 1.9); b.mask(m, W3); b.mask(m & shift(~m, 0, 1), W4)
    b.mask((y > top - 1) & (y < top + 3) & (x > 72) & (x < 137), W3); b.mask((y > top - 1) & (y < top) & (x > 72) & (x < 137), W4); b.edge('wood:0'); p.put(b, 0, 0)
    a = Pic(148, 116); e = 73 + 5 * np.sin(np.floor((y - top) / 6) * 2.3); m = hull & (x < e); a.mask(m, W2); lv = (y - top) - 1.5 * np.sin(x * .02); s_ = np.floor(lv / 6); a.mask(m & (s_ < 3), W3); a.mask(m & (s_ < 1), W4); a.mask(m & (s_ > 6), W1); a.mask(m & (np.mod(lv, 6) < 1), W0); a.mask(m & (np.mod(lv, 6) < 1) & (s_ < 4), W1); a.mask(m & (np.mod(lv, 6) >= 1) & (np.mod(lv, 6) < 2) & (s_ < 5), W4); [a.mask(m & (np.mod(lv, 6) >= 1) & (s_ == k) & (np.mod(x + k * 17, 34) < 1), W1) for k in range(9)]; a.edge('wood:0'); p.put(a, 0, 0)
    g = Pic(148, 116); g.poly([(6, 26), (10, 24), (14, 44), (22, 74), (34, 96), (112, 98), (128, 82), (136, 52), (139, 34), (142, 35), (141, 54), (132, 86), (115, 103), (30, 101), (17, 76), (10, 46)], W2); g.line([(8, 25), (12, 45), (20, 75), (32, 98), (113, 101)], W4); g.edge('wood:0'); p.put(g, 0, 0)      # the keel, stem and stern
    d = asc("""
..yyyy......
.yyyyyy.....
.yy#yyyoo...
.yyyyyyooo..
..yyyyy.....
...yyyyy....
...yyyyyy...
""", {'y': 'cloth_yellow:3', 'o': 'cloth_orange:3', '#': 'ink:0'}, 'cloth_yellow:0'); p.put(d, 0, 16, flip=True)                       # her figurehead: a duck
    s = Pic(148, 116); [s.line(q, W3, w=2) for q in (((24, 112), (34, 84)), ((60, 112), (58, 92)), ((96, 112), (100, 92)), ((126, 112), (118, 82)))]; [s.box(X - 5, 104, X + 6, 113, W2) or s.box(X - 5, 104, X + 6, 106, W4) for X in (44, 80, 110)]; s.edge('wood:0'); p.put(s, 0, 0); ladder(p, 58, 112, 52, 44, w=8, c='wood_light')
    f = Pic(148, 116); f.box(66, 4, 69, 44, W3); f.box(66, 4, 67, 44, W4); f.poly([(69, 5), (90, 9), (69, 14)], 'cloth_red:3'); f.poly([(69, 10), (88, 9), (69, 14)], 'cloth_red:2'); f.edge('wood:0'); p.under(f.im, 0, 0)
    p.shade(76, 111.5, 62, 3); return p.trim()
@piece('wa_sawhorse', (1, 1))
def _():
    v = Vox(2, 1, 24); [v.rod((x, y0, 0), (x + (2 if x < 16 else -2), 9, 11), .9, W_) for x in (5, 27) for y0 in (3, 14)]; v.box(3, 8, 10, 29, 11, 13, ('wood', 4)); v.box(1, 6, 13, 31, 12, 15, L_); v.box(20, 7, 15, 22, 9, 18, W_); v.box(12, 8, 15, 21, 9, 21, ('steel', 4)); return done(v).trim()
@flat('wa_shavings')
def _():
    p = Pic(120, 40); r = random.Random(6)
    for k in range(46):
        a, q = r.uniform(0, 6.28), r.random() ** .6; x, y = 60 + math.cos(a) * 56 * q, 20 + math.sin(a) * 17 * q; c = r.choice(('wood_light:4', 'wood_light:3', 'wood:4')); p.px([(x, y), (x + 1, y), (x + 2, y - 1)] if k % 2 else [(x, y), (x + 1, y + 1), (x + 2, y + 1), (x + 3, y)], c)
    return p.trim(False)
