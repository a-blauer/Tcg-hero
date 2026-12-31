# Test 2: the page of Hesper's stall with her seeds on it (assets/ui/desk_shop_seeds.png): the awning over the whole stall, a dark shelf for four packets, and the counter
# below it for what else she has today. Painted with the tools of art280_desks.py.   python3 art500_seeds.py   (PREVIEW=<folder> writes a copy twice the size)
from art280_desks import *

def shop_seeds():
    im = shopkeep('market', 'wood'); d = ImageDraw.Draw(im); X, WD = 198, 404
    o = new(w=WD, h=184); board(o, 0, 0, WD, 184, 'wood', 2, 153); rect(o, 5, 14, WD - 10, 164, INK); over(o, wood(WD - 12, 162, 23, 27, 'wood_dark', 0), 6, 15)      # the shelf, with four places on it
    for k in range(6): shade(o, 6, 15 + k, WD - 12, 1, 120 - k * 18)
    for k in range(1, 4): rect(o, 3 + k * 100, 14, 2, 164, INK); rect(o, 5 + k * 100, 15, 1, 162, C('wood', 1))
    r = random.Random(12)
    for k in range(4):                                                       # a heap of loose earth and a few seeds along the foot of each place
        for q in range(46):
            x = 10 + k * 100 + r.randint(0, 82); y = 176 - int(3.2 * abs(math.sin((x - 10 - k * 100) / 86. * math.pi)) * r.random()); o.putpixel((x, y), C('soil', r.choice((1, 2, 2, 3))))
    drop(im, o, X, 26, 110, 1, 3)
    n = WD // 15 + 1
    for k in range(n):                                                       # the awning: its stripes, and a scalloped edge that throws a shadow on the shelf
        a = X + k * 15; b = min(X + WD, a + 15); c = 'cloth_green' if k % 2 else 'cloth_white'
        if b - a < 4: break
        d.polygon([(a, 4), (b, 4), (b, 20), ((a + b) // 2, 26), (a, 20)], fill=C(c, 3 if k % 2 else 4), outline=INK); rect(im, a + 1, 5, b - a - 1, 2, C(c, 4 if k % 2 else 5))
    rect(im, X - 1, 2, WD + 2, 4, INK); rect(im, X, 3, WD, 2, C('wood', 4))
    o = new(w=WD, h=84); board(o, 0, 0, WD, 84, 'wood', 2, 157); rect(o, 5, 5, WD - 10, 74, INK); over(o, velvet(WD - 12, 72, 'cloth_green', 1, 9), 6, 6)                 # the counter: green cloth over it
    for k in range(5): shade(o, 6, 6 + k, WD - 12, 1, 90 - k * 18)
    drop(im, o, X, 214, 110, 1, 3); foot_shade(im, 300); keep(im, 'shop_seeds')

if __name__ == '__main__': shop_seeds()
