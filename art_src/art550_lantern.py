"""The dig: the five lanterns you can carry, 24 x 24, into the desk's sheet of pictures (lantern0 to lantern4). `look` draws them large to /tmp/lanterns.png."""
import json, glob, sys
from PIL import Image
R = '/home/claude/tcg-dig/'; J = R + 'data/desk280.json'; F = glob.glob(R + 'assets/ui/desk280.png')[0]
LINE = (26, 18, 32)
#        dark, mid, light, shine of the frame      | the glass: dark, mid, light          | the light in it: edge, heart
L = [[(74, 44, 34), (112, 70, 48), (146, 98, 64), (182, 134, 92)], [(86, 60, 44), (128, 90, 58), (168, 122, 74)], [(226, 146, 62), (255, 214, 128)]], \
    [[(122, 78, 26), (186, 128, 40), (232, 180, 66), (255, 232, 146)], [(120, 78, 40), (190, 128, 58), (238, 184, 92)], [(255, 196, 84), (255, 246, 196)]], \
    [[(80, 88, 112), (132, 142, 168), (184, 194, 214), (236, 242, 252)], [(92, 84, 150), (110, 170, 196), (196, 226, 170)], [(255, 214, 236), (255, 255, 255)]], \
    [[(44, 78, 112), (84, 128, 164), (146, 188, 212), (222, 244, 255)], [(52, 84, 140), (94, 142, 204), (164, 208, 246)], [(204, 232, 255), (255, 255, 255)]], \
    [[(30, 26, 58), (58, 50, 102), (98, 88, 154), (176, 164, 226)], [(28, 24, 66), (48, 44, 108), (92, 84, 176)], [(255, 236, 160), (255, 255, 255)]]
# the lantern, row by row: . nothing  # line  a b c d the frame from dark to shine  x y z the glass  e f the light
P = ["........######..........",
     ".......#cddcbb#.........",
     "......#c#....#b#........",
     "......#c#....#b#........",
     "......#c######b#........",
     ".......#bccccb#.........",
     "......#cddccbba#........",
     ".....#cddcccbbaa#.......",
     "....#bbbbbbbaaaaa#......",
     ".....###########........",
     ".....#cxxyyyyxa#........",
     ".....#cxyyeeyya#........",
     ".....#cyyeeeeya#........",
     ".....#cyzeffeya#........",
     ".....#cyzeffeya#........",
     ".....#cyzefffya#........",
     ".....#cyzeffeya#........",
     ".....#cxyyeeyya#........",
     ".....#cxxyyyyxa#........",
     "....#############.......",
     "...#dcccccbbbbbaa#......",
     "...#cbbbbbbbaaaaa#......",
     "...###############......",
     "........................"]
def paint(k):
    fr, gl, li = L[k]; im = Image.new('RGBA', (24, 24)); q = im.load(); c = {'#': LINE, 'a': fr[0], 'b': fr[1], 'c': fr[2], 'd': fr[3], 'x': gl[0], 'y': gl[1], 'z': gl[2], 'e': li[0], 'f': li[1]}
    for y, r in enumerate(P):
        for x, ch in enumerate(r):
            if ch in c: q[x + 1, y] = c[ch] + (255,)
    if k == 2:                                                        # glass that breaks the light into colors
        for y in range(10, 19):
            for x in range(8, 14):
                if q[x + 1, y][:3] in (gl[0], gl[1], gl[2]): q[x + 1, y] = [(236, 120, 130), (244, 190, 110), (222, 232, 130), (130, 216, 160), (120, 178, 236), (170, 136, 226)][(x + y) % 6] + (255,)
    if k == 4:                                                        # one star, and small ones round it
        for y in range(10, 19):
            for x in range(6, 14):
                if q[x + 1, y][:3] in (li[0], li[1]): q[x + 1, y] = gl[1] + (255,)
        for x, y in ((11, 10), (11, 11), (11, 12), (11, 13), (11, 14), (11, 15), (11, 16), (11, 17), (11, 18), (8, 14), (9, 14), (10, 14), (12, 14), (13, 14), (14, 14), (10, 13), (12, 13), (10, 15), (12, 15)):
            q[x, y] = li[1 if abs(x - 11) + abs(y - 14) < 3 else 0] + (255,)
        for x, y in ((9, 11), (13, 17), (9, 17)): q[x, y] = (176, 164, 226, 255)
    return im
def small(im):
    """The same at 16 pixels, for a list."""
    a = im.crop((3, 0, 20, 23)).resize((12, 16), Image.LANCZOS); q = a.load(); pal = sorted({im.getpixel((x, y))[:3] for x in range(24) for y in range(24) if im.getpixel((x, y))[3]})
    for y in range(a.height):                                         # hard edges, and the colors it was painted in
        for x in range(a.width): r, g, b, t = q[x, y]; q[x, y] = (0, 0, 0, 0) if t < 110 else min(pal, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2) + (255,)
    return a
ims = [paint(k) for k in range(5)]
s = Image.new('RGBA', (24 * 8 * 5, 192), (70, 50, 40, 255))
for k in range(5): s.alpha_composite(ims[k].resize((192, 192), Image.NEAREST), (k * 192, 0))
s.convert('RGB').save('/tmp/fx/lanterns.png')
if 'look' not in sys.argv:
    d = json.loads(open(J).read()); im = Image.open(F).convert('RGBA')
    for k in range(5):
        n = 'lantern%d' % k
        if n in d: x0, y0 = d[n][:2]
        else:
            if 'lantern0' not in d: im2 = Image.new('RGBA', (im.width, im.height + 26)); im2.paste(im, (0, 0)); base = (2, im.height + 1); im = im2
            else: base = (d['lantern0'][0], d['lantern0'][1])
            x0, y0 = base[0] + k * 26, base[1]
        im.paste(ims[k], (x0, y0)); d[n] = [x0, y0, 24, 24]
    im.save(F); open(J, 'w').write(json.dumps(d)); print(im.size)
    I = R + 'assets/dig/items.png'; a = Image.open(I).convert('RGBA'); b = Image.new('RGBA', (24 * 35, 40)); b.paste(a.crop((0, 0, 24 * 30, 40)), (0, 0))      # and among the small pictures of things, columns 30 to 34 (run this after art540_farm.py, which writes the thirty before them)
    for k in range(5): b.paste(small(ims[k]), (24 * (30 + k) + 1, 0)); b.paste(ims[k], (24 * (30 + k), 16))
    b.save(I)
