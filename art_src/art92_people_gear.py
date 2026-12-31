# 0.92.0: what the hero holds, drawn to the art guide: every weapon in each of its six grades, the axe and the pick, the shield, the bolt.
# Nothing held is rotated in the game any more (no rotated pixel art): each is drawn here at 32 angles, one cell each, along a strip
# (assets/actors/wr_<weapon>_<grade>.png, wr_axe.png, wr_pick.png). In a cell the hand's grip is the corner at the cell's middle, angle 0
# points right and the angles turn clockwise as on screen, so frame i is the weapon pointed at i * 360 / 32 degrees. The light stays where it
# is in the world (top left) whichever way the blade points. Also written: w_<weapon>.png and w_axe/w_pick.png, one upright picture of each
# (grade 1) for anything that shows the thing itself, w_shield.png (grade 1) and w_shield_g.png (the six grades), w_bolt.png.
#   python3 art92_people_gear.py
import math
from art92_people_kit import *

N = 32
LIGHT2 = np.array([-0.6, -0.8])
# per grade: blade metal, guard/trim, grip, accent (a gem, a glow). Grades follow src/db.gd WEAPON_NAMES.
GRADES = {1: ('iron', 'rust', 'wood', None), 2: ('iron', 'iron', 'leather', None), 3: ('steel', 'brass', 'leather', None),
          4: ('mithril', 'silver', 'cloth_navy', 'crystal_blue'), 5: ('leaf_dark', 'leaf_dark', 'cloth_black', 'magic_green'), 6: ('adamant', 'gold', 'cloth_navy', 'magic_gold')}
# HELPER_RULES "Material colors": adamant is dark green (green-black, sharp green crystal highlights); starglass is the violet ramp named 'adamant'
BLADE = {1: (3, 1, 3), 2: (4, 2, 5), 3: (4, 2, 5), 4: (4, 2, 5), 5: (4, 2, 5), 6: (4, 3, 5)}      # lit side, shade side, the glint down the middle
RAMPS = {m: m for m in ['iron', 'steel', 'mithril', 'adamant', 'brass', 'gold', 'silver', 'wood', 'wood_dark', 'leather', 'cloth_navy', 'cloth_black', 'crystal_blue',
                         'crystal_violet', 'light_magic', 'berry', 'ink', 'bark', 'straw', 'wood_light', 'rust', 'stone', 'magic_gold', 'magic_violet', 'leaf_dark', 'magic_green']}


class Canvas2:
    """A cell to draw a held thing into, at an angle: points along the thing (u, from the grip) and across it (v) map to pixels.
    1.29.1: LONG is how much of its length is seen: 1 across the screen, less when it points toward us or away (art401_turned.py). VIEW, when set, gives both directions
    outright, for what is not held level (a bow, whose stave stands up whichever way it is aimed): fn(ang) -> (along, across). d and n go from the thing to the
    screen, di and ni back.
    2.0.0: WIDE is the same across it: 1 when its flat is turned to us, less when we look along the flat and see the edge (a sword held upright, from the front)."""
    LONG = 1.0; VIEW = None; WIDE = 1.0; CAUGHT = None      # (CAUGHT: a list the figure is put in before it is outlined: art401_turned.level)
    def __init__(s, size, ang):
        s.S = size; s.f = Fig(RAMPS, size, size); s.c = size // 2; s.a = ang; s.L = s.LONG; un = np.array([math.cos(ang), math.sin(ang)])
        if s.WIDE < 1.0: s.c += 0.5 if un[0] > 1e-6 else -0.5            # (a line one pixel thick goes through the middle of a pixel, not between two)
        s.W = s.WIDE; s.d = un * s.L; s.n = np.array([-math.sin(ang), math.cos(ang)]); s.di = un / s.L; s.ni = s.n / s.W; s.n = s.n * s.W
        if s.VIEW is not None: s.d, s.n = s.VIEW(ang); q = np.linalg.pinv(np.array([[s.d[0], s.n[0]], [s.d[1], s.n[1]]])); s.di = q[0]; s.ni = q[1]
        s.lit_side = 1 if float(s.n @ LIGHT2) > 0 else -1          # which side of the blade faces the light
        s.diag = min(abs(math.cos(ang)), abs(math.sin(ang))) > 0.3      # within about 17 degrees of a diagonal
    def at(s, u, v=0.0):
        p = s.c + s.d * u + s.n * v; return (int(math.floor(p[0])), int(math.floor(p[1])))
    def seg(s, u0, u1, mat, half=0.5, tones=(3, 2), edge=None, taper=None, depth=0):
        """A strip along the thing from u0 to u1, `half` px either side of its line, lit on the side facing the light. taper: (u, half) the
        width narrows to toward u1 (a blade's point). edge: (mat, tone) for the lit edge (a blade's bright edge)."""
        m = np.zeros((s.S, s.S), bool); lit = np.zeros((s.S, s.S), bool)
        if s.diag: half = max(half, 0.95)                               # a one-pixel diagonal and its outline make a checkerboard: two pixels thick there
        yy, xx = np.mgrid[0:s.S, 0:s.S]; px = xx + 0.5 - s.c; py = yy + 0.5 - s.c
        u = px * s.di[0] + py * s.di[1]; v = px * s.ni[0] + py * s.ni[1]
        if s.L < 1.0 and (u1 - u0) * s.L < 1.25: g = (1.25 / s.L - (u1 - u0)) / 2; u0 -= g; u1 += g      # (a guard or a band seen end on is still a pixel thick)
        if s.W < 1.0: half = max(half, (1.6 if half >= 1.7 and u1 - u0 <= 2.2 else 0.56) / s.W)      # (edge on, a blade is still a pixel thick, and a guard still a guard)
        hw = np.full(u.shape, half)
        if taper is not None:
            tu, th = taper; k = np.clip((u - tu) / max(0.01, u1 - tu), 0, 1); hw = np.where(u > tu, half + (th - half) * k, half)
        m = (u >= u0) & (u <= u1) & (np.abs(v) <= hw + 0.02)
        lit = m & (v * s.lit_side > 0.0)
        t = np.where(lit, tones[0], tones[1])
        if s.diag and half < 1.4: t = np.full(m.shape, tones[0])            # near 45 degrees a thin two-tone strip is a checkerboard: one tone, the outline shapes it
        s.f.fill(m, mat, t, depth)
        if edge is not None and not s.diag:
            e = m & (v * s.lit_side > hw - 0.9) & (v * s.lit_side > 0)
            s.f.fill(e, edge[0], edge[1], depth)
        return m
    def mouth(s, u, r, rim, bore, tones=(4, 0)):
        """The open end of a barrel, when it points our way: a rim, and the dark inside it."""
        if s.L > 0.95 or math.sin(s.a) < 0.2: return
        yy, xx = np.mgrid[0:s.S, 0:s.S]; p = s.d * u; px = xx + 0.5 - s.c - p[0]; py = yy + 0.5 - s.c - p[1]; un = s.d / s.L
        a = px * un[0] + py * un[1]; b = (px * s.n[0] + py * s.n[1]) / s.W; q = max(0.35, math.sqrt(max(0.0, 1.0 - s.L * s.L))); e = np.hypot(a / (r * q), b / r)
        s.f.fill(e <= 1.0, rim, tones[0]); s.f.fill(np.hypot(a / max(0.6, (r - 1.6) * q), b / max(0.6, r - 1.6)) <= 1.0, bore, tones[1])
    def dot(s, u, v, mat, tone):
        x, y = s.at(u, v); s.f.put(x, y, mat, tone)
    def img(s):
        if s.CAUGHT is not None: s.CAUGHT.append(s.f)
        return s.f.render()


def draw(kind, g, ang, size):
    c = Canvas2(size, ang); met, trim, grip, acc = GRADES.get(g, GRADES[1]); hi, lo, gl = BLADE.get(g, BLADE[1])
    if kind == 'sword':
        c.seg(-4.0, -2.6, trim, 1.1, (3, 2))                                          # pommel
        c.seg(-2.6, 2.0, grip, 0.55, (3, 2))                                          # grip
        c.seg(2.0, 3.4, trim, 2.6 if g < 5 else 3.2, (3, 2))                         # crossguard
        blade = 18.5 if g != 3 else 18.0
        c.seg(3.4, blade, met, 1.05, (hi, lo), taper=(blade - 4.5, 0.15))
        if not c.diag: c.seg(3.4, blade - 3.0, met, 0.25, (gl, hi))                   # the fuller's glint down the middle (straight on only)
        if acc: c.dot(-3.4, 0, acc, 3 if acc != 'magic_gold' else 4)
        if g == 5: c.dot(7.0, 0, 'magic_green', 2); c.dot(11.0, 0, 'magic_green', 3); c.dot(15.0, 0, 'magic_green', 4)     # adamant: green crystal grown through the dark blade
        if g == 6: c.dot(9.0, 0, 'magic_gold', 4); c.dot(14.0, 0, 'magic_gold', 4)     # starglass: stars caught in the blade
    elif kind == 'greatsword':
        c.seg(-9.5, -8.0, trim, 1.3, (3, 2))
        c.seg(-8.0, 2.0, grip, 0.6, (3, 2))
        c.seg(2.0, 3.6, trim, 3.6, (3, 2))
        c.seg(3.6, 27.0, met, 1.6, (hi, lo), taper=(21.0, 0.2))
        if not c.diag: c.seg(3.6, 22.0, met, 0.3, (gl, hi))
        if acc: c.dot(2.8, 0, acc, 3 if acc != 'magic_gold' else 4)
        if g == 5: c.dot(8.0, 0, 'magic_green', 2); c.dot(14.0, 0, 'magic_green', 3); c.dot(20.0, 0, 'magic_green', 4); c.dot(24.0, 0, 'magic_green', 3)
        if g == 6: c.dot(10.0, 0, 'magic_gold', 4); c.dot(17.0, 0, 'magic_gold', 4)
    elif kind == 'dagger':
        c.seg(-3.6, -2.4, trim, 0.9, (3, 2))
        c.seg(-2.4, 1.6, grip, 0.55, (3, 2))
        c.seg(1.6, 2.8, trim, 1.8, (3, 2))
        c.seg(2.8, 12.0, met, 0.9, (hi, lo), taper=(8.0, 0.1))
        if acc: c.dot(-3.0, 0, acc, 3 if acc != 'magic_gold' else 4)
        if g == 5: c.dot(6.0, 0, 'magic_green', 3); c.dot(7.0, 0, 'magic_green', 3)     # adamant: a vein of green crystal in the dark blade
    elif kind == 'crossbow':
        stock = 'wood' if g < 4 else ('wood_dark' if g < 6 else 'cloth_navy')
        c.seg(-5.0, 13.0, stock, 1.0, (3, 2))                                         # the stock, butt to nose
        c.seg(-5.0, -1.0, stock, 1.6, (3, 2))                                         # the butt, held to the shoulder
        for side in (-1, 1):                                                          # the prod across the nose, its arms swept back a little
            for k in range(0, 8):
                x, y = c.at(11.0 - k * k * 0.05, side * (k + 0.5)); c.f.put(x, y, met, hi if (side == c.lit_side or c.diag) else lo + 1)
                if c.diag: x2, y2 = c.at(10.3 - k * k * 0.05, side * (k + 0.5)); c.f.put(x2, y2, met, hi)
        for k in range(-6, 7):                                                        # the string, drawn back to the nut: one straight line
            for du in ((0.0, -0.7) if c.diag else (0.0,)):
                x, y = c.at(7.6 + du, k + 0.5)
                if c.f.m[y, x] == '': c.f.put(x, y, 'straw', 2)
        c.seg(3.0, 10.4, met, 0.3, (hi, hi))                                          # the bolt in its groove
        if acc: c.dot(12.0, 0, acc, 3 if acc != 'magic_gold' else 4)
    elif kind == 'axe':
        c.seg(-4.0, 14.0, 'wood', 0.6, (3, 2))                                        # the haft
        yy, xx = np.mgrid[0:c.S, 0:c.S]; px = xx + 0.5 - c.c; py = yy + 0.5 - c.c
        u = px * c.di[0] + py * c.di[1]; v = px * c.ni[0] + py * c.ni[1]
        cheek = (np.abs(v) <= 1.1) & (u >= 10.0) & (u <= 13.6)                         # the head round the haft
        bl = (v < -0.6) & (v >= -5.6) & (u >= 10.4 + v * 0.45) & (u <= 13.2 - v * 0.45)      # the blade, flaring toward its edge
        poll = (v > 0.6) & (v <= 2.4) & (u >= 10.6) & (u <= 12.8)
        head = cheek | bl | poll
        lit = (v * c.lit_side > 0)
        c.f.fill(head, 'iron', np.where(lit, 3, 2) if not c.diag else 3)
        c.f.fill(bl & (v < -4.4), 'steel', 4)                                          # the honed edge
    elif kind == 'pick':
        c.seg(-4.0, 14.0, 'wood', 0.6, (3, 2))
        for side in (-1, 1):                                                          # the head across the haft's end, each point sweeping back
            for k in range(0, 8):
                x, y = c.at(14.0 - k * k * 0.07, side * (k + 0.5)); c.f.put(x, y, 'iron', 3 if (side == c.lit_side or c.diag) else 2)
                if c.diag: x3, y3 = c.at(13.3 - k * k * 0.07, side * (k + 0.5)); c.f.put(x3, y3, 'iron', 3)
                if k < 4: x2, y2 = c.at(13.0 - k * k * 0.07, side * (k + 0.5)); c.f.put(x2, y2, 'iron', 2 if not c.diag else 3)
        c.seg(12.5, 15.0, 'iron', 1.2, (3, 2))
    elif kind == 'sickle':                                                            # 1.23.0: what someone with a bow or a staff in hand cuts grass and crops with
        c.seg(-4.0, 4.6, 'wood', 0.75, (3, 2))
        yy, xx = np.mgrid[0:c.S, 0:c.S]; px = xx + 0.5 - c.c; py = yy + 0.5 - c.c
        u = px * c.di[0] + py * c.di[1] - 10.8; v = px * c.ni[0] + py * c.ni[1] + 0.6; far = np.hypot(u, v); deg = np.degrees(np.arctan2(v, u))      # the blade: an arc from the handle's end, out and round
        wide = 0.75 + 0.95 * np.clip((deg + 58.0) / 150.0, 0.0, 1.0); wide = wide * (1.0 + (1.0 / c.L - 1.0) * np.abs(u) / np.maximum(0.1, far)); bl = (deg >= -58.0) & (deg <= 178.0) & (np.abs(far - 5.9) <= wide)
        c.f.fill(bl, 'iron', np.where(v * c.lit_side > 0, 3, 2) if not c.diag else 3)
        c.f.fill(bl & (far < 5.9 - wide * 0.15), 'steel', 4)                            # the inside is the edge
        c.seg(4.2, 6.0, 'brass', 1.05, (4, 3))
    img = c.img()
    return img


SIZES = {'sword': 44, 'greatsword': 60, 'dagger': 30, 'crossbow': 40, 'axe': 36, 'pick': 36, 'sickle': 40}


def strip(kind, g):
    S = SIZES[kind]; out = Image.new('RGBA', (S * N, S))
    for i in range(N): out.alpha_composite(draw(kind, g, i * 2 * math.pi / N, S), (i * S, 0))
    return out


def upright(kind, g=1):
    """The thing lying flat, pointing right, cropped to what is drawn: for pictures of it (and the old single sprites)."""
    S = SIZES[kind]; im = draw(kind, g, 0.0, S); bb = im.getbbox(); return im.crop(bb)


def shield(g):
    """The sword's shield on the forearm, 13 x 15: a heater shield with a boss, rim and field by grade."""
    rim, field, boss = {1: ('iron', 'wood', 'iron'), 2: ('iron', 'wood_dark', 'iron'), 3: ('steel', 'cloth_navy', 'brass'), 4: ('mithril', 'mithril', 'crystal_blue'),
                        5: ('magic_green', 'leaf_dark', 'magic_green'), 6: ('gold', 'adamant', 'magic_gold')}[g]
    f = Fig(RAMPS, 13, 15)
    rows = [(1, 2, 10), (2, 1, 11), (3, 1, 11), (4, 1, 11), (5, 1, 11), (6, 1, 11), (7, 1, 11), (8, 2, 10), (9, 2, 10), (10, 3, 9), (11, 4, 8), (12, 5, 7), (13, 6, 6)]
    m = mask_rows(13, 15, 0, 0, rows)
    xx = np.tile(np.arange(13), (15, 1)); t = np.where(xx < 6, 3, 2)
    f.fill(m, field, t)
    inner = mask_rows(13, 15, 0, 0, [(r, a + 1, b - 1) for (r, a, b) in rows if b - a > 2][1:-1])
    rimm = m & ~inner; f.fill(rimm, rim, np.where(xx < 6, 4, 2))
    if g in (1, 2):                                                                    # planks: a seam down the field
        for y in range(2, 11): f.put(6, y, field, 1)
    f.put(5, 5, boss, 4); f.put(6, 5, boss, 3); f.put(5, 6, boss, 3); f.put(6, 6, boss, 2)
    if g == 6: f.put(6, 8, 'magic_gold', 4); f.put(3, 3, 'magic_gold', 4)
    return f.render()


def shield_back(g):
    """0.92.11: the same shield seen from behind, 13 x 15, for when the hero's back is to us: the back of its boards crossed by two battens,
    the rim's edge, and the leather it is held by: a strap across for the forearm and the grip the hand closes on (at 8, 5..8, where the hand
    is drawn over it)."""
    rim = {1: 'iron', 2: 'iron', 3: 'steel', 4: 'mithril', 5: 'magic_green', 6: 'gold'}[g]
    f = Fig(RAMPS, 13, 15)
    rows = [(1, 2, 10), (2, 1, 11), (3, 1, 11), (4, 1, 11), (5, 1, 11), (6, 1, 11), (7, 1, 11), (8, 2, 10), (9, 2, 10), (10, 3, 9), (11, 4, 8), (12, 5, 7), (13, 6, 6)]
    m = mask_rows(13, 15, 0, 0, rows)
    xx = np.tile(np.arange(13), (15, 1)); yy = np.tile(np.arange(15)[:, None], (1, 13))
    f.fill(m, 'wood_dark', np.where(xx < 6, 3, 2))                                      # the back of the boards: plain wood, whatever is on the face
    for y in range(2, 12): f.put(4, y, 'wood_dark', 1) if m[y, 4] else None             # the joins between the boards
    for y in range(2, 12): f.put(8, y, 'wood_dark', 1) if m[y, 8] else None
    for by in (3, 9):                                                                   # two battens across, holding the boards together
        for x in range(13):
            if m[by, x]: f.put(x, by, 'wood', 4 if x < 6 else 3)
    inner = mask_rows(13, 15, 0, 0, [(r, a + 1, b - 1) for (r, a, b) in rows if b - a > 2][1:-1])
    rimm = m & ~inner; f.fill(rimm, rim, np.where(xx < 6, 3, 1))                         # the rim, seen from behind: its edge only, darker
    for x in range(3, 10): f.put(x, 6, 'leather', 3); f.put(x, 7, 'leather', 2)       # the strap across for the forearm
    for y in range(5, 10): f.put(8, y, 'leather', 4 if y < 7 else 3)                    # the grip
    f.put(3, 6, 'brass', 4); f.put(9, 6, 'brass', 3)                                    # its rivets
    return f.render()


def shield_turn(g):
    """1.29.1: the shield turned three quarters from us, 13 x 15 like the others but narrower, bulging toward its leading edge, the thickness of its boards showing behind."""
    rim, field, boss = {1: ('iron', 'wood', 'iron'), 2: ('iron', 'wood_dark', 'iron'), 3: ('steel', 'cloth_navy', 'brass'), 4: ('mithril', 'mithril', 'crystal_blue'),
                        5: ('magic_green', 'leaf_dark', 'magic_green'), 6: ('gold', 'adamant', 'magic_gold')}[g]
    f = Fig(RAMPS, 13, 15); rows = [(1, 4, 9), (2, 3, 10), (3, 3, 10), (4, 3, 10), (5, 3, 10), (6, 3, 10), (7, 3, 10), (8, 3, 10), (9, 4, 10), (10, 4, 9), (11, 5, 9), (12, 6, 8), (13, 7, 7)]
    m = mask_rows(13, 15, 0, 0, rows); xx = np.tile(np.arange(13), (15, 1)); f.fill(m, field, np.where(xx < 8, 3, 2))
    inner = mask_rows(13, 15, 0, 0, [(r, a + 1, b - 1) for (r, a, b) in rows if b - a > 2][1:-1]); rimm = m & ~inner; f.fill(rimm, rim, np.where(xx < 7, 4, 2))
    for r, a, b in rows[1:-3]: f.put(a, r, 'wood_dark', 2)                              # the edge of the boards
    if g in (1, 2):
        for y in range(2, 11): f.put(8, y, field, 1)
    f.put(8, 5, boss, 4); f.put(9, 5, boss, 3); f.put(8, 6, boss, 3); f.put(9, 6, boss, 2)
    if g == 6: f.put(8, 8, 'magic_gold', 4); f.put(6, 3, 'magic_gold', 4)
    return f.render()


def install_turn(out_dir=None):
    out_dir = out_dir or P('assets/actors'); sg = Image.new('RGBA', (13 * 6, 15))
    for g in range(1, 7): sg.alpha_composite(shield_turn(g), ((g - 1) * 13, 0))
    sg.save(os.path.join(out_dir, 'w_shield_turn_g.png')); print('turned shields written')


def install_back(out_dir=None):
    out_dir = out_dir or P('assets/actors')
    sg = Image.new('RGBA', (13 * 6, 15))
    for g in range(1, 7): sg.alpha_composite(shield_back(g), ((g - 1) * 13, 0))
    sg.save(os.path.join(out_dir, 'w_shield_back_g.png')); print('shield backs written')


def bolt():
    f = Fig(RAMPS, 11, 5)
    for x in range(1, 8): f.put(x, 2, 'wood', 3)
    f.put(8, 2, 'iron', 4); f.put(9, 2, 'iron', 3)
    f.put(1, 1, 'petal_white' if False else 'straw', 4); f.put(2, 1, 'straw', 3); f.put(1, 3, 'straw', 3); f.put(2, 3, 'straw', 2)
    return f.render()


def install(out_dir=None):
    out_dir = out_dir or P('assets/actors'); made = []
    for kind in ('sword', 'greatsword', 'dagger', 'crossbow'):
        for g in range(1, 7):
            strip(kind, g).save(os.path.join(out_dir, 'wr_%s_%d.png' % (kind, g))); made.append('wr_%s_%d' % (kind, g))
        upright(kind).save(os.path.join(out_dir, 'w_%s.png' % kind))
    for kind in ('axe', 'pick', 'sickle'):
        strip(kind, 1).save(os.path.join(out_dir, 'wr_%s.png' % kind)); upright(kind).save(os.path.join(out_dir, 'w_%s.png' % kind)); made.append('wr_' + kind)
    shield(1).save(os.path.join(out_dir, 'w_shield.png'))
    sg = Image.new('RGBA', (13 * 6, 15))
    for g in range(1, 7): sg.alpha_composite(shield(g), ((g - 1) * 13, 0))
    sg.save(os.path.join(out_dir, 'w_shield_g.png'))
    bolt().save(os.path.join(out_dir, 'w_bolt.png'))
    print('weapons and tools written:', len(made), 'strips of', N, 'angles')
    return made


if __name__ == '__main__':
    import sys
    if 'sickle' in sys.argv[1:]: strip('sickle', 1).save(P('assets/actors/wr_sickle.png')); upright('sickle').save(P('assets/actors/w_sickle.png'))      # 1.23.0: just the sickle
    elif 'turn' in sys.argv[1:]: install_turn()
    elif 'back' in sys.argv[1:]: install_back()                                          # just the shield's back (0.92.11), leaving every other picture as it is
    else: install(); install_back(); install_turn()
