# 1.7.0: the title's view over Inkhaven at dusk, in layers that slide past one another, the board the menu hangs on, and the bedroom over the
# shop the night is spent in (by night, and in the morning). Writes assets/ui/title_*.png and assets/ui/sleep_*.png.
import sys
from art170_kit import *


def dither_sky(im, y1, bands, seed=0):
    """A sky in bands of colour, each run into the next through an ordered pattern."""
    M = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]; px = im.load(); n = len(bands) - 1
    for y in range(y1):
        b = (y / y1) ** 1.05 * n; k = min(n - 1, int(b)); f = b - k
        for x in range(im.width): px[x, y] = bands[k + (1 if f > (M[y % 4][x % 4] + .5) / 16 else 0)]


def ridge(w, seed, base, amp, n):
    """A line of peaks: so many mountains of uneven height, shoulder to shoulder, their edges roughened."""
    r = random.Random(seed); P = [(int((i + .5 + r.uniform(-.32, .32)) * w / n), r.uniform(.45, 1.0) * amp, r.uniform(.42, .72)) for i in range(n)]; h = []; j = 0.0
    for x in range(w):
        j = j * .7 + r.uniform(-1, 1) * 1.1; h.append(int(min([base] + [base - a + abs(x - px) * sl for px, a, sl in P]) + j))
    return h


def sky():
    im = new(w=640, h=360); dither_sky(im, 236, [C('cloth_blue', 0), C('cloth_navy', 1), C('cloth_purple', 0), C('cloth_purple', 1), C('cloth_purple', 2), C('cloth_pink', 1), C('cloth_pink', 2), C('leaf_blossom', 5), C('cloth_orange', 4), C('gold', 5)])
    rect(im, 0, 236, 640, 124, C('gold', 5)); r = random.Random(6); d = ImageDraw.Draw(im)
    for _ in range(90):
        x = r.randint(0, 639); y = int(r.random() ** 1.7 * 120); c = C('cloth_blue', 4) if r.random() < .6 else C('light_cool', 2); im.putpixel((x, y), c)
        if r.random() < .12: [im.putpixel((max(0, min(639, x + a)), max(0, y + b)), C('cloth_blue', 3)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    cx, cy = 356, 226                                              # the sun, going down behind the city
    for rr, a in ((96, 20), (76, 26), (58, 34)): o = new(); ImageDraw.Draw(o).ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 226, 150, a)); im.alpha_composite(o)
    d = ImageDraw.Draw(im); d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=C('light_warm', 2)); d.ellipse([cx - 37, cy - 39, cx + 37, cy + 35], fill=C('fire', 5))
    def cloud(x, y, s, lit, mid, dk, seed):
        q = random.Random(seed); pts = [(x + (i - 5) * 11 * s + q.uniform(-3, 3), y - (1 - abs(i - 5) / 6) * 9 * s * q.uniform(.6, 1.2), (4 + (1 - abs(i - 5) / 6) * 8 * q.uniform(.7, 1.1)) * s) for i in range(11)]
        for ox, oy, c in ((0, 2, dk), (0, 0, mid), (1, -2, None)):
            for (px, py, rr) in pts:
                if c: d.ellipse([px - rr * 1.5 + ox, py - rr * .72 + oy, px + rr * 1.5 + ox, py + rr * .72 + oy], fill=c)
        for (px, py, rr) in pts: d.arc([px - rr * 1.5, py - rr * .72, px + rr * 1.5, py + rr * .72], 20, 160, fill=lit)
    cloud(120, 122, 1.5, C('leaf_blossom', 5), C('cloth_purple', 3), C('cloth_purple', 2), 3); cloud(520, 96, 1.7, C('leaf_blossom', 5), C('cloth_purple', 2), C('cloth_purple', 1), 9); cloud(330, 150, 1.1, C('gold', 5), C('cloth_pink', 3), C('cloth_pink', 2), 5); cloud(600, 168, 1.2, C('gold', 5), C('cloth_pink', 3), C('cloth_pink', 2), 12); cloud(30, 176, 1.0, C('gold', 5), C('cloth_pink', 3), C('cloth_pink', 1), 15)
    im.save(ROOT + 'assets/ui/title_sky.png')


def far():
    """Two ranges of mountains, the nearer darker, each lit along the side the sun is on."""
    im = new(w=700, h=360); cx = 386
    for seed, base, amp, ro, body, lit, snow in ((11, 236, 92, 7, C('cloth_purple', 2), C('cloth_pink', 2), C('leaf_blossom', 6)), (23, 240, 44, 11, C('cloth_purple', 1), C('cloth_purple', 3), None)):
        h = ridge(700, seed, base, amp, ro)
        for x in range(700):
            up = h[min(699, x + 4)] - h[max(0, x - 4)]; face = (up > 1) if x < cx else (up < -1)      # the slope that looks at the sun
            for y in range(max(0, h[x]), 300):
                dep = y - h[x]; c = body
                if face and dep < 9 + (x * 7 % 9): c = lit
                elif dep < 2: c = C('cloth_purple', 3) if snow else body
                if snow and h[x] < base - 34 and dep < (base - 34 - h[x]) * .42 + (x * 5 % 7): c = snow if face else C('cloth_purple', 4)
                im.putpixel((x, y), c)
    im.save(ROOT + 'assets/ui/title_far.png')


def city():
    """Inkhaven across the fields: its wall, a crowd of roofs, the guild hall and the clock tower, windows lit, the bay beyond."""
    im = new(w=700, h=360); d = ImageDraw.Draw(im); r = random.Random(31); W0, W1, G = 210, 560, 252; W_ = C('fire', 4); W2 = C('fire', 3)
    rect(im, 0, 238, 700, 14, C('cloth_pink', 2))
    for x in range(0, 700, 3):
        if r.random() < .5: rect(im, x, 239 + r.randint(0, 11), r.randint(3, 12), 1, C('gold', 5) if abs(x - 386) < 70 or r.random() < .3 else C('leaf_blossom', 5))
    def house(x, w, h, roof, body, base=G, steep=1.0):
        y = base - h; rect(im, x, y, w, h, C(body, 1)); rect(im, x, y, 1, h, C(body, 2)); rh = int(w * .5 * steep)
        d.polygon([(x - 2, y), (x + w // 2, y - rh), (x + w + 1, y)], fill=C(roof, 1)); d.line([(x - 2, y), (x + w // 2, y - rh)], fill=C(roof, 2 if x < 386 else 1)); d.line([(x + w // 2, y - rh), (x + w + 1, y)], fill=C(roof, 0 if x < 386 else 2))
        for wy in range(y + 3, base - 3, 6):
            for wx in range(x + 2, x + w - 2, 5):
                if r.random() < .62: rect(im, wx, wy, 2, 3, W_ if r.random() < .6 else W2)
    def tower(x, w, h, roof, body, flag=None, spire=1.6):
        y = G - h; rect(im, x, y, w, h, C(body, 1)); rect(im, x, y, 2, h, C(body, 2)); rect(im, x + w - 2, y, 2, h, C(body, 0)); rect(im, x - 1, y, w + 2, 2, C(body, 2)); rh = int(w * spire); d.polygon([(x - 3, y), (x + w / 2, y - rh), (x + w + 2, y)], fill=C(roof, 1)); d.line([(x - 3, y), (x + w / 2, y - rh)], fill=C(roof, 3))
        for wy in range(y + 6, G - 6, 11): rect(im, x + w // 2 - 1, wy, 2, 4, W_)
        if flag: rect(im, int(x + w / 2), y - rh - 8, 1, 9, INK); d.polygon([(int(x + w / 2) + 1, y - rh - 8), (int(x + w / 2) + 9, y - rh - 6), (int(x + w / 2) + 1, y - rh - 3)], fill=C(flag, 2))
    roofs = ['cloth_blue', 'cloth_navy', 'cloth_teal', 'cloth_red', 'cloth_purple', 'rust']; body = ['cloth_purple', 'cloth_navy', 'slate']
    for i in range(30): x = r.randint(W0 + 8, W1 - 26); house(x, r.randint(12, 20), r.randint(20, 42) + int(14 * (1 - abs(x - 390) / 190)), r.choice(roofs), r.choice(body))
    tower(300, 13, 78, 'cloth_blue', 'slate', 'cloth_red'); tower(452, 12, 70, 'cloth_teal', 'slate', 'gold'); tower(494, 10, 52, 'cloth_purple', 'slate')
    tower(372, 24, 92, 'cloth_blue', 'slate', 'cloth_red', 1.5); d.ellipse([377, 172, 390, 185], fill=C('gold', 5), outline=INK); rect(im, 383, 174, 1, 5, INK); rect(im, 383, 178, 4, 1, INK)
    for i in range(16): x = r.randint(W0 + 2, W1 - 18); house(x, r.randint(11, 17), r.randint(12, 24), r.choice(roofs), r.choice(body))
    for x in range(W0, W1, 1):                                     # the wall, with its gate
        rect(im, x, G - 9, 1, 14, C('slate', 1)); 
        if (x // 4) % 2 == 0: rect(im, x, G - 12, 1, 3, C('slate', 1)); im.putpixel((x, G - 12), C('slate', 3))
        else: im.putpixel((x, G - 9), C('slate', 3))
    for x in (W0 - 6, 366, 396, W1 - 4): rect(im, x, G - 20, 12, 25, C('slate', 1)); rect(im, x, G - 20, 1, 25, C('slate', 3)); rect(im, x - 1, G - 21, 14, 2, C('slate', 2)); [rect(im, x + k, G - 23, 2, 2, C('slate', 2)) for k in (0, 5, 10)]; rect(im, x + 5, G - 14, 2, 4, W_)
    rect(im, 379, G - 8, 16, 13, INK); d.pieslice([379, G - 14, 394, G], 180, 360, fill=INK); rect(im, 382, G - 5, 10, 10, W2); rect(im, 384, G - 5, 6, 10, W_)
    im.save(ROOT + 'assets/ui/title_city.png')


def near():
    """The fields between: hedged hills with a road winding down to the gate, dark against the light, and the brow of the hill you stand on."""
    im = new(w=760, h=360); d = ImageDraw.Draw(im); r = random.Random(17)
    def hill(base, amp, f, ph, ramp, i, lit, x0=0): 
        for x in range(760):
            y = int(base + amp * math.sin(x / f + ph) + amp * .35 * math.sin(x / (f * .41) + ph * 2)); rect(im, x, y, 1, 360 - y, C(ramp, i)); rect(im, x, y, 1, 2, C(ramp, lit)); 
    top = lambda x, base, amp, f, ph: int(base + amp * math.sin(x / f + ph) + amp * .35 * math.sin(x / (f * .41) + ph * 2))
    hill(258, 6, 60, .4, 'moss_fungal', 3, 5)
    for x in range(0, 760, 7):
        if r.random() < .8: y = top(x, 258, 6, 60, .4); s = r.randint(3, 6); d.ellipse([x - s, y - s, x + s, y + s], fill=C('moss_fungal', 2)); d.arc([x - s, y - s, x + s, y + s], 200, 320, fill=C('moss_fungal', 5))
    hill(272, 7, 74, 2.1, 'leaf_dark', 2, 4)
    for y in range(262, 330):                                      # the road
        t = (y - 262) / 68; cx = 424 - 60 * t + 46 * math.sin(t * 4.6); w = 3 + t * t * 26
        for x in range(int(cx - w), int(cx + w)):
            if im.getpixel((x, y))[3]: im.putpixel((x, y), C('dirt', 4) if x < cx + w * .3 else C('dirt', 3))
        if 0 < cx - w < 759: im.putpixel((int(cx - w), y), C('gold', 5) if y < 290 else C('dirt', 6))
    for _ in range(26): x = r.randint(0, 759); y = r.randint(278, 312); L = r.randint(16, 50); [im.putpixel((min(759, x + k), y + (k // 14)), C('leaf_dark', 1)) for k in range(L)]
    for _ in range(16): x = r.randint(0, 759); y = top(x, 272, 7, 74, 2.1) + r.randint(4, 24); s = r.randint(5, 9); d.ellipse([x - s, y - s * 1.2, x + s, y + s * .7], fill=C('leaf_dark', 0)); d.arc([x - s, y - s * 1.2, x + s, y + s * .7], 190, 320, fill=C('leaf_dark', 4))
    im.save(ROOT + 'assets/ui/title_mid.png')
    im = new(w=800, h=360); d = ImageDraw.Draw(im); f = lambda x: int(322 - 14 * math.exp(-((x - 300) / 170) ** 2) + 6 * math.sin(x / 47) + 14 * ((x - 400) / 400) ** 2)
    for x in range(800):
        y = f(x); rect(im, x, y, 1, 360 - y, C('grass_forest', 1)); rect(im, x, y, 1, 1, C('gold', 4)); rect(im, x, y + 1, 1, 2, C('grass_meadow', 4)); rect(im, x, y + 3, 1, 4 + x * 7 % 4, C('grass_forest', 3))
    for _ in range(420):
        x = r.randint(2, 797); y = f(x); h = r.randint(2, 6); lean = r.choice((-1, 0, 1)); c = r.choice([C('grass_meadow', 4), C('grass_meadow', 5), C('gold', 3), C('grass_forest', 3)]); [im.putpixel((min(799, x + (lean if k > h * .6 else 0)), y - k), c) for k in range(h)]
    for _ in range(60): x = r.randint(4, 795); y = f(x) + r.randint(5, 26); y = min(356, y); c = r.choice(['petal_yellow', 'petal_red', 'petal_white', 'petal_blue', 'petal_violet']); rect(im, x, y, 2, 2, C(c, 2)); im.putpixel((x, y), C(c, 4)); rect(im, x + 1, y + 2, 1, 3, C('grass_meadow', 3))
    im.save(ROOT + 'assets/ui/title_front.png')


def board():
    """The shop sign the menu is painted on: planks in an iron-cornered frame, hung from the top of the screen on two chains."""
    w, h = 184, 196; im = new(w=w, h=h); by = 44; d = ImageDraw.Draw(im)
    for x in (26, w - 28):
        for y in range(-2, by + 4, 7): d.ellipse([x - 2, y, x + 2, y + 6], outline=INK); d.arc([x - 2, y, x + 2, y + 6], 150, 300, fill=C('iron', 5)); rect(im, x, y + 5, 1, 4, C('iron', 3))
    b = new(w=w, h=h - by); rect(b, 0, 0, w, h - by, INK); over(b, wood(w - 2, h - by - 2, 14, 25, 'wood', 1), 1, 1)
    for k, c in ((0, INK), (1, C('wood', 4)), (2, C('wood', 3)), (3, C('wood', 2)), (4, C('wood', 0)), (5, INK)): ImageDraw.Draw(b).rectangle([k, k, w - 1 - k, h - by - 1 - k], outline=c)
    for cx, cy, fx, fy in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - by - 1, 1, -1), (w - 1, h - by - 1, -1, -1)): corner(b, cx, cy, fx, fy, 16)
    over(im, b, 0, by); im.save(ROOT + 'assets/ui/title_board.png')


def room(day):
    """The bedroom over the shop. The panes of the window are left clear: the sky moves behind them."""
    im = wood(640, 360, 41, 34, 'wood_dark' if not day else 'wood', 1, True); d = ImageDraw.Draw(im); L = (lambda r, i: C(r, i)) if day else (lambda r, i: C(r, max(0, i - 1)))
    rect(im, 0, 0, 640, 14, L('wood_dark', 2)); rect(im, 0, 13, 640, 2, INK); rect(im, 0, 14, 640, 3, (20, 10, 16, 255) if not day else C('wood_dark', 1))
    fl = wood(640, 92, 8, 23, 'wood' if day else 'wood_dark', 2 if day else 1); im.paste(fl, (0, 268)); rect(im, 0, 258, 640, 10, L('wood_dark', 2)); rect(im, 0, 258, 640, 1, L('wood_dark', 4)); rect(im, 0, 267, 640, 2, INK)
    # the window
    x, y, w, h = 226, 34, 188, 134; rect(im, x - 9, y - 9, w + 18, h + 18, INK); rect(im, x - 8, y - 8, w + 16, h + 16, L('wood', 3)); rect(im, x - 8, y - 8, w + 16, 1, L('wood', 5)); rect(im, x - 8, y - 8, 1, h + 16, L('wood', 5)); rect(im, x - 1, y - 1, w + 2, h + 2, INK)
    clear = Image.new('L', (640, 360), 255); q = ImageDraw.Draw(clear); q.rectangle([x, y, x + w - 1, y + h - 1], fill=0)
    for mx in (x + w // 3, x + 2 * w // 3): rect(im, mx - 3, y, 6, h, INK); rect(im, mx - 2, y, 4, h, L('wood', 3)); rect(im, mx - 2, y, 1, h, L('wood', 5)); q.rectangle([mx - 3, y, mx + 2, y + h - 1], fill=255)
    my = y + 62; rect(im, x, my - 3, w, 6, INK); rect(im, x, my - 2, w, 4, L('wood', 3)); rect(im, x, my - 2, w, 1, L('wood', 5)); q.rectangle([x, my - 3, x + w - 1, my + 2], fill=255)
    rect(im, x - 16, y + h + 8, w + 32, 9, INK); rect(im, x - 15, y + h + 9, w + 30, 7, L('wood', 4)); rect(im, x - 15, y + h + 9, w + 30, 1, L('wood', 5))
    for sx in (-1, 1):                                             # linen drapes, tied
        for k in range(150):
            ww = int(34 - 15 * math.sin(min(1.0, k / 92) * math.pi / 2)) if k < 92 else int(19 + (k - 92) * .14)
            for a in range(ww):
                X = x - 14 + a if sx < 0 else x + w + 13 - a; s = (a + k // 22) % 8; c = L('cloth_blue', 2) if s < 3 else (L('cloth_blue', 1) if s < 6 else L('cloth_blue', 3)); im.putpixel((X, y - 6 + k), c); clear.putpixel((X, y - 6 + k), 255)
            X = x - 14 + ww if sx < 0 else x + w + 13 - ww; im.putpixel((X, y - 6 + k), INK); clear.putpixel((X, y - 6 + k), 255)
        bx = x - 15 if sx < 0 else x + w - 6; rect(im, bx, y + 84, 21, 5, INK); rect(im, bx, y + 85, 21, 3, L('gold', 3)); q.rectangle([bx, y + 84, bx + 20, y + 88], fill=255)
    rect(im, x - 26, y - 14, w + 52, 6, INK); rect(im, x - 25, y - 13, w + 50, 4, L('brass', 3)); rect(im, x - 25, y - 13, w + 50, 1, L('brass', 5)); q.rectangle([x - 26, y - 14, x + w + 26, y - 9], fill=255)
    # a shelf of binders and a plant, left; the calendar's nail, right
    rect(im, 40, 132, 132, 8, INK); rect(im, 41, 133, 130, 6, L('wood', 4)); rect(im, 41, 133, 130, 1, L('wood', 5)); r = random.Random(3); bx = 48
    for k in range(11): hh = r.randint(24, 34); ww = r.randint(6, 10); rr = r.choice(['cloth_red', 'cloth_green', 'cloth_blue', 'cloth_purple', 'cloth_teal', 'leather', 'cloth_navy']); rect(im, bx, 132 - hh, ww, hh, INK); rect(im, bx + 1, 133 - hh, ww - 2, hh - 1, L(rr, 2)); rect(im, bx + 1, 133 - hh, 1, hh - 1, L(rr, 3)); rect(im, bx + 1, 137 - hh, ww - 2, 2, L('gold', 3)); bx += ww
    rect(im, 148, 120, 14, 12, INK); rect(im, 149, 121, 12, 10, L('clay', 3)); rect(im, 149, 121, 12, 2, L('clay', 5))
    for k in range(9): a = -math.pi * (k + .5) / 9; d.line([(155, 120), (155 + 15 * math.cos(a), 120 + 17 * math.sin(a))], fill=L('leaf', 2), width=2); d.ellipse([153 + 15 * math.cos(a), 118 + 17 * math.sin(a), 157 + 15 * math.cos(a), 122 + 17 * math.sin(a)], fill=L('leaf', 4))
    d.ellipse([524, 26, 528, 30], fill=L('iron', 5), outline=INK)
    # the rug
    d.ellipse([170, 300, 520, 356], fill=INK); d.ellipse([171, 299, 519, 354], fill=L('cloth_red', 1)); d.ellipse([184, 303, 506, 350], outline=L('gold', 3)); d.ellipse([190, 305, 500, 348], fill=L('cloth_red', 2)); d.ellipse([240, 313, 450, 340], outline=L('gold', 4))
    # the bed: head at the left, foot at the right
    X, Y = 190, 226; rect(im, X - 12, Y - 46, 14, 106, INK); rect(im, X - 11, Y - 45, 12, 104, L('wood', 3)); rect(im, X - 11, Y - 45, 2, 104, L('wood', 5)); d.ellipse([X - 13, Y - 54, X + 2, Y - 40], fill=L('wood', 4), outline=INK); rect(im, X + 250, Y - 14, 12, 74, INK); rect(im, X + 251, Y - 13, 10, 72, L('wood', 3)); rect(im, X + 251, Y - 13, 2, 72, L('wood', 5)); d.ellipse([X + 249, Y - 22, X + 263, Y - 9], fill=L('wood', 4), outline=INK)
    rect(im, X + 2, Y + 14, 248, 22, INK); rect(im, X + 2, Y + 15, 248, 14, L('cloth_white', 3)); rect(im, X + 2, Y + 27, 248, 9, L('wood', 2)); rect(im, X + 2, Y + 27, 248, 1, L('wood', 4)); shade(im, X - 8, Y + 60, 268, 5, 90)
    d.rounded_rectangle([X + 2, Y - 16, X + 56, Y + 16], 8, fill=INK); d.rounded_rectangle([X + 3, Y - 15, X + 55, Y + 15], 7, fill=L('cloth_white', 4)); d.arc([X + 3, Y - 15, X + 55, Y + 15], 20, 160, fill=L('cloth_white', 1))
    # the night table: a candle, and a card face down
    rect(im, 486, 232, 62, 6, INK); rect(im, 487, 233, 60, 4, L('wood', 4)); rect(im, 487, 233, 60, 1, L('wood', 5)); rect(im, 491, 238, 52, 48, INK); rect(im, 492, 238, 50, 47, L('wood', 2)); rect(im, 496, 243, 42, 15, INK); rect(im, 497, 244, 40, 13, L('wood', 3)); rect(im, 515, 249, 4, 3, L('brass', 4)); rect(im, 496, 263, 42, 15, INK); rect(im, 497, 264, 40, 13, L('wood', 3)); rect(im, 515, 269, 4, 3, L('brass', 4))
    rect(im, 502, 228, 16, 4, INK); rect(im, 503, 228, 14, 3, L('brass', 4)); rect(im, 507, 213, 6, 16, INK); rect(im, 508, 214, 4, 14, L('cloth_white', 4)); rect(im, 524, 229, 16, 3, L('cloth_purple', 2)); rect(im, 524, 231, 16, 1, INK)
    im.putalpha(ImageChopsMul(im.split()[3], clear))
    if not day:
        o = new((22, 24, 74, 96), 640, 360); o.putalpha(ImageChopsMul(o.split()[3], clear)); im = Image.alpha_composite(im, o); im.putalpha(clear)
    im.save(ROOT + 'assets/ui/sleep_%s.png' % ('day' if day else 'night'))


def ImageChopsMul(a, b):
    from PIL import ImageChops; return ImageChops.multiply(a, b)


def quilt():
    """The patchwork over the sleeper, two frames of breathing, 214 x 46."""
    for day in (0, 1):
        s = new(w=214, h=100); cols = ['cloth_red', 'cloth_blue', 'cloth_green', 'gold', 'cloth_purple', 'cloth_teal', 'cloth_white']
        for f in (0, 1):
            y0 = f * 50; prof = [int(14 - (8 + f) * math.exp(-((x - 46) / 34) ** 2) - (6 + f * .6) * math.exp(-((x - 120) / 40) ** 2) - 7 * math.exp(-((x - 186) / 13) ** 2)) for x in range(214)]
            for x in range(214):
                for y in range(prof[x], 46):
                    if x < 3 and y > 40: continue
                    u, v = x // 15, (y - prof[x] // 2 + 4) // 13; k = cols[(u * 3 + v * 5) % 7]; b = 2 if k != 'gold' else 3; c = C(k, b if day else max(0, b - 1))
                    if x % 15 == 0 or (y - prof[x] // 2 + 4) % 13 == 0: c = C(k, max(0, (b if day else b - 1) - 1))
                    elif y - prof[x] < 3: c = C(k, b + 1 if day else b)
                    if (x + y) % 15 == 7 and (y - prof[x]) % 5 < 2: c = C('straw', 3 if day else 2)
                    s.putpixel((x, y0 + y), c)
                s.putpixel((x, y0 + prof[x]), INK); s.putpixel((x, y0 + 46), INK)
            for y in range(prof[0], 46): s.putpixel((0, y0 + y), INK)
            for y in range(prof[213], 46): s.putpixel((213, y0 + y), INK)
        s.save(ROOT + 'assets/ui/sleep_quilt_%s.png' % ('day' if day else 'night'))


def calendar():
    im = new(w=78, h=92); d = ImageDraw.Draw(im); rect(im, 2, 5, 76, 87, (16, 8, 20, 90)); rect(im, 0, 2, 74, 86, INK); rect(im, 1, 3, 72, 84, C('ui_paper', 3)); rect(im, 1, 3, 72, 20, C('cloth_red', 2)); rect(im, 1, 3, 72, 1, C('cloth_red', 4)); rect(im, 1, 22, 72, 1, C('cloth_red', 0))
    for k in range(4): rect(im, 1, 83 + k, 72, 1, C('ui_paper', 1 if k % 2 else 0))
    for x in (12, 60): rect(im, x, 0, 4, 9, INK); rect(im, x + 1, 1, 2, 7, C('silver', 3))
    im.save(ROOT + 'assets/ui/sleep_calendar.png')


JOBS = {'sky': sky, 'far': far, 'city': city, 'near': near, 'board': board, 'night': lambda: room(False), 'day': lambda: room(True), 'quilt': quilt, 'calendar': calendar}
if __name__ == '__main__':
    for n in (sys.argv[1:] or JOBS): JOBS[n]()
