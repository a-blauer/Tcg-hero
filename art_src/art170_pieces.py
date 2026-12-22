# 1.7.0: the small pieces of the new menus: the cloth pennants that turn the pages of the book, the keys (a riveted brass plate for the one
# thing to do, stitched leather for the rest, a paper tag for quiet tools), the wax seal that closes a window, stitched pockets, binder tabs
# and the covers of the other windows. Writes assets/ui/kit2.png + data/uikit2.json ({name: [x, y, w, h]}); a name also found in the
# older kit (kit.png) is taken from here.
from art170_kit import *
P = {}


def shape(w, h, nip):
    """Which pixels a plate with nipped corners has."""
    return lambda x, y: min(x, w - 1 - x) + min(y, h - 1 - y) >= nip


def paint(w, h, inside, col):
    im = new(w=w, h=h); px = im.load()
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                c = col(x, y)
                if c is not None: px[x, y] = c
    return im


# ---- pennants: a strip of dyed cloth over the beam, hemmed at the sides, with a scalloped foot. The open page's hangs lower and is lit.
PEN = {'red': 'cloth_red', 'leather': 'leather', 'green': 'cloth_green', 'purple': 'cloth_purple', 'blue': 'cloth_blue', 'orange': 'cloth_orange', 'teal': 'cloth_teal'}
def pennant(r, on, hov=False):
    w, h = 16, 24; b = 1 if on or hov else 0
    if r == 'cloth_orange' and not on: b = 0
    def ins(x, y): return y < h - 3 or (y == h - 3) or (y == h - 2 and x % 4 != 3) or (y == h - 1 and x % 4 == 1)
    def col(x, y):
        edge = x in (0, w - 1) or not ins(x, y + 1) or y == h - 1
        if edge: return INK
        if x in (1, w - 2): return C(r, b + 1) if x == 1 else C(r, max(0, b - 1))
        if x in (3, w - 4) and y % 4 < 2: return C('gold', 4) if on else C(r, b + 2)
        if y == h - 7: return C('gold', 4) if on else C(r, b + 2)
        if y < 3: return C(r, max(0, b - 1)) if y == 0 else C(r, b)
        return C(r, b)
    return paint(w, h, ins, col)
for n, r in PEN.items():
    for st, on, hv in (('off', 0, 0), ('hover', 0, 1), ('on', 1, 0)): P['pen_%s_%s' % (n, st)] = pennant(r, on, hv)


# ---- keys
def brass(state):
    """The one thing to do here: a cast brass plate, bevelled, a rivet at each corner."""
    w, h = 20, 18; k = {'normal': 0, 'hover': 1, 'pressed': -1}[state]; ins = shape(w, h, 2)
    def col(x, y):
        d = min(x, y, w - 1 - x, h - 1 - y)
        if d == 0 or min(x, w - 1 - x) + min(y, h - 1 - y) == 2: return C('brass', 0)
        if state != 'pressed' and y == h - 2: return C('brass', 1)
        if y == h - 3: return C('gold', 1 if state != 'pressed' else 2)
        if y == 1: return C('gold', 5) if state != 'pressed' else C('gold', 1)
        if x == 1: return C('gold', 4 + max(0, k)) if state != 'pressed' else C('gold', 2)
        if x == w - 2: return C('gold', 2)
        cx = min(x, w - 1 - x); cy = min(y, h - 2 - y)
        if cx == 3 and cy == 3: return C('brass', 1)
        if (cx == 4 and cy == 3) or (cx == 3 and cy == 4): return C('gold', 5) if y < h // 2 else C('gold', 2)
        return C('gold', 3 + k) if state != 'pressed' else C('gold', 2)
    return paint(w, h, ins, col)
def stitched(r, b, state, thread, lip):
    """An ordinary key: a strap of leather stitched down at both ends (clear of the words on it), rounded ends, and a thickness it sinks onto."""
    w, h = 18, 18; k = 1 if state == 'hover' else 0; pr = state == 'pressed'; ins = shape(w, h, 2)
    def col(x, y):
        d = min(x, y, w - 1 - x, h - 1 - y)
        if d == 0 or min(x, w - 1 - x) + min(y, h - 1 - y) == 2: return INK
        if not pr and y >= h - 3: return C(r, lip) if y == h - 2 else C(r, max(0, b - 1))
        if y == 1: return C(r, b + 2 + k) if not pr else C(r, max(0, b - 1))
        if x in (3, w - 4) and 3 <= y < h - 4 and (y - 3) % 4 < 2: return thread
        if x == 1: return C(r, b + 1 + k)
        return C(r, b + k)
    return paint(w, h, ins, col)
def slip(state):
    """A quiet tool: a paper label with cut top corners and a shaded foot."""
    w, h = 14, 16; k = {'normal': 2, 'hover': 4, 'pressed': 1}[state]
    def ins(x, y): return not (min(x, w - 1 - x) + y < 2) and not (min(x, w - 1 - x) + (h - 1 - y) < 1)
    def col(x, y):
        if x in (0, w - 1) or y in (0, h - 1) or min(x, w - 1 - x) + y == 2: return C('wood_dark', 2)
        if y == 1: return C('ui_paper', 4)
        if state != 'pressed' and y == h - 2: return C('sand', 3)
        if state != 'pressed' and y == h - 3: return C('ui_paper', 1)
        if x == 1: return C('ui_paper', 4)
        return C('ui_paper', k)
    return paint(w, h, ins, col)
for st in ('normal', 'hover', 'pressed'):
    P['key_gold_' + st] = brass(st); P['key_walnut_' + st] = stitched('leather', 1, st, C('straw', 3), 0); P['key_ghost_' + st] = stitched('wood_dark', 1, st, C('wood_dark', 3), 0); P['key_paper_' + st] = slip(st)


def pill_on():
    """The chosen one of a few: dyed cloth held down by a gold thread along its foot."""
    w, h = 14, 16
    def ins(x, y): return min(x, w - 1 - x) + min(y, h - 1 - y) >= 2
    def col(x, y):
        if x in (0, w - 1) or y in (0, h - 1) or min(x, w - 1 - x) + min(y, h - 1 - y) == 2: return INK
        if y == 1: return C('cloth_green', 0)
        if y == h - 2: return C('gold', 3)
        return C('cloth_green', 1)
    return paint(w, h, ins, col)
P['pill_on'] = pill_on()


# ---- the wax seal: closes a window
def seal(state):
    w = h = 20; r = random.Random(4); b = {'normal': 1, 'hover': 2, 'pressed': 1}[state]; im = new(w=w, h=h); px = im.load()
    rad = [8.6 + .9 * math.sin(a * 2.1 + 1) + .5 * math.sin(a * 5) for a in [k * math.tau / 72 for k in range(72)]]
    for y in range(h):
        for x in range(w):
            dx, dy = x - 9.5, y - 9.5; dd = math.hypot(dx, dy); q = rad[int((math.atan2(dy, dx) % math.tau) / math.tau * 72) % 72]
            if dd > q + .5: continue
            if dd > q - .6: c = INK
            elif dd > q - 1.8: c = C('cloth_red', b + 1) if dx + dy < -2 else C('cloth_red', max(0, b - 1))
            elif 5.2 < dd < 6.3: c = C('cloth_red', max(0, b - 1)) if dx + dy < 0 else C('cloth_red', b + 1)
            else: c = C('cloth_red', b)
            px[x, y] = c
    for i in range(-3, 4):
        for o in (0, 1):
            for sx in (1, -1):
                x = 9 + i * sx + (o if sx > 0 else o); y = 9 + i + 0
                px[x, y] = C('ui_paper', 4)
    return im
for st in ('normal', 'hover', 'pressed'): P['key_red_' + st] = seal(st)


# ---- a pocket in the pack: a dark hollow behind a stitched leather lip. hover: the lip is lit; on: a brass thread; off: nothing in it.
def pocket(state):
    w = h = 20; ins = shape(w, h, 2)
    def col(x, y):
        d = min(x, y, w - 1 - x, h - 1 - y)
        if d == 0 or min(x, w - 1 - x) + min(y, h - 1 - y) == 2: return INK if state != 'off' else C('leather', 0)
        if state == 'off': return C('leather', 1) if d > 1 else (C('leather', 0) if y == 1 or x == 1 else C('leather', 2))
        if d == 1: return {'normal': C('leather', 3 if y == 1 or x == 1 else 1), 'hover': C('leather', 4 if y == 1 or x == 1 else 3), 'on': C('gold', 4)}[state]
        if d == 2: return INK if y == 2 or x == 2 else C('bark', 0)
        if y == 3: return C('ui_walnut', 0)
        return {'normal': C('bark', 0), 'hover': C('bark', 1), 'on': C('wood_dark', 1)}[state]
    return paint(w, h, ins, col)
for st in ('normal', 'hover', 'on', 'off'): P['pocket_' + st] = pocket(st)


# ---- tabs on the fore-edge of the binder and the album
def sidetab(r, on, hov=False):
    w, h = 26, 32; b = 2 if on else (1 if not hov else 2); W = w if on else w - 5
    def ins(x, y): return x < W and not ((W - 1 - x) + min(y, h - 1 - y) < 3)
    def col(x, y):
        if y in (0, h - 1) or x == W - 1 or (W - 1 - x) + min(y, h - 1 - y) == 3: return INK
        if y == 1: return C(r, b + 2)
        if y == h - 2: return C(r, max(0, b - 1))
        if x < 3: return C(r, max(0, b - 1))
        if on and (y in (3, h - 4)) and 5 < x < W - 4 and x % 4 < 2: return C('gold', 4)
        return C(r, b)
    return paint(w, h, ins, col)
for n, r in {'all': 'leather', 'fire': 'cloth_red', 'water': 'cloth_blue', 'nature': 'cloth_green', 'earth': 'cloth_brown', 'storm': 'cloth_yellow', 'frost': 'water_teal', 'shadow': 'cloth_purple', 'crystal': 'cloth_pink', 'slate': 'cloth_navy'}.items():
    for st, on, hv in (('off', 0, 0), ('hover', 0, 1), ('on', 1, 0)): P['side_%s_%s' % (n, st)] = sidetab(r, on, hv)


# ---- a count that waits for you: a small round of red wax, and a ribbon that marks a card in the deck
def dot():
    w = h = 13; im = new(w=w, h=h); d = ImageDraw.Draw(im); d.ellipse([0, 0, 12, 12], fill=INK); d.ellipse([1, 1, 11, 11], fill=C('cloth_red', 2)); d.arc([1, 1, 11, 11], 180, 290, fill=C('cloth_red', 4)); d.arc([1, 1, 11, 11], 20, 130, fill=C('cloth_red', 1)); return im
P['dot'] = dot()
def ribbon(r):
    im = new(w=9, h=17); d = ImageDraw.Draw(im); d.polygon([(0, 0), (8, 0), (8, 16), (4, 12), (0, 16)], fill=INK); d.polygon([(1, 0), (7, 0), (7, 13), (4, 10), (1, 13)], fill=C(r, 2)); d.line([(1, 0), (1, 13)], fill=C(r, 3)); return im
P['ribbon_deck'] = ribbon('cloth_red'); P['ribbon_sale'] = ribbon('gold'); P['ribbon_new'] = ribbon('cloth_blue')


# ---- the covers of the other windows: cloth-bound boards round a page, brass at the corners, the edges of the pages showing
def cover(r, b, page=('ui_paper', 2)):
    n = 56; im = new(w=n, h=n); q = ImageDraw.Draw(im); q.rounded_rectangle([0, 0, n - 1, n - 1], 3, fill=INK); q.rounded_rectangle([1, 1, n - 2, n - 2], 2, fill=C(r, b)); q.line([(3, 1), (n - 4, 1)], fill=C(r, b + 2)); q.line([(1, 3), (1, n - 4)], fill=C(r, b + 1)); q.line([(3, n - 2), (n - 4, n - 2)], fill=C(r, max(0, b - 1))); q.line([(n - 2, 3), (n - 2, n - 4)], fill=C(r, max(0, b - 1)))
    dith(im, (3, 3, n - 6, n - 6), C(r, max(0, b - 1)), .06, 2); dith(im, (3, 3, n - 6, n - 6), C(r, b + 1), .04, 5)
    for x in range(16, n - 16, 6): rect(im, x, 4, 3, 1, C('straw', 2)); rect(im, x, n - 5, 3, 1, C('straw', 2))
    for y in range(16, n - 16, 6): rect(im, 4, y, 1, 3, C('straw', 2)); rect(im, n - 5, y, 1, 3, C('straw', 2))
    for cx, cy, fx, fy in ((0, 0, 1, 1), (n - 1, 0, -1, 1), (0, n - 1, 1, -1), (n - 1, n - 1, -1, -1)): corner(im, cx, cy, fx, fy, 13)
    m = 8; rect(im, m, m, n - 2 * m, n - 2 * m, INK); rect(im, m + 1, m + 1, n - 2 * m - 2, n - 2 * m - 2, C(page[0], page[1] - 2)); rect(im, m + 1, m + 1, n - 2 * m - 4, n - 2 * m - 4, C(page[0], page[1] - 1)); rect(im, m + 1, m + 1, n - 2 * m - 6, n - 2 * m - 6, C(page[0], page[1]))
    rect(im, m + 1, m + 1, n - 2 * m - 6, 1, C('fur_cream', 1)); rect(im, m + 1, m + 1, 1, n - 2 * m - 6, C('fur_cream', 1)); return im
COVER = {'green': ('cloth_green', 1), 'red': ('cloth_red', 1), 'navy': ('cloth_navy', 2), 'purple': ('cloth_purple', 1), 'teal': ('cloth_teal', 1), 'brown': ('leather', 1)}
for n, (r, b) in COVER.items():
    P['shell_' + n] = cover(r, b)
    bd = new(w=48, h=26); rect(bd, 0, 0, 48, 26, C(r, b)); dith(bd, (0, 0, 48, 26), C(r, max(0, b - 1)), .06, 7); dith(bd, (0, 0, 48, 26), C(r, b + 1), .04, 8); rect(bd, 0, 22, 48, 1, C('gold', 2)); rect(bd, 0, 24, 48, 1, C(r, max(0, b - 1))); rect(bd, 0, 25, 48, 1, INK); P['band_' + n] = bd


# ---- plates on the page
def plate(r, b, thread, w=18, h=18):
    ins = shape(w, h, 2)
    def col(x, y):
        d = min(x, y, w - 1 - x, h - 1 - y)
        if d == 0 or min(x, w - 1 - x) + min(y, h - 1 - y) == 2: return INK
        if y == 1: return C(r, b + 2)
        if y == h - 2: return C(r, max(0, b - 1))
        if d == 3 and ((x if y in (3, h - 4) else y) % 4) < 2: return thread
        return C(r, b)
    return paint(w, h, ins, col)
P['leather_head'] = plate('leather', 1, C('straw', 2)); P['leather_side'] = plate('ui_walnut', 1, C('ui_walnut', 1)); P['leather_tip'] = plate('ui_walnut', 1, C('ui_walnut', 1))
P['glass'] = plate('ui_walnut', 1, C('ui_walnut', 1), 12, 12)
def sheet(on):
    """A slip of paper on the page: a lit head, a shadow under its foot. on: a red thread down its side and warmer paper."""
    w, h = 16, 16
    def ins(x, y): return y < h - 1 or 0 < x
    def col(x, y):
        if y == h - 1: return C('sand', 3)
        if x == w - 1 or x == 0: return C('ui_paper', 0) if not on else C('brass', 3)
        if y == 0: return C('ui_paper', 1) if not on else C('brass', 3)
        if y == h - 2: return C('ui_paper', 1) if not on else C('brass', 3)
        if on and x in (1, 2): return C('cloth_red', 2 if x == 1 else 3)
        if y == 1: return C('ui_paper', 4)
        return C('ui_paper', 3) if not on else C('gold', 5)
    return paint(w, h, ins, col)
P['paper_card'] = sheet(False); P['paper_on'] = sheet(True)


# ---- things pinned to the board, and labels
def note(ramp, i, torn, border=None, head=None):
    """A sheet with its shadow under it, 40 x 40 (nine-slice 8; the foot is tiled so a torn edge stays torn)."""
    im = new(w=40, h=40); w, h = 37, 36; q = ImageDraw.Draw(im); s = new(w=40, h=40); rect(s, 3, 4, w, h, (16, 8, 20, 110)); im.alpha_composite(s)
    cut = lambda x: 0 if not torn else (0, 1, 1, 0, 0, 1, 2, 1)[x % 8]
    for x in range(w):
        for y in range(h - cut(x)):
            c = C(ramp, i)
            if y == 0: c = C(ramp, i + 2)
            elif x == 0: c = C(ramp, i + 1)
            elif y >= h - cut(x) - 1 or x == w - 1: c = C(ramp, max(0, i - 1))
            im.putpixel((x, y), c)
    if border: q.rectangle([4, 4, w - 5, h - 5], outline=C(*border))
    return im
P['note'] = note('ui_paper', 2, True); P['note_kraft'] = note('sand', 5, True, ('wood_dark', 1)); P['note_photo'] = note('ui_paper', 3, False); P['note_mint'] = note('cloth_white', 3, True)
def sign(r):
    im = new(w=32, h=28); q = ImageDraw.Draw(im); q.rounded_rectangle([0, 0, 31, 27], 3, fill=INK); q.rounded_rectangle([1, 1, 30, 26], 2, fill=C(r, 1)); q.line([(3, 1), (28, 1)], fill=C(r, 3)); q.line([(3, 26), (28, 26)], fill=C(r, 0)); q.rectangle([3, 3, 28, 24], outline=C('gold', 3))
    for x, y in ((4, 4), (27, 4), (4, 23), (27, 23)): im.putpixel((x, y), C('gold', 5))
    return im
P['sign_green'] = sign('cloth_green'); P['sign_blue'] = sign('cloth_blue'); P['sign_red'] = sign('cloth_red')
def rib(r):
    im = new(w=56, h=34); q = ImageDraw.Draw(im)
    for f in (0, 1):
        pts = [(0, 6), (14, 6), (14, 33), (0, 33), (7, 19)]; pts = pts if not f else [(55 - x, y) for x, y in pts]; q.polygon(pts, fill=C(r, 0), outline=INK)
    rect(im, 9, 0, 38, 29, INK); rect(im, 10, 1, 36, 27, C(r, 1)); rect(im, 10, 1, 36, 1, C(r, 3)); rect(im, 10, 3, 36, 1, C('gold', 3)); rect(im, 10, 25, 36, 1, C('gold', 3)); return im
P['ribbon_wide'] = rib('cloth_purple')
for n, r in (('red', 'cloth_red'), ('blue', 'cloth_blue'), ('gold', 'gold'), ('green', 'cloth_green')): _p = new(w=14, h=14); pin(_p, 5, 5, r); P['pin_' + n] = _p
def jar(ramp, glow):
    """A stoppered jar of essence, 30 x 38, its light in the colour of its rarity."""
    im = new(w=30, h=38); q = ImageDraw.Draw(im); q.ellipse([2, 11, 27, 36], fill=INK); q.ellipse([3, 12, 26, 35], fill=C('ink', 3)); q.ellipse([4, 17, 25, 34], fill=C(ramp, 1)); q.ellipse([5, 17, 23, 31], fill=C(ramp, 2)); q.ellipse([8, 18, 20, 27], fill=C(ramp, 3)); rect(im, 5, 17, 20, 1, C(ramp, 3))
    rect(im, 9, 6, 12, 8, INK); rect(im, 10, 7, 10, 7, C('ink', 3)); rect(im, 8, 6, 14, 3, INK); rect(im, 9, 7, 12, 1, C('slate', 5)); rect(im, 10, 1, 10, 6, INK); rect(im, 11, 2, 8, 5, C('wood', 4)); rect(im, 11, 2, 8, 1, C('wood', 5)); rect(im, 17, 3, 2, 4, C('wood', 2))
    for x, y in ((7, 16), (6, 18), (6, 19), (5, 21), (5, 22), (8, 15)): im.putpixel((x, y), (255, 255, 255, 230))
    for x, y, k in ((13, 22, 1), (18, 26, 0), (10, 27, 0), (16, 19, 0)): rect(im, x, y - k, 1, 1 + 2 * k, C('foam', 2)); rect(im, x - k, y, 1 + 2 * k, 1, C('foam', 2))
    rect(im, 21, 21, 2, 6, C(ramp, 3)); return im
for g, r in enumerate(('steel', 'magic_green', 'magic_blue', 'magic_violet', 'magic_gold')): P['jar_%d' % (g + 1)] = jar(r, 0)
def stick(on):
    """Where a sticker goes in the album: a dotted outline, or the white border of one that is stuck down."""
    w, h = 30, 36; im = new(w=w, h=h); q = ImageDraw.Draw(im)
    if on: rect(im, 1, 2, 29, 34, (60, 36, 24, 70)); rect(im, 0, 0, 29, 34, C('ui_paper', 4)); q.rectangle([0, 0, 28, 33], outline=C('ui_paper', 1)); rect(im, 0, 0, 29, 1, C('ui_paper', 4))
    else:
        rect(im, 0, 0, 29, 34, C('fur_cream', 2))
        for x in range(0, 29, 4): rect(im, x, 0, 2, 1, C('sand', 2)); rect(im, x, 33, 2, 1, C('sand', 2))
        for y in range(0, 34, 4): rect(im, 0, y, 1, 2, C('sand', 2)); rect(im, 28, y, 1, 2, C('sand', 2))
    return im
P['stick_on'] = stick(True); P['stick_off'] = stick(False)
def index(on):
    """An index card sticking out of the album's side, 40 x 20 (nine-slice 6)."""
    im = new(w=40, h=20); q = ImageDraw.Draw(im); q.polygon([(3, 0), (39, 0), (39, 19), (3, 19), (0, 16), (0, 3)], fill=INK); q.polygon([(4, 1), (39, 1), (39, 18), (4, 18), (1, 15), (1, 4)], fill=C('ui_paper', 3 if on else 1)); q.line([(4, 1), (39, 1)], fill=C('ui_paper', 4 if on else 2)); q.line([(4, 18), (39, 18)], fill=C('ui_paper', 1 if on else 0)); return im
P['index_on'] = index(True); P['index_off'] = index(False)


# ---- the heads-up display
def track(w, h, tip):
    """The dark channel a bar runs in, cut to a point at its far end, with a brass edge under it."""
    im = new(w=w, h=h); q = ImageDraw.Draw(im); m = h // 2; pts = [(0, 0), (w - 1 - tip, 0), (w - 1, m), (w - 1 - tip, h - 1), (0, h - 1)]
    q.polygon(pts, fill=C('ink', 0), outline=INK); q.polygon([(0, 1), (w - 2 - tip, 1), (w - 3, m), (w - 2 - tip, h - 2), (0, h - 2)], fill=C('ui_walnut', 0)); q.line([(0, 1), (w - 2 - tip, 1)], fill=C('ink', 1)); return im
P['hud_hp'] = track(124, 13, 6); P['hud_mp'] = track(92, 9, 4)
def medal():
    """The brass ring round your portrait, 42 x 42, with the plate your level is stamped on under it."""
    im = new(w=42, h=46); px = im.load()
    for y in range(42):
        for x in range(42):
            dx, dy = x - 20.5, y - 20.5; d = math.hypot(dx, dy); lit = dx + dy < 0
            if d > 20.9 or d < 15.2: continue
            if d > 19.9 or d < 16.1: c = INK
            elif d > 19: c = C('brass', 5) if lit else C('brass', 1)
            elif d > 17: c = C('brass', 3) if lit else C('brass', 2)
            else: c = C('brass', 1) if lit else C('brass', 4)
            px[x, y] = c
    q = ImageDraw.Draw(im); q.polygon([(11, 32), (30, 32), (30, 41), (26, 45), (15, 45), (11, 41)], fill=C('brass', 2), outline=INK); q.polygon([(13, 34), (28, 34), (28, 40), (25, 43), (16, 43), (13, 40)], fill=C('ui_walnut', 0)); q.line([(12, 33), (29, 33)], fill=C('gold', 5)); return im
P['hud_medal'] = medal()
def taskslip():
    """What to do next: a slip of paper with a pointed end, 40 x 22 (nine-slice 8, 5, 14, 5)."""
    im = new(w=40, h=22); q = ImageDraw.Draw(im); q.polygon([(2, 3), (29, 3), (39, 12), (29, 21), (2, 21)], fill=(16, 8, 20, 90)); q.polygon([(0, 0), (28, 0), (38, 10), (28, 19), (0, 19)], fill=C('ui_paper', 2), outline=INK); q.line([(1, 1), (27, 1)], fill=C('ui_paper', 4)); q.line([(1, 18), (27, 18)], fill=C('ui_paper', 0)); return im
P['hud_task'] = taskslip()
def belt():
    """Your belt: thick leather with a stitched edge, 36 x 30 (nine-slice 12, 6, 12, 6, tiled)."""
    im = new(w=36, h=30); q = ImageDraw.Draw(im); q.rounded_rectangle([0, 0, 35, 29], 4, fill=INK); q.rounded_rectangle([1, 1, 34, 27], 3, fill=C('leather', 1)); q.line([(4, 1), (31, 1)], fill=C('leather', 3)); q.line([(4, 28), (31, 28)], fill=C('leather', 0))
    for x in range(12, 24, 4): rect(im, x, 3, 2, 1, C('straw', 2)); rect(im, x, 25, 2, 1, C('straw', 2))
    for x in (5, 29): rect(im, x, 13, 2, 3, C('brass', 4)); rect(im, x, 13, 1, 1, C('gold', 5)); rect(im, x, 16, 2, 1, C('brass', 0))
    return im
P['hud_belt'] = belt()
def pouch(on):
    """A loop on the belt that holds one thing, 24 x 24 (nine-slice 4)."""
    im = new(w=24, h=24); q = ImageDraw.Draw(im); q.rounded_rectangle([0, 0, 23, 23], 2, fill=INK); q.rounded_rectangle([1, 1, 22, 22], 1, fill=C('brass', 3 if on else 2)); q.line([(2, 1), (21, 1)], fill=C('brass', 5 if on else 4)); q.line([(1, 2), (1, 21)], fill=C('brass', 4)); q.line([(2, 22), (21, 22)], fill=C('brass', 0)); rect(im, 3, 3, 18, 18, INK); rect(im, 4, 4, 16, 16, C('ui_walnut', 0)); rect(im, 4, 4, 16, 1, INK); return im
P['hud_pouch'] = pouch(False); P['hud_pouch_on'] = pouch(True)
def bossbar():
    """The frame of a boss's health: dark iron with a brass claw at each end, 60 x 17 (nine-slice 18, 5, 18, 5)."""
    im = new(w=60, h=17); q = ImageDraw.Draw(im); rect(im, 9, 2, 42, 13, INK); rect(im, 10, 3, 40, 11, C('brass', 2)); rect(im, 10, 3, 40, 1, C('brass', 5)); rect(im, 10, 13, 40, 1, C('brass', 0)); rect(im, 11, 5, 38, 7, INK)
    for f in (0, 1):
        g = lambda pts: [(59 - x, y) for x, y in pts] if f else pts
        q.polygon(g([(0, 8), (10, 0), (14, 0), (11, 8), (14, 16), (10, 16)]), fill=C('brass', 3), outline=INK); q.line(g([(2, 8), (10, 1)]), fill=C('brass', 5)); q.polygon(g([(5, 8), (8, 5), (11, 8), (8, 11)]), fill=C('cloth_red', 2), outline=INK); im.putpixel(g([(8, 7)])[0], C('cloth_red', 4))
    return im
P['hud_boss'] = bossbar()
def notice():
    """A notice: a paper slip with a red thread down its side and its shadow under it, 24 x 22 (nine-slice 7, 4, 6, 6)."""
    im = new(w=24, h=22); rect(im, 2, 3, 22, 19, (16, 8, 20, 90)); rect(im, 0, 0, 22, 19, INK); rect(im, 1, 1, 20, 17, C('ui_paper', 2)); rect(im, 1, 1, 20, 1, C('ui_paper', 4)); rect(im, 1, 17, 20, 1, C('ui_paper', 0)); rect(im, 1, 1, 3, 17, C('cloth_red', 2)); rect(im, 1, 1, 1, 17, C('cloth_red', 3)); return im
P['hud_notice'] = notice()
def shopsign(on):
    """The sign on the shop's door, hung on a cord, 74 x 46."""
    im = new(w=74, h=46); q = ImageDraw.Draw(im); q.line([(36, 1), (12, 15)], fill=INK, width=3); q.line([(37, 1), (61, 15)], fill=INK, width=3); q.line([(36, 1), (12, 15)], fill=C('straw', 3)); q.line([(37, 1), (61, 15)], fill=C('straw', 3)); rect(im, 34, 0, 6, 4, INK); rect(im, 35, 0, 4, 3, C('brass', 4))
    r = 'cloth_green' if on else 'cloth_red'; q.rounded_rectangle([0, 14, 73, 45], 4, fill=INK); q.rounded_rectangle([1, 15, 72, 44], 3, fill=C('wood', 3)); q.line([(4, 15), (69, 15)], fill=C('wood', 5)); q.rounded_rectangle([4, 18, 69, 41], 2, fill=INK); q.rounded_rectangle([5, 19, 68, 40], 1, fill=C(r, 1)); q.line([(6, 19), (67, 19)], fill=C(r, 0)); q.rectangle([7, 21, 66, 38], outline=C('gold', 3))
    for x in (12, 61): rect(im, x - 1, 15, 3, 3, C('brass', 4)); im.putpixel((x, 16), INK)
    return im
P['sign_open'] = shopsign(True); P['sign_closed'] = shopsign(False)


def main():
    order = sorted(P, key=lambda k: (-P[k].height, k)); W = 256; x = y = rh = 0; at = {}
    for k in order:
        i = P[k]
        if x + i.width > W: x = 0; y += rh + 1; rh = 0
        at[k] = [x, y, i.width, i.height]; x += i.width + 1; rh = max(rh, i.height)
    sheet_ = new(w=W, h=y + rh)
    for k, (a, b, w, h) in at.items(): sheet_.paste(P[k], (a, b))
    sheet_.save(ROOT + 'assets/ui/kit2.png'); json.dump(at, open(ROOT + 'data/uikit2.json', 'w')); print(len(P), 'pieces', sheet_.size)
if __name__ == '__main__': main()
