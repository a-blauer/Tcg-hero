"""Front and back views of every creature, built to match the side view.

Two methods, chosen by body plan:

  * Round, symmetric bodies (blobs, floaters, mushrooms, crabs) already read the same from the
    front as from the side. Their front view is the side-view drawing itself with the face moved
    to the middle; the back view is the same drawing with the face left off.

  * Bodies with a clear front and rear (four-legged, two-legged, birds, snakes, bugs, frogs,
    golems, seals) are redrawn from the same numbers the side view uses: the same torso height,
    leg length and thickness, neck, head size and height, ears, horns, tail, wings and crest. Only
    the left-to-right layout changes. Paired parts are drawn once and mirrored.
"""
import math, numpy as np
import plans as _pl
from PIL import Image, ImageOps
from forge import rgb, shade
from plans import Ctx, eye, _eye, _eye_at, horn, ear, tail, back as crest, wing, patterns, rad, TAU, PLANS, rock, boulder, seams, golem_head, golem_leg

REUSE = ('blob', 'floater', 'shroom', 'crab')


# ------------------------------------------------------------------ method one: reuse the side drawing
def _reuse(plan, size, pal, P, backv, t):
    P = dict(P)
    if backv:
        P['mouth'] = False; P['fang'] = False
        if plan == 'floater': P['cyclops'] = False
    c = Ctx(size, pal); c.k *= P.get('scale', 1.0); cv = c.cv
    held = []; real_px = cv.px
    def px(x, y, col, glow=False):
        col3 = tuple(int(v) for v in (rgb(col) if isinstance(col, str) else col)[:3])
        if not glow and any(col3 == tuple(int(v) for v in o[:3]) for o in cv.outs): held.append((x, y, col)); return
        real_px(x, y, col, glow)
    cv.px = px
    PLANS[plan](c, P, 'walk' if plan != 'crab' else 'idle', t)
    cv.px = real_px
    ys, xs = np.where(cv.mat >= 0); mid = (xs.min() + xs.max()) / 2.0; wide = xs.max() - xs.min() + 1
    eyes = list(c.late); dx = 0
    if eyes and plan in ('blob', 'shroom') or (eyes and plan == 'floater' and P.get('style', 'jelly') != 'eye'):
        ex = sum(e[0] for e in eyes) / len(eyes); dx = int(round(mid - ex + .5))
        if len(eyes) == 1: eyes = [(eyes[0][0] - wide * .14, eyes[0][1], eyes[0][2]), (eyes[0][0] + wide * .14, eyes[0][1], eyes[0][2])]
    ey = eyes[0][1] if eyes else None
    for (x, y, col) in held:
        near_face = ey is not None and abs(y - ey) <= 7 * c.k
        if near_face and backv: continue
        real_px(x + (dx if near_face else 0), y, col)
    if not backv:
        for (x, y, st) in eyes: _eye(c, x + dx, y, st)
    im = cv.render()
    a = np.array(im)[..., 3]; xs = np.where(a.any(0))[0]; shift = int(round((size - 1) / 2.0 - (xs.min() + xs.max()) / 2.0))
    out = Image.new('RGBA', (size, size)); out.paste(im, (shift, 0)); return out


# ------------------------------------------------------------------ method two: redraw from the same numbers
def _ctx(size, pal, sc):
    c = Ctx(size, pal); c.k *= sc; c.feyes = []; return c

def _img(c):
    for (x, y, st) in c.late: _eye(c, x, y, st)
    for (mid, half, y, st, hr) in c.feyes: _front_eyes(c, mid, half, y, st, hr)
    return c.cv.render()

def _chunk(c, x, y, rx, ry, mat, bias=0, part=None, rot=0):
    """The golem's faceted boulder, as the side view draws it."""
    cv = c.cv; pts = []
    for i in range(8):
        a = i * TAU / 8 + rot + .39
        pts.append((x + math.cos(a) * rx * (1.0 if i % 2 else .93), y + math.sin(a) * ry * (1.0 if i % 2 else .93)))
    p = cv.poly(pts, mat, grad=(.86 + bias, .36 + bias), part=part)
    sel = cv.part == p
    cv.lit[sel & (cv.X - x < -rx * .35 - (cv.Y - y) * .2)] += .12
    cv.lit[sel & (cv.X - x > rx * .45)] -= .14
    return p

def _foot(c, x, y, r, mat, kind, p, out=-1):
    cv = c.cv; k = c.k
    if kind == 'hoof': cv.rect(x - r - .3, y - r * .9, x + r + .4, y + r * .9, c.hoof, .5, part=p)
    elif kind == 'web': cv.poly([(x - r * 2.2, y + r * .8), (x, y - r * .7), (x + r * 2.2, y + r * .8)], mat, .5, part=p)
    elif kind == 'claw':
        cv.ell(x, y - r * .1, r * 1.4, r * .95, mat, part=p)
        for s in (-1, 0, 1): cv.cap(x + s * r * .9, y + r * .1, x + s * r * 1.1, min(y + r * .7, c.gy + .3), .7, .4, c.acc, part=p)
    elif kind is not None: cv.ell(x, y - r * .15, r * 1.4, r * 1.0, mat, part=p)

def _leg(c, x, y0, y1, r0, r1, mat, foot):
    p = c.cv.cap(x, y0, x, y1, r0, r1, mat); _foot(c, x, y1, r1, mat, foot, p); return p

def _tops(c, hx, hy, hr, hh, P):
    """One ear and one horn of the pair; the mirror supplies the others. Each kind is turned the way it
    would sit on a head seen from the front: long horns and antlers sweep outward, curled horns wrap
    outward and down, short horns lean outward."""
    ek, es = P.get('ears', 'none'), P.get('ear', 4); hk, hs = P.get('horns', 'none'), P.get('horn', 5)
    if hk in ('long', 'antler') and P.get('horn_pair', True): horn(c, hx - hr * .4, hy - hh * .76, hk, hs, 1)
    elif hk == 'short' and P.get('horn_pair', True): horn(c, hx - hr * .42, hy - hh * .76, hk, hs, -1)
    elif hk == 'curl': horn(c, hx - hr * .5, hy - hh * .62, hk, hs * .9, 1)   # drawn on the left, where it wraps outward and down beside the face; mirrored for the right
    if ek == 'fin': ear(c, hx - hr * .8, hy - hh * .1, ek, es, 1)
    elif ek != 'none': ear(c, hx - hr * .62, hy - hh * .66, ek, es, 1)

def _front_eyes(c, mid, half, y, st, hr):
    """Two eyes set evenly either side of the middle of the face, with brows and highlights mirrored."""
    cv = c.cv; e = rgb(c.eye); y = int(round(y)); n = int(math.floor(mid)); w = 2 if (c.k >= .75 and hr >= 3.6) else 1
    g = max(1, int(round(half - .5))); g = max(1, min(g, int(hr - w))) if hr >= 2.5 else 1
    if w == 2 and g < 2 and hr >= 4.5: g = 2
    if c.k >= 1.6:                                 # drawn large: two real eyes, as the side view has
        wide_ = st == 'big2'; st2 = 'big' if wide_ else st; s2 = max(2, int(round(c.k * (2.3 if wide_ else 1.5)))); w2 = s2 + (1 if st2 in ('big', 'round') else 0)
        gi = max(max(1, s2 // 2), int(round(half - .5))); gi = max(1, min(gi, int(hr * .95 - w2)))
        for s_ in (-1, 1): _eye_at(c, (n - gi - w2 + 1) if s_ < 0 else (n + 1 + gi), y - s2 // 3, s2, st2, s_ > 0)
        return
    if st == 'big2': st = 'big'
    hi = (252, 250, 240)
    for s_ in (-1, 1):
        inner = n - g if s_ < 0 else n + 1 + g; outer = inner + s_ * (w - 1)
        if c.shut:
            cv.px(inner, y + 1, e); cv.px(outer, y + 1, e); continue
        if c.glow:
            gl = rgb(c.glow); cv.px(inner, y, gl, True); cv.px(inner, y + 1, shade(gl, -1), True)
            if st in ('big', 'round') and w == 2: cv.px(outer, y, shade(gl, 1), True); cv.px(outer, y + 1, gl, True)
            continue
        if st == 'big':
            for x in {inner, outer}:
                for dy in (0, 1, 2): cv.px(x, y + dy, e)
            cv.px(outer, y, hi)
        elif st == 'angry':
            cv.px(inner, y, e); cv.px(inner, y + 1, e)
            if w == 2: cv.px(outer, y + 1, e)
            cv.px(inner + s_, y - 1, e); cv.px(inner + 2 * s_, y - 2, e)
        elif st == 'slit':
            cv.px(outer if w == 2 else inner, y, (250, 214, 90)); cv.px(inner, y + 1, e); cv.px(outer, y + 1, e)
            if w == 2: cv.px(inner, y, e)
        else:                                      # dot, round
            for x in {inner, outer}: cv.px(x, y, e); cv.px(x, y + 1, e)
            if w == 2: cv.px(outer, y, hi)

def _head(c, hx, hy, P, backv, chunky=False):
    """A head seen from the front (with its face) or from behind (without)."""
    cv, k = c.cv, c.k; hr = P['head'] * k; hh = hr * P.get('head_h', .85)
    h = cv.ell(hx, hy, hr, hh, c.body, belly=c.belly if (P.get('chin', True) and not backv) else None, cut=.55)
    hk = P.get('horns', 'none'); hs = P.get('horn', 5) * k
    if hk == 'single' or (hk in ('long', 'antler', 'short') and not P.get('horn_pair', True)): horn(c, hx, hy - hh * .78, hk, P.get('horn', 5), 0)
    elif hk == 'crest':
        for i_ in (-1, 1, 0): cv.cap(hx + i_ * hs * .28, hy - hh * .7, hx + i_ * hs * .5, hy - hh * .7 - hs * (1.0 - abs(i_) * .25), max(1.0, hs * .2), .5, c.feat)
    if P.get('mask'): cv.repaint((cv.part == h) & (cv.Y < hy + hh * .2), c.pat, only=c.body)
    if backv: return h
    st = P.get('eye', 'dot'); ex = max(2.2, hr * .5); ey = hy - hh * P.get('eye_y', .18)
    c.feyes.append((hx, ex, ey, st, hr))
    if P.get('brow'):
        for s in (-1, 1): cv.px(hx + s * ex, ey - 1, cv.outs[c.body])
    sn = P.get('snout', 3) * k; sh = P.get('snout_h', .5) * hr
    if P.get('beak'):
        bw = max(1.6 * k, sh * .9); cv.poly([(hx - bw, hy + hh * .12), (hx + bw, hy + hh * .12), (hx, hy + hh * .12 + max(2.4 * k, min(sn, hr * 1.2) * .9))], c.acc, grad=(.8, .45), part=h)
    elif sn > 0:
        my = hy + hh * .28 + min(sn * .22, hh * .45); mw = max(1.4 * k, sh * 1.1); mh = max(1.1 * k, sh * .92)
        cv.ell(hx, my, mw, mh, c.belly if P.get('muzzle') else c.body, part=h)
        if P.get('nose', True): cv.px(hx, my - mh * .45, rgb(c.eye)); cv.px(hx + 1, my - mh * .45, rgb(c.eye))
        if P.get('tusk'):
            for s in (-1, 1): cv.cap(hx + s * mw * .85, my + mh * .5, hx + s * (mw + .8 * k), my - mh * .9, .9 * k, .5, c.acc, part=h)
        if P.get('fang'): cv.px(hx - 1, my + mh + .4, (250, 246, 232)); cv.px(hx + 2, my + mh + .4, (250, 246, 232))
    if P.get('cheek'):
        for s in (-1, 1): cv.ell(hx + s * hr * .62, hy + hh * .35, hr * .42, hh * .45, c.feat, part=h)
    return h

def _crest(c, P, cx, cy, rx, ry, top=None):
    bk = P.get('back', 'none')
    if bk not in ('none', 'shell'): crest(c, cx - rx * .55, cx + rx * .55, cy - ry if top is None else top, bk, P.get('back_sz', 4), cx, rx, ry, cy)

def _hang(im, ax, ay):
    """Turns a layer a quarter turn about a point, so a tail drawn pointing backward hangs downward."""
    size = im.height; ground = size - 3
    for ang in (90, 60, 40):
        out = im.rotate(ang, resample=Image.NEAREST, center=(ax, ay)); a = np.array(out)
        if not a[ground + 1:, :, 3].any() and not a[:, 0, 3].any(): return out
    a[ground + 1:, :, 3] = 0; a[:, 0, 3] = 0; return Image.fromarray(a)

def _bat(size, pal, P, backv, t, side):
    a = np.array(side)[..., 3]; ys = np.where(a.any(1))[0]; sc = P.get('scale', 1.0); k = size / 48.0 * sc; cx = size / 2 - .5
    r = P.get('r', 9) * k; cy = (ys.min() + ys.max()) / 2.0 + r * .15 + (1 if t >= .5 else 0)
    def S(fn):
        c = _ctx(size, pal, sc); fn(c); return _img(c)
    def Pr(fn):
        im = S(fn); out = im.copy(); out.alpha_composite(ImageOps.mirror(im)); return out
    def body(c):
        cv = c.cv; b = cv.ell(cx, cy, r, r * .95, c.body, belly=None if backv else c.belly, cut=.3)
        if backv: return
        if P.get('cyclops', True):
            cv.ell(cx, cy - r * .05, r * .52, r * .48, c.belly, part=b); col = rgb(P.get('iris', '#c0392b')); n = int(math.floor(cx)); y = int(round(cy - r * .05))
            for dx in (-1, 0, 1, 2):
                for dy in (-1, 0, 1): cv.px(n + dx, y + dy, col)
            cv.px(n, y, rgb(c.eye)); cv.px(n + 1, y, rgb(c.eye))
        else: c.feyes.append((cx, max(2.2, r * .42), cy - r * .1, P.get('eye', 'dot'), r))
        if P.get('fang', True):
            n = int(math.floor(cx)); cv.px(n - 1, cy + r * .6, (250, 246, 232)); cv.px(n + 2, cy + r * .6, (250, 246, 232))
    L = [Pr(lambda c: wing(c, cx - r * .5, cy - r * .2, 'bat', P.get('wing', 12), t)), Pr(lambda c: _tops(c, cx, cy - r * .3, r * .85, r * .85, P)), S(body)]
    out = Image.new('RGBA', (size, size))
    for im in L: out.alpha_composite(im)
    return out

def face_view(plan, size, pal, P, backv, t, side):
    if plan == 'floater' and P.get('style', 'jelly') == 'eye': return _bat(size, pal, P, backv, t, side)
    if plan in REUSE: return _reuse(plan, size, pal, P, backv, t)
    sc = P.get('scale', 1.0); k = size / 48.0 * sc; cx = size / 2 - .5; gy = size - _pl.GM
    step = 0 if t < .5 else 1; lim = size / 2 - 2.0
    def S(fn):
        c = _ctx(size, pal, sc); fn(c); return _img(c)
    def Pr(fn):
        im = S(fn); out = im.copy(); out.alpha_composite(ImageOps.mirror(im)); return out
    def two(fn):
        """A left part and a right part that take turns stepping: fn(c, lifted)."""
        return [S(lambda c: fn(c, step == 0)), ImageOps.mirror(S(lambda c: fn(c, step == 1)))]
    wk = P.get('wings', 'none'); tk = P.get('tail', 'none'); L = []
    bob = step

    if plan == 'quad':
        bl, bh = P['bl'] * k, P['bh'] * k; leg = P['leg'] * k; lt = P['lt'] * k; ft = P.get('feet', 'paw')
        cy = gy - leg - bh * .82 + bob * (0 if P.get('nobob') else 1); fy = gy - lt * .5
        bulk = 1.3 if (P.get('chest') or P.get('rump')) else 1.18
        rx = min(lim - lt, bh * bulk); sprawl = leg < bh * .85
        na = rad(P.get('neck_ang', 35)); nl = P.get('neck', 5) * k; ny0 = cy - bh * .25; hy = ny0 - math.sin(na) * nl
        nw = min(rx * .8, P.get('neck_w', bh * .62 / k) * k); hr = P['head'] * k; hh = hr * P.get('head_h', .85)
        if sprawl and bl > bh * 1.5:
            ry = min(bl * .62, (gy - 6 * k) / 2.4); base = gy - lt * .6; by = base - ry - bob * 0; top = by - ry; hr = P['head'] * k; hh = hr * P.get('head_h', .85)
            hy = (base - hh * .75) if not backv else (top + hh * .2); ts = P.get('tail_sz', 7) * k; wag = math.sin(t * TAU) * 1.5 * k
            def splay(c, up, near):
                y0 = (by + ry * .45) if near else (by - ry * .5); d = 1.6 * k if up else 0
                p = c.cv.cap(cx - rx * .7, y0, cx - rx - lt * 1.6, y0 + lt * 1.4 - d, lt * 1.2, lt * .95, c.body)
                _foot(c, cx - rx - lt * 1.6, y0 + lt * 1.4 - d, lt * .95, c.body, ft if ft != 'hoof' else 'paw', p)
            def lbody(c):
                cv = c.cv; b = cv.ell(cx, by, rx, ry, c.body); patterns(c, P, cx, by, rx, ry, [b]); bk = P.get('back', 'none')
                if P.get('pattern', 'none') == 'none' and bk == 'none':
                    cv.relit((cv.part == b) & (abs(cv.X - cx) < .7), -.22); cv.relit((cv.part == b) & (abs(abs(cv.X - cx) - rx * .55) < .6) & (((cv.Y - by) % (3.0 * k + 1)) < 1.0), .14)
                if bk == 'shell':
                    sp = cv.ell(cx, by, rx * .95, ry * .88, c.feat); cv.relit((cv.part == sp) & (((cv.X - cx) % (5 * k)) < 1.0), -.22); cv.relit((cv.part == sp) & (((cv.Y - by) % (5 * k)) < 1.0), -.22)
                elif bk != 'none':
                    y = by - ry * .75
                    while y < by + ry * .75:
                        cv.poly([(cx - 1.5 * k, y + 1.4 * k), (cx, y - P.get('back_sz', 4) * k * .55), (cx + 1.5 * k, y + 1.4 * k)], c.feat, .65); y += 4.2 * k
            def ltail(c):
                if tk == 'none': return
                if not backv: c.cv.cap(cx, top + ry * .3, cx + wag, max(2.5, top - ts * .7), max(1.2 * k, bh * .5), .6, c.body)
                else: c.cv.cap(cx, by + ry * .6, cx + wag, min(gy - .5, by + ry + ts * .8), max(1.2 * k, bh * .55), .6, c.body)
            tops = Pr(lambda c: _tops(c, cx, hy, hr, hh, P)); hd = S(lambda c: _head(c, cx, hy, P, backv))
            near = [S(lambda c: splay(c, step == 0, True)), ImageOps.mirror(S(lambda c: splay(c, step == 1, True)))]
            far = [S(lambda c: splay(c, step == 1, False)), ImageOps.mirror(S(lambda c: splay(c, step == 0, False)))]
            L = ([S(ltail)] + far + near + [S(lbody), tops, hd]) if not backv else ([tops, hd] + far + near + [S(lbody), S(ltail)])
            out = Image.new('RGBA', (size, size))
            for im in L: out.alpha_composite(im)
            return out
        def legf(c, up):
            p = _leg(c, cx - rx * (.92 if sprawl else .58), cy + bh * .25, fy - (2.0 * k if up else 0), lt * (1.3 if backv else 1.2), lt * .9, c.body, ft)
            if P.get('socks'): c.cv.repaint((c.cv.Y > gy - leg * .45) & (c.cv.mat == c.body), c.pat)
        def body(c):
            cv = c.cv
            b = cv.ell(cx, cy, rx, bh, c.body, belly=None if backv else c.belly, cut=P.get('belly_cut', .38))
            parts = [b]
            if nl > .5 * k or hy < cy - bh * .5: parts.append(cv.cap(cx, ny0 + .5 * k, cx, hy, nw, nw * .82, c.body, part=b))
            patterns(c, P, cx, cy, rx, bh, parts)
            if P.get('back') == 'mane': crest(c, cx - nw, cx + nw, min(ny0, hy) - nw * .2, 'mane', P.get('back_sz', 4) * .9)
            if backv:
                if P.get('back') == 'shell':
                    sp = cv.ell(cx, cy - bh * .2, rx * 1.02, bh * 1.05, c.feat)
                    cv.relit((cv.part == sp) & (((cv.X - cx) % (5 * k)) < 1.0), -.22); cv.relit((cv.part == sp) & (abs(cv.Y - (cy - bh * .35)) < .6), -.22)
                else: _crest(c, P, cx, cy, rx, bh)
        def behind(c):
            if P.get('back') == 'shell': c.cv.ell(cx, cy - bh * .3, rx * 1.08, bh * 1.05, c.feat)
            else: _crest(c, P, cx, cy, rx, bh)
        ruff = S(lambda c: c.cv.ell(cx, ny0 + 1.0 * k, nw * 1.45, nw * 1.4, c.feat)) if P.get('ruff') else None
        wings = Pr(lambda c: wing(c, cx - rx * .2, cy - bh * .5, wk, P.get('wing', 12), t)) if wk != 'none' else None
        tops = Pr(lambda c: _tops(c, cx, hy, hr, hh, P)); hd = S(lambda c: _head(c, cx, hy, P, backv))
        if not backv: L += [wings, S(behind)] + two(legf) + [S(body), ruff, tops, hd]
        else: L += [tops, hd] + two(legf) + [S(body), ruff, wings, _hang(S(lambda c: tail(c, cx, cy + bh * .1, tk, P.get('tail_sz', 7), t)), cx, cy + bh * .1) if tk != 'none' else None]

    elif plan == 'biped':
        tw, th = P['tw'] * k, P['th'] * k; leg = P['leg'] * k; lt = P['lt'] * k; ft = P.get('feet', 'paw')
        cy = gy - leg - th * .8 + bob; fy = gy - lt * .5; aw = P.get('arm', 6) * k; ar = P.get('arm_r', 1.4) * k
        rx = min(lim - ar * 2.4, max(tw * .92, th * .6))
        nl = P.get('neck', 2) * k; na = rad(P.get('neck_ang', 70)); ny0 = cy - th * .75; hyn = ny0 - math.sin(na) * nl
        hr = P['head'] * k; hh = hr * P.get('head_h', .85); hy = hyn - hh * .55
        def legf(c, up): _leg(c, cx - rx * .5, cy + th * .55, fy - (2.0 * k if up else 0), lt * 1.3, lt * .9, c.body, ft)
        def arm(c, up):
            sw = 1.4 * k if up else -1.0 * k; x = cx - rx - ar * .5; sy = cy - th * .45
            p = c.cv.cap(cx - rx * .8, sy + .5 * k, x, sy + aw + sw, ar * 1.1, ar * .9, c.body)
            if P.get('hands', True): c.cv.ell(x, sy + aw + sw, ar * 1.3, ar * 1.2, c.body, part=p)
            if P.get('claws'):
                for s in (-1, 1): c.cv.cap(x + s * ar * .6, sy + aw + sw + ar * .6, x + s * ar * .8, sy + aw + sw + ar * .6 + 2.0 * k, .8, .4, c.acc, part=p)
        def body(c):
            cv = c.cv
            b = cv.ell(cx, cy, rx, th, c.body, belly=None if backv else c.belly, cut=P.get('belly_cut', .3)); parts = [b]
            if P.get('belly_front') and not backv: cv.repaint((cv.part == b) & (abs(cv.X - cx) < rx * .62) & (cv.Y > cy - th * .5), c.belly)
            if nl > 1.5 * k: parts.append(cv.cap(cx, ny0 + k, cx, hyn, P.get('neck_w', 2.5) * k, P.get('neck_w', 2.5) * k * .85, c.body, part=b))
            patterns(c, P, cx, cy, rx, th, parts)
            if backv:
                if P.get('back') == 'shell':
                    sp = cv.ell(cx, cy - th * .05, rx * .95, th * .95, c.feat); cv.relit((cv.part == sp) & (((cv.Y - cy) % (4.5 * k)) < 1.0), -.22)
                else: _crest(c, P, cx, cy, rx, th)
        def behind(c):
            if P.get('back') == 'shell': c.cv.ell(cx, cy - th * .1, rx * 1.12, th * 1.0, c.feat)
            else: _crest(c, P, cx, cy, rx, th)
        ruff = S(lambda c: c.cv.ell(cx, ny0 + 1.5 * k, rx * .85, th * .35, c.feat)) if P.get('ruff') else None
        wings = Pr(lambda c: wing(c, cx - rx * .3, cy - th * .4, wk, P.get('wing', 12), t)) if wk != 'none' else None
        arms = two(arm) if aw > 0 else []
        tops = Pr(lambda c: _tops(c, cx, hy, hr, hh, P)); hd = S(lambda c: _head(c, cx, hy, P, backv))
        tl = _hang(S(lambda c: tail(c, cx, cy + th * .45, tk, P.get('tail_sz', 7), t)), cx, cy + th * .45) if (tk != 'none' and backv) else None
        if not backv: L += [wings, S(behind)] + two(legf) + [S(body)] + arms + [ruff, tops, hd]
        else: L += [tops, hd] + two(legf) + [S(body)] + arms + [ruff, wings, tl]

    elif plan == 'bird':
        bl, bh = P['bl'] * k, P['bh'] * k; leg = P['leg'] * k; cy = gy - leg - bh * .8 + bob; lr = max(.75, P.get('lt', .9) * k)
        rx = min(lim - 2 * k, bh * 1.02); nl = P.get('neck', 3) * k; na = rad(P.get('neck_ang', 60)); ny0 = cy - bh * .45; hyn = ny0 - math.sin(na) * nl
        hr = P['head'] * k; hh = hr * P.get('head_h', .85); hy = hyn - hr * .2; nw = min(rx * .7, P.get('neck_w', 3) * k); wsz = P.get('wing', 8) * k
        def legf(c, up):
            fy = gy - .6 - (2.0 * k if up else 0); x = cx - rx * .38
            p = c.cv.cap(x, cy + bh * .5, x, fy, lr, lr, c.acc)
            for s in (-1, 0, 1): c.cv.cap(x, fy, x + s * 1.9 * k, fy + .3 + (0 if s else .5), lr, .6, c.acc, part=p)
        def body(c):
            cv = c.cv
            b = cv.ell(cx, cy, rx, bh, c.body, belly=None if backv else c.belly, cut=P.get('belly_cut', .2)); parts = [b]
            if P.get('breast') and not backv: cv.repaint((cv.part == b) & (abs(cv.X - cx) < rx * .6) & (cv.Y > cy - bh * .5), c.belly)
            parts.append(cv.cap(cx, ny0 + k, cx, hyn, nw, nw * .8, c.body, part=b))
            patterns(c, P, cx, cy, rx, bh, parts)
            if backv and tk != 'none':
                ts = P.get('tail_sz', 6) * k
                cv.poly([(cx - rx * .35, cy + bh * .2), (cx + rx * .35, cy + bh * .2), (cx + ts * .75, cy + bh * .3 + ts), (cx - ts * .75, cy + bh * .3 + ts)], c.feat, grad=(.75, .4), part=b)
        def fold(c):
            ww = min(wsz * .3, rx * .42, cx - rx * .98 - 2.5); wh = min(wsz * .8, bh * 1.2)       # folded at the flanks, leaving the breast showing
            wp = c.cv.ell(cx - rx * .98, cy - bh * .05 + wh * .2, ww, wh, c.feat, rot=.12)
            c.cv.cap(cx - rx * 1.0, cy + wh * .6, cx - rx * .85, cy + wh * 1.05, max(.8, wsz * .12), .6, c.pat, part=wp)
        tops = Pr(lambda c: _tops(c, cx, hy, hr, hh, P)); hd = S(lambda c: _head(c, cx, hy, P, backv))
        L += two(legf) + [S(body), Pr(fold), tops, hd] if not backv else [tops, hd] + two(legf) + [S(body), Pr(fold)]

    elif plan == 'serpent':
        r0 = P.get('r', 4) * k; hr = P['head'] * k; hh = hr * P.get('head_h', .85); pt = P.get('pattern', 'bands'); n = 30; pts = []
        span = min(P.get('len', 34) * k * .78 * .95, gy - 3.0 - hh * 2.2); amp = max(r0 * 1.2, min(P.get('amp', 4.5) * k * 1.5, lim - r0 * 1.2 - 1.5)); bot = (gy - r0 * .9) if backv else (gy - hh * .9 - 2.6)
        for i_ in range(n + 1):
            u = i_ / n; r = r0 * (0.3 + 0.7 * min(1, u * 2.6)) * (1.0 if u < .92 else 1 - (u - .92) * 1.5)
            sway = math.sin(u * 1.35 * TAU + t * TAU) * amp * (1 - max(0, (u - .78) / .22))
            y = (bot - span + u * span) if not backv else (bot - u * span)
            pts.append((cx + sway, y, r))
        def body(c):
            cv = c.cv; b = None
            for i_ in range(len(pts) - 1):
                a, q = pts[i_], pts[i_ + 1]; b = cv.cap(a[0], a[1], q[0], q[1], a[2], q[2], c.body, part=b)
            sel = cv.part == b
            for i_ in range(2, len(pts) - 2, 3 if pt == 'bands' else 2):
                a = pts[i_]; near = (abs(cv.Y - a[1]) < (1.2 * k if pt == 'bands' else .6)) & (abs(cv.X - a[0]) < a[2] + 1)
                if pt == 'bands' and i_ % 2 == 0: cv.repaint(sel & near, c.pat, only=c.body)
                elif pt == 'diamond': cv.repaint(sel & ((abs(cv.X - a[0]) + abs(cv.Y - a[1])) < 1.5 * k), c.pat, only=c.body)
                elif pt not in ('bands', 'diamond'): cv.relit(sel & near, -.2)
            if P.get('back', 'none') in ('spikes', 'fins'):
                for i_ in range(4, len(pts) - 4, 4):
                    a = pts[i_]; cv.poly([(a[0] - 1.3 * k, a[1] + 1.2 * k), (a[0], a[1] - P.get('back_sz', 3) * k * .7), (a[0] + 1.3 * k, a[1] + 1.2 * k)], c.feat, .65)
        hx = cx; hy = (pts[-1][1] - hh * .15) if not backv else (pts[-1][1] - hh * .5)
        def hood(c): c.cv.ell(hx, hy + (0 if backv else .5 * k), hr * 1.55, hr * 1.4, c.body, belly=c.pat, cut=-.2)
        def headf(c):
            _head(c, hx, hy, P, backv)
            if not backv:
                nn = int(math.floor(hx)); c.cv.px(nn, hy + hh + .5, (210, 60, 70)); c.cv.px(nn + 1, hy + hh + .5, (210, 60, 70)); c.cv.px(nn - 1, hy + hh + 1.5, (210, 60, 70)); c.cv.px(nn + 2, hy + hh + 1.5, (210, 60, 70))
        hoodl = S(hood) if P.get('hood') else None; tops = Pr(lambda c: _tops(c, cx, hy, hr, hh, P))
        L += [S(body), hoodl, tops, S(headf)] if not backv else [S(body), tops, S(headf), hoodl]

    elif plan == 'bug':
        al, ah = P.get('al', 10) * k, P.get('ah', 7) * k; legs = int(P.get('legs', 3)); leg = P.get('leg', 6) * k
        cy = gy - leg * .72 - ah * .55 + bob; lr = max(.8, P.get('lt', 1.0) * k); hr = P['head'] * k; tl, thh = P.get('tl', 4.5) * k, P.get('thh', 4.2) * k
        rx = min(lim - leg * .9, ah * 1.08); hy = cy + ah * .2; shell = P.get('shell', True)
        def legset(c):
            for i in range(legs):
                up = 1.8 * k if (i + step) % 2 == 0 else 0; x0 = cx - rx * .45; out = rx * .55 + (i + 1) * leg * .34
                p = c.cv.cap(x0, cy + ah * .3, cx - out * .8, cy + ah * .1 - leg * .28, lr, lr, c.body)
                c.cv.cap(cx - out * .8, cy + ah * .1 - leg * .28, cx - out - leg * .12, gy - .6 - up, lr, max(.6, lr * .7), c.body, part=p)
        def abdomen(c):
            cv = c.cv
            ab = cv.ell(cx, cy, rx, ah, c.feat if shell else c.body, belly=None if backv else c.belly, cut=.55)
            if shell: cv.relit((cv.part == ab) & (abs(cv.X - cx) < .6) & (cv.Y < cy + ah * .5), -.25)
            patterns(c, dict(P, pattern=P.get('pattern', 'none')), cx, cy, rx, ah, [ab])
            if backv: _crest(c, P, cx, cy, rx, ah)
        def sting(c):
            R = P.get('tail_sz', 8) * k; top = cy - ah * .4 - 2 * R; cv = c.cv
            p = cv.cap(cx, cy - ah * .2, cx, top + 2.3 * k, 2.3 * k, 1.6 * k, c.body)
            b = cv.ell(cx, top + 2.2 * k, 2.3 * k, 2.1 * k, c.feat, part=p)
            if not backv: cv.cap(cx, top + 3.4 * k, cx, top + 6.4 * k, 1.1 * k, .4, c.acc, part=p)
        def front(c):
            cv = c.cv
            th_ = cv.ell(cx, cy + ah * .12, min(rx * .8, thh * 1.1), thh, c.body, belly=None if backv else c.belly, cut=.5)
            if P.get('antenna', True):
                for s in (-1, 1):
                    cv.cap(cx + s * hr * .3, hy - hr * .5, cx + s * (hr * .3 + 3.2 * k), hy - 6.5 * k - bob, .7, .5, c.dark, part=th_)
            _head(c, cx, hy, P, backv)
            if not backv and P.get('mandible'):
                for s in (-1, 1): cv.cap(cx + s * hr * .55, hy + hr * .5, cx + s * hr * .2, hy + hr * .5 + 3.0 * k, 1.0 * k, .5, c.acc)
        def pincer(c):
            p = c.cv.cap(cx - thh * .7, cy + ah * .25, cx - rx - 2.5 * k, hy + hr * .4, 1.3 * k, 1.5 * k, c.body)
            q = c.cv.ell(cx - rx - 3.2 * k, hy + hr * .3 - 1.2 * k, 2.2 * k, 3.0 * k, c.acc, part=p)
            c.cv.relit((c.cv.part == q) & (abs(c.cv.X - (cx - rx - 3.2 * k)) < .6) & (c.cv.Y < hy + hr * .3 - 1.2 * k), -.45)
        wings = Pr(lambda c: wing(c, cx - rx * .15, cy - ah * .55, 'bug', P.get('wing', 11), t * 2 + .2)) if wk != 'none' else None
        st = S(sting) if P.get('stinger') else None; pn = Pr(pincer) if P.get('pincer') else None
        if not backv: L += [wings, st, S(lambda c: _crest(c, P, cx, cy, rx, ah)), Pr(legset), S(abdomen), S(front), pn]
        else: L += [pn, S(front), Pr(legset), S(abdomen), wings, st]

    elif plan == 'frog':
        bl, bh = P.get('bl', 10) * k, P.get('bh', 7.5) * k; hr = P['head'] * k; sq = .04 * step
        cy = gy - bh * (.92 - sq) - 1.5 * k; rx = min(lim - 3.5 * k, max(bh * 1.2, bl * .8)); hy = cy - bh * .42; toe = c_ = None
        def hind(c, up):
            x = cx - rx * .82
            p = c.cv.ell(x, cy + bh * .35, bh * .46, bh * .5, c.body)
            c.cv.cap(x - .5 * k, gy - 1.2 - (1.2 * k if up else 0), x - 4.2 * k, gy - 1.0 - (1.2 * k if up else 0), 1.3 * k, .8, c.acc if P.get('toes') else c.body, part=p)
        def fore(c, up):
            x = cx - hr * .6; fy = gy - 1.2 - (1.5 * k if up else 0)
            p = c.cv.cap(x, cy + bh * .35, x - .4 * k, fy, 1.7 * k, 1.3 * k, c.body)
            c.cv.cap(x - .4 * k, fy, x - 2.6 * k, fy + .2, 1.2 * k, .7, c.acc if P.get('toes') else c.body, part=p)
        def body(c):
            b = c.cv.ell(cx, cy, rx, bh * (1 - sq), c.body, belly=None if backv else c.belly, cut=.3)
            patterns(c, P, cx, cy, rx, bh, [b])
            if backv: _crest(c, P, cx, cy, rx, bh)
        def headf(c):
            cv = c.cv
            h = cv.ell(cx, hy, hr * 1.12, hr * .78, c.body, belly=None if backv else c.belly, cut=.35)
            if P.get('throat') and not backv: cv.ell(cx, hy + hr * .6, hr * .7, hr * (.5 + .15 * step), c.belly, part=h)
            for s in (-1, 1):
                cv.ell(cx + s * hr * .62, hy - hr * .62, 2.4 * k, 2.3 * k, c.body, part=h)
                if not backv: eye(c, cx + s * hr * .62 + (1 if s < 0 else 0), hy - hr * .62 - .3 * k, P.get('eye', 'round'))
            if not backv:
                for i in range(int(-hr * .8), int(hr * .8) + 1): cv.px(cx + i, hy + hr * .2 + (1 if abs(i) > hr * .55 else 0), cv.outs[c.body])
        hk = P.get('horns', 'none')
        horns = Pr(lambda c: horn(c, cx - hr * .62 - 1.0 * k, hy - hr * .62 - 1.5 * k, hk, P.get('horn', 4), -1)) if hk != 'none' else None
        tl = _hang(S(lambda c: tail(c, cx, cy + bh * .2, tk, P.get('tail_sz', 6), t)), cx, cy + bh * .2) if tk != 'none' else None
        if not backv: L += two(hind) + [S(body), horns, S(headf)] + two(fore)
        else: L += [horns, S(headf)] + two(fore) + two(hind) + [S(body), tl]

    elif plan == 'golem':
        tw, th = P.get('tw', 10) * k, P.get('th', 9) * k; Lg = P.get('leg', 6) * 1.1 * k; lw = P.get('lt', 3.2) * .82 * k
        al = P.get('arm', 10) * 1.12 * k; ar = P.get('arm_r', 3.4) * .92 * k; hr = P['head'] * 1.18 * k
        f = min(1.0, (lim - 1.5) / (tw * .98 + ar * 2.4)); twf = tw * f; hipy = gy - Lg + bob; TH = th * 1.7; shy = hipy - TH
        def legf(c, up): golem_leg(c, cx - twf * .44, gy, Lg, lw, c.body, 0.0, 1.6 * k if up else 0.0, front=True); seams(c)
        def arm(c, up):
            sw = (-1.6 if up else 0.0) * k; x = cx - twf * .98 - ar * .7; sy = shy + ar * 1.35
            boulder(c, x - ar * .15, sy + al * .30 + sw * .3, ar * 1.0, ar * 1.15, c.body, -.05)
            boulder(c, x - ar * .25, sy + al * .64 + sw * .6, ar * 1.2, ar * 1.3, c.body, 0.0, rot=.3)
            boulder(c, x - ar * .2, sy + al + sw, ar * 1.5, ar * 1.4, c.body, .03, rot=.1)
            boulder(c, x + ar * .1, sy, ar * 1.55, ar * 1.5, c.body, .05, rot=.2); seams(c)
            if P.get('shoulder') == 'crystal': crest(c, x - ar * 1.6, x + ar * 1.7, sy - ar * 1.2, 'crystal', P.get('back_sz', 5))
            if P.get('shoulder') == 'moss': crest(c, x - ar * 1.7, x + ar * 1.8, sy - ar * 1.15, 'moss', P.get('back_sz', 5))
        def body(c):
            cv = c.cv
            rock(c, [(cx - twf * .66, shy + TH * .56), (cx + twf * .66, shy + TH * .56), (cx + twf * .5, hipy + Lg * .16), (cx, hipy + Lg * .3), (cx - twf * .5, hipy + Lg * .16)], c.body, -.10)
            torso = rock(c, [(cx - twf * 1.0, shy + TH * .22), (cx - twf * .7, shy), (cx + twf * .7, shy), (cx + twf * 1.0, shy + TH * .22), (cx + twf * .76, shy + TH * .64), (cx - twf * .76, shy + TH * .64)], c.body)
            seams(c)
            if P.get('cracks', True) and not backv:
                rs = np.random.RandomState(P.get('seed', 3)); x_, y_ = cx - twf * .3, shy + TH * .12; wd = 2 if k >= 2.6 else 1
                for i in range(int(11 * k)):
                    x_ += rs.choice([0, 1, 1]); y_ += rs.choice([1, 1, 0])
                    for q in range(wd):
                        if cv.part[int(min(size - 1, y_)), int(min(size - 1, x_ + q))] == torso: cv.px(x_ + q, y_, rgb(P['crack']) if P.get('crack') else cv.outs[c.body], bool(P.get('crack')))
            if backv and P.get('back', 'none') != 'none': crest(c, cx - twf * .6, cx + twf * .6, shy + TH * .2, P['back'], P.get('back_sz', 5))
        hy = shy - hr * .42
        def headf(c): golem_head(c, cx, hy, hr, P, True, backv)
        hk = P.get('horns', 'none')
        horns = Pr(lambda c: horn(c, cx - hr * .5, hy - hr * .8, hk, P.get('horn', 4), -1)) if hk != 'none' else None
        behind = S(lambda c: crest(c, cx - twf * .6, cx + twf * .6, shy + TH * .12, P['back'], P.get('back_sz', 5))) if P.get('back', 'none') != 'none' else None
        if not backv: L += [behind] + two(legf) + [S(body)] + two(arm) + [horns, S(headf)]
        else: L += [horns, S(headf)] + two(legf) + [S(body)] + two(arm)

    else:                                          # seal
        bl, bh = P.get('bl', 13) * k, P.get('bh', 6.5) * k; und = .6 * k * step; cy = gy - bh * .95
        hy = cy - bh * (1.05 + P.get('neck', .5)) - und; rx = min(lim - 2.5 * k, bh * 1.45); hr = P['head'] * k; hh = hr * P.get('head_h', .85)
        def flip(c, up):
            x = cx - rx * .8; fy = gy - 1.3 - (1.2 * k if up else 0)
            p = c.cv.cap(x, cy + bh * .45, x - 1.6 * k, fy, 2.2 * k, 1.4 * k, c.body)
            c.cv.cap(x - 1.6 * k, fy, x - 4.6 * k, fy + .3, 1.5 * k, .8, c.body, part=p)
        def body(c):
            cv = c.cv
            b = cv.ell(cx, cy + bh * .1, rx, bh * .95, c.body)
            ch = cv.cap(cx, cy, cx, hy + hh * .4, bh * 1.05, bh * .7, c.body, part=b)
            if not backv: cv.repaint(np.isin(cv.part, [b, ch]) & (abs(cv.X - cx) < rx * .55) & (cv.Y > cy - bh * .9), c.belly)
            patterns(c, P, cx, cy, rx, bh, [b, ch])
            if backv: _crest(c, P, cx, cy, rx, bh, top=cy - bh * .8)
        trail = S(lambda c: c.cv.ell(cx, cy - bl * .28, rx * .8, bl * .5, c.body)) if not backv else None
        Ps = dict(P); Ps['muzzle'] = True; Ps.setdefault('snout', 3)
        tops = Pr(lambda c: _tops(c, cx, hy, hr, hh, P)); hd = S(lambda c: _head(c, cx, hy, Ps, backv))
        fl = _hang(S(lambda c: tail(c, cx, cy + bh * .5, 'fluke', P.get('tail_sz', 6), t)), cx, cy + bh * .5)
        L += [trail] + two(flip) + [S(body), tops, hd] if not backv else [tops, hd] + two(flip) + [S(body), fl]

    out = Image.new('RGBA', (size, size))
    for im in L:
        if im is not None: out.alpha_composite(im)
    return out
