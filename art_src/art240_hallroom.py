# 1.14.0: the wall of the Grand Card Hall's gallery: dark blue panels between marble pilasters, ten gilt frames for the shop's ten best cards (the game hangs
# them: FRAMES in src/hall_cards.gd), the Hall's gold card in the middle. Added to assets/interior/walls.png as hall_day and hall_night.   python3 art240_hallroom.py
import json, math
from PIL import Image
from art171_trees import ramp, R
W, H = 552, 72      # a room 34 tiles across
def wall(night):
    im = Image.new('RGB', (W, H)); p = im.load(); nv, mb, gd, wd = ramp('cloth_navy'), ramp('marble'), ramp('gold'), ramp('wood_dark')
    def box(x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)): p[x, y] = c
    box(0, 0, W, H, nv[1])
    for x in range(W):                                                   # damask: a small repeating leaf, one step lighter
        for y in range(8, 60):
            a, b = x % 12, (y + (x // 12 % 2) * 6) % 12
            if abs(a - 5) + abs(b - 5) in (3,) or (a == 5 and b in (4, 5, 6)): p[x, y] = nv[2]
    box(0, 0, W, 4, mb[3]); box(0, 0, W, 1, mb[4]); box(0, 4, W, 5, gd[3]); box(0, 5, W, 7, nv[0])      # the cornice
    box(0, 63, W, 72, mb[2]); box(0, 63, W, 64, gd[4]); box(0, 64, W, 65, mb[4]); box(0, 70, W, 72, wd[1])      # the dado
    for x in range(0, W, 22): box(x + 3, 66, x + 19, 69, mb[3]); box(x + 3, 66, x + 19, 67, mb[1])
    fr = [8 + i * 50 for i in range(5)] + [W - 8 - 44 - 50 * (4 - i) for i in range(5)]
    for x in fr:                                                         # a frame: 44 by 56, room for a card of 40 by 52
        box(x + 1, 9, x + 45, 65, nv[0]); box(x, 7, x + 44, 63, gd[3]); box(x, 7, x + 44, 8, gd[5]); box(x, 7, x + 1, 63, gd[5]); box(x + 43, 8, x + 44, 63, gd[1]); box(x + 1, 62, x + 44, 63, gd[1]); box(x + 2, 9, x + 42, 61, ramp('ink')[0]); box(x + 4, 11, x + 40, 59, ramp('ink')[1])
    for x in [x + 47 for x in fr[:4]] + [x - 3 for x in fr[6:]]: box(x - 1, 22, x + 1, 30, gd[3]); box(x - 2, 17, x + 2, 23, ramp('light_warm')[2] if night else gd[5]); box(x - 1, 16, x + 1, 17, gd[4])      # a small lamp between every two
    print('FRAMES', [x + 2 for x in fr]) if not night else None
    cx = W // 2; box(cx - 16, 18, cx + 16, 61, gd[2]); box(cx - 15, 19, cx + 15, 60, gd[4]); box(cx - 13, 21, cx + 13, 58, nv[2]); box(cx - 16, 18, cx + 16, 19, gd[5]); box(cx - 16, 18, cx - 15, 61, gd[5])
    for y in range(-11, 12):                                             # its star
        for x in range(-11, 12):
            t = math.atan2(x + .5, -(y + .5)); d = math.hypot(x + .5, y + .5); r = 10.5 * (.42 + .58 * abs(math.cos(t * 2.5)) ** 1.6)
            if d < r: p[cx + x, 39 + y] = gd[5] if x + y < 0 else gd[3]
    lamps = []
    for x in (cx - 21, cx + 21):
        box(x - 1, 24, x + 1, 34, gd[3]); box(x - 3, 18, x + 3, 26, ramp('light_warm')[2] if night else gd[5]); box(x - 2, 16, x + 2, 18, gd[4]); lamps.append([x, 22])
    if night: lamps += [[x + 47, 20] for x in fr[:4]] + [[x - 3, 20] for x in fr[6:]]
    return im, lamps
if __name__ == '__main__':
    P = R + '/assets/interior/walls.png'; J = R + '/data/walls.json'; at = Image.open(P).convert('RGBA'); d = json.load(open(J)); y = max(int(v['y']) + int(v['h']) for k, v in d.items() if not k.startswith('hall_'))
    out = Image.new('RGBA', (max(at.width, W), y + H * 2)); out.paste(at.crop((0, 0, at.width, y)), (0, 0))
    for i, n in enumerate(('day', 'night')):
        im, lamps = wall(i == 1); out.paste(im, (0, y + i * H)); d['hall_' + n] = {'x': 0, 'y': y + i * H, 'w': W, 'h': H}
        if i: d['hall_' + n]['lamps'] = lamps
    out.save(P); json.dump(d, open(J, 'w')); wall(False)[0].resize((W * 2, H * 2), 0).save('/tmp/w.png')
