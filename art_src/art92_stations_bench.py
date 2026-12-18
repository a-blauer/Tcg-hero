# 0.92.0: the benches where a station is worked by hand, redrawn to the art guide with the shared kit (art92_common / artkit):
# every tool, vessel and surface of the station minigames, in the master palette, lit from the top left, outlined in a dark step of
# each part's own colour, with no grain, speckle or dither. Writes the whole of assets/ui/bench.png and data/bench.json (the stations
# task owns both: no other helper paints in them), so it can be re-run on a merged tree. Every piece keeps the name and size the game
# draws it by; pieces no bench draws any more (a model's tool for a bench that model no longer uses) are left out.
#   python3 art92_stations_bench.py            writes the atlas, and 4x sheets of every piece to $PREVIEW (default /tmp/peek_artdir/sheets)
import math, json
import numpy as np
from PIL import Image
from art92_common import *

S = {}                                                                   # name -> PIL image, the size the game draws it
def put(name, im): S[name] = im

def col(r, s): return PAL.col(r, s)
def img_new(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def px(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((int(x), int(y)), tuple(c[:3]) + (255,))
def rect(im, x, y, w, h, c):
    """A filled rectangle of one palette colour (clipped)."""
    a = np.array(im); x0, y0 = max(0, int(x)), max(0, int(y)); x1, y1 = min(im.width, int(x + w)), min(im.height, int(y + h))
    if x1 > x0 and y1 > y0: a[y0:y1, x0:x1, :3] = c[:3]; a[y0:y1, x0:x1, 3] = 255
    return Image.fromarray(a, 'RGBA')
class Px:
    """Hand-drawn pixel art on a numpy RGBA array: flat fills of palette steps, the way the game's own code draws its machines
    (work_game.gd blk, cylv, ballm ...), so a piece in the atlas and a part drawn in code look like one thing."""
    def __init__(self, w, h): self.w, self.h = w, h; self.a = np.zeros((h, w, 4), np.uint8)
    def r(self, x, y, w, h, c):
        x0, y0 = max(0, int(round(x))), max(0, int(round(y))); x1, y1 = min(self.w, int(round(x + w))), min(self.h, int(round(y + h)))
        if x1 > x0 and y1 > y0: self.a[y0:y1, x0:x1, :3] = c[:3]; self.a[y0:y1, x0:x1, 3] = 255
    def p(self, x, y, c):
        if 0 <= int(x) < self.w and 0 <= int(y) < self.h: self.a[int(y), int(x), :3] = c[:3]; self.a[int(y), int(x), 3] = 255
    def m(self, mask, c): self.a[mask, :3] = c[:3]; self.a[mask, 3] = 255
    def clear(self, mask): self.a[mask] = 0
    def img(self): return Image.fromarray(self.a, 'RGBA')
    def grid(self): return np.meshgrid(np.arange(self.w) + 0.5, np.arange(self.h) + 0.5)
    def blk(self, x, y, w, h, ramp, s=3, rnd=False, top=True):
        """A block of one material: outline the darkest step (a step lighter on the lit top and left), the face, a lit line in along its top
        and left, a shaded line in along its foot and right."""
        n = len(PAL.ramp(ramp)) - 1; s = max(1, min(n, s)); c = 1 if rnd else 0
        if w < 3 or h < 3: self.r(x, y, w, h, col(ramp, s)); return
        self.r(x + c, y, w - 2 * c, 1, col(ramp, 1)); self.r(x, y + c, 1, h - 2 * c, col(ramp, 1)); self.r(x + c, y + h - 1, w - 2 * c, 1, col(ramp, 0)); self.r(x + w - 1, y + c, 1, h - 2 * c, col(ramp, 0))
        self.r(x + 1, y + 1, w - 2, h - 2, col(ramp, s))
        if top and h > 3: self.r(x + 1, y + 1, w - 2, 1, col(ramp, min(s + 1, n)))
        if w > 3 and h > 4: self.r(x + 1, y + 2, 1, h - 3, col(ramp, min(s + 1, n)))
        if h > 4: self.r(x + 2, y + h - 2, w - 3, 1, col(ramp, max(s - 1, 1)))
        if w > 4 and h > 4: self.r(x + w - 2, y + 2, 1, h - 4, col(ramp, max(s - 1, 1)))
        if rnd:
            self.p(x + 1, y + 1, col(ramp, 1)); self.p(x + w - 2, y + 1, col(ramp, 0)); self.p(x + 1, y + h - 2, col(ramp, 0)); self.p(x + w - 2, y + h - 2, col(ramp, 0))
    def cylv(self, x, y, w, h, ramp, s=3, out=True):
        n = len(PAL.ramp(ramp)) - 1; o = 1 if out and w >= 3 else 0
        if o: self.r(x, y, w, h, col(ramp, 0)); self.r(x, y, 1, h, col(ramp, 1))
        ix, iy, iw, ih = x + o, y + (o if out and h >= 3 else 0), w - 2 * o, h - (2 * o if out and h >= 3 else 0)
        if iw <= 0 or ih <= 0: return
        if iw <= 2:
            self.r(ix, iy, 1, ih, col(ramp, min(s + 1, n)))
            if iw == 2: self.r(ix + 1, iy, 1, ih, col(ramp, max(s - 1, 1)))
            return
        a = max(1, round(iw * 0.32)); b = max(a + 1, round(iw * 0.7))
        self.r(ix, iy, a, ih, col(ramp, min(s + 1, n))); self.r(ix + a, iy, b - a, ih, col(ramp, s)); self.r(ix + b, iy, iw - b, ih, col(ramp, max(s - 1, 1)))
        if iw >= 6: self.r(ix + round(iw * 0.18), iy, 1, ih, col(ramp, min(s + 2, n)))
    def cylh(self, x, y, w, h, ramp, s=3, out=True):
        n = len(PAL.ramp(ramp)) - 1; o = 1 if out and h >= 3 else 0
        if o: self.r(x, y, w, h, col(ramp, 0)); self.r(x, y, w, 1, col(ramp, 1))
        ix, iy, iw, ih = x + (o if out and w >= 3 else 0), y + o, w - (2 * o if out and w >= 3 else 0), h - 2 * o
        if iw <= 0 or ih <= 0: return
        if ih <= 2:
            self.r(ix, iy, iw, 1, col(ramp, min(s + 1, n)))
            if ih == 2: self.r(ix, iy + 1, iw, 1, col(ramp, max(s - 1, 1)))
            return
        a = max(1, round(ih * 0.32)); b = max(a + 1, round(ih * 0.7))
        self.r(ix, iy, iw, a, col(ramp, min(s + 1, n))); self.r(ix, iy + a, iw, b - a, col(ramp, s)); self.r(ix, iy + b, iw, ih - b, col(ramp, max(s - 1, 1)))
        if ih >= 6: self.r(ix, iy + round(ih * 0.18), iw, 1, col(ramp, min(s + 2, n)))
    def disc_mask(self, cx, cy, r):
        X, Y = self.grid(); return (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
    def ball(self, cx, cy, r, ramp, s=3):
        n = len(PAL.ramp(ramp)) - 1; X, Y = self.grid()
        self.m(self.disc_mask(cx, cy, r), col(ramp, 0)); body = self.disc_mask(cx, cy, r - 1)
        self.m(body, col(ramp, max(s - 1, 1))); self.m(body & self.disc_mask(cx - r * 0.28, cy - r * 0.28, r * 0.9), col(ramp, s))
        if r >= 3: self.m(body & self.disc_mask(cx - r * 0.4, cy - r * 0.4, r * 0.42), col(ramp, min(s + 1, n)))
        if r >= 4.5: self.p(cx - r * 0.42, cy - r * 0.42, col(ramp, min(s + 2, n)))
    def rivet(self, x, y, ramp='iron'):
        self.r(x, y, 2, 2, col(ramp, 2)); self.p(x, y, col(ramp, -1)); self.p(x + 1, y + 1, col(ramp, 1))
    def line(self, x0, y0, x1, y1, c, wd=1):
        o = wd // 2
        for (x, y) in line_pts(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))): self.r(x - o, y - o, wd, wd, c)

def finish(img, shadow=None, inner=False):
    """Outline a piece in a dark step of each part's own colour, and lay its contact shadow."""
    img = outline(img, PAL, inner=inner)
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img

# ================================================================ the room
def tile_wall():
    """The back room's wall: dressed stone in long low courses, warm and a little dim, so what stands on the bench is what the eye finds.
    Calm: the block faces one tone, the joints a step darker, part of each block's top edge a step lighter where the lamp catches it, a
    chipped corner here and there placed by hand. 160 x 96, seamless both ways."""
    w, h = 160, 96; c = Px(w, h); face, joint, lit = col('stone_warm', 2), col('stone_warm', 1), col('stone_warm', 3)
    c.r(0, 0, w, h, face)
    rows = [(0, [0, 58, 112]), (24, [28, 86, 136]), (48, [10, 70, 122]), (72, [44, 98, 150])]
    for y0, xs in rows:
        c.r(0, y0, w, 1, joint)
        xs2 = sorted(xs) + [sorted(xs)[0] + w]
        for i in range(len(xs2) - 1):
            x, nx = xs2[i], xs2[i + 1]
            c.r(x % w, y0, 1, 24, joint)
            for k in range(1, min(nx - x, 2 + (nx - x) * 2 // 3)): c.p((x + k) % w, y0 + 1, lit)     # the lit top edge, along most of the block
            c.p((x + 1) % w, y0 + 2, lit)
    for (x, y) in ((16, 9), (17, 9), (17, 10), (77, 38), (78, 38), (120, 83), (121, 83), (121, 84), (48, 61), (49, 61), (140, 14), (141, 15)): c.p(x, y, joint)
    return c.img()
def tile_dado():
    """The panelled dado under the plaster: walnut stiles and rails framing sunk panels, a moulded rail along its top. 128 x 62."""
    w, h = 128, 62; c = Px(w, h); R_ = 'wood_dark'
    c.r(0, 0, w, h, col(R_, 2))
    c.r(0, 0, w, 1, col(R_, 1)); c.r(0, 1, w, 2, col(R_, 4)); c.r(0, 3, w, 2, col(R_, 3)); c.r(0, 5, w, 1, col(R_, 1)); c.r(0, 6, w, 1, col('shadow', 0))   # the rail along the top
    for x0 in (0, 64):
        c.r(x0, 7, 6, h - 7, col(R_, 2)); c.r(x0, 7, 1, h - 7, col(R_, 3)); c.r(x0 + 5, 7, 1, h - 7, col(R_, 1))                                    # a stile
        px0, py0, pw, ph = x0 + 9, 11, 52, h - 15
        c.r(px0, py0, pw, ph, col(R_, 1)); c.r(px0 + 1, py0 + 1, pw - 2, ph - 2, col(R_, 2))                                                     # the sunk panel, its bevel
        c.r(px0 + 1, py0 + 1, pw - 2, 1, col(R_, 1)); c.r(px0 + 1, py0 + 1, 1, ph - 2, col(R_, 1))                                               # shaded on the side the light comes from: it is sunk
        c.r(px0 + 2, py0 + ph - 2, pw - 3, 1, col(R_, 3)); c.r(px0 + pw - 2, py0 + 2, 1, ph - 3, col(R_, 3))
        c.r(px0 + 4, py0 + 4, pw - 8, ph - 8, col(R_, 2))
    c.r(0, h - 3, w, 3, col(R_, 1))
    return c.img()
def tile_benchside():
    """The workbench seen from the front: a thick oak top catching the lamp, the apron under it with a drawer and its brass pull, the legs
    and the dark beneath. 320 x 76: a drawer and two legs to a length, so the front does not repeat every hand's width."""
    w, h = 320, 76; c = Px(w, h); R_ = 'wood'
    c.r(0, 0, w, h, col('ink', 1))
    c.r(0, 0, w, 3, col(R_, 4)); c.r(0, 3, w, 6, col(R_, 3)); c.r(0, 9, w, 1, col(R_, 1)); c.r(0, 10, w, 1, col('shadow', 0))            # the top: its lit face, its front edge
    for gx, gl in ((18, 30), (96, 22), (171, 40), (262, 26)): c.r(gx, 5, gl, 1, col(R_, 2))
    c.r(0, 11, w, 32, col(R_, 2)); c.r(0, 11, w, 1, col(R_, 1)); c.r(0, 27, w, 1, col(R_, 1))                                              # the apron: two boards
    c.blk(118, 14, 84, 26, R_, 3); c.r(121, 17, 78, 1, col(R_, 2)); c.r(121, 36, 78, 1, col(R_, 2))
    c.r(152, 24, 16, 5, col('brass', 0)); c.r(153, 24, 14, 2, col('brass', 4)); c.r(153, 26, 14, 2, col('brass', 2)); c.p(153, 24, col('brass', 5))     # the pull
    c.r(0, 43, w, 1, col(R_, 1)); c.r(0, 44, w, 2, col('shadow', 0))
    for lx in (6, 166):
        c.r(lx, 46, 10, h - 46, col(R_, 1)); c.r(lx + 1, 46, 3, h - 46, col(R_, 2)); c.r(lx + 1, 46, 1, h - 46, col(R_, 3))              # a leg, in the shade under the top
    c.r(0, 66, w, 3, col(R_, 0)); c.r(0, 66, w, 1, col(R_, 1))                                                                            # the stretcher between the legs
    return c.img()
def tile_planks():
    """The bench top from above: oak boards running across, butt joints staggered, long quiet grain, a knot or two. 256 x 128, seamless."""
    w, h = 256, 128; c = Px(w, h); R_ = 'wood'
    boards = [(0, 3, (40, 170)), (32, 3, (96, 228)), (64, 3, (12, 140)), (96, 3, (70, 200))]
    for k, (y0, s, joints) in enumerate(boards):
        c.r(0, y0, w, 32, col(R_, s)); c.r(0, y0, w, 1, col(R_, 1)); c.r(0, y0 + 1, w, 1, col(R_, 4))
        for jx in joints:                                                                       # where one board ends and the next begins
            c.r(jx, y0 + 1, 1, 31, col(R_, 1)); c.r(jx + 1, y0 + 2, 1, 30, col(R_, 4))
            for ny in (y0 + 6, y0 + 25): c.p(jx - 3, ny, col('iron', 1)); c.p(jx + 4, ny, col('iron', 1))     # nail heads
        for gi, (gy, gx0, gl) in enumerate([(9, 8, 70), (14, 120, 90), (20, 30, 60), (26, 180, 64), (12, 210, 40)]):
            yy = y0 + gy + (k % 2)
            for i in range(gl):
                x = (gx0 + i + k * 37) % w; dy = 1 if (i // 23 + gi) % 3 == 0 else 0
                if 0 <= yy + dy < y0 + 31: c.p(x, yy + dy, col(R_, 2))
    for (kx, ky) in ((150, 44), (60, 110)):                                                     # knots
        X, Y = c.grid(); e = ((X - kx) / 3.4) ** 2 + ((Y - ky) / 2.2) ** 2
        c.m(e <= 1.0, col(R_, 2)); c.m(e <= 0.45, col(R_, 1))
    return c.img()

def lamp():
    """A brass oil lamp hanging on a chain: its shade, the lit chimney, the font under it. 40 x 50."""
    c = Px(40, 50)
    for y in range(0, 12, 3): c.r(19, y, 2, 2, col('iron', 3)); c.p(19, y, col('iron', 4)); c.p(20, y + 1, col('iron', 1))
    c.r(17, 12, 6, 2, col('brass', 2))
    for i, (x, w) in enumerate(((14, 12), (11, 18), (9, 22), (8, 24))): c.r(x, 14 + i * 2, w, 2, col('brass', 3 - (i > 1)))
    c.r(8, 21, 24, 1, col('brass', 1)); c.r(9, 14, 3, 6, col('brass', 4))
    c.r(14, 22, 12, 12, col('light_warm', 2)); c.r(15, 22, 2, 12, col('foam', 2)); c.r(18, 26, 4, 6, col('fire', 4)); c.r(19, 28, 2, 3, col('fire', 5))
    c.r(11, 34, 18, 4, col('brass', 3)); c.r(11, 34, 18, 1, col('brass', 5)); c.r(13, 38, 14, 4, col('brass', 2)); c.r(17, 42, 6, 3, col('brass', 2)); c.r(19, 45, 2, 2, col('brass', 1))
    return finish(c.img())
def shelf():
    """A wall shelf: a pine board on two brackets, with jars of pigment, bottles, a few books and a clay pot. 136 x 40."""
    c = Px(136, 40)
    c.blk(0, 29, 136, 6, 'wood', 3)
    for x in (10, 120):
        for k in range(5): c.r(x - 3 + k // 2, 35 + k, 7 - k, 1, col('wood', 2 if k < 4 else 1))
    x = 6
    for kind, rp in (('jar', 'crystal_blue'), ('bottle', 'leaf_dark'), ('book', 'cloth_red'), ('jar', 'leaf_gold'), ('pot', 'clay'), ('bottle', 'cloth_purple'), ('book', 'cloth_navy'), ('book', 'cloth_green'), ('jar', 'magic_pink')):
        if kind == 'jar':
            c.blk(x, 16, 11, 13, 'ice', 3); c.r(x + 2, 20, 7, 8, col(rp, 2)); c.r(x + 2, 20, 7, 1, col(rp, 3)); c.r(x + 1, 13, 9, 3, col('wood_light', 2)); c.r(x + 1, 13, 9, 1, col('wood_light', 3)); c.r(x + 2, 18, 1, 9, col('foam', 1)); x += 13
        elif kind == 'bottle':
            c.r(x + 1, 18, 9, 11, col(rp, 1)); c.r(x + 2, 19, 7, 9, col(rp, 2)); c.r(x + 2, 19, 2, 8, col(rp, 3)); c.r(x + 3, 10, 5, 8, col(rp, 2)); c.r(x + 3, 10, 2, 8, col(rp, 3)); c.r(x + 3, 7, 5, 3, col('wood_light', 3)); x += 13
        elif kind == 'book':
            hh = 15 if rp != 'cloth_navy' else 18; c.blk(x, 29 - hh, 6, hh, rp, 2); c.r(x + 1, 29 - hh + 3, 4, 1, col('gold', 4)); c.r(x + 1, 29 - hh + hh - 4, 4, 1, col('gold', 3)); x += 7
        else:
            X, Y = c.grid(); e = ((X - (x + 7)) / 7) ** 2 + ((Y - 22) / 7) ** 2 <= 1; c.m(e & (Y < 29), col(rp, 2)); c.m(e & (Y < 29) & (X < x + 5), col(rp, 3)); c.r(x + 2, 14, 10, 3, col(rp, 3)); c.r(x + 2, 14, 10, 1, col(rp, 4)); x += 17
        x += 2
    return finish(c.img())

put('wall', tile_wall()); put('dado', tile_dado()); put('benchside', tile_benchside()); put('planks', tile_planks())      # (lamp() and shelf() are kept for a room that has space for them: the bench's own room has none)

# ================================================================ the Paper Vat (models 1 and 2), seen from the side and cut through so the pulp shows
VAT = {1: dict(wall='wood_light', hoop='straw', dark='wood_light'), 2: dict(wall='wood', hoop='iron', dark='wood')}
def vat_back(t):
    """The far wall of the vat, inside, in the shade of the near rim: staves standing side by side, not all quite the same width, the dark
    line the pulp has wetted them to. 1 a pine washtub; 2 an oak vat. 228 x 92."""
    w, h = 228, 92; c = Px(w, h); R_ = VAT[t]['wall']
    c.r(0, 0, w, h, col(R_, 1)); c.r(0, 0, w, 1, col(R_, 0)); c.r(0, 1, w, 1, col(R_, 2))
    x = 0; k = 0
    while x < w:
        sw = (15, 13, 16, 14)[k % 4] if t == 1 else (20, 18, 21, 19)[k % 4]
        c.r(x, 2, 1, h - 2, col(R_, 0)); c.r(x + 1, 2, 2, h - 2, col(R_, 2)); x += sw; k += 1   # where two staves meet: a dark joint, the lit edge of the next
    c.r(0, 16, w, 1, col(R_, 0)); c.r(0, 17, w, 4, col(R_, 0) if t == 2 else col(R_, 1))     # wet up to just above the pulp
    return c.img()
def vat_front(t):
    """The vat cut through: its two walls in section, a little wider at the rim than at the foot as a tub is, a hoop round each standing
    off the outside, and its floor on two feet. Each wall: the round of its outside turning away from the lamp, the cut face (paler, the
    grain running down it), the wet inside face. 1 pine bound with rope; 2 oak bound with iron, riveted. 256 x 102, the inside (where the
    pulp is) from x 16 to 239."""
    w, h = 256, 102; c = Px(w, h); R_ = VAT[t]['wall']; n = len(PAL.ramp(R_)) - 1
    for side in (0, 1):
        for y in range(92):
            out = 3 + (y * 3) // 92                                            # the outside of the wall, leaning in toward the foot
            for d in range(16 - out):                                          # d: how far in from the outside
                x = out + d if side == 0 else w - 1 - out - d
                if d == 0: cc = col(R_, 0)
                elif d == 1: cc = col(R_, 2) if side == 0 else col(R_, 1)
                elif d == 2: cc = col(R_, 1)
                elif d == 15 - out: cc = col(R_, 1)                            # the wet inside face
                else: cc = col(R_, n - 2) if (y + d * 7) % 23 < 4 and d in (5, 8) else col(R_, n - 1)
                c.p(x, y, cc)
        x0 = 0 if side == 0 else w - 16
        c.r(x0 + 3, 0, 13, 1, col(R_, n)); c.r(x0 + 3, 1, 13, 1, col(R_, n - 1))                                       # the rim
        for hy in (18, 66):
            hx = 1 if side == 0 else w - 6
            if t == 1:
                for k in range(6): c.r(hx, hy + k, 5, 1, col('straw', 3 if k % 2 == 0 else 1)); c.p(hx + (1 if side == 0 else 3), hy + k, col('straw', 4 if k % 2 == 0 else 2))
            else:
                c.r(hx, hy, 5, 7, col('iron', 0)); c.r(hx + 1, hy + 1, 3, 5, col('iron', 3)); c.r(hx + 1, hy + 1, 3, 1, col('iron', 5)); c.r(hx + 1, hy + 5, 3, 1, col('iron', 2))
    c.r(4, 90, w - 8, 12, col(R_, 0)); c.r(5, 90, w - 10, 6, col(R_, n - 1)); c.r(16, 90, w - 32, 1, col(R_, 1))     # the floor, cut through
    for gx in range(30, w - 30, 37): c.r(gx, 92, 14, 1, col(R_, n - 2))
    c.r(5, 96, w - 10, 3, col(R_, 2)); c.r(5, 96, w - 10, 1, col(R_, 3))
    for fx in (14, 222): c.blk(fx, 98, 20, 4, R_, 2)                                                                  # its feet
    if t == 2:
        for (x, y) in ((8, 36), (8, 50), (246, 36), (246, 50)): c.rivet(x, y, 'iron')
    return c.img()
def mould(t):
    """The mould, edge on: a frame holding the wire the sheet is made on, a grip standing up at each end. 1 pine; 2 oak capped in brass.
    156 x 26."""
    c = Px(156, 26); fr = 'wood_light' if t == 1 else 'wood'; n = len(PAL.ramp(fr)) - 1
    c.blk(4, 14, 148, 7, fr, n - 1)
    c.r(10, 16, 136, 2, col('ui_paper', 2) if t == 1 else col('brass', 4)); c.r(10, 18, 136, 1, col(fr, 1))     # the wire across it
    for x in range(12, 146, 6): c.p(x, 16, col(fr, 2))                                                          # the ribs that hold the wire up
    for x0 in (0, 146):
        c.cylv(x0 + 2, 2, 7, 22, fr, n - 1)                                                                      # a grip
        if t == 2: c.r(x0 + 1, 13, 9, 2, col('brass', 3)); c.r(x0 + 1, 13, 9, 1, col('brass', 5)); c.r(x0 + 1, 2, 9, 2, col('brass', 3))
    return finish(c.img(), inner=True)
def hand(flip):
    """A fist closed round a grip, a linen cuff and a blue sleeve behind it. 18 x 20."""
    c = Px(18, 20); sk = 'skin_2'
    c.r(3, 14, 12, 6, col('cloth_blue', 2)); c.r(3, 14, 12, 1, col('cloth_white', 3)); c.r(3, 15, 12, 1, col('cloth_white', 2)); c.r(3, 16, 2, 4, col('cloth_blue', 3)); c.r(13, 16, 2, 4, col('cloth_blue', 1))
    c.r(4, 3, 10, 11, col(sk, 2)); c.r(3, 4, 12, 9, col(sk, 2)); c.r(4, 4, 3, 8, col(sk, 3))
    for y in (6, 9, 12): c.r(6, y, 8, 1, col(sk, 1))                                                             # between the fingers
    c.r(8, 2, 6, 3, col(sk, 3)); c.r(9, 2, 4, 1, col(sk, 4))                                                     # the thumb over the top
    im = finish(c.img(), inner=True); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def sheet_side():
    """A new sheet, wet, held edge on. 140 x 8."""
    c = Px(140, 8); c.blk(0, 2, 140, 5, 'ui_paper', 3); c.r(1, 3, 138, 1, col('ui_paper', 4))
    for x in range(8, 134, 17): c.r(x, 5, 6, 1, col('ui_paper', 1))
    return c.img()
def wave(k):
    """The top of the pulp: the light catching small ripples that drift along it. 48 x 4, four frames."""
    c = Px(48, 4)
    for x in range(48):
        ph = (x + k * 6) % 24
        if ph < 7: c.p(x, 1, col('ui_paper', 4))
        if ph in (2, 3, 4): c.p(x, 0, col('ui_paper', 4))
        if 12 <= ph < 15: c.p(x, 2, col('ui_paper', 1))
    return c.img()
def splash(k):
    """Where something breaks the surface: a crown of drops rising, spread, falling. Pale, so it can take the colour of what splashed. 26 x 14."""
    c = Px(26, 14); lt, md = col('foam', 2), col('foam', 1)
    spread = (3, 6, 9)[k]; rise = (8, 10, 6)[k]
    for side in (-1, 1):
        for i in range(3):
            x = 13 + side * (2 + i * spread // 3); y = 13 - max(0, rise - i * (3 if k < 2 else 2)) - (2 if k == 2 and i == 2 else 0)
            c.r(x - (1 if side < 0 else 0), y, 2, 2, lt if i < 2 else md)
    c.r(10, 12, 7, 2, md); c.r(11, 12, 5, 1, lt)
    if k == 0: c.r(12, 4, 2, 2, lt)
    return c.img()
for t in (1, 2):
    put('vat_back' if t == 1 else 'vat_back@2', vat_back(t)); put('vat_front' if t == 1 else 'vat_front@2', vat_front(t)); put('mould' if t == 1 else 'mould@2', mould(t))
put('hand_l', hand(False)); put('hand_r', hand(True)); put('sheet_side', sheet_side())
for k in range(4): put('wave_%d' % k, wave(k))
for k in range(3): put('splash_%d' % k, splash(k))

# ================================================================ the Ink Vat by hand (model 1), from above
def pot(R_='stone'):
    """The stone mortar, looked down into: its broad rim, lit on the side away from the lamp's shadow, a pouring lip at its right. The hollow
    is left clear: what is in it is drawn under it. 164 x 156, its middle at (82, 78). R_: what it is cut from (each model a better stone)."""
    w, h = 164, 156; c = Px(w, h); X, Y = c.grid(); cx, cy = 82, 78; d = np.hypot(X - cx, Y - cy)
    lip = ((X - (cx + 74)) / 9) ** 2 + ((Y - cy) / 7) ** 2 <= 1.0
    c.m(lip, col(R_, 0)); c.m(((X - (cx + 73)) / 8) ** 2 + ((Y - cy) / 6) ** 2 <= 1.0, col(R_, 3)); c.m(((X - (cx + 75)) / 4) ** 2 + ((Y - cy) / 2) ** 2 <= 1.0, col(R_, 1))
    c.m(d <= 74.5, col(R_, 0)); body = d <= 73.5; c.m(body, col(R_, 3))
    nx, ny = (X - cx) / np.maximum(d, 1), (Y - cy) / np.maximum(d, 1); facing = -(nx * 0.6 + ny * 0.8)
    c.m(body & (facing > 0.45), col(R_, 4)); c.m(body & (facing < -0.5), col(R_, 2)); c.m(body & (facing > 0.85) & (d > 70) & (d < 72.5), col(R_, 5))
    c.m((d <= 63.5) & (d > 61.5), col(R_, 1)); c.m((d <= 65) & (d > 63.5) & (facing < 0.2), col(R_, 2)); c.m((d <= 65) & (d > 63.5) & (facing >= 0.2), col(R_, 4))
    c.clear(d <= 61.5)
    for (x, y) in ((40, 22), (41, 22), (120, 130), (121, 131), (26, 104), (27, 104), (138, 40), (139, 41)): c.p(x, y, col(R_, 2))
    return c.img()
def paddle(head='stone', wood='wood_light'):
    """The pestle: a ball of stone where the hand points, the wooden handle running away down and to the right. 64 x 74."""
    c = Px(64, 74)
    pts = line_pts(14, 14, 58, 68)
    for (x, y) in pts: c.r(x - 2, y - 2, 5, 5, col(wood, 0))
    for (x, y) in pts: c.r(x - 1, y - 1, 3, 3, col(wood, 3)); c.p(x - 1, y - 1, col(wood, 4))
    c.ball(9, 9, 8, head, 4)
    return c.img()
def tray():
    """A pine tray with a raised rim, for the pieces waiting their turn. 116 x 72."""
    c = Px(116, 72); c.blk(0, 0, 116, 72, 'wood_light', 3, rnd=True); c.blk(6, 6, 104, 60, 'wood_light', 2)
    c.r(7, 7, 102, 2, col('wood_light', 1)); c.r(7, 7, 2, 58, col('wood_light', 1))                        # the rim's shadow on the floor of the tray
    for gx, gy, gl in ((20, 30, 40), (60, 46, 34), (30, 56, 20)): c.r(gx, gy, gl, 1, col('wood_light', 1))
    return c.img()
def swirl(k):
    """Pale streaks on the turning liquid: three arms of a slow spiral, a quarter of a turn apart frame to frame. Tinted when drawn. 124 x 124."""
    c = Px(124, 124); ctr = 62
    for arm in range(3):                                                            # 0.92.0: broad 2 px streaks with long runs, so the turning reads as a current, not a sprinkle of dots
        for t in range(0, 60):
            a = arm * math.tau / 3 + k * math.tau / 12 + t * 0.03; r = 16 + arm * 12 + t * 0.12
            if t % 30 < 24: c.r(int(round(ctr + math.cos(a) * r)), int(round(ctr + math.sin(a) * r)), 2, 2, col('foam', 2))
    return c.img()
def bit(k):
    """A piece of pigment, drawn pale so it takes its own colour: whole (a round berry), cracked open, crushed to a smear. 18 x 18."""
    c = Px(18, 18); R_ = 'neutral'
    if k == 0: c.ball(9, 9, 6.5, R_, 6); c.r(8, 2, 2, 2, col('leaf', 4)); c.p(9, 2, col('leaf', 5))
    elif k == 1:
        c.ball(7, 9, 5.2, R_, 6); c.ball(12.5, 11, 3.6, R_, 5); c.r(5, 7, 4, 3, col(R_, 4)); c.p(6, 8, col(R_, 3))
    else:
        for (x, y, r) in ((6, 7, 2.6), (11, 6, 2.0), (9, 11, 3.0), (13, 11, 1.8), (5, 12, 1.6)): c.ball(x, y, r, R_, 5)
    return c.img()
def bottle():
    """A small ink bottle of clear glass, corked. 18 x 28."""
    c = Px(18, 28); X, Y = c.grid()
    body = ((X - 9) / 7.5) ** 2 + ((Y - 18) / 8.5) ** 2 <= 1.0; c.m(body & (Y < 26), col('ice', 0)); c.m((((X - 9) / 6.5) ** 2 + ((Y - 18) / 7.5) ** 2 <= 1.0) & (Y < 25), col('ice', 2))
    c.r(6, 5, 6, 8, col('ice', 0)); c.r(7, 5, 4, 8, col('ice', 2)); c.r(5, 1, 8, 5, col('wood_light', 0)); c.r(6, 2, 6, 3, col('wood_light', 3)); c.r(6, 2, 6, 1, col('wood_light', 4))
    c.r(5, 13, 2, 8, col('foam', 1)); c.p(7, 7, col('foam', 1)); c.r(4, 25, 10, 1, col('ice', 0))
    return c.img()
put('pot', pot()); put('paddle', paddle()); put('tray', tray()); put('bottle', bottle())
for t, (stone, wood) in ((2, ('stone_warm', 'wood')), (3, ('slate', 'wood')), (4, ('basalt', 'wood_dark')), (5, ('brass', 'wood_dark'))):      # the mortar and pestle as each better model would have them, the same size (the work does not change)
    put('pot@%d' % t, pot(stone)); put('paddle@%d' % t, paddle(stone, wood))
for k in range(4): put('swirl_%d' % k, swirl(k))
for k in range(3): put('bit_%d' % k, finish(bit(k)) if k < 2 else bit(k))

# ================================================================ the Card Press by hand (the proof press), the grips every machine shares
def knob(held):
    """The red lacquered grip on every lever: a ball, lit from the top left; held, it catches more of the light. 20 x 20."""
    c = Px(20, 20); c.ball(10, 10, 8, 'cloth_red', 3 if held else 2)
    if held: c.p(6, 6, col('cloth_red', 4)); c.p(7, 6, col('cloth_red', 4))
    return c.img()
def bed():
    """The proof press's bed from above: a heavy oak frame round the plate's place (left clear), an iron pin at each corner. 160 x 104."""
    c = Px(160, 104); c.blk(0, 0, 160, 104, 'wood', 3); c.blk(8, 8, 144, 88, 'wood', 2)
    for gy in (3, 99): c.r(12, gy, 136, 1, col('wood', 2))
    for gx in (3, 156): c.r(gx, 12, 1, 80, col('wood', 2))
    X, Y = c.grid(); c.clear((X >= 10) & (X < 150) & (Y >= 10) & (Y < 94))
    for (x, y) in ((5, 5), (155, 5), (5, 99), (155, 99)): c.ball(x, y, 3, 'iron', 4)
    return c.img()
def stack():
    """A stack of fresh sheets, squared up, each a little proud of the one under it. 152 x 96."""
    c = Px(152, 96)
    for k in range(5):
        x0, y0 = 8 - k * 2, 8 - k * 2; c.r(x0, y0, 140, 84, col('ui_paper', 0)); c.r(x0 + 1, y0 + 1, 138, 82, col('ui_paper', 2 if k < 4 else 3))
        if k == 4: c.r(x0 + 1, y0 + 1, 138, 1, col('ui_paper', 4)); c.r(x0 + 1, y0 + 1, 1, 82, col('ui_paper', 4))
    return c.img()
def press_side():
    """The timber proof press from the side: a broad oak base, two posts bolted with iron, a head beam with the iron nut the screw runs in,
    and the bed with its stone. 96 x 214."""
    c = Px(96, 214); W_ = 'wood'
    c.blk(2, 198, 92, 16, W_, 3); c.r(4, 211, 88, 1, col(W_, 2))
    for x in (10, 76):
        c.cylv(x, 12, 10, 186, W_, 3)
        for y in (30, 100, 170): c.r(x, y, 10, 3, col('iron', 2)); c.r(x, y, 10, 1, col('iron', 4)); c.rivet(x + 4, y + 1, 'iron')
    c.blk(4, 0, 88, 16, W_, 3); c.r(6, 13, 84, 1, col(W_, 2))
    for x in (8, 86): c.rivet(x - 1, 6, 'iron')
    c.blk(38, 14, 20, 8, 'iron', 3)
    c.blk(16, 180, 64, 18, W_, 2); c.blk(20, 176, 56, 5, 'slate', 3)
    return finish(c.img(), inner=True)
def screw():
    """The press screw: polished iron, its thread running round it. 8 x 120."""
    c = Px(8, 120); c.cylv(0, 0, 8, 120, 'steel', 3)
    for y in range(-4, 124, 5):
        for x in range(1, 7): c.p(x, y + x // 2, col('steel', 1) if x > 2 else col('steel', 2))
    return c.img()
def platen():
    """The platen: a heavy iron block with the lug the screw bears on. 64 x 16."""
    c = Px(64, 16); c.blk(0, 3, 64, 12, 'iron', 3); c.r(2, 12, 60, 1, col('iron', 2)); c.blk(25, 0, 14, 5, 'iron', 4)
    for x in (4, 58): c.rivet(x, 7, 'iron')
    return c.img()
def brayer():
    """An ink roller held upright: the roller, its iron fork, and the beech handle running down to the hand. 40 x 62."""
    c = Px(40, 62); c.cylv(1, 0, 10, 46, 'neutral', 4)
    c.r(10, 2, 5, 3, col('iron', 2)); c.r(10, 41, 5, 3, col('iron', 2)); c.cylv(12, 2, 3, 43, 'iron', 3)
    for (x, y) in line_pts(15, 23, 36, 56): c.r(x - 2, y - 2, 5, 5, col('wood_light', 0))
    for (x, y) in line_pts(15, 23, 36, 56): c.r(x - 1, y - 1, 3, 3, col('wood_light', 3)); c.p(x - 1, y - 1, col('wood_light', 4))
    return c.img()
put('knob_0', knob(False)); put('knob_1', knob(True)); put('bed', bed()); put('stack', stack()); put('press_side', press_side()); put('screw', screw()); put('platen', platen()); put('brayer_0', brayer())

# ================================================================ the Cutting Table by hand (knife and rule)
def mat():
    """What the first cutter cuts on: a board of pale beech planks, a brass rule along its top edge, a few old knife scores, a screw at each
    corner. 312 x 226."""
    w, h = 312, 226; c = Px(w, h); R_ = 'wood_light'
    c.blk(0, 0, w, h, R_, 2)
    for k, y0 in enumerate((6, 60, 114, 168)):
        c.r(5, y0, w - 10, 54, col(R_, 3)); c.r(5, y0, w - 10, 1, col(R_, 1)); c.r(5, y0 + 1, w - 10, 1, col(R_, 4))
        for gi, (gx, gy, gl) in enumerate(((20, 14, 90), (140, 30, 120), (60, 42, 70), (220, 20, 60))):
            for i in range(gl): c.p(5 + (gx + i + k * 41) % (w - 10), y0 + gy + ((i // 31 + gi) % 2), col(R_, 2))
    c.r(5, 2, w - 10, 4, col('brass', 3)); c.r(5, 2, w - 10, 1, col('brass', 5)); c.r(5, 5, w - 10, 1, col('brass', 1))     # the brass rule
    for x in range(9, w - 6, 8): c.r(x, 2, 1, 3 if x % 40 == 9 else 2, col('brass', 0))
    for (x0, y0, ln) in ((30, 82, 90), (150, 130, 110), (70, 196, 70)):
        for (x, y) in line_pts(x0, y0, x0 + ln, y0 + ln // 9): c.p(x, y, col(R_, 1))
    for (x, y) in ((8, 10), (w - 10, 10), (8, h - 10), (w - 10, h - 10)): c.ball(x, y, 2.5, 'iron', 4)
    return c.img()
def knife():
    """The craft knife: its point where the hand points, a steel blade, a brass collar, a pine handle running away down to the right. 40 x 52."""
    c = Px(40, 52); X, Y = c.grid()
    for (x, y) in line_pts(16, 21, 34, 46): c.r(x - 3, y - 3, 7, 7, col('wood_light', 0))
    for (x, y) in line_pts(16, 21, 34, 46): c.r(x - 2, y - 2, 5, 5, col('wood_light', 3)); c.r(x - 2, y - 2, 2, 2, col('wood_light', 4))
    for (x, y) in line_pts(11, 13, 16, 20): c.r(x - 3, y - 3, 7, 7, col('brass', 0))
    for (x, y) in line_pts(11, 13, 16, 20): c.r(x - 2, y - 2, 5, 5, col('brass', 3)); c.p(x - 2, y - 2, col('brass', 5))
    blade = [(1, 1), (12, 8), (9, 14)]
    from artkit import poly_mask
    m = poly_mask(40, 52, blade); c.m(m, col('steel', 4)); c.m(m & (Y > X * 0.55 + 4), col('steel', 2)); c.p(2, 2, col('steel', 5))
    return finish(c.img(), inner=True)
put('mat', mat()); put('knife', knife())

# ================================================================ the Alchemy Bench by hand: the jug that tips, the glass, the stand
JUG_N = 13
def jug(deg, band_only=False):
    """A stoneware jug in a cream glaze, tipped `deg` degrees about the lower right foot it rocks on: drawn afresh at each angle, never a
    turned picture, and lit from the top left whatever way it leans. Its band is a piece of its own, pale, to take the colour of what is in
    the jug. 124 x 124, the foot it tips on at (76, 76)."""
    W_ = 124; PX_, PY_ = 76.0, 76.0; th = math.radians(deg); ct, st = math.cos(th), math.sin(th)
    X, Y = np.meshgrid(np.arange(W_) + 0.5, np.arange(W_) + 0.5); dx, dy = X - PX_, Y - PY_
    lx = dx * ct + dy * st; ly = -dx * st + dy * ct                                # each pixel in the jug's own measure (upright, foot at 0, 0)
    from matplotlib.path import Path
    def inpoly(pts):
        return Path(pts).contains_points(np.stack([lx.ravel(), ly.ravel()], 1)).reshape(lx.shape)
    body = inpoly([(-38, 0), (-43, -6), (-46, -17), (-45, -29), (-40, -39), (-34, -44), (-31, -47), (-9, -47), (-6, -44), (-1, -38), (1, -28), (1, -15), (0, -5), (0, 0)])
    lip = inpoly([(-9, -48), (3, -51), (6, -49), (2, -45), (-6, -44)])
    hand = np.zeros_like(body)
    for (a, b) in (((-42, -38), (-54, -30)), ((-54, -30), (-53, -16)), ((-53, -16), (-42, -10))):
        ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay; t = np.clip(((lx - ax) * vx + (ly - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        hand |= (lx - (ax + t * vx)) ** 2 + (ly - (ay + t * vy)) ** 2 <= 2.6 ** 2
    hollow = np.zeros_like(body)
    for (a, b) in (((-42, -35), (-51, -29)), ((-51, -29), (-50, -18)), ((-50, -18), (-42, -13))):
        ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay; t = np.clip(((lx - ax) * vx + (ly - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        hollow |= (lx - (ax + t * vx)) ** 2 + (ly - (ay + t * vy)) ** 2 <= 0.8 ** 2
    hand &= ~body
    band = body & (ly >= -31) & (ly <= -21)
    L = np.array([-0.55, -0.70, 0.46]); L /= np.linalg.norm(L)
    nxl = np.clip((lx + 22.0) / 24.0, -1, 1); nz = np.sqrt(1 - nxl ** 2)            # the body is round across its width
    nsx = nxl * ct; nsy = nxl * st                                                  # its normal, turned with it; the light stays where it is
    lit = 0.22 + 0.78 * np.clip(nsx * L[0] + nsy * L[1] + nz * L[2], 0, 1)
    c = Px(W_, W_); cuts = np.digitize(lit, [0.42, 0.62, 0.84])
    if band_only:                                                                   # 0.92.0: the band as white masks, so the game lays exact palette colours on it
        m = band & {'all': cuts >= 0, 'hi': cuts >= 2, 'lo': cuts == 0}[band_only]
        c.m(m, (255, 255, 255)); return c.img()
    steps = ('fur_cream', [1, 2, 3, 4]); m = body | lip | hand
    ramp, st_ = steps; idx = np.array(st_)[cuts]
    for k in set(idx[m].tolist()): c.m(m & (idx == k), col(ramp, k))
    c.m(hand & ~body, col('fur_cream', 2)); c.m(lip, col('fur_cream', 3))
    return outline(c.img(), PAL, color=tuple(col('stone_warm', 0))[:3])      # a pale glaze: its own darkest step is too light to hold the shape against the bench, so a warm dark brown
def vessel():
    """A glass vessel from the front: the walls, the rolled rim and the thick foot. What is in it is drawn under it, so the inside is left
    clear. 104 x 118, the inside from x 6 to 98 and y 8 to 112."""
    c = Px(104, 118)
    for x0, lit in ((0, True), (98, False)):
        c.r(x0, 6, 6, 106, col('ice', 0)); c.r(x0 + 1, 6, 4, 106, col('ice', 2)); c.r(x0 + (1 if lit else 3), 8, 1, 102, col('ice', 4 if lit else 1))
    c.r(0, 110, 104, 8, col('ice', 0)); c.r(1, 110, 102, 6, col('ice', 2)); c.r(1, 110, 102, 1, col('ice', 4)); c.r(6, 114, 92, 1, col('ice', 1))
    for x0 in (0, 96): c.r(x0, 2, 8, 6, col('ice', 0)); c.r(x0 + 1, 3, 6, 4, col('ice', 3)); c.r(x0 + 1, 3, 6, 1, col('foam', 1))
    c.r(9, 14, 1, 86, col('foam', 1)); c.r(11, 20, 1, 30, col('ice', 4)); c.r(92, 22, 1, 30, col('ice', 4))
    for y in range(20, 108, 11): c.r(96, y, 2, 1, col('ice', 1))
    return c.img()
def stand():
    """The pine stand the jug tips on: a thick top, two legs, a rail between them. 90 x 116."""
    c = Px(90, 116); R_ = 'wood_light'
    for x in (8, 72): c.cylv(x, 7, 10, 109, R_, 3)
    c.blk(17, 70, 55, 6, R_, 2)
    c.blk(0, 0, 90, 9, R_, 3); c.r(2, 6, 86, 1, col(R_, 2))
    return finish(c.img(), inner=True)
for k in range(JUG_N):
    put('jug_%d' % k, jug(k * 7.5))
    for z, nm in (('all', 'jugband'), ('hi', 'jugbandhi'), ('lo', 'jugbandlo')): put('%s_%d' % (nm, k), jug(k * 7.5, z))      # the band, its lit part and its shaded part
put('vessel', vessel()); put('stand', stand())

# ================================================================ the Pack Sealer by hand
def pack(open_):
    """A foil wrapper from above, in pale silver to take the foil's colour: a broad crease down it, the sheen of the foil, the label
    panel the shop's mark is set on, and at the top either the open mouth or the edge to be crimped. 128 x 188."""
    w, h = 128, 188; c = Px(w, h); R_ = 'neutral'
    c.blk(0, 0, w, h, R_, 5); c.r(1, 1, w - 2, h - 2, col(R_, 5))
    c.r(1, 1, 4, h - 2, col(R_, 6)); c.r(w - 6, 1, 5, h - 2, col(R_, 4)); c.r(1, h - 6, w - 2, 5, col(R_, 4))
    for i in range(h - 4):                                                          # a soft crease running down the foil, catching the light
        x = 30 + (i * 3) // 47
        if 2 < i < h - 8: c.p(x, i + 2, col(R_, 6)); c.p(x + 1, i + 2, col(R_, 4))
    c.blk(24, 50, 80, 86, R_, 3); c.r(26, 52, 76, 1, col(R_, 4))                     # the label panel
    if open_: c.r(8, 10, 112, 32, col(R_, 1)); c.r(8, 10, 112, 3, col(R_, 0)); c.r(8, 39, 112, 3, col(R_, 6))
    else:
        for x in range(4, w - 4, 4): c.r(x, 3, 2, 6, col(R_, 6)); c.r(x + 2, 3, 2, 6, col(R_, 4))
    return c.img()
def crimper(hot):
    """The crimping iron: an iron head with its jaw (glowing when hot), a brass ferrule, a pine handle running away to the lower right. 40 x 58."""
    c = Px(40, 58)
    for (x, y) in line_pts(14, 15, 32, 50): c.r(x - 3, y - 3, 7, 7, col('wood_light', 0))
    for (x, y) in line_pts(14, 15, 32, 50): c.r(x - 2, y - 2, 5, 5, col('wood_light', 3)); c.r(x - 2, y - 2, 2, 2, col('wood_light', 4))
    c.blk(11, 12, 8, 8, 'brass', 3)
    c.blk(0, 0, 22, 14, 'iron', 3); c.r(2, 11, 18, 2, col('fire', 3) if hot else col('ember', 1)); c.r(2, 11, 18, 1, col('fire', 4) if hot else col('ember', 2))
    for x in range(3, 19, 3): c.p(x, 12, col('fire', 2) if hot else col('ember', 0))
    return c.img()
def pack_masks(open_):
    """0.92.0: the wrapper as white masks, one for each tone of it, so the game lays the foil's own palette steps on it exactly (a
    tinted grey would give colours between the palette's). pack: the whole wrapper; hi: its brightest sheen; mid, lo, dk: the shaded
    edges, the label panel, the mouth."""
    a = np.array(pack(open_)); R_ = 'neutral'; out = {}
    def m(steps):
        k = np.zeros(a.shape[:2], bool)
        for st in steps: k |= (a[..., 3] > 0) & np.all(a[..., :3] == np.array(col(R_, st))[:3], axis=-1)
        im = np.zeros_like(a); im[k] = (255, 255, 255, 255); return Image.fromarray(im, 'RGBA')
    full = np.zeros_like(a); full[a[..., 3] > 0] = (255, 255, 255, 255); out['pack'] = Image.fromarray(full, 'RGBA')
    out['packhi'] = m([6]); out['packmid'] = m([4]); out['packlo'] = m([3]); out['packdk'] = m([0, 1, 2])
    return out
for k, o in ((0, True), (1, False)):
    for nm, im in pack_masks(o).items(): put('%s_%d' % (nm, k), im)
put('crimper_0', crimper(False)); put('crimper_1', crimper(True))

# ================================================================ into one atlas
names = sorted(S, key=lambda n: (-S[n].height, n)); W = 1024; x = y = rh = 0; meta = {}
for n in names:
    im = S[n]
    if x + im.width + 1 > W: x = 0; y += rh + 1; rh = 0
    meta[n] = [x, y, im.width, im.height]; x += im.width + 1; rh = max(rh, im.height)
atlas = Image.new('RGBA', (W, y + rh), (0, 0, 0, 0))
for n in names: atlas.paste(S[n], tuple(meta[n][:2]))
atlas.save(P('assets/ui/bench.png')); json.dump(meta, open(P('data/bench.json'), 'w'), separators=(',', ':'))
if __name__ == '__main__':
    print(len(S), 'pieces', atlas.size)

def sheets(out_dir=None, only=None):
    """4x sheets of the pieces, on the colour of what they lie on, for looking over."""
    out_dir = out_dir or os.path.join(PREVIEW, 'stations'); os.makedirs(out_dir, exist_ok=True)
    groups = {'room': ['wall', 'dado', 'benchside', 'planks'],
              'paper': ['vat_back', 'vat_back@2', 'vat_front', 'vat_front@2', 'mould', 'mould@2', 'hand_l', 'hand_r', 'sheet_side', 'wave_0', 'wave_1', 'wave_2', 'wave_3', 'splash_0', 'splash_1', 'splash_2'],
              'ink': ['pot', 'paddle', 'tray', 'bottle', 'swirl_0', 'swirl_1', 'bit_0', 'bit_1', 'bit_2']}
    for g, names in groups.items():
        if only and g not in only: continue
        items = [(n, S[n]) for n in names if n in S]
        sheet(items, os.path.join(out_dir, '%s.png' % g), scale=4 if g != 'room' else 2, bg=PAL.col('wood', 3) if g in ('ink',) else PAL.col('stone_warm', 3))
TILES = {'wall', 'dado', 'benchside', 'planks', 'mat', 'vat_back', 'vat_back@2'}      # surfaces: laid edge to edge, or the inside of a vat and the cutting mat that the work lies on (no outline of their own)
DECALS = {'%s_%d' % (nm, k) for k in range(13) for nm in ('jugband', 'jugbandhi', 'jugbandlo')} | {'%s_%d' % (nm, k) for k in (0, 1) for nm in ('pack', 'packhi', 'packmid', 'packlo', 'packdk')}                             # the band laid over the jug and tinted with what is in it: the jug's own outline is round it
FX = {'wave_0', 'wave_1', 'wave_2', 'wave_3', 'splash_0', 'splash_1', 'splash_2', 'swirl_0', 'swirl_1', 'swirl_2', 'swirl_3'}      # water and paint in motion
PARTS = {'bit_0': 3, 'bit_1': 3, 'bit_2': 3, 'stack': 2, 'lamp': 2, 'shelf': 4, 'hand_l': 2, 'hand_r': 2}      # pieces that are several things by design
def report_all(quiet=False):
    """The kit's checks on every piece in the atlas: grain, specks, checker, palette share, outline, orphans, pieces."""
    rows = []
    for n in sorted(S):
        kind = 'tile' if n in TILES else ('fx' if n in FX else ('decal' if n in DECALS else 'sprite'))
        rows.append(report(S[n], PAL, kind, n, PARTS.get(n.split('@')[0], 1)))
    if not quiet:
        for r in rows: print(report_line(r))
        print('%d pieces, %d pass, %d fail' % (len(rows), sum(r['pass'] for r in rows), sum(not r['pass'] for r in rows)))
    return rows
if __name__ == '__main__':
    import sys
    if '--sheets' in sys.argv: sheets()
    if '--report' in sys.argv: report_all()
