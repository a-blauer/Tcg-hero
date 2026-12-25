#!/usr/bin/env python3
"""1.17.0: the pictures of zone armor for the body, hands and feet, drawn as pieces of armor (assets/ui/zgear.png, columns 5 to 7 and 9 to 11).
   Gloves were one mitten for all 24 sets, and body and boots were strips cut off the hero's sheet: two bricks for a pair of boots.
   Each set keeps its own metal or cloth, trim and emblem (art111_zone_sets.SETS).   `look` writes /tmp/zgear.png too."""
import json, os, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PAL = json.load(open(R + '/data/palette.json')); PAL = PAL.get('ramps', PAL)
sys.path.insert(0, R + '/art_src')
from art111_zone_sets import SETS
INK = (26, 18, 32, 255)
def tone(ramp, t):
    r = PAL[ramp]; h = r[min(len(r) - 1, max(0, int(round(t * (len(r) - 1) / 5.0))))].lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
# lower case: the set's own material, dark to light (a to f); capitals: its trim; digits: its accent; '#': outline
GAUNTLET = [
"....##..##..##......",
"...#fd##fd##ed#.....",
"...#ec##ec##dc#.....",
"...####.####.###.##.",
"...#fd##fd##ed##ed#.",
"...#ec##ec##dc#edc#.",
"...#############dc#.",
"...#feeeddddcc#dc#..",
"...#edddddcccbbc#...",
"...#dd4ddd4ccbb#....",
"...#cccccccbbb#.....",
"....###########.....",
"....#FEEDDDCCB#.....",
"....#DCCCCCBBA#.....",
"...#############....",
"...#feeddddcccb#....",
"..#feddddddccccb#...",
"..#############b#...",
".#EFFEEEDDDDCCCBB#..",
".#################.."]
GLOVE = [
".....##.##..........",
"....#ee#ed##........",
"....#ed#ed#dc#......",
"..###ed#ed#dc#......",
".#ee#ed#ed#dc#......",
".#ed#ed#dd#dc#.##...",
".#ed#eddddcdc##dc#..",
".#eddeddddcccccdc#..",
".#eddddddddcccccb#..",
"..#edddddddcccbb#...",
"..#eddddddcccbb#....",
"...#edddddcccb#.....",
"....#dddddccb#......",
"....#cccccbbb#......",
"...#FEEDDDDCCB#.....",
"...#EDDDDDCCBB#.....",
"...#D5DD5DD5CA#.....",
"...#CCCCCCBBBA#.....",
"....###########....."]
BOOT = [
"..#########....",
".#FEEEDDDCB#...",
".#EDDDDDCCB#...",
"..#########....",
"..#edddddcb#...",
"..#edddddcb#...",
"..#edddddcb#...",
"..#dddddccb#...",
"..#EDDDDDCB#...",
"..#CC5CCCBA#...",
"..#edddddcb#...",
"..#eddddddcb##.",
"..#eddddeeddccb#",
".#ddddddddddddcb#",
".#cddddddddddccb#",
".#BCCCCCCCCCBBAA#",
".################"]
GREAVE = [
"...###.........",
"..#fed##.......",
".#feeddc##.....",
".#EDDDDCCB#....",
"..#########....",
"..#feeddcb#....",
"..#fdddccb#....",
"..#edddccb#....",
"..#edddccb#....",
"..#########....",
"..#FEDDDCB#....",
"..#########....",
"..#eddddccb###.",
"..#edddedddccb##",
".############cbb#",
".#feeed#eedd#ccb#",
".#ddddd#dddc#cbb#",
".################"]
PLATE = [
"..........##",
"...#####.#aa",
"..#feddd##aa",
".#feeddddE#a",
".#feddddcED#",
"#eeddddccdED",
"#EEDDDDC#eed",
"##ddddcc#eed",
".#DDDDC#eedd",
"..#####eeddd",
"...#feeedddd",
"...#feeddddd",
"...#eeeddddd",
"....#eeddddd",
"....#edddddd",
"....#FEEDDD5",
"...#fe#ed#dd",
"...#ed#ed#dd",
"...#dc#dc#dc",
"....##.##.##"]
TUNIC = [
"..........##",
"......###Caa",
"....##ee#Da#",
"..##eeedd#D#",
".#eeeddddd#D",
".#eedddddddC",
"#eedddd#dddd",
"#eedddc#eddd",
"#edddc#eeddd",
"#EDDCB#edddd",
".####.#edddd",
"......#edddd",
"......#edddd",
"......#eeddd",
"......#EDDD5",
"......#CCCCB",
".....#eedddd",
".....#eddddd",
"....#EDDDDDD",
"....########"]
EMBLEM = {'flower': [".1.", "141", ".1."], 'leaf': ["..4", ".41", "41."], 'wheat': ["4.4", ".4.", "4.4", ".1."], 'wave': ["4..4", ".44."], 'rivets': ["4.4", "...", "4.4"], 'spots': ["4..", "..4", ".4."],
    'sun': [".4.4.", "4444.", ".4544", "4444.", ".4.4."], 'ribs': ["44.44", ".....", "44.44", ".....", "44.44"], 'flame': [".4.", "44.", "454", ".4."], 'gem': [".5.", "454", "343", ".3."], 'flake': ["4.4", ".5.", "4.4"], 'patch': ["444", "424", "444"], 'none': []}
def put(im, art, s, ox, oy, dark=0):
    px = im.load()
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in '. ' or not (0 <= ox + x < 24 and 0 <= oy + y < 24): continue
            if ch == '#': col = INK
            elif ch.isdigit(): col = tone(s['acc'], int(ch))
            elif ch.islower(): col = tone(s['mat'], max(0, 'abcdef'.index(ch) - dark))
            else: col = tone(s['trim'], max(0, 'ABCDEF'.index(ch) - dark))
            px[ox + x, oy + y] = col
def mirror(half):
    """A body piece from its left half: the right half is the same, a tone darker, as the light falls from the upper left."""
    down = {**{c: 'aabcde'['abcdef'.index(c)] for c in 'abcdef'}, **{c: 'AABCDE'['ABCDEF'.index(c)] for c in 'ABCDEF'}}
    return [r + ''.join(down.get(c, c) for c in reversed(r)) for r in half]
def icon(kind, s, heavy):
    im = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    if kind == 'body':
        put(im, mirror(PLATE if heavy else TUNIC), s, 0, 2); e = EMBLEM.get(s['emblem'], []); w = max([len(r) for r in e], default=0); y0 = 9 if heavy else 10
        for y, r in enumerate(e):
            for x, ch in enumerate(r):
                if ch != '.': im.putpixel((12 - (w + 1) // 2 + x, y0 + y), tone(s['acc'], int(ch)))
        if s['base'] == 'mail' or s['base'] == 'scale':
            for y in range(11, 17):
                for x in range(6, 18):
                    if (x + y * 2) % 4 == 0 and im.getpixel((x, y)) not in (INK,) and im.getpixel((x, y))[3]: im.putpixel((x, y), tone(s['mat'], 1.6))
    elif kind == 'hand': put(im, GAUNTLET if heavy else GLOVE, s, 2, 2)
    else:
        art = GREAVE if heavy else BOOT; put(im, art, s, 0, 2 if heavy else 3, 1); put(im, art, s, 7, 5 if heavy else 6)
        if s['greave'] == 'fur':                                     # a ruff of fur at the top of each
            for ox, oy, d in ((0, 3, 1), (7, 6, 0)):
                for x in range(1, 12):
                    for y in range(0, 4 if x % 3 else 5): im.putpixel((min(23, ox + x), oy + y), INK if y == (3 if x % 3 else 4) or x in (1, 11) else tone('fur_cream', 5 - d - (x > 7) - (y > 1)))
    return im
if __name__ == '__main__':
    Z = Image.open(R + '/assets/ui/zgear.png').convert('RGBA')
    for n, s in enumerate(SETS[:24]):
        zi, si = divmod(n, 2); heavy = si == 0
        for k, kind in enumerate(('body', 'hand', 'feet')):
            at = ((5 + si * 4 + k) * 24, zi * 24); Z.paste((0, 0, 0, 0), (at[0], at[1], at[0] + 24, at[1] + 24)); Z.paste(icon(kind, s, heavy), at)
    Z.save(R + '/assets/ui/zgear.png')
    if len(sys.argv) > 1: B = Image.new('RGBA', Z.size, (60, 34, 24, 255)); B.alpha_composite(Z); B.resize((Z.width * 5, Z.height * 5), 0).crop((480, 0, 1680, 1440)).save('/tmp/zgear.png')
    print('installed', Z.size)
