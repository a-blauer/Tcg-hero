# 0.92.9: the second bench atlas: the minigame pieces that were drawn as flat blocks in code (the hide on the tanning beam, the forge's
# blades and anvils, the cutters' machines...), redrawn as pixel art with the shared kit, to the art guide: master palette, light from
# the top left, shaded by form, outlined in a dark step of each part's own colour, no speckle or dither.
# Writes assets/ui/bench2.png and data/bench2.json ({name: [x, y, w, h, ox, oy]}: ox, oy is where the piece is drawn from, relative to
# the point the game asks for, so a piece cut out of a bigger drawing lands where it was).
#   python3 art96_work.py            writes the atlas, and a 3x sheet of every piece to $PREVIEW/bench2.png
import math, json, random
import numpy as np
from PIL import Image
from art92_common import *

S = {}                      # name -> (image, ox, oy)
def put(name, im, ox=0, oy=0): S[name] = (im, ox, oy)
def col(r, s): return PAL.col(r, s)
def grid(w, h): return np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)

def smooth_noise(w, h, scale, seed, octaves=2):
    """Soft value noise, -1..1: a few random points bilinearly blended (no per-pixel grain)."""
    r = np.random.RandomState(seed); out = np.zeros((h, w)); amp = 1.0; tot = 0.0
    for o in range(octaves):
        s = scale / (2 ** o); gw, gh = int(w / s) + 3, int(h / s) + 3; g = r.rand(gh, gw) * 2 - 1
        im = Image.fromarray(((g + 1) * 127.5).astype(np.uint8)).resize((int(gw * s), int(gh * s)), Image.BICUBIC)
        a = np.asarray(im).astype(float)[:h, :w] / 127.5 - 1; out += a * amp; tot += amp; amp *= 0.5
    return out / tot

def trimmed(im):
    """A piece cut to what is drawn, and where its corner was."""
    a = np.asarray(im); ys, xs = np.nonzero(a[..., 3])
    if len(xs) == 0: return im, 0, 0
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return im.crop((x0, y0, x1, y1)), int(x0), int(y0)

def quant(im, ramps=None):
    """Every opaque pixel to its nearest palette colour (no dither); half-see-through pixels dropped."""
    a = np.array(im.convert('RGBA')); op = a[..., 3] >= 128
    if op.any(): a[op, :3] = PAL.nearest(a[op, :3].astype(float), ramps) if ramps else PAL.nearest(a[op, :3].astype(float))
    a[~op] = 0; a[op, 3] = 255
    return Image.fromarray(a, 'RGBA')

# ================================================================ the tannery
HW, HH = 200, 150                                   # the hide's box (work_tan.gd HIDE)
def hide_shape():
    """The hide from above: a broad body, four legs out to the corners, a neck and a short tail, with an edge that wanders a little
    the way a skin's does. Returns the mask, which part each pixel is (0 body, 1-4 the legs, 5 the neck, 6 the tail), and a height map."""
    X, Y = grid(HW, HH); u = X / HW * 2 - 1; v = Y / HH * 2 - 1
    wob = smooth_noise(HW, HH, 16, 5) * 0.05 + smooth_noise(HW, HH, 6, 6) * 0.012
    body = u * u / 0.46 + v * v / 0.42
    def seg(px, py, ax, ay, bx, by):
        vx, vy = bx - ax, by - ay; t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        return np.hypot(px - (ax + t * vx), py - (ay + t * vy)), t
    au, av = np.abs(u), np.abs(v)
    dl, tl = seg(au, av, 0.40, 0.34, 0.80, 0.78)                      # a leg: wide where it leaves the body, narrowing to the shank
    leg = dl < (0.17 - 0.07 * tl) + wob
    dn, tn = seg(u, v, -0.55, 0.0, -0.86, 0.0); neck = dn < (0.2 - 0.06 * tn) + wob
    dt_, tt = seg(u, v, 0.55, 0.0, 0.9, 0.03); tail = dt_ < (0.07 - 0.03 * tt) + wob * 0.4
    m = ((body < 1.0 + wob * 2.2) | leg | neck | tail) & (X > 3) & (X < HW - 3) & (Y > 3) & (Y < HH - 3)
    m = remove_islands(m)
    part = np.zeros((HH, HW), int)
    lg = m & ~(body < 1.0 + wob * 2.2) & leg
    part[lg & (u < 0) & (v < 0)] = 1; part[lg & (u > 0) & (v < 0)] = 2; part[lg & (u > 0) & (v > 0)] = 3; part[lg & (u < 0) & (v > 0)] = 4
    part[m & neck & ~(body < 1.0 + wob * 2.2)] = 5; part[m & tail & ~(body < 1.0 + wob * 2.2)] = 6
    # the skin lies a little domed over the beam, with a few soft folds across it
    hm = (1 - np.clip(body, 0, 1.4) / 1.4) * 4.0 + smooth_noise(HW, HH, 30, 8) * 1.2
    return m, part, hm

def remove_islands(m):
    from scipy import ndimage as nd
    lab, n = nd.label(m)
    if n <= 1: return m
    sz = np.bincount(lab.ravel()); sz[0] = 0; return lab == sz.argmax()

def hide_pieces():
    m, part, hm = hide_shape()
    # the clean side: pale rawhide, shaded by its folds, its edge a little darker where the skin is thinner
    c = Canvas(HW, HH, PAL); hide = c.material('fur_cream')
    inner = shrink(m, 3)
    c.height(m, hide, hm, strength=1.6, amb=0.5, base=0.02)
    c.add(m & ~inner, -0.12)                                          # the thin edge of the skin
    X, Y = grid(HW, HH); rr = random.Random(11)
    for _ in range(9):                                                # a few long creases where it was folded
        x0, y0 = rr.uniform(40, 160), rr.uniform(30, 120); a = rr.uniform(-0.6, 0.6); L = rr.uniform(12, 26)
        for t in np.linspace(-L / 2, L / 2, int(L)):
            x, y = int(x0 + t * math.cos(a)), int(y0 + t * math.sin(a) + 2 * math.sin(t / 5))
            if 0 <= x < HW and 0 <= y < HH and inner[y, x]: c.l[y, x] -= 0.16
    clean = c.render(steps={hide: [0.5, 0.74]}, min_patch=6)
    ca = np.array(clean); edge = m & ~shrink(m, 1)                     # its edge: a brown rim, a step lighter where it faces the light
    up = np.roll(m, 1, 0); lf = np.roll(m, 1, 1)
    ca[edge, :3] = col('leather', 1); ca[edge & (~up | ~lf), :3] = col('leather', 2); clean = Image.fromarray(ca, 'RGBA')
    # the flesh still on it: three layers, thick (dark red, lumpy, fat in it), less (a thinner red) and a last film (pink)
    inn = shrink(m, 1)
    def flesh(level):
        """The rough layer still to come off, in three thicknesses: a muted brown, darker and lumpier the thicker it is (no fat, no red)."""
        f = Canvas(HW, HH, PAL); fl = f.material('leather')
        lump = smooth_noise(HW, HH, 12, 20 + level) * (2.0 if level == 3 else 1.3) + hm * 0.5
        f.height(inn, fl, lump, strength=1.9, amb=0.42, base=[0, -0.03, 0.08, 0.18][level])
        cuts = {fl: ([0.45, 0.7], 1) if level == 3 else (([0.55], 2) if level == 2 else ([0.6], 3))}
        return f.render(steps=cuts, min_patch=5)
    fl3, fl2, fl1 = flesh(3), flesh(2), flesh(1)
    # the hide in its pieces, for stretching in the frame: the body (with neck and tail) and each leg
    a = np.asarray(clean)
    core = a.copy(); core[(part >= 1) & (part <= 4)] = 0
    legs = []
    for k in range(1, 5):
        lg = a.copy(); sel = part == k; lg[~sel] = 0
        legs.append(Image.fromarray(lg, 'RGBA'))
    return clean, fl3, fl2, fl1, Image.fromarray(core, 'RGBA'), legs, m

def scraper():
    """The fleshing knife from above: a long steel blade between two turned wooden handles with brass ferrules."""
    w, h = 10, 50; im = np.zeros((h, w, 4), np.uint8)
    def r(x, y, ww, hh, c): im[y:y + hh, x:x + ww, :3] = c; im[y:y + hh, x:x + ww, 3] = 255
    for y0 in (0, h - 13):                                            # the handles: turned wood, lit down their left side
        r(3, y0, 4, 13, col('wood', 3)); r(3, y0, 1, 13, col('wood', 4)); r(6, y0, 1, 13, col('wood', 2))
        fy = y0 + 10 if y0 == 0 else y0; r(3, fy, 4, 3, col('brass', 3)); r(3, fy, 1, 3, col('brass', 5)); r(6, fy, 1, 3, col('brass', 2))
    r(3, 13, 4, h - 26, col('steel', 3)); r(3, 13, 1, h - 26, col('steel', 5)); r(4, 13, 1, h - 26, col('steel', 4)); r(6, 13, 1, h - 26, col('steel', 2))
    return outline(Image.fromarray(im, 'RGBA'), PAL)

def tannery():
    clean, fl3, fl2, fl1, core, legs, m = hide_pieces()
    put('hide_clean', clean); put('hide_fl3', fl3); put('hide_fl2', fl2); put('hide_fl1', fl1)
    t, ox, oy = trimmed(core); put('hide_core', t, ox, oy)
    for k, lg in enumerate(legs):
        t, ox, oy = trimmed(lg); put('hide_leg%d' % k, t, ox, oy)
    put('scraper', scraper())
    small = Image.fromarray((m * 255).astype(np.uint8)).resize((14, 11), Image.BOX)
    sm = np.asarray(small) > 110; c = Canvas(14, 11, PAL); hm = c.material('fur_cream'); c.fill(sm, hm, 0.75)
    put('hide_icon', outline(c.render(clean=False), PAL, inner=True))

tannery()

# ================================================================ machine bodies, seen from the side (the cutters)
_src = open(os.path.join(HERE, 'art92_stations_bench.py')).read()
exec(_src[_src.index('class Px:'):_src.index('def finish(')])           # the bench kit's hand-drawing helper (blk, cylv, cylh, ball, rivet, line)

def enamel_panel(p, x, y, w, h, ramp, s=3, brass='brass'):
    """A cabinet face: an enamelled block, a sunk panel in it, a brass line round the panel, bolts at its corners."""
    p.blk(x, y, w, h, ramp, s)
    ix, iy, iw, ih = x + 6, y + 8, w - 12, h - 14
    if iw > 8 and ih > 8:
        p.r(ix, iy, iw, ih, col(ramp, max(1, s - 1)))                  # the sunk panel: in shade along its top and left, lit along its foot
        p.r(ix, iy, iw, 1, col(ramp, 0)); p.r(ix, iy, 1, ih, col(ramp, 0)); p.r(ix, iy + ih - 1, iw, 1, col(ramp, min(s + 1, len(PAL.ramp(ramp)) - 1))); p.r(ix + iw - 1, iy, 1, ih, col(ramp, min(s + 1, len(PAL.ramp(ramp)) - 1)))
        p.r(ix + 3, iy + 3, iw - 6, 1, col(brass, 4)); p.r(ix + 3, iy + ih - 4, iw - 6, 1, col(brass, 3)); p.r(ix + 3, iy + 3, 1, ih - 6, col(brass, 4)); p.r(ix + iw - 4, iy + 3, 1, ih - 6, col(brass, 3))
    for q in ((x + 2, y + 2), (x + w - 4, y + 2), (x + 2, y + h - 4), (x + w - 4, y + h - 4)): p.rivet(q[0], q[1], 'brass')

def maker_plate(p, cx, y, w=26):
    """A small brass maker's plate with two lines of engraving."""
    x = cx - w // 2; p.blk(x, y, w, 9, 'brass', 3, rnd=True); p.r(x + 4, y + 3, w - 8, 1, col('brass', 1)); p.r(x + 6, y + 5, w - 12, 1, col('brass', 2))

def foot(p, x, y, w, ramp='iron'):
    p.blk(x, y, w, 5, ramp, 2); p.r(x + 1, y + 1, w - 2, 1, col(ramp, 3))

def column(p, x, y, w, h, ramp, s=3, slot_right=False, slot_left=False):
    """An upright of the frame: a cast post with a brass line down its face and the groove the blade runs in."""
    p.blk(x, y, w, h, ramp, s); p.r(x + 3, y + 3, 1, h - 6, col('brass', 4))
    if slot_right: p.r(x + w - 3, y + 2, 1, h - 4, col(ramp, 0))
    if slot_left: p.r(x + 2, y + 2, 1, h - 4, col(ramp, 0))

def guil_body(ramp):
    """The lever guillotine: a cabinet, two posts and a beam over them, enamelled, lined in brass (work_cut_lever.gd)."""
    X0, Y0 = 266, 50; p = Px(124, 176)
    o = lambda x, y: (x - X0, y - Y0)
    column(p, *o(280, 58), 12, 96, ramp, 3, slot_right=True); column(p, *o(360, 58), 12, 96, ramp, 3, slot_left=True)
    p.blk(*o(274, 50), 104, 14, ramp, 3); p.r(*o(278, 54), 96, 1, col('brass', 4)); p.r(*o(278, 59), 96, 1, col('brass', 3))
    for xx in (278, 294, 356, 372): p.rivet(*o(xx, 56), 'brass')
    p.blk(*o(316, 62), 24, 6, 'steel', 3)                              # the boss the rod runs through
    enamel_panel(p, *o(272, 156), 112, 66, ramp, 3)
    p.blk(*o(268, 150), 120, 7, 'steel', 3); p.r(*o(270, 151), 116, 1, col('steel', 5))      # the table the stack stands on
    maker_plate(p, 328 - X0, 164 - Y0)
    foot(p, *o(272, 221), 16); foot(p, *o(368, 221), 16)
    return p.img(), X0, Y0

def guil_blade():
    """The guillotine's knife in its carrier: a steel block bolted to the blade, its bevel ground bright along the edge."""
    p = Px(68, 27); p.blk(0, 0, 68, 18, 'steel', 3)
    for xx in (6, 22, 44, 60): p.rivet(xx, 7, 'iron')
    p.r(1, 1, 66, 1, col('steel', 5))
    for x in range(68):                                                # the bevel: a long slope from left to right
        yb = 18 + int(round(8 * (1 - x / 67)))
        p.r(x, 18, 1, yb - 18, col('steel', 4) if x < 60 else col('steel', 3)); p.p(x, yb - 1, col('silver', 4))
        p.p(x, yb, col('steel', 1))
    return p.img()

def shear_body():
    """The board shear: a cast-iron table on two curved legs, a brass rule along its front, and the cast bracket the arm hinges on."""
    X0, Y0 = 262, 190; p = Px(132, 37)
    o = lambda x, y: (x - X0, y - Y0)
    for lx in (272, 372):                                             # the legs: cast, waisted, on a foot
        p.blk(*o(lx, 206), 12, 16, 'iron', 2); p.r(*o(lx + 3, 208), 6, 12, col('iron', 1)); foot(p, *o(lx - 2, 221), 16)
    p.blk(*o(282, 212), 92, 5, 'iron', 2)                              # the stretcher between them
    p.blk(*o(266, 201), 124, 7, 'iron', 3); p.r(*o(268, 202), 120, 1, col('iron', 5))
    p.r(*o(300, 205), 86, 2, col('brass', 4)); p.r(*o(300, 206), 86, 1, col('brass', 2))
    for k in range(9): p.p(*o(302 + k * 10, 205), col('brass', 1))
    p.blk(*o(264, 192), 32, 12, 'iron', 3, rnd=True)                  # the hinge bracket
    p.r(*o(268, 195), 24, 1, col('iron', 5))
    return p.img(), X0, Y0

def iron_body(ramp):
    """The iron guillotine's frame: a tall cabinet and two posts, enamelled blue-black and lined in brass (work_cut_iron.gd)."""
    X0, Y0 = 306, 92; p = Px(84, 135)
    o = lambda x, y: (x - X0, y - Y0)
    column(p, *o(312, 94), 10, 60, ramp, 3, slot_right=True); column(p, *o(372, 94), 10, 60, ramp, 3, slot_left=True)
    enamel_panel(p, *o(308, 154), 80, 68, ramp, 3)
    p.blk(*o(306, 148), 84, 7, 'steel', 3); p.r(*o(308, 149), 80, 1, col('steel', 5))
    maker_plate(p, 348 - X0, 162 - Y0, 22)
    foot(p, *o(308, 221), 14); foot(p, *o(374, 221), 14)
    return p.img(), X0, Y0

def iron_blade():
    p = Px(50, 20); p.blk(0, 0, 50, 13, 'steel', 3); p.r(1, 1, 48, 1, col('steel', 5))
    for xx in (5, 22, 41): p.rivet(xx, 5, 'iron')
    for x in range(50):
        yb = 13 + int(round(6 * (1 - x / 49))); p.r(x, 13, 1, yb - 13, col('steel', 4)); p.p(x, yb - 1, col('silver', 4)); p.p(x, yb, col('steel', 1))
    return p.img()

def die_body():
    """The die press: a polished steel base, a column and an overhanging arm, lined in brass (work_cut_die.gd)."""
    X0, Y0 = 272, 38; p = Px(116, 189)
    o = lambda x, y: (x - X0, y - Y0)
    column(p, *o(280, 52), 16, 112, 'steel', 3)
    p.blk(*o(278, 38), 98, 18, 'steel', 3); p.r(*o(282, 42), 90, 1, col('brass', 4)); p.r(*o(282, 50), 90, 1, col('brass', 3))
    for xx in (282, 368): p.rivet(*o(xx, 45), 'brass')
    p.blk(*o(318, 54), 26, 6, 'steel', 2)                              # the boss the ram slides in
    enamel_panel(p, *o(274, 164), 110, 58, 'steel', 3)
    p.blk(*o(272, 158), 114, 7, 'steel', 4); p.r(*o(274, 159), 110, 1, col('silver', 4))
    maker_plate(p, 329 - X0, 172 - Y0)
    foot(p, *o(276, 221), 16); foot(p, *o(366, 221), 16)
    return p.img(), X0, Y0

def die_ram():
    """The ram and its die block: steel, with three rule-steel knives under it shaped to a card's outline."""
    p = Px(62, 26); p.blk(0, 0, 62, 20, 'steel', 3); p.r(1, 1, 60, 1, col('steel', 5)); p.r(2, 9, 58, 1, col('brass', 4))
    for k in range(3):
        x = 4 + k * 19; p.r(x, 20, 16, 4, col('steel', 4)); p.r(x, 23, 16, 1, col('silver', 4)); p.r(x, 20, 1, 6, col('steel', 1)); p.r(x + 15, 20, 1, 6, col('steel', 1))
    return p.img()

def treadle():
    """The iron cutter's foot treadle: a cast plate with a raised diamond tread, on a hinge at its back."""
    p = Px(58, 26); p.blk(0, 0, 58, 26, 'iron', 3)
    for yy in range(4, 22, 4):
        for xx in range(4 + (2 if (yy // 4) % 2 else 0), 54, 4): p.p(xx, yy, col('iron', 5)); p.p(xx + 1, yy + 1, col('iron', 1))
    p.r(1, 24, 56, 1, col('iron', 1)); p.r(4, 0, 50, 2, col('steel', 3))
    return p.img()

def web_knife_frame():
    """The paper machine's knife stand: two steel posts over the table, a crosshead with a brass plate, guides for the carriage."""
    X0, Y0 = 274, 96; p = Px(38, 74)
    o = lambda x, y: (x - X0, y - Y0)
    column(p, *o(276, 104), 7, 66, 'steel', 3, slot_right=True); column(p, *o(304, 104), 7, 66, 'steel', 3, slot_left=True)
    p.blk(*o(274, 96), 38, 10, 'steel', 3); p.r(*o(276, 99), 34, 1, col('brass', 4)); p.rivet(*o(277, 101), 'brass'); p.rivet(*o(307, 101), 'brass')
    return p.img(), X0, Y0

def web_knife():
    """The knife carriage: a steel block with its bolts, and under it the blade, ground to a bright edge."""
    p = Px(21, 30); p.blk(0, 0, 21, 17, 'steel', 3); p.r(1, 1, 19, 1, col('steel', 5)); p.r(2, 8, 17, 1, col('brass', 4)); p.rivet(3, 3, 'iron'); p.rivet(16, 3, 'iron'); p.rivet(3, 12, 'iron'); p.rivet(16, 12, 'iron')
    for y in range(17, 30):                                          # the blade: a plate narrowing to its edge
        k = (y - 17) / 12; x0 = 3 + int(round(5 * k)); x1 = 18 - int(round(5 * k))
        p.r(x0, y, x1 - x0, 1, col('steel', 4)); p.p(x0, y, col('steel', 1)); p.p(x1 - 1, y, col('steel', 2))
        if x1 - x0 > 3: p.p(x0 + 1, y, col('silver', 4))
    p.r(8, 29, 5, 1, col('silver', 4))
    return p.img()

def drum_stand():
    """The drying drum's stand: a cast A-frame with an arched opening, on a foot."""
    X0, Y0 = 170, 148; p = Px(52, 78)
    X, Y = p.grid(); X += X0; Y += Y0
    leg = ((X - 196) ** 2 * 0 + 0) == 0
    xl = 189 + (Y - 150) * (176 - 189) / 76; xr = 203 + (Y - 150) * (216 - 203) / 76
    body = (Y >= 150) & (Y < 222) & (X >= xl) & (X < xr)
    hole = ((X - 196) ** 2 / 64 + (Y - 214) ** 2 / 225 <= 1) & (Y < 222)
    p.m(body & ~hole, col('steel', 2)); p.m(body & ~hole & (X < xl + 3), col('steel', 3)); p.m(body & ~hole & (X >= xr - 2), col('steel', 1))
    img = outline(p.img(), PAL, inner=True); q = Px(52, 78); q.a = np.array(img)
    q.blk(2, 73, 48, 5, 'steel', 3); q.r(4, 74, 44, 1, col('steel', 5))
    return q.img(), X0, Y0

def cutters():
    put('treadle', treadle())
    im, x0, y0 = web_knife_frame(); put('web_knife_frame', im, x0, y0); put('web_knife', web_knife())
    im, x0, y0 = drum_stand(); put('drum_stand', im, x0, y0)
    for t, ramp in ((1, 'leaf_dark'), (4, 'cloth_navy'), (5, 'steel')):
        pass
    im, x0, y0 = guil_body('leaf_dark'); put('guil_body', im, x0, y0)
    put('guil_blade', guil_blade())
    im, x0, y0 = shear_body(); put('shear_body', im, x0, y0)
    im, x0, y0 = iron_body('cloth_navy'); put('iron_body', im, x0, y0)
    put('iron_blade', iron_blade())
    im, x0, y0 = die_body(); put('die_body', im, x0, y0)
    put('die_ram', die_ram())

cutters()

# ================================================================ cast pieces: shaded from a mask, lit from the top left, lined in gold
from scipy import ndimage as _nd
def cast(p, mask, ramp, s=2, lit=True):
    """Fill a cast shape: its face, two lit steps along its top and left edges, a shaded step along its foot and right, outlined dark."""
    n = len(PAL.ramp(ramp)) - 1
    m = mask.copy(); inner = _nd.binary_erosion(m); edge = m & ~inner
    p.m(inner, col(ramp, s))
    def sh(dx, dy):
        q = np.zeros_like(m); H, W = m.shape
        q[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]; return q
    up = inner & ~sh(0, 2); left = inner & ~sh(2, 0); down = inner & ~sh(0, -2); right = inner & ~sh(-2, 0)
    p.m(down | right, col(ramp, max(1, s - 1)))
    if lit: p.m(left, col(ramp, min(n, s + 1))); p.m(up, col(ramp, min(n, s + 2)))
    p.m(edge, col(ramp, 0)); p.m(edge & ~sh(0, 1), col(ramp, 1)); p.m(edge & ~sh(1, 0), col(ramp, 1))

def lining(p, mask, inset, ramp='gold'):
    """A thin gold line painted round a cast face, set in from its edge."""
    a = _nd.binary_erosion(mask, iterations=inset); b = _nd.binary_erosion(a); ln = a & ~b
    H, W = mask.shape; lo = np.zeros_like(ln); lo[:-1] |= ln[:-1] & ~a[1:]; lo[:, :-1] |= ln[:, :-1] & ~a[:, 1:]
    p.m(ln, col(ramp, 4)); p.m(lo, col(ramp, 2))

def hpress_frame():
    """The iron hand press: a cast staple of two cheeks under a heavy head with an arched underside, a crown and a brass finial,
    on a plinth; painted dark and lined in gold (work_press_hand.gd)."""
    X0, Y0 = 224, 20; p = Px(96, 208)
    X, Y = p.grid(); X += X0; Y += Y0
    def cheek(cx):
        fl = 6 - np.sqrt(np.clip(36 - (np.clip(Y - 204, -9, 6) - 6) ** 2 * 0 - np.clip(216 - Y, 0, 6) ** 2, 0, 36))       # flared into the plinth
        hw = 7 + np.where(Y > 204, 6 - np.sqrt(np.clip(36 - (Y - 216) ** 2, 0, 36)) * 0 + np.clip((Y - 204) / 12.0, 0, 1) ** 2 * 5, 0)
        return (Y >= 56) & (Y < 218) & (np.abs(X - cx) < hw)
    head = (Y >= 44) & (Y < 66) & (X >= 233) & (X < 311)
    arch = (np.abs(X - 272) < 19) & (Y >= 66 - 7 * np.sqrt(np.clip(1 - ((X - 272) / 19.0) ** 2, 0, 1)))
    fil = np.zeros_like(head)
    for cx, sx in ((254, 1), (290, -1)):                                 # the fillets where the cheeks meet the head
        fil |= ((X - (cx + sx * 7)) * sx >= 0) & ((X - (cx + sx * 7)) * sx < 7) & (Y >= 64) & (Y < 72) & (((X - (cx + sx * 14)) ** 2 + (Y - 72) ** 2) >= 49)
    crown = (Y >= 44 - 11 * np.sqrt(np.clip(1 - ((X - 272) / 22.0) ** 2, 0, 1))) & (Y < 45) & (np.abs(X - 272) < 22)
    staple = (cheek(247) | cheek(297) | head | fil | crown) & ~(arch & (Y >= 58))
    plinth = (Y >= 216) & (Y < 228) & (X >= 226) & (X < 318)
    cast(p, staple, 'iron', 2); cast(p, crown, 'iron', 2)
    for cx in (247, 297): lining(p, cheek(cx) & (Y >= 74) & (Y < 202), 3)
    lining(p, head & ~(arch & (Y >= 58)), 3)
    pm = Px(96, 208); cast(pm, plinth, 'iron', 3); p.a[plinth] = pm.a[plinth]
    p.r(229, 219 - Y0 + 0, 0, 0, col('iron', 0))
    for xx in (230 - X0, 312 - X0): p.rivet(xx, 221 - Y0, 'brass')
    p.r(234 - X0, 216 - Y0, 76, 1, col('iron', 0))
    for cx in (247, 297): p.rivet(cx - X0 - 1, 60 - Y0, 'brass'); p.rivet(cx - X0 - 1, 206 - Y0, 'brass')
    p.ball(272 - X0, 31 - Y0, 5, 'brass', 3); p.r(269 - X0, 34 - Y0, 7, 2, col('brass', 2)); p.r(269 - X0, 34 - Y0, 7, 1, col('brass', 3))
    maker_plate(p, 272 - X0, 48 - Y0, 30)
    return p.img(), X0, Y0

def hpress_nut():
    """The bar's boss on the screw: a cast collar with a brass ring round it."""
    p = Px(28, 12); m = np.zeros((12, 28), bool); m[1:11, 0:28] = True; m[0, 3:25] = True; m[11, 3:25] = True
    cast(p, m, 'iron', 3); p.r(2, 5, 24, 2, col('brass', 3)); p.r(2, 5, 24, 1, col('brass', 4))
    return p.img()

def hpress_platen():
    """The platen: a ribbed iron plate with a bright ground face under it."""
    p = Px(80, 13); m = np.zeros((13, 80), bool); m[0:3, 10:70] = True; m[3:12, :] = True
    cast(p, m, 'iron', 3)
    for xx in (14, 30, 48, 64): p.r(xx, 4, 2, 6, col('iron', 2)); p.p(xx, 4, col('iron', 4))
    p.r(1, 11, 78, 1, col('silver', 3)); p.r(1, 12, 78, 1, col('steel', 1))
    return p.img()

def hpress_rails():
    """The long iron ribs the bed runs out on, on two turned legs, with a brass rule along their face."""
    X0, Y0 = 50, 176; p = Px(262, 52)
    X, Y = p.grid(); X += X0; Y += Y0
    rail = (Y >= 176) & (Y < 184) & (X >= 50) & (X < 312)
    for lx in (62, 200):
        leg = (np.abs(X - lx) <= 3 + 1 * ((Y > 218) | (Y < 188))) & (Y >= 184) & (Y < 226)
        cast(p, leg, 'iron', 2)
        p.r(lx - 4 - X0, 196 - Y0, 9, 2, col('brass', 3)); p.r(lx - 4 - X0, 196 - Y0, 9, 1, col('brass', 4))
    pr = Px(262, 52); cast(pr, rail, 'iron', 3); p.a[rail] = pr.a[rail]
    p.r(54 - X0, 181 - Y0, 254, 1, col('iron', 1))
    for k in range(26): p.p(56 + k * 10 - X0, 180 - Y0, col('brass', 3))
    return p.img(), X0, Y0

def hpress_bed():
    """The bed (the coffin) the type is locked up in: an iron box with a bright rim, run on two wheels."""
    p = Px(110, 14); m = np.zeros((14, 110), bool); m[0:10, :] = True
    cast(p, m, 'iron', 3); p.r(2, 1, 106, 1, col('steel', 4))
    for xx in (5, 103): p.rivet(xx, 4, 'brass')
    for wx in (15, 95): p.ball(wx, 11, 3, 'iron', 4)
    return p.img()

def ink_table():
    """The ink table: an oak cabinet with a panelled door and a slate slab on top."""
    p = Px(46, 80)
    p.blk(1, 6, 44, 74, 'wood', 3)
    p.r(6, 13, 34, 60, col('wood', 2)); p.r(6, 13, 34, 1, col('wood', 1)); p.r(6, 13, 1, 60, col('wood', 1)); p.r(6, 72, 34, 1, col('wood', 4)); p.r(39, 13, 1, 60, col('wood', 4))
    p.r(9, 16, 28, 54, col('wood', 3)); p.r(9, 16, 28, 1, col('wood', 4))
    p.ball(33, 44, 2, 'brass', 3)
    p.blk(0, 0, 46, 7, 'slate', 2); p.r(2, 1, 42, 1, col('slate', 4))
    return p.img()

def hand_press():
    im, x0, y0 = hpress_frame(); put('hpress_frame', im, x0, y0)
    im, x0, y0 = hpress_rails(); put('hpress_rails', im, x0, y0)
    put('hpress_nut', hpress_nut()); put('hpress_platen', hpress_platen()); put('hpress_bed', hpress_bed()); put('ink_table', ink_table())
hand_press()

# ================================================================ the rotary press (work_press_rotary.gd)
def rot_rails():
    X0, Y0 = 70, 184; p = Px(262, 44)
    X, Y = p.grid(); X += X0; Y += Y0
    rail = (Y >= 184) & (Y < 192) & (X >= 70) & (X < 332)
    for lx in (80, 194, 322):
        leg = (np.abs(X - lx) <= 3 + 1 * ((Y > 220) | (Y < 196))) & (Y >= 192) & (Y < 226)
        cast(p, leg, 'steel', 2); p.r(lx - 4 - X0, 204 - Y0, 9, 2, col('brass', 3)); p.r(lx - 4 - X0, 204 - Y0, 9, 1, col('brass', 4))
    pr = Px(262, 44); cast(pr, rail, 'steel', 3); p.a[rail] = pr.a[rail]
    p.r(74 - X0, 189 - Y0, 254, 1, col('steel', 1)); p.r(74 - X0, 186 - Y0, 254, 1, col('brass', 3))
    return p.img(), X0, Y0

def rot_unit():
    """A printing unit's side frame: cast steel with an arched top, lined in gold, bolted at its corners."""
    p = Px(42, 100); X, Y = p.grid()
    m = (X >= 0) & (X < 42) & (Y >= 0) & (Y < 100) & ~(((X < 4) | (X >= 38)) & (Y < 4))
    m &= ~((X < 3) & (Y < 3)); m &= ~((X >= 39) & (Y < 3))
    cast(p, m, 'steel', 2); lining(p, m & (Y < 96), 3)
    for q in ((5, 5), (35, 5), (5, 92), (35, 92)): p.rivet(*q, 'brass')
    return p.img()

def rot_cutter():
    p = Px(20, 76); X, Y = p.grid(); m = (X >= 0) & (X < 20) & (Y >= 0) & (Y < 76)
    cast(p, m, 'steel', 2); lining(p, m, 3)
    for q in ((4, 4), (14, 4), (4, 70), (14, 70)): p.rivet(*q, 'brass')
    return p.img()

def roll_stand():
    """The paper roll's stand: a cast A-frame with an arched opening, on a foot."""
    X0, Y0 = 10, 144; p = Px(50, 84)
    X, Y = p.grid(); X += X0; Y += Y0
    xl = 28 + (Y - 150) * (14 - 28) / 70.0; xr = 41 + (Y - 150) * (55 - 41) / 70.0
    body = (Y >= 146) & (Y < 222) & (X >= xl) & (X < xr) & ~(((X - 34.5) ** 2 + (Y - 146) ** 2 > 49) & (Y < 150))
    hole = ((X - 34.5) ** 2 / 49 + (Y - 222) ** 2 / 400 <= 1)
    cast(p, body & ~hole, 'steel', 2)
    p.blk(12 - X0, 220 - Y0, 46, 6, 'steel', 3); p.r(14 - X0, 221 - Y0, 42, 1, col('steel', 5))
    return p.img(), X0, Y0

def paper_roll():
    """A roll of paper, end on: a cream disc wound in rings, lit from the top left, on a brass core."""
    R_ = 30; W_ = 2 * R_ + 2; p = Px(W_, W_); X, Y = p.grid(); dx, dy = X - W_ / 2, Y - W_ / 2; d = np.sqrt(dx ** 2 + dy ** 2)
    disc = d <= R_
    lit = -(dx + dy) / (np.sqrt(2) * R_)
    p.m(disc, col('ui_paper', 3)); p.m(disc & (lit > 0.35), col('ui_paper', 4)); p.m(disc & (lit < -0.45), col('ui_paper', 2))
    for rr in (24, 18, 12):
        ring = disc & (np.abs(d - rr) < 0.55); p.m(ring & (lit >= -0.2), col('ui_paper', 2)); p.m(ring & (lit < -0.2), col('ui_paper', 1))
    p.m(disc & (d > R_ - 1.2), col('ui_paper', 1)); p.m(disc & (d > R_ - 1.2) & (lit > 0.3), col('ui_paper', 2))
    p.m(d <= 8, col('wood', 2)); p.m(d <= 7, col('wood', 3))
    return outline(p.img(), PAL, color=tuple(col('ui_paper', 0))[:3])

def rotary():
    im, x0, y0 = rot_rails(); put('rot_rails', im, x0, y0)
    im, x0, y0 = roll_stand(); put('roll_stand', im, x0, y0)
    put('rot_unit', rot_unit()); put('rot_cutter', rot_cutter()); put('paper_roll', paper_roll())
rotary()

# ================================================================ the ink mortar, from above (work_stir.gd; replaces pot, paddle, tray, swirl_N, bit_N)
LT = np.array([-0.55, -0.62, 0.56]); LT = LT / np.linalg.norm(LT)
def mortar(R_='stone'):
    """The stone mortar looked down into: a broad rounded rim lit from the top left, its inner wall in shade on the lit side, a pouring
    lip at its right. 164 x 156, middle at (82, 78); the hollow (r 61.5) is left clear."""
    w, h = 164, 156; X, Y = grid(w, h); cx, cy = 82, 78; dx, dy = X - cx, Y - cy; d = np.hypot(dx, dy)
    ux, uy = dx / np.maximum(d, 1), dy / np.maximum(d, 1)
    lipm = (((X - (cx + 72)) / 10.0) ** 2 + ((Y - cy) / 8.0) ** 2 <= 1.0)
    rim = (d <= 74) & (d > 61.5)
    t = np.clip((d - 61.5) / 12.5, 0, 1); a = (t - 0.45) * 2.2; nr = np.clip(a, -1, 1)            # across the rim: rising from the hollow, rounding over, falling away
    nz = np.sqrt(np.clip(1 - nr ** 2, 0.05, 1)); nx, ny = ux * nr, uy * nr
    lit = 0.18 + 0.82 * np.clip((nx * LT[0] + ny * LT[1] + nz * LT[2]) / np.sqrt(nx ** 2 + ny ** 2 + nz ** 2), 0, 1)
    cv = Canvas(w, h, PAL); st = cv.material(R_)
    lx_, ly_ = X - (cx + 72), Y - cy
    lipl = 0.2 + 0.8 * np.clip(-(lx_ * LT[0] * 0.1 + ly_ * LT[1] * 0.12) + 0.55, 0, 1)
    cv._put(lipm & ~(d <= 61.5), st, lipl); cv._put(rim, st, lit)
    groove = lipm & ((((X - (cx + 70)) / 9.0) ** 2 + ((Y - cy) / 2.6) ** 2) <= 1.0) & (d > 60)
    cv._put(groove, st, np.full(lit.shape, 0.12))
    img = cv.render(steps={st: ([0.32, 0.5, 0.72, 0.9], 1)}, min_patch=6)
    img = outline(img, PAL, color=tuple(col(R_, 0))[:3])
    a_ = np.array(img); inner = (d <= 62.5) & (d > 61.5); a_[inner, :3] = col(R_, 0)[:3]; a_[inner, 3] = 255
    a_[d <= 61.5] = 0
    return Image.fromarray(a_, 'RGBA')

def pestle(head='stone', wood='wood_light'):
    """The pestle: a stone club where the hand points, its turned wooden handle running away down and to the right. 64 x 74."""
    w, h = 64, 74; X, Y = grid(w, h); ax, ay = 9.0, 9.0; bx, by = 58.0, 68.0
    L_ = math.hypot(bx - ax, by - ay); ex, ey = (bx - ax) / L_, (by - ay) / L_
    u = (X - ax) * ex + (Y - ay) * ey; v = -(X - ax) * ey + (Y - ay) * ex
    rad = np.where(u < 14, 8.0 - np.clip(u - 4, 0, 10) * 0.38, 3.4 - np.clip(u - 14, 0, 60) * 0.02)
    body = (u >= -8.5) & (u <= L_) & (np.abs(v) <= rad)
    headm = body & (u < 14); headm |= ((X - ax) ** 2 + (Y - ay) ** 2 <= 8.0 ** 2)
    handm = body & ~headm
    cv = Canvas(w, h, PAL); hs = cv.material(head); wd = cv.material(wood)
    nv = np.clip(v / np.maximum(rad, 1), -1, 1); nz = np.sqrt(np.clip(1 - nv ** 2, 0.05, 1))
    nxs, nys = -ey * nv, ex * nv
    lit = 0.2 + 0.8 * np.clip(nxs * LT[0] + nys * LT[1] + nz * LT[2], 0, 1)
    cv._put(handm, wd, lit)
    cv.sphere(headm & ((X - ax) ** 2 + (Y - ay) ** 2 <= 8.0 ** 2), hs, ax, ay, 8.0, 8.0)
    cv._put(headm & ~((X - ax) ** 2 + (Y - ay) ** 2 <= 8.0 ** 2), hs, lit)
    img = cv.render(steps={hs: ([0.35, 0.6, 0.85], 1), wd: ([0.5, 0.86], 1)}, min_patch=3)
    img = outline(img, PAL)
    pp = Px(w, h); pp.a = np.array(img)
    ring = handm & (u >= 14) & (u < 17.5); pp.m(ring, col('brass', 3)); pp.m(ring & (nv < 0.1), col('brass', 4)); pp.m(ring & (nv > 0.6), col('brass', 2))      # a brass ferrule where the handle meets the head
    pp.m(handm & (u > 18) & (u < L_ - 2) & (np.abs(nv + 0.45) < 0.2), col(wood, 4))                                       # the lit line along the handle
    return pp.img()

def tray96():
    """A pine tray of three planks in a raised rim, for the pieces waiting their turn. 116 x 72."""
    c = Px(116, 72); c.blk(0, 0, 116, 72, 'wood_light', 3, rnd=True); c.blk(6, 6, 104, 60, 'wood_light', 2)
    c.r(7, 7, 102, 2, col('wood_light', 1)); c.r(7, 7, 2, 58, col('wood_light', 1))
    for yy in (26, 46): c.r(7, yy, 102, 1, col('wood_light', 1)); c.r(9, yy + 1, 100, 1, col('wood_light', 3))       # the seams between the planks
    for q in ((2, 2), (112, 2), (2, 68), (112, 68)): c.rivet(q[0], q[1], 'brass')
    return c.img()

def swirl96(k):
    """The turning of the liquid: three smooth arms of a slow spiral, a twelfth of a turn apart frame to frame. Tinted when drawn. 124 x 124."""
    c = Px(124, 124); ctr = 62.0
    for arm in range(3):
        n = 90
        for i in range(n):
            f = i / (n - 1); a = arm * math.tau / 3 + k * math.tau / 12 + f * 2.4; r = 14 + f * 40
            wdt = 1 if (f < 0.12 or f > 0.85) else 2
            c.r(int(round(ctr + math.cos(a) * r)), int(round(ctr + math.sin(a) * r)), wdt, wdt, col('foam', 2))
    return c.img()

def berry(k):
    """A piece of pigment, drawn pale so it takes its own colour when tinted: a whole berry, one split open, one crushed to pulp. 18 x 18."""
    X, Y = grid(18, 18); cv = Canvas(18, 18, PAL); nt = cv.material('neutral')
    if k == 0:
        m = (X - 9) ** 2 + (Y - 10) ** 2 <= 6.5 ** 2; cv.sphere(m, nt, 9, 10, 6.5, 6.5)
        img = outline(cv.render(steps={nt: ([0.4, 0.62, 0.82], 4)}, min_patch=3), PAL, color=tuple(col('neutral', 2))[:3]); pp = Px(18, 18); pp.a = np.array(img)
        pp.p(6, 7, col('neutral', 7)); pp.p(7, 7, col('neutral', 7)); pp.p(6, 8, col('neutral', 7))
        pp.r(8, 2, 2, 2, col('leaf', 3)); pp.p(9, 2, col('leaf', 5)); pp.p(10, 3, col('leaf', 4))
        return pp.img()
    if k == 1:
        a = (X - 6.5) ** 2 + (Y - 9) ** 2 <= 5 ** 2; b = (X - 12.5) ** 2 + (Y - 11) ** 2 <= 4 ** 2
        cv.sphere(a, nt, 6.5, 9, 5, 5); cv.sphere(b & ~a, nt, 12.5, 11, 4, 4)
        img = outline(cv.render(steps={nt: ([0.4, 0.62, 0.82], 4)}, min_patch=3), PAL, color=tuple(col('neutral', 2))[:3]); pp = Px(18, 18); pp.a = np.array(img)
        fl = (X - 7.5) ** 2 / 9 + (Y - 9) ** 2 / 6 <= 1; pp.m(fl & a, col('neutral', 7)); pp.m(fl & a & (X > 8.5), col('neutral', 6))     # the pale inside, where it split
        return pp.img()
    th = np.arctan2(Y - 9, X - 9); rr = 5.2 + 1.6 * np.sin(th * 3 + 0.7) + 0.8 * np.sin(th * 5 + 2.0)
    m = np.hypot(X - 9, Y - 9) <= rr; cv.fill(m, nt, 0.55); cv.add(m & (np.hypot(X - 8, Y - 8) <= rr - 2.2), 0.2)
    cv.add(m & ~_nd.binary_erosion(m) & ((X - 9) + (Y - 9) > 1), -0.25)
    img = outline(cv.render(steps={nt: ([0.4, 0.62, 0.82], 4)}, min_patch=3), PAL, color=tuple(col('neutral', 2))[:3]); pp = Px(18, 18); pp.a = np.array(img)
    for q in ((7, 7), (11, 10), (8, 11)): pp.p(q[0], q[1], col('neutral', 3))                    # a few seeds in the pulp
    return pp.img()

def stir_set():
    put('pot', mortar()); put('paddle', pestle()); put('tray', tray96())
    for t, (stone, wood) in ((2, ('stone_warm', 'wood')), (3, ('slate', 'wood')), (4, ('basalt', 'wood_dark')), (5, ('brass', 'wood_dark'))):
        put('pot@%d' % t, mortar(stone)); put('paddle@%d' % t, pestle(stone, wood))
    for k in range(4): put('swirl_%d' % k, swirl96(k))
    for k in range(3): put('bit_%d' % k, berry(k))
stir_set()

# ================================================================ the glass muller, from above (work_stir_muller.gd)
def muller_top():
    """A heavy glass muller looked down on: a broad foot (the paste shows through it), the bell rising to a round knob. 36 x 36."""
    W_ = 36; X, Y = grid(W_, W_); c = 18.0; d = np.hypot(X - c, Y - c); ux, uy = (X - c) / np.maximum(d, 1), (Y - c) / np.maximum(d, 1)
    p = Px(W_, W_); face = -(ux * 0.67 + uy * 0.74)
    foot = d <= 16.5; p.m(foot, col('ice', 3)); p.a[foot, 3] = 110                          # the foot, clear: what is under it shows
    ring = foot & (d > 13.5); p.m(ring, col('ice', 3)); p.m(ring & (face > 0.3), col('ice', 4)); p.m(ring & (face < -0.4), col('ice', 2))
    p.m(ring & (face > 0.8) & (d > 14.5) & (d < 15.6), col('foam', 1))
    p.m(foot & (d > 16), col('ice', 0))
    bell = np.hypot(X - c + 1, Y - c + 1) <= 9.5; p.m(bell, col('ice', 2)); p.a[bell, 3] = 200
    kd = np.hypot(X - c + 1.5, Y - c + 1.5); knob = kd <= 6.5
    cv = Canvas(W_, W_, PAL); ic = cv.material('ice'); cv.sphere(knob, ic, c - 1.5, c - 1.5, 6.5, 6.5)
    kn = np.array(cv.render(steps={ic: ([0.45, 0.7, 0.88], 1)}, min_patch=3))
    p.a[knob] = kn[knob]; p.m(knob & (kd > 5.8), col('ice', 1))
    p.m(bell & ~knob & (np.hypot(X - c + 1, Y - c + 1) > 8.8), col('ice', 1))
    p.r(13, 13, 2, 2, col('foam', 2)); p.p(15, 12, col('foam', 1))
    return p.img()
put('muller_top', muller_top())

# ================================================================ the crimping iron (work_crimp.gd)
def handle_on(pp, ax, ay, bx, by, r0, r1, wood='wood_light', cap='brass'):
    """A turned wooden handle from (ax, ay) to (bx, by), radius r0 tapering to r1, lit along its top-left side, a brass cap on its end."""
    h, w = pp.a.shape[:2]; X, Y = grid(w, h); L_ = math.hypot(bx - ax, by - ay); ex, ey = (bx - ax) / L_, (by - ay) / L_
    u = (X - ax) * ex + (Y - ay) * ey; v = -(X - ax) * ey + (Y - ay) * ex; rad = r0 + (r1 - r0) * np.clip(u / L_, 0, 1)
    m = (u >= 0) & (u <= L_) & (np.abs(v) <= rad); nv = np.clip(v / np.maximum(rad, 0.5), -1, 1)
    cv = Canvas(w, h, PAL); wd = cv.material(wood); nz = np.sqrt(np.clip(1 - nv ** 2, 0.05, 1))
    lit = 0.2 + 0.8 * np.clip(-ey * nv * LT[0] + ex * nv * LT[1] + nz * LT[2], 0, 1); cv._put(m, wd, lit)
    img = np.array(outline(cv.render(steps={wd: ([0.5, 0.86], 1)}, min_patch=3), PAL)); keep = img[..., 3] > 0
    pp.a[keep] = img[keep]
    pp.m(m & (u > 3) & (u < L_ - 4) & (np.abs(nv + 0.45) < 0.22), col(wood, len(PAL.ramp(wood)) - 1))
    capm = m & (u > L_ - 3); pp.m(capm, col(cap, 3)); pp.m(capm & (nv < 0), col(cap, 4))
    return u, nv, m

def crimper96(hot):
    """The crimping iron from above: a forged head with a toothed jaw along its foot (glowing when hot), a brass ferrule, and a turned
    pine handle running away to the lower right. 40 x 58, the jaw at its top left as before."""
    pp = Px(40, 58); u, nv, m = handle_on(pp, 14, 16, 33, 51, 3.2, 2.6)
    fer = m & (u < 5); pp.m(fer, col('brass', 3)); pp.m(fer & (nv < -0.2), col('brass', 4)); pp.m(fer & (nv > 0.6), col('brass', 2))
    X, Y = grid(40, 58)
    head = (X >= 1) & (X < 22) & (Y >= 1) & (Y < 14) & ~(((X < 3) | (X >= 20)) & ((Y < 3) | (Y >= 12)))
    p2 = Px(40, 58); cast(p2, head, 'iron', 3); pp.a[head] = p2.a[head]
    pp.r(4, 6, 14, 1, col('iron', 1)); pp.r(4, 7, 14, 1, col('iron', 4))                    # the seam between the two halves of the jaw
    pp.rivet(3, 3, 'brass'); pp.rivet(17, 3, 'brass')
    c0 = col('fire', 4) if hot else col('ember', 2); c1 = col('fire', 2) if hot else col('ember', 0)
    pp.r(3, 11, 17, 1, c1)                                                                  # the jaw's hot face, and its teeth below it
    for x in range(3, 20, 3): pp.r(x, 12, 2, 1, c0); pp.p(x, 13, c1); pp.p(x + 1, 13, c1)
    pp.r(10, 14, 4, 2, col('iron', 2)); pp.r(10, 14, 1, 2, col('iron', 4))                 # the shank into the ferrule
    return pp.img()
put('crimper_0', crimper96(False)); put('crimper_1', crimper96(True))

# ================================================================ the forge: anvil and hammer (work_forge.gd)
def anvil96():
    """The anvil on its stump, its face seen a little from above: a polished face, the horn a cone to the left, the heel with its hardy and
    pritchel holes to the right, a waisted cast body on broad feet, an oak stump bound with an iron hoop. Fills x 0..350, y 128..227."""
    X0, Y0 = 0, 128; W_, H_ = 350, 99; p = Px(W_, H_); X, Y = p.grid(); X += X0; Y += Y0
    # the stump
    stump = (X >= 130) & (X < 262) & (Y >= 210) & (Y < 227)
    cast(p, stump, 'bark', 3)
    for k in range(9): xx = 136 + k * 15 + (k % 3) * 2; p.r(xx - X0, 213 - Y0, 1, 12, col('bark', 2)); p.r(xx + 1 - X0, 213 - Y0, 1, 12, col('bark', 4))
    p.r(131 - X0, 217 - Y0, 130, 4, col('iron', 2)); p.r(131 - X0, 217 - Y0, 130, 1, col('iron', 4)); p.r(131 - X0, 220 - Y0, 130, 1, col('iron', 1))
    for xx in (140, 252): p.rivet(xx - X0, 218 - Y0, 'iron')
    # the body: waisted, on broad feet
    t = np.clip((Y - 184) / 28.0, 0, 1); half = 92 - 56 * np.sin(np.clip(t, 0, 1) * math.pi) ** 0.8 * 0.62 - 0 * t
    half = np.where(Y < 200, 40 + 50 * (1 - np.clip((Y - 186) / 14.0, 0, 1)) ** 2, 40 + 48 * np.clip((Y - 200) / 12.0, 0, 1) ** 2)
    body = (Y >= 184) & (Y < 212) & (np.abs(X - 196) <= half)
    cast(p, body, 'iron', 2)
    p.r(108 - X0, 209 - Y0, 176, 2, col('iron', 1))
    # the horn: a cone toward the left, lit along its top
    hx0, hx1 = 4.0, 50.0; f = np.clip((X - hx0) / (hx1 - hx0), 0, 1); cyh = 158 - 6 * f; rh = 1.5 + 18.5 * f ** 1.25
    horn = (X >= hx0) & (X < 52) & (np.abs(Y - cyh) <= rh)
    cv = Canvas(W_, H_, PAL); ir = cv.material('iron')
    nv = np.clip((Y - cyh) / np.maximum(rh, 0.5), -1, 1); nz = np.sqrt(np.clip(1 - nv ** 2, 0.05, 1))
    lit = 0.2 + 0.8 * np.clip(nv * LT[1] + nz * LT[2] - 0.1 * LT[0], 0, 1); cv._put(horn, ir, lit)
    face_top = (X >= 48) & (X < 346) & (Y >= 132) & (Y < 174); side = (X >= 48) & (X < 346) & (Y >= 174) & (Y < 186)
    img = np.array(outline(cv.render(steps={ir: ([0.42, 0.66, 0.86], 1)}, min_patch=4), PAL)); k_ = img[..., 3] > 0; p.a[k_] = img[k_]
    # the face and its side
    pf = Px(W_, H_); cast(pf, face_top | side, 'iron', 4); p.a[face_top | side] = pf.a[face_top | side]
    p.m(side & (Y > 174), col('iron', 2)); p.m(side & (Y == 174.5), col('iron', 3)); p.m((X >= 48) & (X < 346) & (Y == 185.5), col('iron', 0))
    p.m(side & ((X < 49) | (X >= 345)), col('iron', 0))
    for (wx0, wx1, wy) in ((70, 210, 142), (96, 318, 147), (60, 290, 153), (120, 300, 159), (84, 240, 164)):      # polished bright in long strokes where the work is done
        p.r(wx0 - X0, wy - Y0, wx1 - wx0, 1, col('iron', 5))
    p.m(face_top & (Y >= 170) & (Y < 173) & (X > 50) & (X < 344), col('iron', 3))             # the near edge, rounded over
    p.m(face_top & (Y >= 133) & (Y < 135) & (X > 50) & (X < 344), col('iron', 5))
    for (hx, hy, hw) in ((316, 141, 9), (332, 143, 6)):                                       # the hardy hole and the pritchel hole
        p.r(hx - X0, hy - Y0, hw, hw, col('iron', 1)); p.r(hx + 1 - X0, hy + 1 - Y0, hw - 2, hw - 2, col('ink', 0)); p.r(hx - X0, hy + hw - 1 - Y0, hw, 1, col('iron', 5))
    p.m(horn & (np.abs(X - 49.5) < 1) & (Y > 134) & (Y < 184), col('iron', 1))                # where the horn meets the face
    return p.img(), X0, Y0

def hammer96():
    """The smith's hammer: a forged head with chamfered corners and a bright face, on a hickory handle with a leather wrap. 75 x 40;
    the face's middle at (12, 39)."""
    p = Px(75, 40)
    u, nv, m = handle_on(p, 18, 28, 70, 5, 2.4, 2.0, 'wood_light', 'wood_light')
    wrap = m & (u > 36) & (u < 48); p.m(wrap, col('leather', 2)); p.m(wrap & (nv < -0.1), col('leather', 3))
    for uu in (39.5, 43.5, 47.5): p.m(m & (np.abs(u - uu) < 0.6), col('leather', 1))
    X, Y = grid(75, 40)
    head = (X >= 0) & (X < 24) & (Y >= 21) & (Y < 40) & ~(((X < 2) | (X >= 22)) & ((Y < 23) | (Y >= 38)))
    ph = Px(75, 40); cast(ph, head, 'iron', 3); p.a[head] = ph.a[head]
    p.r(9, 22, 6, 13, col('iron', 2)); p.r(9, 22, 1, 13, col('iron', 4)); p.r(14, 22, 1, 13, col('iron', 1))    # the eye band
    p.r(1, 35, 22, 4, col('iron', 4)); p.r(2, 35, 20, 1, col('iron', 5)); p.r(1, 39, 22, 1, col('iron', 0)); p.r(1, 38, 22, 1, col('silver', 3))      # the face, polished
    return p.img()

def tongs_jaw():
    return None

im, x0, y0 = anvil96(); put('anvil96', im, x0, y0); put('hammer96', hammer96())

# ================================================================ the forge: leather, crossbow, whetstone (work_forge.gd)
from matplotlib.path import Path as _MPath
def poly_mask(w, h, pts, x0=0, y0=0):
    X, Y = grid(w, h); q = np.stack([(X + x0).ravel(), (Y + y0).ravel()], 1)
    return _MPath(pts).contains_points(q).reshape(h, w)

def leather_sheet(pts, seed, name):
    """A piece of tanned leather in the shape pts (bench units): its grain side in soft broad tones, a rolled lit edge along its top and
    left, a shaded one along its foot and right, outlined dark."""
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; X0, Y0 = int(min(xs)) - 2, int(min(ys)) - 2; W_, H_ = int(max(xs)) - X0 + 3, int(max(ys)) - Y0 + 3
    m = poly_mask(W_, H_, pts, X0, Y0)
    d = _nd.distance_transform_edt(m); hgt = np.sqrt(np.clip(d / 7.0, 0, 1))            # soft leather: its edges roll over, its middle lies flat
    cv = Canvas(W_, H_, PAL); lm = cv.material('leather'); cv.height(m, lm, hgt * 6.0, strength=1.6, amb=0.35)
    a_ = np.array(outline(cv.render(steps={lm: ([0.5, 0.7, 0.9], 1)}, min_patch=8), PAL, color=tuple(col('leather', 0))[:3]))
    return Image.fromarray(a_, 'RGBA'), X0, Y0

def leathers():
    hide = [(96, 44), (150, 36), (250, 40), (300, 52), (306, 120), (298, 210), (240, 230), (150, 226), (94, 214), (86, 130)]
    im, x0, y0 = leather_sheet(hide, 3, 'hide96'); put('hide96', im, x0, y0)
    pats = {"body": [[10, 8], [36, 0], [50, 24], [64, 0], [90, 8], [87, 24], [80, 34], [86, 40], [88, 100], [12, 100], [14, 40], [20, 34], [13, 24]],
        "head": [[10, 70], [12, 52], [20, 34], [33, 20], [50, 14], [67, 20], [80, 34], [88, 52], [90, 70], [100, 78], [96, 86], [8, 86], [4, 78]],
        "hands": [[28, 100], [72, 100], [76, 52], [80, 30], [76, 25], [71, 28], [69, 46], [67, 16], [62, 12], [57, 15], [56, 44], [54, 8], [49, 4], [44, 7], [44, 44], [42, 15], [37, 11], [33, 14], [34, 52], [24, 40], [16, 44], [16, 52], [27, 66]],
        "feet": [[28, 0], [62, 0], [62, 56], [72, 66], [92, 74], [100, 86], [98, 96], [24, 96], [20, 88], [24, 60]]}
    for k, pl in pats.items():
        pts = [(126 + a * 1.4, 64 + b * 1.4) for a, b in pl]
        im, x0, y0 = leather_sheet(pts, 11, 'lpiece_' + k); put('lpiece_' + k, im, x0, y0)
leathers()

def wood_piece(m, ramp='wood_dark', s=3, grain_seed=5, grain_dir=(1.0, -0.12)):
    """A carved wooden piece from a mask: cast-shaded, with long grain lines running along it (never dots)."""
    H_, W_ = m.shape; p = Px(W_, H_); cast(p, m, ramp, s)
    X, Y = grid(W_, H_); inner = _nd.binary_erosion(m, iterations=3)
    v = (Y - X * grain_dir[1]) ; band = np.sin(v * 0.55 + 2.0 * smooth_noise(W_, H_, 40, grain_seed))
    p.m(inner & (band > 0.93), col(ramp, max(1, s - 1)))
    return p

def xstock_side(top, bot, front, butt_bot, name):
    """The crossbow's stock from the side: a slim tiller, a lock housing under it, and the butt sweeping down to a rounded heel with an
    iron butt plate. Only the part below the stock's top line is drawn; the top itself is worked in code."""
    X0, Y0 = 26, top - 2; W_, H_ = front - X0 + 2, butt_bot - Y0 + 3
    X, Y = grid(W_, H_); X += X0; Y += Y0
    ytop = np.where(X >= 112, top, top + 12 * ((112 - np.clip(X, 30, 112)) / 82.0) ** 1.6)
    f = np.clip((150 - X) / 90.0, 0, 1); ybot = bot + (butt_bot - bot) * (3 * f ** 2 - 2 * f ** 3)
    m = (X >= 31) & (X < front) & (Y >= ytop) & (Y < ybot)
    m &= ~((X < 35) & (((X - 35) ** 2 / 16 + ((Y - (ytop + ybot) / 2) / ((ybot - ytop) / 2 + 0.01)) ** 2) > 1))
    p = wood_piece(m, 'wood_dark', 3)
    plate = m & (X < 37); p.m(plate, col('iron', 2)); p.m(plate & (X < 33), col('iron', 1)); p.m(plate & (np.abs(X - 34.5) < 0.6), col('iron', 3))
    p.m(m & (np.abs(Y - (top + 5)) < 0.6) & (X > 150) & (X < front - 4), col('wood_dark', 4))       # the lit edge of the bolt's rail
    return p.img(), X0, Y0

def plane96():
    """A wooden smoothing plane from the side: its body, the iron bedded at a slant under a brass cap, the tote behind and a knob in front.
    48 x 28; the sole along its foot."""
    p = Px(48, 28); X, Y = grid(48, 28)
    body = (X >= 2) & (X < 46) & (Y >= 14) & (Y < 27) & ~((X < 4) & (Y < 16)) & ~((X >= 44) & (Y < 16))
    pb = wood_piece(body, 'wood_light', 3); p.a[body] = pb.a[body]
    p.r(2, 25, 44, 2, col('wood_light', 1)); p.r(2, 27, 44, 1, col('wood_light', 0))
    tote = poly_mask(48, 28, [(5, 15), (13, 15), (12, 6), (9, 2), (4, 3), (6, 8)])
    pt = wood_piece(tote, 'wood_dark', 3); p.a[tote] = pt.a[tote]
    p.m(tote & poly_mask(48, 28, [(7, 12), (10, 12), (9, 7), (7, 6)]), col('wood_dark', 1))
    blade = poly_mask(48, 28, [(22, 26), (25, 26), (31, 9), (28, 8)]); p.m(blade, col('steel', 3)); p.m(blade & (X < 26), col('steel', 4))
    cap = poly_mask(48, 28, [(25, 18), (31, 18), (33, 9), (29, 8)]); p.m(cap, col('brass', 3)); p.m(cap & (X < 28.5), col('brass', 4))
    p.ball(39, 11, 3.5, 'wood_dark', 3)
    return outline(p.img(), PAL)

def xstock_top():
    """The crossbow seen from above: the stock rounded across its width, the broad butt, the groove the bolt runs in."""
    X0, Y0 = 32, 137; W_, H_ = 336 - X0, 26; X, Y = grid(W_, H_); X += X0; Y += Y0
    hw = np.where(X < 120, 11 - (X - 34) * (4.0 / 86), np.where(X < 140, 7 - (X - 120) * (1.0 / 20), 6))
    m = (X >= 34) & (X < 334) & (np.abs(Y - 150) <= hw) & ~((X < 37) & (np.abs(Y - 150) > hw - 2))
    cv = Canvas(W_, H_, PAL); wd = cv.material('wood_dark'); nv = np.clip((Y - 150) / np.maximum(hw, 1), -1, 1)
    nz = np.sqrt(np.clip(1 - nv ** 2, 0.05, 1)); lit = 0.2 + 0.8 * np.clip(nv * LT[1] + nz * LT[2], 0, 1); cv._put(m, wd, lit)
    p = Px(W_, H_); p.a = np.array(outline(cv.render(steps={wd: ([0.45, 0.8], 2)}, min_patch=5), PAL))
    groove = (X >= 140) & (X < 334) & (np.abs(Y - 149.5) < 1); p.m(groove, col('wood_dark', 0)); p.m((X >= 140) & (X < 334) & (np.abs(Y - 151) < 0.6), col('wood_dark', 4))
    return p.img(), X0, Y0

def whetstone():
    p = Px(26, 10); X, Y = grid(26, 10); m = (X >= 0) & (X < 26) & (Y >= 1) & (Y < 10) & ~(((X < 2) | (X >= 24)) & ((Y < 3) | (Y >= 8)))
    cast(p, m, 'slate', 3); p.r(3, 3, 20, 1, col('slate', 5)); p.r(2, 8, 22, 1, col('slate', 1))
    return p.img()

im, x0, y0 = xstock_side(120, 146, 346, 174, 'xstock_side'); put('xstock_side', im, x0, y0)
im, x0, y0 = xstock_side(110, 138, 334, 178, 'xstock_lock'); put('xstock_lock', im, x0, y0)
im, x0, y0 = xstock_top(); put('xstock_top', im, x0, y0)
put('plane96', plane96()); put('whetstone', whetstone())

# ================================================================ the bench vise (work_forge.gd, the tool bench)
def vise96():
    """A bench vise from the side: two cast jaws faced with ridged steel, the body waisted down to a broad foot, the screw and its T-bar
    handle out to the right. The haft stands between the jaws at x 150."""
    X0, Y0 = 112, 174; W_, H_ = 84, 53; p = Px(W_, H_); X, Y = grid(W_, H_); X += X0; Y += Y0
    jaws = (Y >= 178) & (Y < 191) & (np.abs(X - 150) <= 30) & (np.abs(X - 150) >= 7)
    half = 22 - 8 * np.sin(np.clip((Y - 191) / 30.0, 0, 1) * math.pi) ** 1.0
    body = (Y >= 190) & (Y < 222) & (np.abs(X - 150) <= half)
    foot = (Y >= 221) & (Y < 227) & (np.abs(X - 150) <= 28)
    cast(p, body, 'iron', 2); cast(p, foot, 'iron', 3); pj = Px(W_, H_); cast(pj, jaws, 'iron', 3); p.a[jaws] = pj.a[jaws]
    for sx in (-1, 1):                                                                       # the steel jaw plates and their ridges
        x0 = 150 + sx * 7 - (3 if sx > 0 else 0) if False else (143 - 3 if sx < 0 else 157)
        p.r(x0 - X0, 178 - Y0, 3, 12, col('steel', 3)); p.r(x0 - X0, 178 - Y0, 3, 1, col('steel', 5))
        for yy in range(181, 190, 3): p.r(x0 - X0, yy - Y0, 3, 1, col('steel', 1))
    for xx in (124, 172): p.rivet(xx - X0, 183 - Y0, 'iron')
    p.r(172 - X0, 196 - Y0, 18, 5, col('steel', 3)); p.r(172 - X0, 196 - Y0, 18, 1, col('steel', 5)); p.r(172 - X0, 200 - Y0, 18, 1, col('steel', 1))      # the screw
    for k in range(4): p.r(174 + k * 4 - X0, 196 - Y0, 1, 5, col('steel', 2))
    p.r(189 - X0, 186 - Y0, 4, 26, col('steel', 3)); p.r(189 - X0, 186 - Y0, 1, 26, col('steel', 5)); p.r(192 - X0, 186 - Y0, 1, 26, col('steel', 1))      # the T-bar
    p.ball(191 - X0, 186 - Y0, 3, 'steel', 4); p.ball(191 - X0, 212 - Y0, 3, 'steel', 3)
    return outline(p.img(), PAL), X0, Y0
im, x0, y0 = vise96(); put('vise96', im, x0, y0)

# ================================================================ the ingot mould, from above (work_smelt.gd)
def ingot_mould():
    """A cast-iron ingot mould from above, 96 x 32: a heavy block, its cavity tapering down to a narrower floor, the walls of the cavity lit
    on the far (lower right) side and in shade on the near (upper left), two lugs to lift it by."""
    p = Px(96, 32); X, Y = grid(96, 32)
    blk = (X >= 0) & (X < 96) & (Y >= 0) & (Y < 32) & ~(((X < 2) | (X >= 94)) & ((Y < 2) | (Y >= 30)))
    cast(p, blk, 'iron', 3)
    cav = (X >= 5) & (X < 91) & (Y >= 5) & (Y < 27); flo = (X >= 8) & (X < 88) & (Y >= 8) & (Y < 24)
    p.m(cav, col('iron', 1)); p.m(cav & ~flo & ((X > 88) | (Y > 24)), col('iron', 3)); p.m(cav & ~flo & ((X < 8) | (Y < 8)), col('iron', 0))
    p.m(flo, col('iron', 1)); p.m(flo & (Y < 9), col('ink', 0))
    for q in ((2, 14), (92, 14)): p.r(q[0], q[1], 2, 4, col('iron', 4))
    return p.img()
put('ingot_mould', ingot_mould())

# ================================================================ the alchemist's jug (replaces bench.png's jug_N: same names, size and foot)
JUG_N = 13
def _profile(ly):
    """The jug's radius at height ly (0 at its foot, up is negative): a round belly, a narrow neck, a flared lip."""
    ys = np.array([0, -2, -6, -12, -20, -27, -33, -38, -42, -45, -47, -48.5])
    rs = np.array([18, 19.5, 21.5, 23.5, 24.5, 23.5, 20.5, 15.5, 11.5, 11.5, 12.8, 12.8])
    return np.interp(-ly, -ys, rs, left=0, right=0)

def jug96(deg, band_only=False):
    W_ = 124; PX_, PY_ = 76.0, 76.0; th = math.radians(deg); ct, st = math.cos(th), math.sin(th); CX = -20.0
    X, Y = np.meshgrid(np.arange(W_) + 0.5, np.arange(W_) + 0.5); dx, dy = X - PX_, Y - PY_
    lx = dx * ct + dy * st; ly = -dx * st + dy * ct
    r = _profile(ly); body = (ly <= 0) & (ly >= -48.5) & (np.abs(lx - CX) <= r)
    from matplotlib.path import Path
    def inpoly(pts): return Path(pts).contains_points(np.stack([lx.ravel(), ly.ravel()], 1)).reshape(lx.shape)
    spout = inpoly([(-10, -48.5), (2, -51.5), (6, -50), (1, -46), (-9, -44)])
    # the handle: a round loop of clay from the shoulder out and down to the belly
    t = np.linspace(0, 1, 60); hx = -40 - 13 * np.sin(t * math.pi); hy = -38 + 28 * t
    hand = np.zeros_like(body); hole = np.zeros_like(body)
    for x0, y0 in zip(hx, hy): d = (lx - x0) ** 2 + (ly - y0) ** 2; hand |= d <= 2.8 ** 2
    hand &= ~body
    band = body & (ly >= -31) & (ly <= -21)
    # light it as a round pot: across its width, and along its height by the slope of its side
    nxl = np.clip((lx - CX) / np.maximum(r, 1), -1, 1); nyl = np.clip((ly + 24) / 30.0, -1, 1) * 0.7      # lit as a round pot
    nzl = np.sqrt(np.clip(1 - nxl ** 2 - nyl ** 2 * 0.5, 0.05, 1))
    nsx = nxl * ct - nyl * st; nsy = nxl * st + nyl * ct
    L = np.array([-0.55, -0.70, 0.46]); L /= np.linalg.norm(L)
    nrm = np.sqrt(nsx ** 2 + nsy ** 2 + nzl ** 2)
    lit = 0.15 + 0.85 * np.clip((nsx * L[0] + nsy * L[1] + nzl * L[2]) / nrm, 0, 1)
    cuts = np.digitize(lit, [0.40, 0.62, 0.86])
    if band_only:
        c = Px(W_, W_); m = band & {'all': cuts >= 0, 'hi': cuts >= 2, 'lo': cuts == 0}[band_only]
        c.m(m, (255, 255, 255)); return c.img()
    cv = Canvas(W_, W_, PAL); gz = cv.material('fur_cream')
    ht = np.zeros_like(body)
    for x0, y0 in zip(hx, hy): ht |= ((lx - x0) ** 2 + (ly - y0) ** 2 <= 1.3 ** 2)
    hl = np.where(ht, 0.75, 0.5) - 0.12 * (ly > -20)
    cv._put(hand, gz, hl); cv._put(body | spout, gz, lit)
    cv._put(spout & (ly <= -47), gz, np.full(lit.shape, 0.8)); cv._put(body & (ly < -46.5), gz, np.full(lit.shape, 0.92))
    img = cv.render(steps={gz: ([0.40, 0.62, 0.86], 1)}, min_patch=4)
    c = Px(W_, W_); c.a = np.array(img)
    gl = body & ((lx - (CX - 10)) ** 2 / 6 + (ly + 18) ** 2 / 20 <= 1) & (cuts >= 2)      # a glint on the glaze, toward the light
    if deg <= 45: c.m(gl, col('fur_cream', 4))
    return outline(c.img(), PAL, color=tuple(col('stone_warm', 0))[:3])

def jugs():
    for k in range(JUG_N):
        put('jug_%d' % k, jug96(k * 7.5))
        for z, nm in (('all', 'jugband'), ('hi', 'jugbandhi'), ('lo', 'jugbandlo')): put('%s_%d' % (nm, k), jug96(k * 7.5, z))
jugs()

# ================================================================ pack them into one atlas
def pack():
    names = sorted(S, key=lambda n: (-S[n][0].height, n)); W = 1024; x = y = rh = 0; meta = {}
    for n in names:
        im = S[n][0]
        if x + im.width + 1 > W: x = 0; y += rh + 1; rh = 0
        meta[n] = [x, y, im.width, im.height, S[n][1], S[n][2]]; x += im.width + 1; rh = max(rh, im.height)
    atlas = Image.new('RGBA', (W, y + rh), (0, 0, 0, 0))
    for n in names: atlas.paste(S[n][0], tuple(meta[n][:2]))
    atlas.save(P('assets/ui/bench2.png')); json.dump(meta, open(P('data/bench2.json'), 'w'), separators=(',', ':'))
    return atlas

if __name__ == '__main__':
    atlas = pack()
    big = atlas.resize((atlas.width * 3, atlas.height * 3), Image.NEAREST); sh = Image.new('RGBA', big.size, (70, 60, 74, 255)); sh.alpha_composite(big)
    sh.convert('RGB').save(os.path.join(PREVIEW, 'bench2.png')); print(len(S), 'pieces', atlas.size)
