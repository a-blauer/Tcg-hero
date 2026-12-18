"""Backdrops for card pictures, painted at the size they are shown (240 x 160), one per island.
Each is built back to front, the way a landscape is painted: sky, far country, the middle distance in the island's own
shapes, then the ground the creature stands on. Dithered where two tones meet, so it reads as paint."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw
OUT = '../assets/cards'; W, H = 240, 160; HOR = 96
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
def hx(h):
    if isinstance(h, tuple): return h
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))

def bands(img, cols, y0, y1):
    cs = [hx(c) for c in cols]; n = len(cs) - 1; px = img.load()
    for y in range(y0, y1):
        f = (y - y0) / max(1, y1 - y0 - 1) * n; i = min(n - 1, int(f)); t = f - i
        for x in range(W): px[x, y] = cs[i + 1] if t > BAYER[y % 4, x % 4] else cs[i]

def ridge(d, col, base, amp, freq, seed, jag=0.0, shade=None):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]; ys = []
    for x in range(W):
        y = base + amp * (math.sin(x * freq + ph[0]) * .6 + math.sin(x * freq * 2.3 + ph[1]) * .3 + math.sin(x * freq * 5.1 + ph[2]) * .1)
        if jag: y -= jag * abs(((x * freq * 3 + ph[0]) % 2.0) - 1.0)
        ys.append(int(round(y))); d.line([(x, ys[-1]), (x, H)], fill=hx(col))
        if shade and x % 2 == 0 and jag: d.line([(x, ys[-1]), (x, ys[-1] + 6 + int(jag))], fill=hx(shade))
    return ys

def pine(d, x, b, h, col, dark):
    for i in range(4):
        w = (h * .36) * (1 - i * .2); y = b - h * .2 - i * h * .2
        d.polygon([(x - w, y), (x, y - h * .34), (x + w, y)], fill=hx(col)); d.polygon([(x, y - h * .34), (x + w, y), (x + w * .2, y)], fill=hx(dark))
    d.rectangle([x - 1, b - h * .2, x + 1, b], fill=hx(dark))
def round_tree(d, x, b, r, leaf, dark, trunk):
    d.rectangle([x - 1, b - r * 1.4, x + 1, b], fill=hx(trunk))
    for (ox, oy, k) in ((0, 0, 1), (-.6, .2, .7), (.6, .25, .7), (.1, -.5, .7)): d.ellipse([x + ox * r - r * k, b - r * 1.8 + oy * r - r * k, x + ox * r + r * k, b - r * 1.8 + oy * r + r * k], fill=hx(leaf))
    d.ellipse([x - r * .1, b - r * 1.7, x + r * .9, b - r * .9], fill=hx(dark)); d.ellipse([x - r * .6, b - r * 2.5, x + r * .2, b - r * 1.8], fill=hx(mix(hx(leaf), (255, 255, 220), .25) if True else leaf)[0:3] and '#%02x%02x%02x' % mix(hx(leaf), (255, 255, 220), .25))
def palm(d, x, b, h, leaf, trunk):
    for i in range(int(h)): d.point((x + int(math.sin(i / h * 1.4) * 4), b - i), fill=hx(trunk)); d.point((x + 1 + int(math.sin(i / h * 1.4) * 4), b - i), fill=hx(trunk))
    tx = x + int(math.sin(1.4) * 4); ty = b - h
    for a in (-2.6, -2.0, -1.2, -.5, .2): d.line([(tx, ty), (tx + math.cos(a) * h * .5, ty + math.sin(a) * h * .28 + abs(math.cos(a)) * 4)], fill=hx(leaf), width=2)
def cactus(d, x, b, h, col, dark):
    d.rectangle([x - 2, b - h, x + 2, b], fill=hx(col)); d.rectangle([x + 1, b - h, x + 2, b], fill=hx(dark))
    d.rectangle([x - 6, b - h * .6, x - 5, b - h * .3], fill=hx(col)); d.rectangle([x - 6, b - h * .32, x - 2, b - h * .28], fill=hx(col)); d.rectangle([x + 5, b - h * .8, x + 6, b - h * .45], fill=hx(dark)); d.rectangle([x + 2, b - h * .48, x + 6, b - h * .44], fill=hx(dark))
def shroom(d, x, b, h, cap, spot, stem):
    d.rectangle([x - 1, b - h, x + 1, b], fill=hx(stem)); d.pieslice([x - h * .55, b - h * 1.3, x + h * .55, b - h * .5], 180, 360, fill=hx(cap)); d.point((x - h * .2, b - h * 1.05), fill=hx(spot)); d.point((x + h * .25, b - h * 1.0), fill=hx(spot))
def shard(d, x, b, h, col, lit):
    d.polygon([(x - h * .2, b), (x - h * .12, b - h * .7), (x + h * .05, b - h), (x + h * .2, b - h * .65), (x + h * .22, b)], fill=hx(col)); d.polygon([(x - h * .2, b), (x - h * .12, b - h * .7), (x + h * .05, b - h), (x - h * .02, b)], fill=hx(lit))
def dead(d, x, b, h, col):
    d.line([(x, b), (x, b - h)], fill=hx(col), width=2); d.line([(x, b - h * .6), (x - h * .3, b - h * .9)], fill=hx(col)); d.line([(x, b - h * .45), (x + h * .32, b - h * .8)], fill=hx(col)); d.line([(x, b - h), (x + h * .15, b - h * 1.25)], fill=hx(col))
def cloud(d, x, y, w, col):
    for (ox, oy, k) in ((0, 0, 1), (-.5, .15, .65), (.5, .1, .7), (.15, -.3, .6)): d.ellipse([x + ox * w - w * .5 * k, y + oy * w * .5 - w * .2 * k, x + ox * w + w * .5 * k, y + oy * w * .5 + w * .2 * k], fill=hx(col))

S = {  # sky bands, far ridge (col, amp, jag), near ridge, ground (top, base, dark, light), what stands in the middle distance
 'meadow': (['#5aa8e0', '#8ac8f0', '#c8e8f8', '#eaf6e8'], ('#8ac08a', 10, 0), ('#5ea856', 8, 0), ('#7cc45a', '#5aa048', '#3f8440', '#b4e07a'), 'round'),
 'forest': (['#3a7a8a', '#6aa8a0', '#a8d0b0'], ('#3a6a50', 12, 6), ('#2a5a40', 9, 3), ('#3f7a46', '#2f6038', '#1e4a2c', '#6aa858'), 'pine'),
 'desert': (['#e88a4a', '#f0b060', '#f8d890', '#fcecc0'], ('#d89858', 12, 0), ('#c88848', 10, 0), ('#e8c078', '#d0a058', '#a87838', '#f8e0a0'), 'cactus'),
 'tundra': (['#5a78b8', '#8aa8d8', '#c8dcf0', '#eef4fa'], ('#a8b8d8', 22, 18), ('#d0dcec', 10, 6), ('#eef4fa', '#d0dcec', '#a8b8d0', '#ffffff'), 'snowpine'),
 'swamp': (['#4a6a5a', '#6a8a68', '#9aa878'], ('#3a5a48', 8, 2), ('#2f4a38', 6, 2), ('#55683c', '#3e5030', '#2a3a26', '#8a9a50'), 'dead'),
 'volcanic': (['#2a1418', '#6a2018', '#c8481a', '#f0902a'], ('#3a2428', 30, 24), ('#2a1a20', 12, 8), ('#4c4046', '#342a30', '#1e1820', '#e86a2a'), 'ember'),
 'crystal': (['#3a2a6a', '#6a4aa8', '#a880d8', '#e0b8f0'], ('#5a4a8a', 18, 14), ('#4a3a78', 10, 6), ('#8a78b4', '#6a5a96', '#4a3e72', '#c8b8f0'), 'shard'),
 'coast': (['#3a98d8', '#6ac0e8', '#b0e0f4', '#e8f6f8'], None, None, ('#ecd9a0', '#d8bc80', '#b89858', '#fff4c8'), 'palm'),
 'autumn': (['#e8a050', '#f0c070', '#f8e0a0'], ('#b87840', 10, 0), ('#9a6a30', 8, 0), ('#b0a448', '#8c8438', '#6a6428', '#e0c060'), 'maple'),
 'fungal': (['#1e3a4a', '#2a5a64', '#3c7c7c'], ('#2a4a5a', 10, 4), ('#1e3a48', 8, 2), ('#3c6464', '#2a4c50', '#1c3640', '#6ad0c0'), 'shroom'),
 'steppe': (['#7aa8d0', '#a8c8e0', '#e0e8d8'], ('#8a9a78', 16, 10), ('#a09a58', 8, 0), ('#b4ac5c', '#948c44', '#6c6830', '#dcd488'), 'stones'),
 'barrens': (['#8a4a3a', '#c87a4a', '#e8b078'], ('#8a4a38', 20, 14), ('#7a3e30', 10, 6), ('#b4684a', '#944e38', '#6a3628', '#e0a070'), 'bones'),
 'cave': (['#18141e', '#241e2e', '#30283c'], ('#2a2434', 26, 30), ('#221c2c', 12, 14), ('#5c5464', '#443e4c', '#2c2834', '#8a8298'), 'shard'),
 'boss': (['#1a1020', '#3a1a3a', '#6a2a4a', '#a8483a'], ('#2a1a2a', 28, 26), ('#1e1420', 12, 10), ('#4a3a42', '#32262e', '#1e161c', '#c86a4a'), 'dead'),
}
def scene(name):
    sky, far, near, gr, mid = S[name]; r = random.Random(hash(name) % 9999 + 7); img = Image.new('RGB', (W, H)); bands(img, sky, 0, HOR + 8); d = ImageDraw.Draw(img)
    if name in ('meadow', 'coast', 'steppe', 'tundra', 'desert', 'autumn'):
        for i in range(4): cloud(d, r.randrange(20, W - 20), r.randrange(12, 52), r.randrange(26, 54), '#ffffff' if name != 'autumn' else '#fff0d0')
    if name in ('crystal', 'cave', 'fungal', 'boss', 'volcanic'):
        for i in range(46): d.point((r.randrange(W), r.randrange(2, HOR - 20)), fill=hx(r.choice(['#fff0ff', '#a8fff0', '#ffd0a0'] if name != 'volcanic' else ['#ffb040', '#ff7030'])))
    if name == 'coast':                                             # the sea, with light on it, to the horizon
        bands(img, ['#2a88c8', '#3a9ad0', '#6ac0e0'], HOR - 26, HOR + 6); d = ImageDraw.Draw(img)
        for y in range(HOR - 24, HOR + 4, 3):
            for x in range((y * 7) % 13, W, 19): d.line([(x, y), (x + 8, y)], fill=hx('#b0e4f4'))
        d.line([(0, HOR + 5), (W, HOR + 5)], fill=(255, 255, 255))
    if far: ridge(d, far[0], HOR - 22, far[1], .030, r.randrange(999), far[2], mix(hx(far[0]), (255, 255, 255), .35) and '#%02x%02x%02x' % mix(hx(far[0]), (255, 255, 255), .3))
    if name == 'volcanic':
        for i in range(3): x = 40 + i * 70 + r.randrange(20); d.line([(x, HOR - 40), (x + r.randrange(-8, 8), HOR - 6)], fill=hx('#f0902a'), width=2)
    if near: ridge(d, near[0], HOR - 6, near[1], .045, r.randrange(999), near[2])
    xs = sorted(r.sample(range(8, W - 8), 13)); dark = '#%02x%02x%02x' % mix(hx(gr[1]), (0, 0, 20), .35)
    for i, x in enumerate(xs):                                      # the middle distance, in this island's own shapes
        b = HOR + 4 + (i * 5) % 9; h = 20 + (i * 11) % 16
        if mid == 'round': round_tree(d, x, b, h * .34, '#4f9a44', '#3a7a3a', '#6a4a30')
        elif mid == 'maple': round_tree(d, x, b, h * .34, r.choice(['#e08a30', '#c8402a', '#e8b838']), '#a84a20', '#5a3a28')
        elif mid == 'pine': pine(d, x, b, h * 1.3, '#2a6a48', '#1e4a36')
        elif mid == 'snowpine': pine(d, x, b, h * 1.1, '#5a8a80', '#3a6a68') if i % 2 else shard(d, x, b, h * .6, '#c8e4f4', '#ffffff')
        elif mid == 'cactus': cactus(d, x, b, h * .7, '#5a9a4a', '#3a7a3a') if i % 3 else d.ellipse([x - 7, b - 5, x + 7, b + 2], fill=hx('#c89858'))
        elif mid == 'palm': palm(d, x, b + 6, h * 1.1, '#3a9a4a', '#8a6a40') if i % 2 else None
        elif mid == 'shroom': shroom(d, x, b, h * (1.4 if i % 3 == 0 else .8), r.choice(['#c84a8a', '#6ad0e0', '#a86ae0']), '#fff0ff', '#d8d0e0')
        elif mid in ('shard',): shard(d, x, b, h * (1.6 if i % 3 == 0 else .9), r.choice(['#8ae0f0', '#f0a8e8', '#a898f0']) if name != 'cave' else '#6a6a9a', '#ffffff' if name != 'cave' else '#9a9ac8')
        elif mid == 'dead': dead(d, x, b, h, dark)
        elif mid == 'ember': dead(d, x, b, h * .8, '#1a1016') if i % 2 else d.ellipse([x - 5, b - 3, x + 5, b + 1], fill=hx('#e8641e'))
        elif mid == 'stones': d.polygon([(x - 3, b), (x - 2, b - h * .7), (x + 2, b - h * .75), (x + 3, b)], fill=hx('#8a8478')) if i % 2 else None
        elif mid == 'bones': d.arc([x - 8, b - h * .8, x + 8, b + h * .4], 180, 360, fill=hx('#e8dcc0'), width=2) if i % 2 else dead(d, x, b, h * .7, '#4a2a22')
    bands(img, [gr[0], gr[0], gr[1], gr[2]], HOR + 6, H); d = ImageDraw.Draw(img); d.line([(0, HOR + 6), (W, HOR + 6)], fill=hx(gr[3]))
    for i in range(150):                                            # the ground: flecks far off, blades and stones close to
        x = r.randrange(W); y = r.randrange(HOR + 9, H - 2); k = (y - HOR) / (H - HOR); c = gr[3] if r.random() < .45 else gr[2]
        if k < .4: d.point((x, y), fill=hx(c))
        elif r.random() < .6: d.line([(x, y), (x + r.choice((-1, 1)), y - 2 - int(k * 3))], fill=hx(c))
        else: d.rectangle([x, y, x + 2, y + 1], fill=hx(gr[2]))
    return img
os.makedirs(OUT, exist_ok=True)
for n in S: scene(n).save(f'{OUT}/bgx_{n}.png')
sh = Image.new('RGB', (W * 4, H * 4))
for i, n in enumerate(list(S)[:16] if len(S) >= 16 else list(S)): sh.paste(Image.open(f'{OUT}/bgx_{n}.png'), ((i % 4) * W, (i // 4) * H))
sh.save('/tmp/bgx.png'); print(len(S), 'backdrops')
