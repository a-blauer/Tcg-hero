"""The dig: rails and the mine cart (assets/dig/rails.png, read by src/dig_rails.gd). `look` draws them large to /tmp/fx/rails.png.
Top row: sixteen pieces of 16 x 16, one for each way a tile can be joined to its neighbors (1 north, 2 east, 4 south, 8 west added up). Under it the cart, 32 x 28 a picture: seen from the side and
from the front, each in two halves (the far side with the inside, the near side) so that whoever rides stands between them, each with its wheels turned two ways."""
import sys, math
from PIL import Image
R = '/home/claude/tcg-dig/'
LINE = (26, 18, 32); STEEL = [(58, 60, 74), (104, 110, 128), (152, 160, 178), (214, 222, 234)]; WOOD = [(58, 38, 30), (92, 60, 42), (124, 84, 56), (152, 108, 72)]; RUST = [(92, 50, 38), (140, 80, 50), (178, 112, 66)]
def rails():
    im = Image.new('RGBA', (256, 16)); q = im.load()
    def dot(k, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16: q[k * 16 + x, y] = c + (255,)
    def straight(k, up, only=None):
        # sleepers across, then two rails along
        for n, s in enumerate((1, 6, 11)):
            for a in range(1, 15):
                for t in range(3):
                    x, y = (a, s + t) if up else (s + t, a)
                    if only and not only(x, y): continue
                    dot(k, x, y, WOOD[3 if t == 0 and up else (2 if t < 2 else 0)] if (a * 7 + n * 5) % 9 else WOOD[1])
        for a in range(16):
            for r in (3, 11):
                for t in range(2):
                    x, y = (r + t, a) if up else (a, r + t)
                    if only and not only(x, y): continue
                    dot(k, x, y, STEEL[3 if t == 0 else 1])
                if up is False and (not only or only(a, r + 2)): dot(k, a, r + 2, tuple(int(v * 0.45) for v in WOOD[0]))
    def bend(k, cx, cy):
        # round the corner of the tile at cx, cy
        for y in range(16):
            for x in range(16):
                dx = x + 0.5 - cx; dy = y + 0.5 - cy; d = math.hypot(dx, dy); an = math.degrees(math.atan2(abs(dy), abs(dx)))
                if 1.0 < d < 15.0 and min(abs(an - m) for m in (14, 45, 76)) * math.radians(1) * d < 1.6: dot(k, x, y, WOOD[2 if (x + y) % 5 else 3])
        for y in range(16):
            for x in range(16):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                for r in (4.0, 12.0):
                    if abs(d - r) < 1.0: dot(k, x, y, STEEL[3 if (d < r) == (cy == 0) else 1])
    for k in range(16):
        n, e, s, w = k & 1, k & 2, k & 4, k & 8; c = bin(k).count('1')
        if k in (0, 2, 8, 10): straight(k, False)
        elif k in (1, 4, 5): straight(k, True)
        elif c == 2: bend(k, 16 if e else 0, 0 if n else 16)
        else: straight(k, False, None if (e and w) else (lambda x, y, e=e: x >= 5 if e else x <= 11)); straight(k, True, None if (n and s) else (lambda x, y, n=n: y <= 11 if n else y >= 5))
    return im
def cart():
    im = Image.new('RGBA', (256, 28))
    def cell(k): return Image.new('RGBA', (32, 28))
    def box(q, x0, y0, x1, y1, f):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = f(x, y)
                if c: q[x, y] = c + (255,)
    def wheel(q, cx, cy, turn, near=True):
        for y in range(-4, 5):
            for x in range(-4, 5):
                d = math.hypot(x, y)
                if d < 4.4: q[cx + x, cy + y] = (LINE if d > 3.2 else (STEEL[2] if (x == 0 or y == 0) != bool(turn) and d > 0.9 and (x == 0 or y == 0 or abs(x) == abs(y)) else (STEEL[3] if d <= 0.9 else STEEL[0 if not near else 1]))) + (255,)
    for v in range(2):                                                # from the side, from the front
        for half in range(2):                                          # the far side and the inside; the near side
            for turn in range(2):
                c = cell(0); q = c.load(); wide = 27 if v == 0 else 21; x0 = 16 - wide // 2 - 1; x1 = x0 + wide - 1
                if half == 0:
                    box(q, x0, 5, x1, 13, lambda x, y: LINE if y == 5 or x in (x0, x1) else (STEEL[2] if y == 6 else (STEEL[1] if y == 7 else (STEEL[0] if y < 10 else (34, 28, 42)))))
                else:
                    if v == 0:
                        for cx in (x0 + 6, x1 - 6): wheel(q, cx, 22, turn)
                    else:
                        for cx in (x0 + 2, x1 - 4): box(q, cx, 18, cx + 2, 26, lambda x, y: LINE if y in (18, 26) or x in (cx, cx + 2) else STEEL[1 if (y + turn) % 3 else 3])
                    box(q, x0 - 1, 9, x1 + 1, 12, lambda x, y: LINE if (y in (9, 12) or x in (x0 - 1, x1 + 1)) else (STEEL[3] if y == 10 else STEEL[2]))      # the rim
                    def wall(x, y):
                        s = (y - 13) // 3; a, b = x0 + 1 + s, x1 - 1 - s
                        if x < a or x > b: return None
                        if x in (a, b) or y == 21: return LINE
                        if (x - x0) % 8 == 3 and y in (14, 19): return STEEL[3]
                        if (x - x0) % 8 == 7: return STEEL[0]
                        if (x * 13 + y * 7) % 23 == 0 or (y > 17 and (x * 5 + y * 3) % 11 == 0): return RUST[1]
                        return STEEL[2] if x < x0 + wide // 3 else (STEEL[1] if x < x0 + wide * 3 // 4 else STEEL[0])
                    box(q, x0, 13, x1, 21, wall)
                    if v == 0:
                        for cx in (x0 + 6, x1 - 6): wheel(q, cx, 23, turn)
                im.paste(c, ((v * 4 + half * 2 + turn) * 32, 0))
    return im
r = rails(); c = cart(); im = Image.new('RGBA', (256, 44)); im.paste(r, (0, 0)); im.paste(c, (0, 16))
if 'look' in sys.argv:
    s = Image.new('RGBA', (256 * 6, 44 * 6 + 330), (110, 80, 60, 255)); s.alpha_composite(im.resize((256 * 6, 44 * 6), Image.NEAREST), (0, 0))
    g = Image.new('RGBA', (256, 54), (110, 80, 60, 255)); lay = {(1, 0): 6, (2, 0): 10, (3, 0): 14, (4, 0): 12, (1, 1): 5, (3, 1): 5, (4, 1): 5, (1, 2): 3, (2, 2): 10, (3, 2): 11, (4, 2): 9}
    for (x, y), k in lay.items(): g.alpha_composite(r.crop((k * 16, 0, k * 16 + 16, 16)), (x * 16, y * 16))
    hero = Image.open(R + 'assets/actors/hero_body.png').convert('RGBA') if __import__('os').path.exists(R + 'assets/actors/hero_body.png') else None
    for v in range(2):
        for h in range(2): g.alpha_composite(c.crop(((v * 4 + h * 2) * 32, 0, (v * 4 + h * 2 + 1) * 32, 28)), (110 + v * 50, 14))
    s.alpha_composite(g.resize((256 * 6, 54 * 6), Image.NEAREST), (0, 44 * 6 + 4)); s.convert('RGB').save('/tmp/fx/rails.png')
else: im.save(R + 'assets/dig/rails.png'); print(im.size)
