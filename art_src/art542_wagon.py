# The digging game: the page of whoever trades far down in the ground (assets/ui/desk_shop_wagon.png): at the left the trader in the light of a lantern, the rock behind them held up by
# timber; at the right the side of the wagon let down, with six places for what is on sale today. Painted with the tools of art280_desks.py.   python3 art542_wagon.py   (PREVIEW=<folder> writes a copy twice the size)
import art280_desks as D
from art280_desks import *

def cave(q, kind, r):
    w, h = q.size; rock = Image.open(ROOT + 'assets/dig/meadow_tops.png').convert('RGB').crop((276, 30, 276 + w, 30 + h)); px = rock.load()
    for y in range(h):
        for x in range(w): k = .46 + .10 * (1 - y / h); px[x, y] = tuple(int(v * k) for v in px[x, y])
    over(q, rock.convert('RGBA')); d = ImageDraw.Draw(q)
    for x in (2, w - 14):                                                 # posts and a beam: somebody made sure the roof stays up
        rect(q, x, 0, 12, h, INK); over(q, wood(10, h, 31 + x, 60, 'wood_dark', 2, True), x + 1, 0); rect(q, x + 1, 0, 1, h, C('wood', 3))
    rect(q, 0, 6, w, 15, INK); over(q, wood(w, 13, 8, 70, 'wood_dark', 2), 0, 7); line(q, 0, 7, w, 'wood', 4); line(q, 0, 19, w, 'wood_dark', 0)
    for x in (6, w - 10): nail(q, x, 11, 'iron')
    for (x, y, s) in ((10, h - 62, 34), (w - 50, h - 58, 36), (18, h - 90, 26)):      # crates of goods behind them
        rect(q, x, y, s, s, INK); over(q, wood(s - 2, s - 2, x, 9, 'wood', 2), x + 1, y + 1); d.rectangle([x + 1, y + 1, x + s - 2, y + s - 2], outline=C('wood', 3)); d.line([x + 3, y + s - 4, x + s - 4, y + 3], fill=C('wood', 1), width=2)
    x, y = 34, 21; rect(q, x + 4, y, 1, 9, C('iron', 3)); lights(q, x + 4, y + 18, [120, 84, 54, 30], 22, 1.0, (255, 190, 100))      # the lantern on its hook
    rect(q, x, y + 9, 9, 3, INK); rect(q, x - 1, y + 12, 11, 15, INK); rect(q, x, y + 12, 9, 13, C('fire', 4)); rect(q, x + 2, y + 13, 5, 10, C('fire', 5)); rect(q, x + 4, y + 12, 1, 13, C('iron', 2)); rect(q, x, y + 25, 9, 2, C('iron', 3)); rect(q, x + 1, y + 10, 7, 1, C('iron', 4))
D.inn_wall = cave

def shop_wagon():
    im = shopkeep('wagon', 'wood_dark'); X, WD = 198, 404
    o = new(w=WD, h=296); board(o, 0, 0, WD, 296, 'wood', 2, 171); engraved(o, 8, 5, WD - 16, 18, 'wood', 1)
    for r_ in range(3):
        for c in range(2):
            x, y = 7 + c * 197, 29 + r_ * 88; w, h = 193, 82
            rect(o, x, y, w, h, INK); over(o, wood(w - 2, h - 2, 5 + r_ * 3 + c, 27, 'wood_dark', 1), x + 1, y + 1)
            for k in range(6): shade(o, x + 1, y + 1 + k, w - 2, 1, 110 - k * 18)
            q = velvet(54, 66, 'cloth_red', 1, 3 + c + r_ * 2); rect(o, x + 7, y + 8, 56, 68, INK); over(o, q, x + 8, y + 9); lights(o, x + 36, y + 40, [44, 30, 18], 10, 1.0, (255, 210, 140)) if False else None
            ImageDraw.Draw(o).rectangle([x + 11, y + 12, x + 58, y + 71], outline=C('gold', 2))
            rect(o, x + 69, y + 8, 117, 68, INK); rect(o, x + 70, y + 9, 115, 66, C('ui_paper', 4)); line(o, x + 70, y + 9, 115, 'ui_paper', 5); rect(o, x + 70, y + 74, 115, 1, C('ui_paper', 2))
    for x in (2, WD - 5):
        for y in (40, 128, 216): nail(o, x - (0 if x < 9 else 0), y, 'iron')
    drop(im, o, X, 4, 110, 1, 3); foot_shade(im, 300); keep(im, 'shop_wagon')
if __name__ == '__main__': shop_wagon()
