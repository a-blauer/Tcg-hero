"""Creature body plans. Every plan draws a side view facing right, feet on the
ground line, built outward from the torso so each part overlaps its parent."""
import math, numpy as np
from forge import Cv, rgb, shade

TAU = math.pi * 2
def rad(d): return d * math.pi / 180

LAST_FOCUS = None
GM = 3.5          # the clear strip under the feet, in pixels. The card-art generator widens it in step with the drawing.
class Ctx:
    """Canvas + materials for one creature frame."""
    def __init__(s, size, pal):
        s.W = s.H = size; s.k = size / 48.0
        s.cv = Cv(size, size); s.gy = size - GM; s.pal = pal
        cv = s.cv
        s.body = cv.m(pal['body']); s.belly = cv.m(pal['belly']); s.acc = cv.m(pal['acc'])
        s.feat = cv.m(pal['feat']); s.pat = cv.m(pal['pat']); s.dark = cv.m(shade(rgb(pal['body']) if isinstance(pal['body'], str) else pal['body'], -1))
        s.hoof = cv.m(pal.get('hoof', '#3a3038'))
        s.eye = pal.get('eye', '#1b1524'); s.glow = pal.get('glow'); s.late = []; s.shut = False

def eye(c, x, y, style='dot'):
    c.late.append((x, y, style))

def _eye_at(c, x0, y, s2, style, mir=False):
    """One eye, its top-left corner at (x0, y): a dark round of it, a point of light, a lid when it is shut, a brow when it is angry."""
    cv = c.cv; w = s2 + (1 if style in ('big', 'round') else 0); h = s2 + 1
    if c.shut:
        for dx in range(w + 1):
            for q in range(max(1, s2 // 4)): cv.px(x0 + dx, y + h - 1 - q - (max(1, s2 // 4) if dx in (0, w) else 0), rgb(c.eye))
        return
    e = rgb(c.glow) if c.glow else ((250, 214, 90) if style == 'slit' else rgb(c.eye))
    for dx in range(w):
        for dy in range(h):
            if s2 >= 5:
                u = (dx + .5 - w / 2.0) / (w / 2.0); v = (dy + .5 - h / 2.0) / (h / 2.0)
                if u * u + v * v > 1.06: continue
            elif w > 2 and dx in (0, w - 1) and dy in (0, h - 1): continue
            cv.px(x0 + dx, y + dy, e, bool(c.glow))
    if style == 'slit':
        for q in range(max(1, s2 // 4)):
            for dy in range(h): cv.px(x0 + w // 2 - q, y + dy, rgb(c.eye))
    elif not c.glow:
        hl = max(1, s2 // 3); ox = max(1, w // 5) if w > 2 else 0; oy = max(1, h // 5) if h > 3 else 0
        if s2 >= 4:
            for a_ in range(hl):
                for b_ in range(hl): cv.px(x0 + ox + a_, y + oy + b_, (252, 250, 240))
            for a_ in range(max(1, hl // 2)): cv.px(x0 + w - 1 - ox - a_, y + h - 1 - oy, shade(e, 2))
        else:
            cv.px(x0 + ox, y + oy, (252, 250, 240))
            if s2 >= 3: cv.px(x0 + w - 2, y + h - 2, shade(e, 2))
        if w > 3:
            lid = shade(rgb(c.pal['body']) if isinstance(c.pal['body'], str) else c.pal['body'], -2)
            for dx in range(w):
                if w * .2 <= dx + .5 <= w * .8: cv.px(x0 + dx, y - 1, lid)                                    # the lid's shadow over it
    if style == 'angry':
        for q in range(max(1, s2 // 4)):
            for i in range(w + 2):
                bx = (w - i) if mir else (i - 1); cv.px(x0 + bx, y - 1 - q - (w + 1 - i) // 2, rgb(c.eye))

def _eye_big(c, x, y, style):
    wide_ = style == 'big2'; style = 'big' if wide_ else style                    # a slime's face is most of what it has: its eyes are drawn half as large again
    s2 = max(2, int(round(c.k * (2.3 if wide_ else 1.5)))); w = s2 + (1 if style in ('big', 'round') else 0)
    _eye_at(c, x - w + 1, y, s2, style)

TEXK = 1.6
def texture(c, plan):
    """Fur, feathers, scales: short marks that follow the body, drawn only when there are pixels enough for them."""
    cv = c.cv; k = c.k; g = max(2, int(3 * k)); n = np.kron(np.random.RandomState(11).rand(cv.h // g + 2, cv.w // g + 2), np.ones((g, g)))[:cv.h, :cv.w]; body = (cv.mat == c.body) | ((cv.mat == c.dark) & (plan != 'bug'))      # (an insect's legs are its dark parts, and stay smooth) marks come in patches, not as grain
    if plan in ('quad', 'biped', 'bird', 'seal', 'frog'):
        u = cv.X * .8 + cv.Y * 1.7
        cv.relit(body & ((u % (3.4 * k)) < 1.0) & (n > .5) & ((cv.X % (3.0 * k)) > 1.2 * k), -.15)
        cv.relit(body & (((u + 1.7 * k) % (3.4 * k)) < 1.0) & (n > .8) & ((cv.X % (3.0 * k)) < 1.4 * k), .10)
    elif plan == 'crab':                               # a shell is smooth: a few pits, no scales
        cv.relit(body & (n > .86) & (((cv.X + cv.Y * 2) % (2.6 * k)) < 1.0), -.12)
    elif plan in ('serpent', 'bug'):
        row = np.floor(cv.Y / (2.2 * k)); cv.relit(body & (((cv.X + (row % 2) * 1.5 * k) % (3.0 * k)) < 1.0) & (n > .25), -.14); cv.relit(body & ((cv.Y % (2.2 * k)) < 1.0) & (n > .5), -.10)

def _eye(c, x, y, style='dot'):
    cv = c.cv; x, y = int(x), int(y)
    if c.k >= 1.6: return _eye_big(c, x, y, style)
    if style == 'big2': style = 'big'
    if c.shut:
        e = rgb(c.eye); cv.px(x - 1, y + 1, e); cv.px(x, y + 1, e)
        if c.k >= .9: cv.px(x + 1, y + 1, e)
        return
    if c.glow:
        g = rgb(c.glow)
        cv.px(x, y, g, True); cv.px(x, y + 1, shade(g, -1), True)
        if style in ('big', 'round'): cv.px(x - 1, y, shade(g, 1), True); cv.px(x - 1, y + 1, g, True)
        return
    e = rgb(c.eye)
    if style == 'dot':
        cv.px(x, y, e); cv.px(x, y + 1, e)
        if c.k >= .9: cv.px(x + 1, y, e); cv.px(x + 1, y + 1, e); cv.px(x, y, (252, 250, 240))
    elif style == 'big':
        for dx in (-1, 0):
            for dy in (0, 1, 2): cv.px(x + dx, y + dy, e)
        cv.px(x - 1, y, (252, 250, 240))
    elif style == 'round':
        for dx in (-1, 0):
            for dy in (0, 1): cv.px(x + dx, y + dy, e)
        cv.px(x - 1, y, (252, 250, 240))
    elif style == 'angry':
        cv.px(x, y, e); cv.px(x, y + 1, e); cv.px(x - 1, y - 1, e); cv.px(x - 2, y - 2, e)
    elif style == 'slit':
        cv.px(x, y, (250, 214, 90)); cv.px(x - 1, y, (250, 214, 90)); cv.px(x, y + 1, e); cv.px(x - 1, y + 1, e); cv.px(x, y, e)

def limb(c, hx, hy, fx, fy, r0, r1, mat, bend=1.5, bias=0.0, foot=None, part=None):
    """Two-segment leg from hip to foot with a knee pushed sideways by `bend`."""
    cv = c.cv
    mx, my = (hx + fx) / 2, (hy + fy) / 2
    dx, dy = fx - hx, fy - hy; L = math.hypot(dx, dy) + 1e-6
    kx, ky = mx - dy / L * bend, my + dx / L * bend
    p = cv.cap(hx, hy, kx, ky, r0, (r0 + r1) / 2, mat, bias=bias, part=part)
    cv.cap(kx, ky, fx, fy, (r0 + r1) / 2, r1, mat, bias=bias, part=p)
    if foot == 'paw': cv.ell(fx + r1 * .7, fy - r1 * .15, r1 * 1.5, r1 * 1.0, mat, bias=bias, part=p)
    elif foot == 'hoof': cv.rect(fx - r1 - .2, fy - r1 * .9, fx + r1 + .6, fy + r1 * .9, c.hoof, .5 + bias, part=p)
    elif foot == 'claw':
        cv.ell(fx + r1 * .6, fy - r1 * .1, r1 * 1.5, r1 * .95, mat, bias=bias, part=p)
        cv.cap(fx + r1 * 1.6, fy + r1 * .2, fx + r1 * 2.6, fy + r1 * .6, .7, .4, c.acc, part=p)
    elif foot == 'web': cv.poly([(fx - r1, fy - r1 * .6), (fx + r1 * 2.8, fy + r1 * .8), (fx - r1, fy + r1 * .8)], mat, .5 + bias, part=p)
    return p

def horn(c, x, y, kind, sz, d=1):
    cv, k = c.cv, c.k; sz *= k
    if kind == 'short':
        cv.cap(x, y, x + d * sz * .35, y - sz, max(1.1, sz * .30), .5, c.acc)
    elif kind == 'long':
        p = cv.cap(x, y, x - d * sz * .5, y - sz * .9, max(1.1, sz * .22), sz * .16, c.acc)
        cv.cap(x - d * sz * .5, y - sz * .9, x - d * sz * 1.25, y - sz * 1.15, sz * .16, .5, c.acc, part=p)
    elif kind == 'single':
        cv.cap(x, y, x + d * sz * .95, y - sz * .95, max(1.1, sz * .22), .5, c.acc)
    elif kind == 'curl':
        # a ram's horn: up from the crown, back and down behind the ear, and forward again under it. It frames the face; it never sits on it.
        p = None; r = sz * .5; d = 1; ccx, ccy = x - d * r * .95, y + r * .2                 # always curls away to the left: the caller mirrors the other horn
        px_, py_ = x, y
        for i in range(1, 8):
            a = rad(-12 - i * 43); rr = r * (1 - i * .075)
            nx, ny = ccx + d * math.cos(a) * rr, ccy + math.sin(a) * rr
            p = cv.cap(px_, py_, nx, ny, max(.8, sz * .27 - (i - 1) * .028 * sz), max(.6, sz * .27 - i * .028 * sz), c.acc, part=p)
            px_, py_ = nx, ny
        if c.k >= 1.6:                                                    # growth rings
            sel = cv.part == p; ang = np.arctan2(cv.Y - ccy, (cv.X - ccx) * d); cv.lit[sel & ((ang % rad(24)) < rad(6))] -= .16
    elif kind == 'antler':
        p = cv.cap(x, y, x - d * sz * .25, y - sz * .9, max(1.0, sz * .14), sz * .1, c.acc)
        cv.cap(x - d * sz * .25, y - sz * .9, x - d * sz * .7, y - sz * 1.5, sz * .1, .5, c.acc, part=p)
        cv.cap(x - d * sz * .1, y - sz * .45, x + d * sz * .55, y - sz * .85, sz * .1, .5, c.acc, part=p)
        cv.cap(x - d * sz * .27, y - sz * .95, x + d * sz * .3, y - sz * 1.45, sz * .09, .5, c.acc, part=p)
        cv.cap(x - d * sz * .5, y - sz * 1.2, x - d * sz * 1.05, y - sz * 1.2, sz * .08, .5, c.acc, part=p)
    elif kind == 'crest':
        for i in range(3):
            cv.cap(x - d * i * sz * .3, y + i * sz * .12, x - d * (i * .3 + .35) * sz, y - sz * (1 - i * .22), max(1.0, sz * .2), .5, c.feat)

def ear(c, x, y, kind, sz, d=1):
    cv, k = c.cv, c.k; sz *= k
    if kind == 'point':
        cv.poly([(x - sz * .5, y + sz * .2), (x - d * sz * .15, y - sz * 1.1), (x + sz * .55, y + sz * .2)], c.body, .62)
        cv.px(x, y - sz * .25, c.cv.ramps[c.belly][2]) if sz >= 4 else None
    elif kind == 'round':
        p = cv.ell(x, y - sz * .3, sz * .6, sz * .6, c.body)
        if sz >= 4: cv.ell(x, y - sz * .25, sz * .28, sz * .28, c.belly, flat=.45, part=p)
    elif kind == 'long':
        p = cv.ell(x - d * sz * .35, y - sz * .9, sz * .36, sz * 1.15, c.body, rot=rad(-18 * d))
        if sz >= 4: cv.ell(x - d * sz * .33, y - sz * .85, sz * .14, sz * .7, c.belly, rot=rad(-18 * d), flat=.45, part=p)
    elif kind == 'floppy':
        cv.ell(x - d * sz * .2, y + sz * .5, sz * .42, sz * .85, c.dark, rot=rad(12 * d))
    elif kind == 'fin':
        cv.poly([(x, y + sz * .3), (x - d * sz * 1.0, y - sz * .9), (x - d * sz * .9, y - sz * .1), (x - d * sz * 1.2, y + sz * .4)], c.feat, .6)
    elif kind == 'stalk':                              # a snail's eye on its stalk
        tx_, ty_ = x + d * sz * .12, y - sz * 1.05; p = cv.cap(x, y + sz * .2, tx_, ty_, max(.8, sz * .13), max(.7, sz * .11), c.body)
        cv.ell(tx_, ty_, max(1.2, sz * .27), max(1.2, sz * .27), c.body, part=p); r_ = max(1, int(round(sz * .13)))
        for a_ in range(r_):
            for b_ in range(r_): cv.px(int(tx_ + sz * .05) + a_, int(ty_ - r_ / 2.0 + .5) + b_, rgb(c.eye))

def tail(c, x, y, kind, sz, ph=0.0):
    """Drawn before the body; (x, y) sits inside the rump so the base is hidden."""
    cv, k = c.cv, c.k; sz *= k; wag = math.sin(ph * TAU) * 1.4 * k
    if kind == 'stub': cv.ell(x - sz * .2, y - sz * .1, sz * .45, sz * .4, c.body)
    elif kind == 'bushy':
        p = cv.cap(x, y, x - sz * .7, y - sz * .35 + wag * .5, sz * .3, sz * .5, c.body)
        cv.ell(x - sz * 1.05, y - sz * .55 + wag, sz * .6, sz * .48, c.body, rot=rad(25), part=p)
        cv.ell(x - sz * 1.4, y - sz * .72 + wag, sz * .3, sz * .26, c.belly, rot=rad(25), part=p)
    elif kind in ('whip', 'club', 'spike', 'tuft', 'flame'):
        p = None; px_, py_ = x, y; n = 6
        for i in range(1, n + 1):
            t = i / n
            nx = x - sz * 1.45 * t; ny = y + math.sin(t * 2.6) * sz * .45 - t * t * sz * .75 + wag * t
            r0 = max(.7, sz * .26 * (1 - (t - 1 / n) * .78)); r1 = max(.6, sz * .26 * (1 - t * .78))
            p = cv.cap(px_, py_, nx, ny, r0, r1, c.body, part=p); px_, py_ = nx, ny
            if kind == 'spike' and i % 2 == 0: cv.cap(nx, ny - r1, nx - k, ny - r1 - 2.2 * k, .8, .4, c.acc, part=p)
        if kind == 'club': cv.ell(px_, py_, sz * .36, sz * .34, c.acc, part=p)
        if kind == 'tuft': cv.ell(px_ - sz * .1, py_ - sz * .05, sz * .34, sz * .28, c.feat, part=p)
        if kind == 'flame':
            cv.ell(px_ - sz * .1, py_ - sz * .2, sz * .34, sz * .46, c.feat, part=p)
            cv.ell(px_ - sz * .1, py_ - sz * .1, sz * .16, sz * .24, c.acc, flat=.95, part=p)
    elif kind == 'fan':
        cv.poly([(x, y), (x - sz * 1.3, y - sz * 1.0 + wag), (x - sz * 1.55, y - sz * .3 + wag), (x - sz * 1.35, y + sz * .35 + wag)], c.feat, grad=(.75, .4))
    elif kind == 'fluke':
        p = cv.cap(x, y, x - sz * 1.1, y + sz * .1 + wag, sz * .42, sz * .2, c.body)
        cv.poly([(x - sz * 1.0, y + sz * .1 + wag), (x - sz * 1.7, y - sz * .55 + wag), (x - sz * 1.45, y + sz * .15 + wag), (x - sz * 1.7, y + sz * .7 + wag)], c.feat, .55, part=p)

def back(c, x0, x1, ytop, kind, sz, body_cx=None, body_rx=None, body_ry=None, body_cy=None):
    cv, k = c.cv, c.k; sz *= k
    def top(xx):
        if body_cx is None: return ytop
        t = (xx - body_cx) / body_rx
        return body_cy - body_ry * math.sqrt(max(0.0, 1 - t * t))
    if kind == 'spikes':
        n = max(3, int((x1 - x0) / (3.2 * k)))
        for i in range(n):
            xx = x0 + (x1 - x0) * (i + .5) / n; yy = top(xx) + 1.2 * k
            hgt = sz * (0.7 + 0.5 * math.sin((i + .5) / n * math.pi))
            cv.poly([(xx - 1.7 * k, yy), (xx - .6 * k, yy - hgt), (xx + 1.7 * k, yy)], c.feat, .62)
    elif kind == 'plates':
        n = max(3, int((x1 - x0) / (4.5 * k)))
        for i in range(n):
            xx = x0 + (x1 - x0) * (i + .5) / n; yy = top(xx) + 1.5 * k
            hgt = sz * (0.6 + 0.6 * math.sin((i + .5) / n * math.pi))
            cv.poly([(xx - 2.3 * k, yy), (xx - 1.5 * k, yy - hgt * .8), (xx, yy - hgt), (xx + 1.5 * k, yy - hgt * .8), (xx + 2.3 * k, yy)], c.feat, grad=(.8, .45))
    elif kind == 'mane':
        n = max(3, int((x1 - x0) / (3 * k)))
        for i in range(n):
            xx = x0 + (x1 - x0) * (i + .5) / n; yy = top(xx) + .8 * k
            cv.ell(xx, yy - sz * .15, 2.3 * k, sz * .55, c.feat, rot=rad(-20))
    elif kind == 'crystal':
        for i, t in enumerate((.25, .55, .8)):
            xx = x0 + (x1 - x0) * t; yy = top(xx) + 1.5 * k; hgt = sz * (1.0, 1.4, .8)[i]; lean = (-1.5, .5, 2)[i] * k
            cv.poly([(xx - 1.8 * k, yy), (xx - 1.2 * k + lean, yy - hgt * .75), (xx + lean, yy - hgt), (xx + 1.4 * k + lean, yy - hgt * .7), (xx + 1.9 * k, yy)], c.feat, grad=(.95, .35))
    elif kind == 'moss':
        n = max(3, int((x1 - x0) / (4 * k)))
        for i in range(n):
            xx = x0 + (x1 - x0) * (i + .5) / n; yy = top(xx) + 1.0 * k
            cv.ell(xx, yy, 2.8 * k, sz * .42, c.feat)
    elif kind == 'fins':
        xx = (x0 + x1) / 2; yy = top(xx) + 1.5 * k
        cv.poly([(xx - sz * .9, yy), (xx - sz * .6, yy - sz * 1.1), (xx + sz * .2, yy - sz * .5), (xx + sz * .9, yy)], c.feat, grad=(.8, .45))
    elif kind == 'hump':
        xx = (x0 + x1) / 2; cv.ell(xx, top(xx) + .8 * k, sz * .9, sz * .7, c.body)

def wing(c, x, y, kind, sz, ph=0.0, far=False):
    cv, k = c.cv, c.k; sz *= k
    flap = math.sin(ph * TAU) * .35
    b = -.22 if far else 0.0
    if kind == 'bat':
        a = rad(-118) - flap; L = sz * 1.05
        wx, wy = x + math.cos(a) * L - sz * .25, y + math.sin(a) * L
        tips = []
        for b_, ll in ((178, 1.0), (140, 1.05), (104, .92)):
            bb = rad(b_) - flap * .6
            tips.append((wx + math.cos(bb) * L * ll, wy + math.sin(bb) * L * ll))
        pts = [(x, y), (wx, wy)]
        for i_, tp in enumerate(tips):
            pts.append(tp)
            if i_ < 2:
                nx_, ny_ = tips[i_ + 1]
                pts.append(((tp[0] + nx_) / 2 * .8 + wx * .2, (tp[1] + ny_) / 2 * .8 + wy * .2))
        pts.append((x - sz * .1, y + sz * .3))
        p = cv.poly(pts, c.feat, grad=(.74 + b, .38 + b))
        cv.cap(x, y, wx, wy, max(.9, sz * .1), max(.8, sz * .08), c.body, bias=b, part=p)
        for tp in tips: cv.cap(wx, wy, tp[0], tp[1], .75, .5, c.body, bias=b - .08, part=p)
    elif kind == 'feather':
        a = rad(-150) + flap * 1.2; L = sz * 1.2
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        p = cv.poly([(x + sz * .2, y), (x - sz * .1, y - sz * .45), (ex, ey), (ex - sz * .25, ey + sz * .55), (x - sz * .55, y + sz * .5)], c.feat, grad=(.8 + b, .4 + b))
        for i in range(3):
            t = .35 + i * .25
            fx_, fy_ = x + (ex - x) * t - sz * .1, y + (ey - y) * t + sz * .5
            cv.cap(x + (ex - x) * t, y + (ey - y) * t, fx_ - sz * .15, fy_, max(.8, sz * .1), .6, c.pat, bias=b, part=p)
    elif kind == 'bug':
        a = rad(-150) + flap; L = sz * 1.3
        cv.ell(x + math.cos(a) * L * .5, y + math.sin(a) * L * .5, L * .55, sz * .26, c.belly, rot=a, flat=.85 + b)

def head(c, x, y, P, ph_bob=0):
    """Head + snout + ears + horns + face. Returns the head part id."""
    cv, k = c.cv, c.k
    hr = P['head'] * k; hh = hr * P.get('head_h', .85)
    sn = P.get('snout', 3) * k; sh = P.get('snout_h', .5) * hr
    ek, es = P.get('ears', 'none'), P.get('ear', 4)
    hk, hs = P.get('horns', 'none'), P.get('horn', 5)
    if ek != 'none' and ek != 'fin': ear(c, x - hr * .45, y - hh * .62, ek, es * .85, 1)   # far ear
    if hk in ('long', 'antler', 'curl', 'short') and P.get('horn_pair', True):
        horn(c, x - hr * .05, y - hh * .72, hk, hs * .85)
    p = cv.ell(x, y, hr, hh, c.body, belly=c.belly if P.get('chin', True) else None, cut=.55)
    if sn > 0:
        sy = y + hh * .28
        cv.cap(x + hr * .45, sy, x + hr * .55 + sn, sy + P.get('snout_drop', .4) * k, sh, max(1.0, sh * P.get('snout_taper', .75)), c.belly if P.get('muzzle') else c.body, part=p)
        nx_, ny_ = x + hr * .55 + sn + max(1.0, sh * .75) - .8, sy - sh * .15
        if P.get('nose', True): cv.px(nx_, ny_, rgb(c.eye))
        if P.get('tusk'): cv.cap(x + hr * .5 + sn * .55, sy + sh * .5, x + hr * .5 + sn * .8, sy - sh * .9, .9 * k, .5, c.acc, part=p)
        if P.get('beak'):
            cv.poly([(x + hr * .5, sy - sh), (x + hr * .6 + sn + 1.5 * k, sy + sh * .3), (x + hr * .5, sy + sh)], c.acc, grad=(.8, .45), part=p)
        if P.get('fang'): cv.px(x + hr * .6 + sn * .5, sy + sh + .6, (250, 246, 232))
        if P.get('open'):
            cv.cap(x + hr * .5, sy + sh * .9, x + hr * .5 + sn * .9, sy + sh * 1.5 + 1.2 * k, max(.9, sh * .5), max(.7, sh * .35), c.belly if P.get('muzzle') else c.body, part=p)
            for i_ in range(max(2, int(sn * .8))): cv.px(x + hr * .55 + i_, sy + sh * .95, (60, 20, 30))
            cv.px(x + hr * .5 + sn * .7, sy + sh * .95, (250, 246, 232))
    ex, ey = x + hr * P.get('eye_x', .3), y - hh * P.get('eye_y', .18)
    eye(c, ex, ey, P.get('eye', 'dot'))
    if P.get('brow'): cv.px(ex - 1, ey - 1, cv.outs[c.body]); cv.px(ex, ey - 1, cv.outs[c.body]) if P.get('eye', 'dot') == 'big' else None
    if ek != 'none': ear(c, x - hr * .1, y - hh * .72, ek, es, 1)
    if hk != 'none': horn(c, x + hr * (.25 if hk in ('single', 'short') else .12), y - hh * .78, hk, hs)
    if P.get('mask'): cv.repaint((cv.part == p) & (cv.X > x - hr * .1) & (cv.Y < y + hh * .2), c.pat, only=c.body)
    if P.get('cheek'): cv.ell(x - hr * .55, y + hh * .35, hr * .5, hh * .5, c.feat, part=p)
    return p

def patterns(c, P, bx, by, brx, bry, parts):
    cv, k = c.cv, c.k; pt = P.get('pattern', 'none')
    sel = np.isin(cv.part, parts)
    if pt == 'stripes':
        cv.repaint(sel & (((cv.X - bx + (cv.Y - by) * .45) % (5.0 * k)) < 1.6 * k) & (cv.Y < by + bry * .25), c.pat, only=c.body)
    elif pt == 'spots':
        rs = np.random.RandomState(P.get('seed', 7))
        for _ in range(int(7 * k * k) + 3):
            sx, sy = bx + rs.uniform(-brx * .8, brx * .8), by + rs.uniform(-bry * .8, bry * .2); r = rs.uniform(.9, 1.9) * k
            cv.repaint(sel & (((cv.X - sx) ** 2 + (cv.Y - sy) ** 2) < r * r), c.pat, only=c.body)
    elif pt == 'saddle':
        cv.repaint(sel & (cv.Y < by - bry * .25) & (abs(cv.X - bx) < brx * .7), c.pat, only=c.body)
    elif pt == 'bands':
        cv.repaint(sel & (((cv.X - bx) % (6.0 * k)) < 2.2 * k), c.pat, only=c.body)

# --------------------------------------------------------------------------
def quad(c, P, kind, t):
    cv, k = c.cv, c.k
    bl, bh = P['bl'] * k, P['bh'] * k; leg = P['leg'] * k; lt = P['lt'] * k
    walk = kind == 'walk'; ph = t
    bob = (round(abs(math.sin(ph * TAU))) if walk else (1 if t >= .5 else 0)) * (0 if P.get('nobob') else 1)
    cx = c.W * P.get('cx', .44); cy = c.gy - leg - bh * .82 + bob
    fy = c.gy - lt * .5
    sw, lf = (P.get('stride', 3.2) * k, 2.2 * k) if walk else (0, 0)
    def foot(p0, x):
        a = (ph + p0) * TAU
        return x + sw * math.cos(a), fy - max(0, math.sin(a)) * lf
    hipb, hipf = cx - bl * .62, cx + bl * .62
    ft = P.get('feet', 'paw'); bend = P.get('bend', 1.6) * k
    wk = P.get('wings', 'none')
    # far side
    fx_, fy_ = foot(.5, hipb - 1.2 * k); limb(c, hipb + .5 * k, cy + bh * .2, fx_, fy_, lt * 1.1, lt * .8, c.dark, -bend, -.12, ft)
    fx_, fy_ = foot(0, hipf + 2.2 * k); limb(c, hipf + 1.2 * k, cy + bh * .2, fx_, fy_, lt * 1.05, lt * .8, c.dark, bend * .6, -.12, ft)
    if wk != 'none': wing(c, cx + bl * .15, cy - bh * .45, wk, P.get('wing', 12), ph + .08, far=True)
    tail(c, cx - bl * .78, cy - bh * .1, P.get('tail', 'none'), P.get('tail_sz', 7), ph if walk else t * .5)
    # torso
    body = cv.ell(cx, cy, bl, bh, c.body, belly=c.belly, cut=P.get('belly_cut', .38), rot=rad(P.get('tilt', 0)))
    parts = [body]
    if P.get('chest'): parts.append(cv.ell(cx + bl * .55, cy - bh * .12, bl * .55, bh * 1.08, c.body, belly=c.belly, cut=.5, part=body))
    if P.get('rump'): parts.append(cv.ell(cx - bl * .55, cy - bh * .05, bl * .55, bh * 1.05, c.body, belly=c.belly, cut=.5, part=body))
    patterns(c, P, cx, cy, bl, bh, parts)
    bk = P.get('back', 'none')
    if bk == 'shell':
        sp = cv.ell(cx - bl * .05, cy - bh * .25, bl * .98, bh * 1.05, c.feat)
        cv.repaint((cv.part == sp) & (cv.Y > cy + bh * .28), c.belly)
        cv.relit((cv.part == sp) & (((cv.X - cx) % (5 * k)) < 1.0) & (cv.Y < cy + bh * .2), -.22)
        cv.relit((cv.part == sp) & (abs(cv.Y - (cy - bh * .35)) < .6), -.22)
    elif bk != 'none':
        back(c, cx - bl * .75, cx + bl * .6, cy - bh, bk, P.get('back_sz', 4), cx, bl, bh, cy)
    # near legs
    fx_, fy_ = foot(0, hipb - .2 * k); limb(c, hipb, cy + bh * .25, fx_, fy_, lt * 1.3, lt * .9, c.body, -bend, 0, ft)
    fx_, fy_ = foot(.5, hipf + 1.0 * k); limb(c, hipf, cy + bh * .25, fx_, fy_, lt * 1.2, lt * .9, c.body, bend * .6, 0, ft)
    if P.get('socks'):
        cv.repaint((cv.Y > c.gy - leg * .45) & (cv.mat == c.body), c.pat)
    # neck + head
    na = rad(P.get('neck_ang', 35)); nl = P.get('neck', 5) * k
    nx0, ny0 = cx + bl * .7, cy - bh * .25
    hx, hy = nx0 + math.cos(na) * nl, ny0 - math.sin(na) * nl + (0 if walk else (0 if t < .5 else 0))
    nw = P.get('neck_w', bh * .62 / k) * k
    cv.cap(nx0 - 1.5 * k, ny0 + .5 * k, hx, hy, nw, nw * .82, c.body, part=body)
    if bk == 'mane': back(c, nx0 - 3 * k, hx, min(ny0, hy) - nw, 'mane', P.get('back_sz', 4) * .9)
    if P.get('ruff'): cv.ell(nx0 + 1.2 * k, ny0 + 1.0 * k, nw * 1.35, nw * 1.5, c.feat)
    head(c, hx + P['head'] * k * .35, hy - (1 if (not walk and t >= .5 and not P.get('nobob')) else 0) * 0, P)
    if wk != 'none': wing(c, cx + bl * .05, cy - bh * .5, wk, P.get('wing', 12), ph)

def biped(c, P, kind, t):
    cv, k = c.cv, c.k
    tw, th = P['tw'] * k, P['th'] * k; leg = P['leg'] * k; lt = P['lt'] * k
    walk = kind == 'walk'; ph = t
    bob = round(abs(math.sin(ph * TAU))) if walk else (1 if t >= .5 else 0)
    lean = rad(P.get('lean', 0))
    cx = c.W * P.get('cx', .46); cy = c.gy - leg - th * .8 + bob
    fy = c.gy - lt * .5
    sw, lf = (P.get('stride', 3) * k, 2.0 * k) if walk else (0, 0)
    ft = P.get('feet', 'paw')
    def foot(p0, x):
        a = (ph + p0) * TAU
        return x + sw * math.cos(a), fy - max(0, math.sin(a)) * lf
    hx_, hy_ = cx - math.sin(lean) * th * .2, cy + th * .55
    wk = P.get('wings', 'none')
    fx_, fy_ = foot(.5, hx_ + 1.5 * k); limb(c, hx_ + 1.0 * k, hy_, fx_, fy_, lt * 1.15, lt * .8, c.dark, P.get('bend', 1.5) * k, -.12, ft)
    if wk != 'none': wing(c, cx - tw * .2, cy - th * .35, wk, P.get('wing', 12), ph + .08, far=True)
    tail(c, cx - tw * .55 - math.sin(lean) * th * .3, cy + th * .45, P.get('tail', 'none'), P.get('tail_sz', 7), ph if walk else t * .5)
    aw = P.get('arm', 6) * k; ar = P.get('arm_r', 1.4) * k
    sx_, sy_ = cx + math.sin(lean) * th * .55 + tw * .1, cy - th * .45
    asw = math.sin(ph * TAU) * 2.2 * k if walk else 0
    if aw > 0: limb(c, sx_ + 1.2 * k, sy_, sx_ + 2.5 * k - asw + aw * .5, sy_ + aw, ar, ar * .85, c.dark, -1.2 * k, -.12, 'paw' if P.get('hands', True) else None)
    body = cv.ell(cx, cy, tw, th, c.body, belly=c.belly, cut=P.get('belly_cut', .3), rot=lean)
    if P.get('belly_front'): cv.repaint((cv.part == body) & (cv.X > cx + tw * .15) & (cv.Y > cy - th * .5), c.belly)
    patterns(c, P, cx, cy, tw, th, [body])
    bk = P.get('back', 'none')
    if bk == 'shell':
        sp = cv.ell(cx - tw * .45, cy - th * .05, tw * .7, th * .95, c.feat, rot=lean)
        cv.relit((cv.part == sp) & (((cv.Y - cy) % (4.5 * k)) < 1.0), -.22)
    elif bk != 'none':
        back(c, cx - tw * .9, cx + tw * .1, cy - th, bk, P.get('back_sz', 4), cx, tw, th, cy)
    fx_, fy_ = foot(0, hx_ - .5 * k); limb(c, hx_ - .5 * k, hy_, fx_, fy_, lt * 1.3, lt * .9, c.body, P.get('bend', 1.5) * k, 0, ft)
    nl = P.get('neck', 2) * k; na = rad(P.get('neck_ang', 70))
    nx0, ny0 = cx + math.sin(lean) * th * .8, cy - th * .75
    hx, hy = nx0 + math.cos(na) * nl, ny0 - math.sin(na) * nl
    if nl > 1.5 * k: cv.cap(nx0, ny0 + k, hx, hy, P.get('neck_w', 2.5) * k, P.get('neck_w', 2.5) * k * .85, c.body, part=body)
    if P.get('ruff'): cv.ell(nx0, ny0 + 1.5 * k, tw * .85, th * .35, c.feat)
    head(c, hx + P['head'] * k * .2, hy - P['head'] * k * P.get('head_h', .85) * .55, P)
    if aw > 0:
        p = limb(c, sx_ - .8 * k, sy_ + .5 * k, sx_ + .8 * k + asw + aw * .5, sy_ + aw, ar * 1.1, ar * .9, c.body, -1.2 * k, 0, 'paw' if P.get('hands', True) else None)
        if P.get('claws'):
            ex_, ey_ = sx_ + .8 * k + asw + aw * .5, sy_ + aw
            cv.cap(ex_ + ar, ey_, ex_ + ar + 2.2 * k, ey_ + 1.2 * k, .8, .4, c.acc, part=p)
    if wk != 'none': wing(c, cx - tw * .3, cy - th * .4, wk, P.get('wing', 12), ph)

def bird(c, P, kind, t):
    cv, k = c.cv, c.k
    bl, bh = P['bl'] * k, P['bh'] * k; leg = P['leg'] * k
    walk = kind == 'walk'; ph = t
    bob = round(abs(math.sin(ph * TAU))) if walk else (1 if t >= .5 else 0)
    cx = c.W * .45; cy = c.gy - leg - bh * .8 + bob; tilt = rad(P.get('tilt', -18))
    sw, lf = (2.6 * k, 2.0 * k) if walk else (0, 0)
    lr = max(.75, P.get('lt', .9) * k)
    def leg_(p0, x, mat, bias):
        a = (ph + p0) * TAU; fx_, fy_ = x + sw * math.cos(a), c.gy - .6 - max(0, math.sin(a)) * lf
        p = limb(c, x - .5 * k, cy + bh * .5, fx_, fy_, lr, lr, mat, -1.2 * k, bias)
        cv.cap(fx_, fy_, fx_ + 2.6 * k, fy_ + .2, lr, .6, mat, bias=bias, part=p)
        cv.cap(fx_, fy_, fx_ - 1.5 * k, fy_ + .2, lr, .6, mat, bias=bias, part=p)
    leg_(.5, cx + 1.5 * k, c.acc, -.2)
    tail(c, cx - bl * .7, cy + bh * .05, P.get('tail', 'fan'), P.get('tail_sz', 6), ph if walk else t * .5)
    body = cv.ell(cx, cy, bl, bh, c.body, belly=c.belly, cut=P.get('belly_cut', .2), rot=tilt)
    if P.get('breast'): cv.repaint((cv.part == body) & (cv.X > cx + bl * .2), c.belly)
    patterns(c, P, cx, cy, bl, bh, [body])
    leg_(0, cx - .5 * k, c.acc, 0)
    nl = P.get('neck', 3) * k; na = rad(P.get('neck_ang', 60))
    nx0, ny0 = cx + bl * .62, cy - bh * .45
    hx, hy = nx0 + math.cos(na) * nl, ny0 - math.sin(na) * nl
    cv.cap(nx0 - k, ny0 + k, hx, hy, P.get('neck_w', 3) * k, P.get('neck_w', 3) * k * .8, c.body, part=body)
    head(c, hx + P['head'] * k * .25, hy - P['head'] * k * .2, P)
    # folded / flapping wing on the flank
    wsz = P.get('wing', 8) * k; flap = (math.sin(ph * TAU) * .5 if walk else 0) - (.0 if t < .5 else .08)
    wa = rad(160) + tilt - flap
    wx, wy = cx + bl * .15, cy - bh * .2
    ex, ey = wx + math.cos(wa) * wsz * 1.25, wy - math.sin(wa) * wsz * 1.25 * -1 * -1
    ey = wy + math.sin(-wa) * wsz * 1.25 * -1
    ey = wy - math.sin(wa) * wsz * .9 + wsz * .25
    wp = cv.ell((wx + ex) / 2, (wy + ey) / 2 + wsz * .1, wsz * .82, wsz * .46, c.feat, rot=math.atan2(ey - wy, ex - wx))
    cv.cap(ex + wsz * .3, ey + wsz * .1, ex - wsz * .25, ey + wsz * .28, max(.8, wsz * .14), .6, c.pat, part=wp)
    cv.cap(ex + wsz * .55, ey + wsz * .3, ex + wsz * .05, ey + wsz * .5, max(.8, wsz * .14), .6, c.pat, part=wp)

def serpent(c, P, kind, t):
    cv, k = c.cv, c.k
    L = P.get('len', 34) * k; r0 = P.get('r', 4) * k; amp = P.get('amp', 4.5) * k
    ph = t if kind == 'walk' else t * .25
    x_tail = c.W * .08; rise = P.get('rise', 10) * k
    pts = []
    n = 26
    for i in range(n + 1):
        u = i / n
        x = x_tail + u * L * .78
        base = c.gy - r0 * .95
        y = base - max(0, (u - .62) / .38) ** 1.6 * rise + math.sin(u * P.get('waves', 2.2) * TAU - ph * TAU) * amp * (1 - max(0, (u - .7) / .3)) * (.35 + .65 * min(1, u * 3))
        y = min(y, base)
        r = r0 * (0.28 + 0.72 * min(1, u * 2.4)) * (1.0 if u < .9 else 1 - (u - .9) * 1.2)
        pts.append((x, y, r))
    body = None
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        body = cv.cap(a[0], a[1], b[0], b[1], a[2], b[2], c.body, part=body)
    sel = cv.part == body
    gap_ = L * .78 / n
    for a in pts:   # belly band along the underside
        cv.repaint(sel & (abs(cv.X - a[0]) < max(1.2, gap_ * .55 + .5)) & (cv.Y > a[1] + a[2] * .35), c.belly)
    pt = P.get('pattern', 'bands')
    if pt == 'bands':
        for i in range(2, len(pts) - 3, 4):
            a = pts[i]; cv.repaint(sel & (abs(cv.X - a[0]) < 1.3 * k) & (cv.Y <= a[1] + a[2] * .35), c.pat, only=c.body)
    elif pt == 'diamond':
        for i in range(2, len(pts) - 3, 3):
            a = pts[i]; cv.repaint(sel & ((abs(cv.X - a[0]) + abs(cv.Y - (a[1] - a[2] * .35))) < 1.6 * k), c.pat, only=c.body)
    if pt not in ('bands', 'diamond'):
        for i in range(3, len(pts) - 2, 2):
            a = pts[i]; cv.relit(sel & (abs(cv.X - a[0]) < .6) & (cv.Y <= a[1] + a[2] * .35), -.2)
    bk = P.get('back', 'none')
    if bk in ('spikes', 'fins'):
        for i in range(4, len(pts) - 4, 3):
            a = pts[i]; cv.poly([(a[0] - 1.6 * k, a[1] - a[2] + 1), (a[0] - .8 * k, a[1] - a[2] - P.get('back_sz', 3) * k), (a[0] + 1.6 * k, a[1] - a[2] + 1)], c.feat, .65)
    hx, hy, hr = pts[-1]
    if P.get('hood'):
        cv.ell(hx - 2.5 * k, hy + 1.5 * k, P['head'] * k * .9, P['head'] * k * 1.5, c.body, belly=c.pat, cut=-.2, part=body)
    head(c, hx + P['head'] * k * .35, hy - .5 * k, P)

def blob(c, P, kind, t):
    cv, k = c.cv, c.k
    r = P.get('r', 11) * k
    sq = (math.sin(t * TAU) * .16 if kind == 'walk' else (.05 if t >= .5 else 0))
    rx, ry = r * (1 + sq), r * P.get('tall', .82) * (1 - sq)
    cx = c.W * .5; cy = c.gy - ry * .78
    hop = max(0, -math.sin(t * TAU)) * 3 * k if kind == 'walk' else 0
    cy -= hop
    hk = P.get('horns', 'none')
    if hk != 'none': horn(c, cx - rx * .35, cy - ry * .75, hk, P.get('horn', 5))
    if P.get('shell'):
        sx_, sy_ = cx - rx * .3, cy - ry * .55; sr = rx * .8
        sp = cv.ell(sx_, sy_, sr, sr * .95, c.feat)
        d_ = np.sqrt((cv.X - sx_) ** 2 + (cv.Y - sy_) ** 2); a_ = np.arctan2(cv.Y - sy_, cv.X - sx_)
        cv.repaint((cv.part == sp) & (((d_ - a_ * sr * .12) % (sr * .5)) < 1.0), c.pat)
    body = cv.ell(cx, cy, rx, ry, c.body, belly=c.belly, cut=.62)
    base = cv.ell(cx, cy + ry * .45, rx * 1.06, ry * .5, c.body, belly=c.belly, cut=.3, part=body)
    cv.mat[(cv.Y > c.gy - hop) & (cv.part == body)] = -1
    patterns(c, P, cx, cy, rx, ry, [body])
    if P.get('core'):
        cp = cv.ell(cx - rx * .42, cy + ry * .30, rx * .26, ry * .26, c.feat, part=body)                    # the core: low and to the rear, where nobody takes it for an eye
        cv.ell(cx - rx * .46, cy + ry * .25, rx * .11, ry * .10, c.feat, flat=.9, part=body)
    cv.ell(cx - rx * .45, cy - ry * .5, rx * .22, ry * .14, c.body, flat=.99, rot=rad(-25), part=body)   # wet highlight
    bk = P.get('back', 'none')
    if bk != 'none': back(c, cx - rx * .7, cx + rx * .5, cy - ry, bk, P.get('back_sz', 4), cx, rx, ry, cy)
    if hk != 'none': horn(c, cx + rx * .3, cy - ry * .8, hk, P.get('horn', 5))
    ek = P.get('ears', 'none')
    if ek != 'none':
        if ek == 'stalk': ear(c, cx + rx * .42, cy - ry * .62, ek, P.get('ear', 4)); ear(c, cx + rx * .74, cy - ry * .5, ek, P.get('ear', 4))
        else: ear(c, cx - rx * .4, cy - ry * .78, ek, P.get('ear', 4)); ear(c, cx + rx * .35, cy - ry * .82, ek, P.get('ear', 4))
    es = P.get('eye', 'big'); es = 'big2' if es == 'big' else es
    if ek != 'stalk': eye(c, cx + rx * .12, cy - ry * .12, es); eye(c, cx + rx * .62, cy - ry * .12, es)
    if P.get('mouth', True):
        mx, my = int(cx + rx * .36), int(cy + ry * .3)
        cv.px(mx, my, cv.outs[c.body]); cv.px(mx + 1, my, cv.outs[c.body])
    if P.get('drip'):
        cv.cap(cx - rx * .8, cy + ry * .1, cx - rx * .95, c.gy - 1 - hop, 1.3 * k, 1.0 * k, c.body, part=body)

def bug(c, P, kind, t):
    cv, k = c.cv, c.k
    al, ah = P.get('al', 10) * k, P.get('ah', 7) * k
    legs = P.get('legs', 3); leg = P.get('leg', 6) * k
    walk = kind == 'walk'; ph = t
    bob = (1 if (not walk and t >= .5) else 0)
    cx = c.W * .42; cy = c.gy - leg * .72 - ah * .55 + bob
    tx = cx + al * .95
    lr = max(.8, P.get('lt', 1.0) * k)
    tl_ = P.get('tl', 4.5) * k; thh_ = P.get('thh', 4.2) * k; spider = legs >= 4
    def legset(mat, bias, off, phase0):
        """Legs spring from under the thorax and fan out fore and aft, each with a knee: they frame the body instead of crossing it."""
        for i in range(legs):
            u = (i + .5) / legs
            ax_ = tx + (u - .5) * tl_ * (1.9 if spider else 1.5) + off; ay_ = cy + ah * .12 + thh_ * .5
            a = (ph + phase0 + (i % 2) * .5) * TAU
            s_ = (2.2 * k * math.cos(a)) if walk else 0; l_ = (max(0, math.sin(a)) * 1.8 * k) if walk else 0
            fan = rad(-62 + 118 * u) if spider else rad(-50 + 96 * u); reach = leg * (1.5 if spider else 1.05)
            fx_, fy_ = ax_ + math.sin(fan) * reach + s_, c.gy - .6 - l_
            kx, ky = ax_ + math.sin(fan) * reach * (.55 if spider else .5) + s_ * .4, ay_ - leg * (.62 if spider else .12) - l_ * .5
            lr_ = lr * (.78 if spider else 1.0); p = cv.cap(ax_, ay_, kx, ky, lr_ * 1.15, lr_, mat, bias=bias)
            cv.cap(kx, ky, fx_, fy_, lr_, max(.6, lr_ * .5), mat, bias=bias, part=p)
    legset(c.dark, -.22, 1.6 * k, .25)
    if P.get('stinger'):
        R = P.get('tail_sz', 8) * k; ccx, ccy = cx - al * .55, cy - ah * .4 - R
        p = None; px_, py_ = cx - al * .6, cy - ah * .1; sway = (math.sin(t * TAU) * .12 if walk else (.06 if t >= .5 else 0))
        for i in range(0, 9):
            th = rad(100 + i * 27) + sway
            nx, ny = ccx + math.cos(th) * R, ccy + math.sin(th) * R
            rr = max(1.3, 2.3 * k - i * .1 * k)
            p = cv.cap(px_, py_, nx, ny, rr, rr, c.body, part=p); px_, py_ = nx, ny
        cv.ell(px_, py_, 2.3 * k, 2.1 * k, c.feat, part=p)
        cv.cap(px_ + 1.2 * k, py_ + .8 * k, px_ + 3.4 * k, py_ + 3.2 * k, 1.1 * k, .4, c.acc, part=p)
    wk = P.get('wings', 'none')
    if wk != 'none': wing(c, cx + al * .5, cy - ah * .5, 'bug', P.get('wing', 11), ph * 2 + .2, far=True)
    legset(c.dark, 0, 0, 0)
    ab = cv.ell(cx, cy, al, ah, c.feat if P.get('shell', True) else c.body, belly=c.belly, cut=.55, rot=rad(P.get('tilt', -6)))
    if P.get('shell', True):
        cv.relit((cv.part == ab) & (abs((cv.Y - cy) + (cv.X - cx) * .1 + ah * .15) < .6) & (cv.X < cx + al * .7), -.25)
    patterns(c, dict(P, pattern=P.get('pattern', 'none')), cx, cy, al, ah, [ab])
    if P.get('pattern') in ('spots', 'stripes', 'bands'):
        cv.repaint((cv.part == ab) & (cv.mat == c.pat) & False, c.pat)
    th_ = cv.ell(tx, cy + ah * .12, P.get('tl', 4.5) * k, P.get('thh', 4.2) * k, c.body, belly=c.belly, cut=.5)
    bk = P.get('back', 'none')
    if bk != 'none': back(c, cx - al * .7, cx + al * .6, cy - ah, bk, P.get('back_sz', 3), cx, al, ah, cy)
    if wk != 'none': wing(c, cx + al * .45, cy - ah * .55, 'bug', P.get('wing', 11), ph * 2)
    hx, hy = tx + P.get('tl', 4.5) * k * .8 + P['head'] * k * .5, cy + ah * .2
    if P.get('antenna', True):
        for d_ in (0, 1):
            cv.cap(hx, hy - P['head'] * k * .5, hx + (3 + d_ * 2.5) * k, hy - (6.5 - d_ * 1.5) * k - (bob), .7, .5, c.dark if d_ == 0 else c.body, part=th_)
    head(c, hx, hy, P)
    if P.get('mandible'):
        hr = P['head'] * k
        cv.cap(hx + hr * .6, hy + hr * .35, hx + hr * .9 + 3.2 * k, hy + hr * .2 + 1.4 * k, 1.0 * k, .5, c.acc)
        cv.cap(hx + hr * .5, hy + hr * .1, hx + hr * .9 + 3.4 * k, hy - hr * .35, 1.0 * k, .5, c.acc)
    if P.get('pincer'):
        hr = P['head'] * k
        p = cv.cap(tx, cy + ah * .25, hx + hr + 2.5 * k, hy - hr * .2, 1.3 * k, 1.5 * k, c.body)
        ex_, ey_ = hx + hr + 3.5 * k, hy - hr * .3
        cv.ell(ex_, ey_, 3.0 * k, 2.2 * k, c.acc, part=p)
        cv.mat[(cv.part == p) & (cv.X > ex_ + .3 * k) & (abs(cv.Y - ey_ - .2) < .6)] = -1

def crab(c, P, kind, t):
    cv, k = c.cv, c.k
    rx, ry = P.get('rx', 12) * k, P.get('ry', 7) * k
    walk = kind == 'walk'; ph = t
    bob = 1 if (not walk and t >= .5) else 0
    cx = c.W * .5; cy = c.gy - ry * .7 - P.get('leg', 5) * k * .55 + bob
    lr = max(.9, 1.2 * k)
    for side in (-1, 1):
        for i in range(P.get('legs', 3)):
            a = (ph + i * .33 + (0 if side > 0 else .5)) * TAU
            s_ = math.cos(a) * 1.6 * k if walk else 0; l_ = max(0, math.sin(a)) * 1.6 * k if walk else 0
            bx_ = cx + side * rx * (.45 + i * .14)
            kx, ky = bx_ + side * (5 + i * 1.5) * k, cy - (1 + i) * k * .6
            fx_, fy_ = bx_ + side * (7.5 + i * 2.2) * k + s_, c.gy - .6 - l_
            p = cv.cap(bx_, cy + ry * .2, kx, ky, lr * 1.1, lr, c.dark if i % 2 else c.body, bias=-.08)
            cv.cap(kx, ky, fx_, fy_, lr, .6, c.dark if i % 2 else c.body, bias=-.08, part=p)
    body = cv.ell(cx, cy, rx, ry, c.body, belly=c.belly, cut=.45)
    patterns(c, P, cx, cy, rx, ry, [body])
    bk = P.get('back', 'none')
    if bk != 'none': back(c, cx - rx * .7, cx + rx * .7, cy - ry, bk, P.get('back_sz', 4), cx, rx, ry, cy)
    cw = P.get('claw', 5) * k; snap = (math.sin(t * TAU) * .8 * k) if not walk else 0
    for side, big in ((-1, P.get('claw_l', 1.0)), (1, P.get('claw_r', 1.0))):
        ax, ay = cx + side * rx * .8, cy + ry * .05
        ex_, ey_ = cx + side * (rx + cw * .9), cy - ry * .9 - (snap if side > 0 else -snap)
        p = cv.cap(ax, ay, ex_, ey_, 1.6 * k, 1.5 * k, c.body)
        cv.ell(ex_ + side * cw * .15 * big, ey_ - cw * .35 * big, cw * .62 * big, cw * .74 * big, c.acc, part=p)
        nx_ = ex_ + side * cw * .15 * big
        cv.mat[(cv.part == p) & (abs(cv.X - nx_ + side * .5) < .6) & (cv.Y < ey_ - cw * .45 * big)] = -1
    er = max(1.5, .8 * k); sr = max(.9, .42 * k); pu = max(1, int(round(k * .55)))                # stalks, eyes and mouth keep their share of the crab at any size
    for side in (-1, 1):
        ex_, ey_ = cx + side * rx * .32, cy - ry * .95
        p = cv.cap(cx + side * rx * .28, cy - ry * .5, ex_, ey_ - 2 * k, sr, sr, c.body, part=body)
        if c.glow:
            for a_ in range(pu):
                for b_ in range(pu * 2): cv.px(ex_ - pu // 2 + a_, ey_ - 3 * k + b_, rgb(c.glow), True)
        else:
            cv.ell(ex_, ey_ - 2.6 * k, er, er * 1.07, c.belly, flat=.95, part=body)
            for a_ in range(pu):
                for b_ in range(pu): cv.px(ex_ - pu // 2 + a_, ey_ - 2.6 * k - pu // 2 + b_, rgb(c.eye))
    c.focus = (cx, cy - ry * .95 - 1.2 * k)                                                                  # a crab's face is the front of its shell, under the stalks
    m = int(cx); mw = max(1, int(round(k * 1.0)))
    for a_ in range(-mw, mw + 1):
        for b_ in range(2 if k >= 2.6 else 1): cv.px(m + a_, cy + ry * .35 + b_, cv.outs[c.body])

def floater(c, P, kind, t):
    cv, k = c.cv, c.k
    r = P.get('r', 9) * k; style = P.get('style', 'jelly')
    ph = t if kind == 'walk' else t * .5
    cx = c.W * .5; cy = c.H * .40 + (1 if (kind != 'walk' and t >= .5) else 0)
    if style == 'jelly':
        pulse = 1 + math.sin(ph * TAU) * .06
        bell = cv.ell(cx, cy, r * pulse, r * .85 / pulse, c.body, belly=c.belly, cut=.5)
        cv.mat[(cv.part == bell) & (cv.Y > cy + r * .42)] = -1
        n = P.get('arms', 4)
        for i in range(n):                                  # the arms hang from under the rim; the rim is drawn over their roots, so none is ever adrift
            u = (i + .5) / n; x0 = cx - r * .7 + r * 1.4 * u
            p = None; px_, py_ = x0, cy + r * .3
            Lt = P.get('arm_len', 14) * k * (.8 + .4 * math.sin(u * math.pi))
            for j in range(1, 7):
                v = j / 6
                nx = x0 + math.sin(v * 4.2 + ph * TAU + i * 1.3) * 1.8 * k * v
                ny = cy + r * .3 + Lt * v
                p = cv.cap(px_, py_, nx, ny, max(.8, 1.5 * k * (1 - v * .55)), max(.6, 1.5 * k * (1 - (v + .16) * .55)), c.belly if i % 2 else c.feat, bias=-.05, part=p)
                px_, py_ = nx, ny
        cv.ell(cx, cy + r * .36, r * pulse * .96, r * .2, c.belly, part=bell)
        patterns(c, P, cx, cy, r, r * .8, [bell])
        if P.get('core'): cv.ell(cx, cy - r * .1, r * .32, r * .3, c.feat, flat=.9, part=bell)
        cv.ell(cx - r * .42, cy - r * .42, r * .2, r * .12, c.body, flat=.99, rot=rad(-25), part=bell)
        eye(c, cx + r * .1, cy + r * .0, P.get('eye', 'dot')); eye(c, cx + r * .5, cy + r * .0, P.get('eye', 'dot'))
    elif style == 'wisp':
        p = None; px_, py_ = cx - r * .2, cy + r * .5
        for j in range(1, 7):
            v = j / 6
            nx = cx - r * .2 - math.sin(v * 3.0 + ph * TAU) * 2.5 * k * v - v * r * .5; ny = cy + r * .5 + v * r * 1.5
            p = cv.cap(px_, py_, nx, ny, r * .62 * (1 - v * .8), max(.6, r * .62 * (1 - (v + .16) * .8)), c.body, part=p); px_, py_ = nx, ny
        fl = math.sin(ph * TAU) * k
        for i, (ox, oy, s_) in enumerate(((-.5, -.75, .55), (.1, -1.0, .6), (.6, -.7, .5))):
            cv.cap(cx + ox * r, cy + oy * r * .5, cx + ox * r * 1.25 + (fl if i != 1 else -fl), cy + oy * r - s_ * r * .7, r * .34, .6, c.body, part=p)
        body = cv.ell(cx, cy, r, r * .95, c.body, belly=c.belly, cut=.35, part=p)
        cv.ell(cx + r * .08, cy + r * .2, r * .5, r * .46, c.belly, part=p)
        cv.ell(cx + r * .15, cy + r * .3, r * .22, r * .2, c.acc, flat=.97, part=p)
        eye(c, cx - r * .05, cy - r * .08, P.get('eye', 'dot')); eye(c, cx + r * .42, cy - r * .08, P.get('eye', 'dot'))
    elif style == 'eye':
        wing(c, cx - r * .5, cy - r * .2, 'bat', P.get('wing', 12), ph + .1, far=True)
        tail(c, cx - r * .6, cy + r * .5, P.get('tail', 'whip'), P.get('tail_sz', 6), ph)
        body = cv.ell(cx, cy, r, r * .95, c.body, belly=c.belly, cut=.5)
        patterns(c, P, cx, cy, r, r, [body])
        hk = P.get('horns', 'none')
        if hk != 'none': horn(c, cx - r * .3, cy - r * .8, hk, P.get('horn', 4)); horn(c, cx + r * .3, cy - r * .85, hk, P.get('horn', 4))
        ek = P.get('ears', 'none')
        if ek != 'none': ear(c, cx - r * .45, cy - r * .7, ek, P.get('ear', 5)); ear(c, cx + r * .25, cy - r * .8, ek, P.get('ear', 5))
        if P.get('cyclops', True):
            ep = cv.ell(cx + r * .25, cy - r * .05, r * .5, r * .5, c.belly, flat=.97, part=body)
            g = rgb(c.glow) if c.glow else rgb(P.get('iris', '#c0392b'))
            cv.ell(cx + r * .36, cy - r * .02, r * .26, r * .28, c.acc, flat=.6, part=body)
            ix, iy = int(cx + r * .4), int(cy - r * .02)
            for dx in (0, 1):
                for dy in (-1, 0): cv.px(ix + dx, iy + dy, g, bool(c.glow))
            cv.px(ix + 1, iy, rgb(c.eye))
        else:
            eye(c, cx + r * .05, cy - r * .1, 'big'); eye(c, cx + r * .55, cy - r * .1, 'big')
        if P.get('fang', True):
            cv.px(cx + r * .1, cy + r * .62, (250, 246, 232)); cv.px(cx + r * .5, cy + r * .62, (250, 246, 232))
        wing(c, cx - r * .35, cy - r * .3, 'bat', P.get('wing', 12), ph)

def frog(c, P, kind, t):
    cv, k = c.cv, c.k
    bl, bh = P.get('bl', 10) * k, P.get('bh', 7.5) * k
    walk = kind == 'walk'
    hop = max(0, math.sin(t * math.pi)) * 4.5 * k if walk else 0
    ext = math.sin(t * math.pi) if walk else 0
    sq = 0 if walk else (.04 if t >= .5 else 0)
    cx = c.W * .46; cy = c.gy - bh * (.92 - sq) - 1.5 * k - hop
    tail(c, cx - bl * .7, cy + bh * .2, P.get('tail', 'none'), P.get('tail_sz', 6), t)
    # far legs
    cv.cap(cx + bl * .55, cy + bh * .3, cx + bl * .8 + ext * k, c.gy - 1 - hop * .6, 1.5 * k, 1.2 * k, c.dark, bias=-.12)
    body = cv.ell(cx, cy, bl, bh * (1 - sq), c.body, belly=c.belly, cut=.3, rot=rad(-14 - ext * 10))
    patterns(c, P, cx, cy, bl, bh, [body])
    hx, hy = cx + bl * .62, cy - bh * .42 - ext * k
    hd = cv.ell(hx, hy, P['head'] * k, P['head'] * k * .78, c.body, belly=c.belly, cut=.35, part=body)
    if P.get('throat'): cv.ell(hx + P['head'] * k * .1, hy + P['head'] * k * .6, P['head'] * k * .7, P['head'] * k * (.5 + (.15 if (not walk and t >= .5) else 0)), c.belly, part=body)
    bk = P.get('back', 'none')
    if bk != 'none': back(c, cx - bl * .75, cx + bl * .3, cy - bh, bk, P.get('back_sz', 3), cx, bl, bh, cy)
    # eye bulge on top of the head
    ex_, ey_ = hx + P['head'] * k * .1, hy - P['head'] * k * .62
    cv.ell(ex_, ey_, 2.4 * k, 2.3 * k, c.body, part=body)
    eye(c, ex_ + .8 * k, ey_ - .3 * k, P.get('eye', 'round'))
    hk = P.get('horns', 'none')
    if hk != 'none': horn(c, ex_ - 1.5 * k, ey_ - 1.5 * k, hk, P.get('horn', 4))
    mx, my = hx + P['head'] * k * .95, hy + P['head'] * k * .18
    for i in range(int(P['head'] * k * .9)): cv.px(mx - i - 1, my + (1 if i > P['head'] * k * .6 else 0), cv.outs[c.body])
    # near hind leg: folded thigh, shin, long foot
    tx_, ty_ = cx - bl * .5, cy + bh * .35
    p = cv.ell(tx_ - ext * 2 * k, ty_ + ext * k, bl * .5, bh * .5, c.body, rot=rad(-25 + ext * 50))
    kx, ky = tx_ - bl * .45 - ext * 3 * k, ty_ + bh * .1 + ext * 3 * k
    fx_, fy_ = (cx - bl * .15 - ext * bl * .9, c.gy - 1.2 - hop * (1 - ext * .6))
    cv.cap(kx, ky, fx_, fy_, 1.7 * k, 1.3 * k, c.body, part=p)
    cv.cap(fx_, fy_, fx_ + (4.5 - ext * 3) * k, fy_ + .3 + ext * 2 * k, 1.3 * k, .8, c.acc if P.get('toes') else c.body, part=p)
    # near front leg
    p2 = cv.cap(cx + bl * .35, cy + bh * .35, cx + bl * .5 + ext * 2 * k, c.gy - 1.2 - hop * .7, 1.7 * k, 1.3 * k, c.body)
    cv.cap(cx + bl * .5 + ext * 2 * k, c.gy - 1.2 - hop * .7, cx + bl * .5 + 3 * k + ext * 2 * k, c.gy - 1 - hop * .7, 1.2 * k, .7, c.acc if P.get('toes') else c.body, part=p2)

def rock(c, pts, mat, bias=0.0, part=None):
    """One hewn stone: a flat-faced block, lit on the planes that face up and left."""
    cv = c.cv; xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    p = cv.poly(pts, mat, grad=(.84 + bias, .40 + bias), part=part); sel = cv.part == p
    cv.lit[sel & (cv.X - x0 < (x1 - x0) * .30 - (cv.Y - y0) * .18)] += .10
    cv.lit[sel & (cv.X - x0 > (x1 - x0) * .74)] -= .13
    cv.lit[sel & (cv.Y - y0 > (y1 - y0) * .82)] -= .08
    return p

def boulder(c, x, y, rx, ry, mat, bias=0.0, part=None, rot=0.0):
    return rock(c, [(x + math.cos(i * TAU / 8 + rot + .39) * rx * (1.0 if i % 2 else .92), y + math.sin(i * TAU / 8 + rot + .39) * ry * (1.0 if i % 2 else .92)) for i in range(8)], mat, bias, part)

def seams(c, amt=.36):
    """The dark joint where one stone meets the next. Without it a golem is a heap; with it, it is built."""
    cv = c.cv; f = cv.mat >= 0; wide = 2 if c.k >= 2.6 else 1
    for dy, dx in ((1, 0), (0, 1)):
        for n in range(1, wide + 1):
            nb = np.roll(cv.part, (-dy * n, -dx * n), (0, 1)); nf = np.roll(f, (-dy * n, -dx * n), (0, 1)); e = f & nf & (nb != cv.part)
            if dy: e[-n:, :] = False
            if dx: e[:, -n:] = False
            cv.lit[e] -= amt if n == 1 else amt * .5

def golem_head(c, hx, hy, hr, P, front=False, backv=False):
    """A block of a head with a jutting brow, a dark socket under it and two lit eyes in the dark."""
    cv = c.cv; k = c.k
    if front: pts = [(hx - hr * 1.0, hy + hr * .6), (hx - hr * 1.02, hy - hr * .35), (hx - hr * .6, hy - hr * .95), (hx + hr * .6, hy - hr * .95), (hx + hr * 1.02, hy - hr * .35), (hx + hr * 1.0, hy + hr * .6), (hx + hr * .55, hy + hr * 1.0), (hx - hr * .55, hy + hr * 1.0)]
    else: pts = [(hx - hr * .95, hy + hr * .75), (hx - hr * 1.0, hy - hr * .35), (hx - hr * .5, hy - hr * .95), (hx + hr * .55, hy - hr * .9), (hx + hr * 1.08, hy - hr * .3), (hx + hr * 1.12, hy + hr * .5), (hx + hr * .6, hy + hr * .98), (hx - hr * .4, hy + hr * .98)]
    hd = rock(c, pts, c.body, .04)
    if backv: return hd
    sel = cv.part == hd; band = sel & (cv.Y >= hy - hr * .34) & (cv.Y <= hy + hr * .16) & ((abs(cv.X - hx) < hr * .8) if front else (cv.X > hx - hr * .3))
    cv.lit[band] -= .42                                                                # the socket under the brow
    cv.lit[sel & (cv.Y < hy - hr * .34) & (cv.Y >= hy - hr * .34 - max(1, round(k * .6)))] += .10      # the brow catches the light
    jaw = sel & (abs(cv.Y - (hy + hr * .55)) < max(.6, k * .3)) & ((abs(cv.X - hx) < hr * .5) if front else (cv.X > hx + hr * .05))
    cv.lit[jaw] -= .22                                                                 # the line of the jaw
    g = rgb(c.glow) if c.glow else rgb(P.get('eye_col', '#ffd75e')); ew = max(2, int(round(k * 1.0))); eh = max(1, int(round(k * .75))); ey = int(round(hy - hr * .12 - eh / 2.0 + .5))
    def lamp(x, w, col):
        for dx in range(w):
            for dy in range(eh): cv.px(int(x) + dx, ey + dy, col, True)
    if front:
        gap = max(1, int(round(hr * .26)))
        lamp(math.floor(hx + .5) - gap - ew + 1, ew, g); lamp(math.floor(hx + .5) + gap, ew, g)
    else:
        c.focus = (hx + hr * .4, hy)
        lamp(round(hx + hr * .48), ew, g)
        if P.get('eyes2', True): lamp(round(hx + hr * .48) - ew - max(1, int(round(k * .8))), max(1, ew - 1), shade(g, -1))
    return hd

def golem_leg(c, x, gy, L, lw, mat, bias=0.0, lift=0.0, front=False):
    """A pillar of a leg on a slab of a foot."""
    yb = gy + .5 - lift; top = gy - L - lw * .25
    th_ = rock(c, [(x - lw * 1.0, top), (x + lw * .95, top), (x + lw * 1.05, yb - lw * 1.1), (x - lw * 1.05, yb - lw * 1.1)], mat, bias - .04)
    if front: rock(c, [(x - lw * 1.35, yb), (x - lw * 1.4, yb - lw * .9), (x - lw * .8, yb - lw * 1.45), (x + lw * .8, yb - lw * 1.45), (x + lw * 1.4, yb - lw * .9), (x + lw * 1.35, yb)], mat, bias)
    else: rock(c, [(x - lw * 1.15, yb), (x - lw * 1.25, yb - lw * .95), (x - lw * .6, yb - lw * 1.5), (x + lw * .9, yb - lw * 1.45), (x + lw * 1.8, yb - lw * .75), (x + lw * 1.85, yb)], mat, bias)
    return th_

def golem(c, P, kind, t):
    """A figure built of hewn stone: pillar legs, a chest wider than its waist, a small head sunk between great shoulders, arms that hang to the knee."""
    cv, k = c.cv, c.k
    tw, th = P.get('tw', 10) * k, P.get('th', 9) * k; L = P.get('leg', 6) * 1.1 * k; lw = P.get('lt', 3.2) * .82 * k
    walk = kind == 'walk'; ph = t; swing = P.get('swing', 0.0)
    bob = round(abs(math.sin(ph * TAU))) if walk else (1 if t >= .5 else 0)
    cx = c.W * .46; gy = c.gy; hipy = gy - L + bob; TH = th * 1.7; shy = hipy - TH
    sw = 2.6 * k * math.cos(ph * TAU) if walk else 0.0; up = max(0.0, math.sin(ph * TAU)) * 1.6 * k if walk else 0.0
    al = P.get('arm', 10) * 1.12 * k; ar = P.get('arm_r', 3.4) * .92 * k; hr = P['head'] * 1.18 * k
    def arm(sx, sy, ang, mat, bias, sh_r):
        dx, dy = math.sin(rad(ang)), math.cos(rad(ang))
        a0 = boulder(c, sx + dx * al * .30, sy + dy * al * .30, ar * 1.0, ar * 1.15, mat, bias - .05)
        boulder(c, sx + dx * al * .64, sy + dy * al * .64, ar * 1.2, ar * 1.3, mat, bias, rot=.3)
        boulder(c, sx + dx * al * 1.0, sy + dy * al * 1.0, ar * 1.5, ar * 1.4, mat, bias + .03, rot=.1)                 # the fist
        return boulder(c, sx, sy, sh_r * 1.05, sh_r, mat, bias + .05, rot=.2)                                            # the shoulder, over the top of the arm
    aw = math.sin(ph * TAU) * 14 if walk else 0.0
    near_ang = -7 + aw + (swing * 92 if swing > 0 else -swing * 190); far_ang = 16 - aw - (swing * 30 if swing > 0 else 0)
    arm(cx + tw * .66, shy + ar * 1.45, far_ang, c.dark, -.10, ar * 1.25)                                                 # far arm
    golem_leg(c, cx + tw * .34 + sw, gy, L, lw, c.dark, -.10, up)                                                        # far leg
    bk = P.get('back', 'none')
    if bk != 'none': back(c, cx - tw * .95, cx + tw * .15, shy + TH * .14, bk, P.get('back_sz', 5))
    pelvis = rock(c, [(cx - tw * .66, shy + TH * .56), (cx + tw * .66, shy + TH * .56), (cx + tw * .56, hipy + L * .16), (cx + tw * .05, hipy + L * .3), (cx - tw * .5, hipy + L * .16)], c.body, -.10)
    torso = rock(c, [(cx - tw * .98, shy + TH * .24), (cx - tw * .6, shy), (cx + tw * .5, shy + TH * .03), (cx + tw * .92, shy + TH * .30), (cx + tw * .74, shy + TH * .64), (cx - tw * .82, shy + TH * .64)], c.body)
    golem_leg(c, cx - tw * .34 - sw, gy, L, lw, c.body, 0.0, (max(0.0, -math.sin(ph * TAU)) * 1.6 * k if walk else 0.0))  # near leg
    hx, hy = cx + tw * .36, shy - hr * .42
    golem_head(c, hx, hy, hr, P)
    sx, sy = cx - tw * .7, shy + ar * 1.3                                                                               # set back on the body, so the chest and the gap between the legs both show
    arm(sx, sy, near_ang, c.body, 0.0, ar * 1.4)                                                                         # near arm
    seams(c)
    if P.get('cracks', True):
        rs = np.random.RandomState(P.get('seed', 3)); x_, y_ = cx - tw * .15, shy + TH * .12; wd = 2 if k >= 2.6 else 1
        for i in range(int(11 * k)):
            x_ += rs.choice([0, 1, 1]); y_ += rs.choice([1, 1, 0])
            for q in range(wd):
                if cv.part[int(min(c.H - 1, y_)), int(min(c.W - 1, x_ + q))] == torso: cv.px(x_ + q, y_, rgb(P['crack']) if P.get('crack') else cv.outs[c.body], bool(P.get('crack')))
    if P.get('horns', 'none') != 'none': horn(c, hx - hr * .25, hy - hr * .8, P['horns'], P.get('horn', 4))
    if P.get('shoulder') == 'crystal': back(c, sx - ar * 1.7, sx + ar * 1.5, sy - ar * 1.2, 'crystal', P.get('back_sz', 5))
    if P.get('shoulder') == 'moss': back(c, sx - ar * 1.8, sx + ar * 1.6, sy - ar * 1.15, 'moss', P.get('back_sz', 5))

def shroom(c, P, kind, t):
    cv, k = c.cv, c.k
    sw_, sh_ = P.get('sw', 5) * k, P.get('sh', 8) * k; style = P.get('style', 'cap')
    walk = kind == 'walk'; ph = t
    bob = round(abs(math.sin(ph * TAU))) if walk else (1 if t >= .5 else 0)
    cx = c.W * .5; leg = P.get('leg', 3) * k; cy = c.gy - leg - sh_ * .9 + bob
    sw = 2.0 * k if walk else 0
    for p0, ox, mat, b in ((.5, 2.2, c.dark, -.12), (0, -2.2, c.belly, 0)):
        a = (ph + p0) * TAU
        cv.ell(cx + ox * k + sw * math.cos(a), c.gy - 1.6 * k - max(0, math.sin(a)) * 1.5 * k, 2.4 * k, 1.7 * k, mat, bias=b)
        if b: far = None
    asw = math.sin(ph * TAU) * 1.5 * k if walk else 0
    def far_arm(): cv.cap(cx + sw_ * .3, cy + sh_ * .1, cx + sw_ + 3 * k, cy + sh_ * .45 - asw, 1.5 * k, 1.2 * k, c.belly if style == 'cap' else c.dark, bias=-.22)      # the far arm: the stalk's own colour, in shadow
    if P.get('arms', True) and style != 'cap': far_arm()
    stalk = cv.cap(cx, cy - sh_ * .5, cx, cy + sh_ * .75, sw_ * .82, sw_, c.belly)
    if style == 'cap':
        cr, ch = P.get('cap', 12) * k, P.get('cap_h', 8) * k
        cap_ = cv.ell(cx, cy - sh_ * .55, cr, ch, c.body)
        cv.mat[(cv.part == cap_) & (cv.Y > cy - sh_ * .55 + ch * .28)] = -1
        if P.get('arms', True): far_arm()                                      # after the cap is trimmed, or the trim takes the arm with it
        cv.ell(cx, cy - sh_ * .55 + ch * .2, cr * .97, ch * .2, c.pat if P.get('gills') else c.dark, part=cap_, flat=.38)
        ytop_ = cy - sh_ * .55 + ch * .14                                       # the stalk comes out from under the cap: it never climbs over the rim
        stalk2 = cv.cap(cx, max(ytop_ + sw_ * .82, cy - sh_ * .3), cx, cy + sh_ * .75, sw_ * .82, sw_, c.belly, part=stalk)
        cv.relit((cv.part == stalk) & (cv.Y < max(cy - sh_ * .12, ytop_ + sw_ * .55)), -.25)
        if P.get('pattern', 'spots') == 'spots':
            rs = np.random.RandomState(P.get('seed', 5))
            for i in range(P.get('nspots', 5)):
                a = rs.uniform(-2.6, -.5); rr = rs.uniform(.25, .8)
                sx, sy = cx + math.cos(a) * cr * rr, cy - sh_ * .55 + math.sin(a) * ch * rr * .9
                r = rs.uniform(1.1, 2.2) * k
                cv.repaint((cv.part == cap_) & (((cv.X - sx) ** 2 + ((cv.Y - sy) * 1.3) ** 2) < r * r), c.pat, only=c.body)
        if P.get('horns', 'none') != 'none': horn(c, cx, cy - sh_ * .55 - ch * .9, P['horns'], P.get('horn', 4))
    elif style == 'cactus':
        st2 = cv.cap(cx, cy - sh_ * 1.15, cx, cy + sh_ * .7, sw_ * .95, sw_, c.body, part=stalk)
        cv.repaint((cv.part == stalk) & (((cv.X - cx) % (3.0 * k)) < 1.0), c.dark)
        for side, hgt in ((-1, .2), (1, -.25)):
            p = cv.cap(cx + side * sw_ * .6, cy + sh_ * hgt, cx + side * (sw_ + 3.5 * k), cy + sh_ * hgt, 1.9 * k, 1.9 * k, c.body)
            cv.cap(cx + side * (sw_ + 3.5 * k), cy + sh_ * hgt, cx + side * (sw_ + 3.5 * k), cy + sh_ * hgt - 5.5 * k - (asw if side > 0 else -asw), 1.9 * k, 1.7 * k, c.body, part=p)
        cv.ell(cx + .5 * k, cy - sh_ * 1.15 - sw_ * .7, 2.6 * k, 2.0 * k, c.feat); cv.px(cx + .5 * k, cy - sh_ * 1.15 - sw_ * .7, rgb('#ffe9a8'))
    elif style == 'flower':
        hr = P.get('cap', 8) * k; hy = cy - sh_ * .75
        n = P.get('petals', 7)
        for i in range(n):
            a = i * TAU / n + (.2 if (not walk and t >= .5) else 0)
            cv.ell(cx + math.cos(a) * hr * .95, hy + math.sin(a) * hr * .95, hr * .52, hr * .36, c.body if i % 2 == 0 else c.pat, rot=a)
        cv.ell(cx, hy, hr * .68, hr * .68, c.feat)
        st2 = None
        cv.repaint((cv.part == stalk), c.acc)
        cv.poly([(cx - sw_ * .5, cy + sh_ * .3), (cx - sw_ - 5 * k, cy - sh_ * .05), (cx - sw_ * .6, cy + sh_ * .6)], c.acc, grad=(.8, .45))
    elif style == 'stump':
        st2 = cv.cap(cx, cy - sh_ * .7, cx, cy + sh_ * .7, sw_ * 1.25, sw_ * 1.45, c.body, part=stalk)
        cv.mat[(cv.part == stalk) & (cv.Y < cy - sh_ * .7)] = -1
        cv.ell(cx, cy - sh_ * .7, sw_ * 1.25, sw_ * .42, c.belly, flat=.8, part=stalk)
        cv.ell(cx, cy - sh_ * .7, sw_ * .7, sw_ * .22, c.pat, flat=.6, part=stalk)
        cv.relit((cv.part == stalk) & (((cv.X - cx) % (3.2 * k)) < 1.0) & (cv.Y > cy - sh_ * .5), -.2, only=c.body)
        back(c, cx - sw_ * 1.2, cx + sw_ * .9, cy - sh_ * .7 - sw_ * .3, P.get('back', 'moss'), P.get('back_sz', 4))
        if P.get('horns', 'none') != 'none':
            horn(c, cx - sw_ * .7, cy - sh_ * .7, P['horns'], P.get('horn', 6), -1); horn(c, cx + sw_ * .7, cy - sh_ * .7, P['horns'], P.get('horn', 6))
    fy_ = cy + sh_ * P.get('face_y', .12)
    eye(c, cx - sw_ * .1, fy_, P.get('eye', 'dot')); eye(c, cx + sw_ * .55, fy_, P.get('eye', 'dot'))
    if P.get('mouth', True): cv.px(cx + sw_ * .25, fy_ + 3, cv.outs[c.belly])
    if P.get('arms', True): cv.cap(cx - sw_ * .7, cy + sh_ * .15, cx - sw_ - 2.5 * k, cy + sh_ * .5 + asw, 1.4 * k, 1.2 * k, c.belly if style in ('cap',) else c.body)

def seal(c, P, kind, t):
    cv, k = c.cv, c.k
    bl, bh = P.get('bl', 13) * k, P.get('bh', 6.5) * k
    walk = kind == 'walk'; ph = t
    und = math.sin(ph * TAU) * 1.2 * k if walk else (0.6 * k if t >= .5 else 0)
    cx = c.W * .44; cy = c.gy - bh * .95
    tail(c, cx - bl * .75, cy + bh * .25, 'fluke', P.get('tail_sz', 6), ph)
    cv.cap(cx + bl * .3, cy + bh * .4, cx + bl * .75 + (und if walk else 0), c.gy - 1.2, 1.9 * k, 1.2 * k, c.dark, bias=-.12)
    body = cv.cap(cx - bl * .7, cy + bh * .3, cx + bl * .45, cy - und * .3, bh * .62, bh, c.body)
    chest = cv.cap(cx + bl * .45, cy - und * .3, cx + bl * .8, cy - bh * (.9 + P.get('neck', .5)) - und, bh * .92, bh * .62, c.body, part=body)
    cv.repaint((cv.part == body) & (cv.Y > cy + bh * .3) | ((cv.part == body) & (cv.X > cx + bl * .72) & (cv.Y > cy - bh * .9)), c.belly)
    patterns(c, P, cx, cy, bl, bh, [body])
    bk = P.get('back', 'none')
    if bk != 'none': back(c, cx - bl * .6, cx + bl * .35, cy - bh * .8, bk, P.get('back_sz', 4))
    head(c, cx + bl * .86, cy - bh * (1.05 + P.get('neck', .5)) - und, P)
    p = cv.cap(cx + bl * .25, cy + bh * .45, cx + bl * .05 - (und if walk else 0), c.gy - 1.3, 2.2 * k, 1.4 * k, c.body)
    cv.cap(cx + bl * .05 - (und if walk else 0), c.gy - 1.3, cx - bl * .22 - (und if walk else 0), c.gy - 1.0, 1.5 * k, .8, c.body, part=p)

PLANS = dict(quad=quad, biped=biped, bird=bird, serpent=serpent, blob=blob, bug=bug, crab=crab,
             floater=floater, frog=frog, golem=golem, shroom=shroom, seal=seal)

POSE = {
 'wind': dict(quad=dict(neck=.6, neck_ang=18, leg=.84), biped=dict(lean=-12, arm=.6, leg=.86), bird=dict(neck=.6, bh=.92), serpent=dict(rise=1.5, amp=.5), blob=dict(tall=.74, r=1.08),
              bug=dict(tilt=12, ah=.92), crab=dict(ry=.88, claw=1.2), floater=dict(r=.88), frog=dict(bh=.84), golem=dict(swing=-1.0, th=.96), shroom=dict(sh=.84), seal=dict(neck=.5)),
 'strike': dict(quad=dict(neck=1.5, neck_ang=-22, stride=1.5), biped=dict(lean=18, arm=1.35), bird=dict(neck=1.5, neck_ang=-30), serpent=dict(rise=.55, len=1.06), blob=dict(tall=1.22, r=.93),
                bug=dict(tilt=-16), crab=dict(claw=1.45), floater=dict(r=1.14), frog=dict(), golem=dict(swing=.9, arm=1.3), shroom=dict(sh=1.12), seal=dict(neck=-.25)),
}
ADD = ('neck_ang', 'lean', 'tilt', 'swing')
BASE = dict(swing=0, neck=5, neck_ang=35, lean=0, arm=6, rise=10, amp=4.5, tall=.82, r=10, tilt=0, ah=7, ry=7, claw=5, bh=7, th=9, sh=8, len=34, stride=3.2)

PLAN_BASE = dict(bird=dict(neck=3, neck_ang=60), biped=dict(neck=2, neck_ang=70), seal=dict(neck=.5), golem=dict(arm=10), blob=dict(r=11), floater=dict(r=9), bug=dict(tilt=-6))
def posed(plan, P, kind):
    """Attack frames are the same body redrawn with shifted proportions: two wind-up steps, strike, follow-through."""
    if kind in ('idle', 'walk'): return P, kind, None
    P = dict(P)
    if kind == 'hurt':
        if plan in ('quad', 'biped', 'bird'): P['neck_ang'] = P.get('neck_ang', 35) + 12
        if plan == 'blob': P['tall'] = P.get('tall', .82) * .86
        return P, 'idle', .5
    base = 'wind' if kind.startswith('wind') else 'strike'
    f = {'wind': .5, 'wind2': 1.0, 'strike': 1.0, 'strike2': .45}[kind]
    for k_, v in POSE[base].get(plan, {}).items():
        cur = P.get(k_, PLAN_BASE.get(plan, {}).get(k_, BASE.get(k_, 1)))        # each plan's own default where it differs: a seal's neck is a share of its body, and read as a length it strikes like a giraffe
        P[k_] = cur + v * f if k_ in ADD or (k_ == 'neck' and plan == 'seal') else cur * (1 + (v - 1) * f)
    if kind == 'strike':
        if plan in ('quad', 'serpent', 'seal') and P.get('snout', 3) > 1.5: P['open'] = True
        if plan in ('biped',): P['claws'] = True
    if base == 'strike': return P, 'walk', {'frog': .5, 'blob': .75}.get(plan, .25 if kind == 'strike' else .0)
    return P, 'idle', .5

def draw(plan, size, pal, P, kind, t):
    P, kind2, t2 = posed(plan, P, kind)
    c = Ctx(size, pal); c.k *= P.get('scale', 1.0); c.shut = kind == 'hurt'
    kind = kind2; t = t if t2 is None else t2
    PLANS[plan](c, P, kind, t)
    global LAST_FOCUS                                                        # where its eye is: a close-up is framed on it
    LAST_FOCUS = c.focus if getattr(c, 'focus', None) else ((sum(e[0] for e in c.late) / len(c.late), sum(e[1] for e in c.late) / len(c.late)) if c.late else None)
    if c.k >= TEXK: texture(c, plan)
    for (x, y, st) in c.late: _eye(c, x, y, st)
    return c.cv.render()
