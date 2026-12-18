# 0.92.0 (cards2): the card pictures of four bosses (CARD_ART_BRIEFS.md section F, 109, 117, 120, 122): The Tide Mother (Saltwind
# Coast, the Smugglers' Grotto), Old Snapjaw (Mirefen, the Drowned Hollow), The Elder Morel (Sporehollow, the Mycelium Deeps) and The
# Broodmother (a deep dungeon). Colours from their world sheets' form dicts (art92_cr2_jellies / _reptiles / _shrooms, art92_cr4_deep,
# read only). Each: pic(form_index, f) -> (the tall 134 x 224 picture, its focus point in master coordinates).
import math
import numpy as np
from art92_cards2_zones import *          # noqa: F401,F403
from art92_cards2_fungal import grove, grove_backdrop, air_spores
from art92_cards2_swamp import fen, fen_backdrop, ripples
from art92_cards2_cave import rock_of, cave_backdrop, light_pool, cave_floor
import art92_cr2_jellies as JELLY
import art92_cr2_reptiles as REPT
import art92_cr2_shrooms as SHROOM
import art92_cr4_deep as DEEP


# =========================================================================== 120. The Tide Mother: guarding her pearls
def mother_creature(f, t, key):
    """The nautilus, 3/4 front, low camera: the great spiral shell on edge at the upper right (cream, rust tiger stripes fanning from
    the dark central whorl, barnacles and a sprig of coral on its crown), the spotted leathery hood over its opening, the soft head below
    it with a huge pale gold-ringed eye (slot pupil); EIGHT arms: two raised high to strike, curling at the tips, six spread over the
    ground round her clutch; five pearls between the middle arms."""
    dl = t['dl']; amb = t['amb']; layers = []
    sh = (f['shell'], 4, max(1, min(len(PAL.ramp(f['shell'])) - 4, f.get('shell_first', 1))))
    sk = (f['skin'], 3, max(1, min(len(PAL.ramp(f['skin'])) - 3, f.get('skin_first', 1))))
    hd = (f['hood'], 3, max(1, min(len(PAL.ramp(f['hood'])) - 3, f.get('hood_first', 1))))
    scx, scy, R = 88.0, 36.0, 32.0
    # -- the far arms (darker), spread back behind the head
    c = PC(key=key); am = c.mat(*sk)
    for (pts, w0) in (([(56, 62), (70, 74), (90, 82), (100, 78), (98, 74)], 6), ([(50, 60), (34, 70), (20, 76), (14, 72), (17, 69)], 6)):
        c.form(c.limbm(c.curve(pts, 6), [w0, w0 - 1, w0 - 2.4, 2.4, 1.6]), am, amb=amb, dl=dl - 0.16, sigma=1.4)
    layers.append(layer(c))
    # -- the shell: a great spiral on edge, cream with rust stripes fanning out from the dark whorl
    c = PC(key=key); sm = c.mat(*sh); stm = c.mat(f['stripe'], 3, max(1, f.get('stripe_first', 1)))
    shell = c.ellipse(scx, scy, R, R * 0.96)
    L = c.shade(shell, amb=amb, sigma=8.0); c.paint(shell, sm, L, dl)
    for i in range(9):                                                         # the tiger stripes: wedges fanning from the whorl over the top and back
        a0 = math.radians(-200 + i * 26); a1 = a0 + math.radians(9)
        wedge = c.poly([(scx + 2, scy), (scx + math.cos(a0) * R * 1.1, scy + math.sin(a0) * R * 1.1), (scx + math.cos(a1) * R * 1.1, scy + math.sin(a1) * R * 1.1)])
        c.paint(wedge & shell & ~c.ellipse(scx + 2, scy, R * 0.28, R * 0.28), stm, L, dl - 0.05)
    spiral = []
    for tt in np.linspace(0, 1, 90):                                           # the spiral groove into the dark centre
        th = tt * 2.2 * math.tau; r = R * (0.95 - 0.86 * tt)
        spiral.append((scx + 2 + r * math.cos(th), scy + r * 0.96 * math.sin(th)))
    for px, py in curve_pts([(x, y + OY) for x, y in spiral]):
        if 0 <= px < W and 0 <= py < H and shell[py, px]: c.l[py, px] -= 0.35
    c.paint(c.ellipse(scx + 2, scy, 3.4, 3.2), stm, 0.1)
    bm = c.mat(f['barnacle'], 2, None)
    for (dx, dy) in ((-14, -26), (-8, -29), (6, -30), (12, -27)):
        c.form(c.ellipse(scx + dx, scy + dy, 2.2, 1.8), bm, sigma=0.6, dl=0.1)
    cm = c.mat(f['coral'], 3, max(1, f.get('coral_first', 1)))
    coral = c.blank()                                                          # a bushy sprig of coral on the crown: short branches, round tips
    for pts in (((scx - 1, scy - R + 3), (scx - 3, scy - R - 5), (scx - 7, scy - R - 9)), ((scx - 3, scy - R - 4), (scx - 1, scy - R - 10)),
                ((scx + 1, scy - R + 2), (scx + 4, scy - R - 4), (scx + 8, scy - R - 7)), ((scx + 4, scy - R - 3), (scx + 5, scy - R - 9))):
        coral |= c.limbm(list(pts), [3.0, 2.4, 2.0][:len(pts)])
        coral |= c.ellipse(pts[-1][0], pts[-1][1], 1.6, 1.6)
    c.form(coral, cm, sigma=0.8, dl=0.12)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for (dx, dy) in ((-20, -22), (18, -24)): c.form(c.poly([(scx + dx - 3, scy + dy + 3), (scx + dx, scy + dy - 6), (scx + dx + 3, scy + dy + 3)]), cr, sigma=0.8, dl=0.12)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for a_ in (-2.3, -0.75):                                               # two short horns on the shell's shoulders, well apart from the coral
            bx, by = scx + math.cos(a_) * R * 0.92, scy + math.sin(a_) * R * 0.92
            c.form(c.poly([(bx - 3, by + 2), (bx + math.cos(a_) * 9, by + math.sin(a_) * 9), (bx + 3, by + 2)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the hood over the opening (lower left of the shell), spotted
    c = PC(key=key); hm = c.mat(*hd)
    hood = c.poly([(scx - R + 4, scy - 10), (scx - 12, scy - 18), (scx - 2, scy + 8), (scx - 8, scy + 26), (scx - R - 4, scy + 22), (scx - R - 6, scy + 4)])
    c.form(hood, hm, amb=amb, dl=dl, sigma=3.0)
    for (dx, dy) in ((-24, -6), (-18, 2), (-28, 10), (-14, 14), (-22, 18), (-10, -8)):
        c.add(c.ellipse(scx + dx, scy + dy, 1.8, 1.6) & hood, -0.3)
    layers.append(layer(c))
    # -- the head under the hood, the near eye huge
    c = PC(key=key); am = c.mat(*sk); um = c.mat(f['under'], 2, None)
    head = c.ellipse(54, 58, 14, 11)
    c.form(head, am, amb=amb, dl=dl + 0.04, sigma=3.0)
    c.paint(head & c.ellipse(56, 64, 11, 5), um, 0.5 + dl)
    layers.append(layer(c))
    # -- the near arms: two raised high, curling, and the near ones spread on the ground; the pearls between the middle arms
    c = PC(key=key); am = c.mat(*sk); um = c.mat(f['under'], 2, None)
    raised = [[(48, 52), (36, 36), (30, 18), (36, 6), (44, 8), (42, 13)], [(58, 50), (58, 32), (66, 16), (74, 12), (78, 18), (73, 21)]]
    spread = [[(50, 64), (36, 80), (20, 88), (10, 86), (12, 82)], [(56, 66), (52, 86), (44, 96), (36, 96), (38, 92)], [(62, 66), (78, 88), (92, 94), (100, 90), (96, 87)], [(60, 64), (70, 76), (88, 80), (108, 82), (116, 78), (112, 75)]]
    for pts in raised + spread:
        q = c.curve(pts, 6); n = len(q)
        arm = c.limbm(q, [7.0 - 5.6 * (i / (n - 1.0)) for i in range(n)])
        c.form(arm, am, amb=amb, dl=dl + 0.02, sigma=1.6)
    layers.append(layer(c))
    c = PC(key=key); pm = c.mat(f['pearl'], 3, None)
    pearls = [(60, 88), (68, 92), (76, 88), (64, 82), (72, 82)]
    for (x, y) in pearls: c.ball(c.ellipse(x, y, 3.6, 3.4), pm, x - 1.5, y - 1.5, 4.2, 4.0, amb=0.5)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.4, dy=-1.0, col='magic_teal' if t['name'] in ('cave', 'cave_low') else None, up=1, width=1))
    d = PC(key=key)
    ir = C(f['iris'], max(1, f.get('iris_first', 3))); ir2 = PAL.darker(ir, 1)
    ex, ey = 52, 54
    for yy in range(-5, 6):
        for xx in range(-6, 7):
            r2 = (xx / 6.2) ** 2 + (yy / 5.2) ** 2
            if r2 <= 1.0: d.dot(ex + xx, ey + yy, ir if r2 > 0.55 else C('salt', 4))
    for yy in range(-3, 4): d.dot(ex, ey + yy, C('ink', 0)); d.dot(ex + 1, ey + yy, C('ink', 0))       # the slot pupil
    d.dot(ex - 3, ey - 3, C('salt', 4))
    gl = C(f['pearl'], -1)
    for (x, y) in pearls: d.dot(x - 1, y - 1, gl)
    return face_layer(img, d), (ex, ey), pearls


def barrel(s, x, y, h, t, key):
    c = PC(key=key); m = c.mat('wood', 3, 1); im = c.mat('iron', 2, 1)
    b = (c.rect(x - h * 0.36, y - h + 1, x + h * 0.36, y - 1) | c.rect(x - h * 0.3, y - h, x + h * 0.3, y)) & c.ellipse(x, y - h / 2, h * 0.42, h * 0.62)
    c.cylinder(b, m, x - h * 0.36, x + h * 0.36, amb=0.25)
    for fy in (0.22, 0.75): c.paint(b & c.rect(0, y - h * fy - 1, 134, y - h * fy + 0.5), im, 0.45)
    s.over(single(c, 2))


def boss_coast(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.2, -0.95, 0.35)                                                  # the shaft of sunlight from the hole in the roof
    s = Scene(t)
    cave_backdrop(s, t, seed=21)
    # the tide pool across the floor, sea-green; old barrels stacked at the side
    wr = ('water_teal', 2 if t['name'] != 'cave_gold' else 3)
    band_wave(s, lambda x: 70 + 1.5 * math.sin(x * 0.06), 210, C(*wr))
    band_wave(s, lambda x: 70 + 1.5 * math.sin(x * 0.06), lambda x: 72, C('water_teal', 4))
    barrel(s, 120, 70, 16, t, key); barrel(s, 108, 72, 13, t, key); barrel(s, 124, 56, 13, t, key)
    # the shaft of sea-green light with caustics
    shaft(s, 60, 18, 64, 60, y0=-22, y1=104, k=1)
    sm = PC().poly([(60 - 9, -22), (60 + 9, -22), (64 + 30, 104), (64 - 30, 104)])
    cc = C('water_teal', 5)
    for i in range(8):
        y0 = 72 + i * 4
        for j, (px, py) in enumerate(curve_pts([(30, y0 + OY), (60, y0 + 2 + OY), (96, y0 - 1 + OY)])):
            if (j // 4) % 2 and 0 <= px < W and 0 <= py < H and sm[py, px]: s.a[py, px, :3] = cc
    mo, foc, pearls = mother_creature(f, t, key)
    s.over(mo)
    for (x, y) in pearls: glow_pool(s, x, y + 2, 6, 3, None, k=1)
    s.over(mo)
    img = motes(s.img(), [(58, 6), (62, 20), (66, 34), (60, 46), (70, 10)], [C('water_teal', 6), C('salt', 3)], 'dot')    # motes in the shaft
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 151, avoid=lambda p: 10 < p[0] < 124 and 0 < p[1] < 100), foc


# =========================================================================== 117. Old Snapjaw: waiting under the surface
def snapjaw_creature(f, t, key, cx=67.0, wl=76.0):
    """The snapping turtle head on at the water's surface, only its shell (an island behind) and its open jaws above the water: a broad
    low shell with a hat-brim rim and THREE keels of blunt pyramids, overgrown with moss, reeds with cattails and orange bracket
    toadstools; the huge wedge head with the sharp down-hooked upper jaw, the scoop of a lower jaw at the waterline, a small pink
    worm-like lure on the mouth's floor; small bright eyes ringed with skin spikes on the head's upper sides; its legs under the water."""
    dl = t['dl']; amb = t['amb']; layers = []
    sk = (f['skin'], 3, max(1, min(len(PAL.ramp(f['skin'])) - 3, f.get('skin_first', 1))))
    shr = (f['shell'], 4, max(1, min(len(PAL.ramp(f['shell'])) - 4, f.get('shell_first', 1))))
    # -- the shell island behind: brim, three keels of pyramids along its top, moss, bracket toadstools
    c = PC(key=key); sm = c.mat(*shr); rm = c.mat(f['rim'], 3, max(1, f.get('rim_first', 1))); mm = c.mat(f['moss'], 3, max(1, f.get('moss_first', 1)))
    top = lambda x: wl - 4 - 40 * math.sqrt(max(0.0, 1 - ((x - cx) / 64.0) ** 2))
    shell = c.blank()
    for x in range(W):
        y0 = top(x + 0.5)
        if y0 < wl - 4: shell[int(round(y0 + OY)):int(wl + OY), x] = True
    L = c.shade(shell, amb=amb, sigma=10.0); c.paint(shell, sm, L, dl - 0.04)
    c.paint(shell & c.rect(0, wl - 10, 134, wl), rm, L, dl - 0.06)
    for k_, (dxk, dyk) in enumerate(((-30, 10), (0, 0), (30, 10))):          # three keels of blunt pyramids running back over the shell
        for j in range(3):
            x = cx + dxk * (1 - j * 0.25); y = top(cx + dxk) + 6 + j * 6 if k_ != 1 else top(cx) + 4 + j * 7
            c.plane(c.poly([(x - 4.4, y + 3), (x, y - 4), (x + 4.4, y + 3)]), sm, (-0.5, -0.6, 0.6), amb=0.35)
            c.plane(c.poly([(x, y - 4), (x + 4.4, y + 3), (x + 1, y + 3)]), sm, (0.7, -0.2, 0.6), amb=0.25)
    moss = (c.ellipse(cx - 18, top(cx - 18) + 4, 24, 6) | c.ellipse(cx + 22, top(cx + 22) + 4, 20, 5)) & shell
    c.form(moss, mm, amb=amb, dl=dl, sigma=1.6)
    bk = c.mat(f['bracket'], 3, max(1, f.get('bracket_first', 1)))
    for (x, y, r) in ((cx - 52, wl - 14, 5), (cx - 46, wl - 20, 4), (cx + 50, wl - 15, 5), (cx + 55, wl - 10, 4)):
        c.form(c.ellipse(x, y, r, r * 0.45) & c.rect(0, -30, 134, y + 0.6), bk, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the head, huge, its jaws open at the waterline
    c = PC(key=key); skm = c.mat(*sk); bkm = c.mat(f['beak'], 3, max(1, min(len(PAL.ramp(f['beak'])) - 3, f.get('beak_first', 1))))
    mo = c.mat(f['mouth'], 3, max(1, f.get('mouth_first', 1))); lu = c.mat('cloth_pink', 3, 1)
    headm = c.poly([(cx - 34, wl), (cx - 32, wl - 20), (cx - 20, wl - 36), (cx, wl - 42), (cx + 20, wl - 36), (cx + 32, wl - 20), (cx + 34, wl)])
    c.form(headm, skm, amb=amb, dl=dl + 0.04, sigma=5.0)
    for i in range(-3, 4):                                                      # rough, knobbly skin on the skull
        c.add(c.ellipse(cx + i * 8, wl - 32 + abs(i) * 3, 2.6, 1.8) & headm, 0.14)
    mouth = c.poly([(cx - 28, wl - 14), (cx - 14, wl - 20), (cx, wl - 16), (cx + 14, wl - 20), (cx + 28, wl - 14), (cx + 26, wl + 1), (cx - 26, wl + 1)])
    c.paint(mouth, mo, 0.28)
    c.add(mouth & c.rect(0, wl - 21, 134, wl - 9), -0.3)                    # the dark throat at the back of the gape
    lure = c.limbm(c.curve([(cx - 6, wl - 3), (cx - 3, wl - 7), (cx + 1, wl - 7), (cx + 3, wl - 4)], 5), [2.8, 2.6, 2.4, 2.0])     # a little pink worm
    c.form(lure, lu, sigma=0.7, dl=0.14)
    upper = c.poly([(cx - 30, wl - 13), (cx - 14, wl - 19), (cx - 3, wl - 17), (cx, wl - 12), (cx + 3, wl - 17), (cx + 14, wl - 19), (cx + 30, wl - 13), (cx + 28, wl - 20), (cx + 14, wl - 26), (cx - 14, wl - 26), (cx - 28, wl - 20)])
    c.form(upper, bkm, amb=amb, dl=dl + 0.08, sigma=1.6)
    lower = c.poly([(cx - 26, wl), (cx - 24, wl - 4), (cx, wl - 2), (cx + 24, wl - 4), (cx + 26, wl), (cx, wl + 2)])
    c.form(lower, bkm, amb=amb, dl=dl - 0.02, sigma=1.0)
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, None)
        for dx in (-24, -8, 8, 24): c.form(c.poly([(cx + dx - 3, wl - 36 + abs(dx) * 0.4), (cx + dx, wl - 46 + abs(dx) * 0.4), (cx + dx + 3, wl - 36 + abs(dx) * 0.4)]), sp, sigma=0.8, dl=0.12)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 12 - 3, wl - 38), (cx + s_ * 17, wl - 50), (cx + s_ * 15 + 3, wl - 37)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.6, dy=-0.8, col='light_warm' if t['name'] not in ('cave_low',) else None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye']); spc = PAL.darker(C(*sk[:1], sk[2]), 1)
    for s_ in (-1, 1):
        ex = int(cx + s_ * 18) - 1; ey = int(wl - 30)
        d.dots([(ex, ey), (ex + 1, ey), (ex + 2, ey), (ex, ey + 1), (ex + 1, ey + 1), (ex + 2, ey + 1)], ec)
        d.dot(ex + 1, ey, C('ink', 0)); d.dot(ex + 1, ey + 1, C('ink', 0))
        for (dx, dy) in ((-2, -1), (-1, -2), (1, -3), (3, -2), (4, -1), (4, 2), (-2, 2), (1, 3)): d.dot(ex + dx, ey + dy, spc)   # the ring of skin spikes
    return face_layer(img, d), (cx, wl - 28)


def boss_swamp(fi, f, base='fog'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.7, -0.6, 0.45)                                                    # the lantern's warm light from the right
    s = Scene(t); hz = 36
    fen_backdrop(s, t, hz, seed=12, far_reeds=True)
    mist(s, lambda x: hz - 6 + 2 * math.sin(x * 0.05), h=12, k=1)
    wl = 80
    lantern_post(s, 120, 66, 40, t, lit=True); lantern_post(s, 12, 60, 26, t, lit=True)
    sj, foc = snapjaw_creature(f, t, key, wl=wl)
    s.over(sj)
    # the reeds with cattails growing from the shell (thin lines over the shell behind the head)
    for (x, h) in ((22, 26), (30, 34), (104, 30), (112, 24), (40, 22)):
        reed_clump(s, x, wl - 26 + abs(x - 67) * 0.3, h, t, n=3, ramp=f.get('reed', 'reed') if f.get('reed') in PAL.ramps else 'reed', first=2, cattail=True, seed=x, key=key)
    s.over(Image.fromarray(np.where(mask_of(sj)[..., None] & PC().ellipse(67, wl - 20, 36, 26)[..., None], np.array(sj), 0).astype(np.uint8), 'RGBA'))
    # the water at its chin: the surface line, ripples spreading out from the jaws (on the water only)
    wc = C(*lift(t, ('water_swamp', 6))); wc2 = C(*lift(t, ('foam', 0)))
    band_wave(s, lambda x: wl + 0.6 * math.sin(x * 0.5), lambda x: wl + 1.6, wc2)
    s.band(wl + 2, 210, C(*fen(t, 'water2')))
    for i, r in enumerate((40, 52, 64)):
        m = ellipse_mask(W, H, 67, wl + 4 + OY, r, r * 0.12) & ~ellipse_mask(W, H, 67, wl + 4 + OY, r - 1.4, r * 0.12 - 0.6)
        m &= PC().rect(0, wl + 2, 134, 210)
        s.fill(m, wc)
    mist(s, lambda x: wl + 10 + 2 * math.sin(x * 0.07), h=6, k=1)
    calm = Scene(t); calm.set(s.img()); calm_bottom(calm, 116, 2)
    return finish(calm.img(), kind, 157, avoid=lambda p: 20 < p[0] < 114 and 20 < p[1] < 84), foc


# =========================================================================== 122. The Elder Morel: sighing a ring of spores
def boss_morel_creature(f, t, key, cx=67.0, base=88.0):
    """The ancient morel as tall as a house, seen from a distance: a pale stalk wrinkled lengthwise, breaking at its foot into SEVEN
    sprawling roots; high on it an old sad face (sunken eye pits with a small green light in each, drooping brow folds, a long knob of a
    nose, a down-turned mouth, a beard of pale threads); bracket fungi like steps up both sides; two twisted root arms ending in fists of
    three small mushrooms; a tall honeycombed cone of a cap, some pits glowing green."""
    dl = t['dl']; amb = t['amb']; layers = []
    st = (f['stem'], 3, max(1, min(len(PAL.ramp(f['stem'])) - 3, f.get('stem_first', 2))))
    cp = (f['cap'], 3, max(1, min(len(PAL.ramp(f['cap'])) - 3, f.get('cap_first', 1))))
    # -- the seven roots and the stalk
    c = PC(key=key); sm = c.mat(*st)
    for (ang, ln) in ((-170, 26), (-150, 18), (-120, 12), (-60, 12), (-30, 18), (-10, 26), (-92, 8)):
        a = math.radians(ang)
        c.form(c.limbm([(cx + math.cos(a) * 6, base - 4), (cx + math.cos(a) * (6 + ln * 0.6), base - 1), (cx + math.cos(a) * (6 + ln), base + 1.5)], [7, 5, 2.4]), sm, amb=amb, dl=dl - (0.1 if abs(ang + 90) < 40 else 0), sigma=1.2)
    stalk = c.poly([(cx - 13, base - 2), (cx - 11, base - 50), (cx + 11, base - 50), (cx + 13, base - 2)])
    c.cylinder(stalk, sm, cx - 13, cx + 13, amb=amb + 0.05)
    for i in range(-2, 3): c.add(c.rect(cx + i * 4.4, base - 46 + abs(i) * 2, cx + i * 4.4 + 1, base - 6) & stalk, -0.16)
    bkm = c.mat(f['bracket'], 3, max(1, f.get('bracket_first', 1)))
    for (s_, dy, r) in ((-1, 14, 6), (-1, 24, 5), (1, 18, 6), (1, 30, 5), (-1, 34, 4.4)):
        x = cx + s_ * 12; y = base - 52 + dy
        c.form(c.ellipse(x + s_ * r * 0.5, y, r, r * 0.45) & c.rect(0, -30, 134, y + 0.6), bkm, sigma=0.8, dl=dl + 0.06)
    layers.append(layer(c))
    # -- the arms, twisted, with their fists of three small mushrooms
    c = PC(key=key); sm = c.mat(*st); fm = c.mat(f['fist'], 3, max(1, f.get('fist_first', 1)))
    for s_ in (-1, 1):
        q = c.curve([(cx + s_ * 10, base - 36), (cx + s_ * 22, base - 30), (cx + s_ * 26, base - 18), (cx + s_ * 30, base - 10)], 6)
        c.form(c.limbm(q, [4.4, 3.8, 3.4, 3.2]), sm, amb=amb, dl=dl, sigma=1.0)
        hx, hy = cx + s_ * 30, base - 10
        for (dx, dy, r) in ((-2.4, -1, 2.8), (2.2, -0.5, 2.6), (0, -3.6, 2.8)):
            c.form(c.ellipse(hx + dx, hy + dy, r, r * 0.8) & c.rect(0, -30, 134, hy + dy + 0.6), fm, sigma=0.7, dl=0.1)
    layers.append(layer(c))
    # -- the cap
    c = PC(key=key); cm = c.mat(*cp); pm = c.mat(f['pit'], 2, max(1, f.get('pit_first', 1))); gw = c.mat(f['glow'], 2, max(1, len(PAL.ramp(f['glow'])) - 3))
    ctop = base - 104
    capm = c.poly([(cx - 20, base - 48), (cx - 18, base - 66), (cx - 10, base - 88), (cx - 2, ctop), (cx + 2, ctop), (cx + 10, base - 88), (cx + 18, base - 66), (cx + 20, base - 48)]) | c.ellipse(cx, base - 49, 20, 3.2)
    L = c.shade(capm, amb=amb, sigma=6.0); c.paint(capm, cm, L, dl)
    n = 0
    for r in range(10):
        y = ctop + 6 + r * 5.2; half = 20 * min(1.0, (y - ctop + 4) / 44.0) + 0.5
        m_ = max(1, int(half / 4.2))
        for q_ in range(m_ * 2):
            x = cx - half + (q_ + 0.5 + (0.5 if r % 2 else 0.0)) * (2 * half) / (m_ * 2 + (0.5 if r % 2 else 0.0))
            pit = c.ellipse(x, y, 1.6, 1.5) & capm; n += 1
            c.paint(pit, gw if (n * 5) % 7 == 0 else pm, 0.8 if (n * 5) % 7 == 0 else 0.3)
    if f.get('crest'):
        cr = c.mat(f['crest'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 16, base - 62), (cx + s_ * 24, base - 70), (cx + s_ * 18, base - 58)]), cr, sigma=0.8, dl=0.15)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 14, base - 54), (cx + s_ * 23, base - 60), (cx + s_ * 17, base - 50)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the old face high on the stalk, under the cap: hollows with a green light, heavy brows, a long nose, a sad mouth, a beard
    c = PC(key=key); sm = c.mat(*st); bdm = c.mat(f['beard'], 2, None)
    fy = base - 40
    for i in range(-2, 3):
        x = cx + i * 3.0; Lb = 9 - abs(i) * 1.6
        c.form(c.poly([(x - 1.6, fy + 9), (x + 1.6, fy + 9), (x + 0.6, fy + 9 + Lb), (x - 0.6, fy + 9 + Lb)]), bdm, sigma=0.7, dl=0.06)
    c.form(c.ellipse(cx + 0.5, fy + 4, 2.2, 4.0), sm, sigma=0.9, dl=dl + 0.1)            # the long knob of a nose
    for s_ in (-1, 1):
        c.form(c.poly([(cx + s_ * 2, fy - 3.6), (cx + s_ * 9, fy - 2.4), (cx + s_ * 9, fy - 0.6), (cx + s_ * 2, fy - 2)]), sm, sigma=0.7, dl=dl + 0.08)   # the drooping brows
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=f['glow'], up=1, width=1))
    d = PC(key=key); hol = C('ink', 1); ec = C(*f['eye'])
    for s_ in (-1, 1):
        ex = int(cx + s_ * 5.5) - 2
        d.dots([(ex, fy), (ex + 1, fy), (ex + 2, fy), (ex + 3, fy), (ex, fy + 1), (ex + 1, fy + 1), (ex + 2, fy + 1), (ex + 3, fy + 1)], hol)
        d.dots([(ex + 1, fy + 1), (ex + 2, fy + 1)], ec)                                  # eyes half shut: the light low in each hollow
    d.dots([(cx - 3, fy + 9), (cx - 2, fy + 8), (cx - 1, fy + 8), (cx, fy + 8), (cx + 1, fy + 8), (cx + 2, fy + 8), (cx + 3, fy + 9)], hol)   # the down-turned mouth
    return face_layer(img, d), (cx, fy)


def boss_fungal(fi, f, base='twilight'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.0, -0.6, 0.8)
    s = Scene(t); hz = 66
    grove_backdrop(s, t, hz, seed=17, far=((6, 70, 28), (30, 80, 24), (104, 76, 30), (130, 66, 24)))
    # the glowing pools of the Deeps
    gc = grove(t, 'glow')
    for (x, y, rx) in ((22, 96, 16), (112, 98, 18)):
        s.fill(ellipse_mask(W, H, x, y + OY, rx, 3.2), C(*lift(t, ('water_teal', 4)))); s.fill(ellipse_mask(W, H, x - 2, y + OY - 0.5, rx * 0.5, 1.2), C(*gc))
    mo, foc = boss_morel_creature(f, t, key)
    glow_pool(s, 67, 90, 44, 8, None, k=2)
    s.over(mo)
    # small trees at its roots give its size: tiny mushroom trees round its feet
    for x in (34, 44, 92, 102):
        giant_mushroom(s, x, 92, 10, 8, t, cap=grove(t, 'cap')[0], cap_first=max(1, grove(t, 'cap')[1]), stem=grove(t, 'stem')[0], stem_first=max(1, grove(t, 'stem')[1]), far=0, seed=x)
    # the ring of spores blooming outward along the ground toward us
    ring = ellipse_mask(W, H, 67, 98 + OY, 60, 9) & ~ellipse_mask(W, H, 67, 98 + OY, 56, 7.4)
    rc = C(*gc)
    a = np.array(s.img())
    ys, xs = np.nonzero(ring)
    for y, x in zip(ys, xs):
        if (x * 3 + y) % 4: a[y, x, :3] = rc if (x // 3) % 2 else PAL.darker(rc, 1)
    img = Image.fromarray(a, 'RGBA')
    img = air_spores(img, t, n=20, seed=27, avoid=lambda p: 30 < p[0] < 104 and -20 < p[1] < 96)
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2)
    return finish(calm.img(), kind, 163, avoid=lambda p: 30 < p[0] < 104 and -20 < p[1] < 96), foc


# =========================================================================== 109. The Broodmother: rearing in her silk-draped cave
def brood_creature(f, t, key, cx=67.0):
    """The spider the size of a cart, head on from a low camera, rearing up on her four hind legs: the front part carrying eight eyes
    (two big red ones in the middle), two pale inward-curving fangs and two feelers; her front four legs raised wide like an arch, their
    tips out past the corners, her four hind legs planted (every leg from the front part, the knees far above the body, pale bands at
    the joints); the huge round abdomen rising behind, its mark on top and spikes along its crest."""
    dl = t['dl']; amb = t['amb'] + 0.04; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    lg = (f['leg'], 3, max(1, min(len(PAL.ramp(f['leg'])) - 3, f.get('leg_first', 1))))
    band = C(f.get('egg', 'fur_cream'), 2)
    th = (cx, 60)
    # -- the abdomen behind and above, its spikes and mark
    c = PC(key=key); bm = c.mat(*bd); mk = c.mat(f['mark'], 3, max(1, f.get('mark_first', 1))); spm = c.mat(f['spike'], 3, max(1, f.get('spike_first', 1)))
    ab = c.ellipse(cx, 34, 30, 22)
    c.form(ab, bm, amb=amb, dl=dl - 0.06, sigma=7.0)
    for (dx, dy, r) in ((-10, -10, 4.4), (0, -14, 5.0), (10, -10, 4.4), (-5, -4, 3.6), (5, -4, 3.6)):
        c.form(c.ellipse(cx + dx, 34 + dy, r * 1.2, r) & ab, mk, sigma=1.0, dl=0.06)
    for (dx, h) in ((-22, 6), (-12, 8), (0, 9), (12, 8), (22, 6)):
        y0 = 34 - 22 * math.sqrt(max(0.0, 1 - (dx / 30.0) ** 2)) + 2
        c.form(c.poly([(cx + dx - 3, y0 + 2), (cx + dx, y0 - h), (cx + dx + 3, y0 + 2)]), spm, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    # -- the hind legs planted (far pair first), then the body, then the raised front legs
    def leg(c, lm, hip, knee, foot, w0, dk):
        c.form(c.limbm([hip, knee], [w0, w0 * 0.85]), lm, amb=amb, dl=dl + dk, sigma=1.2)
        c.form(c.limbm([knee, foot], [w0 * 0.8, w0 * 0.45]), lm, amb=amb, dl=dl + dk, sigma=1.0)
        return knee
    c = PC(key=key); lm = c.mat(*lg); knees = []
    for s_ in (-1, 1):
        for i, (kx, ky, fx) in enumerate(((44, 40, 54), (34, 46, 40))):
            knees.append(leg(c, lm, (cx + s_ * 8, th[1] + 4 + i * 2), (cx + s_ * kx, ky), (cx + s_ * fx, 98), 6.0 - i, -0.12 - i * 0.06))
    layers.append(layer(c))
    c = PC(key=key); bm = c.mat(*bd); fg = c.mat(f['fang'], 3, max(1, f.get('fang_first', 1)))
    cep = c.ellipse(th[0], th[1], 15, 12)
    c.form(cep, bm, amb=amb, dl=dl + 0.02, sigma=4.0)
    for s_ in (-1, 1):                                                         # the fangs curving in, the feelers beside them
        c.form(c.limbm(c.curve([(cx + s_ * 5, th[1] + 9), (cx + s_ * 6, th[1] + 15), (cx + s_ * 2.5, th[1] + 20)], 5), [3.4, 2.6, 1.0]), fg, sigma=0.7, dl=0.1)
        c.form(c.limbm([(cx + s_ * 11, th[1] + 6), (cx + s_ * 16, th[1] + 14), (cx + s_ * 14, th[1] + 20)], [2.8, 2.2, 1.8]), bm, amb=amb, dl=dl, sigma=0.6)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        for s_ in (-1, 1): c.form(c.poly([(cx + s_ * 6 - 2.4, th[1] - 10), (cx + s_ * 10, th[1] - 20), (cx + s_ * 8 + 2.4, th[1] - 9)]), hn, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); lm = c.mat(*lg)
    for s_ in (-1, 1):
        for i, (kx, ky, fx, fy) in enumerate(((30, 18, 62, -14), (40, 26, 72, 4))):
            knees.append(leg(c, lm, (cx + s_ * 9, th[1] - 4 + i * 3), (cx + s_ * kx, ky), (cx + s_ * fx, fy), 6.4 - i * 0.6, 0.02 - i * 0.06))
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col='light_cool' if t['name'] != 'cave_gold' else 'light_warm', up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for (kx, ky) in knees:                                                     # pale bands at the knee joints
        d.dots([(kx - 2, ky), (kx - 1, ky), (kx, ky), (kx + 1, ky), (kx + 2, ky)], band)
    for s_ in (-1, 1):                                                         # eight eyes: two big red ones in the middle, six small round them
        ex = int(cx + s_ * 4) - (2 if s_ < 0 else 0)
        eye(d, ex, th[1] - 6, ec, 3, 3)
        d.dot(ex + 1, th[1] - 6, C('salt', 4))
        for (dx, dy) in ((7, -9), (9, -5), (6, -2)):
            d.dots([(int(cx + s_ * dx), th[1] + dy), (int(cx + s_ * dx) + (1 if s_ > 0 else -1), th[1] + dy)], ec)
    return face_layer(img, d), (cx, th[1] - 5)


def silk_curtain(s, x0, x1, y0, y1, t, seed=1):
    """Silk hung in curtains: long pale strands sagging between the cave's points, a cold light along them."""
    sc = C(*lift(t, ('salt', 2) if t['name'] != 'cave_low' else ('ui_slate', 3))); sc2 = C(*lift(t, ('light_cool', 1) if t['name'] != 'cave_gold' else ('light_warm', 1)))
    rng = np.random.RandomState(seed)
    for i in range(int((x1 - x0) / 5)):
        x = x0 + i * 5 + rng.rand() * 2; L = y1 - y0 - rng.rand() * 20
        pts = curve_pts([(x, y0 + OY), (x + 2 * math.sin(i), y0 + L * 0.5 + OY), (x + 3 * math.sin(i * 1.7), y0 + L + OY)])
        for j, (px, py) in enumerate(pts):
            if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = sc2 if j < 6 else sc
    for k_ in range(3):                                                         # sagging strands across
        ya = y0 + 6 + k_ * 9
        for px, py in curve_pts([(x0, ya + OY), ((x0 + x1) / 2, ya + 8 + OY), (x1, ya + OY)]):
            if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = sc


def cocoon(s, x, y, h, t, key):
    c = PC(key=key); m = c.mat('salt', 3, 1) if t['name'] != 'cave_low' else c.mat('ui_slate', 3, 2)
    co = c.ellipse(x, y + h * 0.5, h * 0.3, h * 0.5)
    c.form(co, m, sigma=1.4)
    for i in range(3): c.add(c.rect(x - h, y + h * (0.25 + i * 0.22), x + h, y + h * (0.25 + i * 0.22) + 1) & co, -0.2)
    s.over(single(c, 2))
    for yy in range(-22, int(y)): put(s, x, yy, C('salt', 1))


def boss_broodmother(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.0, 0.85, 0.5)                                                     # the red light of her own eyes from below, a cold rim above
    s = Scene(t)
    cave_backdrop(s, t, seed=23, k=-0.08)
    silk_curtain(s, 0, 40, -22, 70, t, seed=2); silk_curtain(s, 96, 134, -22, 66, t, seed=3)
    for (x, y, h) in ((16, 30, 16), (118, 24, 18), (106, 46, 12)): cocoon(s, x, y, h, t, key)
    cave_floor(s, t, lambda x: 94 + 1.5 * math.sin(x * 0.07), seed=12)
    mist(s, lambda x: 86 + 2 * math.sin(x * 0.06), h=8, k=1)
    br, foc = brood_creature(f, t, key)
    s.set(shadow_on(s.img(), 67, 98, 52, 2.6, k=1))
    s.over(br)
    glow_pool(s, 67, 66, 26, 14, None, k=1)
    s.over(br)
    calm = Scene(t); calm.set(s.img()); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 167, avoid=lambda p: 10 < p[0] < 124 and -20 < p[1] < 100), foc


PICS = {'boss_coast': (boss_coast, JELLY.MOTHER_FORMS), 'boss_swamp': (boss_swamp, REPT.SNAPJAW_FORMS), 'boss_fungal': (boss_fungal, SHROOM.BOSS_MOREL_FORMS),
        'boss_broodmother': (boss_broodmother, DEEP.BROOD_FORMS)}
