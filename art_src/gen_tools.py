"""The tools the player takes out to gather: an axe for wood, a pickaxe for stone. Drawn lying on their side, grip at the left, like the weapons."""
from PIL import Image
O = (36, 26, 34, 255); H0, H1, H2 = (74, 52, 36, 255), (122, 86, 54, 255), (160, 122, 78, 255); S0, S1, S2 = (110, 120, 136, 255), (168, 180, 196, 255), (220, 230, 240, 255)
def new(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def put(im, rows, x0, y0, pal):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != '.': im.putpixel((x0 + dx, y0 + dy), pal[ch])
PAL = {'o': O, 'a': H0, 'b': H1, 'c': H2, 's': S0, 't': S1, 'u': S2}
axe = new(24, 13)
put(axe, ['................oooo....',
          '...............otuuto...',
          '...............otuuuto..',
          '...............ostuuto..',
          '.ooooooooooooooosttuto..',
          'obcbbcbbbcbbbbcbsttuuto.',
          'oabaabaaabaaaabassttuto.',
          '.oooooooooooooooosstuto.',
          '................osstuuo.',
          '................ossttuo.',
          '.................ossto..',
          '..................ooo...'], 0, 0, PAL)
axe.save('../assets/actors/w_axe.png')
pick = new(24, 15)
# The head is an arc across the end of the handle whose two points sweep BACK toward the grip, as a pickaxe's do: stood upright, they droop.
head = {}
for y in range(15):
    xc = 20.0 - ((y - 7) ** 2) / 8.5; half = 1.1 + 0.9 * (1.0 - abs(y - 7) / 7.0)
    for x in range(24):
        if abs(x - xc) <= half: head[(x, y)] = S0 if x - xc < -half * 0.34 else (S1 if x - xc < half * 0.34 else S2)
put(pick, ['.ooooooooooooooooooo',
           'obcbbcbbbcbbbbcbbcbo',
           'oabaabaaabaaaabaabao',
           '.ooooooooooooooooooo'], 0, 6, PAL)
for (x, y) in head:
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if 0 <= x + dx < 24 and 0 <= y + dy < 15 and (x + dx, y + dy) not in head: pick.putpixel((x + dx, y + dy), O)
for (x, y), c in head.items(): pick.putpixel((x, y), c)
pick.save('../assets/actors/w_pick.png')
print('tools written')
