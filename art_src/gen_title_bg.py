"""The picture behind the title screen: assets/ui/title_bg.png, 640 x 360.

REFERENCE: the cover of a cozy shop game, at golden hour, with very little in it. Warm peach and lavender sky, soft rounded
hills, a low sun. On the left the hero, facing us exactly as they look in the game, shield on one arm and sword raised straight
overhead against the sun; a slime for company, and one goblin looking out from behind the big tree. On the right, home: the card
shop, and standing clear in front of it one printing press, drawn to be read at a glance: two rollers in a wooden frame, a crank,
four inks in a row, and a sheet of six cards coming out of the rollers toward us. Nothing else stands in the yard.
The middle is kept empty for the menu and the top for the logo.

Near things are drawn twice the size of far ones: the game's own art doubled with Scale2x so edges stay pixel edges, and the
press drawn at half size and doubled the same way. The hero is the in-game body, hair, arms, sword and shield.
Run:  python3 gen_title_bg.py      (also writes /tmp/title_bg_preview.png with the logo and a stand-in for the menu)
"""
import sys, os, json, math
sys.argv = sys.argv[:1]
import numpy as np
from PIL import Image, ImageDraw
import gen_goblins as GG, gen_foes as GF, gen_humans as GH
from sculpt import render
from gen_world_art_lib import tnoise

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '../assets'); D = os.path.join(HERE, '../data')
W, H = 640, 360
def C(h): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK = (40, 28, 44, 255)

# ------------------------------------------------------------------ helpers
def scale2x(im):
    """EPX: doubles pixel art without blurring it or leaving stair-steps on diagonals."""
    a = np.array(im.convert('RGBA')); h, w = a.shape[:2]; p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge')
    P = p[1:-1, 1:-1]; Au = p[:-2, 1:-1]; Bd = p[2:, 1:-1]; Cl = p[1:-1, :-2]; Dr = p[1:-1, 2:]
    eq = lambda x, y: (x == y).all(-1)
    out = np.zeros((h * 2, w * 2, 4), np.uint8)
    for (dy, dx, m, src) in ((0, 0, eq(Cl, Au) & ~eq(Cl, Bd) & ~eq(Au, Dr), Au), (0, 1, eq(Au, Dr) & ~eq(Au, Cl) & ~eq(Dr, Bd), Dr),
                            (1, 0, eq(Bd, Cl) & ~eq(Bd, Dr) & ~eq(Cl, Au), Cl), (1, 1, eq(Dr, Bd) & ~eq(Dr, Au) & ~eq(Bd, Cl), Bd)):
        q = P.copy(); q[m] = src[m]; out[dy::2, dx::2] = q
    return Image.fromarray(out, 'RGBA')

props = Image.open(f'{A}/world/props.png').convert('RGBA'); pm = json.load(open(f'{D}/props.json'))
bl = Image.open(f'{A}/buildings/buildings.png').convert('RGBA'); bm = json.load(open(f'{D}/buildings_atlas.json'))
fx = Image.open(f'{A}/buildings/fixtures.png').convert('RGBA'); fm = json.load(open(f'{D}/fixtures_atlas.json'))
def cut(sheet, m): return sheet.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
def P(n, big=False): im = cut(props, pm[n]); return scale2x(im) if big else im
def Bd(n, big=False): im = cut(bl, bm[n]); return scale2x(im) if big else im
def Fx(n, big=False): im = cut(fx, fm[n]); return scale2x(im) if big else im

def person(o, pose, t, face=0, scale=2.4, size=(112, 104), origin=(46.0, 98.0), weapon=False, flip=False):
    """Someone sculpted at title size. Side views get an eye worth looking at."""
    f = (GF.Foe if weapon else GH.Fig)(o, pose, t, face); f.legs(); f.torso(); f.arms()
    if weapon: f.weapon()
    f.head()
    f.spots = {'eye1': f.m.on(f.hc, f.HR, f.Rh @ GH.V(.80, -.26, .50), f.Rh)[0], 'cheek1': f.m.on(f.hc, f.HR, f.Rh @ GH.V(.72, -.52, .62), f.Rh)[0]}      # where the face is, to paint it properly afterwards
    f.hair(False); f.hat()
    img, info = render(f.m, size[0], size[1], scale, GH.TURN[face], 0.0, origin)
    if face == 0 and 'eye1' in getattr(f, 'spots', {}):                 # a profile: one tall dark eye with a glint, and colour in the cheek
        img = img.copy(); px = img.load(); p = f.spots['eye1']; ex = int(round(origin[0] + p[0] * scale)); ey = int(round(origin[1] - p[1] * scale))
        def dot(x, y, col):
            if 0 <= x < img.width and 0 <= y < img.height and px[x, y][3]: px[x, y] = col
        for dx, dy, col in ((0, -2, INK), (1, -2, INK), (0, -1, (250, 248, 240, 255)), (1, -1, INK), (0, 0, INK), (1, 0, INK), (0, 1, INK), (1, 1, INK)): dot(ex + dx, ey + dy, col)
        if 'cheek1' in f.spots:
            q = f.spots['cheek1']; cx = int(round(origin[0] + q[0] * scale)); cy = int(round(origin[1] - q[1] * scale)); base = px[cx, cy] if 0 <= cx < img.width and 0 <= cy < img.height else (0, 0, 0, 0)
            if base[3]:
                blush = tuple(int(base[k] * .6 + (226, 106, 96)[k] * .4) for k in range(3)) + (255,)
                for dx in (0, 1, 2): dot(cx + dx - 1, cy + 2, blush)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img

def game_hero():
    """The hero as the game draws them, facing us, with the sword raised straight overhead and the shield on the other arm.
    The body, hair and arms are the game's own layers; the sword arm is the same arm, turned to point up from the shoulder."""
    cut_ = lambda n: Image.open(f'{A}/actors/{n}.png').convert('RGBA').crop((0, 40, 32, 80))
    body = cut_('hero_body_0'); body.alpha_composite(cut_('hero_hair_pony')); arms = cut_('hero_arms')
    near = arms.crop((0, 0, 16, 40)); bb = near.getbbox(); up = near.crop(bb).transpose(Image.FLIP_TOP_BOTTOM)        # the sword arm: on our left, facing us
    far = Image.new('RGBA', (32, 40), (0, 0, 0, 0)); far.alpha_composite(arms.crop((16, 0, 32, 40)), (16, 0))
    sword = Image.open(f'{A}/actors/w_sword.png').convert('RGBA').transpose(Image.ROTATE_90); shield = Image.open(f'{A}/actors/w_shield.png').convert('RGBA')
    ox, oy = 8, 20; im = Image.new('RGBA', (44, 62), (0, 0, 0, 0))
    ax = ox + bb[0] - 3; ay = oy + bb[1] + 2 - up.height                # the arm goes up and a little out from the shoulder, clear of the head
    tip = (ax + up.width // 2, ay - 19); im.alpha_composite(sword, (tip[0] - 4, tip[1]))        # its grip in the raised hand
    im.alpha_composite(body, (ox, oy)); im.alpha_composite(far, (ox, oy)); im.alpha_composite(up, (ax, ay)); im.alpha_composite(shield, (ox + 19, oy + 19))
    return scale2x(im), (tip[0] * 2, tip[1] * 2)

def press():
    """A printing press that says what it is from across the room: two rollers in a wooden frame, a crank, four inks along the top,
    and coming out of the rollers toward us a sheet of cards, three across and two down. Drawn at half size and doubled, like everything near."""
    w, h = 46, 46; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    WD, WL, WK = C('#a8824e'), C('#c8a070'), C('#6a4a30'); K = INK[:3]
    def box(x0, y0, x1, y1, fill, line=K): d.rectangle([x0, y0, x1, y1], fill=line); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=fill)
    for x0 in (2, 33):                                                 # the two sides of the frame, on feet
        box(x0, 6, x0 + 5, 42, WD); d.line([x0 + 1, 7, x0 + 1, 41], fill=WL); box(x0 - 2, 41, x0 + 7, 45, WK)
    box(1, 4, 39, 9, WD); d.line([2, 5, 38, 5], fill=WL)                # the top beam
    for i, col in enumerate(('#3aa0d8', '#d83a8a', '#f0d030', '#3a3040')):      # four pots of ink in a row on it
        x = 6 + i * 8; box(x, 0, x + 5, 5, C(col)); d.point((x + 1, 1), fill=(255, 255, 255))
    box(8, 20, 32, 42, C('#fbf3dc')); d.line([9, 30, 31, 30], fill=C('#e9dfc4'))      # the sheet, out from between the rollers and down the front
    for (y, body_, hi, lo) in ((10, '#8a92a0', '#d0d8e4', '#5a6270'), (15, '#4a4654', '#8a8698', '#2e2a36')):      # the rollers, one on the other: steel above, inked below
        box(6, y, 34, y + 6, C(body_)); d.line([7, y + 1, 33, y + 1], fill=C(hi)); d.line([7, y + 4, 33, y + 5], fill=C(lo)); d.line([7, y + 5, 33, y + 5], fill=C(lo))
    for r in range(2):
        for c in range(3):
            col = ('#e8b230', '#5a8ae8', '#e85a6a', '#6ac86a', '#b07af0', '#f08a3a')[r * 3 + c]; x = 10 + c * 7; y = 23 + r * 9
            d.rectangle([x, y, x + 5, y + 7], fill=K); d.rectangle([x + 1, y + 1, x + 4, y + 4], fill=C(col)); d.rectangle([x + 1, y + 5, x + 4, y + 6], fill=C('#fffaf0')); d.point((x + 1, y + 1), fill=(255, 255, 255))
    box(6, 41, 34, 44, WK)                                             # the bed the sheet comes down on to
    cx, cy = 41, 16                                                    # the crank on the side, on the rollers' axle
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=K); d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=C('#e8b230')); d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=K); d.line([cx, cy, cx + 3, cy - 4], fill=K); box(cx + 2, cy - 7, cx + 4, cy - 3, C('#c0392b'))
    return scale2x(im)

def goblin(key, pose, t, flip=False, scale=2.0):
    im = GG.frame(GG.G[key][2], 0, pose, t, 96, scale, (48.0, 91.0)); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def hd(name, frame=0, row=0, flip=False):
    """A creature from the detailed sheets (128 px frames), at half size."""
    im = Image.open(f'{A}/creatures_hd/{name}.png').convert('RGBA').crop((frame * 128, row * 128, frame * 128 + 128, row * 128 + 128)).resize((64, 64), Image.NEAREST)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def trim(im):
    bb = im.getbbox(); return im.crop(bb) if bb else im

# ------------------------------------------------------------------ the picture
def build():
    a = np.zeros((H, W, 3), np.uint8)
    # sky: lavender down to peach and cream, in dithered bands
    sky = ['#5b5aa6', '#7468b4', '#9479bd', '#b98cc0', '#dba0b8', '#f2b6a4', '#fbcf9c', '#ffe6b4']
    lim = [0, 34, 66, 96, 124, 150, 176, 204, 400]
    for y in range(H):
        i = max(j for j in range(len(sky)) if y >= lim[j]); a[y, :] = C(sky[i])
        if i + 1 < len(sky) and lim[i + 1] - y <= 4:
            for x in range(W):
                if ((x + y) % 2 == 0 and lim[i + 1] - y <= 2) or (x + y * 3) % 4 == 0: a[y, x] = C(sky[i + 1])
    yy, xx = np.mgrid[0:H, 0:W]
    sun = np.hypot(xx - 196, yy - 208)                                 # the sun, low behind where the hero stands, with a soft ring round it
    a[sun < 46] = (a[sun < 46] * .55 + np.array(C('#fff2c8')) * .45).astype(np.uint8); a[sun < 30] = C('#fff6d6'); a[(sun >= 30) & (sun < 33)] = C('#ffe9b0')
    def cloud(cx, cy, rw, top='#fff1e0', bot='#f0bcc0'):
        for i in range(7):
            ex = cx + (i - 3) * rw * .26; ey = cy + ((i * 5) % 4) - 2 - (4 if i in (2, 3, 4) else 0); erx = rw * .26; ery = 6 + (i * 3) % 5 + (3 if i in (2, 3, 4) else 0)
            m = ((xx - ex) / erx) ** 2 + ((yy - ey) / ery) ** 2 <= 1
            a[m & (yy <= ey + 2)] = C(top); a[m & (yy > ey + 2)] = C(bot)
        a[(np.abs(xx - cx) < rw * .9) & (yy >= cy + 6) & (yy < cy + 9) & (((xx - cx) / (rw * .9)) ** 2 < 1)] = C(bot)
    cloud(40, 96, 50); cloud(560, 60, 50, '#efe0f4', '#cdb0dc'); cloud(446, 170, 38, '#fff0d8', '#f6cfae')
    def ridge(base, amp, seed, col, rim, period, phase):
        """A line of soft round hills: two slow waves and a little unevenness, never a peak."""
        n = tnoise(256, 9, seed)[0]
        for x in range(W):
            h = base - amp * (.5 + .5 * math.sin(x / period + phase)) - amp * .35 * (.5 + .5 * math.sin(x / (period * .43) + phase * 2.1)) - n[x * 256 // W] * 3
            h = int(h); a[h:, x] = C(col); a[h:h + 2, x] = C(rim)
    ridge(226, 40, 3, '#a79bd0', '#c4b6e2', 46.0, 0.6); ridge(244, 30, 9, '#7fa9b8', '#a3c8cc', 62.0, 2.2); ridge(262, 22, 14, '#6fb488', '#98d2a0', 88.0, 4.0)
    img = Image.fromarray(a, 'RGB').convert('RGBA'); ga = np.array(img)
    # the meadow in front: the game's own grass, a little higher at both ends so the two scenes stand on rises
    gr = np.array(Image.open(f'{A}/world/ground.png').convert('RGBA').crop((4 * 128, 0, 5 * 128, 128)))[:, :, :3]
    n = tnoise(256, 5, 31)[0]; top = []
    for x in range(W):
        rise = 20 * max(0.0, 1 - x / 230.0) ** 1.3 + 24 * max(0.0, (x - 390) / 250.0) ** 1.1
        h = int(288 - n[x * 256 // W] * 6 - rise); top.append(h)
        g = gr[np.arange(h, H) % 128, x % 128].astype(float) * np.array([1.10, 1.14, .92]) + np.array([10, 18, 0])      # the same grass, in evening light
        ga[h:, x, :3] = np.clip(g, 0, 255).astype(np.uint8)
        ga[h:h + 2, x, :3] = C('#c2ec86'); ga[h + 2, x, :3] = C('#62a44c')
    img = Image.fromarray(ga, 'RGBA'); d = ImageDraw.Draw(img)
    def put(im, x, by): img.alpha_composite(im, (int(round(x - im.width / 2)), int(round(by - im.height))))
    def glow(cx, cy, r, col, k=.5):
        g = np.array(img).astype(float); dd = np.hypot(xx - cx, yy - cy); m = np.clip(1 - dd / r, 0, 1) ** 2 * k
        g[:, :, :3] = g[:, :, :3] * (1 - m[..., None]) + np.array(col) * m[..., None]; return Image.fromarray(g.astype(np.uint8), 'RGBA')

    # a worn path from the bottom of the picture up to the shop door
    path = ImageDraw.Draw(img)
    for i in range(44):
        t = i / 43.0; x = 318 + 214 * t ** 1.25; y = 364 - 46 * t; r = 28 - 17 * t
        path.ellipse([x - r * 1.5, y - r * .42, x + r * 1.5, y + r * .42], fill=C('#e2c088') + (255,))
    for i in range(70):
        t = (i * 37 % 70) / 69.0; x = 318 + 214 * t ** 1.25 + ((i * 53) % 44 - 22) * (1 - t * .5); y = 364 - 46 * t + ((i * 29) % 9 - 4)
        if y < 358: path.point((x, y), fill=C('#c8a068') + (255,)); path.point((x + 1, y), fill=C('#f0d8a4') + (255,))

    # far off and small: the blimp on its way out
    put(Image.open(f'{A}/ui/blimp.png').convert('RGBA'), 600, 112)

    # ---------------------------------------------------------------- right: home, and the press in front of it
    shop = Bd('shop_3', True); sx, sy = 622, 318; put(shop, sx, sy)
    img = glow(sx - 14, sy - 46, 76, C('#ffd98a'), .30); d = ImageDraw.Draw(img)
    for i, (dx, dy, r) in enumerate(((0, 0, 4), (5, -8, 5), (13, -15, 6), (23, -20, 7))):      # smoke from the chimney: someone has the stove on
        cx, cy = sx - 4 + dx, sy - 172 + dy; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C('#fff4e6')); d.ellipse([cx - r + 2, cy - r + 3, cx + r, cy + r], fill=C('#f2dccc')); d.ellipse([cx - r + 1, cy - r + 1, cx + r - 2, cy + r - 3], fill=C('#fff4e6'))
    awn = scale2x(Image.open(f'{A}/world/storefront_awning.png').convert('RGBA')); put(awn, sx + 8, sy - 66)
    put(press(), 458, 350)

    # ---------------------------------------------------------------- left: the hero, sword up against the sun, and what is out there
    peek = goblin('foe_goblin', 'idle', 0); put(trim(peek), 55, 314)          # one goblin, peeking at the hero from behind the tree: only its face and cudgel show past the trunk
    put(P('tree_oak0', True), 40, 318); put(P('bush_green', True), 6, 344)
    hero, tip = game_hero(); put(hero, 150, 352); tx = 150 - hero.width // 2 + tip[0] + 1; ty = 352 - hero.height + tip[1] - 3; d = ImageDraw.Draw(img)
    d.line([tx - 4, ty, tx + 4, ty], fill=C('#fff8d8')); d.line([tx, ty - 4, tx, ty + 4], fill=C('#fff8d8')); d.point((tx, ty), fill=(255, 255, 255))      # one glint at the point of the sword
    put(trim(hd('dew_slime')), 208, 354)
    for (nm, x, y) in (('flower_r', 262, 354), ('flower_y', 316, 358), ('flower_w', 372, 352), ('flower_y', 96, 358), ('grass', 290, 346)): put(P(nm), x, y)
    return img.convert('RGB')

if __name__ == '__main__':
    out = build(); out.save(f'{A}/ui/title_bg.png')
    pv = out.resize((1280, 720), Image.NEAREST).convert('RGBA'); lg = Image.open(f'{A}/ui/logo.png').convert('RGBA')
    pv.alpha_composite(lg.resize((lg.width * 2, lg.height * 2), Image.NEAREST), (240, 28))
    plate = Image.new('RGBA', (376, 340), (30, 24, 40, 235)); pv.alpha_composite(plate, (452, 260))
    pv.convert('RGB').save('/tmp/title_bg_preview.png'); print('title_bg.png', out.size)
