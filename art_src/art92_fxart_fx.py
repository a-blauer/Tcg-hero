"""0.92.0 (fxart): the effect pictures in assets/fx, drawn again with the shared kit, in the palette, at the size each is shown.

Run from anywhere:  python3 art_src/art92_fxart_fx.py   (PREVIEW=/tmp/peek_fxart/sheets for the 4x sheets)

What it writes (only these files; nothing else in the project is touched, so it can be re-run on a merged tree):
  assets/fx/shadows.png    NEW: the contact shadow of things that move, drawn at each size (8x3 ... 64x16), side by side with a
                           2 px gap. FxDraw.shadow(width) picks the nearest; nothing stretches a blob any more (ART_GUIDE 5).
  assets/fx/shadow.png     the old 32 x 12 blob, in the guide's shadow colour and alpha with its half-alpha rim (the card table and
                           the look editor still draw it, at their own sizes: theirs to redraw).
  assets/fx/ring.png, slash.png, hit.png, dust.png, sparkle.png
                           the frames the world's quick effects were cut from. The game now draws these in code at the size and angle
                           each is shown (World.fx -> FxBurst); the sheets are kept, redrawn in the same style, for anything that still
                           asks for them.
  assets/fx/orb.png, needle.png, alert.png
                           small pieces: a lit ball (a shot with no look of its own), a cactus needle, the "!" over a startled creature.
  assets/fx/light.png, light2.png, light_soft.png
                           soft light shapes (halos, lamp spill). They are light, not pixel art: a smooth fall-off with no dither
                           (light2 was dithered, which showed as grain wherever it was laid over the world).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('PREVIEW', '/tmp/peek_fxart/sheets')
from art92_common import *          # noqa: E402,F401  (PAL, P, PREVIEW, the kit)
import numpy as np                  # noqa: E402
from PIL import Image               # noqa: E402

FX = P('assets/fx')
SHADOW_W = [8, 12, 16, 20, 24, 32, 40, 48, 64]
SHADOW_H = [3, 4, 5, 6, 7, 9, 11, 13, 16]
REPORTS = []


def col(r, s, a=255):
    c = PAL.col(r, s); return (c[0], c[1], c[2], a)


def blank(w, h):
    return np.zeros((h, w, 4), np.uint8)


def ell(w, h, cx, cy, rx, ry):
    return ellipse_mask(w, h, cx, cy, rx, ry)


def keep(name, img, kind='fx', parts=None):
    r = report(img, PAL, kind, name, parts=parts); REPORTS.append(r); print(report_line(r)); return img


# ---------------------------------------------------------------- contact shadows, one per size
def shadow_cell(w, h):
    """The guide's contact shadow: shadow step 0 at alpha 0.36 inside, half that on a one-pixel rim. No blur, no gradient."""
    a = blank(w, h); sc = PAL.col('shadow', 0)
    outer = ell(w, h, w / 2, h / 2, w / 2, h / 2)
    inner = ell(w, h, w / 2, h / 2, max(1.0, w / 2 - 1.6), max(0.6, h / 2 - 1.0)) if h >= 4 else ell(w, h, w / 2, h / 2, w / 2 - 1.5, 0.6)
    a[outer, :3] = sc; a[outer, 3] = int(255 * SHADOW_ALPHA * 0.5)
    a[inner, :3] = sc; a[inner, 3] = int(255 * SHADOW_ALPHA)
    return Image.fromarray(a, 'RGBA')


def shadows():
    W = sum(SHADOW_W) + 2 * (len(SHADOW_W) - 1); H = max(SHADOW_H)
    out = Image.new('RGBA', (W, H)); x = 0; cells = []
    for w, h in zip(SHADOW_W, SHADOW_H):
        c = shadow_cell(w, h); out.paste(c, (x, 0)); cells.append(('shadow %dx%d' % (w, h), c)); x += w + 2
    out.save(os.path.join(FX, 'shadows.png'))
    for nm, c in cells: keep(nm, c)
    big = shadow_cell(32, 12); big.save(os.path.join(FX, 'shadow.png')); keep('shadow 32x12', big)
    return cells + [('shadow.png', big)]


# ---------------------------------------------------------------- the legacy sheets (World.fx now draws these in code)
def unchecker(img):
    """Breaks every 2 x 2 checker (a b / b a) left where two shapes overlap: the odd corner takes its neighbours' colour."""
    a = np.array(img.convert('RGBA')); h, w = a.shape[:2]
    for _ in range(3):
        hit = False
        for y in range(h - 1):
            for x in range(w - 1):
                p, q, r, s = a[y, x], a[y, x + 1], a[y + 1, x], a[y + 1, x + 1]
                if p[3] and q[3] and r[3] and s[3] and (p == s).all() and (q == r).all() and not (p == q).all():
                    a[y, x + 1] = p; hit = True
        if not hit: break
    return Image.fromarray(a, 'RGBA')


def frames_sheet(fr):
    w, h = fr[0].size; out = Image.new('RGBA', (w * len(fr), h))
    for i, f in enumerate(fr): out.paste(f, (i * w, 0))
    return out


def ring_sheet():
    fr = []
    for f in range(5):
        t = f / 4.0; a = blank(32, 32); r = 5 + t * 10; th = [3, 3, 2, 2, 1][f]
        steps = [('foam', 2), ('foam', 1), ('foam', 0), ('ice', 3), ('ice', 2)]
        o = ell(32, 32, 16, 16, r, r); i = ell(32, 32, 16, 16, r - th, r - th)
        m = o & ~i; rr, ss = steps[f]; a[m] = col(rr, ss)
        if th >= 2:                                                       # the inner edge a step darker: a ring of light, not a hoop
            i2 = ell(32, 32, 16, 16, r - th + 1, r - th + 1); a[(i2 & ~i) & m] = col('ice', 3 if f < 2 else 2)
        fr.append(Image.fromarray(a, 'RGBA'))
    s = frames_sheet(fr); s.save(os.path.join(FX, 'ring.png')); keep('ring.png', s); return [('ring %d' % k, f) for k, f in enumerate(fr)]


def slash_sheet():
    """A sweep of the blade: a crescent that opens, then thins and trails off, in three tones (light leading edge)."""
    fr = []
    for f in range(5):
        t = f / 4.0; a = blank(64, 64)
        lead = -1.2 + t * 2.6; tail = lead - (1.55 - t * 0.95)
        yy, xx = np.mgrid[0:64, 0:64]; dx = xx + 0.5 - 8.0; dy = yy + 0.5 - 32.0; d = np.hypot(dx, dy); an = np.arctan2(dy, dx)
        u = np.clip((an - tail) / max(0.01, lead - tail), 0, 1)
        outer = 50.0; inner = outer - (2.0 + 12.0 * u * (1 - t * 0.75))
        m = (an > tail) & (an < lead) & (d > inner) & (d < outer) & (d > 14)
        v = np.clip((d - inner) / np.maximum(0.01, outer - inner), 0, 1)
        a[m & (v <= 0.34)] = col('ice', 2)
        a[m & (v > 0.34)] = col('foam', 0)
        a[m & (v > 0.62) & (u > 0.3)] = col('foam', 2)
        fr.append(remove_orphans(Image.fromarray(a, 'RGBA')))
    s = frames_sheet(fr); s.save(os.path.join(FX, 'slash.png')); keep('slash.png', s); return [('slash %d' % k, f) for k, f in enumerate(fr)]


def hit_sheet():
    """A blow landing: a white flash, then eight rays thrown out from it, then the rays broken into sparks."""
    fr = []
    for f in range(4):
        a = blank(24, 24); c = 12.0
        if f == 0:
            a[ell(24, 24, c, c, 6, 6)] = col('magic_gold', 3); a[ell(24, 24, c, c, 4.5, 4.5)] = col('foam', 2)
        else:
            img = Image.fromarray(a, 'RGBA').copy(); px_ = img.load()
            r0 = [0, 3, 6, 8][f]; r1 = [0, 9, 11, 11][f]
            for k in range(8):
                ang = k * math.pi / 4; L = r1 if k % 2 == 0 else r1 - 3
                for (x, y) in line_pts(c - 0.5 + math.cos(ang) * r0, c - 0.5 + math.sin(ang) * r0, c - 0.5 + math.cos(ang) * L, c - 0.5 + math.sin(ang) * L):
                    if 0 <= x < 24 and 0 <= y < 24: px_[x, y] = col('foam', 2) if f == 1 else col('magic_gold', 3)
            if f == 1:
                for (x, y) in ((11, 11), (12, 11), (11, 12), (12, 12)): px_[x, y] = col('foam', 2)
            if f == 3:                                               # only the tips are left: sparks
                a2 = np.array(img); d = np.hypot(np.mgrid[0:24, 0:24][1] + 0.5 - c, np.mgrid[0:24, 0:24][0] + 0.5 - c); a2[d < 8.5] = 0; img = Image.fromarray(a2, 'RGBA')
            fr.append(img); continue
        fr.append(Image.fromarray(a, 'RGBA'))
    s = frames_sheet(fr); s.save(os.path.join(FX, 'hit.png')); keep('hit.png', s); return [('hit %d' % k, f) for k, f in enumerate(fr)]


def dust_sheet():
    """A puff of dust kicked up: round puffs, lit on top, that spread, rise a little and shrink away. Two tones and a darker foot."""
    fr = []
    for f in range(4):
        t = f / 3.0; a = blank(16, 16)
        for i in range(5):
            ang = i * 1.26 + 0.3; r = 2 + t * 4.5; cx = 8 + math.cos(ang) * r; cy = 9.5 + math.sin(ang) * r * 0.6 - t * 2
            rr = 2.6 * (1 - t * 0.72) + 0.4
            m = ell(16, 16, cx, cy, rr, rr * 0.9); a[m] = col('sand', 4)
            a[ell(16, 16, cx - 0.5, cy - 0.6, rr * 0.75, rr * 0.6) & m] = col('sand', 6)
        img = unchecker(remove_orphans(Image.fromarray(a, 'RGBA'))); fr.append(img)
    s = frames_sheet(fr); s.save(os.path.join(FX, 'dust.png')); keep('dust.png', s); return [('dust %d' % k, f) for k, f in enumerate(fr)]


def sparkle_sheet():
    a = blank(21, 7); W = col('foam', 2); L = col('magic_gold', 4); D = col('magic_gold', 3)      # a glint opening: a small plus, a longer one, a star
    for (x, y) in ((3, 3), (2, 3), (4, 3), (3, 2), (3, 4)): a[y, x] = L
    for (x, y) in ((10, 3), (9, 3), (11, 3), (10, 2), (10, 4), (8, 3), (12, 3), (10, 1), (10, 5)): a[y, x] = L
    for (x, y) in ((17, 0), (17, 1), (17, 5), (17, 6), (14, 3), (15, 3), (19, 3), (20, 3)): a[y, x] = D
    a[2:5, 16:19] = W
    img = Image.fromarray(a, 'RGBA'); img.save(os.path.join(FX, 'sparkle.png')); keep('sparkle.png', img); return [('sparkle', img)]


def small_bits():
    out = []
    c = Canvas(12, 12, PAL); m = c.material('neutral')                  # a lit ball, pale so a colour laid over it reads true
    c.sphere(c.ellipse(6, 6, 4.5, 4.5), m, 6, 6, 4.5, 4.5, amb=0.45)
    img = c.render(steps={m: ([0.35, 0.62, 0.85], 4)}); img = outline(img, PAL); img = keep('orb.png', img, 'small'); img.save(os.path.join(FX, 'orb.png')); out.append(('orb', img))
    a = blank(10, 3); a[1, 0:3] = col('wood_light', 1); a[1, 3:9] = col('straw', 3); a[0, 4:8] = col('straw', 4); a[2, 4:8] = col('straw', 1); a[1, 9] = col('straw', 4)
    img = Image.fromarray(a, 'RGBA'); img.save(os.path.join(FX, 'needle.png')); keep('needle.png', img, 'fx'); out.append(('needle', img))
    a = blank(6, 12); I = col('ink', 1); G1 = col('magic_gold', 2); G2 = col('magic_gold', 3)       # "!": a gold bar and a dot, inked
    a[0:8, 1:5] = I; a[1:7, 2:4] = G2; a[5:7, 2:4] = G1; a[8:12, 1:5] = I; a[9:11, 2:4] = G2
    img = Image.fromarray(a, 'RGBA'); img.save(os.path.join(FX, 'alert.png')); keep('alert.png', img, 'small', parts=2); out.append(('alert', img))
    return out


def lights():
    """Soft light shapes: white, with how bright in the alpha. Smooth, no dither, the same fall-off the light map uses."""
    stops = [(0.0, 1.0), (0.18, 0.92), (0.42, 0.62), (0.68, 0.26), (0.86, 0.07), (1.0, 0.0)]
    def falloff(n, stops):
        yy, xx = np.mgrid[0:n, 0:n]; d = np.hypot(xx + 0.5 - n / 2, yy + 0.5 - n / 2) / (n / 2)
        a = np.interp(d, [s[0] for s in stops], [s[1] for s in stops]); a[d >= 1] = 0
        out = np.zeros((n, n, 4), np.uint8); out[..., :3] = 255; out[..., 3] = np.round(a * 255).astype(np.uint8); return Image.fromarray(out, 'RGBA')
    l2 = falloff(128, stops); l2.save(os.path.join(FX, 'light2.png'))
    ls = falloff(256, [(0.0, 1.0), (0.12, 0.8), (0.35, 0.32), (0.65, 0.08), (1.0, 0.0)]); ls.save(os.path.join(FX, 'light_soft.png'))
    yy, xx = np.mgrid[0:64, 0:64]; d = np.hypot(xx + 0.5 - 32, yy + 0.5 - 32) / 32                  # the stepped glow: four clean bands
    lv = np.where(d > 1, 0, np.where(d > 0.75, 50, np.where(d > 0.5, 100, np.where(d > 0.25, 160, 220))))
    l1 = np.zeros((64, 64, 4), np.uint8); l1[..., :3] = 255; l1[..., 3] = lv; l1 = Image.fromarray(l1, 'RGBA'); l1.save(os.path.join(FX, 'light.png'))
    return [('light2', l2), ('light', l1)]


def before(name):
    """The picture as it was (from the untouched copy), for the before | after sheet."""
    base = os.environ.get('BEFORE', '/tmp/before_fxart')
    p = os.path.join(base, 'assets/fx', name)
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None


def check_dump(d):
    """The pictures the game draws once at run time and keeps (the peek mode fxart --what=dump saves them): the hero's fireball, hook,
    knife and bolt at four of their 32 angles, the storm totem, every frame of every enemy shot, a light pool. report() on each, and a
    4x sheet. Light (the fireball, the pool) has no outline by design: kind fx. The solid things are outlined: kind small/sprite."""
    import glob
    items = []; bad = 0
    for f in sorted(glob.glob(os.path.join(d, '*.png'))):
        n = os.path.basename(f)[:-4]; img = Image.open(f).convert('RGBA'); a = np.array(img); px = int((a[..., 3] > 0).sum())
        glow = n.startswith('fireball') or n.startswith('pool') or any(n.startswith('shot_' + k + '_') for k in ('spark', 'gust', 'sonic', 'flame', 'candle', 'fireball', 'wisp', 'spirit', 'glint', 'beam', 'bubble', 'web', 'snowflake', 'crystal', 'dust', 'spores', 'glowspores', 'moldspores'))
        kind = 'fx' if glow else ('small' if px <= 400 else 'sprite')
        parts = None if (glow or n.startswith('shot_')) else 1
        r = report(img, PAL, kind, n, parts=parts); REPORTS.append(r); print(report_line(r)); bad += 0 if r['pass'] else 1
        items.append((n, img))
    for k in range(0, len(items), 48):
        sheet(items[k:k + 48], os.path.join(PREVIEW, 'fxart_runtime_%d.png' % (k // 48)), scale=4, bg=PAL.col('grass_meadow', 4), title='drawn at run time, 4x on meadow grass')
    print('fxart runtime pictures: %d, %d fail' % (len(items), bad))


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == '--check-dump':
    check_dump(sys.argv[2]); sys.exit(0)

if __name__ == '__main__':
    os.makedirs(FX, exist_ok=True)
    items = []
    items += shadows(); items += ring_sheet(); items += slash_sheet(); items += hit_sheet(); items += dust_sheet(); items += sparkle_sheet(); items += small_bits(); items += lights()
    bg = PAL.col('grass_meadow', 4)
    sheet([(n, i) for n, i in items if not n.startswith('light')], os.path.join(PREVIEW, 'fxart_fx_new.png'), scale=4, bg=bg, title='assets/fx after (0.92 fxart)')
    pairs = []
    for nm in ['shadow.png', 'ring.png', 'slash.png', 'hit.png', 'dust.png', 'sparkle.png', 'orb.png', 'needle.png', 'alert.png']:
        b = before(nm); a = Image.open(os.path.join(FX, nm)).convert('RGBA')
        if b is not None: pairs.append(('before ' + nm, b))
        pairs.append(('after ' + nm, a))
    sheet(pairs, os.path.join(PREVIEW, 'fxart_fx_before_after.png'), scale=4, cols=2, bg=bg, title='assets/fx: before | after, 4x on meadow grass')
    bad = [r for r in REPORTS if not r['pass']]
    print('fxart fx: %d pictures, %d pass, %d fail' % (len(REPORTS), len(REPORTS) - len(bad), len(bad)))
