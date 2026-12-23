# 1.10.1: Old Bristleback, painted again with the painter of the wild animals (art200_beasts.py) at twice their size: a boar built like one,
# with a high shoulder under a ridge of thorns, a long heavy head carried low, a red eye, tusks as long as its snout and an old scar.
#   python3 art211_boar.py view      /tmp/v.png        python3 art211_boar.py install
from art200_beasts import *
def ridge(f, ra, rf, h, p, g, o):
    """Thorns along the back, tallest over the shoulder, with thistles in flower among them."""
    n = 11
    for i in range(n):
        t = i / (n - 1); x = ra[0] - 3 + (h[0] - 1 - ra[0]) * t; top = (ra[1] - o['hb'] + 1.2) * (1 - t) + (rf[1] - o['cb'] - 1.0) * t if t < .72 else (rf[1] - o['cb'] - 1.0) * (1 - (t - .72) / .28) + (h[1] - 4.2) * (t - .72) / .28
        fl = i in (2, 5, 7); l = 3.6 + 4.6 * math.exp(-((t - .62) / .26) ** 2) - (1.4 if fl else 0); lean = -2.2 - 1.2 * (i % 2)
        f.plate([(x - 1.5, top + 2.4), (x + lean, top - l), (x + 1.7, top + 2.2)], g(None, 'B') if i % 2 else deep(g(None, 'B')), n=(-.2, -.2))
        if fl: f.ball((x + lean, top - l - .2), 1.7, 1.4, g(None, 'C')); f.plate([(x + lean - 1.6, top - l - .8), (x + lean, top - l - 3), (x + lean + 1.6, top - l - .8)], light(g(None, 'C')), n=(0, -.3))
def tusks(f, ra, rf, h, p, g, o):
    x, y = h[0] + 5.6, h[1] + 5.4
    for a, k in ((3.6, .66), (0, 1.)): f.limb((x + a, y), (x + a + 2.4, y - 1.6 * k), 1.35 * k, 1.1 * k, 'marble'); f.limb((x + a + 2.4, y - 1.6 * k), (x + a + 2.6, y - 6.2 * k), 1.1 * k, .35, 'marble')
    for a in range(3): f.line((rf[0] - 4 + a * 2.2, rf[1] - 3 + a * .4), (rf[0] - 5.6 + a * 2.2, rf[1] + 3.4 + a * .4), 'clay:%d' % (3 if a == 1 else 2))      # three old claw marks
SPEC = beast(S=80, cx=-3, L=10.6, ln=9.4, hb=7.6, cb=9.6, neck=(8.6, .8), r=6.8, sn=9.4, s0=5, s1=3, droop=3.4, el=6, tail='curl', snoutdisc='cloth_pink', hoof=1, hump=3.4, muz='A', cheek=0, th=1.25, iris='fire', mane_=ridge, manef=bristlef('B', 7), over=tusks)
K = ('bark', 'leaf_dark', 'petal_violet')
def frames():
    SCALE[0] = 2.; fr = grounded(SPEC(K)); SCALE[0] = 1.; return fr
if __name__ == '__main__':
    fr = frames(); S = fr[0].shape[0]; print(len(fr), S)
    if 'install' in sys.argv: Image.fromarray(np.concatenate(fr, 1)).save(ROOT + 'assets/creatures/beasts/meadow.png')
    im = Image.new('RGB', (5 * S, 3 * 110), (120, 160, 90))
    for i, q in enumerate(fr[:15]): t = Image.fromarray(q); im.paste(t.crop((0, S - 110, S, S)), (i % 5 * S, i // 5 * 110), t.crop((0, S - 110, S, S)))
    im.resize((im.width * 2, im.height * 2), 0).save('/tmp/v.png')
