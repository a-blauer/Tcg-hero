# 1.16.0: the trophies of the twelve lords (src/trophy.gd), drawn as the travel tools are: once, in flat planes on a 48-unit board, cut to 48, 24 and 16 pixels;
# and the marble plinth they stand on in the Grand Card Hall.
#   python3 art260_trophies.py        assets/ui/trophy48.png, trophy24.png, trophy16.png, assets/world/trophy_plinth.png
#   python3 art260_trophies.py look   /tmp/tro.png
import sys, math
import numpy as np
from PIL import Image
src = open(__file__.replace('art260_trophies', 'art240_tools')).read(); exec(src[:src.index('def shears(v)')])
S = math.sin; C = math.cos
class V(V):
    def c(s, r, i): p = ramp(r); return (*p[min(i, len(p) - 1)], 255)
def crown(v):
    v.poly([(5, 34), (3, 13), (12, 23), (16, 7), (24, 20), (32, 7), (36, 23), (45, 13), (43, 34)], 'gold', 3)
    v.poly([(5, 34), (3, 13), (12, 23), (16, 7), (20, 14), (17, 34)], 'gold', 5); v.poly([(32, 7), (36, 23), (45, 13), (43, 34), (35, 34)], 'gold', 2)
    for x, y in ((3, 12), (16, 6), (32, 6), (45, 12)): v.el(x, y, 2.9, 2.9, 'gold', 5); v.el(x - .7, y - .7, 1.2, 1.2, 'gold', 6)
    v.rect(5, 31, 38, 8, 'gold', 2); v.rect(5, 31, 38, 2.6, 'gold', 5); v.rect(5, 37.6, 38, 2, 'gold', 1)
    v.el(24, 35, 3.6, 3.2, 'magic_red', 2); v.el(23, 34, 1.5, 1.3, 'magic_red', 4)
    for x in (12, 36): v.el(x, 35, 2.4, 2.2, 'magic_blue', 2); v.el(x - .6, 34.4, 1, .9, 'magic_blue', 4)
    for x, y, w in ((7, 42, 3), (15.5, 45, 3.6), (27, 41.5, 2.8), (39, 44, 3.4)): v.line([(x, 38), (x, y)], w * 1.5, 'leaf', 3); v.el(x, y, w, w * .9, 'leaf', 3); v.el(x - .8, y - .4, w * .4, w * .4, 'leaf', 6)
    v.el(9, 32, 5, 2.4, 'leaf', 4); v.el(33, 32, 6, 2.2, 'leaf', 3)
def antlers(v):
    for s in (1, -1):
        m = lambda x: 24 + (x - 24) * s; k = 4 if s < 0 else 3
        v.line([(m(27), 27), (m(34), 20), (m(38), 9), (m(37), 2)], 3.6, 'bark_pale', k); v.line([(m(35.4), 16), (m(44), 11), (m(45.5), 5)], 2.8, 'bark_pale', k); v.line([(m(32), 22), (m(43), 21)], 2.6, 'bark_pale', k); v.line([(m(37.6), 9), (m(31), 4)], 2.4, 'bark_pale', k)
        v.line([(m(27.4), 26), (m(33.4), 19.4), (m(37), 9)], 1, 'bark_pale', 6)
    v.poly([(16, 26), (32, 26), (31, 36), (27, 46), (21, 46), (17, 36)], 'fur_cream', 3); v.poly([(16, 26), (24, 25), (23, 46), (21, 46), (17, 36)], 'fur_cream', 5); v.el(24, 26, 8, 4, 'fur_cream', 4)
    for x in (19.4, 28.6): v.el(x, 32, 2.7, 3, 'leaf_dark', 0); v.el(x, 32, 1.6, 1.9, 'magic_green', 4)
    for x in (22, 26): v.el(x, 42.6, 1.1, 1.8, 'bark_dark', 1)
def pumpkin(v):
    for x, rx, c in ((11, 8, 2), (37, 8, 2), (17, 9, 4), (31, 9, 3), (24, 9, 4)): v.el(x, 30, rx, 14.6, 'cloth_orange', c)
    v.el(15, 24, 3, 5, 'cloth_orange', 5); v.el(23, 21, 2.4, 3.6, 'cloth_orange', 5)
    v.poly([(9, 27), (19, 31), (11, 33)], 'fire', 5); v.poly([(39, 27), (29, 31), (37, 33)], 'fire', 5); v.poly([(24, 31), (26.4, 35), (21.6, 35)], 'fire', 4)
    v.poly([(9, 36), (14, 38), (17, 36.4), (21, 39), (24, 37), (27, 39), (31, 36.4), (34, 38), (39, 36), (34, 42.6), (24, 44), (14, 42.6)], 'fire', 5); v.poly([(14, 39.6), (24, 41), (34, 39.6), (30, 42), (24, 42.8), (18, 42)], 'fire', 6)
    v.poly([(2, 17), (46, 17), (40, 21.6), (24, 23), (8, 21.6)], 'cloth_black', 3); v.poly([(2, 17), (46, 17), (24, 19)], 'cloth_black', 5); v.poly([(11, 17), (36, 17), (30, 8), (39, 2), (24, 2.6), (16, 7)], 'cloth_black', 3); v.poly([(11, 17), (20, 17), (21, 5), (16, 7)], 'cloth_black', 5); v.rect(12, 14, 23, 3, 'cloth_red', 2)
def shell(v):
    v.el(24, 23, 20.6, 19.6, 'cloth_brown', 1); v.el(23, 22, 19.6, 18.6, 'cloth_white', 3); v.el(21.6, 20.4, 17, 15.6, 'cloth_white', 5)
    pts = [(24.6 + C(a) * r, 23 + S(a) * r * .95) for a, r in ((.9 + k * .16, 18.6 * math.exp(-.118 * k * .16 * 1.75)) for k in range(118))]
    for i in range(0, 78, 6):
        a, b = pts[i], pts[i + 3]; q = lambda p, f: (24.6 + (p[0] - 24.6) * f, 23 + (p[1] - 23) * f); v.poly([q(a, 1.02), q(b, 1.02), q(b, .74), q(a, .7)], 'rust', 3 if i % 12 else 4)
    v.line(pts, 1.8, 'cloth_brown', 1)
    v.poly([(28, 40), (45, 25), (46, 38), (39, 46), (29, 46)], 'water_teal', 1); v.poly([(30, 40), (44, 28), (44.6, 37), (38, 44), (31, 44)], 'water', 3); v.el(38, 36, 3.6, 3.6, 'cloth_white', 6); v.el(38.6, 36.4, 2, 2.2, 'ink', 0)
def beak(v):
    v.poly([(3, 20), (15, 8), (31, 8), (43, 17), (46, 31), (41, 40), (37, 30), (24, 29), (6, 31)], 'fur_cream', 3); v.poly([(3, 20), (15, 8), (31, 8), (40, 15), (24, 18), (5, 25)], 'fur_cream', 5); v.poly([(43, 17), (46, 31), (41, 40), (39, 30)], 'fur_cream', 2)
    v.poly([(6, 34), (25, 33), (36, 36), (33, 43), (14, 44), (5, 40)], 'fur_cream', 2); v.poly([(6, 34), (25, 33), (34, 35.4), (14, 37.6)], 'fur_cream', 4)
    v.el(20, 18, 4.6, 4.2, 'bark_dark', 1); v.el(20, 18, 2.4, 2.4, 'magic_green', 4); v.el(37.6, 20, 1.6, 1.2, 'bark_dark', 1)
    v.el(9, 12, 7, 4.4, 'leaf', 2); v.el(17, 7.6, 8, 4, 'leaf', 3); v.el(15, 6.6, 4, 1.8, 'leaf', 5); v.el(7, 41, 5, 3, 'leaf', 2)
    v.line([(29, 9), (36, -1)], 1.8, 'wood', 3); v.line([(24, 8), (24, -1)], 1.8, 'wood', 2)
def morel(v):
    v.poly([(18, 32), (30, 32), (32, 46), (16, 46)], 'fur_cream', 3); v.poly([(18, 32), (22, 32), (21, 46), (16, 46)], 'fur_cream', 5)
    v.poly([(4, 33), (8, 16), (17, 5), (24, 2), (31, 5), (40, 16), (44, 33), (34, 37), (14, 37)], 'cloth_purple', 3); v.poly([(4, 33), (8, 16), (17, 5), (22, 3), (13, 20), (12, 36)], 'cloth_purple', 4)
    for x, y, r in ((24, 9, 3), (16, 14, 3.4), (31, 14, 3.4), (23, 19, 3.8), (11, 23, 3), (37, 23, 3.2), (17, 28, 3.6), (30, 27.4, 3.8), (9.6, 31.4, 2.4), (24, 33.4, 2.6), (38.4, 31.4, 2.6)): v.el(x, y, r, r * 1.14, 'cloth_purple', 1)
    for x, y in ((24, 9), (31, 15), (11, 23), (30, 28), (17, 28.6)): v.el(x, y, 1.6, 1.7, 'magic_teal', 4)
def helm(v):
    v.poly([(26, 9), (34, 1), (45, 3), (46, 12), (39, 9), (31, 14)], 'cloth_navy', 2); v.poly([(26, 9), (34, 1), (45, 3), (36, 5)], 'cloth_blue', 3)
    v.poly([(9, 40), (8, 20), (14, 9), (24, 5), (34, 9), (40, 20), (39, 40), (31, 45), (17, 45)], 'steel', 2); v.poly([(9, 40), (8, 20), (14, 9), (24, 5), (22, 45), (17, 45)], 'steel', 4)
    v.poly([(23, 4), (26, 4), (26, 45), (22, 45)], 'steel', 5); v.poly([(8, 21), (40, 21), (40, 27), (26, 28.6), (22, 28.6), (8, 27)], 'ink', 0)
    v.poly([(11, 22.6), (21, 23.4), (20, 26.4), (11, 25.4)], 'magic_blue', 4); v.poly([(37, 22.6), (27, 23.4), (28, 26.4), (37, 25.4)], 'magic_blue', 4)
    for y in (32, 35.6, 39.2): v.line([(13, y), (19, y + .8)], 1.5, 'ink', 1); v.line([(29, y + .8), (35, y)], 1.5, 'ink', 1)
    v.line([(33, 11), (30, 16), (34, 17), (31, 21)], 1.3, 'magic_blue', 5)
def fist(v):
    v.poly([(13, 30), (36, 30), (38, 46), (11, 46)], 'sandstone', 2); v.poly([(13, 30), (21, 30), (19, 46), (11, 46)], 'sandstone', 4); v.rect(10, 36, 29, 4, 'gold', 4); v.rect(10, 38.6, 29, 1.6, 'gold', 2)
    v.poly([(6, 10), (40, 8), (43, 26), (38, 33), (10, 33), (5, 26)], 'sandstone', 3)
    for i in range(4): x = 6.4 + i * 8.6; v.poly([(x, 8.4 - i * .3), (x + 7.8, 8 - i * .3), (x + 8, 22), (x + .4, 22.4)], 'sandstone', 5 if i < 2 else 4); v.rect(x + .4, 19.6, 7.6, 2.8, 'sandstone', 2); v.poly([(x, 8.4 - i * .3), (x + 7.8, 8 - i * .3), (x + 7, 5), (x + 1, 5.4)], 'sandstone', 6 if i < 2 else 5)
    v.poly([(5, 24), (28, 22.6), (32, 27), (28, 31), (8, 31)], 'sandstone', 5); v.poly([(8, 29), (29, 28.6), (28, 31), (8, 31)], 'sandstone', 2)
    v.line([(38, 12), (34, 18), (37, 24), (33, 31), (35, 35)], 1.6, 'magic_teal', 3); v.line([(15, 9), (17, 14), (14, 18)], 1.4, 'magic_teal', 4); v.line([(16, 32), (19, 42), (17, 46)], 1.3, 'magic_teal', 3)
def skull(v):
    v.poly([(3, 17), (10, 8), (23, 6), (31, 13), (45, 20), (46, 27), (39, 30), (28, 28), (12, 30), (4, 26)], 'fur_cream', 4); v.poly([(3, 17), (10, 8), (23, 6), (30, 12), (44, 19), (27, 18), (7, 21)], 'fur_cream', 6)
    v.poly([(9, 32), (30, 31), (43, 33), (40, 38), (24, 40), (10, 40)], 'fur_cream', 3); v.poly([(9, 32), (30, 31), (43, 33), (24, 35)], 'fur_cream', 5)
    for i in range(6): x = 24 + i * 3.4; v.poly([(x, 28 + (i > 3) * .8), (x + 2.6, 28 + (i > 3) * .8), (x + 1.3, 32.4)], 'fur_cream', 6)
    for i in range(5): x = 23 + i * 3.6; v.poly([(x, 34), (x + 2.6, 34), (x + 1.3, 30.4)], 'fur_cream', 5)
    v.el(19, 18, 5.6, 5, 'shadow', 0); v.el(19, 18, 3.2, 2.9, 'magic_violet', 3); v.el(18.2, 17.2, 1.4, 1.2, 'magic_violet', 5); v.el(40, 22.6, 1.8, 1.3, 'shadow', 1)
    v.line([(9, 11), (13, 14), (11, 17)], 1, 'fur_cream', 1)
    v.line([(24, 41), (24, 46)], 3, 'iron', 2); v.poly([(14, 45), (34, 45), (36, 48), (12, 48)], 'iron', 3)
def horn(v):
    pts = [(12, 42), (19, 38), (27, 31), (33, 22), (36, 12), (35, 2)]; w = [21, 18.6, 15, 11, 6.6, 1.6]
    for i in range(24):
        t = i / 23 * 5; k = min(4, int(t)); f = t - k; x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f; y = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f; r = (w[k] + (w[k + 1] - w[k]) * f) / 2; v.el(x, y, r, r, 'obsidian', 2); v.el(x - r * .3, y - r * .3, r * .55, r * .55, 'obsidian', 4)
    v.line([(8, 35), (15, 38), (20, 45)], 1.8, 'lava', 4); v.line([(16, 30), (23, 33), (28, 39)], 1.7, 'lava', 4); v.line([(24, 22), (31, 25), (34, 29)], 1.5, 'lava', 5); v.line([(15, 38), (17, 32)], 1.3, 'lava', 3); v.line([(23, 33), (28, 25)], 1.3, 'lava', 3)
    v.el(11, 43, 10.4, 4.6, 'obsidian', 1); v.el(11, 42.4, 7, 2.6, 'lava', 3); v.el(10, 42, 4, 1.4, 'lava', 5)
def scepter(v):
    v.line([(11, 46), (26, 22)], 4.6, 'gold', 2); v.line([(10.4, 45.4), (25.4, 21.4)], 1.8, 'gold', 5); v.el(10.6, 45, 3.2, 3, 'gold', 4)
    for a, l, c in ((-2.5, 15, 2), (-.2, 14, 2), (-2.0, 19, 3), (-.7, 18, 3), (-1.35, 24, 4)):
        x, y = 27, 23; dx, dy = C(a), S(a); nx, ny = -dy, dx; r = 4.6
        v.poly([(x + nx * r * .7, y + ny * r * .7), (x + dx * l * .6 + nx * r, y + dy * l * .6 + ny * r), (x + dx * l, y + dy * l), (x + dx * l * .6 - nx * r, y + dy * l * .6 - ny * r), (x - nx * r * .7, y - ny * r * .7)], 'crystal_violet', c)
        v.poly([(x + nx * r * .6, y + ny * r * .6), (x + dx * l * .6 + nx * r, y + dy * l * .6 + ny * r), (x + dx * l, y + dy * l), (x + dx * l * .5, y + dy * l * .5)] if nx < 0 else [(x - nx * r * .6, y - ny * r * .6), (x + dx * l * .6 - nx * r, y + dy * l * .6 - ny * r), (x + dx * l, y + dy * l), (x + dx * l * .5, y + dy * l * .5)], 'crystal_violet', min(6, c + 2))
    v.poly([(19, 25), (24, 18), (35, 25), (30, 31)], 'gold', 3); v.poly([(19, 25), (24, 18), (28, 21), (22, 28)], 'gold', 5); v.el(26.6, 24.4, 2.6, 2.6, 'crystal_pink', 4)
def frozen(v):
    v.poly([(8, 43), (5, 18), (13, 6), (22, 2), (33, 5), (43, 17), (41, 42), (30, 46), (17, 46)], 'ice', 2); v.poly([(8, 43), (5, 18), (13, 6), (22, 2), (17, 17), (15, 45)], 'ice', 4); v.poly([(13, 6), (22, 2), (33, 5), (24, 11)], 'ice', 6); v.poly([(33, 5), (43, 17), (41, 42), (34, 44), (35, 20)], 'ice', 1)
    v.poly([(24, 39), (12.6, 26), (13.4, 19), (18, 16.6), (24, 20.6), (30, 16.6), (34.6, 19), (35.4, 26)], 'magic_red', 1); v.poly([(24, 36.4), (14.8, 25.6), (15.6, 20.6), (18.6, 19), (24, 23.4), (29.4, 19), (32.6, 21), (33, 25.6)], 'magic_red', 3); v.poly([(24, 34), (16.4, 25), (17, 21.4), (19, 20.6), (23, 25)], 'magic_red', 4); v.el(18.8, 22.8, 1.6, 1.5, 'magic_red', 6)
    v.line([(10, 14), (13, 24), (11, 34)], 1.2, 'snow', 6); v.line([(38, 14), (36, 21)], 1.1, 'snow', 6); v.el(13, 45, 9, 2.8, 'snow', 5); v.el(33, 45.4, 11, 2.6, 'snow', 4)
DRAW = {'meadow': crown, 'forest': antlers, 'autumn': pumpkin, 'coast': shell, 'swamp': beak, 'fungal': morel, 'steppe': helm, 'desert': fist, 'barrens': skull, 'volcanic': horn, 'crystal': scepter, 'tundra': frozen}      # in the order of DB.ZONE_ORDER (checked)
def plinth():
    v = Image.new('RGBA', (22, 18)); m = ramp('marble'); g = ramp('gold'); p = v.load(); n = len(m)
    for y in range(18):
        x0, x1 = (0, 22) if y < 4 or y > 14 else (2, 20)
        for x in range(x0, x1): p[x, y] = (*(m[n - 1] if y in (0, 1, 15) else m[max(0, n - 2 - (x - x0) // 6 - (1 if y in (3, 4) else 0))]), 255)
        p[x0, y] = p[x1 - 1, y] = (*m[0], 255)
    for x in range(22): p[x, 17] = (*m[0], 255)
    for y in range(7, 12):
        for x in range(7, 15): p[x, y] = (*(g[4] if y == 7 else g[1] if y == 11 or x == 14 else g[3]), 255)
    return v
if __name__ == '__main__':
    pics = {k: V() for k in DRAW}
    for k in DRAW: DRAW[k](pics[k])
    look = 'look' in sys.argv; big = Image.new('RGBA', (12 * 96, 260), (222, 205, 170, 255))
    for n in (48, 24, 16):
        sh = Image.new('RGBA', (n * 12, n))
        for i, k in enumerate(DRAW): sh.paste(pics[k].cut(n), (i * n, 0))
        if look: big.alpha_composite(sh.resize((sh.width * 2, sh.height * 2), 0), (0, {48: 0, 24: 104, 16: 158}[n]))
        else: sh.save(R + '/assets/ui/trophy%d.png' % n)
    if look:
        for i, k in enumerate(DRAW): q = Image.new('RGBA', (24, 36)); q.alpha_composite(plinth(), (1, 18)); q.alpha_composite(pics[k].cut(24), (0, 0)); big.alpha_composite(q.resize((48, 72), 0), (i * 96 + 20, 188))
        big.save('/tmp/tro.png')
    else: plinth().save(R + '/assets/world/trophy_plinth.png')
