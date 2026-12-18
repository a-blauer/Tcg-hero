# 0.92.0 (ambient): the small living things of the world, drawn for src/ambient.gd: butterflies, bees, dragonflies, songbirds, pigeons,
# gulls and crows, a jumping fish and its ripples, falling leaves and petals, and puffs of smoke and steam. Each is a strip of frames
# (one cell after another, left to right) laid in the "life" band of assets/world/props.png (y 4400 on; the atlas grows to hold it), with
# an entry in data/props.json keyed life_<name>: x, y, w (the whole strip), h, and "frames". Nothing else in either file is touched.
# Every sprite is drawn pixel by pixel in palette colours at the size it is shown (one art pixel is one screen pixel); birds and insects
# face right (the game flips them); the bird strips are: stand, peck, hop, wings up, wings level, wings down.
# Run from art_src:   python3 art92_ambient_life.py        (4x sheets go to PREVIEW, default /tmp/peek_ambient/sheets)
import os, sys
os.environ.setdefault('PREVIEW', '/tmp/peek_ambient/sheets')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_common import *                       # noqa: E402,F401
from PIL import Image                            # noqa: E402

BAND = 4400                                      # PLAN.md: props.png's "life" band starts here


def grid(rows, legend):
    """A sprite from a picture in characters: each is a palette colour from `legend` ({'r': ('petal_red', 3)}), '.' is empty."""
    h = len(rows); w = len(rows[0].split()); im = Image.new('RGBA', (w, h)); a = im.load()
    for y, row in enumerate(rows):
        cells = row.split(); assert len(cells) == w, (row, w)
        for x, ch in enumerate(cells):
            if ch != '.': a[x, y] = tuple(PAL.col(*legend[ch])) + (255,)
    return im


def strip(frames):
    """Frames of one size, side by side."""
    w, h = frames[0].size; out = Image.new('RGBA', (w * len(frames), h))
    for i, f in enumerate(frames):
        assert f.size == (w, h); out.alpha_composite(f, (i * w, 0))
    return out


# ------------------------------------------------------------------ insects
BFLY = {                                         # the wing colours of each butterfly: (ramp, outline step, wing step, light step)
    'white': ('petal_white', 0, 2, 4), 'yellow': ('petal_yellow', 0, 2, 4), 'orange': ('leaf_autumn', 1, 3, 5), 'blue': ('petal_blue', 0, 2, 4)}
def butterfly(kind):
    """A butterfly seen from above as it flutters: wings spread, half raised, folded up (the body is a dark line down the middle).
    0.92.1: drawn bigger (9 x 6, fore and hind wings), it was a speck at 7 x 5."""
    r, so, sw, sl = BFLY[kind]
    lg = {'o': (r, so), 'W': (r, sl), 'w': (r, sw), 'k': ('ink', 1)}
    spread = [". o o . . . o o .",
              "o W W o k o W W o",
              "o W w w k w w W o",
              ". o w w k w w o .",
              ". o W o k o W o .",
              ". . o . . . o . ."]
    half = [". . . . . . . . .",
            ". . o o . o o . .",
            ". o W W k W W o .",
            ". o w w k w w o .",
            ". . o W k W o . .",
            ". . . o . o . . ."]
    shut = [". . . . . . . . .",
            ". . . . o . . . .",
            ". . . o W o . . .",
            ". . . o w o . . .",
            ". . . o w o . . .",
            ". . . . k . . . ."]
    return [grid(f, lg) for f in (spread, half, shut)]


def bee():
    """A bumblebee from above: a round yellow body with a dark band, and wings that beat (up, then a blur). 0.92.1: 7 x 5 (was 5 x 4)."""
    lg = {'o': ('ink', 1), 'Y': ('petal_yellow', 3), 'y': ('petal_yellow', 2), 'w': ('foam', 0)}
    up = [". w . . . w .",
          ". . w . w . .",
          ". o o o o o .",
          "o Y y o Y y o",
          ". o o o o o ."]
    dn = [". . . . . . .",
          "w w . . . w w",
          ". o o o o o .",
          "o Y y o Y y o",
          ". o o o o o ."]
    return [grid(up, lg), grid(dn, lg)]


DFLY = {'blue': ('crystal_blue', 0, 2, 3), 'red': ('leaf_red', 0, 2, 3)}
def dragonfly(kind):
    """A dragonfly from above, flying right: a long thin body, a round head, two pairs of pale wings (spread, then swept in a blur)."""
    r, so, sb, sl = DFLY[kind]
    lg = {'o': (r, so), 'B': (r, sl), 'b': (r, sb), 'H': ('ink', 1), 'w': ('ice', 2), 'v': ('ice', 1)}
    a = [". . . . . w . w . . .",
         ". . . . . . w w . . .",
         "o b b b b b B B H o .",
         ". . . . . . w w . . .",
         ". . . . . w . w . . ."]
    b = [". . . . . . . . . . .",
         ". . . . . v w v . . .",
         "o b b b b b B B H o .",
         ". . . . . v w v . . .",
         ". . . . . . . . . . ."]
    return [grid(a, lg), grid(b, lg)]


# ------------------------------------------------------------------ birds (side on, facing right)
# o outline, H head, h head shade, e eye, k beak, B back, b back shade, W wing bar, w wing, c breast, d breast shade, T tail, l legs
SMALL_BIRD = {      # 9 x 7: a sparrow-sized bird
    'stand': [". . . . . . . . .",
              ". . . . . o o . .",
              ". . . . o H H o .",
              ". o o o B h e H k",
              "o T w W B b c c o",
              ". o o w w c d o .",
              ". . . . l . l . ."],
    'peck':  [". . . . . . . . .",
              ". . . . . . . . .",
              ". o o o o o o . .",
              "o T w W B b H o .",
              ". o w w b c h e o",
              ". . o o c d o o k",
              ". . . . l . l . ."],
    'hop':   [". . . . . o o . .",
              ". . . . o H H o .",
              ". o o o B h e H k",
              "o T w W B b c c o",
              ". o o w w c d o .",
              ". . . . l l . . .",
              ". . . . . . . . ."],
    'up':    [". . o W o . . . .",
              ". . o w W o o o .",
              ". . o w B o H H o",
              ". o o B B h e H k",
              "o T b b b c c o .",
              ". o o o d d o . .",
              ". . . . . . . . ."],
    'level': [". . . . . . . . .",
              ". . . . . o o o .",
              ". o o o o o H H o",
              "o T w W W h e H k",
              ". o o w b c c o .",
              ". . . o d d o . .",
              ". . . . . . . . ."],
    'down':  [". . . . . . . . .",
              ". . . . . o o o .",
              ". o o o o o H H o",
              "o T B b b h e H k",
              ". o o w W c c o .",
              ". . . o w W o . .",
              ". . . . o o . . ."],
}
BIG_BIRD = {        # 13 x 9: a gull or a crow
    'stand': [". . . . . . . . . . . . .",
              ". . . . . . . . . o o . .",
              ". . . . . . . . o H H o .",
              ". . . . . . . . o H e H k",
              ". o o o o o o o B h H o k",
              "o T T w w W W B B c c o .",
              ". o o w w w W b c c d o .",
              ". . . o o o o d d d o . .",
              ". . . . . . l . l . . . ."],
    'peck':  [". . . . . . . . . . . . .",
              ". . . . . . . . . . . . .",
              ". . . . . . . . . . . . .",
              ". o o o o o o o o o . . .",
              "o T T w w W W B B o o o .",
              ". o o w w w W b c H H H o",
              ". . . o o o b c c h e H k",
              ". . . . . o d d o o o o k",
              ". . . . . . l . l . . . ."],
    'hop':   [". . . . . . . . . o o . .",
              ". . . . . . . . o H H o .",
              ". . . . . . . . o H e H k",
              ". o o o o o o o B h H o k",
              "o T T w w W W B B c c o .",
              ". o o w w w W b c c d o .",
              ". . . o o o o d d d o . .",
              ". . . . . . . l l . . . .",
              ". . . . . . . . . . . . ."],
    'up':    [". . . . o o . . . . . . .",
              ". . . o W w o . . . . . .",
              ". . . o W w w o . . . . .",
              ". . . . o W w o . o o . .",
              ". o o o o W w B o H H o .",
              "o T T b b b B B h H e H k",
              ". o o o b b c c c c o o k",
              ". . . . o o d d d o . . .",
              ". . . . . . o o o . . . ."],
    'level': [". . . . . . . . . . . . .",
              ". . . . . . . . . . . . .",
              ". . . . . . . . . o o . .",
              ". o o o o o o o o H H o .",
              "o T T w w w W W B h e H k",
              ". o o o o o o b c c c o k",
              ". . . . . o d d d d o . .",
              ". . . . . . o o o o . . .",
              ". . . . . . . . . . . . ."],
    'down':  [". . . . . . . . . . . . .",
              ". . . . . . . . . . . . .",
              ". . . . . . . . . o o . .",
              ". o o o o o o o o H H o .",
              "o T T b b b B B h H e H k",
              ". o o o o w W c c c o o k",
              ". . . . o w W w d o . . .",
              ". . . . o W w o o . . . .",
              ". . . . . o o . . . . . ."],
}
BIRD_ORDER = ['stand', 'peck', 'hop', 'up', 'level', 'down']
BIRDS = {       # each bird's colours, part by part
    'sparrow': (SMALL_BIRD, {'o': ('bark', 0), 'H': ('hair_brown', 3), 'h': ('fur_cream', 2), 'e': ('ink', 0), 'k': ('bark', 0), 'B': ('bark', 3),
                             'b': ('bark', 2), 'W': ('fur_cream', 2), 'w': ('bark', 2), 'c': ('fur_cream', 2), 'd': ('fur_cream', 1), 'T': ('bark', 2), 'l': ('bark', 1)}),
    'pigeon':  (SMALL_BIRD, {'o': ('slate', 0), 'H': ('slate', 4), 'h': ('leaf_teal', 2), 'e': ('cloth_orange', 2), 'k': ('slate', 0), 'B': ('slate', 4),
                             'b': ('slate', 4), 'W': ('slate', 3), 'w': ('slate', 3), 'c': ('slate', 4), 'd': ('slate', 3), 'T': ('slate', 3), 'l': ('berry', 1)}),
    'gull':    (BIG_BIRD, {'o': ('slate', 1), 'H': ('cloth_white', 3), 'h': ('cloth_white', 2), 'e': ('ink', 0), 'k': ('petal_yellow', 2), 'B': ('cloth_white', 3),
                           'b': ('cloth_white', 2), 'W': ('slate', 4), 'w': ('slate', 3), 'c': ('cloth_white', 3), 'd': ('cloth_white', 2), 'T': ('ink', 2), 'l': ('petal_yellow', 1)}),
    'crow':    (BIG_BIRD, {'o': ('ink', 0), 'H': ('cloth_black', 3), 'h': ('cloth_black', 2), 'e': ('cloth_gray', 2), 'k': ('ink', 3), 'B': ('cloth_black', 3),
                           'b': ('cloth_black', 2), 'W': ('cloth_navy', 3), 'w': ('cloth_black', 2), 'c': ('cloth_black', 2), 'd': ('cloth_black', 1), 'T': ('ink', 2), 'l': ('ink', 2)}),
}
def bird(name):
    shape, lg = BIRDS[name]
    return [grid(shape[f], lg) for f in BIRD_ORDER]


# ------------------------------------------------------------------ water
def fish():
    """A small silver fish leaping, side on, facing right: on the way up, at the top of its arc, diving back in."""
    lg = {'o': ('slate', 0), 'S': ('silver', 4), 's': ('silver', 2), 'f': ('slate', 3), 'e': ('ink', 0)}
    rise = [". . . . . o .",
            ". . . . o S o",
            ". . . o s e o",
            ". o o s s o .",
            "o f o o o . .",
            ". o . . . . ."]
    top = [". . . . . . .",
           ". . . . . . .",
           ". o o o o o .",
           "o f s S S e o",
           ". o o s s o .",
           ". . . o o . ."]
    dive = [". o . . . . .",
            "o f o o o . .",
            ". o o s s o .",
            ". . . o s S o",
            ". . . . o e o",
            ". . . . . o ."]
    return [grid(f, lg) for f in (rise, top, dive)]


def ripples():
    """Rings spreading where something broke the water, seen from above at a slant (wider than deep): four sizes, then a faint last ring."""
    lg = {'F': ('foam', 1), 'f': ('foam', 0), 'w': ('water', 6)}
    r0 = [". . . . . . . . . . . . . . .",
          ". . . . . . . . . . . . . . .",
          ". . . . . . F F F . . . . . .",
          ". . . . . F . . . F . . . . .",
          ". . . . . . F F F . . . . . .",
          ". . . . . . . . . . . . . . .",
          ". . . . . . . . . . . . . . ."]
    r1 = [". . . . . . . . . . . . . . .",
          ". . . . . F F F F F . . . . .",
          ". . . . F . . . . . F . . . .",
          ". . . F . . . w . . . F . . .",
          ". . . . F . . . . . F . . . .",
          ". . . . . F F F F F . . . . .",
          ". . . . . . . . . . . . . . ."]
    r2 = [". . . . f f f f f f f . . . .",
          ". . f f . . . . . . . f f . .",
          ". f . . . . F F F . . . . f .",
          "f . . . . F . . . F . . . . f",
          ". f . . . . F F F . . . . f .",
          ". . f f . . . . . . . f f . .",
          ". . . . f f f f f f f . . . ."]
    r3 = [". . . . w w w w w w w . . . .",
          ". . w w . . . . . . . w w . .",
          ". w . . . . f f f . . . . w .",
          "w . . . . f . . . f . . . . w",
          ". w . . . . f f f . . . . w .",
          ". . w w . . . . . . . w w . .",
          ". . . . w w w w w w w . . . ."]
    return [grid(f, lg) for f in (r0, r1, r2, r3)]


def splash():
    """Drops thrown up where the fish went in: rising, then falling back."""
    lg = {'F': ('foam', 2), 'f': ('foam', 0)}
    a = [". . . . . . .",
         ". . . . . . .",
         ". F . F . F .",
         ". . f . f . .",
         ". . . f . . ."]
    b = [". F . . . F .",
         ". . . . . . .",
         "F . . . . . F",
         ". . . . . . .",
         ". . . . . . ."]
    return [grid(a, lg), grid(b, lg)]


# ------------------------------------------------------------------ what drifts down
LEAF = {'green': 'leaf', 'autumn': 'leaf_autumn', 'red': 'leaf_red', 'gold': 'leaf_gold'}
def leaf(kind):
    """A leaf tumbling as it falls, drawn at each turn (never rotated): flat, tipped, edge on, tipped the other way. The lightest steps of its
    ramp, so it shows against a dark canopy and the forest floor."""
    r = LEAF[kind]; n = len(PAL.ramp(r))
    dk = 1 if kind in ('autumn', 'red', 'gold') else n - 3                  # 0.92.1: the autumn leaves take a dark step on their shaded edge, so they read against the vale's orange ground
    lg = {'L': (r, n - 1), 'l': (r, n - 2), 'd': (r, dk), 's': ('bark', 2)}
    f = [". . . . .",
         ". L L l .",
         "s l l l d",
         ". . d d ."]
    t = [". . . L .",
         ". . L l .",
         ". l l d .",
         "s d . . ."]
    e = [". . . . .",
         ". . . . .",
         "s d l L L",
         ". . . . ."]
    t2 = ["s d . . .",
          ". l l d .",
          ". . L l .",
          ". . . L ."]
    return [grid(x, lg) for x in (f, t, e, t2)]


def petal():
    """A blossom petal drifting down: face on, then edge on."""
    lg = {'P': ('leaf_blossom', 5), 'p': ('leaf_blossom', 4)}
    return [grid([". .", "P p", ". ."], lg).crop((0, 0, 2, 3)), grid([". .", "p .", "P ."], lg)]


# ------------------------------------------------------------------ smoke and steam
def puffs(ramp, lit, mid, dark):
    """A puff of smoke at four sizes (it grows as it rises: drawn at each size, never scaled), lit from the top left."""
    def blob(d):
        # 0.92.1: a puff is two or three lobes, not a ball (a column of perfect balls read as beads), lit from the top left
        im = Image.new('RGBA', (9, 9)); a = im.load(); r = d / 2.0; c = 4.0
        lobes = [(0.0, 0.0, r)] if d <= 3 else [(-r * 0.28, r * 0.12, r * 0.78), (r * 0.30, -r * 0.18, r * 0.70)] + ([(r * 0.05, r * 0.42, r * 0.55)] if d >= 7 else [])
        for y in range(9):
            for x in range(9):
                inside = False; best = -9.0
                for (ox, oy, rr) in lobes:
                    dx = x + 0.5 - (c + 0.5 + ox); dy = y + 0.5 - (c + 0.5 + oy)
                    if dx * dx + dy * dy <= rr * rr + 0.3: inside = True; best = max(best, (-dx - dy) / max(1.0, rr))
                if inside:
                    st = lit if best > 0.55 else (mid if best > -0.6 else dark)
                    a[x, y] = tuple(PAL.col(ramp, st)) + (255,)
        return im
    return [blob(d) for d in (3, 5, 7, 9)]


# ------------------------------------------------------------------ the band
def all_strips():
    s = {}
    for k in BFLY: s['life_butterfly_' + k] = butterfly(k)
    s['life_bee'] = bee()
    for k in DFLY: s['life_dragonfly_' + k] = dragonfly(k)
    for k in BIRDS: s['life_' + k] = bird(k)
    s['life_fish'] = fish(); s['life_ripple'] = ripples(); s['life_splash'] = splash()
    for k in LEAF: s['life_leaf_' + k] = leaf(k)
    s['life_petal'] = petal()
    s['life_smoke'] = puffs('neutral', 7, 7, 6)
    s['life_steam'] = puffs('foam', 2, 2, 1)
    return s


def kind_of(name, im):
    if name.startswith('life_smoke') or name.startswith('life_steam') or name.startswith('life_ripple') or name.startswith('life_splash'): return 'fx'
    if name.startswith('life_leaf') or name.startswith('life_petal'): return 'fx'
    return 'small'


def main():
    strips = all_strips()
    props = load_json('data/props.json'); atlas = Image.open(P('assets/world/props.png')).convert('RGBA')
    names = sorted(strips, key=lambda n: (-strips[n][0].height, n))
    # pack: rows across the 512 px atlas, from the top of the band
    x = 0; y = BAND; rowh = 0; place = {}
    for n in names:
        fr = strips[n]; w = fr[0].width * len(fr); h = fr[0].height
        if x + w > atlas.width: x = 0; y += rowh + 1; rowh = 0
        place[n] = (x, y); x += w + 1; rowh = max(rowh, h)
    need = y + rowh + 1
    if atlas.height < need:                                        # the band lies past the bottom of the atlas: grow it, keeping everything else
        big = Image.new('RGBA', (atlas.width, need), (0, 0, 0, 0)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, atlas.height - BAND)), (0, BAND))     # this band is this task's alone: clear it, then lay it
    for k in [k for k in props if k.startswith('life_') and k not in strips]: del props[k]
    lines = []; looks = []
    for n in names:
        fr = strips[n]; im = strip(fr); px, py = place[n]
        atlas.alpha_composite(im, (px, py))
        props[n] = {'x': px, 'y': py, 'w': im.width, 'h': im.height, 'solid': 0, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': None, 'frames': len(fr)}
        for i, f in enumerate(fr):
            r = report(f, PAL, kind_of(n, f), '%s#%d' % (n, i), parts=None if kind_of(n, f) == 'fx' else 1)
            lines.append(report_line(r))
        looks.append((n, im))
    atlas.save(P('assets/world/props.png')); save_json('data/props.json', props)
    for ln in lines: print(ln)
    bg = PAL.col('grass_meadow', 4)
    sheet(looks, os.path.join(PREVIEW, 'ambient_life_8x.png'), scale=8, cols=3, bg=bg, title='life band, 8x, on the meadow')
    sheet(looks, os.path.join(PREVIEW, 'ambient_life_4x_water.png'), scale=4, cols=4, bg=PAL.col('water', 4), title='life band, 4x, on water')
    sheet(looks, os.path.join(PREVIEW, 'ambient_life_1x.png'), scale=1, cols=6, bg=bg, title='1x')
    print(len(names), 'strips; band rows', BAND, '-', need, '; atlas', atlas.size)


if __name__ == '__main__':
    main()
