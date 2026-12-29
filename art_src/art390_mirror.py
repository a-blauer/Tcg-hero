"""1.27.0: the page of the character creator and of the mirror upstairs: a papered wall, a tall mirror in a gilded frame that the hero looks out of (the glass is 168 x 176 at (17, 13):
src/look_editor.gd), a rug under it where the small figure walks, and a sheet of paper for the choices.
  python3 art390_mirror.py     writes assets/ui/desk_mirror.png (and /tmp/hero/desk_mirror.png, twice the size)"""
from art280_desks import *

GX, GY, GW, GH = 17, 13, 168, 176                                      # the glass
PX, PY, PW, PH = 206, 27, 396, 244                                     # the paper


def gilt(im, x, y, w, h, t=9):
    """A gilded frame, t wide: a round molding lit from above, beads along its inner edge, a rosette at each corner."""
    rect(im, x - 1, y - 1, w + 2, h + 2, INK); P_ = [1, 2, 3, 4, 5, 4, 3, 2, 1][:t]
    for k in range(t):
        i = P_[k]; rect(im, x + k, y + k, w - 2 * k, 1, C('gold', min(5, i))); rect(im, x + k, y + k, 1, h - 2 * k, C('gold', min(5, i)))
        rect(im, x + k, y + h - 1 - k, w - 2 * k, 1, C('gold', max(0, i - 1))); rect(im, x + w - 1 - k, y + k, 1, h - 2 * k, C('gold', max(0, i - 2)))
    for a in range(x + t + 3, x + w - t - 2, 6):
        for yy in (y + t - 2, y + h - t): rect(im, a, yy, 2, 2, C('gold', 4 if yy < y + h / 2 else 3)); rect(im, a + 1, yy + 1, 1, 1, C('gold', 1))
    for b in range(y + t + 3, y + h - t - 2, 6):
        for xx in (x + t - 2, x + w - t): rect(im, xx, b, 2, 2, C('gold', 4 if xx < x + w / 2 else 2)); rect(im, xx + 1, b + 1, 1, 1, C('gold', 1))
    rect(im, x + t - 1, y + t - 1, w - 2 * t + 2, 1, INK); rect(im, x + t - 1, y + h - t, w - 2 * t + 2, 1, INK); rect(im, x + t - 1, y + t - 1, 1, h - 2 * t + 2, INK); rect(im, x + w - t, y + t - 1, 1, h - 2 * t + 2, INK)
    d = ImageDraw.Draw(im)
    for cx, cy in ((x + 5, y + 5), (x + w - 6, y + 5), (x + 5, y + h - 6), (x + w - 6, y + h - 6)):
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=INK); d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=C('gold', 2)); d.ellipse([cx - 6, cy - 6, cx + 5, cy + 5], fill=C('gold', 3))
        for k in range(8): a = math.pi * k / 4; ex, ey = cx + math.cos(a) * 4.4, cy + math.sin(a) * 4.4; d.ellipse([ex - 1.6, ey - 1.6, ex + 1.6, ey + 1.6], fill=C('gold', 4 if math.sin(a) + math.cos(a) < .4 else 1))
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=C('gold', 5)); im.putpixel((cx + 1, cy + 1), C('gold', 2))


def glass(im, x, y, w, h):
    """The room seen in the mirror, dim and far off: a wall, a window with the evening in it, a shelf; two bands of light across the glass."""
    r = random.Random(4); base = 'ui_slate'
    for yy in range(h): rect(im, x, y + yy, w, 1, C(base, 2 if yy < h * .62 else 1))
    for k in range(0, w, 14): rect(im, x + k, y, 1, int(h * .74), C(base, 1))
    fy = int(h * .74); rect(im, x, y + fy, w, h - fy, C('wood_dark', 1)); rect(im, x, y + fy, w, 1, C('wood_dark', 3)); rect(im, x, y + fy + 1, w, 2, C('wood_dark', 0))
    # a window at the left, a shelf with cards at the right
    wx, wy, ww, wh = x + 10, y + 18, 40, 52; rect(im, wx - 3, wy - 3, ww + 6, wh + 6, C('wood_dark', 0)); rect(im, wx - 2, wy - 2, ww + 4, wh + 4, C('wood_dark', 2))
    for k in range(wh): rect(im, wx, wy + k, ww, 1, C('petal_violet' if k < 18 else 'cloth_pink' if k < 34 else 'cloth_orange', 1 if k < 9 else 0 if k < 18 else 1 if k < 26 else 2 if k < 34 else 2 if k < 44 else 3))
    for sx, sy in ((6, 5), (15, 9), (28, 4), (33, 13)): rect(im, wx + sx, wy + sy, 1, 1, C('petal_white', 3))
    rect(im, wx + ww // 2 - 1, wy, 2, wh, C('wood_dark', 2)); rect(im, wx, wy + wh // 2 - 1, ww, 2, C('wood_dark', 2)); rect(im, wx - 5, wy + wh + 2, ww + 10, 3, C('wood_dark', 3)); rect(im, wx - 5, wy + wh + 5, ww + 10, 1, C('wood_dark', 0))
    for sy in (30, 62):
        rect(im, x + w - 48, y + sy, 44, 3, C('wood_dark', 3)); rect(im, x + w - 48, y + sy + 3, 44, 1, C('wood_dark', 0)); u = x + w - 46
        while u < x + w - 8: bw = r.randint(3, 6); bh = r.randint(12, 19); q = r.choice(('cloth_red', 'cloth_green', 'cloth_purple', 'cloth_navy', 'leather')); rect(im, u, y + sy - bh, bw, bh, C(q, 1)); rect(im, u, y + sy - bh, 1, bh, C(q, 2)); rect(im, u + bw, y + sy - bh, 1, bh, C('ink', 0)); u += bw + 1
    veil = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(veil); d.rectangle([x, y, x + w - 1, y + h - 1], fill=(*C(base, 2)[:3], 104)); im.alpha_composite(veil)      # far behind whoever looks into it
    for a, bw in ((18, 20), (46, 6), (112, 12)):
        for yy in range(h):
            x0 = x + a + int((h - yy) * .42); rect_a(im, max(x, x0), y + yy, min(bw, x + w - max(x, x0)), 1, (*C('petal_white', 4)[:3], 16))
    for k in range(5): shade(im, x, y + k, w, 1, 80 - k * 16); shade(im, x + k, y, 1, h, 60 - k * 12)


def rect_a(im, x, y, w, h, c):
    if w <= 0 or h <= 0: return
    im.alpha_composite(Image.new('RGBA', (w, h), c), (x, y))


def mirror():
    im = new(w=W, h=H); over(im, damask(W, H, 'cloth_teal', 0))
    # wainscot and floor
    fy = 214; over(im, wood(W, 24, 5, 24, 'wood_dark', 1, True), 0, fy - 24); line(im, 0, fy - 25, W, 'wood_dark', 4); line(im, 0, fy - 24, W, 'wood_dark', 3); line(im, 0, fy - 22, W, 'wood_dark', 0); over(im, wood(W, H - fy, 9, 15, 'wood', 1), 0, fy); line(im, 0, fy, W, 'wood_dark', 0); shade(im, 0, fy + 1, W, 3, 70)
    for x in range(8, W, 28): rect(im, x, fy - 20, 1, 18, C('wood_dark', 0)); rect(im, x + 1, fy - 20, 1, 18, C('wood_dark', 3))
    # the rug
    d = ImageDraw.Draw(im); cx, cy = GX + GW // 2, 249; d.ellipse([cx - 78, cy - 19, cx + 78, cy + 21], fill=(12, 8, 18, 255))
    for k, (r_, i) in enumerate((('cloth_red', 1), ('gold', 3), ('cloth_red', 2), ('cloth_red', 2), ('gold', 2), ('cloth_red', 1), ('cloth_red', 2))): q = k * (4 if k < 4 else 5); d.ellipse([cx - 77 + q * 1.9, cy - 19 + q * .5, cx + 77 - q * 1.9, cy + 19 - q * .5], fill=C(r_, i))
    for k in range(-74, 75, 4):
        yy = cy + int(19 * math.sqrt(max(0, 1 - (k / 78) ** 2))); rect(im, cx + k, yy, 1, 3, C('gold', 3))
    # the mirror
    shade(im, GX - 6, GY + GH + 10, GW + 14, 4, 80); gilt(im, GX - 9, GY - 9, GW + 18, GH + 18); glass(im, GX, GY, GW, GH)
    # the paper, on a board of its own
    board(im, PX - 6, PY - 6, PW + 11, PH + 11, 'wood', 2, 4); shade(im, PX - 2, PY - 2, PW + 4, PH + 4, 70); over(im, paper(PW, PH, 'ui_paper', 3, fleck=.006), PX, PY)
    foot_shade(im, HF - 5); lights(im, GX + GW // 2, 90, (150, 110, 70), 7)
    keep(im, 'mirror'); os.makedirs('/tmp/hero', exist_ok=True); im.convert('RGB').resize((W * 2, H * 2), Image.NEAREST).save('/tmp/hero/desk_mirror.png')


if __name__ == '__main__': mirror()
