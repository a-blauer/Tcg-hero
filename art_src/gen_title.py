import math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from forge import *
from gen_world_art_lib import tnoise
OUT = '../assets/ui'
def logo():
    f = ImageFont.truetype('../assets/fonts/Jersey20-Regular.ttf', 80)
    txt = 'TCG HERO'; W, H = 400, 96
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.fontmode = '1'
    bb = d.textbbox((0, 0), txt, font=f); d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], (H - (bb[3] - bb[1])) // 2 - bb[1]), txt, font=f, fill=255)
    a = np.array(m) > 0; ys = np.where(a.any(1))[0]; y0, y1 = ys[0], ys[-1]
    out = np.zeros((H, W, 4), np.uint8)
    def grow(mask, n):
        r = mask.copy()
        for _ in range(n):
            p = np.pad(r, 1); r = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
        return r
    o2 = grow(a, 3); sh = np.roll(o2, (4, 3), (0, 1))
    out[sh] = (20, 12, 28, 255); out[o2] = (58, 28, 20, 255); out[grow(a, 1)] = (122, 66, 20, 255)
    bands = [('#fff6c8', .16), ('#ffe08a', .40), ('#f0b838', .66), ('#d08a20', .86), ('#a8601a', 1.01)]
    for y in range(H):
        t = (y - y0) / max(1, y1 - y0)
        col = next(c for c, lim in bands if t <= lim) if 0 <= t <= 1 else '#a8601a'
        row = a[y]; out[y, row] = rgb(col) + (255,)
    hl = a & ~np.roll(a, 1, 0) & ~np.roll(a, 1, 1); out[hl] = (255, 255, 240, 255)
    Image.fromarray(out, 'RGBA').save(f'{OUT}/logo.png')

def title_bg():
    W, H = 640, 360; a = np.zeros((H, W, 3), np.uint8)
    sky = ['#1e1a40', '#2a2456', '#3a2e6e', '#5a3c82', '#8a4c8a', '#c0607e', '#e8846e', '#f6b070', '#fbd890']
    lim = [0, 30, 58, 84, 108, 130, 150, 168, 184, 400]
    for y in range(H):
        i = max(j for j in range(len(sky)) if y >= lim[j]); a[y, :] = rgb(sky[i])
        if i + 1 < len(sky) and lim[i + 1] - y <= 3:
            for x in range(W):
                if (x + y) % 2 == 0 and (lim[i + 1] - y) <= 2 or (x + y * 3) % 4 == 0: a[y, x] = rgb(sky[i + 1])
    r = np.random.RandomState(4)
    for _ in range(90):
        x, y = r.randint(0, W), r.randint(0, 100); a[y, x] = (255, 244, 220) if r.rand() > .4 else (190, 170, 220)
    for y in range(H):                                              # low sun
        for x in range(W):
            d = math.hypot(x - 450, y - 176)
            if d < 30: a[y, x] = rgb('#fff6d0')
            elif d < 34 and y < 186: a[y, x] = rgb('#fbe0a0')
    for (cx, cy, rw) in ((120, 70, 60), (330, 46, 80), (560, 96, 70), (230, 120, 50)):   # clouds
        for i in range(6):
            ex, ey, erx, ery = cx + (i - 2.5) * rw * .3, cy + ((i * 7) % 5) - 2, rw * .28, 7 + (i * 3) % 5
            for y in range(int(ey - ery), int(ey + ery) + 1):
                for x in range(int(ex - erx), int(ex + erx) + 1):
                    if 0 <= x < W and 0 <= y < H and ((x - ex) / erx) ** 2 + ((y - ey) / ery) ** 2 <= 1:
                        a[y, x] = rgb('#a878a8') if y > ey + 1 else rgb('#d8a0b0')
    def ridge(base, amp, seed, col, col2, step=1):
        n = tnoise(256, 6, seed)[0]; n2 = tnoise(256, 17, seed + 1)[0]
        for x in range(W):
            h = base - (n[x * 256 // W] * .7 + n2[(x * 3) % 256] * .3) * amp
            h = int(h) // step * step
            a[h:, x] = rgb(col); a[h:h + 2, x] = rgb(col2)
    ridge(205, 95, 3, '#5a4a86', '#7a62a0', 2); ridge(232, 60, 8, '#3e4a78', '#566296')
    ridge(262, 44, 12, '#2e5a5a', '#3e7468'); ridge(292, 30, 20, '#2f6a48', '#48905a')
    img = Image.fromarray(a, 'RGB').convert('RGBA')
    props = Image.open('../assets/world/props.png'); pm = json.load(open('../data/props.json'))
    bl = Image.open('../assets/buildings/buildings.png'); bm = json.load(open('../data/buildings_atlas.json'))
    def P(n): m = pm[n]; return props.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    def Bd(n): m = bm[n]; return bl.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    gr = Image.open('../assets/world/ground.png').crop((4 * 128, 0, 5 * 128, 128))
    ga = np.array(img)
    n = tnoise(256, 5, 31)[0]
    for x in range(W):
        h = int(318 - n[x * 256 // W] * 26 - (18 if x < 200 else 0) * (1 - x / 200))
        for y in range(h, H): ga[y, x, :3] = np.array(gr)[y % 128, x % 128, :3]
        ga[h:h + 2, x, :3] = rgb('#9ad466'); ga[h + 2:h + 3, x, :3] = rgb('#4a8a3e')
    img = Image.fromarray(ga, 'RGBA')
    def put(im, x, by): img.alpha_composite(im, (int(x - im.width / 2), int(by - im.height)))
    for (n_, x, y) in (('npc_house_forest', 508, 300), ('town_hall', 560, 306), ('cottage', 610, 312), ('market_stall', 505, 322)): put(Bd(n_), x, y)
    for (n_, x, y) in (('tree_oak0', 30, 300), ('tree_blossom0', 420, 312), ('tree_oak1', 470, 300), ('tree_pine0', 350, 302), ('bush_green', 250, 318), ('rock_stone', 300, 330), ('bush_berry', 400, 338),
                       ('flower_r', 150, 336), ('flower_y', 220, 342), ('flower_w', 330, 346), ('grass', 60, 340), ('grass', 280, 350), ('tree_oak1', 628, 344), ('flower_b', 450, 350)): put(P(n_), x, y)
    def creature(id, z, v, x, y, flip=False):
        im = Image.open(f'../assets/creatures/{id}.png').crop((0, v * z, z, v * z + z)); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; put(im, x, y)
    creature('clover_stag', 48, 0, 200, 322); creature('dew_slime', 32, 0, 262, 340, True); creature('burrow_fox', 32, 0, 130, 344); creature('pasture_ram', 48, 4, 368, 334, True)
    creature('bramble_hen', 32, 0, 310, 352); creature('ember_drake', 64, 0, 566, 150, True); creature('salt_gull', 32, 0, 70, 140)
    tm = Image.open('../assets/actors/tamer.png').crop((0, 0, 32, 32)); put(tm, 92, 318)
    img.convert('RGB').save(f'{OUT}/title_bg.png')
logo()      # the picture behind the title is drawn by gen_title_bg.py now; title_bg() above is the old one, kept for reference
