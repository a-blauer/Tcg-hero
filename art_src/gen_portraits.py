"""Portraits: the people of the game as they are shown in windows (shopkeepers, staff, rivals, the mentor), head and shoulders.

REFERENCE (what a portrait should look like, written before building):
  The dialogue busts of Stardew Valley and Moonlighter: the same person as the sprite, at three times its detail. Head and
  shoulders, facing us, the head filling most of a 64 x 64 picture. Large clear EYES: a dark upper lid, white, an iris in the
  person's own eye color with a dark pupil and one white glint; brows in the hair's dark tone; a small shadow for the nose; a
  mouth with a hint of lower lip; a flush on each cheek; ears at eye height. The hair, hat, beard and clothes are the sprite's own
  (the same sculpture, drawn larger), so a portrait can never disagree with the figure walking about. Lit from the upper left, five
  tones a material, a fine dark line round every part.

How: the figure of gen_humans.py is built as usual and drawn at SCALE pixels to a unit instead of 1.2, facing us; the one-pixel
marks of its face are left out and a face is painted in their place at the same spots."""
import os, sys, json, math
import numpy as np
from PIL import Image
from sculpt import *
import gen_humans as GH
from gen_humans import Fig, tone, TURN, PEOPLE, KEY

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/portraits'); SIZE = 64; SCALE = 3.0; INK = (36, 26, 38, 255)

def hexa(h): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

class Bust(Fig):
    def head(s):
        n0 = len(s.m.decals); hd = Fig.head(s); s.m.decals = s.m.decals[:n0]                 # the sprite's own face is a few single pixels: not drawn here
        R, Rh, hc = s.HR, s.Rh, s.hc; s.spots = {}
        for z in (-1, 1): s.spots['eye%d' % z] = s.m.on(hc, R, Rh @ V(.80, -.26, z * .50), Rh)[0]; s.spots['cheek%d' % z] = s.m.on(hc, R, Rh @ V(.72, -.52, z * .62), Rh)[0]
        s.spots['mouth'] = s.m.on(hc, R, Rh @ V(1, -.66, 0), Rh)[0]; s.spots['nose'] = s.m.on(hc, R, Rh @ V(1, -.44, 0), Rh)[0]
        return hd

def bust(o, origin=(32.0, 92.0), scale=SCALE, size=SIZE, hair=True, head=True, body=True):
    f = Bust(o, 'idle', 0, 1)
    if body:
        f.legs(0); f.torso(); f.arms()
    if head: f.head()
    if hair and o.get('hat') != 'hood': f.hair(o.get('hat') in ('straw', 'cap', 'wizard', 'chef', 'bandana') and o.get('hair') in ('messy', 'crest', 'curly', 'bun'))
    f.hat()
    for d in f.m.decals:
        if d['kind'] == 'dot': d['r'] = max(d.get('r', 0.0), .34)                              # a buckle or a button is a small disc at this size, not a speck
    img, info = render(f.m, size, size, scale, TURN[1], 0.0, origin)
    return img, f

def at(f, key, origin, scale):
    Rv = rot_y(math.radians(-TURN[1])); p = Rv @ f.spots[key]; return (origin[0] + p[0] * scale, origin[1] - p[1] * scale)

def paint_face(img, f, o, origin=(32.0, 92.0), scale=SCALE):
    """Eyes, brows, nose, mouth and cheeks, painted where the sprite's own marks would be."""
    img = img.copy(); px = img.load(); c = {**KEY, **o.get("col", {})}; sk = [hexa(tone(c['skin'], k)) for k in range(5)]; W, H = img.size
    skin = set(sk); hat = o.get('hat')
    def put(x, y, col, only_skin=True):
        x = int(x); y = int(y)
        if 0 <= x < W and 0 <= y < H and px[x, y][3] and (not only_skin or px[x, y] in skin): px[x, y] = col
    white = (250, 248, 240, 255); iris = hexa(c['eye']); iris_d = hexa(tone(c['eye'], 1)); iris_l = hexa(tone(c['eye'], 3)); brow = hexa(tone(c['hair'], 1)) if o.get('hair') != 'bald' else sk[0]
    blush = tuple(int(sk[2][k] * .55 + (226, 106, 96)[k] * .45) for k in range(3)) + (255,)
    for z in (-1, 1):
        ex, ey = at(f, 'eye%d' % z, origin, scale); x0 = int(round(ex)) - 2 + (1 if z < 0 else 0); y0 = int(round(ey)) - 5; out = -1 if z > 0 else 1     # z > 0 is on our left in the front view
        rows = ['.KK.', 'KKKK', 'KWKK', 'KKKK', 'DIID', '.LL.']                                    # a tall dark eye: a glint above, the iris showing below
        for r, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': put(x0 + i, y0 + r, {'K': INK, 'W': white, 'I': iris, 'D': iris_d, 'L': iris_l}[ch])
        put(x0 + (-1 if out < 0 else 4), y0 + 1, INK)                                              # a lash at the outer corner
        for i in (1, 2): put(x0 + i, y0 + 6, sk[1])                                                # the shadow under the eye
        for i in range(6):                                                                         # the brow: thicker and a little lower toward the nose
            bx = x0 - 1 + i; inner = (i >= 3) if out < 0 else (i < 3)
            put(bx, y0 - 3 + (1 if inner else 0), brow)
            if inner: put(bx, y0 - 3, brow)
        cx, cy = at(f, 'cheek%d' % z, origin, scale)
        for dx in range(-2, 2):
            for dy in (0, 1): put(cx + dx + (1 if z < 0 else 0), cy + dy + 2, blush)
    nx, ny = at(f, 'nose', origin, scale); ny += 1
    put(nx, ny, sk[1]); put(nx + 1, ny, sk[1]); put(nx + 1, ny - 1, sk[1]); put(nx - 1, ny - 1, sk[3]); put(nx - 1, ny - 2, sk[3])      # a nose: lit on the left, a shadow under and to the right
    if o.get('beard', 'none') != 'full':
        mx, my = at(f, 'mouth', origin, scale); lip = tuple(int(sk[1][k] * .5 + (150, 70, 70)[k] * .5) for k in range(3)) + (255,)
        for dx in range(-2, 3): put(mx + dx, my + 2, lip)
        put(mx - 3, my + 1, lip); put(mx + 3, my + 1, lip)                                         # the corners, turned up
        for dx in range(-1, 2): put(mx + dx, my + 3, sk[3])                                        # light on the lower lip
    return img

def paint_small(img, f, o, origin, scale):
    """The same face at half the size: eyes two pixels wide, a brow, a mouth."""
    img = img.copy(); px = img.load(); c = {**KEY, **o.get("col", {})}; sk = [hexa(tone(c['skin'], k)) for k in range(5)]; W, H = img.size; skin = set(sk)
    def put(x, y, col):
        x = int(x); y = int(y)
        if 0 <= x < W and 0 <= y < H and px[x, y][3] and px[x, y] in skin: px[x, y] = col
    iris = hexa(c['eye']); brow = hexa(tone(c['hair'], 1)) if o.get('hair') != 'bald' else sk[0]; blush = tuple(int(sk[2][k] * .55 + (226, 106, 96)[k] * .45) for k in range(3)) + (255,)
    for z in (-1, 1):
        ex, ey = at(f, 'eye%d' % z, origin, scale); x0 = int(round(ex)) - 1 + (1 if z < 0 else 0); y0 = int(round(ey)) - 2
        put(x0, y0, INK); put(x0 + 1, y0, INK); put(x0, y0 + 1, (250, 248, 240, 255)); put(x0 + 1, y0 + 1, INK); put(x0, y0 + 2, iris); put(x0 + 1, y0 + 2, iris)
        for i in range(3): put(x0 - (1 if z > 0 else 0) + i, y0 - 2, brow)
        cx, cy = at(f, 'cheek%d' % z, origin, scale); put(cx, cy + 1, blush); put(cx + (1 if z < 0 else -1), cy + 1, blush)
    nx, ny = at(f, 'nose', origin, scale); put(nx, ny + 1, sk[1])
    if o.get('beard', 'none') != 'full':
        mx, my = at(f, 'mouth', origin, scale); lip = tuple(int(sk[1][k] * .5 + (150, 70, 70)[k] * .5) for k in range(3)) + (255,)
        for dx in range(-1, 2): put(mx + dx, my + 1, lip)
    return img

def portrait(o, small=False):
    if small: org = (16.0, 45.0); img, f = bust(o, org, 1.5, 32); return paint_small(img, f, o, org, 1.5)
    img, f = bust(o); return paint_face(img, f, o)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); names = list(PEOPLE); tiles = []; smalls = []
    for nm in names:
        im = portrait(PEOPLE[nm]); im.save(f'{OUT}/{nm}.png'); tiles.append(im)
        sm = portrait(PEOPLE[nm], True); sm.save(f'{OUT}/{nm}_s.png'); smalls.append(sm)
    pv = Image.new('RGBA', (SIZE * 7, SIZE * 2), (38, 30, 46, 255))
    for i, im in enumerate(tiles): pv.alpha_composite(im, ((i % 7) * SIZE, (i // 7) * SIZE))
    ps = Image.new('RGBA', (32 * 14, 32), (38, 30, 46, 255))
    for i, im in enumerate(smalls): ps.alpha_composite(im, (i * 32, 0))
    ps.resize((ps.width * 4, ps.height * 4), Image.NEAREST).convert('RGB').save('/tmp/portraits_s.png')
    pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).convert('RGB').save('/tmp/portraits.png'); print(len(tiles), 'portraits written')
