# 1.3.0: a large picture of every piece of armor, for where you look at it up close (assets/ui/gear_big.png, shown by src/gear_ui.gd).
# A row for each of the 24 zone sets, then one for each of the six grades; across it the helm, the body, the gloves, the boots, each in a
# cell of 96 x 80. A helm is drawn afresh at three times the size from the same shapes as the one the hero wears (so its curves, slits
# and horns are finer, not just bigger), on a wooden stand. A body and a pair of boots are the hero's own layers for that piece, cut
# free of the hero and enlarged three times with their edges smoothed (Scale3x).
#   python3 art130_gear_big.py      (after art92_people.py all, art111_zone_armor.py and art111_zone_icons.py)
import os, types
import numpy as np
from PIL import Image
import art92_people_kit as K
import art92_people_heads as Hd
import art92_people as A
import art111_zone_sets as Z
from art111_zone_icons import glove

S = 3; CW, CH = 96, 80
Base = Hd.Shp
class BigShp(Base):
    def E(s, cx, cy, rx, ry): return s.c.ellipse(s.hx + cx * S, s.hy + cy * S, max(0.6, rx * S), max(0.6, ry * S))
    def Pg(s, pts): return s.c.poly([(s.hx + x * S, s.hy + y * S) for x, y in pts])
    def R(s, x0, y0, x1, y1): return s.c.rect(s.hx + int(x0 * S), s.hy + int(y0 * S), s.hx + int(x1 * S), s.hy + int(y1 * S))
    def ball(s, m, cx, cy, rx, ry, **kw): return Base.ball(s, m, cx * S, cy * S, rx * S, ry * S, **kw)
    def band(s, m, cx, cy, rx, ry, **kw): return Base.band(s, m, cx * S, cy * S, rx * S, ry * S, **kw)
    def line(s, pts, step=1): s.lines.append(([(x * S, y * S) for x, y in pts], step))


def big_helm(tier):
    """The helm of a zone set (100 + n) or a grade (1-6), three times the size, on a stand."""
    fig = K.Fig(dict(K.KEY), w=44 * S, h=36 * S); hx, hy = 14 * S, 11 * S; b = types.SimpleNamespace(hx=hx, hy=hy)
    old = Hd.Shp; Hd.Shp = BigShp
    try:
        st = BigShp(fig, hx, hy, 'wood_light')
        st.ball(st.E(7.0, 6.6, 6.9, 7.2), 5.0, 3.0, 9.0, 9.0, amb=0.4); st.ball(st.R(5, 12, 9, 17), 5.0, 12.0, 4.0, 6.0, amb=0.3); st.ball(st.E(7.0, 18.0, 6.0, 1.6), 5.0, 17.0, 7.0, 2.0, amb=0.4); st.lay()
        Hd.helm(fig, tier, 'f', b)
    finally: Hd.Shp = old
    im = fig.render(); return im if isinstance(im, Image.Image) else Image.fromarray(im)


def scale3x(im):
    """Scale3x (AdvMAME3x): three times the size, a diagonal edge kept a clean diagonal."""
    a = np.array(im.convert('RGBA')); h, w = a.shape[:2]; p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge'); out = np.zeros((h * 3, w * 3, 4), np.uint8)
    def eq(x, y): return bool((x == y).all())
    for y in range(h):
        for x in range(w):
            A_, B, C = p[y, x], p[y, x + 1], p[y, x + 2]; D, E, F = p[y + 1, x], p[y + 1, x + 1], p[y + 1, x + 2]; G, H, I = p[y + 2, x], p[y + 2, x + 1], p[y + 2, x + 2]
            o = [E] * 9
            if not eq(B, H) and not eq(D, F):
                if eq(D, B): o[0] = D
                if (eq(D, B) and not eq(E, C)) or (eq(B, F) and not eq(E, A_)): o[1] = B
                if eq(B, F): o[2] = F
                if (eq(D, B) and not eq(E, G)) or (eq(D, H) and not eq(E, A_)): o[3] = D
                if (eq(B, F) and not eq(E, I)) or (eq(H, F) and not eq(E, C)): o[5] = F
                if eq(D, H): o[6] = D
                if (eq(D, H) and not eq(E, I)) or (eq(H, F) and not eq(E, G)): o[7] = H
                if eq(H, F): o[8] = F
            for k in range(9): out[y * 3 + k // 3, x * 3 + k % 3] = o[k]
    return Image.fromarray(out, 'RGBA')


def frame(name, row=1, f=0):
    im = Image.open(os.path.join(A.OUT, name + '.png')).convert('RGBA'); return im.crop((f * K.W, row * K.H, f * K.W + K.W, row * K.H + K.H))


def only_new(piece, base):
    """What the piece adds to the bare hero: every pixel of it that is not the hero's own."""
    a = np.array(piece); b = np.array(base); a[(a == b).all(-1)] = 0; return Image.fromarray(a, 'RGBA')


def cell(im):
    bb = im.getbbox(); out = Image.new('RGBA', (CW, CH))
    if bb is None: return out
    im = im.crop(bb)
    if im.width > CW - 2 or im.height > CH - 2:
        k = min((CW - 2) / im.width, (CH - 2) / im.height); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)
    out.alpha_composite(im, ((CW - im.width) // 2, (CH - im.height) // 2)); return out


if __name__ == '__main__':
    bare = frame('hero_body_0'); rows = [(100 + n, Z.SETS[n]) for n in range(len(Z.SETS))] + [(t, None) for t in range(1, 7)]
    sheet = Image.new('RGBA', (CW * 4, CH * len(rows)))
    for r, (t, s) in enumerate(rows):
        sheet.alpha_composite(cell(big_helm(t)), (0, r * CH))
        body = only_new(frame('hero_body_%d' % t), bare).crop((0, 16, K.W, K.GROUND - 6)); sheet.alpha_composite(cell(scale3x(body)), (CW, r * CH))
        if s is not None: gl = glove(s)
        else:
            met = {1: 'wood', 2: 'iron', 3: 'steel', 4: 'mithril', 5: 'leaf_dark', 6: 'gold'}[t]; gl = glove(dict(mat=met, trim=met, acc='brass', greave='plate' if t > 1 else 'cuff'))
        sheet.alpha_composite(cell(scale3x(gl)), (CW * 2, r * CH))
        boots = frame('hero_boots_%d' % t).crop((0, K.GROUND - 16, K.W, K.H)); sheet.alpha_composite(cell(scale3x(boots)), (CW * 3, r * CH))
        print('row', r, 'tier', t)
    sheet.save(os.path.join(os.path.dirname(A.OUT), 'ui', 'gear_big.png')); print('wrote assets/ui/gear_big.png', sheet.size)
    prev = Image.new('RGBA', sheet.size, (60, 50, 44, 255)); prev.alpha_composite(sheet); prev.save('/tmp/gear_big.png')
