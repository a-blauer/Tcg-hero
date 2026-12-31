"""The dig, the full game: the fifth grade of axe and pick, in adamant, beside the four in the desk's sheet of pictures (tool0 to tool3). Run once; again does no harm."""
import json, glob
from PIL import Image
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
# ---- the pick and the axe in the hero's hand, in the metal of each grade: assets/actors/wr_pick_<grade>.png, wr_axe_<grade>.png (friends see them too: a player's weapon is sent by the name of its picture)
A = R + 'assets/actors/'; IR = [(49, 50, 55), (94, 96, 103), (122, 124, 132), (192, 198, 210)]
METAL = {0: [(58, 40, 34), (110, 78, 60), (140, 98, 70), (184, 140, 104)], 1: IR, 2: [(62, 66, 82), (120, 126, 146), (160, 168, 190), (224, 232, 246)], 3: [(30, 92, 120), (84, 164, 190), (128, 206, 224), (206, 246, 252)], 4: [(20, 60, 40), (46, 104, 68), (78, 152, 102), (140, 232, 168)]}
def hands():
    for n in ('wr_pick', 'wr_axe'):
        base = Image.open(A + n + '.png').convert('RGBA')
        for g, c in METAL.items():
            o = base.copy(); p = o.load(); m = dict(zip(IR, c))
            for y in range(o.height):
                for x in range(o.width):
                    v = p[x, y]
                    if v[3] and v[:3] in m: p[x, y] = ((168, 92, 52) if g == 0 and (x * 7 + y * 5) % 6 == 0 and v[:3] != IR[0] else m[v[:3]]) + (v[3],)
            o.save(A + '%s_%d.png' % (n, g))

def desk():
    global R
    J = R + 'data/desk280.json'; raw = open(J).read(); d = json.loads(raw); f = glob.glob(R + 'assets/ui/desk280*.png')[0]; im = Image.open(f).convert('RGBA'); P = json.load(open(R + 'data/palette.json'))['ramps']
    def ramp(n): return [tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else tuple(c[:3]) for c in P[n]]
    b = d['tool3']; src = im.crop((b[0], b[1], b[0] + b[2], b[1] + b[3])); px = src.load(); ad = [(14, 44, 30), (30, 78, 50), (46, 104, 68), (78, 152, 102), (140, 232, 168)]; out = src.copy(); q = out.load()
    for y in range(src.height):
        for x in range(src.width):
            r, g, c, a = px[x, y]
            if a and c >= r - 4 and r + g + c > 170: v = (r + g + c) / 765.; k = min(len(ad) - 1, max(0, int(v * len(ad) * 1.02))); q[x, y] = ad[k] + (a,)
    x0, y0 = (d['tool4'][0], d['tool4'][1]) if 'tool4' in d else (127, 637)
    free = im.crop((x0, y0, x0 + 24, y0 + 24)).getbbox() is None or 'tool4' in d; print('free', free, im.size)
    if not free:
        im2 = Image.new('RGBA', (im.width, im.height + 26)); im2.paste(im, (0, 0)); x0, y0 = 2, im.height + 1; im = im2
    im.paste(out, (x0, y0)); im.save(f); d['tool4'] = [x0, y0, 24, 24]; open(J, 'w').write(json.dumps(d))
    s = Image.new('RGBA', (24 * 8 * 5, 192), (70, 50, 40, 255))
    for k in range(5): z = d['tool%d' % k]; s.alpha_composite(im.crop((z[0], z[1], z[0] + z[2], z[1] + z[3])).resize((192, 192), Image.NEAREST), (k * 192, 0))
    s.convert('RGB').save('/tmp/tools5.png')

if __name__ == '__main__': desk(); hands()
