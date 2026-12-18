# 0.92.0 (cardsframe): the hero's gloves for the card pictures: brown leather printer's gloves with ink-stained fingertips, no skin
# showing, so a picture fits every player's hero. Drawn with the kit at their own size (shaded by form, outlined): point (the index
# finger out to the right), fist (closed, the knuckles to the right: holding a mallet, a horn, a card's edge), palm (open and up).
# Each returns (rgba array, wrist point): the wrist is where the sleeve leaves the picture's edge.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

def _fist(c, L, with_index):
    fist = c.rrect(7, 7, 18, 21, 4); c.sphere(fist, L, 11, 11, 8, 8)
    for k, y in enumerate((9, 12, 15, 18)):                                    # the curled fingers' knuckles, toward the right
        if k == 0 and with_index: continue
        c.sphere(c.ellipse(18, y, 2.4, 1.7), L, 17.4, y - 0.6, 2.4, 1.7)
    c.fill(c.poly([(9, 13.5), (17, 12.5), (17.5, 14.5), (10, 16)]), L, 0.74)    # the thumb across them

def glove(pose):
    if pose == 'palm':
        c = Canvas(30, 24, PAL); L = c.material('leather'); K = c.material('ink'); S = c.material('cloth_brown')
        c.cylinder(c.rect(10, 17, 20, 24), S, 10, 20); c.fill(c.rect(9, 15, 21, 18), L, 0.3)
        c.sphere(c.ellipse(15, 12, 9, 5), L, 13, 9, 9, 6); c.fill(c.ellipse(15, 11.5, 5.5, 2.2), L, 0.4)
        for k, (x0, x1) in enumerate(((7, 5), (11, 10), (15.5, 15.5), (20, 21))):
            c.fill(c.poly([(x0 - 1.3, 10), (x0 + 1.3, 10), (x1 + 1.2, 4), (x1 - 1.2, 4)]), L, 0.72 - 0.07 * k)
            c.fill(c.rect(int(x1) - 1, 3, int(x1) + 1, 5), K, 0.55)
        c.fill(c.poly([(22, 12), (26.5, 8), (27.5, 9.5), (24, 14)]), L, 0.6); c.fill(c.rect(26, 7, 28, 9), K, 0.55)
        return arr(outline(c.render(min_patch=2), PAL)), (15, 24)
    c = Canvas(32, 24, PAL); L = c.material('leather'); K = c.material('ink'); S = c.material('cloth_brown')
    c.cylinder(c.rect(0, 10, 6, 24), S, 0, 6); c.fill(c.rect(5, 10, 8, 22), L, 0.3)
    _fist(c, L, pose == 'point')
    if pose == 'point':
        c.fill(c.poly([(16, 8), (27, 6.5), (27.5, 9.5), (16.5, 11)]), L, 0.8); c.add(c.poly([(16, 10.2), (27.5, 8.6), (27.5, 9.6), (16.5, 11)]), -0.32)
        c.fill(c.rect(26, 6, 29, 10) & c.poly([(16, 8), (29.5, 6), (29.5, 9.6), (16.5, 11)]), K, 0.6)
    return arr(outline(c.render(min_patch=2), PAL)), (0, 17)

if __name__ == '__main__':
    items = [(p, img(glove(p)[0])) for p in ('point', 'fist', 'palm')]
    for n, im in items: print(report_line(report(im, PAL, 'small', n)))
    sheet(items, '/tmp/cf_glove/g.png', scale=8, bg=(120, 150, 90))
