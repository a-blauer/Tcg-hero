"""Painted backdrops for the picture window on a card (one per island), and the floor of the Ring."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw
OUT = '../assets/cards'; os.makedirs(OUT, exist_ok=True)
W, H = 120, 80
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))

def sky(cols, horizon):
    """Banded sky, dithered where two bands meet so it reads as paint, not as a gradient."""
    img = np.zeros((H, W, 3), np.uint8); cs = [hexc(c) for c in cols]; n = len(cs) - 1
    for y in range(H):
        f = min(1.0, y / max(1, horizon)) * n
        for x in range(W):
            i = min(n - 1, int(f)); t = f - i
            img[y, x] = cs[i + 1] if t > BAYER[y % 4, x % 4] else cs[i]
    return Image.fromarray(img)

def ridge(d, col, base, amp, freq, seed, jag=0.0):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]; ys = []
    for x in range(W):
        y = base + amp * (math.sin(x * freq + ph[0]) * .6 + math.sin(x * freq * 2.3 + ph[1]) * .3 + math.sin(x * freq * 5.1 + ph[2]) * .1)
        if jag: y += jag * abs(((x * freq * 3 + ph[0]) % 2.0) - 1.0)
        ys.append(int(round(y)))
    for x in range(W): d.line([(x, ys[x]), (x, H)], fill=hexc(col))
    return ys

def ground(d, top, col, dark, light, seed, specks=26):
    d.rectangle([0, top, W, H], fill=hexc(col)); r = random.Random(seed)
    d.line([(0, top), (W, top)], fill=hexc(light))
    for _ in range(specks):
        x = r.randrange(W); y = r.randrange(top + 2, H); d.point((x, y), fill=hexc(dark if r.random() < .6 else light))
    for y in range(H - 6, H):                                   # the picture darkens toward the foot of the card
        for x in range(W):
            if BAYER[y % 4, x % 4] < (y - (H - 7)) / 9.0: d.point((x, y), fill=hexc(dark))

def cloud(d, x, y, w, col):
    c = hexc(col); d.rectangle([x, y, x + w, y + 3], fill=c); d.rectangle([x + 3, y - 3, x + w - 5, y], fill=c); d.rectangle([x + 7, y - 5, x + w - 10, y - 3], fill=c)

def pine(d, x, base, h, col):
    c = hexc(col)
    for i in range(h): w = max(0, int((i / h) * h * .42)); d.line([(x - w, base - h + i), (x + w, base - h + i)], fill=c)
    d.rectangle([x - 1, base - 2, x, base + 1], fill=c)

def round_tree(d, x, base, r, leaf, trunk):
    d.rectangle([x - 1, base - r, x + 1, base], fill=hexc(trunk)); d.ellipse([x - r, base - r * 2 - r // 2, x + r, base - r // 2], fill=hexc(leaf))

def scene(name):
    r = random.Random(hash(name) % 9999)
    if name == 'meadow':
        im = sky(['#6ab8f0', '#9ad4f8', '#d8f0f8'], 46); d = ImageDraw.Draw(im)
        cloud(d, 10, 14, 26, '#ffffff'); cloud(d, 74, 22, 32, '#f4fbff'); ridge(d, '#8ccf7a', 44, 5, .05, 1); ridge(d, '#5fb35a', 50, 4, .08, 2)
        ground(d, 56, '#4a9a48', '#357a3c', '#7ac860', 3)
        for _ in range(9): x = r.randrange(4, W - 4); y = r.randrange(60, 76); d.point((x, y), fill=hexc(r.choice(['#fff6a0', '#ff9ab0', '#ffffff'])))
    elif name == 'forest':
        im = sky(['#3a7a78', '#62a890', '#a8d8b0'], 44); d = ImageDraw.Draw(im)
        for x in range(4, W, 11): pine(d, x + r.randrange(-2, 3), 50, r.randrange(22, 34), '#2f6a58')
        for x in range(0, W, 14): pine(d, x + r.randrange(-3, 4), 58, r.randrange(26, 40), '#1f4a40')
        ground(d, 57, '#2c5a3a', '#1e4030', '#4a8a50', 4)
    elif name == 'desert':
        im = sky(['#f0a850', '#f8c870', '#fce8a8'], 46); d = ImageDraw.Draw(im)
        d.ellipse([78, 10, 100, 32], fill=hexc('#fff2c0')); ridge(d, '#e8b060', 46, 6, .045, 5); ridge(d, '#d89848', 52, 4, .07, 6)
        ground(d, 57, '#e0b468', '#c08a44', '#f4d890', 7)
        for x in (18, 96): d.rectangle([x, 44, x + 2, 58], fill=hexc('#4a8a50')); d.rectangle([x - 3, 48, x - 2, 53], fill=hexc('#4a8a50')); d.rectangle([x + 4, 46, x + 5, 51], fill=hexc('#4a8a50')); d.line([(x - 3, 53), (x, 53)], fill=hexc('#4a8a50')); d.line([(x + 2, 51), (x + 5, 51)], fill=hexc('#4a8a50'))
    elif name == 'tundra':
        im = sky(['#7a9ad0', '#a8c4e8', '#e4f0fa'], 44); d = ImageDraw.Draw(im)
        ys = ridge(d, '#8aa4c8', 36, 9, .06, 8, 7)
        for x in range(W):
            d.line([(x, ys[x]), (x, ys[x] + 3)], fill=hexc('#ffffff'))
        ridge(d, '#c8dcf0', 50, 4, .07, 9); ground(d, 56, '#e8f2fa', '#b8cce4', '#ffffff', 10)
        for _ in range(14): d.point((r.randrange(W), r.randrange(4, 50)), fill=(255, 255, 255))
    elif name == 'swamp':
        im = sky(['#4a5a58', '#6a8068', '#a8b880'], 46); d = ImageDraw.Draw(im)
        for x in (12, 44, 80, 108):
            d.rectangle([x, 22, x + 2, 58], fill=hexc('#2e3a30')); d.ellipse([x - 12, 12, x + 14, 30], fill=hexc('#3a5040'))
            for k in range(-9, 12, 4): d.line([(x + k, 28), (x + k, 28 + r.randrange(5, 12))], fill=hexc('#3a5040'))
        ground(d, 57, '#4a5a3a', '#2e3a2c', '#6a8050', 11)
        for x in (26, 62, 92): d.ellipse([x, 64 + (x % 5), x + 18, 70 + (x % 5)], fill=hexc('#3a6a6a')); d.line([(x + 4, 66 + (x % 5)), (x + 10, 66 + (x % 5))], fill=hexc('#6aa0a0'))
    elif name == 'volcanic':
        im = sky(['#2a1420', '#6a2428', '#d8603a'], 48); d = ImageDraw.Draw(im)
        d.polygon([(30, 54), (54, 16), (66, 16), (92, 54)], fill=hexc('#3a2830')); d.polygon([(54, 16), (58, 22), (62, 18), (66, 16)], fill=hexc('#ffb030'))
        d.line([(60, 18), (57, 34), (62, 46)], fill=hexc('#ff7a2a')); d.rectangle([56, 6, 64, 14], fill=hexc('#7a5a5a')); d.rectangle([60, 0, 70, 8], fill=hexc('#5a4048'))
        ground(d, 56, '#3a2c30', '#241a20', '#5a4048', 12)
        for x in (10, 50, 86): d.line([(x, 62 + x % 7), (x + 9, 66 + x % 7), (x + 16, 63 + x % 7)], fill=hexc('#ff8a2a'))
    elif name == 'crystal':
        im = sky(['#3a2a6a', '#6a4aa0', '#c898e0'], 46); d = ImageDraw.Draw(im)
        for x, h, c in ((14, 30, '#8a6ad0'), (34, 18, '#a888e8'), (92, 34, '#8a6ad0'), (108, 20, '#b89af0'), (66, 14, '#a888e8')):
            d.polygon([(x - 5, 58), (x - 2, 58 - h), (x + 2, 58 - h - 4), (x + 6, 58)], fill=hexc(c)); d.line([(x - 2, 58 - h), (x, 58)], fill=hexc('#e8d8ff'))
        ground(d, 57, '#5a4a8a', '#3a2c62', '#8a78c0', 13)
        for _ in range(12): d.point((r.randrange(W), r.randrange(4, 78)), fill=hexc('#fff0ff'))
    elif name == 'coast':
        im = sky(['#48a8e0', '#80d0f0', '#d0f4f8'], 36); d = ImageDraw.Draw(im)
        cloud(d, 60, 12, 30, '#ffffff'); d.rectangle([0, 36, W, 56], fill=hexc('#2a88b8'))
        for y in range(38, 56, 4):
            for x in range((y * 7) % 11, W, 17): d.line([(x, y), (x + 6, y)], fill=hexc('#8ad0e8'))
        d.line([(0, 56), (W, 56)], fill=(255, 255, 255)); ground(d, 57, '#ecd9a0', '#c8ac70', '#fff0c0', 14)
        d.ellipse([92, 66, 98, 70], fill=hexc('#f0a0a0')); d.point((20, 70), fill=hexc('#f0a0a0'))
    elif name == 'autumn':
        im = sky(['#e89050', '#f4b878', '#fce0b0'], 46); d = ImageDraw.Draw(im)
        ridge(d, '#c87838', 46, 4, .06, 15)
        for x, rr, c in ((14, 9, '#d85a28'), (38, 7, '#e8a030'), (88, 10, '#c84a28'), (108, 7, '#e8a030'), (62, 6, '#d85a28')): round_tree(d, x, 58, rr, c, '#5a3a28')
        ground(d, 57, '#b8742c', '#8a4e20', '#e8a848', 16, 40)
    elif name == 'fungal':
        im = sky(['#142840', '#1e4a5a', '#3a8a88'], 46); d = ImageDraw.Draw(im)
        for x, h, w, c in ((16, 30, 13, '#c85a9a'), (44, 18, 9, '#5ad0c0'), (94, 36, 15, '#8a6ae0'), (112, 16, 8, '#5ad0c0'), (70, 12, 7, '#c85a9a')):
            d.rectangle([x - 1, 58 - h, x + 1, 58], fill=hexc('#d8d0c0')); d.pieslice([x - w, 58 - h - w // 2, x + w, 58 - h + w // 2 + 3], 180, 360, fill=hexc(c))
            for k in (-w // 2, 0, w // 2): d.point((x + k, 58 - h - 1), fill=hexc('#fff6d0'))
        ground(d, 57, '#284a50', '#18303a', '#4a8a80', 17)
        for _ in range(10): d.point((r.randrange(W), r.randrange(8, 56)), fill=hexc('#a8fff0'))
    elif name == 'steppe':
        im = sky(['#5a6478', '#9aa0a0', '#e8dca0'], 46); d = ImageDraw.Draw(im)
        cloud(d, 6, 16, 40, '#4a5266'); cloud(d, 66, 10, 44, '#525a70'); d.line([(88, 18), (84, 28), (89, 28), (85, 40)], fill=hexc('#fff6a0'))
        d.rectangle([20, 40, 46, 54], fill=hexc('#8a7a58')); d.rectangle([76, 44, 110, 54], fill=hexc('#7a6c50')); ridge(d, '#a89a4a', 52, 2, .09, 18)
        ground(d, 56, '#b8a850', '#8a7c38', '#d8cc78', 19, 50)
    elif name == 'barrens':
        im = sky(['#4a3a40', '#8a5a48', '#d8a070'], 46); d = ImageDraw.Draw(im)
        ridge(d, '#6a4a40', 44, 6, .05, 20, 5)
        for x in (22, 98):
            d.rectangle([x, 34, x + 1, 58], fill=hexc('#2e2226')); d.line([(x, 40), (x - 6, 34)], fill=hexc('#2e2226')); d.line([(x + 1, 44), (x + 7, 38)], fill=hexc('#2e2226')); d.line([(x - 6, 34), (x - 8, 30)], fill=hexc('#2e2226'))
        ground(d, 57, '#8a5a40', '#5a3a2c', '#b8805a', 21)
        d.line([(50, 68), (60, 68)], fill=hexc('#e8e0d0')); d.point((49, 67), fill=hexc('#e8e0d0')); d.point((61, 69), fill=hexc('#e8e0d0'))
    elif name == 'cave':
        im = sky(['#1a1622', '#2a2434', '#3a3248'], 50); d = ImageDraw.Draw(im)
        for x in range(4, W, 13):
            h = r.randrange(8, 24); d.polygon([(x - 4, 0), (x + 5, 0), (x, h)], fill=hexc('#4a4258'))
        ground(d, 57, '#4a4258', '#2a2434', '#6a6078', 22)
        for x in (14, 100): d.polygon([(x - 4, 58), (x, 44), (x + 4, 58)], fill=hexc('#5a5268'))
        for _ in range(6): d.point((r.randrange(W), r.randrange(20, 56)), fill=hexc('#8ad8f0'))
    else:                                                        # the bosses: a dark hall
        im = sky(['#140e1a', '#2a1830', '#5a2a48'], 50); d = ImageDraw.Draw(im)
        for x in (10, 34, 86, 110): d.rectangle([x - 4, 8, x + 4, 58], fill=hexc('#2a2030')); d.rectangle([x - 6, 8, x + 6, 12], fill=hexc('#3a2c42'))
        ground(d, 57, '#3a2c42', '#1e1626', '#5a4466', 23)
        d.ellipse([44, 60, 76, 70], fill=hexc('#5a2a48'))
    return im

for n in ['meadow', 'forest', 'desert', 'tundra', 'swamp', 'volcanic', 'crystal', 'coast', 'autumn', 'fungal', 'steppe', 'barrens', 'cave', 'boss']:
    scene(n).save(f'{OUT}/bg_{n}.png')

# ---- the floor of the Ring: packed sand, three chalked lanes, a low wall and the front row of the stands
FW, FH = 608, 172
f = Image.new('RGB', (FW, FH), hexc('#d8b878')); d = ImageDraw.Draw(f); r = random.Random(5)
for _ in range(2600):
    x = r.randrange(FW); y = r.randrange(30, FH); d.point((x, y), fill=hexc(r.choice(['#c8a868', '#e4c890', '#b89858'])))
d.rectangle([0, 0, FW, 21], fill=hexc('#3a2c42'))
for x in range(0, FW, 9):
    c = r.choice(['#c0392b', '#e8b230', '#3a8a9a', '#7ad06a', '#f0e2c0', '#8a6ad0']); y = 6 + r.randrange(0, 5)
    d.rectangle([x + 2, y, x + 6, y + 6], fill=hexc(c)); d.rectangle([x + 3, y - 3, x + 5, y - 1], fill=hexc(r.choice(['#f0c8a0', '#c89868', '#8a5a3a'])))
d.rectangle([0, 18, FW, 29], fill=hexc('#8a8078')); d.line([(0, 18), (FW, 18)], fill=hexc('#b8b0a0')); d.line([(0, 29), (FW, 29)], fill=hexc('#5a5048'))
for x in range(0, FW, 24): d.line([(x, 19), (x, 28)], fill=hexc('#6a6058'))
for i in range(3):
    y0 = 34 + i * 46
    d.rectangle([96, y0, FW - 97, y0 + 40], outline=hexc('#f0e2c0'))
    for x in range(100, FW - 100, 8): d.point((x, y0 + 20), fill=hexc('#c0a060'))
d.line([(FW // 2, 34), (FW // 2, 34 + 132)], fill=hexc('#f0e2c0'))
f.save('../assets/ui/ring_field.png')
sheet = Image.new('RGB', (W * 7 + 8, H * 2 + 3), (20, 20, 20))
for i, n in enumerate(['meadow', 'forest', 'desert', 'tundra', 'swamp', 'volcanic', 'crystal', 'coast', 'autumn', 'fungal', 'steppe', 'barrens', 'cave', 'boss']):
    sheet.paste(Image.open(f'{OUT}/bg_{n}.png'), (1 + (i % 7) * (W + 1), 1 + (i // 7) * (H + 1)))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/tmp/card_bg.png')
