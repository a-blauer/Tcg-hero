# 1.18.0: the pages of the shop's stations and of the town as real things: a rack of pigeonholes, an auction stage, a grader's desk. Each picture fills a
# window's page from edge to edge (609 x 305; 278 of it with the action bar under it), and the game lays the rest on it by hand (src/desk.gd).
#   python3 art280_desks.py            paints everything again: assets/ui/desk_<name>.png, and the loose pieces into assets/ui/desk280.png with data/desk280.json
#   python3 art280_desks.py <names>    only those pages; "pieces" for the loose ones. PREVIEW=<folder> writes copies there, twice the size
# Painted with the drawing kit of the hero's book (art170_kit.py), in the palette, lit from the top left. No words: the game writes them.
import sys
from art170_kit import *

W, H, HF = 609, 305, 278
OUT = ROOT + 'assets/ui/'
PIECES = {}


def page(ramp='wood_dark', base=1, seed=3, plank=30, vertical=False): return wood(W, H, seed, plank, ramp, base, vertical)
def keep(im, name):
    im.convert('RGB').save(OUT + 'desk_%s.png' % name)
    if os.environ.get('PREVIEW'): im.convert('RGB').resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.environ['PREVIEW'] + '/desk_%s.png' % name)
    print('page', name)
def lights(im, cx, cy, rs, a=12, sy=.7, col=(255, 200, 120)): lamplight(im, cx, cy, rs, col, a, sy)
def foot_shade(im, y=HF - 5): shade(im, 0, y, W, 5, 26); shade(im, 0, y + 3, W, 2, 30)
def line(im, x, y, w, ramp, i): rect(im, x, y, w, 1, C(ramp, i))


# ---------------------------------------------------------------- things most pages are made of
def board(im, x, y, w, h, ramp='wood', base=2, seed=1, vertical=False):
    """One dressed board: an ink line round it, lit along its top, shaded along its foot, grain inside."""
    if w < 3 or h < 3: return
    b = wood(w - 2, h - 2, seed, max(h, w) + 4, ramp, base, vertical); rect(im, x, y, w, h, INK); over(im, b, x + 1, y + 1)
    line(im, x + 1, y + 1, w - 2, ramp, base + 2); rect(im, x + 1, y + 1, 1, h - 2, C(ramp, base + 1)); line(im, x + 1, y + h - 2, w - 2, ramp, max(0, base - 2)); rect(im, x + w - 2, y + 1, 1, h - 2, C(ramp, max(0, base - 1)))
def hole(im, x, y, w, h, ramp='ui_walnut', base=1, deep=7):
    """The inside of a pigeonhole or a shelf: dark, darker under the board over it and along its left side."""
    rect(im, x, y, w, h, C(ramp, base)); s = random.Random(x * 7 + y)
    for k in range(3, h - 2, 5):
        px = s.randint(0, 12)
        while px < w - 6: L = s.randint(8, 34); line(im, x + px, y + k, min(L, w - px - 1), ramp, base - 1); px += L + s.randint(10, 40)
    for k in range(deep): shade(im, x, y + k, w, 1, 120 - k * 16, (12, 6, 14))
    for k in range(4): shade(im, x + k, y, 1, h, 70 - k * 16, (12, 6, 14))
    line(im, x, y + h - 1, w, ramp, min(4, base + 1))
def plate(w, h=12, ramp='brass'):
    """A brass name plate with a screw at either end."""
    o = new(w=w, h=h); d = ImageDraw.Draw(o); d.rectangle([0, 0, w - 1, h - 1], fill=INK); rect(o, 1, 1, w - 2, h - 2, C(ramp, 4)); line(o, 1, 1, w - 2, ramp, 5); line(o, 1, h - 2, w - 2, ramp, 2); rect(o, w - 2, 1, 1, h - 2, C(ramp, 2))
    for x in (0, w - 1):
        for y in (0, h - 1): o.putpixel((x, y), T)
    return o
def engraved(im, x, y, w, h=16, ramp='wood_dark', i=1):
    """A flat strip let into a board, to write on: no grain runs through the words."""
    rect(im, x, y, w, h, C(ramp, i)); line(im, x, y, w, ramp, max(0, i - 1)); rect(im, x, y, 1, h, C(ramp, max(0, i - 1))); line(im, x, y + h - 1, w, ramp, i + 2)
def nail(im, x, y, ramp='brass'): rect(im, x, y, 3, 3, INK); rect(im, x, y, 2, 2, C(ramp, 3)); rect(im, x, y, 1, 1, C(ramp, 5))
def velvet(w, h, ramp='cloth_green', base=1, seed=2):
    """A velvet mat: a fine nap, a line of gold thread inside its edge."""
    o = new(C(ramp, base), w, h); r = random.Random(seed); px = o.load()
    for y in range(h):
        for x in range(w):
            if (x * 7 + y * 13) % 41 == 0: px[x, y] = C(ramp, base + 1)
            elif (x * 11 + y * 5) % 37 == 0: px[x, y] = C(ramp, base - 1)
    return o
def mat(w, h, ramp='cloth_green', base=1, thread=True):
    o = new(INK, w, h); over(o, velvet(w - 2, h - 2, ramp, base), 1, 1); line(o, 1, 1, w - 2, ramp, base + 1); line(o, 1, h - 2, w - 2, ramp, max(0, base - 1))
    if thread: ImageDraw.Draw(o).rectangle([4, 4, w - 5, h - 5], outline=C('gold', 2))
    for x in (0, w - 1):
        for y in (0, h - 1): o.putpixel((x, y), T)
    return o


# ================================================================ the Letter Box: a rack of ten pigeonholes over a writing desk
def letters():
    im = page('wood_dark', 1, 5, 34); lights(im, 300, 210, [340, 250, 170], 11); shade(im, 0, 0, W, 118, 60)
    # the rack: five across, two down, a brass plate under each
    board(im, 4, 0, 601, 114, 'wood', 2, 9); cw, gap, x0 = 113, 5, 11
    for r in range(2):
        for c in range(5):
            x = x0 + c * (cw + gap); y = 5 + r * 54; rect(im, x - 1, y - 1, cw + 2, 40, INK); hole(im, x, y, cw, 38, 'ui_walnut', 1); rect(im, x, y + 38, cw, 1, C('wood', 4)); drop(im, plate(cw - 8), x + 4, y + 40, 80, 1, 1)
    for x in (6, 599):
        for y in (3, 108): nail(im, x, y)
    for k in range(5): shade(im, 0, 114 + k, W, 1, 90 - k * 17)
    # the desk under it: a leather blotter with stitched corners
    bl = new(w=597, h=158); rect(bl, 0, 0, 597, 158, INK); over(bl, hide(597, 158, 'cloth_green', 1, 3, 4, ('gold', 2), 4, .018)); drop(im, bl, 6, 119, 100, 0, 2)
    for cx, cy, fx, fy in ((6, 119, 1, 1), (602, 119, -1, 1), (6, 276, 1, -1), (602, 276, -1, -1)): corner(im, cx, cy, fx, fy, 14)
    foot_shade(im); keep(im, 'letters')


# ================================================================ the Card Press: a drying line, a shelf of inks, and the iron bed of the press with a sheet on it
def drying(im, x, y, w, h, head=22, foot=6, seed=3):
    """A drying frame against a dark wall: a board along its head to write on, and the wall behind the lines."""
    o = new(w=w, h=h); board(o, 0, 0, w, h, 'wood_dark', 2, seed); rect(o, 5, head, w - 10, h - head - foot, INK); hole(o, 6, head + 1, w - 12, h - head - foot - 2, 'ui_walnut', 1, 9)
    engraved(o, 6, 2, w - 12, head - 4, 'wood_dark', 1)
    for cx in (3, w - 5):
        for cy in (3, h - 5): nail(o, cx, cy)
    drop(im, o, x, y, 110, 1, 3)
def iron(im, x, y, w, h):
    """The bed of the press: a cast plate with a planed edge and bolts."""
    o = new(w=w, h=h); rect(o, 0, 0, w, h, INK); rect(o, 1, 1, w - 2, h - 2, C('iron', 2)); r = random.Random(w)
    for _ in range(w * h // 60): rect(o, r.randint(2, w - 4), r.randint(2, h - 3), r.randint(1, 3), 1, C('iron', r.choice([1, 1, 3])))
    line(o, 1, 1, w - 2, 'iron', 5); line(o, 1, 2, w - 2, 'iron', 4); rect(o, 1, 1, 1, h - 2, C('iron', 4)); rect(o, w - 2, 1, 1, h - 2, C('iron', 0)); line(o, 1, h - 2, w - 2, 'iron', 0); line(o, 1, h - 3, w - 2, 'iron', 1)
    ImageDraw.Draw(o).rectangle([5, 5, w - 6, h - 6], outline=C('iron', 1)); line(o, 6, 6, w - 12, 'iron', 3)
    for cx in (w - 12,):
        for cy in (8, h - 12): rect(o, cx, cy, 5, 5, INK); rect(o, cx, cy, 4, 4, C('brass', 2)); rect(o, cx, cy, 3, 1, C('brass', 5)); rect(o, cx, cy, 1, 3, C('brass', 4))
    drop(im, o, x, y, 120, 1, 3)
def press_sheet(im, x, y, w, h):
    """An uncut sheet on the bed, with crop marks at its corners and a color bar along its foot."""
    o = new(w=w, h=h); rect(o, 0, 0, w, h, INK); rect(o, 1, 1, w - 2, h - 2, C('ui_paper', 4)); r = random.Random(5)
    for _ in range(90): rect(o, r.randint(2, w - 4), r.randint(2, h - 4), r.randint(1, 3), 1, C('ui_paper', 3))
    line(o, 1, h - 2, w - 2, 'ui_paper', 2); rect(o, w - 2, 1, 1, h - 2, C('ui_paper', 2))
    for cx, dx in ((3, 1), (w - 4, -1)):
        for cy, dy in ((3, 1), (h - 4, -1)): rect(o, min(cx, cx + dx * 4), cy, 5, 1, C('stone', 1)); rect(o, cx, min(cy, cy + dy * 4), 1, 5, C('stone', 1))
    drop(im, o, x, y, 110, 1, 2)
def press():
    im = page('wood_dark', 1, 8, 30); lights(im, 300, 150, [330, 240, 160], 11); drying(im, 4, 26, 366, 152)
    # the shelf of inks
    rect(im, 4, 183, 366, 58, INK); board(im, 4, 183, 366, 58, 'wood', 2, 6); rect(im, 9, 187, 356, 42, INK); hole(im, 10, 188, 354, 40, 'ui_walnut', 1, 7); board(im, 2, 228, 370, 9, 'wood', 3, 8)
    for k in range(4): shade(im, 4, 237 + k, 366, 1, 90 - k * 22)
    iron(im, 376, 26, 229, 209); press_sheet(im, 383, 46, 144, 180); foot_shade(im); keep(im, 'press')
def proofs():
    im = page('wood_dark', 1, 11, 30); lights(im, 300, 150, [330, 240, 160], 11); drying(im, 4, 26, 442, 248, 22, 27, 5)
    o = new(w=153, h=248); board(o, 0, 0, 153, 248, 'wood_dark', 2, 4); rect(o, 4, 4, 145, 219, INK); over(o, velvet(143, 217, 'cloth_navy', 0, 4), 5, 5)
    for k in range(6): shade(o, 5, 5 + k, 143, 1, 100 - k * 16)
    drop(im, o, 452, 26, 110, 1, 3); foot_shade(im); keep(im, 'proofs')


# ================================================================ the Display Case and the Singles Binder, and the page they are filled from
def ring(im, x, y):
    """A binder ring seen from the front, 15 wide: it goes from one page to the next."""
    o = new(w=15, h=9); d = ImageDraw.Draw(o); d.arc([0, 0, 14, 12], 180, 360, fill=INK); d.arc([1, 1, 13, 11], 180, 360, fill=C('steel', 4)); d.arc([1, 2, 13, 12], 180, 360, fill=C('steel', 3)); d.arc([2, 3, 12, 11], 180, 360, fill=INK)
    for q in (0, 12): rect(o, q, 6, 3, 3, INK); rect(o, q + 1, 6, 1, 2, C('steel', 1))
    over(im, o, x, y)
def leaf(im, x, y, w, h, seed=1):
    """A page of a binder."""
    o = new(w=w, h=h); rect(o, 0, 0, w, h, INK); rect(o, 1, 1, w - 2, h - 2, C('ui_paper', 3)); r = random.Random(seed)
    for _ in range(w * h // 200): rect(o, r.randint(2, w - 5), r.randint(2, h - 3), r.randint(1, 4), 1, C('ui_paper', r.choice([2, 4])))
    line(o, 1, 1, w - 2, 'ui_paper', 4); line(o, 1, h - 2, w - 2, 'ui_paper', 1); rect(o, w - 2, 1, 1, h - 2, C('ui_paper', 2)); drop(im, o, x, y, 80, 1, 2)
def side_page(im, ramp):
    """The binder at the right of either: its cover, its rings and one page."""
    cv = new(w=232, h=273); rect(cv, 0, 0, 232, 273, INK); over(cv, hide(230, 271, ramp, 1, 7, 5, ('gold', 2), 4, .018), 1, 1); drop(im, cv, 374, 3, 110, 1, 3); leaf(im, 386, 6, 217, 267, 4)
    for y in (40, 100, 160, 220): ring(im, 377, y)
def case():
    im = page('wood_dark', 1, 21, 30); lights(im, 190, 100, [330, 240, 160], 11); o = new(w=366, h=192); board(o, 0, 0, 366, 192, 'wood', 2, 5); engraved(o, 7, 3, 352, 15, 'wood', 1); rect(o, 5, 20, 356, 156, INK); over(o, velvet(354, 154, 'cloth_red', 0, 9), 6, 21)
    for r in range(2):                                                 # a glass shelf on brass pins, and the dark over it
        y = 21 + r * 76
        for k in range(8): shade(o, 6, y + k, 354, 1, 120 - k * 14, (12, 6, 14))
        rect(o, 6, y + 71, 354, 5, INK); line(o, 6, y + 71, 354, 'ice', 3); line(o, 6, y + 72, 354, 'ice', 1); rect(o, 6, y + 73, 354, 2, C('steel', 0))
        for x in range(26, 354, 88): rect(o, x, y + 73, 7, 3, C('brass', 3)); line(o, x, y + 73, 7, 'brass', 5)
    for k in range(4): shade(o, 6 + k, 21, 1, 154, 90 - k * 20, (12, 6, 14)); shade(o, 359 - k, 21, 1, 154, 60 - k * 14, (12, 6, 14))
    for cx in (2, 361):
        for cy in (3, 186): nail(o, cx, cy)
    line(o, 6, 178, 354, 'wood', 4); line(o, 6, 183, 354, 'wood', 1); drop(im, o, 4, 2, 110, 1, 3); side_page(im, 'cloth_green'); foot_shade(im); keep(im, 'case')
def singles():
    im = page('wood_dark', 1, 23, 30); lights(im, 190, 120, [330, 240, 160], 11); cv = new(w=367, h=223); rect(cv, 0, 0, 367, 223, INK); over(cv, hide(365, 221, 'cloth_navy', 1, 9, 5, ('gold', 2), 4, .018), 1, 1); drop(im, cv, 4, 2, 110, 1, 3)
    leaf(im, 10, 23, 171, 198, 6); leaf(im, 193, 23, 171, 198, 8)
    for k in range(5): shade(im, 180 - k, 24, 1, 195, 60 - k * 12); shade(im, 194 + k, 24, 1, 195, 50 - k * 10)
    for y in (44, 88, 132, 176): ring(im, 180, y)
    side_page(im, 'cloth_green'); foot_shade(im); keep(im, 'singles')


# ================================================================ the stock, a bedroom's chest, and the bin of finished cards
def buckle(im, x, y, h=22):
    """A strap with a brass buckle, hanging down from the top edge."""
    o = new(w=14, h=h); rect(o, 0, 0, 14, h, INK); over(o, hide(12, h - 1, 'leather', 2, x), 1, 0); rect(o, 1, 0, 1, h - 1, C('leather', 4)); rect(o, 2, h - 14, 10, 9, INK); ImageDraw.Draw(o).rectangle([2, h - 14, 11, h - 6], outline=C('brass', 4)); rect(o, 3, h - 13, 8, 1, C('brass', 5)); rect(o, 6, h - 13, 2, 7, C('brass', 2)); drop(im, o, x, y, 90, 1, 2)
def open_bag(im, x=4, y=24, w=214, h=251):
    """Your bag, open and lying flat: a stitched rim, a dark lining, a strap over either corner."""
    o = new(w=w, h=h); d = ImageDraw.Draw(o); d.rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=INK); b = hide(w - 2, h - 2, 'leather', 2, 5, 6, ('ui_paper', 1), 3, .02); m = Image.new('L', (w - 2, h - 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 3, h - 3], 6, fill=255); o.paste(b, (1, 1), m)
    engraved(o, 8, 2, w - 16, 17, 'leather', 0); rect(o, 6, 20, w - 12, h - 25, INK); rect(o, 7, 21, w - 14, h - 27, C('ui_walnut', 1)); r = random.Random(3)
    for _ in range(420): rect(o, r.randint(8, w - 12), r.randint(22, h - 9), r.randint(1, 3), 1, C('ui_walnut', r.choice([0, 2])))
    for k in range(7): shade(o, 7, 21 + k, w - 14, 1, 130 - k * 18, (12, 6, 14))
    drop(im, o, x, y, 120, 1, 3)
def stock():
    im = page('wood_dark', 1, 31, 30); lights(im, 300, 150, [330, 240, 160], 10); open_bag(im)
    o = new(w=383, h=251); board(o, 0, 0, 383, 251, 'wood', 2, 5); engraved(o, 7, 3, 369, 15, 'wood', 1); rect(o, 5, 20, 373, 226, INK); hole(o, 6, 21, 371, 224, 'ui_walnut', 1, 9)
    for x in (127, 247): rect(o, x, 21, 1, 224, C('ui_walnut', 0))
    for cx in (2, 378):
        for cy in (3, 124, 245): nail(o, cx, cy)
    drop(im, o, 222, 24, 120, 1, 3); foot_shade(im); keep(im, 'stock')
def chest():
    im = page('wood', 1, 33, 26); lights(im, 300, 150, [330, 240, 160], 10); open_bag(im, 4, 4, 214, 271)
    o = new(w=383, h=271); board(o, 0, 0, 383, 271, 'wood', 1, 7); engraved(o, 80, 4, 232, 15, 'wood', 0); rect(o, 10, 22, 363, 239, INK); over(o, velvet(361, 237, 'cloth_green', 0, 5), 11, 23)
    for k in range(9): shade(o, 11, 23 + k, 361, 1, 120 - k * 13, (12, 6, 14)); (shade(o, 11 + k, 23, 1, 237, 70 - k * 8, (12, 6, 14)) if k < 7 else None)
    for x in (62, 314):                                                # iron bands over the rim, and iron at the corners
        for y in (0, 261): rect(o, x, y, 16, 10 if y else 22, INK); rect(o, x + 1, y + (0 if y else 1), 14, 9 if y else 20, C('iron', 2)); rect(o, x + 1, y + (0 if y else 1), 1, 9 if y else 20, C('iron', 4)); rect(o, x + 7, y + 4, 2, 2, C('iron', 5))
    for cx, cy in ((0, 0), (371, 0), (0, 259), (371, 259)):
        rect(o, cx, cy, 12, 12, INK); rect(o, cx + 1, cy + 1, 10, 10, C('iron', 2)); line(o, cx + 1, cy + 1, 10, 'iron', 4); rect(o, cx + 1, cy + 1, 1, 10, C('iron', 4)); rect(o, cx + 5, cy + 5, 2, 2, C('iron', 5))
    drop(im, o, 222, 4, 130, 1, 3); foot_shade(im); keep(im, 'chest')
def bin_cards():
    im = page('wood_dark', 1, 37, 30); lights(im, 300, 150, [330, 240, 160], 11); o = new(w=442, h=248); board(o, 0, 0, 442, 248, 'wood', 2, 8); engraved(o, 7, 3, 428, 17, 'wood', 1); rect(o, 5, 21, 432, 222, INK); over(o, velvet(430, 220, 'cloth_green', 0, 3), 6, 22)
    for k in range(8): shade(o, 6, 22 + k, 430, 1, 120 - k * 14, (12, 6, 14)); shade(o, 6 + k, 22, 1, 220, 60 - k * 7, (12, 6, 14))
    for cx in (2, 437):
        for cy in (3, 242): nail(o, cx, cy)
    drop(im, o, 4, 26, 110, 1, 3); o = new(w=153, h=248); board(o, 0, 0, 153, 248, 'wood_dark', 2, 4); rect(o, 4, 4, 145, 219, INK); over(o, velvet(143, 217, 'cloth_navy', 0, 4), 5, 5)
    for k in range(6): shade(o, 5, 5 + k, 143, 1, 100 - k * 16)
    drop(im, o, 452, 26, 110, 1, 3); foot_shade(im); keep(im, 'bin_cards')


# ================================================================ the Crafting Table: a board of kinds, a rail of grades, and the bench under them
def craft():
    im = page('wood_dark', 1, 41, 30); lights(im, 340, 100, [330, 240, 160], 11)
    b = wood(W, 176, 45, 26, 'wood', 2); im.paste(b.convert('RGBA') if im.mode == 'RGBA' else b, (0, 102)); rect(im, 0, 100, W, 2, INK); line(im, 0, 102, W, 'wood', 5); line(im, 0, 103, W, 'wood', 4)
    for k in range(6): shade(im, 0, 104 + k, W, 1, 46 - k * 8)
    o = new(w=122, h=250); board(o, 0, 0, 122, 250, 'wood_dark', 2, 9, True); rect(o, 3, 3, 116, 244, C('wood_dark', 1)); ImageDraw.Draw(o).rectangle([3, 3, 118, 246], outline=C('wood_dark', 0)); line(o, 4, 246, 115, 'wood_dark', 4); rect(o, 118, 4, 1, 243, C('wood_dark', 3)); drop(im, o, 4, 26, 120, 2, 3)
    o = new(w=475, h=78); board(o, 0, 0, 475, 78, 'wood_dark', 2, 12); rect(o, 3, 3, 469, 72, C('ui_walnut', 1)); ImageDraw.Draw(o).rectangle([3, 3, 471, 74], outline=C('ui_walnut', 0)); line(o, 4, 74, 468, 'wood_dark', 4)
    for y in range(9, 74, 8):
        for x in range(9, 470, 8): rect(o, x, y, 2, 2, C('ink', 1)); rect(o, x, y + 2, 2, 1, C('ui_walnut', 3))
    drop(im, o, 130, 26, 120, 2, 3); foot_shade(im); keep(im, 'craft')


# ================================================================ the shop's own pages: the door and the counter, the street, the workshop, the drawing board
def today():
    im = new(w=W, h=H); d_ = damask(W, 210, 'cloth_green'); im.paste(d_, (0, 0)); over(im, wood(W, H - 206, 51, 26, 'wood_dark', 2), 0, 206); lights(im, 300, 60, [330, 240, 160], 9)
    rect(im, 0, 200, W, 2, INK); rect(im, 0, 202, W, 4, C('wood_dark', 3)); line(im, 0, 202, W, 'wood_dark', 4); rect(im, 0, 206, W, 1, INK)
    for k in range(6): shade(im, 0, 207 + k, W, 1, 60 - k * 10)
    # the door: a frame, a pane with the street in it, two panels and a handle, the bell over it
    o = new(w=126, h=200); board(o, 0, 0, 126, 200, 'wood_dark', 2, 61, True); rect(o, 9, 7, 108, 193, INK); board(o, 10, 8, 106, 191, 'wood', 2, 62, True); rect(o, 18, 14, 90, 94, INK); sky = C('water', 6); rect(o, 19, 15, 88, 92, C('ice', 2))
    for y in range(92): rect(o, 19, 15 + y, 88, 1, C('ice', 3 if y > 58 else 2 if y > 24 else 1))
    dr = ImageDraw.Draw(o)
    for x, h, c in ((19, 34, 1), (36, 44, 2), (60, 30, 1), (82, 40, 2)): rect(o, x, 107 - h, 24 if x < 82 else 25, h, C('sandstone', c)); dr.polygon([(x - 1, 107 - h), (x + 12, 96 - h), (x + 25, 107 - h)], fill=C('rust', c)); rect(o, x + 5, 112 - h, 4, 5, C('light_warm', 1)); rect(o, x + 14, 112 - h, 4, 5, C('light_warm', 1))
    rect(o, 18, 14, 90, 94, T) if False else None
    for x in (62,): rect(o, x, 15, 2, 92, C('wood', 1)); rect(o, x, 15, 1, 92, C('wood', 3))
    rect(o, 19, 60, 88, 2, C('wood', 1)); line(o, 19, 60, 88, 'wood', 3)
    for k in range(4): shade(o, 19, 15 + k, 88, 1, 90 - k * 22)
    for x in (20, 66): rect(o, x, 172, 40, 20, INK); rect(o, x + 1, 173, 38, 18, C('wood', 1)); line(o, x + 1, 190, 38, 'wood', 4); rect(o, x + 38, 173, 1, 18, C('wood', 4))
    rect(o, 18, 113, 90, 52, C('wood', 1)); ImageDraw.Draw(o).rectangle([18, 113, 107, 164], outline=C('wood', 0)); rect(o, 109, 116, 6, 16, INK); rect(o, 110, 117, 4, 14, C('brass', 3)); rect(o, 110, 117, 1, 14, C('brass', 5)); drop(im, o, 7, 4, 120, 2, 0)
    rect(im, 60, 0, 1, 8, C('steel', 1)); o = new(w=16, h=13); dd = ImageDraw.Draw(o); dd.pieslice([1, 0, 14, 16], 180, 360, fill=C('brass', 3), outline=INK); rect(o, 0, 8, 16, 3, INK); rect(o, 1, 9, 14, 1, C('brass', 4)); rect(o, 6, 11, 4, 2, C('brass', 2)); rect(o, 5, 3, 2, 4, C('brass', 5)); over(im, o, 104, 0)
    # the clipboard
    o = new(w=238, h=272); board(o, 0, 0, 238, 272, 'wood', 3, 64, True); rect(o, 8, 14, 222, 252, (30, 14, 8, 120)); rect(o, 7, 12, 222, 252, C('ui_paper', 4)); r = random.Random(6)
    for _ in range(260): rect(o, r.randint(8, 224), r.randint(13, 260), r.randint(1, 4), 1, C('ui_paper', 3))
    line(o, 7, 263, 222, 'ui_paper', 1); rect(o, 228, 12, 1, 252, C('ui_paper', 2)); rect(o, 86, 2, 66, 16, INK); rect(o, 87, 3, 64, 14, C('steel', 3)); line(o, 87, 3, 64, 'steel', 5); line(o, 87, 16, 64, 'steel', 1); rect(o, 104, 6, 30, 5, C('steel', 1)); line(o, 104, 10, 30, 'steel', 4); drop(im, o, 137, 2, 130, 2, 4)
    slate(im, 383, 3, 221, 156); foot_shade(im); keep(im, 'today')
def marketing():
    im = page('wood_dark', 1, 71, 30); lights(im, 300, 150, [330, 240, 160], 11)
    # the window onto the street: a frame, the sky, roofs across the way and the pavement; the game puts your front and the people in it
    o = new(w=318, h=214); board(o, 0, 0, 318, 214, 'wood', 2, 72); rect(o, 5, 5, 308, 204, INK); q = new(w=306, h=202); r = random.Random(12)
    for y in range(202): rect(q, 0, y, 306, 1, C('ice', 3 if y > 96 else 2 if y > 40 else 1))
    for x, y, w in ((20, 18, 46), (120, 9, 60), (236, 22, 44)):
        for k, dx in enumerate((8, 3, 0, 5)): rect(q, x + dx, y + k * 2, w - dx * 2, 2, C('foam', 2 if k < 2 else 1))
    dr = ImageDraw.Draw(q); x = -14
    while x < 306:
        w = r.randint(34, 52); h = r.randint(64, 104); c = r.randint(1, 3); rect(q, x, 172 - h, w, h, C('sandstone', c)); rect(q, x + w - 2, 172 - h, 2, h, C('sandstone', c - 1)); dr.polygon([(x - 3, 172 - h), (x + w // 2, 150 - h), (x + w + 3, 172 - h)], fill=C('rust', r.randint(1, 3)))
        for yy in range(180 - h, 156, 18):
            for xx in range(x + 6, x + w - 8, 13): rect(q, xx, yy, 6, 8, C('wood_dark', 1)); rect(q, xx + 1, yy + 1, 4, 6, C('light_warm', 0) if r.random() < .4 else C('water', 3))
        x += w + 1
    over(q, new((236, 226, 214, 70), 306, 172), 0, 0); rect(q, 0, 172, 306, 30, C('stone_warm', 3)); line(q, 0, 172, 306, 'stone_warm', 5); line(q, 0, 173, 306, 'stone_warm', 1)
    for y in range(176, 202, 6):
        xx = -(y * 5) % 17
        while xx < 306: L = r.randint(10, 17); rect(q, xx, y, L - 1, 5, C('stone_warm', r.choice([2, 3, 3, 4]))); line(q, xx, y, L - 2, 'stone_warm', 4); xx += L
    over(o, q, 6, 6); drop(im, o, 8, 6, 120, 2, 3); o = new(w=318, h=74); board(o, 0, 0, 318, 74, 'wood_dark', 2, 74); engraved(o, 4, 4, 310, 66, 'wood_dark', 1); drop(im, o, 8, 225, 100, 1, 3)
    corkboard(im, 334, 197, 268, 102, 6); foot_shade(im, 300); keep(im, 'marketing')
def production():
    im = page('wood', 1, 81, 28); lights(im, 300, 150, [330, 240, 160], 10); o = new(w=599, h=20); board(o, 0, 0, 599, 20, 'wood_dark', 2, 82); engraved(o, 4, 2, 591, 16, 'wood_dark', 1); drop(im, o, 5, 4, 100, 1, 2); foot_shade(im, 300); keep(im, 'production')
def plans():
    """A drawing board, with a T-square along its head and brass pins."""
    im = page('wood', 2, 91, 32); lights(im, 300, 150, [330, 240, 160], 10)
    for x, y in ((2, 2), (603, 2), (2, 299), (603, 299)): nail(im, x, y)
    for k in range(5): shade(im, 0, 25 + k, W, 1, 40 - k * 8)
    foot_shade(im, 300); keep(im, 'plans')


# ================================================================ Staff and Operations: the board with its hooks, Mill Row, the door, the contracts
def pegs(im, x, y, w, h, ramp='ui_walnut'):
    """A pegboard in a wooden frame."""
    o = new(w=w, h=h); board(o, 0, 0, w, h, 'wood_dark', 2, 12); rect(o, 3, 3, w - 6, h - 6, C(ramp, 1)); ImageDraw.Draw(o).rectangle([3, 3, w - 4, h - 4], outline=C(ramp, 0)); line(o, 4, h - 4, w - 7, 'wood_dark', 4)
    for yy in range(8, h - 6, 8):
        for xx in range(8, w - 6, 8): rect(o, xx, yy, 2, 2, C('ink', 1)); rect(o, xx, yy + 2, 2, 1, C(ramp, 3))
    drop(im, o, x, y, 110, 1, 3)
def staff():
    im = page('wood_dark', 1, 101, 30); lights(im, 300, 150, [330, 240, 160], 11); pegs(im, 4, 3, 250, 296); engraved(im, 9, 6, 240, 19, 'ui_walnut', 0); rect(im, 9, 246, 240, 49, C('ui_walnut', 1)); line(im, 9, 246, 240, 'ui_walnut', 3); foot_shade(im, 300); keep(im, 'staff')
def cobbles(w, h, seed=2, ramp='stone_warm'):
    q = new(C(ramp, 3), w, h); r = random.Random(seed)
    for y in range(0, h, 6):
        xx = -(y * 5) % 17 - 17
        while xx < w: L = r.randint(10, 17); rect(q, xx, y, L - 1, 5, C(ramp, r.choice([2, 3, 3, 4]))); line(q, max(0, xx), y, L - 2, ramp, 4); xx += L
    return q
def millrow():
    """Mill Row seen from across the street: sky, roofs far off, a hedge and the pavement the six buildings stand on."""
    im = page('wood_dark', 1, 111, 30); lights(im, 300, 220, [330, 240, 160], 11); o = new(w=601, h=119); board(o, 0, 0, 601, 119, 'wood', 2, 112); rect(o, 4, 4, 593, 111, INK); q = new(w=591, h=109); r = random.Random(14); dr = ImageDraw.Draw(q)
    for y in range(109): rect(q, 0, y, 591, 1, C('ice', 3 if y > 52 else 2 if y > 22 else 1))
    for x, y, w in ((60, 20, 46), (230, 12, 60), (420, 22, 44), (530, 14, 40)):
        for k, dx in enumerate((8, 3, 0, 5)): rect(q, x + dx, y + k * 2, w - dx * 2, 2, C('foam', 2 if k < 2 else 1))
    x = -10
    while x < 591:                                                     # roofs far off
        w = r.randint(22, 40); h = r.randint(8, 24); c = r.randint(2, 3); rect(q, x, 74 - h, w, h, C('slate', c)); dr.polygon([(x - 2, 74 - h), (x + w // 2, 64 - h), (x + w + 2, 74 - h)], fill=C('slate', c - 1)); x += w + r.randint(-2, 6)
    for x in range(591): h = 9 + int(2 * math.sin(x * .21) + 2 * math.sin(x * .087)); rect(q, x, 74 - h, 1, h, C('leaf_dark', 2)); rect(q, x, 74 - h, 1, 1, C('leaf_dark', 4)); (rect(q, x, 70, 1, 4, C('leaf_dark', 1)))
    over(q, cobbles(591, 36, 5), 0, 73); line(q, 0, 73, 591, 'stone_warm', 5); line(q, 0, 74, 591, 'stone_warm', 1); over(o, q, 5, 5); engraved(o, 8, 5, 584, 14, 'wood', 1); drop(im, o, 4, 23, 120, 1, 3); foot_shade(im, 300); keep(im, 'millrow')
def door():
    """Your own front step early in the morning: the wall, the door, and a pallet on the pavement for the crates."""
    im = page('wood_dark', 1, 121, 30); lights(im, 430, 150, [330, 240, 160], 11); o = new(w=306, h=272); board(o, 0, 0, 306, 272, 'wood', 2, 122); rect(o, 5, 5, 296, 262, INK); q = new(w=294, h=260); over(q, bricks(294, 200), 0, 0)
    rect(q, 0, 0, 294, 12, C('wood_dark', 2)); line(q, 0, 12, 294, 'wood_dark', 0); line(q, 0, 0, 294, 'wood_dark', 4)
    for k in range(8): shade(q, 0, 13 + k, 294, 1, 100 - k * 12)
    dd = new(w=76, h=140); board(dd, 0, 0, 76, 140, 'wood_dark', 2, 123, True); board(dd, 7, 7, 62, 133, 'wood', 2, 124, True); rect(dd, 14, 14, 48, 50, INK)
    for y in range(48): rect(dd, 15, 15 + y, 46, 1, C('light_warm', 0 if y > 30 else 1 if y > 12 else 2))
    rect(dd, 37, 15, 2, 48, C('wood', 1)); rect(dd, 15, 38, 46, 2, C('wood', 1)); ImageDraw.Draw(dd).rectangle([14, 74, 61, 126], outline=C('wood', 0), fill=C('wood', 1)); rect(dd, 60, 80, 5, 12, INK); rect(dd, 61, 81, 3, 10, C('brass', 4)); over(q, dd, 12, 62)
    rect(q, 100, 34, 178, 76, INK); rect(q, 101, 35, 176, 74, C('wood_dark', 2)); rect(q, 105, 39, 168, 66, INK)      # the shop window, lit from inside
    for y in range(64): rect(q, 106, 40 + y, 166, 1, C('light_warm', 0 if y > 44 else 1 if y > 18 else 2))
    for x in (146, 190, 234): rect(q, x, 39, 3, 66, C('wood_dark', 2)); rect(q, x, 39, 1, 66, C('wood_dark', 4))
    for x, h in ((112, 18), (122, 22), (156, 16), (170, 26), (200, 20), (212, 15), (244, 24), (256, 18)): rect(q, x, 104 - h, 8, h, C('ui_walnut', 1)); rect(q, x + 1, 105 - h, 6, 2, C('ui_walnut', 3))
    rect(q, 100, 110, 178, 5, C('wood_dark', 3)); line(q, 100, 110, 178, 'wood_dark', 4); over(q, cobbles(294, 62, 9), 0, 200); line(q, 0, 199, 294, 'stone_warm', 5); line(q, 0, 200, 294, 'stone_warm', 1); rect(q, 8, 198, 84, 8, INK); rect(q, 9, 199, 82, 6, C('stone', 3)); line(q, 9, 199, 82, 'stone', 5)
    rect(q, 100, 248, 190, 9, INK)                                       # the pallet
    for k in range(3): rect(q, 101 + k * 80, 252, 28, 4, C('wood', 1))
    rect(q, 101, 249, 188, 3, C('wood', 3)); line(q, 101, 249, 188, 'wood', 4); over(o, q, 6, 6); drop(im, o, 7, 26, 120, 1, 3); foot_shade(im, 300); keep(im, 'door')
def contracts():
    im = page('wood_dark', 1, 131, 30); lights(im, 300, 150, [330, 240, 160], 11); corkboard(im, 4, 26, 601, 273, 8); foot_shade(im, 300); keep(im, 'contracts')


# ================================================================ the shops of the town: each keeper behind their own counter
def shelf(q, x, y, w, ramp='wood_dark'): rect(q, x, y, w, 4, INK); rect(q, x, y, w, 3, C(ramp, 3)); line(q, x, y, w, ramp, 4); shade(q, x, y + 4, w, 3, 60)
def bottle(q, x, y, h, ramp, w=7): rect(q, x, y - h, w, h, INK); rect(q, x + 1, y - h + 1, w - 2, h - 2, C(ramp, 2)); rect(q, x + 1, y - h + 1, 1, h - 2, C(ramp, 4)); rect(q, x + 2, y - h - 3, w - 4, 4, INK); rect(q, x + 3, y - h - 3, max(1, w - 6), 3, C('bark_pale', 3))
def star(q, cx, cy, r, ramp='gold', lit=4):
    """A five-pointed star with a lit side to every arm."""
    d = ImageDraw.Draw(q); pt = lambda k, rr: (cx + rr * math.sin(math.pi * k / 5), cy - rr * math.cos(math.pi * k / 5)); out = [pt(k, r if k % 2 == 0 else r * .44) for k in range(10)]; d.polygon(out, fill=C(ramp, lit - 1), outline=INK)
    for k in range(0, 10, 2): d.polygon([(cx, cy), out[(k - 1) % 10], out[k]], fill=C(ramp, lit)); d.line([out[(k - 1) % 10], out[k]], fill=INK)
def cup(w, h, ramp='gold'):
    """A cup with two handles on a foot, w x h."""
    o = new(w=w, h=h); d = ImageDraw.Draw(o); b = round(h * .55); m = w // 2; a = max(3, round(w * .2)); hw = max(3, w // 5)
    for x0, x1 in ((0, a + hw), (w - 1 - a - hw, w - 1)): d.ellipse([x0, 2, x1, b - 2], outline=INK, width=3 if w > 20 else 2); (d.ellipse([x0 + 1, 3, x1 - 1, b - 3], outline=C(ramp, 3)) if w > 20 else None)
    d.polygon([(a - 1, 0), (w - a, 0), (w - a - 1, round(b * .6)), (m + 2, b), (m - 3, b), (a, round(b * .6))], fill=INK); rect(o, a, 1, w - 2 * a, 2, C(ramp, 5))
    for y in range(3, b):
        t = (y - 3) / max(1, b - 3); half = (w / 2 - a) * (1 if t < .5 else math.sqrt(max(0, 1 - ((t - .5) * 2) ** 2))); x0, x1 = round(w / 2 - half), round(w / 2 + half)
        for x in range(x0, x1): u = (x - x0) / max(1, x1 - x0); rect(o, x, y, 1, 1, C(ramp, 5 if .16 < u < .3 else 4 if u < .45 else 3 if u < .75 else 2))
    rect(o, m - 2, b, 4, h - b - 4, INK); rect(o, m - 1, b, 2, h - b - 4, C(ramp, 3)); rect(o, m - 2 - h // 9, h - 5, 4 + 2 * (h // 9), 5, INK); rect(o, m - 1 - h // 9, h - 4, 2 + 2 * (h // 9), 3, C(ramp, 3)); rect(o, m - 1 - h // 9, h - 4, 2 + 2 * (h // 9), 1, C(ramp, 5)); return o
def inn_wall(q, kind, r):
    d = ImageDraw.Draw(q); w, h = q.size; g = h - 114                    # g: how much taller than it used to be; what stands on the floor goes down with it
    if kind == 'smith':
        over(q, bricks(w, h, 'slate', 2, 4)); d.pieslice([8, 22 + g, 56, 78 + g], 180, 360, fill=INK); rect(q, 8, 50 + g, 49, 60, INK); d.pieslice([12, 26 + g, 52, 74 + g], 180, 360, fill=C('coal', 0)); rect(q, 12, 50 + g, 41, 60, C('coal', 0))
        for x in range(14, 51):                                          # tongues of flame, pale at the root and red at the tips
            t = (x - 14) / 36; hh = int((8 + 15 * abs(math.sin(x * .52)) + r.randint(0, 5)) * math.sin(max(.12, min(1, t * 1.1)) * math.pi * .9 + .15))
            for y in range(max(3, hh)): rect(q, x, 93 + g - y, 1, 1, C('fire', max(1, 5 - int(y * 5 / max(4, hh)))))
        rect(q, 12, 90 + g, 41, 6, C('ember', 1)); lights(q, 32, 78 + g, [70, 50, 32], 26, 1.0, (255, 150, 60)); rect(q, 124, 14, 50, 3, C('iron', 3))
        for k, x in enumerate((130, 142, 154, 166)):
            rect(q, x, 17, 1, 3, C('iron', 4)); rect(q, x - 1, 20, 3, 24, INK); rect(q, x, 20, 1, 23, C('wood', 3) if k % 2 else C('steel', 4)); (rect(q, x - 4, 40, 9, 7, INK), rect(q, x - 3, 41, 7, 5, C('steel', 3 + k % 2))) if k != 2 else (rect(q, x - 3, 20, 7, 3, C('brass', 3)))
    elif kind == 'outfit':
        over(q, damask(w, h, 'cloth_purple', 1)); shelf(q, 6, 38, 50); shelf(q, 6, 66, 50); shelf(q, 6, 94, 50)
        d.rectangle([128, 10, 170, 30], fill=C('wood', 2), outline=INK); [(rect(q, 132 + k * 9, 14, 6, 12, INK), rect(q, 133 + k * 9, 15, 4, 10, C(c, 3)), rect(q, 133 + k * 9, 14, 4, 1, C('wood_light', 3)), rect(q, 133 + k * 9, 25, 4, 1, C('wood_light', 3))) for k, c in enumerate(('petal_red', 'gold', 'cloth_teal', 'petal_blue'))]      # reels of thread
        for row, y in enumerate((38, 66, 94)):
            for k, c in enumerate([('cloth_red', 'cloth_blue', 'gold', 'cloth_green'), ('cloth_teal', 'cloth_pink', 'cloth_navy', 'cloth_orange'), ('cloth_white', 'cloth_purple', 'cloth_brown', 'cloth_teal')][row]): rect(q, 9 + k * 11, y - 18, 10, 18, INK); rect(q, 10 + k * 11, y - 17, 8, 16, C(c, 2)); rect(q, 10 + k * 11, y - 17, 2, 16, C(c, 3)); rect(q, 12 + k * 11, y - 13, 3, 3, C(c, 1))
        G = g + 4; rect(q, 154, 78 + G, 3, 24, C('wood', 2)); d.ellipse([147, 32 + G, 162, 47 + G], fill=C('sand', 3), outline=INK); d.polygon([(140, 48 + G), (169, 48 + G), (165, 84 + G), (144, 84 + G)], fill=C('cloth_navy', 2), outline=INK); rect(q, 154, 49 + G, 2, 34, C('gold', 4)); d.line([(142, 50 + G), (145, 82 + G)], fill=C('cloth_navy', 4)); rect(q, 149, 60 + G, 3, 3, C('gold', 4)); rect(q, 158, 60 + G, 3, 3, C('gold', 4))
    elif kind == 'guild':
        over(q, bricks(w, h, 'stone_warm', 2, 7))
        for x, c in ((10, 'cloth_red'), (146, 'cloth_blue')): d.polygon([(x, 6), (x + 26, 6), (x + 26, 66), (x + 13, 56), (x, 66)], fill=C(c, 2), outline=INK); rect(q, x + 1, 7, 24, 3, C('gold', 4)); rect(q, x + 1, 10, 3, 48, C(c, 3)); d.ellipse([x + 7, 22, x + 19, 34], fill=C('gold', 4), outline=INK); rect(q, x + 11, 26, 4, 4, C(c, 1)); rect(q, x - 2, 4, 31, 3, C('wood', 3))
        for x in (46, 131):                                              # a sword on a peg at each side of the captain
            rect(q, x - 1, 22, 5, 52, INK); d.polygon([(x - 1, 74), (x + 3, 74), (x + 1, 80)], fill=INK); rect(q, x, 23, 3, 51, C('steel', 3)); rect(q, x, 23, 1, 51, C('steel', 5)); rect(q, x + 1, 74, 1, 4, C('steel', 3)); rect(q, x - 6, 18, 15, 5, INK); rect(q, x - 5, 19, 13, 3, C('gold', 3)); line(q, x - 5, 19, 13, 'gold', 5); rect(q, x - 1, 8, 5, 11, INK); rect(q, x, 9, 3, 9, C('leather', 2)); rect(q, x - 1, 5, 5, 5, INK); rect(q, x, 6, 3, 3, C('gold', 4))
    elif kind == 'tavern':
        over(q, wood(w, h, 12, 18, 'wood_dark', 2, True)); shelf(q, 4, 34, 58); shelf(q, 4, 62, 58); shelf(q, 118, 34, 58); shelf(q, 118, 62, 58)
        for sx in (8, 122):
            for row, y in enumerate((34, 62)):
                x = sx
                while x < sx + 48: c = r.choice(['cloth_green', 'cloth_red', 'gold', 'cloth_navy', 'cloth_teal', 'rust']); hh = r.randint(12, 18); bottle(q, x, y, hh, c); x += r.randint(8, 11)
        for x in (2, 134): d.ellipse([x, 70 + g, x + 42, 108 + g], fill=C('wood', 2), outline=INK); d.ellipse([x + 5, 74 + g, x + 37, 104 + g], outline=C('wood', 0)); rect(q, x + 19, 86 + g, 5, 5, C('brass', 4)); d.line([(x + 6, 82 + g), (x + 36, 82 + g)], fill=C('wood', 1)); d.line([(x + 6, 97 + g), (x + 36, 97 + g)], fill=C('wood', 1))
        lights(q, 90, 20, [80, 56, 36], 26, .9, (255, 200, 120))
    elif kind in ('rival', 'exchange'):
        over(q, damask(w, h, 'cloth_teal' if kind == 'rival' else 'cloth_red', 1 if kind == 'rival' else 0))
        for sx in (6, 122):
            for y in (32, 62, 92):
                shelf(q, sx, y, 52)
                for k in range(3): x = sx + 4 + k * 16; c = r.choice(['rarity_common', 'rarity_uncommon', 'rarity_rare', 'rarity_epic', 'rarity_mythic']); rect(q, x, y - 20, 14, 19, INK); rect(q, x + 1, y - 19, 12, 17, C(c, 2)); rect(q, x + 3, y - 17, 8, 8, C(r.choice(['water', 'leaf', 'sandstone', 'crystal_violet']), 4)); rect(q, x + 3, y - 7, 8, 3, C('ui_paper', 4))
    elif kind == 'arena':
        over(q, damask(w, h, 'cloth_purple', 0))
        for x in (0, w - 13): rect(q, x, 0, 13, h, INK); rect(q, x + 1, 0, 11, h, C('marble', 2)); rect(q, x + 1, 0, 3, h, C('marble', 4)); rect(q, x + 6, 0, 1, h, C('marble', 1)); rect(q, x + 9, 0, 1, h, C('marble', 1)); rect(q, x + 11, 0, 1, h, C('marble', 0)); rect(q, x, 9, 13, 5, INK); rect(q, x + 1, 10, 11, 3, C('gold', 3)); line(q, x + 1, 10, 11, 'gold', 5)
        x = 20; d.polygon([(x, 8), (x + 30, 8), (x + 30, 74), (x + 15, 63), (x, 74)], fill=C('cloth_red', 2), outline=INK); rect(q, x + 1, 9, 3, 58, C('cloth_red', 3)); rect(q, x + 26, 9, 3, 58, C('cloth_red', 1)); rect(q, x - 2, 6, 35, 3, INK); rect(q, x - 1, 7, 33, 1, C('gold', 4)); star(q, x + 15, 36, 11, 'gold')
        over(q, cup(30, 38, 'gold'), 130, 28); rect(q, 128, 66, 34, 5, INK); rect(q, 129, 67, 32, 3, C('marble', 4)); rect(q, 132, 71, 26, 40 + g, INK); rect(q, 133, 71, 24, 40 + g, C('marble', 2)); rect(q, 133, 71, 5, 40 + g, C('marble', 3)); rect(q, 153, 71, 4, 40 + g, C('marble', 1)); lights(q, 145, 40, [70, 46, 26], 18, 1.0, (255, 220, 130))
    elif kind == 'bakery':                                               # 1.25.0: cream tiles, a brick oven with its fire lit, loaves and pies on the shelves
        rect(q, 0, 0, w, h, C('fur_cream', 2))
        for y in range(0, h, 13): line(q, 0, y, w, 'fur_cream', 1); [rect(q, x, y, 1, 13, C('fur_cream', 1)) for x in range((y // 13 % 2) * 9, w, 18)]
        rect(q, 0, 78, w, h, C('clay', 1)); rect(q, 0, 78, w, 3, C('wood', 3)); line(q, 0, 78, w, 'wood', 4); line(q, 0, 81, w, 'wood', 0); d.pieslice([116, 24, 190, 98], 180, 360, fill=INK); rect(q, 116, 60, 74, h, INK); bk = bricks(72, h, 'clay', 2, 5); m = Image.new('L', (72, h), 0); md = ImageDraw.Draw(m); md.pieslice([0, 0, 71, 72], 180, 360, fill=255); md.rectangle([0, 36, 71, h], fill=255); q.paste(bk, (117, 25), m)
        d.pieslice([130, 44, 176, 88], 180, 360, fill=INK); rect(q, 130, 65, 47, 36, INK); d.pieslice([133, 47, 173, 85], 180, 360, fill=C('coal', 0)); rect(q, 133, 65, 41, 33, C('coal', 0)); [rect(q, 134 + k * 5, 96 - hh, 4, hh, C('fire', 2 + k % 3)) for k, hh in enumerate((9, 14, 18, 13, 17, 12, 15, 8))]; [rect(q, 135 + k * 5, 97 - hh // 2, 2, hh // 2, C('fire', 5)) for k, hh in enumerate((9, 14, 18, 13, 17, 12, 15, 8))]; rect(q, 128, 98, 50, 5, INK); rect(q, 129, 99, 48, 3, C('stone', 4)); lights(q, 153, 84, [70, 48, 30], 24, 1.0, (255, 160, 70))
        shelf(q, 4, 36, 52); shelf(q, 4, 66, 52)
        for k in range(3): x = 7 + k * 16; d.ellipse([x, 24, x + 14, 37], fill=C('sandstone', 2), outline=INK); d.arc([x + 2, 26, x + 12, 36], 200, 320, fill=C('sandstone', 5)); [line(q, x + 4 + i * 3, 27 + i % 2, 2, 'sandstone', 0) for i in range(3)]
        for k, c in enumerate(('berry', 'leaf_gold')): x = 6 + k * 25; d.polygon([(x, 58), (x + 22, 58), (x + 19, 66), (x + 3, 66)], fill=C('sandstone', 1), outline=INK); d.ellipse([x + 1, 51, x + 21, 61], fill=C(c, 2), outline=INK); [d.line([(x + 4 + i * 5, 53), (x + 7 + i * 5, 59)], fill=C('sandstone', 4)) for i in range(3)]
    elif kind == 'apoth':                                                # 1.25.0: a green wall, bottles row on row, bunches of herbs drying from a rail, a glass still bubbling
        over(q, wood(w, h, 22, 18, 'wood_dark', 1, True)); rect(q, 0, 0, w, h, (22, 74, 54, 120)); rect(q, 0, 6, w, 3, INK); rect(q, 0, 6, w, 2, C('wood', 4))
        for k, (x, c, n) in enumerate(((62, 'leaf', 15), (76, 'petal_violet', 12), (90, 'leaf_dark', 17), (104, 'leaf_gold', 12), (117, 'leaf', 14))): rect(q, x, 8, 1, 6, C('straw', 2)); d.polygon([(x - 1, 13), (x + 2, 13), (x + 6, 13 + n), (x, 17 + n), (x - 5, 13 + n)], fill=C(c, 2), outline=INK); [d.line([(x, 15), (x - 3 + i * 3, 12 + n)], fill=C(c, 3 if i % 2 else 1)) for i in range(3)]
        for sx in (4, 126):
            for row, y in enumerate((40, 70, 100)):
                shelf(q, sx, y, 50); x = sx + 2
                if sx > 100 and row == 2: continue
                while x < sx + 42: c = r.choice(['petal_red', 'magic_green', 'crystal_blue', 'gold', 'petal_violet', 'cloth_teal']); hh = r.randint(10, 17); bottle(q, x, y, hh, c, r.choice([7, 7, 8])); x += r.randint(9, 12)
        x, y = 130, 98; d.ellipse([x, y - 20, x + 20, y], fill=C('magic_green', 2), outline=INK); d.ellipse([x + 3, y - 17, x + 8, y - 11], fill=C('magic_green', 4)); rect(q, x + 8, y - 28, 4, 10, INK); rect(q, x + 9, y - 27, 2, 9, C('ice', 4)); d.line([(x + 10, y - 27), (x + 30, y - 24), (x + 36, y - 10)], fill=INK, width=3); d.line([(x + 10, y - 27), (x + 30, y - 24), (x + 36, y - 10)], fill=C('ice', 3)); d.ellipse([x + 29, y - 12, x + 42, y], fill=C('petal_red', 2), outline=INK); rect(q, x + 32, y - 9, 2, 3, C('petal_red', 4))
    elif kind == 'stable':                                               # 1.25.0: Stride & Sole: boots on the shelves, a map of the road north, rope and a lantern for whoever goes there
        over(q, wood(w, h, 41, 18, 'wood_dark', 2, True)); rect(q, 0, 0, w, h, (30, 44, 84, 90))
        for row, y in enumerate((38, 70, 102)):
            shelf(q, 4, y, 54)
            for k in range(3):
                x = 6 + k * 17; c = (('leather', 'cloth_red', 'cloth_teal'), ('cloth_navy', 'leather', 'cloth_green'), ('cloth_brown', 'cloth_purple', 'leather'))[row][k]
                rect(q, x, y - 15, 8, 12, INK); rect(q, x, y - 7, 14, 7, INK); rect(q, x + 1, y - 14, 6, 11, C(c, 3)); rect(q, x + 1, y - 14, 1, 11, C(c, 4)); rect(q, x + 6, y - 12, 1, 6, C(c, 1)); rect(q, x + 1, y - 6, 12, 4, C(c, 3)); rect(q, x + 8, y - 6, 4, 1, C(c, 4)); rect(q, x + 1, y - 3, 12, 1, C(c, 1)); rect(q, x + 1, y - 2, 12, 1, C('wood_light', 3)); rect(q, x, y - 15, 8, 4, INK); rect(q, x + 1, y - 14, 6, 2, C('fur_cream', 3 if k % 2 else 2))
        d.rectangle([123, 8, 170, 68], fill=C('wood', 3), outline=INK); rect(q, 126, 11, 42, 55, INK); rect(q, 127, 12, 40, 53, C('ui_paper', 3)); rect(q, 127, 12, 40, 1, C('ui_paper', 5))
        for x, y, a, b, c in ((129, 52, 16, 9, 'leaf'), (146, 44, 18, 9, 'reed'), (131, 34, 15, 8, 'leaf_gold'), (148, 26, 15, 9, 'water'), (133, 17, 16, 8, 'ice')): d.ellipse([x, y, x + a, y + b], fill=C(c, 3))
        pts = [(137, 57), (143, 52), (153, 49), (150, 42), (139, 39), (141, 33), (153, 31), (152, 25), (142, 22)]
        for i in range(len(pts) - 1):
            for t in range(0, 4, 2): u = t / 4; rect(q, round(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u), round(pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u), 2, 1, C('leaf_red', 1))
        d.line([(139, 18), (143, 22)], fill=C('leaf_red', 2), width=2); d.line([(143, 18), (139, 22)], fill=C('leaf_red', 2), width=2)
        rect(q, 122, 76, 52, 4, INK); rect(q, 123, 77, 50, 2, C('wood', 4))                                           # a rail with pegs
        for x in (133, 158): rect(q, x, 79, 3, 5, INK); rect(q, x + 1, 79, 1, 4, C('brass', 4))
        for k in range(3): d.ellipse([125 + k, 83 + k, 145 - k, 113 - k * 2], outline=INK if k == 0 else C('straw', 4 - k))                  # rope
        d.ellipse([128, 86, 142, 109], outline=INK); [d.line([(125 + (i % 2) * 17, 90 + i * 4), (128 + (i % 2) * 14, 92 + i * 4)], fill=C('straw', 1)) for i in range(5)]
        rect(q, 153, 84, 13, 3, INK); rect(q, 154, 85, 11, 1, C('brass', 4)); rect(q, 151, 87, 17, 19, INK); rect(q, 152, 88, 15, 17, C('brass', 2)); rect(q, 154, 90, 11, 13, C('fire', 3)); rect(q, 157, 93, 5, 9, C('fire', 5)); rect(q, 152, 88, 15, 1, C('brass', 5)); rect(q, 159, 90, 1, 13, C('brass', 1)); lights(q, 159, 96, [54, 38, 24], 20, 1.0, (255, 190, 100))
    elif kind == 'market':
        for y in range(h): rect(q, 0, y, w, 1, C('ice', 3 if y > 60 else 2 if y > 28 else 1))
        for k in range(12): c = 'cloth_red' if k % 2 else 'cloth_white'; d.polygon([(k * 15, 0), (k * 15 + 15, 0), (k * 15 + 15, 26), (k * 15 + 7, 32), (k * 15, 26)], fill=C(c, 3 if k % 2 else 4)); rect(q, k * 15, 24, 1, 5, C(c, 1))
        rect(q, 0, 0, w, 3, C('wood', 3)); rect(q, 4, 28, 4, h, C('wood', 2)); rect(q, w - 8, 28, 4, h, C('wood', 2)); shade(q, 0, 32, w, 4, 50)
        for k, (x, y, bw, c) in enumerate(((22, 78, 26, 'sandstone'), (46, 70, 30, 'clay'), (74, 80, 24, 'stone_warm'), (100, 66, 34, 'sandstone'), (132, 76, 26, 'clay'))): rect(q, x, y, bw, h - y, C(c, 2)); d.polygon([(x - 2, y), (x + bw // 2, y - 12), (x + bw + 1, y)], fill=C('leaf_red' if k % 2 else 'slate', 2)); [rect(q, x + 4 + i * 9, y + 8, 4, 5, C('light_warm', 1)) for i in range((bw - 4) // 9)]      # the roofs of the square behind her
        shade(q, 8, 50, w - 16, h - 50, 46, (190, 220, 240))
        for x in (8, 138):
            rect(q, x, 74 + g, 34, 40, INK); rect(q, x + 1, 75 + g, 32, 38, C('wood_light', 2)); line(q, x + 1, 82 + g, 32, 'wood_light', 0); line(q, x + 1, 89 + g, 32, 'wood_light', 0)
            for k in range(7): c = 'berry' if x < 50 else 'leaf'; d.ellipse([x + 2 + k * 4, 67 + g + (k % 2) * 2, x + 9 + k * 4, 75 + g + (k % 2) * 2], fill=C(c, 2 + k % 2), outline=INK)
ROOM = (178, 160)                                                    # 1.25.0: the keeper's room, tall enough for them at their own size, arms and all (assets/busts, Bust in src/bust.gd): 8, 9 on the page; the counter's edge at 140
def behind_counter(kind, r):
    """The room behind a keeper: its wall, a little dark so that whoever stands before it stands out, light round their head; and the front of the counter
    with a brass plate on it for the name."""
    w, h = ROOM; s = h - 20; q = new(w=w, h=h); inn_wall(q, kind, r); shade(q, 0, 0, w, h, 34 if kind != 'market' else 8); lights(q, w // 2, 62, [150, 112, 78], 9 if kind != 'market' else 4, .9, (255, 214, 150))
    for k in range(7): shade(q, 0, k, w, 1, 96 - k * 13); shade(q, k, 0, 1, h, 60 - k * 8); shade(q, w - 1 - k, 0, 1, h, 60 - k * 8)
    rect(q, 0, s, w, 20, INK); rect(q, 0, s + 1, w, 3, C('wood', 4)); line(q, 0, s + 1, w, 'wood', 5); rect(q, 0, s + 4, w, 16, C('wood', 2)); line(q, 0, s + 4, w, 'wood', 0); line(q, 0, s + 5, w, 'wood', 1); line(q, 0, h - 1, w, 'wood', 1)
    for x in (0, 156): line(q, x + 3, s + 11, 16, 'wood', 1); line(q, x + 6, s + 14, 11, 'wood', 1)
    over(q, plate(136, 15), 21, s + 4); return q
def keeper_panel(kind, r):
    """The keeper's room in its frame, and a plank under it for what they say: 186 x 200."""
    o = new(w=186, h=200); board(o, 0, 0, 186, 200, 'wood', 2, 141); rect(o, 3, 3, 180, 163, INK); over(o, behind_counter(kind, r), 4, 4); engraved(o, 5, 166, 176, 29, 'wood_dark', 1); return o
def shopkeep(kind, right='wood_dark'):
    """A page of a town shop: at the left the keeper's own room with its counter, a plank for the name and a space for a card about you; the rest a counter top."""
    im = page(right, 1, 140 + len(kind), 30); lights(im, 420, 150, [330, 240, 160], 11); r = random.Random(len(kind) * 7); drop(im, keeper_panel(kind, r), 4, 5, 120, 1, 3); return im
def shop_stable():
    im = shopkeep('stable', 'wood')
    for k in range(6): shade(im, 200, 51 + k * 48, 402, 3, 80)          # each pair on a shelf of its own
    foot_shade(im, 300); keep(im, 'shop_stable')
def shop_smith(): im = shopkeep('smith'); foot_shade(im, 300); keep(im, 'shop_smith')
def shop_outfit(): im = shopkeep('outfit'); foot_shade(im, 300); keep(im, 'shop_outfit')
def card_tray(im, lining, behind):
    """A tray of small cards under a head to write on, and beside it the frame for the one looked at whole, with a strip for its price."""
    o = new(w=252, h=294); board(o, 0, 0, 252, 294, 'wood', 2, 152); engraved(o, 6, 3, 240, 18, 'wood', 1); rect(o, 5, 23, 242, 266, INK); over(o, velvet(240, 264, lining, 0, 3), 6, 24)
    for k in range(8): shade(o, 6, 24 + k, 240, 1, 120 - k * 14, (12, 6, 14))
    drop(im, o, 199, 4, 110, 1, 3); o = new(w=153, h=294); board(o, 0, 0, 153, 294, 'wood_dark', 2, 4); rect(o, 4, 4, 145, 232, INK); over(o, velvet(143, 230, behind, 0, 4), 5, 5); engraved(o, 5, 238, 143, 51, 'wood_dark', 1); drop(im, o, 453, 4, 110, 1, 3)
def shop_tavern(): im = shopkeep('tavern'); card_tray(im, 'cloth_green', 'cloth_purple'); foot_shade(im, 300); keep(im, 'shop_tavern')
# 1.24.0: the back table of the Gilded Hand, from the chair across it: whoever plays for the next travel tool sits behind it (art350_rivals.py), the tool lies
# on its cushion, your tries are the tokens beside your cards. src/duel_window.gd lays them on. At the right a sheet of paper in a frame, for the words.
def sconce(q, x, y):
    """A candle in a brass holder on the wall, and its light."""
    lights(q, x + 5, y + 4, [64, 46, 30, 16], 20, 1.0, (255, 190, 100)); rect(q, x, y + 18, 11, 4, INK); rect(q, x + 1, y + 18, 9, 3, C('brass', 3)); line(q, x + 1, y + 18, 9, 'brass', 5); rect(q, x + 3, y + 22, 5, 9, INK); rect(q, x + 4, y + 22, 3, 8, C('brass', 2))
    rect(q, x + 3, y + 8, 5, 10, INK); rect(q, x + 4, y + 9, 3, 9, C('fur_cream', 3)); rect(q, x + 4, y + 9, 1, 9, C('fur_cream', 4)); rect(q, x + 4, y + 2, 3, 6, C('fire', 4)); rect(q, x + 5, y, 1, 7, C('fire', 5)); rect(q, x + 5, y + 5, 1, 2, C('fire', 2))
def duel():
    im = page('wood_dark', 1, 211, 30); r = random.Random(11); w, h = 360, 266; o = new(w=w + 8, h=h + 8); board(o, 0, 0, w + 8, h + 8, 'wood', 2, 212); rect(o, 3, 3, w + 2, h + 2, INK); q = new(w=w, h=h); d = ImageDraw.Draw(q)
    over(q, wood(w, 200, 14, 24, 'wood_dark', 1, True)); rect(q, 0, 0, w, 7, INK); rect(q, 0, 0, w, 6, C('wood', 2)); line(q, 0, 5, w, 'wood', 1)
    for x in (112, 246): rect(q, x, 6, 13, 194, INK); rect(q, x + 1, 6, 11, 194, C('wood', 1)); rect(q, x + 1, 6, 3, 194, C('wood', 2)); rect(q, x + 9, 6, 3, 194, C('wood', 0))
    shelf(q, 8, 58, 92); shelf(q, 8, 96, 92)
    for y in (58, 96):
        x = 13
        while x < 90: c = r.choice(['cloth_green', 'cloth_red', 'gold', 'cloth_navy', 'cloth_teal', 'rust']); hh = r.randint(14, 24); bottle(q, x, y, hh, c); x += r.randint(9, 14)
    rect(q, 284, 26, 56, 44, INK); rect(q, 285, 27, 54, 42, C('gold', 2)); line(q, 285, 27, 54, 'gold', 4); rect(q, 288, 30, 48, 36, INK); rect(q, 289, 31, 46, 34, C('sky_day' if 'sky_day' in PAL else 'ice', 1))      # a picture of the mountains to the north
    d.polygon([(289, 64), (289, 52), (300, 40), (308, 50), (318, 36), (328, 50), (334, 46), (334, 64)], fill=C('slate', 2)); d.polygon([(318, 36), (322, 43), (314, 43)], fill=C('cloth_white', 4)); d.polygon([(300, 40), (304, 46), (296, 46)], fill=C('cloth_white', 4)); rect(q, 289, 60, 46, 5, C('leaf', 1))
    rect(q, 0, 128, w, 5, INK); rect(q, 0, 128, w, 4, C('wood', 2)); line(q, 0, 128, w, 'wood', 3); over(q, wood(w, 66, 15, 40, 'wood_dark', 1, True), 0, 133); shade(q, 0, 133, w, 66, 40); shade(q, 0, 133, w, 3, 60)
    for x in range(12, w, 58): rect(q, x, 140, 44, 50, C('wood_dark', 0)); rect(q, x + 1, 141, 42, 48, C('wood_dark', 1)); line(q, x + 1, 189, 43, 'wood_dark', 3)
    sconce(q, 181, 58); sconce(q, 247, 40); lights(q, 150, 92, [150, 116, 84, 54], 9, .95, (255, 196, 120))
    # the table: its far edge, the cloth, a green mat ruled in gold, the near edge toward you
    rect(q, 0, 197, w, 69, INK); rect(q, 0, 198, w, 68, C('cloth_red', 1)); rect(q, 0, 198, w, 3, C('gold', 3)); line(q, 0, 198, w, 'gold', 4); rect(q, 0, 201, w, 1, C('cloth_red', 0))
    over(q, velvet(w, 60, 'cloth_red', 1, 6), 0, 202); d.polygon([(40, 208), (w - 40, 208), (w - 14, 258), (14, 258)], fill=INK); d.polygon([(41, 209), (w - 41, 209), (w - 15, 257), (15, 257)], fill=C('gold', 3)); d.polygon([(44, 211), (w - 44, 211), (w - 19, 255), (19, 255)], fill=C('cloth_green', 1))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([(44, 211), (w - 44, 211), (w - 19, 255), (19, 255)], fill=255); v = velvet(w, h, 'cloth_green', 1, 9); q.paste(v, (0, 0), m); d.line([(w // 2, 211), (w // 2, 255)], fill=C('gold', 2)); shade(q, 0, 202, w, 5, 60)
    for k in range(9): shade(q, 0, k, w, 1, 80 - k * 9); shade(q, k, 0, 1, h, 60 - k * 7); shade(q, w - 1 - k, 0, 1, h, 60 - k * 7)
    over(o, q, 4, 4); drop(im, o, 3, 2, 120, 1, 3)
    o = new(w=230, h=h + 8); board(o, 0, 0, 230, h + 8, 'wood', 2, 214); rect(o, 4, 4, 222, h, INK); over(o, paper(220, h - 2, 'ui_paper', 3, 0, seed=4, fleck=.006), 5, 5); shade(o, 5, 5, 220, 4, 46); shade(o, 5, 5, 3, h - 2, 30)
    for x, y in ((9, 9), (216, 9), (9, h - 8), (216, h - 8)): nail(o, x, y)
    drop(im, o, 375, 2, 120, 1, 3); foot_shade(im); keep(im, 'duel')


def small_counter(kind, cloth, check):
    """A shop with one thing to sell (457 x 211): the keeper at the left, what they sell on a stand at the right, room under it to buy."""
    w, h = 457, 211; im = new(INK, w, h); over(im, wood(w, h, 170 + len(kind), 30, 'wood', 1), 0, 0); lights(im, 330, 90, [260, 180, 120], 12, .8); drop(im, keeper_panel(kind, random.Random(len(kind) * 7)), 4, 5, 120, 1, 3)
    o = new(w=259, h=112); board(o, 0, 0, 259, 112, 'wood', 2, 171); engraved(o, 6, 3, 247, 17, 'wood', 1); rect(o, 5, 22, 249, 85, INK); v = velvet(247, 83, cloth, 1 if not check else 2, 3)
    if check:                                                            # a baker's cloth, checked
        p = v.load()
        for y in range(83):
            for x in range(247): a, b = (x // 9) % 2, (y // 9) % 2; p[x, y] = C(cloth, 3 if a and b else 2) if a or b else C('cloth_white', 3)
    over(o, v, 6, 23)
    for k in range(8): shade(o, 6, 23 + k, 247, 1, 110 - k * 14, (12, 6, 14))
    d = ImageDraw.Draw(o); d.ellipse([12, 84, 86, 104], fill=(12, 6, 14, 90)); d.ellipse([14, 78, 84, 98], fill=C('wood', 1), outline=INK); d.ellipse([14, 74, 84, 94], fill=C('wood', 3), outline=INK); d.ellipse([19, 77, 79, 91], outline=C('wood', 1)); d.arc([16, 75, 82, 93], 170, 290, fill=C('wood', 5))      # the stand
    drop(im, o, 194, 5, 110, 1, 3); foot_shade(im, h - 5); keep(im, 'shop_' + kind)
def shop_bakery(): small_counter('bakery', 'cloth_red', True)
def shop_apoth(): small_counter('apoth', 'cloth_teal', False)
def shop_guild(): im = shopkeep('guild'); corkboard(im, 196, 3, 409, 296, 9); foot_shade(im, 300); keep(im, 'shop_guild')
def shop_rival():
    im = shopkeep('rival'); o = new(w=405, h=196); board(o, 0, 0, 405, 196, 'wood', 2, 151); engraved(o, 6, 3, 393, 16, 'wood', 1); rect(o, 5, 21, 395, 170, INK); over(o, velvet(393, 168, 'cloth_teal', 0, 3), 6, 22)
    for k in range(8): shade(o, 6, 22 + k, 393, 1, 120 - k * 14, (12, 6, 14))
    drop(im, o, 199, 78, 110, 1, 3); foot_shade(im, 300); keep(im, 'shop_rival')
def shop_exchange(): im = shopkeep('exchange'); card_tray(im, 'cloth_red', 'cloth_navy'); foot_shade(im, 300); keep(im, 'shop_exchange')
def shop_market():
    im = shopkeep('market', 'wood'); d = ImageDraw.Draw(im)
    o = new(w=202, h=272); board(o, 0, 0, 202, 272, 'wood', 2, 153); engraved(o, 6, 3, 190, 16, 'wood', 1); rect(o, 4, 21, 194, 247, INK); over(o, wood(192, 245, 17, 22, 'wood', 1), 5, 22); drop(im, o, 199, 26, 110, 1, 3); slate(im, 205, 149, 190, 144)
    for k in range(14): c = 'cloth_red' if k % 2 else 'cloth_white'; d.polygon([(199 + k * 15, 4), (214 + k * 15, 4), (214 + k * 15, 20), (206 + k * 15, 26), (199 + k * 15, 20)], fill=C(c, 3 if k % 2 else 4), outline=INK)
    rect(im, 197, 2, 213, 4, INK); rect(im, 198, 3, 211, 2, C('wood', 4)); o = new(w=195, h=294); dd = ImageDraw.Draw(o); dd.rounded_rectangle([0, 0, 194, 293], 7, fill=INK); b = hide(193, 292, 'leather', 2, 5, 6, ('ui_paper', 1), 3, .02); m = Image.new('L', (193, 292), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 192, 291], 6, fill=255); o.paste(b, (1, 1), m); engraved(o, 6, 3, 183, 17, 'leather', 0); rect(o, 4, 22, 187, 267, INK); rect(o, 5, 23, 185, 265, C('ui_walnut', 1)); drop(im, o, 409, 4, 110, 1, 3); foot_shade(im, 300); keep(im, 'shop_market')


def shop_arena():
    """The Champions' Hall: the masters' three gilt frames on a purple wall, and the winners' steps with the prize card on the highest."""
    im = shopkeep('arena'); o = new(w=405, h=150); board(o, 0, 0, 405, 150, 'wood_dark', 3, 154); rect(o, 4, 4, 397, 142, INK); q = new(w=395, h=140); over(q, damask(395, 140, 'cloth_purple', 0))
    for x in (0, 255, 384): rect(q, x, 0, 11, 140, INK); rect(q, x + 1, 0, 9, 140, C('marble', 2)); rect(q, x + 1, 0, 3, 140, C('marble', 4)); rect(q, x + 5, 0, 1, 140, C('marble', 1)); rect(q, x + 8, 0, 2, 140, C('marble', 1)); rect(q, x, 8, 11, 4, INK); rect(q, x + 1, 9, 9, 2, C('gold', 4))
    for k in range(3):                                                       # a frame, 72 x 72, and a brass plate under it
        x = 12 + k * 81; f = new(w=72, h=72); rect(f, 0, 0, 72, 72, INK); rect(f, 1, 1, 70, 70, C('gold', 3)); line(f, 1, 1, 70, 'gold', 5); rect(f, 1, 1, 1, 70, C('gold', 4)); line(f, 1, 70, 70, 'gold', 1); rect(f, 70, 1, 1, 70, C('gold', 2)); rect(f, 3, 3, 66, 66, INK); over(f, damask(64, 64, ['leaf_dark', 'cloth_brown', 'cloth_navy'][k], 1 if k else 2), 4, 4); shade(f, 4, 4, 64, 2, 90)
        for cx in (0, 65):
            for cy in (0, 65): rect(f, cx, cy, 7, 7, INK); rect(f, cx + 1, cy + 1, 5, 5, C('gold', 4)); rect(f, cx + 2, cy + 2, 2, 2, C('gold', 5))
        drop(q, f, x, 8, 120, 2, 3); drop(q, plate(72, 15), x, 82, 110, 1, 2)
    fl = 126; rect(q, 266, fl, 118, 14, INK); over(q, parquet(118, 13, 'wood', 2), 266, fl + 1); shade(q, 266, fl + 1, 118, 3, 70)
    for k in range(9): shade(q, 325 - 6 - k * 3, 0, 13 + k * 6, fl, 7, (255, 236, 190))      # a shaft of light on the highest step
    for x, hh, rm in ((268, 52, 'steel'), (345, 43, 'copper'), (306, 66, 'gold')):
        w = 38; y = fl + 8 - hh; rect(q, x, y, w + 1, hh, INK); rect(q, x + 1, y + 1, w - 1, hh - 2, C('marble', 3)); rect(q, x + 1, y + 1, w - 1, 3, C('marble', 4)); line(q, x + 1, y + 4, w - 1, 'marble', 1); rect(q, x + 1, y + 5, 2, hh - 6, C('marble', 4)); rect(q, x + w - 3, y + 5, 3, hh - 6, C('marble', 1))
        d = ImageDraw.Draw(q); d.ellipse([x + 11, y + 7, x + 27, y + 23], fill=INK); d.ellipse([x + 12, y + 8, x + 26, y + 22], fill=C(rm, 2)); d.ellipse([x + 13, y + 9, x + 25, y + 21], fill=C(rm, 4)); d.arc([x + 12, y + 8, x + 26, y + 22], 150, 290, fill=C(rm, 5))
    for k in range(6): shade(q, 0, k, 395, 1, 110 - k * 17)
    over(o, q, 5, 5); drop(im, o, 199, 4, 110, 1, 3); foot_shade(im, 300); keep(im, 'shop_arena')
def prize_card():
    """The Championship's own card, from the back: gold edge, violet field, a star with a shine across it."""
    o = new(w=28, h=38); rect(o, 0, 0, 28, 38, INK); rect(o, 1, 1, 26, 36, C('gold', 4)); line(o, 1, 1, 26, 'gold', 5); line(o, 1, 36, 26, 'gold', 2); rect(o, 3, 3, 22, 32, INK); over(o, damask(20, 30, 'cloth_purple', 1), 4, 4); star(o, 14, 19, 8, 'gold')
    for k in range(30):
        x = 21 - k // 2; y = 4 + k
        for j, c in enumerate(('magic_pink', 'magic_gold', 'magic_teal')):
            if 4 <= x + j * 2 < 24: px = o.getpixel((x + j * 2, y)); q = C(c, 3); o.putpixel((x + j * 2, y), tuple((px[i] + q[i]) // 2 for i in range(3)) + (255,))
    for x in (0, 27):
        for y in (0, 37): o.putpixel((x, y), T)
    return o


# ================================================================ Wren: her nook by the old press, the questions under it, and a desk for the notebook
def wren():
    """1.25.0: she has the room to be seen at her own size; what she is to you is on the board beside her, the questions are under it."""
    im = page('wood_dark', 1, 161, 30); lights(im, 430, 150, [330, 240, 160], 11); r = random.Random(16); o = new(w=240, h=296); board(o, 0, 0, 240, 296, 'wood', 2, 162); rect(o, 4, 4, 232, 150, INK); q = new(w=230, h=148); over(q, damask(230, 148, 'cloth_teal', 1), 0, 0)
    for y in (15, 16): rect(q, 0, y, 154, 1, C('cloth_white', 2) if y == 15 else (10, 6, 14, 120))      # a drying line behind her
    for x, c, w_ in ((3, 'rarity_common', 'leaf'), (20, 'rarity_uncommon', 'water'), (118, 'rarity_epic', 'crystal_violet'), (135, 'rarity_mythic', 'fire')): rect(q, x, 17, 14, 19, INK); rect(q, x + 1, 18, 12, 17, C(c, 2)); rect(q, x + 3, 20, 8, 8, C(w_, 4)); rect(q, x + 3, 30, 8, 3, C('ui_paper', 4)); rect(q, x + 6, 13, 2, 6, C('wood', 4))
    shelf(q, 0, 84, 30)                                                 # her inks, and the wheel of the old press
    for x, c in ((2, 'cloth_blue'), (11, 'cloth_red'), (20, 'gold')): bottle(q, x, 84, 12, c, 8)
    d = ImageDraw.Draw(q); d.ellipse([122, 60, 160, 98], outline=INK, width=6); d.ellipse([123, 61, 159, 97], outline=C('iron', 3), width=4); d.arc([123, 61, 159, 97], 180, 290, fill=C('iron', 5), width=2)
    for a in range(3): u, v = math.cos(a * math.pi / 3 + .3) * 16, math.sin(a * math.pi / 3 + .3) * 16; d.line([(141 - u, 79 - v), (141 + u, 79 + v)], fill=INK, width=5); d.line([(141 - u, 79 - v), (141 + u, 79 + v)], fill=C('iron', 3), width=3)
    d.ellipse([136, 74, 146, 84], fill=C('brass', 3), outline=INK); rect(q, 137, 98, 9, 50, INK); rect(q, 138, 98, 7, 50, C('iron', 2)); rect(q, 138, 98, 2, 50, C('iron', 4))
    shade(q, 0, 0, 230, 148, 30); lights(q, 75, 56, [140, 104, 72], 9, .9, (255, 214, 150))
    for k in range(7): shade(q, 0, k, 230, 1, 96 - k * 13); shade(q, k, 0, 1, 148, 60 - k * 8)
    rect(q, 0, 140, 230, 8, INK); rect(q, 0, 141, 230, 4, C('wood', 4)); line(q, 0, 141, 230, 'wood', 5); rect(q, 0, 145, 230, 3, C('wood', 2)); over(o, q, 5, 5)
    rect(o, 157, 9, 77, 131, INK); rect(o, 158, 10, 75, 129, C('wood', 2)); line(o, 158, 10, 75, 'wood', 4); rect(o, 161, 13, 69, 123, C('wood_dark', 1)); line(o, 161, 13, 69, 'wood_dark', 0); [nail(o, x, y) for x in (159, 229) for y in (11, 135)]
    rect(o, 4, 156, 232, 136, INK); hole(o, 5, 157, 230, 134, 'ui_walnut', 1, 8); drop(im, o, 4, 4, 120, 1, 3); foot_shade(im, 300); keep(im, 'wren')


def envelope():
    o = new(w=50, h=34); d = ImageDraw.Draw(o); rect(o, 0, 0, 50, 34, INK); rect(o, 1, 1, 48, 32, C('ui_paper', 2)); d.polygon([(1, 32), (24, 15), (48, 32)], fill=C('ui_paper', 3)); d.line([(1, 32), (24, 15)], fill=C('ui_paper', 0)); d.line([(48, 32), (25, 15)], fill=C('ui_paper', 0))
    d.polygon([(1, 1), (48, 1), (25, 20), (24, 20)], fill=C('ui_paper', 3)); d.line([(1, 2), (24, 20)], fill=C('sand', 4)); d.line([(48, 2), (25, 20)], fill=C('sand', 3)); line(o, 1, 1, 48, 'ui_paper', 4); line(o, 1, 32, 48, 'ui_paper', 0); return o
def wax(ramp):
    o = new(w=13, h=13); d = ImageDraw.Draw(o); d.ellipse([0, 0, 12, 12], fill=C(ramp, 0)); d.ellipse([1, 1, 11, 11], fill=C(ramp, 2)); d.arc([1, 1, 11, 11], 170, 290, fill=C(ramp, 4)); d.ellipse([3, 3, 9, 9], fill=C(ramp, 1)); return o
def stamp():
    """A postage stamp with its window cut out: 26 x 26, the picture 20 x 20 at (3, 3)."""
    o = new(w=26, h=26); rect(o, 1, 1, 24, 24, C('ui_paper', 4))
    for k in range(0, 26, 4):
        for a, b in ((k + 1, 0), (k + 1, 25), (0, k + 1), (25, k + 1)): rect(o, a, b, 2 if b in (0, 25) else 1, 1 if b in (0, 25) else 2, C('ui_paper', 4))
    rect(o, 2, 2, 22, 22, C('ui_paper', 1)); rect(o, 3, 3, 20, 20, T); return o
def postmark():
    o = new(w=30, h=18); d = ImageDraw.Draw(o); c = C('cloth_navy', 1, 190); d.ellipse([0, 0, 17, 17], outline=c); d.ellipse([3, 3, 14, 14], outline=C('cloth_navy', 1, 120))
    for y in (4, 8, 12): [rect(o, x, y + (1 if (x // 3) % 2 else 0), 1, 1, c) for x in range(18, 30)]
    return o


def quill():
    """An ink bottle with a feather standing in it."""
    o = new(w=54, h=72); d = ImageDraw.Draw(o); r = random.Random(4)
    for k in range(46):                                                # the feather: a curved spine, barbs either side
        t = k / 45; x = 18 + 26 * t + 6 * math.sin(t * 2.2); y = 50 - 46 * t; wd = 1 + 7 * math.sin(min(1, t * 1.15) * math.pi) * (1 if t > .12 else 0)
        for q in range(int(-wd), int(wd * .8) + 1): xx, yy = int(x + q), int(y + abs(q) * .55); (rect(o, xx, yy, 1, 1, C('cloth_white', 4 if q < 0 else 2 if q > wd * .4 else 3)) if 0 <= xx < 54 and 0 <= yy < 72 else None)
    for k in range(52): t = k / 45; x = 18 + 26 * t + 6 * math.sin(t * 2.2); y = 50 - 46 * t; (rect(o, int(x), int(y), 1, 1, C('cloth_brown', 1)) if y >= 0 else None)
    a = o.split()[3]; ink = new(w=54, h=72)
    for y in range(72):
        for x in range(54):
            if a.getpixel((x, y)) == 0 and any(0 <= x + dx < 54 and 0 <= y + dy < 72 and a.getpixel((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): ink.putpixel((x, y), C('ink', 1))
    over(ink, o); o = ink; d = ImageDraw.Draw(o)
    d.rounded_rectangle([6, 48, 31, 70], 4, fill=INK); d.rounded_rectangle([7, 49, 30, 69], 3, fill=C('cloth_navy', 1)); rect(o, 8, 51, 3, 14, C('cloth_navy', 4)); rect(o, 12, 51, 1, 12, C('cloth_navy', 3)); rect(o, 25, 52, 4, 15, C('cloth_navy', 0)); rect(o, 9, 57, 20, 8, C('ui_paper', 3)); rect(o, 9, 64, 20, 1, C('ui_paper', 1))
    rect(o, 11, 43, 16, 6, INK); rect(o, 12, 44, 14, 4, C('brass', 3)); rect(o, 12, 44, 14, 1, C('brass', 5)); rect(o, 16, 44, 6, 1, INK); return o


# ================================================================ the Auction Block: a stage with a curtain, an easel, a slate and a board of past sales
def curtain(im, x, y, w, h, ramp='cloth_red', seed=1):
    r = random.Random(seed); fold = [1, 1, 2, 2, 3, 2, 2, 1, 1, 0, 0]; xx = 0; wd = 15
    while xx < w:
        wd = r.randint(13, 19)
        for k in range(wd):
            if xx + k < w: rect(im, x + xx + k, y, 1, h, C(ramp, fold[min(len(fold) - 1, k * len(fold) // wd)]))
        xx += wd
def valance(im, x, y, w, ramp='cloth_red', n=9, h=13):
    """A swagged pelmet with a gold fringe along the top of a curtain."""
    sw = w / n; d = ImageDraw.Draw(im); rect(im, x, y, w, 5, C(ramp, 1)); line(im, x, y, w, ramp, 3)
    for i in range(n):
        for k in range(int(sw) + 1):
            t = k / sw; dep = int(5 + (h - 5) * math.sin(t * math.pi) ** .7); xx = int(x + i * sw + k)
            if xx >= x + w: continue
            rect(im, xx, y + 1, 1, dep, C(ramp, 2 if t < .55 else 1)); rect(im, xx, y + dep, 1, 2, C('gold', 4 if t < .5 else 2)); rect(im, xx, y + dep + 2, 1, 1, INK); rect(im, xx, y + 1 + int(dep * .45), 1, 1, C(ramp, 3 if t < .5 else 0))
        rect(im, int(x + i * sw) - 1, y, 3, 8, INK); rect(im, int(x + i * sw), y, 1, 7, C('gold', 4))
def slate(im, x, y, w, h, ramp='wood', ink_='ui_slate'):
    """A school slate in a wooden frame, with the ghosts of wiped chalk."""
    o = new(w=w, h=h); board(o, 0, 0, w, h, ramp, 2, w); rect(o, 5, 5, w - 10, h - 10, INK); rect(o, 6, 6, w - 12, h - 12, C(ink_, 0)); r = random.Random(w + h)
    for _ in range(int(w * h / 900)):
        a, b, L = r.randint(9, w - 40), r.randint(9, h - 12), r.randint(10, 28)
        for k in range(L): (rect(o, a + k, b + k // 9, 1, 1, C(ink_, 1)) if a + k < w - 7 else None)
    for k in range(3): shade(o, 6, 6 + k, w - 12, 1, 80 - k * 24)
    for cx in (2, w - 4):
        for cy in (2, h - 4): nail(o, cx, cy)
    drop(im, o, x, y, 110, 2, 3)
def cork(w, h, seed=3):
    r = random.Random(seed); o = new(C('wood', 3), w, h); px = o.load()
    for y in range(h):
        for x in range(w):
            q = r.random()
            if q < .16: px[x, y] = C('wood', 4)
            elif q < .30: px[x, y] = C('wood', 2)
            elif q < .33: px[x, y] = C('wood', 5)
    return o
def corkboard(im, x, y, w, h, seed=3):
    o = new(w=w, h=h); board(o, 0, 0, w, h, 'wood_dark', 3, w); rect(o, 5, 5, w - 10, h - 10, INK); over(o, cork(w - 12, h - 12, seed), 6, 6)
    for k in range(4): shade(o, 6, 6 + k, w - 12, 1, 90 - k * 20); shade(o, 6 + k, 6, 1, h - 12, 60 - k * 14)
    for cx in (2, w - 4):
        for cy in (2, h - 4): nail(o, cx, cy)
    drop(im, o, x, y, 110, 2, 3)
def tray(im, x, y, w, h, ramp='wood', lining='cloth_green', seed=6):
    """A wooden tray lined with cloth, to lay cards in."""
    o = new(w=w, h=h); board(o, 0, 0, w, h, ramp, 2, seed); rect(o, 5, 5, w - 10, h - 10, INK); over(o, velvet(w - 12, h - 12, lining, 1, seed), 6, 6)
    for k in range(5): shade(o, 6, 6 + k, w - 12, 1, 100 - k * 20)
    for k in range(3): shade(o, 6 + k, 6, 1, h - 12, 70 - k * 20)
    drop(im, o, x, y, 100, 1, 2)


def auction():
    im = new(C('cloth_red', 1), W, H); curtain(im, 0, 0, W, 156, seed=5)
    for k in range(26): shade(im, 0, 130 + k, W, 1, k * 4)
    for k in range(18): shade(im, 0, 10 + k, W, 1, 90 - k * 5)
    lights(im, 66, 84, [120, 92, 66], 14, 1.0); valance(im, 0, 0, W)
    over(im, wood(W, 24, 7, 12, 'wood_light', 1), 0, 154); line(im, 0, 154, W, 'wood_light', 3); line(im, 0, 153, W, 'ink', 0); rect(im, 0, 176, W, H - 176, INK); over(im, wood(W, H - 177, 8, 34, 'wood_dark', 1), 0, 177)
    shade(im, 8, 164, 118, 6, 70); d = ImageDraw.Draw(im)                # the easel, and its shadow on the boards
    for a, b in (((24, 0), (8, 172)), ((108, 0), (124, 172))): d.line([a, b], fill=INK, width=7); d.line([a, b], fill=C('wood', 2), width=5); d.line([(a[0] - 1, a[1]), (b[0] - 1, b[1])], fill=C('wood', 4), width=1)
    board(im, 10, 162, 112, 7, 'wood', 3, 3)
    slate(im, 132, 18, 268, 134); corkboard(im, 408, 18, 193, 134)
    tray(im, 4, 180, 150, 96, 'wood', 'cloth_red', 4); tray(im, 158, 180, 447, 96, 'wood', 'cloth_green', 6); foot_shade(im); keep(im, 'auction')
def gavel():
    o = new(w=44, h=34); d = ImageDraw.Draw(o); d.ellipse([2, 24, 34, 33], fill=INK); d.ellipse([3, 24, 33, 31], fill=C('wood', 1)); d.ellipse([3, 22, 33, 29], fill=C('wood', 3), outline=INK); d.arc([5, 23, 31, 27], 180, 300, fill=C('wood', 5))
    d.line([(16, 14), (40, 6)], fill=INK, width=6); d.line([(16, 14), (40, 6)], fill=C('wood', 3), width=4); d.line([(16, 12), (40, 4)], fill=C('wood', 5), width=1)
    d.polygon([(4, 9), (15, 3), (22, 16), (11, 22)], fill=C('wood', 2), outline=INK); d.line([(5, 10), (15, 4)], fill=C('wood', 5)); d.line([(8, 7), (15, 20)], fill=C('brass', 4)); d.line([(12, 5), (19, 18)], fill=C('brass', 4)); return o


# ================================================================ the Grading Desk: a velvet pad under a lamp, a sheet of the grades, a tray of cards
def grading():
    im = page('wood_dark', 1, 13, 34); lights(im, 74, 90, [230, 170, 120], 13, .9); drop(im, mat(136, 168, 'cloth_navy', 1), 6, 6, 110, 2, 3); lights(im, 74, 90, [70, 48], 12, 1.0)
    s = paper(447, 106, 'ui_paper', 3, seed=5, fleck=.002); d = ImageDraw.Draw(s); d.rectangle([3, 3, 443, 102], outline=C('gold', 2)); d.rectangle([5, 5, 441, 100], outline=C('sand', 4)); drop(im, s, 154, 6, 110, 2, 3)
    for k in range(1, 5): rect(im, 154 + 6 + k * 87, 13, 1, 91, C('sand', 4))
    for cx, cy, fx, fy in ((154, 6, 1, 1), (600, 6, -1, 1), (154, 111, 1, -1), (600, 111, -1, -1)): corner(im, cx, cy, fx, fy, 11)
    tray(im, 4, 180, 601, 96, 'wood', 'cloth_navy', 6); foot_shade(im); keep(im, 'grading')
def loupe():
    """A brass magnifier: the glass is left almost clear."""
    o = new(w=74, h=74); d = ImageDraw.Draw(o); d.line([(46, 46), (70, 70)], fill=INK, width=9); d.line([(46, 46), (70, 70)], fill=C('wood_dark', 2), width=7); d.line([(47, 44), (69, 66)], fill=C('wood_dark', 4), width=2); d.line([(44, 44), (51, 51)], fill=C('brass', 3), width=9)
    d.ellipse([0, 0, 54, 54], fill=INK); d.ellipse([1, 1, 53, 53], fill=C('brass', 3)); d.arc([2, 2, 52, 52], 160, 300, fill=C('brass', 5), width=2); d.arc([2, 2, 52, 52], 340, 110, fill=C('brass', 1), width=2); d.ellipse([5, 5, 49, 49], fill=INK); d.ellipse([6, 6, 48, 48], fill=(214, 236, 255, 26))
    for k in range(9): rect(o, 14 + k, 24 - k, 2, 1, (255, 255, 255, 120)); rect(o, 19 + k // 2, 27 - k // 2, 2, 1, (255, 255, 255, 70))
    return o
def lens():
    """The small one, beside a card on the pad."""
    o = new(w=42, h=42); d = ImageDraw.Draw(o); d.line([(26, 26), (38, 38)], fill=INK, width=7); d.line([(26, 26), (38, 38)], fill=C('wood_dark', 2), width=5); d.line([(27, 25), (38, 36)], fill=C('wood_dark', 4), width=1); d.line([(24, 24), (28, 28)], fill=C('brass', 3), width=6)
    d.ellipse([0, 0, 30, 30], fill=INK); d.ellipse([1, 1, 29, 29], fill=C('brass', 3)); d.arc([1, 1, 29, 29], 160, 300, fill=C('brass', 5), width=1); d.arc([1, 1, 29, 29], 340, 110, fill=C('brass', 1), width=1); d.ellipse([4, 4, 26, 26], fill=INK); d.ellipse([5, 5, 25, 25], fill=(214, 236, 255, 40))
    for k in range(5): rect(o, 9 + k, 14 - k, 2, 1, (255, 255, 255, 130)); rect(o, 12 + k // 2, 16 - k // 2, 1, 1, (255, 255, 255, 80))
    return o
def lamp():
    """A banker's lamp: green glass on a brass stem."""
    o = new(w=62, h=58); d = ImageDraw.Draw(o); d.ellipse([16, 47, 46, 57], fill=INK); d.ellipse([17, 47, 45, 55], fill=C('brass', 2)); d.arc([19, 48, 43, 53], 180, 320, fill=C('brass', 5)); rect(o, 28, 14, 6, 36, INK); rect(o, 29, 14, 4, 36, C('brass', 3)); rect(o, 29, 14, 1, 36, C('brass', 5))
    d.polygon([(4, 20), (12, 4), (50, 4), (58, 20)], fill=INK); d.polygon([(6, 19), (13, 5), (49, 5), (56, 19)], fill=C('cloth_green', 2)); d.polygon([(8, 17), (14, 6), (30, 6), (26, 17)], fill=C('cloth_green', 3)); d.line([(14, 6), (48, 6)], fill=C('cloth_green', 4)); rect(o, 5, 19, 52, 2, C('brass', 4)); rect(o, 9, 21, 44, 1, C('light_warm', 1)); rect(o, 27, 0, 8, 5, INK); rect(o, 28, 1, 6, 3, C('brass', 4)); return o


# ================================================================ repairs: a pad for the card in hand and three trays it passes through
def repairs():
    im = page('wood_dark', 1, 23, 34); lights(im, 66, 90, [230, 170, 120], 13, .9); drop(im, mat(122, 168, 'cloth_green', 1), 6, 6, 110, 2, 3); lights(im, 66, 90, [66, 46], 12, 1.0)
    for k, r in enumerate(('cloth_red', 'cloth_navy', 'cloth_green')):
        x = 134 + k * 158; tray(im, x, 14, 153, 92, 'wood', r, 5 + k); drop(im, plate(112, 13), x + 20, 7, 100, 1, 1)
        if k < 2: d = ImageDraw.Draw(im); d.polygon([(x + 151, 54), (x + 160, 60), (x + 151, 66)], fill=C('brass', 4), outline=INK)
    foot_shade(im); keep(im, 'repairs')


# ================================================================ the Card Gallery: gold frames on a damask wall
def damask(w, h, ramp='cloth_green', base=0):
    o = new(C(ramp, base), w, h); c2 = C(ramp, base + 1)
    for gy in range(-1, h // 24 + 2):
        for gx in range(-1, w // 28 + 2):
            cx = gx * 28 + (14 if gy % 2 else 0); cy = gy * 24
            for (a, b, l) in ((0, -8, 1), (-1, -7, 3), (-2, -6, 2), (1, -6, 2), (-4, -4, 3), (2, -4, 3), (-6, -2, 4), (3, -2, 4), (-7, 0, 5), (3, 0, 5), (-1, -1, 3), (-1, 1, 3), (-6, 2, 4), (3, 2, 4), (-4, 4, 3), (2, 4, 3), (-2, 6, 2), (1, 6, 2), (-1, 7, 3), (0, 8, 1)): rect(o, cx + a, cy + b, l, 1, c2)
    return o
def parquet(w, h, ramp='wood', base=2):
    o = new(C(ramp, base), w, h)
    for y in range(0, h, 8):
        for x in range(-16, w, 32):
            xx = x + (16 if (y // 8) % 2 else 0); rect(o, xx, y, 32, 1, C(ramp, base + 1)); rect(o, xx, y + 7, 32, 1, C(ramp, base - 2)); rect(o, xx, y, 1, 8, C(ramp, base - 1)); rect(o, xx + 6, y + 3, 14, 1, C(ramp, base - 1)); rect(o, xx + 18, y + 5, 8, 1, C(ramp, base + 1))
    return o
def gallery():
    im = new(C('cloth_green', 0), W, H); over(im, damask(W, 152), 0, 0); board(im, -2, 0, W + 4, 7, 'wood_dark', 3, 4); [shade(im, 0, 7 + k, W, 1, 90 - k * 18) for k in range(5)]
    for x in (76, 230, 382, 534): lights(im, x, 60, [90, 60], 9, 1.0)
    board(im, -2, 150, W + 4, 11, 'wood_dark', 2, 5); over(im, parquet(W, 26), 0, 161); [shade(im, 0, 161 + k, W, 1, 90 - k * 16) for k in range(6)]; rect(im, 0, 178, W, H, INK); over(im, wood(W, H - 178, 8, 34, 'wood_dark', 1), 0, 179)
    tray(im, 4, 181, 440, 95, 'wood', 'cloth_red', 6); foot_shade(im); keep(im, 'gallery')
def frame(ramp='gold', inner=None):
    """A picture frame for one small card: 52 x 64, the card at (6, 6)."""
    o = new(w=52, h=64); rect(o, 0, 0, 52, 64, INK); rect(o, 1, 1, 50, 62, C(ramp, 3)); line(o, 1, 1, 50, ramp, 5); rect(o, 1, 1, 1, 62, C(ramp, 4)); line(o, 1, 62, 50, ramp, 1); rect(o, 50, 1, 1, 62, C(ramp, 2)); rect(o, 3, 3, 46, 58, C(ramp, 2)); rect(o, 4, 4, 44, 56, C(ramp, 4)); rect(o, 5, 5, 42, 54, INK); rect(o, 6, 6, 40, 52, inner or C('ink', 1))
    for cx in (1, 46):
        for cy in (1, 58): rect(o, cx, cy, 5, 5, C(ramp, 4)); rect(o, cx + 1, cy + 1, 3, 3, C(ramp, 5)); rect(o, cx + 2, cy + 2, 1, 1, C(ramp, 1))
    if inner: [rect(o, 6 + (x * 5) % 40, 6 + x, 2, 1, C('ink', 2)) for x in range(0, 52, 3)]
    return o


# ================================================================ the Window Display, seen from the street
def bricks(w, h, ramp='clay', base=2, seed=3):
    r = random.Random(seed); o = new(C(ramp, max(0, base - 2)), w, h)
    for y in range(0, h, 7):
        x = -(8 if (y // 7) % 2 else 0) - 2
        while x < w: i = base + (1 if r.random() < .16 else (-1 if r.random() < .14 else 0)); rect(o, x + 1, y, 14, 6, C(ramp, i)); rect(o, x + 1, y, 14, 1, C(ramp, min(5, i + 1))); rect(o, x + 1, y + 5, 14, 1, C(ramp, max(0, i - 1))); x += 15
    return o
def window():
    im = new(INK, W, H); over(im, bricks(W, 172, 'clay', 2, 7), 0, 0); [shade(im, 0, k, W, 1, 80 - k * 10) for k in range(8)]
    rect(im, 0, 170, W, 11, C('stone', 3)); [rect(im, x, 170, 1, 11, C('stone', 1)) for x in range(20, W, 46)]; line(im, 0, 170, W, 'stone', 5); rect(im, 0, 180, W, H, INK); over(im, wood(W, H - 181, 8, 34, 'wood_dark', 1), 0, 181)
    fr = new(w=424, h=177); board(fr, 0, 0, 424, 177, 'wood', 2, 3); rect(fr, 9, 4, 406, 161, INK); rect(fr, 10, 5, 404, 159, C('ui_walnut', 1)); over(fr, wood(404, 38, 8, 13, 'wood', 1), 10, 126)
    for k in range(10): shade(fr, 10, 5 + k, 404, 1, 100 - k * 10)
    for cx in (89, 212, 335): lights(fr, cx, 84, [70, 50, 32], 20, 1.2, (255, 214, 140))
    for sx, sgn in ((10, 1), (384, -1)): curtain(fr, sx, 5, 30, 121, 'cloth_teal', 3 + sgn); rect(fr, sx, 66, 30, 3, C('gold', 3)); rect(fr, sx, 69, 30, 1, C('gold', 1)); shade(fr, sx, 126, 30, 3, 70)
    valance(fr, 10, 5, 404, 'cloth_teal', 8, 7); board(fr, 4, 163, 416, 13, 'wood', 3, 9); drop(im, fr, 6, 0, 120, 3, 3)
    tray(im, 4, 181, 601, 95, 'wood', 'cloth_teal', 6); foot_shade(im); keep(im, 'window')


# ================================================================ the Cellar: shelves of boxes behind a stone arch
def flags(w, h, ramp='stone', base=1, seed=4, bw=26, bh=15):
    r = random.Random(seed); o = new(C(ramp, 0), w, h)
    for y in range(0, h, bh):
        x = -r.randint(0, bw)
        while x < w:
            L = r.randint(bw - 7, bw + 9); i = base + (1 if r.random() < .22 else 0); rect(o, x + 1, y + 1, L - 1, bh - 1, C(ramp, i)); rect(o, x + 1, y + 1, L - 1, 1, C(ramp, i + 1)); rect(o, x + 1, y + 1, 1, bh - 2, C(ramp, i + 1)); rect(o, x + 1, y + bh - 1, L - 1, 1, C(ramp, max(0, i - 1)))
            if r.random() < .35: rect(o, x + r.randint(4, max(5, L - 8)), y + r.randint(4, bh - 5), 4, 1, C(ramp, max(0, i - 1)))
            x += L
    return o
def cellar():
    im = new(INK, W, H); over(im, flags(W, HF, 'stone', 1, 6), 0, 0); shade(im, 0, 0, W, HF, 70, (18, 10, 40)); lights(im, 74, 60, [250, 180, 120, 76], 13, .9, (255, 176, 84)); lights(im, 420, 110, [260, 180], 7, .7, (255, 176, 84))
    drop(im, mat(136, 168, 'cloth_purple', 1), 6, 6, 120, 2, 3)
    board(im, 152, 4, 453, 166, 'wood_dark', 2, 4)
    for r in range(2): y = 9 + r * 80; hole(im, 157, y, 443, 72, 'ui_walnut', 1); board(im, 155, y + 71, 447, 8, 'wood_dark', 3, 6 + r)
    over(im, flags(W, 12, 'stone', 2, 9, 40, 12), 0, 168); tray(im, 4, 181, 601, 95, 'wood', 'cloth_purple', 6); foot_shade(im); keep(im, 'cellar')


# ================================================================ the Bargain Bin: a slatted crate on straw, a tray of what could go in it
def straw(im, x, y, w, h, n, seed=2):
    r = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n): a, b = r.randint(x, x + w - 12), r.randint(y, y + h - 2); d.line([(a, b), (a + r.randint(5, 12), b + r.randint(-3, 3))], fill=C('straw', r.choice([1, 2, 3, 3, 4])))
def bin_():
    im = page('wood_dark', 1, 31, 34); lights(im, 160, 130, [260, 190, 120], 12, .8)
    c = new(w=304, h=236); over(c, wood(304, 236, 4, 26, 'wood', 2), 0, 0); rect(c, 12, 12, 280, 212, INK); rect(c, 13, 13, 278, 210, C('ui_walnut', 0)); straw(c, 14, 150, 276, 72, 260); [shade(c, 13, 13 + k, 278, 1, 130 - k * 16, (10, 4, 10)) for k in range(8)]
    for x, y, w, h in ((0, 0, 304, 13), (0, 223, 304, 13), (0, 0, 13, 236), (291, 0, 13, 236)): board(c, x, y, w, h, 'wood', 3, w + h, h > w)
    for cx in (4, 296):
        for cy in (4, 228): rect(c, cx, cy, 4, 4, INK); rect(c, cx, cy, 3, 3, C('iron', 4))
    drop(im, c, 5, 36, 120, 3, 4); tray(im, 316, 36, 289, 236, 'wood', 'cloth_green', 6)
    b = new(w=250, h=26); d = ImageDraw.Draw(b)                       # the banner over the crate
    for pts, i in (([(0, 5), (26, 5), (26, 25), (0, 25), (8, 15)], 0), ([(249, 5), (223, 5), (223, 25), (249, 25), (241, 15)], 0), ([(18, 0), (231, 0), (231, 20), (18, 20)], 2)): d.polygon(pts, fill=C('cloth_red', i), outline=INK)
    line(b, 19, 1, 212, 'cloth_red', 4); rect(b, 21, 3, 207, 1, C('gold', 4)); rect(b, 21, 17, 207, 1, C('gold', 2)); drop(im, b, 32, 6, 110, 1, 3); foot_shade(im); keep(im, 'bin')


# ================================================================ the Trade-in Counter: four places at a counter, a seller at each
def tradein():
    im = new(INK, W, H); over(im, wood(W, 74, 5, 74, 'cloth_brown', 2), 0, 0); rect(im, 0, 0, W, 74, C('ui_paper', 1)); [rect(im, x, 0, 18, 74, C('ui_paper', 2)) for x in range(0, W, 36)]; [shade(im, 0, k, W, 1, 90 - k * 12) for k in range(8)]
    lights(im, 304, 40, [330, 240], 7, .4); board(im, -2, 60, W + 4, 10, 'wood', 3, 4); over(im, wood(W, H - 70, 9, 36, 'wood_dark', 1), 0, 70); [shade(im, 0, 70 + k, W, 1, 110 - k * 18) for k in range(6)]
    for k in range(4):
        x = 6 + k * 150; o = new(w=146, h=200); board(o, 0, 0, 146, 200, 'wood', 1, 12 + k, True); rect(o, 6, 6, 134, 188, INK); over(o, velvet(132, 186, 'cloth_green', 0, 3 + k), 7, 7); [shade(o, 7, 7 + q, 132, 1, 80 - q * 16) for q in range(5)]; im.alpha_composite(o, (x, 74))
    for k in range(5): x = -1 + k * 150; board(im, x, 0, 8, HF, 'wood', 3, 20 + k, True)
    foot_shade(im); keep(im, 'tradein')


# ================================================================ the Deck Table: a felt table for eight elements
def decks():
    im = page('wood', 1, 41, 30); lights(im, 304, 130, [360, 260, 170], 10, .7); f = new(w=597, h=266); rect(f, 0, 0, 597, 266, INK); over(f, hide(597, 266, 'cloth_purple', 0, 8, 4, ('gold', 2), 5, .012)); drop(im, f, 6, 6, 110, 2, 3); foot_shade(im); keep(im, 'decks')


# ================================================================ the Snack Bar: a striped awning, a shelf of plates, a slate of prices
def awning(im, x, y, w, h=30, ramp='cloth_red'):
    n = 0
    for k in range(0, w, 19):
        r = ramp if n % 2 == 0 else 'cloth_white'; wd = min(19, w - k); rect(im, x + k, y, wd, h - 7, C(r, 2 if n % 2 == 0 else 4)); rect(im, x + k, y, 2, h - 7, C(r, 3 if n % 2 == 0 else 4)); rect(im, x + k + wd - 1, y, 1, h - 7, C(r, 1 if n % 2 == 0 else 2))
        for q in range(8): z = [0, 0, 0, 1, 1, 2, 4, 6][q]; rect(im, x + k + z, y + h - 8 + q, wd - 2 * z, 1, C(r, 2 if n % 2 == 0 else 3)); rect(im, x + k + z - (1 if z else 0), y + h - 8 + q, 1, 1, INK); rect(im, x + k + wd - z, y + h - 8 + q, 1, 1, INK)
        n += 1
    [shade(im, x, y + k, w, 1, 60 - k * 10) for k in range(5)]
def snacks():
    im = new(INK, W, H); over(im, wood(W, H, 6, 26, 'wood', 1), 0, 0); lights(im, 200, 110, [300, 220, 140], 12, .7)
    for r in range(3): y = 42 + r * 46; hole(im, 10, y, 380, 38, 'ui_walnut', 1); board(im, 6, y + 37, 388, 8, 'wood_light', 1, 6 + r)
    for x in (5, 390): board(im, x, 34, 7, 148, 'wood_light', 1, 4, True)
    slate(im, 402, 38, 202, 142); awning(im, -3, 0, W + 6, 34); rect(im, 0, 184, W, H, INK); over(im, wood(W, H - 185, 7, 30, 'wood_light', 0), 0, 185); line(im, 0, 185, W, 'wood_light', 2); foot_shade(im); keep(im, 'snacks')


# ================================================================ the Vending Machine, from the front
def vending():
    im = new(INK, W, H); over(im, flags(W, HF, 'ui_slate', 1, 5, 34, 17), 0, 0); lights(im, 160, 110, [260, 190, 130], 13, .9, (150, 200, 255))
    m = new(w=306, h=268); d = ImageDraw.Draw(m); d.rounded_rectangle([0, 0, 305, 267], 6, fill=INK); d.rounded_rectangle([1, 1, 304, 266], 5, fill=C('cloth_blue', 1)); rect(m, 4, 1, 298, 2, C('cloth_blue', 4)); rect(m, 1, 5, 2, 256, C('cloth_blue', 3)); rect(m, 300, 5, 4, 256, C('cloth_blue', 0)); rect(m, 4, 262, 298, 4, C('cloth_blue', 0))
    rect(m, 8, 8, 236, 26, INK); rect(m, 9, 9, 234, 24, C('cloth_blue', 2)); line(m, 9, 9, 234, 'cloth_blue', 4)
    rect(m, 8, 38, 236, 188, INK); rect(m, 9, 39, 234, 186, C('cloth_navy', 0))
    for r in range(3):
        y = 39 + r * 62; rect(m, 9, y + 56, 234, 6, INK); rect(m, 9, y + 56, 234, 5, C('steel', 3)); line(m, 9, y + 56, 234, 'steel', 5); [shade(m, 9, y + k, 234, 1, 90 - k * 18) for k in range(5)]
        for c in range(4):
            x = 9 + c * 58
            for k in range(6): d.arc([x + 7 + k * 8, y + 38, x + 17 + k * 8, y + 54], 200, 20, fill=C('steel', 2)); d.arc([x + 7 + k * 8, y + 38, x + 17 + k * 8, y + 54], 20, 200, fill=C('steel', 1))
    gl = new(w=306, h=268); g = ImageDraw.Draw(gl)
    for a, wd in ((30, 16), (58, 5)): g.polygon([(a, 224), (a + wd, 224), (a + wd + 74, 40), (a + 74, 40)], fill=(170, 205, 255, 15))
    m.alpha_composite(gl); d = ImageDraw.Draw(m)
    d.rounded_rectangle([8, 232, 243, 260], 3, fill=INK); rect(m, 10, 234, 232, 24, C('ink', 1)); rect(m, 10, 234, 232, 10, C('steel', 1)); line(m, 10, 234, 232, 'steel', 3)
    rect(m, 250, 8, 46, 252, INK); rect(m, 251, 9, 44, 250, C('steel', 2)); rect(m, 251, 9, 44, 1, C('steel', 5)); rect(m, 251, 9, 1, 250, C('steel', 4)); rect(m, 294, 9, 1, 250, C('steel', 1))
    for r in range(4):
        for c in range(3): x, y = 258 + c * 11, 60 + r * 11; rect(m, x, y, 9, 9, INK); rect(m, x + 1, y + 1, 7, 7, C('ui_paper', 2)); line(m, x + 1, y + 1, 7, 'ui_paper', 4)
    rect(m, 262, 116, 22, 26, INK); rect(m, 263, 117, 20, 24, C('steel', 1)); rect(m, 272, 121, 2, 15, INK); rect(m, 258, 152, 30, 20, INK); rect(m, 259, 153, 28, 18, C('brass', 3)); line(m, 259, 153, 28, 'brass', 5); rect(m, 263, 160, 20, 3, INK)
    drop(im, m, 8, 5, 130, 4, 4); foot_shade(im); keep(im, 'vending')
def boosters():
    """Booster packs: foil, crimped at both ends, a medallion on the front. 40 x 54."""
    out = {}
    for n, r in (('red', 'cloth_red'), ('blue', 'cloth_blue'), ('green', 'cloth_green'), ('violet', 'cloth_purple'), ('gold', 'gold')):
        o = new(w=40, h=54); d = ImageDraw.Draw(o); rect(o, 0, 0, 40, 54, INK); b = 2 if r != 'gold' else 3; rect(o, 1, 1, 38, 52, C(r, b)); d.polygon([(1, 8), (20, 8), (4, 46), (1, 46)], fill=C(r, b + 1)); rect(o, 34, 8, 5, 38, C(r, b - 1)); rect(o, 1, 8, 2, 38, C(r, min(4, b + 2)))
        for y in (1, 46):
            for x in range(1, 39, 2): rect(o, x, y, 1, 7, C(r, b + 1)); rect(o, x + 1, y, 1, 7, C(r, b - 1))
            rect(o, 1, y + (6 if y == 1 else 0), 38, 1, INK)
        d.ellipse([9, 15, 30, 36], fill=INK); d.ellipse([10, 16, 29, 35], fill=C('gold', 3)); d.arc([11, 17, 28, 34], 150, 300, fill=C('gold', 5), width=2); d.ellipse([13, 19, 26, 32], fill=C(r if r != 'gold' else 'cloth_red', 1)); d.polygon([(19, 20), (20, 20), (22, 24), (26, 25), (22, 27), (20, 31), (19, 31), (17, 27), (13, 25), (17, 24)], fill=C('gold', 5)); rect(o, 6, 39, 28, 4, INK); rect(o, 7, 40, 26, 2, C('ui_paper', 3))
        for x in range(0, 40, 3): o.putpixel((x, 0), T); o.putpixel((x, 53), T)
        out['pack_' + n] = o
    return out


# ================================================================ the Goods Rack: four bays of a shop shelf
def rack():
    im = new(INK, W, H); over(im, wood(W, H, 6, 24, 'wood_dark', 1), 0, 0); lights(im, 304, 90, [380, 280, 180], 10, .6); board(im, 2, 2, 605, 272, 'wood', 2, 5)
    for r in range(2):
        for c in range(2):
            x, y = 9 + c * 300, 9 + r * 132; hole(im, x, y, 291, 90, 'ui_walnut', 1); lights(im, x + 146, y + 40, [120, 80], 6, .5); board(im, x - 2, y + 89, 295, 9, 'wood', 3, 7 + r + c); rect(im, x, y + 98, 291, 27, C('wood', 1)); line(im, x, y + 98, 291, 'ink', 0)
    foot_shade(im); keep(im, 'rack')


# ================================================================ the Typesetter's Desk: a steel forme with six beds, a proof beside it
def sets():
    im = page('wood_dark', 1, 51, 34); lights(im, 200, 90, [300, 220, 140], 12, .7)
    f = new(w=372, h=112); d = ImageDraw.Draw(f); d.rounded_rectangle([0, 0, 371, 111], 3, fill=INK); rect(f, 1, 1, 370, 110, C('steel', 2)); line(f, 1, 1, 370, 'steel', 5); rect(f, 1, 1, 1, 110, C('steel', 4)); line(f, 1, 110, 370, 'steel', 0); rect(f, 9, 9, 354, 94, INK); rect(f, 10, 10, 352, 92, C('steel', 0))
    for k in range(5): shade(f, 10, 10 + k, 352, 1, 90 - k * 18)
    for x in range(10, 362, 12): rect(f, x, 92, 11, 9, C('steel', 1)); line(f, x, 92, 11, 'steel', 3)
    for cx in (3, 365):
        for cy in (3, 105): rect(f, cx, cy, 4, 4, INK); rect(f, cx, cy, 3, 3, C('steel', 5))
    drop(im, f, 6, 6, 120, 3, 4); tray(im, 4, 181, 601, 95, 'wood', 'cloth_brown', 6); foot_shade(im); keep(im, 'sets')


# ================================================================ the Study Shelves: a bookcase with room for sixteen
def library():
    im = page('wood_dark', 1, 61, 30); board(im, 0, 0, W, 186, 'wood', 2, 5)
    for r in range(2): y = 6 + r * 90; hole(im, 7, y, 595, 80, 'ui_walnut', 0); lights(im, 304, y + 40, [320, 220], 8, .2); board(im, 3, y + 79, 603, 9, 'wood', 3, 7 + r)
    for x in (0, 602): board(im, x, 0, 7, 186, 'wood', 3, 8, True)
    for k in range(5): shade(im, 0, 186 + k, W, 1, 90 - k * 17)
    lights(im, 304, 240, [330, 230], 10, .35); foot_shade(im); keep(im, 'library')


# ================================================================ the Play Tables: a panelled wall, and a board for the tournaments
def tables():
    im = page('wood_dark', 1, 71, 34, True); lights(im, 304, 70, [360, 260, 170], 11, .6); board(im, -2, 0, W + 4, 6, 'wood', 3, 3); corkboard(im, 3, 156, 603, 120, 9); foot_shade(im); keep(im, 'tables')


def goods():
    """What the Goods Rack sells, as it stands on a shelf: a box of sleeves, a binder, a rolled playmat."""
    out = {}; o = new(w=38, h=46); d = ImageDraw.Draw(o)                  # sleeves: an open box with the sleeves standing in it
    for k, (r, i) in enumerate((('cloth_blue', 1), ('cloth_blue', 2), ('cloth_blue', 3))): rect(o, 5 + k * 3, 1 + k * 2, 24, 22, INK); rect(o, 6 + k * 3, 2 + k * 2, 22, 20, C(r, i)); rect(o, 6 + k * 3, 2 + k * 2, 22, 1, C(r, i + 1))
    rect(o, 1, 15, 36, 31, INK); rect(o, 2, 16, 34, 29, C('cloth_blue', 2)); line(o, 2, 16, 34, 'cloth_blue', 4); rect(o, 32, 17, 4, 28, C('cloth_blue', 1)); line(o, 2, 44, 34, 'cloth_blue', 0); rect(o, 6, 21, 25, 17, INK); rect(o, 7, 22, 23, 15, C('ui_paper', 3)); rect(o, 9, 24, 7, 10, C('cloth_red', 2)); rect(o, 10, 25, 5, 4, C('gold', 4)); rect(o, 13, 26, 7, 10, C('cloth_green', 2)); rect(o, 14, 27, 5, 4, C('ice', 3)); [rect(o, 22, 25 + k * 3, 6, 1, C('ui_paper', 0)) for k in range(3)]
    out['g_sleeves'] = o; o = new(w=38, h=48); d = ImageDraw.Draw(o)       # a binder, standing: spine at the left, a brass clasp
    rect(o, 1, 1, 36, 46, INK); rect(o, 32, 4, 4, 40, C('ui_paper', 3)); [rect(o, 32, y, 4, 1, C('ui_paper', 0)) for y in range(5, 44, 3)]; rect(o, 2, 2, 31, 44, C('cloth_purple', 2)); line(o, 2, 2, 31, 'cloth_purple', 4); rect(o, 2, 2, 7, 44, C('cloth_purple', 1)); rect(o, 9, 2, 1, 44, INK); rect(o, 3, 8, 5, 2, C('gold', 4)); rect(o, 3, 38, 5, 2, C('gold', 4)); d.rectangle([12, 6, 29, 41], outline=C('gold', 3)); d.ellipse([15, 17, 26, 28], fill=C('gold', 3), outline=INK); d.ellipse([18, 20, 23, 25], fill=C('cloth_purple', 1)); rect(o, 29, 21, 7, 5, INK); rect(o, 30, 22, 5, 3, C('brass', 4)); line(o, 2, 45, 31, 'cloth_purple', 0)
    out['g_binder'] = o; o = new(w=46, h=48); d = ImageDraw.Draw(o)        # a playmat, hung over a rod: a printed field with a stitched edge
    rect(o, 0, 1, 46, 5, INK); rect(o, 1, 2, 44, 3, C('wood', 3)); line(o, 1, 2, 44, 'wood', 5); rect(o, 3, 5, 40, 42, INK); rect(o, 4, 6, 38, 40, C('cloth_green', 1)); rect(o, 6, 8, 34, 36, C('cloth_blue', 2)); d.polygon([(6, 44), (6, 32), (16, 20), (24, 30), (31, 23), (39, 33), (39, 44)], fill=C('leaf_dark', 3)); d.polygon([(6, 44), (6, 38), (20, 32), (39, 39), (39, 44)], fill=C('leaf', 3)); d.ellipse([28, 11, 35, 18], fill=C('gold', 4)); rect(o, 9, 12, 9, 2, C('foam', 1)); rect(o, 12, 10, 8, 2, C('foam', 2)); [rect(o, x, 45, 2, 1, C('gold', 3)) for x in range(5, 41, 4)]; [rect(o, x, 6, 2, 1, C('gold', 3)) for x in range(5, 41, 4)]
    for k in range(3): shade(o, 4, 6 + k, 38, 1, 60 - k * 18)
    out['g_playmat'] = o; return out
def shutter():
    """A place at the trade-in counter with its blind down, and a sign on a string to write on."""
    o = new(w=142, h=60); rect(o, 0, 0, 142, 60, INK)
    for k in range(9):
        y = 1 + k * 6; over(o, wood(140, 5, 30 + k, 90, 'wood', 2), 1, y); line(o, 1, y, 140, 'wood', 4); line(o, 1, y + 4, 140, 'wood', 1)
    for k in range(6): shade(o, 1, 1 + k, 140, 1, 96 - k * 16)
    rect(o, 1, 54, 140, 5, C('wood', 3)); line(o, 1, 54, 140, 'wood', 5); line(o, 1, 58, 140, 'wood', 1); rect(o, 62, 55, 18, 3, INK); rect(o, 63, 55, 16, 2, C('brass', 4))
    d = ImageDraw.Draw(o); d.line([(71, 14), (46, 25)], fill=INK); d.line([(71, 14), (96, 25)], fill=INK); rect(o, 70, 12, 3, 3, INK); rect(o, 71, 13, 1, 1, C('brass', 5))
    sg = new(w=66, h=18); board(sg, 0, 0, 66, 18, 'ui_paper', 2, 3); rect(sg, 1, 1, 64, 16, C('ui_paper', 3)); line(sg, 1, 1, 64, 'ui_paper', 4); line(sg, 1, 16, 64, 'ui_paper', 1); drop(o, sg, 38, 25, 90, 1, 2); return o
def easel_small():
    """The brass rest a card stands on in the shop's window: a lip along the front and two feet."""
    o = new(w=72, h=8); rect(o, 0, 0, 72, 5, INK); rect(o, 1, 1, 70, 3, C('brass', 3)); line(o, 1, 1, 70, 'brass', 5); line(o, 1, 3, 70, 'brass', 2)
    for x in (7, 58): rect(o, x, 3, 7, 5, INK); rect(o, x + 1, 3, 5, 4, C('brass', 2)); rect(o, x + 1, 3, 1, 4, C('brass', 4))
    return o


def peg():
    """A clothespin on the drying line, seen from the front."""
    o = new(w=6, h=13); rect(o, 0, 0, 6, 13, INK); rect(o, 1, 1, 2, 11, C('wood', 4)); rect(o, 3, 1, 2, 11, C('wood', 2)); rect(o, 1, 5, 4, 1, C('steel', 4)); rect(o, 1, 1, 1, 3, C('wood', 5)); rect(o, 2, 9, 2, 3, INK)
    for x, y in ((0, 0), (5, 0), (0, 12), (5, 12)): o.putpixel((x, y), T)
    return o
def jar():
    """A glass ink jar with a cork: the inside (4 to 36, 14 to 52) is left clear for the ink."""
    o = new(w=40, h=56); d = ImageDraw.Draw(o); d.rounded_rectangle([1, 12, 38, 54], 5, outline=INK); d.rounded_rectangle([2, 13, 37, 53], 4, outline=C('ice', 1)); d.rounded_rectangle([3, 14, 36, 52], 3, outline=C('ice', 3, 120)); rect(o, 6, 17, 3, 30, (255, 255, 255, 120)); rect(o, 10, 17, 1, 24, (255, 255, 255, 70)); rect(o, 32, 20, 2, 28, (20, 20, 40, 50))
    rect(o, 9, 6, 22, 8, INK); rect(o, 10, 7, 20, 6, C('ice', 2)); rect(o, 11, 7, 3, 6, C('foam', 2)); rect(o, 12, 0, 16, 8, INK); rect(o, 13, 1, 14, 6, C('bark_pale', 3)); line(o, 13, 1, 14, 'bark_pale', 4); rect(o, 16, 4, 2, 1, C('bark_pale', 1)); rect(o, 22, 3, 2, 1, C('bark_pale', 1)); return o
def flier():
    """A flier for the shop, 32 x 40: a star, a card and lines of type."""
    o = new(w=33, h=42); rect(o, 1, 1, 32, 41, (20, 10, 6, 90)); rect(o, 0, 0, 32, 40, C('ui_paper', 4)); line(o, 0, 39, 32, 'ui_paper', 1); rect(o, 31, 0, 1, 40, C('ui_paper', 2)); rect(o, 3, 3, 26, 7, C('cloth_red', 2)); line(o, 3, 3, 26, 'cloth_red', 3); rect(o, 7, 6, 18, 1, C('ui_paper', 4))
    rect(o, 10, 13, 12, 15, INK); rect(o, 11, 14, 10, 13, C('gold', 4)); rect(o, 12, 15, 8, 6, C('water', 5)); rect(o, 12, 22, 8, 4, C('ui_paper', 4))
    for y, w in ((31, 22), (34, 16)): rect(o, 16 - w // 2, y, w, 1, C('ui_walnut', 2))
    return o
def next_arrow():
    """A brass arrow from one machine to the next, 20 x 18."""
    o = new(w=20, h=18); d = ImageDraw.Draw(o); q = [(0, 5), (9, 5), (9, 0), (10, 0), (19, 9), (10, 17), (9, 17), (9, 12), (0, 12)]; d.polygon(q, fill=C('brass', 3), outline=INK); line(o, 1, 6, 9, 'brass', 5); d.line([(10, 2), (17, 9)], fill=C('brass', 5)); line(o, 1, 11, 9, 'brass', 1); return o
def blueprint(w, h, seed=1):
    """A sheet of blueprint paper, ruled fine, with a white line inside its edge and a turned corner."""
    o = new(w=w + 2, h=h + 2); rect(o, 2, 2, w, h, (10, 6, 14, 110)); rect(o, 0, 0, w, h, INK); rect(o, 1, 1, w - 2, h - 2, C('cloth_blue', 0)); r = random.Random(seed)
    for x in range(6, w - 2, 8): rect(o, x, 1, 1, h - 2, C('cloth_blue', 1, 90))
    for y in range(6, h - 2, 8): rect(o, 1, y, w - 2, 1, C('cloth_blue', 1, 90))
    for _ in range(w * h // 500): rect(o, r.randint(2, w - 5), r.randint(2, h - 3), 2, 1, C('cloth_blue', 1))
    ImageDraw.Draw(o).rectangle([3, 3, w - 4, h - 4], outline=C('ice', 1)); line(o, 1, 1, w - 2, 'cloth_blue', 2); return o
class Bigger:
    """ImageDraw with every point moved out k times: the same drawing larger, still in lines one pixel wide."""
    def __init__(s, o, k): s.d = ImageDraw.Draw(o); s.k = k
    def pts(s, q): return [round(v * s.k) for v in q] if not isinstance(q[0], tuple) else [(round(x * s.k), round(y * s.k)) for x, y in q]
    def polygon(s, q, **a): s.d.polygon(s.pts(q), **a)
    def line(s, q, **a): s.d.line(s.pts(q), **a)
    def ellipse(s, q, **a): s.d.ellipse(s.pts(q), **a)
    def rectangle(s, q, **a): s.d.rectangle(s.pts(q), **a)
    def rounded_rectangle(s, q, r, **a): s.d.rounded_rectangle(s.pts(q), round(r * s.k), **a)
    def arc(s, q, a0, a1, **a): s.d.arc(s.pts(q), a0, a1, **a)
def bp(kind, k=1.0):
    """A drawing in white line for a plan: 60 x 46, or k times that."""
    o = new(w=round(60 * k), h=round(46 * k)); d = Bigger(o, k); L, D, F = C('ice', 3), C('ice', 1), C('cloth_blue', 2); flat, along = globals()['rect'], globals()['line']
    def box(x, y, w, h, f=None): d.rectangle([x, y, x + w, y + h], outline=L, fill=f)
    def rect(o, x, y, w, h, c): flat(o, round(x * k), round(y * k), max(1, round(w * k)) if w > 1 else 1, max(1, round(h * k)) if h > 1 else 1, c)
    def line(o, x, y, w, ramp, i): along(o, round(x * k), round(y * k), round(w * k), ramp, i)
    if kind == 'skylight':
        d.polygon([(4, 28), (18, 6), (54, 6), (44, 28)], outline=L); d.polygon([(17, 23), (24, 11), (45, 11), (39, 23)], outline=L, fill=F); d.line([(28, 23), (34, 11)], fill=L); d.line([(20, 17), (42, 17)], fill=L)
        for x in (20, 27, 34, 41): d.line([(x, 30), (x - 5, 43)], fill=C('gold', 4))
    elif kind == 'second_till':
        for x in (3, 32):
            box(x, 22, 24, 16, F); box(x + 3, 8, 18, 9); d.line([(x + 2, 22), (x + 6, 17), (x + 18, 17), (x + 22, 22)], fill=L); box(x + 3, 30, 18, 5); rect(o, x + 11, 32, 3, 1, C('gold', 4))
            for n in range(4): rect(o, x + 5 + n * 4, 25, 2, 2, L)
        line(o, 0, 40, 60, 'ice', 1)
    elif kind == 'vault':
        box(6, 2, 48, 41); d.ellipse([13, 5, 47, 39], outline=L, fill=F); d.ellipse([18, 10, 42, 34], outline=D); d.ellipse([26, 18, 34, 26], outline=C('gold', 4))
        for a in range(6): t = a * math.pi / 3; d.line([(30 + 5 * math.cos(t), 22 + 5 * math.sin(t)), (30 + 11 * math.cos(t), 22 + 11 * math.sin(t))], fill=C('gold', 4))
        for y in (12, 30): rect(o, 8, y, 4, 5, L)
    elif kind == 'line_shaft':
        box(2, 6, 55, 3, F)
        for x in (12, 30, 48): d.ellipse([x - 6, 1, x + 6, 13], outline=L); rect(o, x, 7, 1, 1, L); d.line([(x - 6, 8), (x - 4, 28)], fill=D); d.line([(x + 6, 8), (x + 4, 28)], fill=D); d.ellipse([x - 4, 26, x + 4, 34], outline=C('gold', 4)); box(x - 7, 34, 14, 9, F)
    elif kind == 'berth':
        d.ellipse([6, 3, 52, 23], outline=L, fill=F); d.line([(6, 13), (52, 13)], fill=D); d.arc([16, 3, 42, 23], 90, 270, fill=D); d.arc([16, 3, 42, 23], 270, 90, fill=D); d.polygon([(4, 6), (11, 11), (4, 18)], outline=L); box(22, 26, 16, 6); d.line([(24, 23), (24, 26)], fill=L); d.line([(36, 23), (36, 26)], fill=L); d.line([(50, 16), (55, 40)], fill=C('gold', 4)); line(o, 34, 40, 25, 'ice', 3)
        for x in (38, 46, 54): rect(o, x, 41, 2, 5, D)
    elif kind == 'charter':
        d.rectangle([12, 4, 46, 38], outline=L, fill=F); d.arc([8, 1, 16, 9], 90, 360, fill=L); d.arc([8, 34, 16, 42], 0, 270, fill=L); d.arc([42, 1, 50, 9], 180, 90, fill=L)
        for n, w in enumerate((16, 24, 24, 20)): rect(o, 17, 10 + n * 5, w, 1, L if n else C('gold', 4))
        d.ellipse([34, 28, 46, 40], outline=C('gold', 4), fill=C('cloth_red', 1)); d.line([(37, 40), (35, 45)], fill=C('gold', 4)); d.line([(43, 40), (45, 45)], fill=C('gold', 4))
    elif kind == 'size':
        d.polygon([(18, 22), (30, 13), (42, 22)], outline=L); box(20, 22, 20, 19, F); box(27, 31, 6, 10); box(22, 26, 4, 4)
        for x in range(3, 57, 5): rect(o, x, 4, 3, 1, C('gold', 4)); rect(o, x, 42, 3, 1, C('gold', 4))
        for y in range(5, 42, 5): rect(o, 3, y, 1, 3, C('gold', 4)); rect(o, 57, y, 1, 3, C('gold', 4))
        for x, s_ in ((9, -1), (50, 1)): d.line([(x - 3 * s_, 24), (x + 3 * s_, 24)], fill=L); d.line([(x + 3 * s_, 24), (x + s_, 22)], fill=L); d.line([(x + 3 * s_, 24), (x + s_, 26)], fill=L)
    elif kind == 'sign':
        box(4, 2, 3, 42, F); d.line([(7, 6), (52, 6)], fill=L); d.arc([6, 6, 24, 24], 270, 360, fill=D); d.line([(18, 6), (18, 12)], fill=L); d.line([(46, 6), (46, 12)], fill=L); d.rounded_rectangle([12, 12, 54, 38], 3, outline=L, fill=F)
        pts = [(33 + (9 if n % 2 == 0 else 4) * math.sin(n * math.pi / 5), 25 - (9 if n % 2 == 0 else 4) * math.cos(n * math.pi / 5)) for n in range(10)]; d.polygon(pts, outline=C('gold', 4))
    elif kind == 'loft':
        box(2, 2, 55, 41); line(o, 28, 18, 29, 'ice', 3)
        for n in range(7): d.line([(6 + n * 4, 43 - n * 4), (6 + n * 4, 39 - n * 4)], fill=L); d.line([(6 + n * 4, 39 - n * 4), (10 + n * 4, 39 - n * 4)], fill=L)
        box(38, 8, 9, 9, F); box(48, 11, 7, 6, F); d.line([(38, 12), (47, 12)], fill=D); d.polygon([(38, 26), (50, 26), (50, 36), (38, 36)], outline=C('gold', 4))
    elif kind == 'renown':
        d.polygon([(8, 18), (34, 6), (34, 36), (8, 26)], outline=L, fill=F); box(4, 18, 4, 8); d.line([(14, 28), (17, 40)], fill=L); d.line([(20, 30), (22, 40)], fill=L); d.line([(17, 40), (22, 40)], fill=L); d.arc([30, 14, 38, 28], 270, 90, fill=L)
        for a, b in (((42, 12), (54, 5)), ((44, 21), (57, 21)), ((42, 30), (54, 37))): d.line([a, b], fill=C('gold', 4))
    if k > 1:                                                              # the large ones have a measure under them, as a builder draws it
        q = new(w=o.width, h=o.height + 7); over(q, o); y = o.height + 3; flat(q, 1, y, o.width - 2, 1, D)
        for x, s_ in ((1, 1), (o.width - 2, -1)): flat(q, x, y - 3, 1, 7, D); [flat(q, x + n * s_, y - n, 1, 2 * n + 1, D) for n in (1, 2)]
        return q
    return o
def crate():
    """A delivery crate, 44 x 36, with a paper label for what is in it."""
    o = new(w=44, h=36); board(o, 0, 0, 44, 36, 'wood_light', 2, 4); 
    for x in (2, 36): rect(o, x, 2, 6, 32, C('wood_light', 1)); rect(o, x, 2, 1, 32, C('wood_light', 3)); rect(o, x + 2, 5, 2, 2, INK); rect(o, x + 2, 29, 2, 2, INK)
    line(o, 9, 12, 26, 'wood_light', 0); line(o, 9, 23, 26, 'wood_light', 0); rect(o, 11, 8, 22, 21, INK); rect(o, 12, 9, 20, 19, C('ui_paper', 4)); line(o, 12, 27, 20, 'ui_paper', 1); return o
def tool(metal):
    """An axe and a pick, crossed: 24 x 24."""
    o = new(w=24, h=24)
    for k in range(18): rect(o, 3 + k, 20 - k, 2, 1, C('wood', 3 if k % 6 else 4)); rect(o, 19 - k, 20 - k, 2, 1, C('wood', 2 if k % 6 else 3))
    d = ImageDraw.Draw(o); d.polygon([(15, 1), (21, 3), (22, 10), (17, 8), (14, 5)], fill=C(metal, 3)); d.line([(21, 3), (22, 10)], fill=C(metal, 5)); d.line([(17, 8), (21, 10)], fill=C(metal, 4)); d.line([(14, 4), (16, 7)], fill=C(metal, 1)); rect(o, 17, 4, 2, 2, C(metal, 4))
    for k, (x, y) in enumerate(((1, 9), (1, 8), (2, 7), (2, 6), (3, 5), (4, 4), (5, 3), (6, 2), (7, 2), (8, 1), (9, 1), (10, 1), (11, 2))): rect(o, x, y, 2, 2, C(metal, [5, 4, 3, 3, 3, 3, 4, 4, 3, 3, 2, 2, 1][k]))
    out = new(w=24, h=24); a = o.split()[3]
    for y in range(24):
        for x in range(24):
            if a.getpixel((x, y)) == 0 and any(0 <= x + dx < 24 and 0 <= y + dy < 24 and a.getpixel((x + dx, y + dy)) > 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): out.putpixel((x, y), INK)
    over(out, o); return out
def jar_small():
    """The same jar for a shelf: 26 x 33, clear from (3, 10) to (23, 30)."""
    o = new(w=26, h=33); d = ImageDraw.Draw(o); d.rounded_rectangle([0, 8, 25, 32], 4, outline=INK); d.rounded_rectangle([1, 9, 24, 31], 3, outline=C('ice', 2)); rect(o, 5, 12, 2, 15, (255, 255, 255, 130)); rect(o, 20, 14, 2, 14, (20, 20, 40, 60))
    rect(o, 5, 4, 16, 6, INK); rect(o, 6, 5, 14, 4, C('ice', 2)); rect(o, 7, 5, 2, 4, C('foam', 2)); rect(o, 8, 0, 10, 5, INK); rect(o, 9, 1, 8, 3, C('bark_pale', 3)); line(o, 9, 1, 8, 'bark_pale', 4); return o
def shut():
    """A place in a Display Case that a better one opens: a wooden cover with a brass knob."""
    o = new(w=40, h=52); board(o, 0, 0, 40, 52, 'wood_dark', 2, 7, True); ImageDraw.Draw(o).rectangle([5, 5, 34, 46], outline=C('wood_dark', 0)); line(o, 6, 47, 29, 'wood_dark', 4); rect(o, 35, 6, 1, 41, C('wood_dark', 4)); rect(o, 18, 24, 5, 5, INK); rect(o, 18, 24, 4, 4, C('brass', 3)); rect(o, 18, 24, 2, 2, C('brass', 5)); return o
def shut_page():
    """The same in a binder: a page with no pocket on it yet."""
    o = new(w=40, h=52); d = ImageDraw.Draw(o)
    for k in range(0, 40, 4): rect(o, k, 0, 2, 1, C('ui_paper', 1)); rect(o, k, 51, 2, 1, C('ui_paper', 1))
    for k in range(0, 52, 4): rect(o, 0, k, 1, 2, C('ui_paper', 1)); rect(o, 39, k, 1, 2, C('ui_paper', 1))
    return o
def cutmat():
    """A green cutting mat with a printed grid, a clear strip along its head to write on, and a ruler along its foot."""
    o = new(w=391, h=96); d = ImageDraw.Draw(o); d.rounded_rectangle([0, 0, 390, 95], 3, fill=INK); d.rounded_rectangle([1, 1, 389, 94], 2, fill=C('cloth_green', 1)); line(o, 3, 1, 385, 'cloth_green', 3)
    for x in range(11, 385, 12): rect(o, x, 23, 1, 64, C('cloth_green', 2, 110))
    for y in range(34, 88, 12): rect(o, 5, y, 381, 1, C('cloth_green', 2, 110))
    d.rectangle([4, 22, 386, 87], outline=C('gold', 2))
    for k in range(76): rect(o, 5 + k * 5, 89 if k % 5 else 88, 1, 4 if k % 5 else 6, C('gold', 3))
    return o
def tray_small(lining):
    o = new(w=129, h=90); tray(o, 0, 8, 126, 78, 'wood', lining, 5); drop(o, plate(104, 15), 11, 0, 90, 1, 1); return o


# ================================================================ tournaments at your own tables: a plank for the facts, and cork for three posters
def host():
    im = page('wood_dark', 1, 171, 32); lights(im, 304, 70, [340, 250, 170], 12); o = new(w=601, h=37); board(o, 0, 0, 601, 37, 'wood', 2, 172); engraved(o, 5, 4, 591, 29, 'wood_dark', 1); drop(im, o, 4, 3, 110, 1, 2); corkboard(im, 4, 43, 601, 232, 5); foot_shade(im); keep(im, 'host')


# ================================================================ your own counter, from behind it
def bell():
    """The brass bell on the counter."""
    o = new(w=26, h=22); d = ImageDraw.Draw(o); d.ellipse([1, 15, 24, 21], fill=INK); d.ellipse([2, 15, 23, 20], fill=C('wood_dark', 2)); d.pieslice([3, 4, 22, 28], 180, 360, fill=INK); d.pieslice([4, 5, 21, 27], 180, 360, fill=C('brass', 3)); d.arc([6, 7, 17, 25], 190, 270, fill=C('brass', 5)); rect(o, 3, 16, 20, 2, INK); rect(o, 4, 16, 18, 1, C('brass', 2)); rect(o, 11, 1, 4, 4, INK); rect(o, 12, 2, 2, 2, C('brass', 5)); return o
def till(name='till', pad=(148, 237), x0=156, at=(64, 247)):
    """1.27.0: three of them. till: one card. till_two: a mat for two at their full size (or one, and what comes off the rack), a narrower room. till_row: a mat for up
    to four in a row at two thirds, and only the customer beside it; there the deal is done under the cards (FORMS in src/desk_till.gd).
    1.25.0: the card on its mat; whoever is being served at their own size across the counter, the shop floor and the door behind them; a plank for the
    name; and the counter top to do the deal on. (It was a small window with a small face.)"""
    im = page('wood', 1, 161, 30); lights(im, 400, 240, [330, 240, 160], 12, .8); lights(im, 78, 120, [130, 90], 10, 1.3); drop(im, mat(*pad, 'cloth_green', 1), 4, 4, 110, 2, 3); at and drop(im, bell(), *at, 110, 1, 2)
    fw = 605 - x0; o = new(w=fw, h=186); board(o, 0, 0, fw, 186, 'wood_dark', 2, 162); rect(o, 3, 3, fw - 6, 160, INK); w, h = fw - 8, 158; q = new(w=w, h=h); over(q, damask(w, h, 'cloth_green', 1), 0, 0); r = random.Random(7); d = ImageDraw.Draw(q)
    over(q, wood(w, 60, 9, 13, 'wood_dark', 2, True), 0, 98); rect(q, 0, 95, w, 5, INK); rect(q, 0, 95, w, 4, C('wood_dark', 3)); line(q, 0, 95, w, 'wood_dark', 4); shade(q, 0, 100, w, 4, 60)
    for sx, sw in ((4, 62), (170, 96)) if w > 400 else ((4, 62), (152, 62)) if w > 250 else ((4, 47), (w - 51, 47)):      # shelves of cards on the wall
        for y in (34, 66) if sx < 100 or w < 250 else (34,):
            shelf(q, sx, y, sw)
            for k in range((sw - 4) // 15): x = sx + 3 + k * 15; c = r.choice(['rarity_common', 'rarity_uncommon', 'rarity_rare', 'rarity_epic', 'rarity_mythic']); rect(q, x, y - 20, 13, 20, INK); rect(q, x + 1, y - 19, 11, 18, C(c, 2)); rect(q, x + 3, y - 17, 7, 8, C(r.choice(['water', 'leaf', 'sandstone', 'crystal_violet']), 4)); rect(q, x + 3, y - 7, 7, 3, C('ui_paper', 4))
    x = w - 75 if w > 250 else w + 40; board(q, x - 6, 12, 72, 150, 'wood_dark', 2, 163, True); board(q, x + 1, 19, 58, 146, 'wood', 2, 164, True); rect(q, x + 8, 27, 44, 52, INK)      # the door to the street, in daylight
    for y in range(50): rect(q, x + 9, 28 + y, 42, 1, C('ice', 3 if y > 32 else 2 if y > 14 else 1))
    for bx, k, bw in ((0, 16, 13), (12, 26, 14), (25, 20, 17)): rect(q, x + 9 + bx, 78 - k, bw, k, C('sandstone', 2)); d.polygon([(x + 8 + bx, 78 - k), (x + 9 + bx + bw // 2, 71 - k), (x + 9 + bx + bw, 78 - k)], fill=C('leaf_red', 2)); rect(q, x + 12 + bx, 84 - k, 3, 4, C('light_warm', 1))
    rect(q, x + 29, 28, 2, 50, C('wood', 1)); rect(q, x + 9, 52, 42, 2, C('wood', 1)); d.rectangle([x + 9, 90, x + 50, 150], outline=C('wood', 0), fill=C('wood', 1)); rect(q, x + 51, 84, 5, 10, INK); rect(q, x + 52, 85, 3, 8, C('brass', 4)); lights(q, x + 30, 52, [110, 74, 46], 13, 1.0, (210, 232, 250))
    if w > 400: rect(q, 292, 14, 52, 30, INK); rect(q, 293, 15, 50, 28, C('gold', 2)); line(q, 293, 15, 50, 'gold', 4); rect(q, 296, 18, 44, 22, INK); rect(q, 297, 19, 42, 20, C('cloth_navy', 1)); star(q, 318, 29, 9)      # the shop's sign on the wall
    shade(q, 0, 0, w, h, 26); lights(q, min(90, w // 2), 62, [170, 126, 84], 9, .9, (255, 214, 150))
    for k in range(7): shade(q, 0, k, w, 1, 96 - k * 13); shade(q, k, 0, 1, h, 60 - k * 8); shade(q, w - 1 - k, 0, 1, h, 60 - k * 8)
    over(o, q, 4, 4); over(o, wide_edge(w), 4, 153); engraved(o, 5, 164, fw - 10, 18, 'wood_dark', 1); drop(im, o, x0, 4, 110, 1, 3)
    foot_shade(im, 300); keep(im, name)
def till_two(): till('till_two', (294, 237), 302, (138, 247))
def till_row(): till('till_row', (392, 165), 400, None)
def wide_edge(w):
    """The far edge of a counter, w long."""
    o = new(w=w, h=9); rect(o, 0, 0, w, 9, INK); rect(o, 0, 1, w, 4, C('wood', 4)); line(o, 0, 1, w, 'wood', 5); rect(o, 0, 5, w, 4, C('wood', 2)); line(o, 0, 5, w, 'wood', 0); return o


def dish():
    o = new(w=22, h=6); d = ImageDraw.Draw(o); d.ellipse([0, 0, 21, 5], fill=INK); d.ellipse([1, 0, 20, 4], fill=C('ui_paper', 1)); d.ellipse([4, 1, 17, 3], fill=C('ui_paper', 3)); line(o, 5, 0, 12, 'ui_paper', 4); return o


def token(on=True):
    """One try at the back table: a brass piece lying on the cloth, a star struck in it; or the mark where one lay."""
    o = new(w=30, h=22); d = ImageDraw.Draw(o)
    if not on: d.ellipse([2, 5, 27, 19], outline=(12, 6, 14, 110)); d.ellipse([4, 6, 25, 18], fill=(12, 6, 14, 54)); return o
    d.ellipse([2, 7, 29, 21], fill=(12, 6, 14, 90)); d.ellipse([1, 4, 27, 19], fill=INK); d.ellipse([2, 5, 26, 18], fill=C('brass', 1)); d.ellipse([1, 1, 27, 16], fill=INK); d.ellipse([2, 2, 26, 15], fill=C('brass', 3)); d.arc([3, 3, 25, 14], 150, 320, fill=C('brass', 5)); d.arc([3, 3, 25, 14], -30, 140, fill=C('brass', 1))
    q = new(w=22, h=22); star(q, 11, 11, 9, 'gold', 5); q = q.resize((18, 10), Image.NEAREST); over(o, q, 5, 4); return o
def cushion():
    """What the prize lies on: a purple cushion with a gold cord and a tassel at each corner."""
    o = new(w=74, h=30); d = ImageDraw.Draw(o); d.ellipse([4, 14, 72, 29], fill=(12, 6, 14, 80)); pts = [(8, 8), (37, 4), (66, 8), (71, 16), (66, 24), (37, 27), (8, 24), (3, 16)]
    d.polygon(pts, fill=INK); d.polygon([(x + (1 if x < 37 else -1 if x > 37 else 0), y + (1 if y < 16 else -1 if y > 16 else 0)) for x, y in pts], fill=C('gold', 3)); d.polygon([(10, 10), (37, 6), (64, 10), (68, 16), (64, 21), (37, 24), (10, 21), (6, 16)], fill=C('cloth_purple', 2))
    d.polygon([(11, 10), (37, 7), (60, 10), (50, 14), (22, 15), (8, 16)], fill=C('cloth_purple', 3)); d.polygon([(14, 10), (34, 8), (40, 10), (22, 12)], fill=C('cloth_purple', 4)); d.line([(24, 17), (37, 19), (50, 17)], fill=C('cloth_purple', 1)); d.line([(10, 21), (37, 24), (64, 21)], fill=C('cloth_purple', 1))
    for x, y in ((4, 20), (69, 20), (6, 8), (67, 8)): rect(o, x - 1, y, 4, 7, INK); rect(o, x, y, 2, 6, C('gold', 3)); rect(o, x, y, 2, 1, C('gold', 5))
    return o


def pieces():
    P = PIECES; P['env'] = envelope(); P['quill'] = quill(); P['gavel'] = gavel(); P['loupe'] = loupe(); P['lens'] = lens(); P['lamp'] = lamp(); P['frame_gold'] = frame(); P['frame_empty'] = frame('wood', C('ink', 1)); P.update(boosters()); P.update(goods()); P['stand'] = easel_small(); P['shutter'] = shutter(); P['dish'] = dish(); P['peg'] = peg(); P['jar'] = jar(); P['crate'] = crate(); P['flier'] = flier(); P['next'] = next_arrow(); P['plan'] = blueprint(193, 129, 3); P['plan_wide'] = blueprint(296, 66, 5); P.update({'bp_' + k: bp(k, 1.0 if k in ('size', 'sign', 'loft', 'renown') else 1.46) for k in ('skylight', 'second_till', 'vault', 'line_shaft', 'berth', 'charter', 'size', 'sign', 'loft', 'renown')}); P.update({'tool%d' % i: tool(m) for i, m in enumerate(('iron', 'steel', 'mithril', 'adamant'))}); P['jar_small'] = jar_small(); P['shut'] = shut(); P['shut_page'] = shut_page(); P['cutmat'] = cutmat(); P['prize'] = prize_card(); P.update({'cup_' + n: cup(17, 18, r) for n, r in (('gold', 'gold'), ('silver', 'steel'), ('bronze', 'copper'), ('none', 'coal'))}); [P.update({'tray_' + n: tray_small(r)}) for n, r in (('wine', 'cloth_red'), ('navy', 'cloth_navy'), ('green', 'cloth_green'))]
    for n, r in (('red', 'cloth_red'), ('green', 'cloth_green'), ('blue', 'cloth_blue'), ('gold', 'gold'), ('gray', 'stone')): P['wax_' + n] = wax(r)
    for n, r, up in (('up', 'cloth_green', 1), ('down', 'cloth_red', 0)):      # buyers want it more than usual; they are tired of it
        o = new(w=10, h=10); q = [(4, 0), (5, 0), (9, 5), (6, 5), (6, 9), (3, 9), (3, 5), (0, 5)]; ImageDraw.Draw(o).polygon([(a, b if up else 9 - b) for a, b in q], fill=C(r, 3), outline=INK); P[n] = o
    P['token_on'] = token(); P['token_off'] = token(False); P['cushion'] = cushion()      # 1.24.0
    P['stamp'] = stamp(); P['postmark'] = postmark(); P['plate'] = plate(24, 13)
    for n, r, b in (('green', 'cloth_green', 1), ('navy', 'cloth_navy', 1), ('wine', 'cloth_red', 1), ('violet', 'cloth_purple', 1)): P['mat_' + n] = mat(48, 60, r, b)
    pack_pieces()


def snap(im):
    """Every solid pixel in the palette's own color nearest to it: glass and shade are laid on as washes, and come out between two of them."""
    cols = sorted({tuple(int(h[k:k + 2], 16) for k in (1, 3, 5)) for r in PAL.values() for h in r}); known = set(cols); near = {}; o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            c = px[x, y]
            if c[3] < 255 or c[:3] in known: continue
            if c[:3] not in near: near[c[:3]] = min(cols, key=lambda q: 3 * (q[0] - c[0]) ** 2 + 4 * (q[1] - c[1]) ** 2 + 2 * (q[2] - c[2]) ** 2)
            px[x, y] = near[c[:3]] + (255,)
    return o
def pack_pieces():
    """All the loose pieces into one sheet, tallest first."""
    names = sorted(PIECES, key=lambda n: (-PIECES[n].height, n)); SW = 512; x = y = row = 0; at = {}
    for n in names:
        p = PIECES[n]
        if x + p.width > SW: x = 0; y += row + 1; row = 0
        at[n] = [x, y, p.width, p.height]; x += p.width + 1; row = max(row, p.height)
    sh = new(w=SW, h=y + row)
    for n in names: sh.paste(snap(PIECES[n]), (at[n][0], at[n][1]))
    sh.save(OUT + 'desk280.png'); json.dump(at, open(ROOT + 'data/desk280.json', 'w'), separators=(',', ':'))
    if os.environ.get('PREVIEW'): b = new((118, 108, 128, 255), sh.width, sh.height); b.alpha_composite(sh); b.convert('RGB').resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(os.environ['PREVIEW'] + '/pieces.png')
    print('pieces', len(at), sh.size)


PAGES = {'duel': duel, 'shop_bakery': shop_bakery, 'shop_apoth': shop_apoth, 'letters': letters, 'auction': auction, 'grading': grading, 'repairs': repairs, 'gallery': gallery, 'window': window, 'cellar': cellar, 'bin': bin_, 'tradein': tradein, 'decks': decks, 'snacks': snacks, 'vending': vending, 'rack': rack, 'sets': sets, 'library': library, 'tables': tables, 'press': press, 'proofs': proofs, 'case': case, 'singles': singles, 'stock': stock, 'chest': chest, 'craft': craft, 'today': today, 'marketing': marketing, 'production': production, 'plans': plans, 'wren': wren, 'shop_smith': shop_smith, 'shop_stable': shop_stable, 'shop_outfit': shop_outfit, 'shop_tavern': shop_tavern, 'shop_guild': shop_guild, 'shop_rival': shop_rival, 'shop_exchange': shop_exchange, 'shop_market': shop_market, 'shop_arena': shop_arena, 'staff': staff, 'millrow': millrow, 'door': door, 'till': till, 'till_two': till_two, 'till_row': till_row, 'host': host, 'contracts': contracts, 'bin_cards': bin_cards, 'pieces': pieces}
if __name__ == '__main__':
    for nm in (sys.argv[1:] or PAGES): PAGES[nm]()
