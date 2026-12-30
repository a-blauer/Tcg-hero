"""1.28.0: what the people of art400_doll.py wear on their heads: hats, helms (the six grades' and the zones'), glasses and goggles, and what is somebody's own.
Everything is in shares of the head: (ahead, up, to its right); 1 is the skin."""
from art400_heads import *
TILT_ = 8                                                            # a hat sits a little back


def _crown(h, mat, y=.30, full=1.16, tall=1.0, k=0.0, g=None):
    """A cap over the skull, cut off level at y."""
    m, hr = h.m, h.hr; g = m.group() if g is None else g; R = rot(TILT_); m.ball(g, V(-.06, .22, 0) * hr, V(full, full * tall, full) * hr, mat, k=k); m.cutbox(g, V(-.06, y - 2.0, 0) * hr, V(3, 2.0, 3) * hr, R=R); return g
def _brim(h, mat, y=.34, r=1.62, ahead=None, g=None, thick=.42, k=.5, up=0.0):
    m, hr = h.m, h.hr; g = m.group() if g is None else g; m.cone(g, V(-.04, y, 0) * hr, thick, 1, 1.0 + up, mat, k=k, sx=hr[0] * (ahead or r), sz=hr[2] * r, R=rot(TILT_), r=.35); return g
def _band(h, mat, y=.52, r=1.18, w=.55): m, hr = h.m, h.hr; m.cone(m.group(), V(-.06, y, 0) * hr, w, 1, 1, mat, sx=hr[0] * r, sz=hr[2] * r * .985, R=rot(TILT_), r=.15, near=.15)
def hat(h, name, o):
    m, hr, q = h.m, h.hr, h.q; c = o.get('cols', {}); band = 'trim'; mat = 'hat'
    if name == 'cap':
        _crown(h, mat, .34, 1.15, .96); g = m.group(); m.ball(g, V(1.02, .34, 0) * hr, V(.62, .10, .80) * hr, mat, R=rot(-6), near=.3); m.ball(m.group(), V(-.12, 1.36, 0) * hr, (.8, .6, .8), band, near=.2)
    elif name in ('straw', 'veil'):
        mat = 'straw' if name == 'veil' else mat; g = _brim(h, mat, .36, 1.72); m.ball(g, V(-.06, .62, 0) * hr, V(1.02, .72, 1.0) * hr, mat, k=.8); m.cutbox(g, V(-.06, -1.62, 0) * hr, V(3, 1.9, 3) * hr, R=rot(TILT_)); _band(h, band if name == 'straw' and c.get('trim', '') != c.get('hat', 'x') else 'belt', .60, 1.06, .55)
        if name == 'veil':
            v = m.group()
            for a in range(60, 301, 24): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); m.limb(v, V(x * 1.30, .30, z * 1.30) * hr, V(x * 1.22, -1.0, z * 1.22) * hr, .55, .8, 'net', k=.9)
    elif name == 'bandana':
        g = _crown(h, mat, .30, 1.17, 1.0); _band(h, mat, .38, 1.19, .7); m.ball(g, V(-1.14, .20, 0) * hr, (1.3, 1.1, 1.4), mat, k=.5); m.limb(g, V(-1.2, .16, .05) * hr, V(-1.55 - .1 * h.swing, -.42, .24) * hr, 1.0, .5, mat, k=.4); m.limb(g, V(-1.2, .16, 0) * hr, V(-1.38 - .1 * h.swing, -.62, -.14) * hr, .95, .5, mat, k=.4)
        for a, y in ((30, .75), (80, .62), (130, .8), (180, .62), (-20, .62), (-70, .78), (-120, .62), (0, 1.02), (120, 1.12), (-110, 1.1)): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); r = math.sqrt(max(0, 1 - ((y - .22) / 1.17) ** 2)) * 1.17; m.paint(g, V(x * r - .06, y, z * r) * hr, (.6, .6, .6), 'fur_cream')
    elif name == 'hood':
        g = m.group(); m.ball(g, V(-.14, .10, 0) * hr, V(1.24, 1.24, 1.20) * hr, mat); m.limb(g, V(-.5, .9, 0) * hr, V(-1.35, .92, 0) * hr, 3.0, .8, mat, k=2.0); m.ball(g, V(-.10, -.95, 0) * hr, V(1.02, .50, 1.05) * hr, mat, k=2.0); m.cut(g, V(1.22, -.18, 0) * hr, V(1.12, .92, .88) * hr); m.cut(g, V(.3, -.24, 0) * hr, V(1.02, .86, 1.0) * hr)
    elif name == 'beanie':
        _crown(h, mat, .30, 1.17, 1.02); _band(h, mat, .40, 1.21, 1.05); m.shade(None, V(0, .40, 0) * hr, V(3, .03, 3) * hr, 1); m.ball(m.group(), V(-.2, 1.44, 0) * hr, (1.35, 1.25, 1.35), band, near=.1)
    elif name == 'beret':
        g = m.group(); m.ball(g, V(-.12, .98, .14) * hr, V(1.34, .46, 1.38) * hr, mat, R=rot(10, 0, 12)); _band(h, mat, .66, 1.18, .65); m.ball(g, V(-.12, 1.36, .06) * hr, (.55, .7, .55), mat, near=.3)
    elif name == 'headscarf':
        g = m.group(); m.ball(g, V(-.06, .16, 0) * hr, V(1.18, 1.17, 1.16) * hr, mat); m.cut(g, V(1.18, -.42, 0) * hr, V(1.02, .88, .84) * hr); m.cutbox(g, V(0, -2.35, 0) * hr, V(3, 1.5, 3) * hr); m.ball(g, V(-1.02, -.72, 0) * hr, V(.40, .42, .62) * hr, mat, k=1.6)
        for a, y in ((20, .95), (65, .75), (110, .85), (160, .7), (-25, .85), (-70, .75), (-115, .85), (-160, .6), (45, .45), (-50, .45), (90, .3), (-90, .3), (135, .25), (-135, .25)): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); r = math.sqrt(max(0, 1 - (y * .8) ** 2)); m.paint(g, V(x * r * 1.14 - .06, y * 1.05 + .16, z * r * 1.14) * hr, (.75, .7, .75), band)
    elif name == 'wizard':
        g = _brim(h, mat, .38, 1.66, thick=.45); m.limb(g, V(-.06, .45, 0) * hr, V(-.18, 1.30, 0) * hr, hr[0] * .98, 3.2, mat, k=1.0); m.limb(g, V(-.18, 1.25, 0) * hr, V(-.92, 1.72, .22) * hr, 3.1, .7, mat, k=1.6); m.cutbox(g, V(-.06, -1.62, 0) * hr, V(3, 1.9, 3) * hr, R=rot(TILT_)); _band(h, band, .60, 1.04, .7)
    elif name == 'drover':
        g = m.group(); m.cone(g, V(-.04, .40, 0) * hr, .42, 1, 1.03, mat, sx=hr[0] * 1.55, sz=hr[2] * 1.80, R=rot(6), r=.35)
        for s in (1, -1): m.limb(g, V(.5, .46, 1.62 * s) * hr, V(-.6, .52, 1.62 * s) * hr, .7, .7, mat, k=1.4)
        m.ball(g, V(-.06, .74, 0) * hr, V(.98, .72, .92) * hr, mat, k=.8); m.cut(g, V(-.05, 1.60, 0) * hr, V(1.0, .24, .20) * hr); m.cutbox(g, V(-.06, -1.58, 0) * hr, V(3, 1.9, 3) * hr, R=rot(6)); _band(h, band if c.get('trim') != c.get('hat') else 'belt', .64, 1.03, .6)
    elif name == 'wrap':
        g = m.group(); m.ball(g, V(-.10, .62, 0) * hr, V(1.20, .82, 1.20) * hr, mat); m.cutbox(g, V(-.06, -1.66, 0) * hr, V(3, 1.9, 3) * hr, R=rot(TILT_))
        for y, r, a in ((.42, 1.16, 14), (.72, 1.12, -12), (1.02, .92, 12), (1.26, .60, -10)): m.ring(m.group(), V(-.10, y, 0) * hr, hr[0] * r * .93, hr[2] * r * .93, 1.12, mat, R=rot(8, 0, a), near=.1)
        m.ball(m.group(), V(1.02, .74, 0) * hr, (.6, .85, .85), band, near=.4)
    elif name == 'mushroom':
        g = m.group(); m.ball(g, V(-.05, .42, 0) * hr, V(1.62, 1.12, 1.62) * hr, mat); m.cutbox(g, V(-.06, -1.52, 0) * hr, V(3, 1.9, 3) * hr, R=rot(TILT_)); m.ball(m.group(), V(-.06, .26, 0) * hr, V(1.30, .22, 1.30) * hr, 'fur_cream', R=rot(TILT_))
        for a, y in ((15, 1.15), (75, .85), (140, 1.0), (200, .8), (260, 1.05), (320, .8), (105, .55), (45, .62), (-30, .58)): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); r = math.sqrt(max(0, 1 - ((y - .42) / 1.12) ** 2)) * 1.62; m.paint(g, V(x * r - .05, y, z * r) * hr, (1.35, 1.1, 1.35), 'fur_cream')
    elif name == 'circlet':
        m.ring(m.group(), V(-.06, .60, 0) * hr, hr[0] * 1.10, hr[2] * 1.10, .52, mat if c.get('hat') else band, R=rot(10), near=.5); m.ball(m.group(), V(1.12, .72, 0) * hr, (.6, .8, .7), 'magic_teal' if not c else c.get('gem', 'magic_teal'), near=.7)
    elif name == 'captain':
        g = m.group(); m.ball(g, V(-.10, .98, 0) * hr, V(1.30, .46, 1.32) * hr, mat, R=rot(12)); _band(h, 'coat', .56, 1.14, 1.0); m.ball(m.group(), V(1.02, .34, 0) * hr, V(.52, .10, .80) * hr, 'cloth_black', R=rot(-8), near=.3); m.ball(m.group(), V(1.10, .72, 0) * hr, (.5, .8, .9), band, near=.6)
    elif name == 'souwester':
        g = _crown(h, mat, .34, 1.16, 1.0); m.cone(g, V(-.30, .22, 0) * hr, .42, 1.06, .98, mat, k=.6, sx=hr[0] * 1.62, sz=hr[2] * 1.44, R=rot(16), r=.35); m.cut(g, V(1.5, -.30, 0) * hr, V(.9, .52, 1.2) * hr)
    elif name == 'tophat':
        g = _brim(h, mat, .40, 1.46, thick=.40); m.cone(g, V(-.10, .98, 0) * hr, hr[1] * .56, .86, .94, mat, k=.5, sx=hr[0], sz=hr[2], R=rot(TILT_), r=.5); m.cutbox(g, V(-.06, -1.58, 0) * hr, V(3, 1.9, 3) * hr, R=rot(TILT_)); _band(h, band, .60, .94, .75)
    elif name == 'toque':
        _band(h, mat, .56, 1.12, 1.5); g = m.group()
        for a in range(0, 360, 60): x, z = math.cos(math.radians(a)), math.sin(math.radians(a)); m.ball(g, V(-.10 + x * .58, 1.12, z * .60) * hr, V(.60, .46, .60) * hr, mat, k=.6)
        m.ball(g, V(-.10, 1.24, 0) * hr, V(.8, .40, .8) * hr, mat, k=.8)
    elif name == 'habit':
        g = m.group(); m.ball(g, V(-.12, .16, 0) * hr, V(1.20, 1.18, 1.16) * hr, mat); m.cut(g, V(1.22, -.26, 0) * hr, V(1.02, .98, .82) * hr); m.cone(g, V(-.36, -1.0, 0) * hr, hr[1] * .82, 1.16, .96, mat, k=2.0, sx=hr[0] * .84, sz=hr[2] * 1.06, r=.6); m.cutbox(g, V(1.10, -1.4, 0) * hr, V(.92, 1.0, 2) * hr); _band(h, 'cloth_white', .52, 1.15, .7)


# ==================================================================== over the eyes
def eyewear(o, view, nod=0):
    """[(column, row, material, tone)] of what is worn over the eyes. A lens is as wide as the eye it is before: four, and three for the far one at a slant."""
    out = []; e = o.get('eyewear', 'none'); y = ROW - 1 + nod; rm, t = ('gold', 2) if e != 'specs' else ('cloth_black', 1)
    if o.get('glasses'): e = 'glasses'; rm = o['glasses']
    if e == 'none' or view in 'br': return out
    f = view == 'f'; put = lambda x, yy, m, t: out.append((x, yy, m, t)); lens = {'f': ((MID - 5, 4, -1), (MID + 2, 4, 1)), 's': ((SX, 4, 1),), 'q': ((QX, 4, -1), (QX + 6, 3, 1))}[view]      # (where it begins, how wide, which side is the outer one)
    bridge = {'f': (MID - 1, MID, MID + 1), 's': (), 'q': (QX + 4, QX + 5)}[view]; stem = {'f': (MID - 6, MID + 6), 's': range(SX - 4, SX), 'q': range(QX - 4, QX)}[view]
    if e in ('glasses', 'specs'):
        for x0, w, out_ in lens:
            for x in range(x0, x0 + w): put(x, y, rm, t + 1); put(x, y + 4, rm, t)
            a, b = (x0 + w - 1, x0) if out_ < 0 else (x0, x0 + w - 1)
            for yy in (range(y + 1, y + 4) if e == 'specs' else (y + 2,)): put(b, yy, rm, t); w > 3 and put(a, yy, rm, t)      # (square: a full frame; the far one's near side is behind the nose)
        for x in bridge: put(x, y + 1, rm, t + 1)
        for x in stem: put(x, y + 1, rm, t)
    elif e == 'shades':
        for x0, w, _ in lens:
            for yy in range(y, y + 4): [put(x, yy, 'cloth_black', 2 if yy == y else 1) for x in range(x0, x0 + w) if not (yy == y + 3 and x in (x0, x0 + w - 1))]
            put(x0 + 1, y + 1, 'crystal_blue', 4)
        for x in bridge: put(x, y, 'cloth_black', 2)
        if not f: [put(x, y + 1, 'cloth_black', 1) for x in stem]
    elif e == 'patch':
        x0, w = {'f': (MID + 2, 4), 's': (SX, 4), 'q': (QX + 6, 3)}[view]
        for yy in range(y, y + 4): [put(x, yy, 'cloth_black', 2 if yy == y and x < x0 + 2 else 1) for x in range(x0, x0 + w) if not (yy == y + 3 and x in (x0, x0 + w - 1))]
        for i, x in enumerate({'f': range(MID + 1, MID - 7, -1), 's': range(SX - 1, SX - 6, -1), 'q': range(QX + 5, QX - 5, -1)}[view]): put(x, y - 1 - i // (3 if view == 's' else 2), 'cloth_black', 1)
    elif e == 'monocle':
        x0, w = {'f': (MID + 2, 4), 's': (SX, 4), 'q': (QX + 6, 3)}[view]
        for x in range(x0, x0 + w): put(x, y, 'gold', 3); put(x, y + 4, 'gold', 2)
        for yy in range(y + 1, y + 4): put(x0, yy, 'gold', 3); put(x0 + w - 1, yy, 'gold', 2)
        for i in range(3): put(x0 + w - 1, y + 5 + i, 'gold', 3 - i % 2)
    return out
def goggles(h, lens):
    m, hr = h.m, h.hr; _band(h, 'leather', .66, 1.17, .75)
    for s in (1, -1): m.ball(m.group(), V(1.06, .74, .40 * s) * hr, (1.2, 1.45, 1.6), 'brass', near=.5); m.ball(m.group(), V(1.22, .74, .40 * s) * hr, (.9, .95, 1.05), lens, near=.7)


# ==================================================================== what is somebody's own
def named(p, h, o, view):
    n = o['named']; f = view == 'f'
    if n.get('streak'):                                              # a white lock from the temple down
        x0 = {'f': MID + 3, 's': MID + 1, 'b': MID - 3, 'q': MID + 5, 'r': MID + 2}[view]; ys = [y for y in range(HH) if p.m[y, x0] == 'hair']
        for i, y in enumerate(sorted(ys)):
            x = x0 + (i // 3 if f else -(i // 2) if view == 's' else i // 5 if view == 'q' else -(i // 4))
            if 0 <= x < HW and p.m[y, x] == 'hair': p.put(x, y, 'salt', 4 if i % 4 else 3); (p.m[y, x + 1] == 'hair' and view != 's') and p.put(x + 1, y, 'salt', 2)
    if n.get('flower') and view != 'b':
        x, y = ({'f': MID + 5, 's': MID - 1, 'q': MID + 6, 'r': MID + 2}[view], ROW - 6)
        for dx, dy, t in ((0, -1, 4), (-1, 0, 4), (1, 0, 3), (0, 1, 3)): p.put(x + dx, y + dy, 'petal_white', t, True)
        p.put(x, y, 'gold', 4)
    if n.get('pins'):
        for dx, dy in ((-2, -8), (2, -9), (0, -7)):
            x, y = MID + dx, ROW + dy
            if p.m[y, x] == 'hair': p.put(x, y, n['pins'], 4)
    if n.get('halfmask') and view != 'b':
        for y in range(ROW - 2, ROW + 4):
            for x in {'f': range(MID - 5, MID + 1), 's': range(MID - 1, MID + 6), 'q': range(MID - 4, QM), 'r': ()}[view]:
                if p.m[y, x] in ('skin',): p.put(x, y, n['halfmask'], 3 if y < ROW + 1 else 2)
def feather(h, col):
    m, hr = h.m, h.hr; g = m.group(); m.chain(g, [V(-.1, .74, 1.0) * hr, V(-.55, 1.28, 1.18) * hr, V(-1.25, 1.36, 1.10) * hr], [.7, 1.15, .4], col, kin=.5, near=.3)


# ==================================================================== helms
def helm(h, tier):
    import art400_armor; art400_armor.helm(h, tier)
