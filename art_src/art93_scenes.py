# 0.92.2: backdrops for the new card pictures, one builder for every biome and every form's hour.
# A scene is a few flat planes (sky, far, middle, ground) with atmospheric steps; far things paler, near things darker, so the
# creature in front reads first. Epic forms get their element's glow behind the creature; Gilded a gold sunburst.
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403

# the hour a form is painted at, by its kind
def mood_of(f):
    k = kind_of(f.get('name'))
    if k in ('base',): return 'base', k
    if k == 'wild': return 'wild', k
    if k == 'pale': return 'pale', k
    if k == 'dusk': return 'dusk', k
    if k == 'gilded': return 'gilded', k
    return 'night', k                                                      # the element forms: night, lit by their element


SKY = {
    'wild':   [('cloth_purple', 2), ('petal_violet', 2), ('magic_pink', 2), ('cloth_orange', 2)],
    'pale':   [('light_cool', 2), ('cloth_white', 3), ('cloth_white', 4), ('salt', 4)],
    'dusk':   [('cloth_navy', 1), ('cloth_purple', 1), ('petal_violet', 1), ('cloth_pink', 2)],
    'night':  [('cloth_navy', 0), ('cloth_navy', 1), ('cloth_blue', 1), ('cloth_blue', 2)],
    'gilded': [('cloth_yellow', 3), ('petal_yellow', 4), ('light_warm', 2), ('light_warm', 1)],
}
RIM = {'base': ('petal_white', 4), 'wild': ('cloth_orange', 4), 'pale': ('petal_white', 4), 'dusk': ('magic_pink', 3),
       'night': ('light_cool', 2), 'gilded': ('petal_white', 4)}
ELEMENT = {'frost': ('light_cool', 'ice'), 'storm': ('magic_gold', 'petal_yellow'), 'ember': ('fire', 'cloth_orange'),
           'bloom': ('magic_green', 'leaf_blossom'), 'tide': ('water_teal', 'magic_teal'), 'shadow': ('magic_violet', 'cloth_purple'),
           'stone': ('sandstone', 'stone_warm'), 'venom': ('magic_green', 'leaf_teal'), 'spark': ('magic_gold', 'petal_yellow')}

# each biome: its daytime sky, far and middle colours, ground ramp, and what stands on its horizon
BIOME = {
    'meadow':   dict(sky=[('water', 6), ('water', 7), ('petal_blue', 4), ('light_cool', 2)], far=('grass_meadow', 5), mid=('leaf', 3),
                     ground='grass_meadow', horizon='hills', props='flowers'),
    'forest':   dict(sky=[('light_warm', 1), ('light_warm', 2), ('petal_yellow', 4), ('light_warm', 2)], far=('grass_forest', 4), mid=('leaf_dark', 2),
                     ground='grass_forest', horizon='trunks', props='ferns'),
    'autumn':   dict(sky=[('light_warm', 2), ('petal_yellow', 4), ('petal_yellow', 3), ('cloth_orange', 3)], far=('leaf_autumn', 2), mid=('leaf_red', 1),
                     ground='wheat', horizon='crowns', props='leaves'),
    'coast':    dict(sky=[('water', 5), ('water', 6), ('water', 7), ('light_cool', 2)], far=('water', 4), mid=('water', 3),
                     ground='sand', horizon='sea', props='shells'),
    'swamp':    dict(sky=[('stone', 4), ('cloth_white', 2), ('grass_swamp', 6), ('grass_swamp', 5)], far=('grass_swamp', 4), mid=('grass_swamp', 2),
                     ground='grass_swamp', horizon='deadtrees', props='reeds'),
    'fungal':   dict(sky=[('cloth_navy', 1), ('cloth_purple', 1), ('magic_teal', 1), ('magic_teal', 2)], far=('cloth_purple', 2), mid=('moss_fungal', 2),
                     ground='moss_fungal', horizon='shrooms', props='spores'),
    'steppe':   dict(sky=[('water', 6), ('petal_blue', 4), ('light_cool', 2), ('cloth_white', 4)], far=('grass_steppe', 5), mid=('grass_steppe', 3),
                     ground='grass_steppe', horizon='longhills', props='grass'),
    'desert':   dict(sky=[('water', 6), ('petal_blue', 4), ('light_warm', 2), ('light_warm', 1)], far=('desert', 5), mid=('desert', 4),
                     ground='desert', horizon='dunes', props='pebbles'),
    'barrens':  dict(sky=[('light_warm', 2), ('petal_yellow', 4), ('cloth_orange', 3), ('cloth_orange', 2)], far=('barrens', 3), mid=('barrens', 2),
                     ground='barrens', horizon='mesas', props='bones'),
    'volcanic': dict(sky=[('coal', 1), ('basalt', 1), ('rust', 1), ('fire', 1)], far=('basalt', 1), mid=('basalt', 0),
                     ground='ash', horizon='volcano', props='embers'),
    'crystal':  dict(sky=[('cloth_navy', 1), ('cloth_purple', 1), ('magic_violet', 1), ('crystal_violet', 2)], far=('crystal_violet', 1), mid=('ground_crystal', 2),
                     ground='ground_crystal', horizon='spires', props='shards'),
    'tundra':   dict(sky=[('light_cool', 1), ('light_cool', 2), ('cloth_white', 4), ('snow', 7)], far=('snow', 5), mid=('slate', 2),
                     ground='snow', horizon='peaks', props='snow'),
    'cave':     dict(sky=[('coal', 0), ('basalt', 0), ('basalt', 1), ('slate', 0)], far=('basalt', 1), mid=('slate', 1),
                     ground='stone', horizon='cavewall', props='stalag'),
    'ruin':     dict(sky=[('coal', 1), ('slate', 0), ('slate', 1), ('stone', 1)], far=('stone', 1), mid=('stone_warm', 1),
                     ground='stone_warm', horizon='pillars', props='rubble'),
}


def mood_cols(biome, mood):
    B = BIOME[biome]
    if mood == 'base':
        return dict(sky=[C(*c) for c in B['sky']], far=C(*B['far']), mid=C(*B['mid']), rim=C(*RIM['base']))
    sky = [C(*c) for c in SKY[mood]]
    far = {'wild': C('cloth_purple', 1), 'pale': PAL.lighter(C(*B['far']), 1), 'dusk': C('cloth_navy', 1), 'night': C('cloth_navy', 1),
           'gilded': C('leaf_gold', 2)}[mood]
    mid = {'wild': C('berry', 0), 'pale': C(*B['far']), 'dusk': C('cloth_navy', 0), 'night': C('slate', 0), 'gilded': C('leaf_gold', 1)}[mood]
    if biome in ('cave', 'ruin') and mood != 'pale':                         # underground: the hour changes only the light
        sky = [C(*c) for c in BIOME[biome]['sky']]; far = C(*B['far']); mid = C(*B['mid'])
    return dict(sky=sky, far=far, mid=mid, rim=C(*RIM[mood]))


def ground_ramp(biome, mood):
    g = ramp(BIOME[biome]['ground'], None)
    if mood in ('night', 'dusk'): g = [PAL.darker(c, 1) for c in g]
    if mood == 'pale': g = [PAL.lighter(c, 1) for c in g]
    return g


def scene(biome, mood, kind='base', horizon_y=62, seed=1, sun=(108, 16), glow_at=None, ground_y=None):
    """The backdrop for one form. glow_at: (x, y, r) of the creature, for the Epic glow / Gilded sunburst behind it."""
    B = BIOME[biome]; M = mood_cols(biome, mood); s = Scene(); rng = np.random.RandomState(seed)
    hy = horizon_y; gy = ground_y if ground_y is not None else hy + 2
    s.vgrad(-22, hy + 4, M['sky'], top=True, wob=1.5, seed=seed)
    under = biome in ('cave', 'ruin')
    # the light in the sky: sun, moon or nothing underground
    if not under:
        sx, sy = sun
        if mood == 'night':
            s.disc(sx, sy, 8, C('snow', 7)); s.disc(sx + 2, sy - 1, 2, C('snow', 6))
            for (x, y) in scatter(0, -20, 134, hy - 8, 26, 9, seed + 3):
                if (x - sx) ** 2 + (y - sy) ** 2 > 140: s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), C('snow', 7 if rng.rand() < 0.4 else 5))
        elif mood == 'dusk':
            s.disc(sx, sy, 7, C('snow', 7))
            for (x, y) in scatter(0, -20, 134, hy - 20, 14, 11, seed + 3):
                s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), C('snow', 6))
        elif biome not in ('volcanic', 'fungal', 'crystal', 'swamp'):
            s.glow(sx, sy, [24, 16], [M['sky'][-1], M['sky'][-2]]); s.disc(sx, sy, 8, C('petal_white', 4))
        if mood == 'base' and biome in ('meadow', 'coast', 'steppe', 'desert', 'tundra'):          # a few flat clouds
            cl = C('cloth_white', 4) if biome != 'desert' else C('light_warm', 1)
            for (x, y, w) in [(22 + rng.randint(-6, 6), 8, 18), (70 + rng.randint(-8, 8), 2, 22), (40, 22, 12)]:
                s.disc(x, y, w / 2, cl, ry=w / 7); s.disc(x - w / 5, y - 1.5, w / 3.2, cl, ry=w / 7)
    far, mid = M['far'], M['mid']
    hz = B['horizon']
    if hz == 'hills':
        s.ridge(lambda x: hy - 10 - 6 * math.sin(x * 0.045 + 1) - 3 * math.sin(x * 0.13), far)
        for i in range(7):
            x = 6 + i * 21 + rng.randint(-5, 5); r = 6 + rng.randint(0, 4)
            s.disc(x, hy - 4 - r * 0.4, r, mid, ry=r * 0.8); s.disc(x - 2, hy - 6 - r * 0.5, r * 0.5, PAL.lighter(mid, 1), ry=r * 0.4)
    elif hz == 'trunks':
        for x, w_ in ((14, 6), (40, 5), (70, 7), (104, 5), (124, 6)):
            s.fill((np.abs(s.xx - x) < w_ / 2) & (s.yy < hy + 10), far)
        lf = ramp('leaf_dark', None)
        for i in range(12):
            x = -4 + i * 12.5 + rng.randint(-3, 3); r = 10 + rng.randint(0, 7)
            s.disc(x, -6 + rng.randint(0, 10), r, lf[1] if mood == 'base' else mid, ry=r * 0.8)
            s.disc(x - 3, -9 + rng.randint(0, 8), r * 0.6, lf[2] if mood == 'base' else PAL.lighter(mid, 1), ry=r * 0.5)
        for x0 in (30, 60, 92):
            s.shade((s.xx > x0 + (s.yy + 22) * 0.5) & (s.xx < x0 + 6 + (s.yy + 22) * 0.56) & (s.yy < hy + 20), -1)
    elif hz == 'crowns':
        s.ridge(lambda x: hy - 6 - 5 * abs(math.sin(x * 0.10 + 1.0)) - 2.5 * math.sin(x * 0.31), far)
        for i in range(10):
            x = 2 + i * 14.5 + rng.randint(-3, 3); r = 8 + rng.randint(0, 6); y = hy - 2 - r * 0.6
            s.disc(x, y, r, mid, ry=r * 0.85); s.disc(x - r * 0.25, y - r * 0.3, r * 0.55, PAL.lighter(mid, 1), ry=r * 0.45)
    elif hz == 'sea':
        s.fill(s.yy >= hy - 12, far)
        for k, yy in enumerate(range(int(hy - 10), int(hy + 4), 3)):
            s.fill((np.abs(s.yy - yy) < 0.6) & (np.sin(s.xx * 0.4 + k * 2) > 0.3), PAL.lighter(far, 2))
    elif hz == 'deadtrees':
        s.ridge(lambda x: hy - 4 - 2 * math.sin(x * 0.2), far)
        for x, h_ in ((18, 30), (52, 22), (96, 34), (122, 24)):
            s.fill((np.abs(s.xx - x) < 1.6) & (s.yy > hy - h_) & (s.yy < hy), mid)
            for d_ in (-1, 1):
                for k in range(8):
                    s.fill((np.abs(s.xx - (x + d_ * k)) < 0.8) & (np.abs(s.yy - (hy - h_ * 0.7 - k * 0.8 + (k * 0.3 if d_ > 0 else 0))) < 0.8), mid)
    elif hz == 'shrooms':
        for (x, h_, r) in ((16, 34, 14), (58, 26, 10), (100, 40, 16), (130, 22, 9)):
            s.fill((np.abs(s.xx - x) < r * 0.18) & (s.yy > hy - h_) & (s.yy < hy + 4), far)
            s.disc(x, hy - h_, r, far, ry=r * 0.45)
            for k in range(5): s.disc(x - r * 0.6 + k * r * 0.3, hy - h_ + 1, 0.9, C('magic_teal', 3))
        s.ridge(lambda x: hy - 2 + 1.5 * math.sin(x * 0.25), mid)
    elif hz == 'longhills':
        s.ridge(lambda x: hy - 7 - 3 * math.sin(x * 0.03 + 0.5) - 1.5 * math.sin(x * 0.11), far)
        s.ridge(lambda x: hy - 2 - 2 * math.sin(x * 0.05 + 2), mid)
        for x in (28, 96):
            s.fill((np.abs(s.xx - x) < 1.6) & (s.yy > hy - 13) & (s.yy < hy - 2), PAL.darker(far, 2))
    elif hz == 'dunes':
        s.ridge(lambda x: hy - 9 - 7 * math.sin(x * 0.05 + 1.3), far)
        s.ridge(lambda x: hy - 3 - 4 * math.sin(x * 0.07 + 3), mid)
    elif hz == 'mesas':
        s.ridge(lambda x: hy - (16 if 30 < x < 62 else 0) - (9 if 92 < x < 126 else 0) - 3 + 1.5 * math.sin(x * 0.3), far)
        s.ridge(lambda x: hy - 2 + 1.2 * math.sin(x * 0.4), mid)
    elif hz == 'volcano':
        s.ridge(lambda x: hy - max(0, 34 - abs(x - 92) * 0.9) - 4 + 1.5 * math.sin(x * 0.3), far)
        s.glow(92, hy - 38, [10, 6], [C('fire', 2), C('fire', 4)])
        s.fill((np.abs(s.xx - (92 + (s.yy - (hy - 36)) * 0.15)) < 1.1) & (s.yy > hy - 36) & (s.yy < hy - 4), C('lava', 3))
        s.ridge(lambda x: hy - 1 + 1.5 * math.sin(x * 0.2), mid)
    elif hz == 'spires':
        for (x, h_, w_) in ((12, 34, 7), (34, 22, 5), (88, 40, 8), (110, 26, 6), (128, 18, 5)):
            s.fill((np.abs(s.xx - x) < w_ * (1 - (hy - s.yy) / h_) / 2 + 0.3) & (s.yy > hy - h_) & (s.yy < hy + 2), far)
            s.fill((np.abs(s.xx - x + w_ * 0.15) < w_ * (1 - (hy - s.yy) / h_) / 5) & (s.yy > hy - h_ + 2) & (s.yy < hy + 2), PAL.lighter(far, 2))
        s.ridge(lambda x: hy - 1 + 1.4 * math.sin(x * 0.22), mid)
    elif hz == 'peaks':
        s.ridge(lambda x: hy - max(0, 30 - abs(x - 38) * 0.8) - max(0, 22 - abs(x - 104) * 0.7) - 4, far)
        snow_cap = C('snow', 7)
        top = np.array([hy - max(0, 30 - abs(x - 38) * 0.8) - max(0, 22 - abs(x - 104) * 0.7) - 4 for x in range(W)])
        s.a[(s.yy < top[None, :] + 5) & (s.yy >= top[None, :]) & (top[None, :] < hy - 12)] = snow_cap
        for x in (8, 22, 116, 128):
            for k in range(10):
                s.fill((np.abs(s.xx - x) < 0.5 + k * 0.45) & (np.abs(s.yy - (hy - 16 + k * 1.4)) < 0.75), mid)
    elif hz == 'cavewall':
        s.fill(s.yy < hy + 6, mid)
        for (x, l_) in ((10, 14), (30, 9), (52, 18), (76, 10), (98, 16), (122, 12)):
            s.fill((np.abs(s.xx - x) < (1 - (s.yy + 22) / l_) * 3.5) & (s.yy < -22 + l_), PAL.darker(mid, 1))
        s.glow(30, hy - 18, [26, 17, 10], [PAL.lighter(mid, 1), PAL.lighter(mid, 2), PAL.lighter(mid, 3)])
    elif hz == 'pillars':
        for x in (8, 46, 88, 126):
            s.fill((np.abs(s.xx - x) < 5) & (s.yy < hy + 6), far); s.fill((np.abs(s.xx - x + 3) < 1.2) & (s.yy < hy + 6), PAL.lighter(far, 1))
            s.fill((np.abs(s.xx - x) < 7) & (np.abs(s.yy - 6) < 2), PAL.lighter(far, 1))
        s.glow(67, 18, [22, 14], [PAL.lighter(M['sky'][-1], 1), PAL.lighter(M['sky'][-1], 2)])
    # Epic glow / Gilded sunburst behind the creature
    if glow_at is not None:
        gx, gy_, gr = glow_at
        if kind == 'gilded':
            ang = np.arctan2(s.yy - gy_, s.xx - gx); m = (np.sin(ang * 9) > 0.35) & (s.yy < gy + 4)
            s.shade(m, -1)
        elif mood == 'night':
            sk = M['sky']
            s.glow(gx, gy_, [gr * 1.2, gr * 0.8], [PAL.lighter(sk[1], 1), PAL.lighter(sk[2], 1)])
    # the ground
    g = ground_ramp(biome, mood)
    s.vgrad(gy, 202, [g[4], g[3], g[4], g[3], g[2], g[3], g[2], g[1]], wob=1.2, seed=seed)
    for i in range(60):
        x = rng.uniform(0, 134); y = rng.uniform(gy + 3, 200); h = 1 + int((y - gy) / 30)
        s.fill((np.abs(s.xx - x) < 0.6) & (s.yy > y - h) & (s.yy <= y), g[-1] if i % 2 else g[1])
    props(s, B['props'], mood, gy, rng)
    return s


def props(s, kind, mood, gy, rng):
    """A few small things scattered on the ground (never near the middle of the frame)."""
    pts = [(rng.uniform(0, 134), rng.uniform(gy + 4, 200)) for _ in range(30)]
    if kind == 'flowers':
        cols = [C('petal_yellow', 3), C('petal_white', 4), C('petal_red', 3), C('petal_blue', 3)]
        for i, (x, y) in enumerate(pts): s.fill((np.abs(s.xx - x) < 0.9) & (np.abs(s.yy - y) < 0.6), cols[i % 4])
    elif kind == 'leaves':
        cols = [C('leaf_autumn', 3), C('leaf_red', 3), C('leaf_gold', 3)]
        for i, (x, y) in enumerate(pts): s.fill((np.abs(s.xx - x) < 1.1) & (np.abs(s.yy - y) < 0.6), cols[i % 3])
    elif kind == 'shells':
        for i, (x, y) in enumerate(pts[:12]): s.fill((np.abs(s.xx - x) < 0.9) & (np.abs(s.yy - y) < 0.6), C('salt', 4) if i % 2 else C('petal_red', 4))
    elif kind == 'reeds':
        for (x, y) in pts[:14]:
            h = 3 + int((y - gy) / 12); s.fill((np.abs(s.xx - x) < 0.5) & (s.yy > y - h) & (s.yy <= y), C('reed', 2))
            s.fill((np.abs(s.xx - x) < 0.7) & (np.abs(s.yy - (y - h)) < 1.2), C('bark', 2))
    elif kind == 'spores':
        for i, (x, y) in enumerate(pts[:18]): s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y + 40) < 0.6), C('magic_teal', 3 if i % 2 else 4))
    elif kind == 'bones':
        for (x, y) in pts[:6]: s.fill((np.abs(s.xx - x) < 2.2) & (np.abs(s.yy - y) < 0.6), C('salt', 3))
    elif kind == 'embers':
        for i, (x, y) in enumerate(pts[:20]): s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y + 60) < 0.6), C('fire', 4 if i % 2 else 3))
    elif kind == 'shards':
        for (x, y) in pts[:10]: s.fill((np.abs(s.xx - x) < 0.6) & (s.yy > y - 3) & (s.yy <= y), C('crystal_violet', 4))
    elif kind == 'snow':
        for i, (x, y) in enumerate(pts): s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y + 70) < 0.6), C('snow', 7))
    elif kind == 'stalag':
        for (x, y) in pts[:8]: s.fill((np.abs(s.xx - x) < (1 - (y - s.yy) / 5) * 1.6) & (s.yy > y - 5) & (s.yy <= y), C('stone', 2))
    elif kind == 'rubble':
        for (x, y) in pts[:10]: s.fill((np.abs(s.xx - x) < 1.4) & (np.abs(s.yy - y) < 0.9), C('stone_warm', 2))


def rim_for(mood, kind):
    """The rim light colour: the hour's, or for an Epic form its element's."""
    if mood == 'night' and kind in ELEMENT:
        b = ELEMENT[kind][1]; return C(b, -1)
    return C(*RIM[mood])


def card(f, biome, draw, focus, glow=None, horizon_y=62, ground_y=None, fg=None, shadow=None, sun=(108, 16), seed=1, avoid=None,
         air=True, bg=None, moods=None):
    """One form's picture: the biome's scene for the form's hour, a contact shadow, the creature (draw(f, rim) -> image), the
    foreground (fg(scene, f, mood)), the element's air. Returns (image, focus)."""
    mood, kind = mood_of(f)
    if moods and mood in moods: mood = moods[mood]                       # e.g. a night hunter's Common form at dusk
    s = scene(biome, mood, kind, horizon_y=horizon_y, seed=seed, sun=sun, glow_at=glow, ground_y=ground_y)
    if bg: bg(s, f, mood)
    if shadow: s.ground_shadow(*shadow)
    from art93_kit import STYLE
    if STYLE.get('bg_haze'):
        # push the scenery back: blend it a little toward the sky's colour, so the creature has the strongest contrast on the card
        hz = s.a[OY + 4:OY + 30, :, :].reshape(-1, 3).mean(0)
        s.a = (s.a.astype(float) * (1 - STYLE['bg_haze']) + hz * STYLE['bg_haze']).astype(np.uint8)
    STYLE['focus_pt'] = focus
    s.over(draw(f, rim_for(mood, kind)))
    STYLE['focus_pt'] = None
    if fg: fg(s, f, mood)
    img = s.img()
    if air: img = element_air(img, kind, biome, avoid=avoid)
    return img, focus


def element_air(img, kind, biome='meadow', avoid=None, seed=5):
    if kind in ('base', 'wild', 'pale', 'dusk'):
        cols = {'autumn': [C('leaf_autumn', 4), C('cloth_orange', 3)], 'tundra': [C('snow', 7)], 'volcanic': [C('fire', 4), C('ember', 3)],
                'fungal': [C('magic_teal', 4)], 'crystal': [C('crystal_violet', 4)], 'meadow': [C('petal_white', 4)],
                'forest': [C('light_warm', 2)], 'swamp': [C('magic_green', 3)]}.get(biome)
        if not cols: return img
        return motes(img, scatter(0, -22, 134, 202, 10, 14, seed, avoid), cols, 'diag' if biome == 'autumn' else 'dot')
    if kind == 'gilded':
        return motes(img, scatter(0, -22, 134, 202, 26, 10, seed, avoid), [C('magic_gold', 4), C('magic_gold', 3), C('gold', 5)], 'plus')
    cols = {'frost': [C('snow', 7), C('ice', 4)], 'storm': [C('magic_gold', 4), C('light_cool', 2)], 'ember': [C('fire', 4), C('ember', 3)],
            'bloom': [C('leaf_blossom', 5), C('magic_green', 4)]}.get(kind, [C('light_cool', 2), C('snow', 7)])
    return motes(img, scatter(0, -22, 134, 202, 24, 10, seed, avoid), cols, 'plus')


MAIN = ('body', 'shell', 'hide', 'skin', 'fur', 'cap', 'wool', 'stone', 'metal', 'plate', 'bark', 'wood', 'iron', 'crust')


def R(f, key, shift=-1, default=None, main=None):
    """A form's colour as a 5-tone ramp: f[key] from step f[key_first] (or f['first'] for the form's main colour) moved `shift`
    steps darker."""
    name = f.get(key, default)
    if name is None: return None
    if main is None: main = key in MAIN and not any(k in f for k in MAIN[:MAIN.index(key)]) if key in MAIN else False
    fk = f.get(key + '_first', f.get('first') if main else None)
    from art93_kit import STYLE
    first = None if fk is None else max(0, fk + shift + STYLE.get('lift', 0))
    return ramp(name, first)


def paste_over(px, img):
    """Lay a separately painted piece over a Px canvas."""
    qa = np.array(img); px.a = np.where(qa[..., 3:4] > 0, qa, px.a)


def spikes(px, rmp, pts, h=6, w=2.6, lean=0.25, seed=3):
    """A row of crystal or flame spikes standing on the points (master coordinates, through the current placement)."""
    q = Painter(seed=seed)
    for i, (x, y) in enumerate(pts):
        hh = h * (0.75 + 0.25 * ((i * 7) % 3) / 2)
        q.add(poly([(x - w / 2, y + 1.5), (x + w / 2, y + 1.5), (x + w * 0.3 + hh * lean, y - hh), (x - w * 0.1 + hh * lean, y - hh + 1)]),
              rmp, thick=1.3, seam=False, flat=0.3)
    paste_over(px, q.render())


def horns(px, rmp, base, tip, w=2.4, back=None, seed=4):
    """A small curved horn from base to tip (marble on Gilded forms), optionally a second one behind (back = (base, tip))."""
    q = Painter(seed=seed)
    if back: q.add(limb([back[0], ((back[0][0] + back[1][0]) / 2 - 1, (back[0][1] + back[1][1]) / 2), back[1]], [w * 0.9, w * 0.6, 0.8]), rmp,
                   thick=1.2, seam=False, bias=-0.12)
    q.add(limb([base, ((base[0] + tip[0]) / 2 - 1, (base[1] + tip[1]) / 2), tip], [w, w * 0.65, 0.8]), rmp, thick=1.2, seam=False)
    paste_over(px, q.render())


def extras(px, f, spine=None, head=None, hscale=1.0):
    """The decorations some forms add: Frost crystals / element spikes along the spine, Gilded horns on the head."""
    for key in ('crystals', 'spikes', 'crest', 'fins'):
        if f.get(key) and spine:
            spikes(px, R(f, key, 0) if f.get(key + '_first') is not None else ramp(f[key], None), spine, h=6 * hscale, w=2.6 * hscale)
            break
    if f.get('horns') and head:
        (x, y) = head
        horns(px, ramp(f['horns'], None), (x, y), (x - 2 * hscale, y - 7 * hscale), w=2.4 * hscale,
              back=((x + 4 * hscale, y + 0.5), (x + 3 * hscale, y - 6 * hscale)))
