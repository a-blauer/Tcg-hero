"""1.18.0: what stands in the small hand-made places of the open country (src/scenes.gd, data/scenes/<zone>.json) of five zones: Greenmeadow, Thornwood,
Emberleaf Vale, the Saltwind Coast and Sporehollow. The pieces themselves are in art280_wilds_meadow.py, _forest, _autumn, _coast and _fungal; this
script has what they share and puts them in the game:
  - what stands (piece) goes into the rows BAND of assets/world/props.png, with its entry in data/props.json; what no longer fits there goes into a sheet
    of its own, assets/world/wilds_a.png (its entry then says "sheet": "world/wilds_a", which DB.prop_tex reads);
  - what lies flat on the ground (flat) and what moves (move) goes into that sheet too, with data/wilds_a.json (Scenes.art).
    python3 art280_wilds_a.py look [zone or names]     draws them to /tmp/wilds_a/look.png, three times their size, on their zone's ground
    python3 art280_wilds_a.py                          installs them all. Safe to run again: it clears its band first."""
import sys, json, math, random, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art171_trees as TR
from art92_cityin_vox import Vox, mid, shade, spec, RAMPS, P, load_json, PAL, outline, grow
from art101_rig import Canvas, R, shift, chaikin
BAND = (7170, 7870)
GROUND = {'meadow': ('grass_meadow', 3), 'forest': ('grass_forest', 3), 'autumn': ('grass_autumn', 3), 'coast': ('sand', 5), 'fungal': ('moss_fungal', 3)}
PIECES, FLATS, MOVES = {}, {}, {}
_zone = ['meadow']
def zone(z): _zone[0] = z


def piece(name, foot=(1, 1), light=None, at=None, far=None, legs=None, solid=True, sway=False, lies=False, sunk=False):
    """A thing that stands. foot: the tiles it covers (across, deep), an odd number across so that it stands in the middle of them; None: you walk through it. light: a kind of
    Lighting.KINDS; at: where in the picture it is; far: how far it falls. legs: an arch: only these tiles (across from the middle) are solid.
    lies: it lies on the ground, under everyone's feet; sunk: it is let into the ground: neither throws a shadow (Scenes.shadowless, fit)."""
    def deco(fn): PIECES[name] = dict(fn=fn, foot=foot, light=light, at=at, far=far, legs=legs, solid=solid and foot is not None, sway=sway, lies=lies, sunk=sunk, zone=_zone[0]); return fn
    return deco
def flat(name):
    def deco(fn): FLATS[name] = dict(fn=fn, zone=_zone[0]); return fn
    return deco
def move(name, t=0.14):
    """A picture that moves: fn gives its frames, all of one size. t: seconds a frame, or [[frame, seconds], ...]."""
    def deco(fn): MOVES[name] = dict(fn=fn, t=t, zone=_zone[0]); return fn
    return deco


# ==================================================================== colors
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def col(c, k=0):
    """'ramp:3' or ('ramp', 3) -> (r, g, b)."""
    r, i = c.split(':') if isinstance(c, str) else c; n = len(RAMPS[r]); v = RAMPS[r][max(0, min(n - 1, int(i) + k))]; return rgb(v) if isinstance(v, str) else tuple(int(q) for q in v)
def ca(c, k=0): return col(c, k) + (255,)
PALETTE = {tuple(int(q) for q in (rgb(v) if isinstance(v, str) else v)) for l in RAMPS.values() for v in l}
INK = 'ink:1'


# ==================================================================== a picture put together from parts
class Pic:
    def __init__(s, w, h, im=None): s.im = im.copy() if im is not None else Image.new('RGBA', (w, h)); s.w, s.h = s.im.size
    def put(s, im, x, y, flip=False):
        """Lays another picture on this one with its top left corner at x, y (parts outside are cut)."""
        im = im.im if isinstance(im, Pic) else im; x, y = int(round(x)), int(round(y))
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        c = im.crop((max(0, -x), max(0, -y), min(im.width, s.w - x), min(im.height, s.h - y)))
        if c.width > 0 and c.height > 0: s.im.alpha_composite(c, (max(0, x), max(0, y)))
        return s
    def under(s, im, x, y):
        """Lays a picture behind this one."""
        b = Pic(s.w, s.h); b.put(im, x, y); b.im.alpha_composite(s.im); s.im = b.im; return s
    def stand(s, im, x, foot, flip=False):
        """A picture standing with its lowest solid row on `foot` and its middle at x."""
        im = im.im if isinstance(im, Pic) else im; a = np.array(im)[..., 3] > 200; ys = np.nonzero(a.any(1))[0]; return s.put(im, x - im.width / 2, foot - ys.max(), flip)
    def px(s, pts, c, k=0):
        if s.im.readonly: s.im = s.im.copy()
        q = ca(c, k); p = s.im.load()
        for x, y in pts:
            x, y = int(math.floor(x)), int(math.floor(y))
            if 0 <= x < s.w and 0 <= y < s.h: p[x, y] = q
        return s
    def mask(s, m, c, k=0, over=False):
        """Colors the pixels of a mask. over: only those already painted."""
        a = np.array(s.im); m = m & (a[..., 3] > 0) if over else m; a[m] = ca(c, k); s.im = Image.fromarray(a); return s
    def box(s, x0, y0, x1, y1, c, k=0):
        if int(x1) > int(x0) and int(y1) > int(y0): ImageDraw.Draw(s.im).rectangle([int(x0), int(y0), int(x1) - 1, int(y1) - 1], fill=ca(c, k))
        return s
    def poly(s, pts, c, k=0): ImageDraw.Draw(s.im).polygon([(float(x), float(y)) for x, y in pts], fill=ca(c, k)); return s
    def line(s, pts, c, k=0, w=1):
        """A thin line without soft edges through some points."""
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for i in range(n + 1): t = i / n; out.append((round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)))
        if w > 1: out = [(x + i, y + j) for x, y in out for i in range(w) for j in range(w)]
        return s.px(out, c, k)
    def curve(s, pts, c, k=0, w=1): return s.line(chaikin(pts, 3, False), c, k, w)
    def grid(s): yy, xx = np.mgrid[0:s.h, 0:s.w]; return xx + .5, yy + .5
    def ell(s, cx, cy, rx, ry): x, y = s.grid(); return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
    def solid(s): return np.array(s.im)[..., 3] > 200
    def edge(s, c=INK, soft=False, lit=None):
        """One dark line round everything painted so far. lit: the color of the line where the light falls (above and at the left)."""
        a = np.array(s.im); o = a[..., 3] > 200; p = np.pad(o, 1); up, dn, lf, rt = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; ring = ~o & (up | dn | lf | rt); sun = ring & (dn | rt) & ~(up | lf)
        a[ring] = ca(c)
        if lit: a[sun] = ca(lit)
        s.im = Image.fromarray(a); return s
    def shade(s, cx, y, rx, ry=2.4):
        """The soft shade under something standing, as the other pieces have it: one alpha with a thinner rim, only where nothing is painted."""
        a = np.array(s.im); m = s.ell(cx, y, rx, ry); r = s.ell(cx, y, rx + 1.5, ry + 1); free = a[..., 3] == 0
        a[r & free] = col('shadow:0') + (46,); a[m & free] = col('shadow:0') + (92,); s.im = Image.fromarray(a); return s
    def trim(s, foot=True):
        """Cut to what is painted; the lowest row stays two under the foot, as the game stands a picture (h - 2)."""
        b = s.im.getbbox(); a = np.array(s.im)[..., 3] > 200; low = np.nonzero(a.any(1))[0].max(); h = low + 2 if foot else b[3]
        out = Image.new('RGBA', (b[2] - b[0], h - b[1])); c = s.im.crop((b[0], b[1], b[2], min(s.h, h))); out.paste(c, (0, 0)); s.im = out; s.w, s.h = out.size; return s
def asc(rows, pal, ring=None):
    """A small picture drawn by hand, a letter a pixel. '.' is nothing, '#' the dark line."""
    rows = [r for r in rows.strip('\n').split('\n')]; w = max(len(r) for r in rows); p = Pic(w + (2 if ring else 0), len(rows) + (2 if ring else 0)); o = 1 if ring else 0
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ': continue
            p.px([(x + o, y + o)], pal.get(ch, INK) if ch != '#' else pal.get('#', INK))
    return p.edge(ring) if ring else p
def beast(sid, frame=0, look=0, flip=False, crop=True):
    """A creature of the game as it stands on its sheet."""
    c = _beasts.setdefault('all', {q['id']: q for q in load_json('data/creatures.json')})[sid]; z = int(c['size']); im = Image.open(P('assets/creatures/%s.png' % sid)).convert('RGBA').crop((frame * z, look * z, frame * z + z, look * z + z))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = tame(im); return im.crop(im.getbbox()) if crop else im
_beasts = {}
_pal = np.array(sorted(PALETTE), float)
def tame(im):
    """Every solid pixel in the nearest color of the palette (a few of the creatures' are mixed)."""
    a = np.array(im); on = a[..., 3] > 127; a[~on] = 0; a[on, 3] = 255
    for c in np.unique(a[on][:, :3], axis=0):
        if tuple(int(v) for v in c) not in PALETTE: m = on & (a[..., :3] == c).all(-1); a[m, :3] = _pal[((_pal - c) ** 2 * (2, 4, 3)).sum(1).argmin()]
    return Image.fromarray(a)
def person(who, frame=17): im = Image.open(P('assets/actors/%s.png' % who)).convert('RGBA'); return im.crop((frame % 17 * 32, frame // 17 * 40, frame % 17 * 32 + 32, frame // 17 * 40 + 40))
def tree(w, h, balls, cols, bark, cx=None, tw=8, foot=None, top=None, seed=1, limbs=(), first=1, moss=None, size=3, extra=None, bias=0., lean=0, grain=.16):
    """A tree with its crown given ball by ball (x, y, rx, ry): the painter of the game's own trees (art171_trees.py)."""
    p = TR.Pic(w, h); foot = foot or h - 4; cx = cx if cx is not None else w / 2; b = TR.ramp(bark); c = TR.ramp(cols); top = top if top is not None else int(min(q[1] for q in balls) + 10) if balls else 8
    TR.trunk(p, cx, foot, top, tw, b, seed, roots=4, lean=lean, flare=1.3, moss=TR.ramp(moss) if moss else None)
    for l in limbs: TR.limb(p, *l, b, 1, seed)
    if balls: TR.crown(p, balls, c, seed, first, bias=bias, grain=grain)
    if extra: extra(p)
    p.outline({1: b[0], 2: c[0]}, {1: b[1], 2: c[min(first, 1)]}); return Pic(0, 0, Image.fromarray(p.a))
def leafy(p, balls, cols, seed=1, first=1, bias=0., grain=.16, rough=.17, line=True):
    """A clump of leaves on a picture, with its own dark line (over what is there already). line=False: only a shade under it."""
    q = TR.Pic(p.w, p.h); c = TR.ramp(cols); TR.crown(q, balls, c, seed, first, bias=bias, grain=grain, rough=rough)
    if line: q.outline({2: c[0]}, {2: c[min(first, 1)]}); return p.put(Image.fromarray(q.a), 0, 0)
    o = q.a[..., 3] > 0; low = np.zeros_like(o); low[1:] = o[:-1]; p.mask(low & ~o, (cols, 1), over=True); return p.put(Image.fromarray(q.a), 0, 0)
def grown(w, h, fn, outline=True):
    """Something round or living, painted by masks and ramps (art101_rig.Canvas): fn(c) paints on it."""
    c = Canvas(max(w, h)); fn(c); return Pic(0, 0, c.image(outline).crop((0, 0, w, h)))
def rr(name, a=0, b=None):
    """The steps a to b of a ramp, for the masks-and-ramps painter; 'ink' first gives the dark line."""
    n = len(RAMPS[name]); return R(['%s:%d' % (name, i) for i in range(a, n if b is None else b + 1)])
def turf(p, m, ramp='grass_meadow', lo=3, seed=1, n=26, flowers=('petal_white', 'petal_yellow', 'petal_violet'), keep=lambda x, y: True):
    """Grass over a painted shape: tufts lighter and darker than what they stand on, and a few flowers."""
    r = random.Random(seed); a = np.array(p.im); steps = {col((ramp, i)): i for i in range(len(RAMPS[ramp]))}; at = [(x, y) for y, x in zip(*np.nonzero(m)) if tuple(int(v) for v in a[y, x, :3]) in steps and keep(x, y)]; got = []
    for k in range(n * 12):
        if len(got) >= n or not at: break
        x, y = r.choice(at); i = steps[tuple(int(v) for v in a[y, x, :3])]
        if any(abs(x - u) + abs(y - v) * 1.5 < 7 for u, v in got) or not m[min(p.h - 1, y + 2), x] or not m[max(0, y - 2), x]: continue
        got.append((x, y))
        if flowers and k % 4 == 3: c = flowers[k // 4 % len(flowers)]; p.px([(x, y), (x + 1, y)], (c, 3)); p.px([(x, y - 1)], (c, 4)); p.px([(x + 1, y + 1)], (ramp, max(0, i - 2)))
        elif k % 4 == 0: p.px([(x - 1, y - 1), (x, y), (x + 1, y - 2), (x + 1, y - 1), (x + 3, y - 1), (x + 2, y)], (ramp, min(len(RAMPS[ramp]) - 1, i + 1))); p.px([(x, y + 1), (x + 1, y + 1), (x + 2, y + 1)], (ramp, max(0, i - 1)))
        else: p.px([(x, y), (x + 1, y), (x + 2, y), (x + 1, y + 1)], (ramp, max(0, i - 1)))
    return p
def spot(v, im, x, y, z):
    """Where the front of the cube x, y, z of a model is in its picture."""
    return x + 1, im.h - (v.D - y + z + 2)
def ladder(p, x0, y0, x1, y1, w=7, c='wood', gap=5):
    """A ladder from its foot x0, y0 up to x1, y1."""
    q = Pic(p.w, p.h); n = int(abs(y0 - y1)); 
    for i in range(n + 1):
        t = i / n; x = round(x0 + (x1 - x0) * t); y = y0 - i; q.px([(x, y), (x + 1, y)], (c, 4)); q.px([(x + w - 1, y), (x + w, y)], (c, 3)); q.px([(x + 1, y), (x + w, y)], (c, 2))
        if i % gap == gap - 2: q.box(x + 2, y, x + w - 1, y + 1, (c, 4)); q.box(x + 2, y + 1, x + w - 1, y + 2, (c, 2))
    return p.put(q.edge((c, 0)), 0, 0)


# ==================================================================== more solids for the small models
def slope(v, x0, x1, ya, za, yb, zb, thick, c, glow=False):
    """A sheet of roof that runs from the height za at ya to zb at yb, one even tone all over (its own slant decides its light)."""
    n = np.array([0., -(zb - za), (yb - ya)]); n = n / np.linalg.norm(n); n = n if n[2] > 0 else -n; X, Y, Z = v._grid(); t = (Y - ya) / (yb - ya); top = za + (zb - za) * t
    m = (X >= x0) & (X < x1) & (t >= 0) & (t <= 1) & (Z < top) & (Z >= top - thick); v._set(m, c, glow, tuple(np.full(X.shape, float(q)) for q in n)); return m
def slant(v, xa, za, xb, zb, y0, y1, thick, c):
    """The same, falling to one side (across x)."""
    n = np.array([-(zb - za), 0., (xb - xa)]); n = n / np.linalg.norm(n); n = n if n[2] > 0 else -n; X, Y, Z = v._grid(); t = (X - xa) / (xb - xa); top = za + (zb - za) * t
    m = (Y >= y0) & (Y < y1) & (t >= 0) & (t <= 1) & (Z < top) & (Z >= top - thick); v._set(m, c, False, tuple(np.full(X.shape, float(q)) for q in n)); return m
def gable(v, x0, y0, z0, x1, y1, h, wall, roof, over=1, k=None):
    """A small roof with its gable to the front: the front three-cornered wall, and the two slopes over it."""
    m = (x0 + x1) / 2; w = (x1 - x0) / 2
    for z in range(h):
        t = 1 - z / h; a, b = m - w * t, m + w * t; v.box(a, y0, z0 + z, b, y1, z0 + z + 1, wall)
    slant(v, x0 - over, z0 - over * h / w + 1, m, z0 + h + 1, y0 - 1, y1 + 1, 2.4, roof); slant(v, m, z0 + h + 1, x1 + over, z0 - over * h / w + 1, y0 - 1, y1 + 1, 2.4, shade(roof, -1))
def done(v, **k): return Pic(0, 0, v.render(**k)) if isinstance(v, Vox) else v


# ==================================================================== laying them down
def picture(d):
    im = d['fn'](); im = done(im); return im
def pack(items, width, y0, y1=10 ** 9):
    """items: [(name, w, h)]: the lowest place each fits in, tallest first (a skyline). What would reach past the row y1 is left out."""
    sky = [y0] * width; at = {}
    for n, w, h in sorted(items, key=lambda q: (-q[2], -q[1], q[0])):
        best = None
        for x in range(0, width - w + 1):
            y = max(sky[x:x + w + 1] or [y0])
            if best is None or y < best[0]: best = (y, x)
        y, x = best
        if y + h > y1: continue
        at[n] = (x, y)
        for i in range(x, min(width, x + w + 1)): sky[i] = y + h + 1
    return at, max(sky)
def strange(im):
    """Colors that are not the palette's (every solid pixel must be)."""
    a = np.array(im); q = a[a[..., 3] > 250][:, :3]; return sorted({tuple(int(v) for v in c) for c in np.unique(q, axis=0)} - PALETTE)
def look(want, path='/tmp/wilds_a/look.png', s=3, per=1500):
    every = [(n, d, 'piece') for n, d in PIECES.items()] + [(n, d, 'flat') for n, d in FLATS.items()] + [(n, d, 'move') for n, d in MOVES.items()]; every = [q for q in every if not want or q[1]['zone'] in want or any(q[0].startswith(w) for w in want)]; cells = []
    for n, d, kind in every:
        if kind == 'move': fr = [done(f) for f in d['fn']()]; im = Image.new('RGBA', (sum(f.w for f in fr) + len(fr) * 2, fr[0].h)); [im.paste(f.im, (i * (fr[0].w + 2), 0)) for i, f in enumerate(fr)]
        else: im = picture(d).im
        bad = strange(im); cells.append((n, im, d)); print('%-22s %3d x %3d  %s%s' % (n, im.width, im.height, kind, '  NOT THE PALETTE: %s' % bad[:3] if bad else ''))
    x = y = h = 0; at = []
    for n, im, d in cells:
        w = im.width * s + 10
        if x + w > per and x: x = 0; y += h + 16; h = 0
        at.append((x, y)); x += w; h = max(h, im.height * s)
    W = Image.new('RGB', (per, y + h + 16), col(GROUND[cells[0][2]['zone']])); dr = ImageDraw.Draw(W)
    for (n, im, d), (x, y) in zip(cells, at): t = im.resize((im.width * s, im.height * s), Image.NEAREST); W.paste(t, (x + 4, y + 12), t); dr.text((x + 4, y), n, fill=(255, 255, 255))
    W.save(path); print(path, W.size)
def install():
    props = load_json('data/props.json'); atlas = Image.open(P('assets/world/props.png')).convert('RGBA')
    for k in [k for k in props if k.startswith('wa_')]: del props[k]
    used = [k for k, m in props.items() if 'sheet' not in m and m['y'] < BAND[1] and m['y'] + m['h'] > BAND[0]]; assert not used, ('the band is taken', used[:3])
    if atlas.height < BAND[1]: big = Image.new('RGBA', (atlas.width, BAND[1]), (0, 0, 0, 0)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, BAND[1] - BAND[0])), (0, BAND[0])); ims = {n: picture(d).im for n, d in PIECES.items()}; at, low = pack([(n, i.width, i.height) for n, i in ims.items()], atlas.width, BAND[0], BAND[1]); over = [n for n in ims if n not in at]; own = {n: ims[n] for n in over}; info = {}
    for n, d in FLATS.items(): own[n] = picture(d).im; info[n] = {'n': 1}
    for n, d in MOVES.items():
        fr = [done(f).im for f in d['fn']()]; assert len({f.size for f in fr}) == 1, (n, 'frames of different sizes'); fw, fh = fr[0].size; cols = min(len(fr), 512 // fw); im = Image.new('RGBA', (cols * fw, -(-len(fr) // cols) * fh)); [im.paste(f, (i % cols * fw, i // cols * fh)) for i, f in enumerate(fr)]; own[n] = im; info[n] = {'n': len(fr), 't': d['t'], **({'cols': cols} if cols < len(fr) else {})}
    at2, low2 = pack([(n, i.width, i.height) for n, i in own.items()], 512, 0); W = Image.new('RGBA', (512, low2)); [W.paste(im, at2[n]) for n, im in own.items()]
    for n in info: info[n]['at'] = [at2[n][0], at2[n][1], own[n].width, own[n].height]
    for n, im in list(ims.items()) + list(own.items()): bad = strange(im); assert not bad, (n, 'has colors that are not the palette\'s', bad[:4])
    W.save(P('assets/world/wilds_a.png')); json.dump(info, open(P('data/wilds_a.json'), 'w'))
    for n, im in ims.items():
        d = PIECES[n]; x, y = at[n] if n in at else at2[n]; f = list(d['foot']) if d['foot'] else None
        if n in at: atlas.alpha_composite(im, (x, y))
        m = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'solid': 1 if d['solid'] else 0, 'harvest': None, 'hp': 0, 'sway': bool(d['sway']), 'glow': False, 'foot': f if d['solid'] and not d['legs'] else None, 'tw': f[0] if f else 1, 'th': f[1] if f else 1}
        if d['light']: m['light'] = d['light']; m['lx'], m['ly'] = d['at'] or (im.width // 2, im.height // 2)
        if d['far']: m['far'] = d['far']
        if d['legs']: m['legs'] = list(d['legs']); m['solid'] = 0
        if d['lies'] or d['sunk']: m['wild'] = {'lies': 1} if d['lies'] else {'sunk': 1}
        if n not in at: m['sheet'] = 'world/wilds_a'
        props[n] = m
    atlas.save(P('assets/world/props.png')); json.dump(props, open(P('data/props.json'), 'w')); print(len(ims), 'pieces, rows', BAND[0], 'to', low, 'of', BAND[1], '|', len(over), 'of them on the sheet of their own, with', len(info), 'flat and moving pictures:', W.size, over)
if __name__ == '__main__':
    sys.modules['art280_wilds_a'] = sys.modules['__main__']
    for z in ('meadow', 'forest', 'autumn', 'coast', 'fungal'):
        if os.path.exists(P('art_src/art280_wilds_%s.py' % z)): __import__('art280_wilds_%s' % z)
    if len(sys.argv) > 1 and sys.argv[1] == 'look': look(sys.argv[2:])
    else: install()
