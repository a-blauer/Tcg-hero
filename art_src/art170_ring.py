# 1.7.0: the card table (assets/ui/ring_table.png, 640 x 360, src/ring_window.gd _draw_arena). A tavern table seen from above: warm planks,
# and on them a cloth play mat sewn from two halves (the rival's wine red, yours navy) with a leather strap across the seam. A card's
# place is a run of stitches on the cloth. The players' pictures stand in wooden frames on the left with room beside them for what they
# have in play; the decks lie in little boxes on the right; your hand rests on a strip of leather along the near edge; your spirit lies
# in a carved tray. Rerun: python3 art_src/art170_ring.py
from art170_kit import *

LX = [208, 320, 432]; RY = [162, 28]; CW, CH = 62, 103; MIDY = 146; SX = 74


def cloth(w, h, ramp, base, seed=1):
    im = new(C(ramp, base), w, h); px = im.load(); r = random.Random(seed)
    for y in range(h):
        for x in range(w):
            if (x + y) % 4 == 0 and y % 2 == 0: px[x, y] = C(ramp, base + 1) if r.random() < .06 else px[x, y]
            if (x - y) % 4 == 0 and y % 2 == 1 and r.random() < .16: px[x, y] = C(ramp, base - 1)
    return im


def stitch(im, x0, y0, x1, y1, col, under, gap=6, n=3):
    for x in range(x0, x1 - n + 1, gap):
        for y in (y0, y1): rect(im, x, y + 1, n, 1, under); rect(im, x, y, n, 1, col)
    for y in range(y0 + 3, y1 - n, gap):
        for x in (x0, x1): rect(im, x + 1, y, 1, n, under); rect(im, x, y, 1, n, col)


def swords(im, cx, cy):
    for k in range(-7, 8):
        for s in (1, -1):
            rect(im, cx + k * s - 1, cy + k - 1, 3, 3, INK)
    for k in range(-6, 7):
        for s in (1, -1):
            c = C('silver', 4) if k < 3 else C('leather', 3); rect(im, cx + k * s, cy + k, 1, 1, c); rect(im, cx + k * s - 1, cy + k, 1, 1, C('silver', 3) if k < 3 else C('leather', 2))
    for s in (1, -1): rect(im, cx + s * 4 - 2, cy + 3, 5, 1, C('gold', 4))


def frame(im, x, y, w, h, ramp='wood_dark', back='cloth_navy', bi=1):
    shade(im, x + 3, y + 4, w, h, 90); rect(im, x, y, w, h, INK); f = wood(w - 2, h - 2, x + y, 60, ramp, 3); im.paste(f, (x + 1, y + 1)); rect(im, x + 1, y + 1, w - 2, 1, C(ramp, 5)); rect(im, x + 1, y + 1, 1, h - 2, C(ramp, 4)); rect(im, x + 1, y + h - 2, w - 2, 1, C(ramp, 1)); rect(im, x + w - 2, y + 1, 1, h - 2, C(ramp, 1))
    rect(im, x + 5, y + 5, w - 10, h - 10, INK); im.paste(cloth(w - 12, h - 12, back, bi, 5), (x + 6, y + 6)); rect(im, x + 6, y + 6, w - 12, 3, C(back, bi - 1))
    for (a, b) in ((2, 2), (w - 5, 2), (2, h - 5), (w - 5, h - 5)): rect(im, x + a, y + b, 3, 3, C('brass', 1)); rect(im, x + a, y + b, 2, 2, C('brass', 4))


im = wood(640, 360, 11, 30, 'wood_dark', 2)
lamplight(im, 320, 150, (330, 260, 190, 120), a=9); vignette(im, 16, 5)

# the mat: two cloths and the strap that joins them
MX, MY, MW, MH = 150, 23, 340, 248
shade(im, MX + 4, MY + 5, MW, MH, 100); rect(im, MX - 1, MY - 1, MW + 2, MH + 2, INK)
im.paste(cloth(MW, MIDY - MY, 'cloth_red', 1, 2), (MX, MY)); im.paste(cloth(MW, MY + MH - MIDY, 'cloth_navy', 2, 3), (MX, MIDY))
rect(im, MX, MY, MW, 1, C('cloth_red', 3)); rect(im, MX, MY, 1, MIDY - MY, C('cloth_red', 2)); rect(im, MX, MIDY, 1, MY + MH - MIDY, C('cloth_navy', 3)); rect(im, MX, MY + MH - 1, MW, 1, C('cloth_navy', 0))
stitch(im, MX + 3, MY + 3, MX + MW - 5, MY + MH - 5, C('straw', 3), C('ink', 1))
for side in (0, 1):
    ramp, lit, dk = (('cloth_navy', 4, 1), ('cloth_red', 3, 0))[side]
    for lx in LX:
        x0, y0, x1, y1 = lx - 34, RY[side] - 3, lx + 34, RY[side] + CH + 3
        o = new((8, 4, 16, 70), x1 - x0, y1 - y0); over(im, o, x0, y0); stitch(im, x0, y0, x1 - 1, y1 - 1, C(ramp, lit), C(ramp, dk), 5, 3)
        cy = (y0 + y1) // 2; d = ImageDraw.Draw(im)                       # a worked emblem where the card lies: a diamond in a ring
        d.ellipse([lx - 15, cy - 15, lx + 15, cy + 15], outline=C(ramp, lit - 1)); d.ellipse([lx - 12, cy - 12, lx + 12, cy + 12], outline=C(ramp, lit - 2 if lit > 2 else 1))
        d.polygon([(lx, cy - 8), (lx + 6, cy), (lx, cy + 8), (lx - 6, cy)], outline=C(ramp, lit)); d.polygon([(lx, cy - 4), (lx + 3, cy), (lx, cy + 4), (lx - 3, cy)], fill=C(ramp, lit - 1))
st = hide(MW + 16, 13, 'leather', 2, 3, 9, ('straw', 3), 3, .05); shade(im, MX - 6, MIDY + 7, MW + 16, 3, 70); over(im, st, MX - 8, MIDY - 6)
for lx in (LX[0], LX[2]):
    d = ImageDraw.Draw(im); d.ellipse([lx - 4, MIDY - 4, lx + 4, MIDY + 4], fill=C('brass', 3), outline=INK); rect(im, lx - 2, MIDY - 2, 2, 1, C('gold', 5))
d = ImageDraw.Draw(im); d.ellipse([306, MIDY - 14, 334, MIDY + 14], fill=INK); d.ellipse([307, MIDY - 13, 333, MIDY + 13], fill=C('brass', 3)); d.arc([308, MIDY - 12, 332, MIDY + 12], 170, 300, fill=C('gold', 5)); d.arc([308, MIDY - 12, 332, MIDY + 12], 0, 120, fill=C('brass', 1))
d.ellipse([310, MIDY - 10, 330, MIDY + 10], fill=C('leather', 1), outline=C('brass', 1)); swords(im, 320, MIDY)

# the players' pictures, and a leather strip with ten pockets beside each for what they have in play
for side in (0, 1):
    top = RY[side] + 2; frame(im, SX - 32, top - 2, 64, 66, 'wood_dark', 'cloth_navy' if side == 0 else 'cloth_red', 2 if side == 0 else 1)
    s = hide(40, 100, 'leather', 1, 4, 5 + side, ('leather', 4), 2, .03); drop(im, s, 107, top - 3)
    for i in range(10):
        x, y = 110 + (i % 2) * 18, top + (i // 2) * 18; rect(im, x - 1, y - 1, 18, 18, C('leather', 0)); rect(im, x, y, 16, 16, C('leather', 1)); rect(im, x, y, 16, 2, C('leather', 0)); rect(im, x, y + 15, 16, 1, C('leather', 2))
    # the health plate under it: paper let into wood
    y = top + 67; shade(im, SX - 30, y + 3, 64, 30, 90); rect(im, SX - 33, y, 66, 31, INK); im.paste(wood(64, 29, 40 + side, 40, 'wood_dark', 3), (SX - 32, y + 1)); rect(im, SX - 32, y + 1, 64, 1, C('wood_dark', 5)); rect(im, SX - 32, y + 29, 64, 1, C('wood_dark', 1))

# the right: the rival's last card is laid on a cloth, a deck box each, a slip of paper for what a fight would do
def deckbox(y):
    shade(im, 597, y + 4, 36, 38, 90); rect(im, 595, y, 36, 38, INK); im.paste(wood(34, 36, y, 40, 'wood_dark', 3), (596, y + 1)); rect(im, 596, y + 1, 34, 1, C('wood_dark', 5)); rect(im, 599, y + 4, 28, 30, INK); rect(im, 600, y + 5, 26, 28, C('cloth_green', 0)); rect(im, 600, y + 5, 26, 3, C('ink', 1))
deckbox(RY[1] + 2); deckbox(RY[0] + 67)
x0, y0, w, h = 501, 23, 68, 109; shade(im, x0 + 3, y0 + 4, w, h, 80); rect(im, x0, y0, w, h, INK); im.paste(cloth(w - 2, h - 2, 'cloth_red', 1, 8), (x0 + 1, y0 + 1)); stitch(im, x0 + 3, y0 + 3, x0 + w - 5, y0 + h - 5, C('straw', 3), C('ink', 1))
d = ImageDraw.Draw(im); cx, cy = x0 + w // 2, y0 + h // 2; d.polygon([(cx, cy - 10), (cx + 8, cy), (cx, cy + 10), (cx - 8, cy)], outline=C('cloth_red', 3)); d.polygon([(cx, cy - 5), (cx + 4, cy), (cx, cy + 5), (cx - 4, cy)], fill=C('cloth_red', 2))

# the near edge: a step down in the table, the strip your hand rests on, the tray of spirit, a candle, coins, dice
y0 = 274; shade(im, 0, y0, 640, 86, 60); rect(im, 0, y0 - 1, 640, 1, C('wood_dark', 4)); rect(im, 0, y0, 640, 2, INK)
s = hide(376, 100, 'leather', 1, 8, 21, ('straw', 3), 5, .05); drop(im, s, 132, 280)
x, y, w, h = 4, 279, 124, 77; shade(im, x + 2, y + 3, w, h, 90); rect(im, x, y, w, h, INK); im.paste(wood(w - 2, h - 2, 77, 40, 'wood_dark', 3), (x + 1, y + 1)); rect(im, x + 1, y + 1, w - 2, 1, C('wood_dark', 5)); rect(im, x + 1, y + h - 2, w - 2, 1, C('wood_dark', 1))
rect(im, x + 5, y + 55, w - 10, 17, INK); rect(im, x + 6, y + 56, w - 12, 15, C('ui_walnut', 0)); rect(im, x + 6, y + 70, w - 12, 1, C('wood_dark', 1))
for i in range(10): cx = 16 + i * 11; d.polygon([(cx, y + 58), (cx + 5, y + 64), (cx, y + 70), (cx - 5, y + 64)], fill=INK)
for (bx, by) in ((528, 322), (620, 308)):
    shade(im, bx - 9, by + 8, 21, 4, 80); d.ellipse([bx - 9, by + 4, bx + 9, by + 10], fill=C('brass', 2), outline=INK); d.arc([bx - 8, by + 5, bx + 8, by + 9], 170, 330, fill=C('brass', 4)); rect(im, bx - 3, by - 7, 7, 14, INK); rect(im, bx - 2, by - 6, 5, 13, C('ui_paper', 3)); rect(im, bx - 2, by - 6, 1, 13, C('ui_paper', 4)); rect(im, bx + 2, by - 6, 1, 13, C('ui_paper', 1)); rect(im, bx, by - 8, 1, 2, INK)
cx, cy = 566, 346; shade(im, cx - 9, cy + 1, 24, 5, 80)
for k in range(5): xx, yy = cx + (k % 2), cy - k * 3; d.ellipse([xx - 9, yy - 3, xx + 9, yy + 3], fill=C('gold', 3), outline=INK); d.arc([xx - 7, yy - 2, xx + 7, yy + 2], 180, 330, fill=C('gold', 5))
d.ellipse([cx + 12, cy - 1, cx + 28, cy + 5], fill=C('gold', 3), outline=INK); rect(im, cx + 17, cy + 1, 4, 1, C('gold', 5))
for (dx, dy, pips) in ((597, 336, ((2, 2), (6, 6), (4, 4))), (609, 345, ((2, 2), (6, 2), (2, 6), (6, 6)))):
    shade(im, dx + 1, dy + 3, 11, 10, 80); rect(im, dx - 1, dy - 1, 11, 11, INK); rect(im, dx, dy, 9, 9, C('ui_paper', 4)); rect(im, dx, dy + 7, 9, 2, C('ui_paper', 2))
    for (qx, qy) in pips: rect(im, dx + qx - 1, dy + qy, 2, 1, C('cloth_red', 1))

# the beam along the top, for the rival's row
b = wood(640, 20, 23, 20, 'wood_dark', 1); im.paste(b, (0, 0)); rect(im, 0, 0, 640, 1, C('wood_dark', 3)); rect(im, 0, 18, 640, 1, C('wood_dark', 0)); rect(im, 0, 19, 640, 1, INK)
for i in range(3): shade(im, 0, 20 + i, 640, 1, 80 - i * 24)
im.convert('RGB').save(ROOT + 'assets/ui/ring_table.png'); print('ring_table', im.size)
im.resize((1280, 720), Image.NEAREST).save('/tmp/scn/ring.png')
