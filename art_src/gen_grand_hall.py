"""The Grand Card Hall: the landmark the player raises on the High Street in ten stages, drawn as it stands at five points of the work.

REFERENCE: a small city's proudest public building, in the manner of a classical museum or exchange drawn for a storybook town:
a flight of broad stone steps, a porch of six pale stone columns, an architrave, a triangular pediment with a playing card carved
in it, tall double doors of dark wood with brass, cream stone walls with arched windows either side, a copper-green dome on a
drum behind the pediment with a gold finial, and two long red and gold banners. Under construction it is a fenced lot with a
painted board, then a stone platform with timber scaffolding and stacked blocks, then walls and columns standing roofless inside
scaffolding, then the roofed hall without its dome. Lit from the upper left; a dark line round the whole."""
import os
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/world'); W, H = 132, 144; INK = (36, 26, 38, 255)
def C(h): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
STONE, STONE_L, STONE_D = C('#d9d2c0'), C('#eee8d8'), C('#a89f8c'); WALL, WALL_D = C('#e6dcc0'), C('#c4b894'); WOOD, WOOD_D = C('#8a6240'), C('#5a3c26')
GOLD, GOLD_L = C('#e8b230'), C('#f6d86a'); RED, RED_D = C('#c0392b'), C('#8a2a22'); DOME, DOME_L, DOME_D = C('#4a9a8a'), C('#7ac4b0'), C('#2f6a62'); GLASS = C('#ffe08a')
def outline(im):
    src = im.copy(); p = src.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3] == 0 and any(0 <= x + dx < im.width and 0 <= y + dy < im.height and p[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): im.putpixel((x, y), INK)
    return im
def steps(d):
    for i in range(4): d.rectangle([6 + i * 3, H - 6 - i * 4, W - 7 - i * 3, H - 3 - i * 4], fill=STONE if i % 2 == 0 else STONE_L); d.line([6 + i * 3, H - 3 - i * 4, W - 7 - i * 3, H - 3 - i * 4], fill=STONE_D)
def platform(d): d.rectangle([4, H - 10, W - 5, H - 3], fill=STONE); d.line([4, H - 10, W - 5, H - 10], fill=STONE_L); d.line([4, H - 3, W - 5, H - 3], fill=STONE_D)
def scaffold(d, top):
    for x in (10, 40, 90, 120):
        d.line([x, top, x, H - 6], fill=WOOD, width=2); d.line([x, top, x, H - 6], fill=WOOD_D)
    for y in range(H - 24, top, -18): d.line([10, y, 121, y], fill=WOOD, width=2); d.line([10, y + 1, 121, y + 1], fill=WOOD_D)
    d.line([10, H - 24, 40, top + 8], fill=WOOD_D); d.line([90, H - 24, 120, top + 8], fill=WOOD_D)
def blocks(d, x, y):
    for i, (dx, dy) in enumerate(((0, 0), (9, 0), (4, -6))): d.rectangle([x + dx, y + dy - 5, x + dx + 8, y + dy], fill=STONE_L if i == 2 else STONE, outline=STONE_D)
def walls(d, top):
    d.rectangle([14, top, W - 15, H - 19], fill=WALL); d.rectangle([14, top, 17, H - 19], fill=C('#f2ead2')); d.rectangle([W - 19, top, W - 15, H - 19], fill=WALL_D)
    for x in (22, W - 34):                                             # an arched window either side
        d.rectangle([x, top + 14, x + 11, H - 30], fill=C('#3a3048')); d.ellipse([x, top + 8, x + 11, top + 20], fill=C('#3a3048')); d.rectangle([x + 2, top + 16, x + 9, H - 32], fill=GLASS); d.line([x + 5, top + 12, x + 5, H - 31], fill=C('#3a3048')); d.line([x, H - 29, x + 11, H - 29], fill=STONE_L)
    d.rectangle([56, top + 12, 75, H - 19], fill=WOOD_D); d.rectangle([58, top + 14, 65, H - 19], fill=WOOD); d.rectangle([67, top + 14, 73, H - 19], fill=WOOD); d.point([(64, H - 34), (68, H - 34)], fill=GOLD_L); d.ellipse([56, top + 5, 75, top + 20], fill=WOOD_D); d.ellipse([59, top + 8, 72, top + 18], fill=GLASS)
def columns(d, top, n=6, upto=1.0):
    for i in range(n):
        x = 18 + i * 19; y0 = int(H - 19 - (H - 19 - top) * upto)
        d.rectangle([x, y0, x + 5, H - 19], fill=STONE); d.line([x, y0, x, H - 19], fill=STONE_L); d.line([x + 5, y0, x + 5, H - 19], fill=STONE_D); d.line([x + 2, y0 + 2, x + 2, H - 21], fill=STONE_L)
        d.rectangle([x - 1, H - 21, x + 6, H - 19], fill=STONE_L)
        if upto >= 1.0: d.rectangle([x - 1, top, x + 6, top + 2], fill=STONE_L)
def roof(d, top):
    d.rectangle([12, top - 6, W - 13, top], fill=STONE_L); d.line([12, top, W - 13, top], fill=STONE_D); d.rectangle([12, top - 3, W - 13, top - 3], fill=STONE)
    d.polygon([(10, top - 6), (W // 2, top - 26), (W - 11, top - 6)], fill=STONE); d.polygon([(18, top - 8), (W // 2, top - 22), (W - 19, top - 8)], fill=WALL); d.line([(10, top - 6), (W // 2, top - 26)], fill=STONE_L)
    cx = W // 2; d.rectangle([cx - 4, top - 19, cx + 3, top - 9], fill=C('#fdf6e0')); d.rectangle([cx - 2, top - 17, cx + 1, top - 12], fill=RED); d.point((cx - 1, top - 15), fill=GOLD_L)
def dome(d, top):
    cx = W // 2; d.rectangle([cx - 20, top - 34, cx + 19, top - 24], fill=STONE); d.line([cx - 20, top - 34, cx + 19, top - 34], fill=STONE_L)
    for x in range(cx - 16, cx + 17, 8): d.rectangle([x, top - 32, x + 2, top - 26], fill=GLASS)
    d.pieslice([cx - 22, top - 58, cx + 21, top - 12], 180, 360, fill=DOME); d.pieslice([cx - 18, top - 56, cx + 2, top - 16], 180, 270, fill=DOME_L); d.pieslice([cx + 6, top - 54, cx + 21, top - 14], 270, 360, fill=DOME_D)
    for dx in (-11, 0, 11): d.line([cx + dx, top - 36, cx + dx // 3, top - 57], fill=DOME_D)
    d.rectangle([cx - 2, top - 62, cx + 1, top - 57], fill=GOLD); d.ellipse([cx - 3, top - 68, cx + 2, top - 62], fill=GOLD_L); d.line([cx, top - 74, cx, top - 68], fill=GOLD)
def banners(d, top):
    for x in (36, W - 44):
        d.rectangle([x, top + 4, x + 7, top + 34], fill=RED); d.rectangle([x, top + 4, x + 1, top + 34], fill=C('#de5a4c')); d.polygon([(x, top + 34), (x + 4, top + 30), (x + 7, top + 34), (x + 7, top + 38), (x + 4, top + 34), (x, top + 38)], fill=RED_D)
        d.rectangle([x, top + 4, x + 7, top + 5], fill=GOLD); d.rectangle([x + 2, top + 10, x + 5, top + 15], fill=C('#fdf6e0')); d.point((x + 3, top + 12), fill=RED)

def look(k):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); top = H - 62
    if k == 0:                                                         # the site: a fenced lot and a painted board
        d.rectangle([6, H - 6, W - 7, H - 3], fill=C('#9a8a6a'))
        for x in range(8, W - 8, 10): d.rectangle([x, H - 20, x + 1, H - 6], fill=WOOD); d.line([x, H - 20, x, H - 6], fill=C('#a87c52'))
        d.rectangle([8, H - 17, W - 9, H - 16], fill=WOOD); d.rectangle([8, H - 11, W - 9, H - 10], fill=WOOD_D)
        d.rectangle([44, H - 44, 87, H - 22], fill=C('#fdf6e0')); d.rectangle([44, H - 44, 87, H - 42], fill=GOLD); d.rectangle([52, H - 22, 54, H - 6], fill=WOOD_D); d.rectangle([77, H - 22, 79, H - 6], fill=WOOD_D)
        d.rectangle([61, H - 38, 70, H - 27], fill=RED); d.rectangle([64, H - 35, 67, H - 30], fill=GOLD_L)
        for x in range(48, 58, 3): d.point((x, H - 32), fill=C('#8a8090')); d.point((x + 26, H - 32), fill=C('#8a8090'))
    elif k == 1: platform(d); scaffold(d, H - 46); blocks(d, 52, H - 11); blocks(d, 84, H - 11); columns(d, top, 6, .22)
    elif k == 2: steps(d); walls(d, top); columns(d, top, 6, 1.0); scaffold(d, top - 14); blocks(d, 98, H - 4)
    elif k == 3: steps(d); walls(d, top); columns(d, top); roof(d, top)
    else: dome(d, top + 10); steps(d); walls(d, top); columns(d, top); roof(d, top); banners(d, top)
    return outline(im)

if __name__ == '__main__':
    pv = Image.new('RGBA', (W * 5 + 12, H + 4), (110, 130, 100, 255))
    for k in range(5): im = look(k); im.save(f'{OUT}/grand_hall_{k}.png'); pv.alpha_composite(im, (2 + k * (W + 2), 2))
    pv.resize((pv.width * 2, pv.height * 2), Image.NEAREST).convert('RGB').save('/tmp/grand_hall.png'); print('grand hall: 5 pictures written')
