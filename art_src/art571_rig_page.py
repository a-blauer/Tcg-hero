# 2.2.0: the page of the digging machine (src/rig_window.gd): a tunnel held up by timber on the left, where it stands, a board under it for its figures, and planks on the right for what it can be given.
#   python3 art571_rig_page.py     writes assets/ui/desk_rig.png (the machine and its parts: art570_rigs.py)
from art280_desks import *
from art280_desks import H as PH

def tunnel(w, h, floor):
    """Earth cut open: a wall with stones in it, and trodden ground in front."""
    r = random.Random(7); o = new(C('soil', 1), w, h); d = ImageDraw.Draw(o)
    for k in range(150):                                               # clods, darker and lighter
        x, y, a, b = r.randint(-6, w), r.randint(-4, floor), r.randint(4, 15), r.randint(2, 6); d.ellipse([x, y, x + a, y + b], fill=C('soil', r.choice([0, 0, 1, 2])))
    for k in range(26):                                                # stones, each lit on top
        x, y, a = r.randint(4, w - 14), r.randint(8, floor - 12), r.randint(5, 11); b = max(4, a * 2 // 3); d.ellipse([x, y, x + a, y + b], fill=C('stone', 1), outline=C('soil', 0)); d.arc([x + 1, y + 1, x + a - 1, y + b - 1], 190, 320, fill=C('stone', 3))
    for x, y in ((28, 30), (31, 33), (176, 54), (180, 51), (183, 56)): rect(o, x, y, 2, 2, C('copper', 3)); rect(o, x, y, 1, 1, C('copper', 4))      # a little ore
    for k in range(9): shade(o, 0, k, w, 1, 150 - k * 16)
    rect(o, 0, floor, w, h - floor, C('dirt', 1)); line(o, 0, floor, w, 'soil', 0); line(o, 0, floor + 1, w, 'dirt', 3)
    for k in range(90): x, y = r.randint(0, w), r.randint(floor + 3, h); rect(o, x, y, r.randint(2, 9), 1, C('dirt', r.choice([0, 2, 2, 3])))
    for y in (floor + 15, floor + 29):                                 # where its tracks have been
        for x in range(0, w // 2 - 10, 6): rect(o, x, y, 4, 2, C('dirt', 0)); rect(o, x, y + 2, 4, 1, C('dirt', 3))
    for k in range(6): shade(o, 0, floor + k, w, 1, 60 - k * 10)
    return o
def rig():
    im = page('wood_dark', 1, 23, 30); x, y, w, h = 10, 8, 224, 146
    rect(im, x - 2, y - 2, w + 4, h + 4, INK); over(im, tunnel(w, h, 92), x, y); lights(im, x + w // 2, y + 64, [104, 78, 50], 15)
    for px in (x - 1, x + w - 11): o = new(w=12, h=h); board(o, 0, 0, 12, h, 'wood', 2, 5 + px, True); drop(im, o, px, y, 110, 2, 0)
    o = new(w=w + 6, h=15); board(o, 0, 0, w + 6, 15, 'wood', 2, 31); drop(im, o, x - 3, y - 3, 130, 0, 3)
    for nx in (x + 3, x + w - 8): nail(im, nx, y + 3)
    o = new(w=230, h=PH - 166); board(o, 0, 0, 230, PH - 166, 'wood_dark', 2, 12); rect(o, 3, 3, 224, PH - 172, C('ui_walnut', 1)); ImageDraw.Draw(o).rectangle([3, 3, 226, PH - 170], outline=C('ui_walnut', 0)); line(o, 4, PH - 170, 222, 'wood_dark', 4); drop(im, o, 7, 161, 120, 2, 3)
    b = wood(W - 246, PH, 45, 26, 'wood', 2); over(im, b, 246, 0); rect(im, 244, 0, 2, PH, INK); rect(im, 246, 0, 1, PH, C('wood', 4))
    for k in range(6): shade(im, 247 + k, 0, 1, PH, 50 - k * 8)
    lights(im, 430, 120, [260, 180], 10); foot_shade(im, PH - 5); keep(im, 'rig')

if __name__ == '__main__': rig()
