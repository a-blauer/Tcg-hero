"""Opening a pack (digging test). What digging itself sounds like is art_src/foley/set_dig.py now."""
from kit import *
from reg import snd
from sounds_shop import wood, board, tick

@snd('pack_tear', 2)
def pack_tear(r, k):
    """A foil pack torn open along the top."""
    d = 0.42; e = env(d, [(0, 0), (0.03, 0.8), (0.22, 1), (0.34, 0.6), (d, 0)], 1.0)
    rip = crackle(r, d, 6500, 1800, 9000, e, 0.0005) * 0.7 + bp(white(r, d), 2400, 8000) * e * (0.5 + 0.5 * np.abs(lp(r.standard_normal(N(d)), 60)) * 6) * 0.10
    foil = crackle(r, 0.3, 1400, 3000, 9500, env(0.3, [(0, 0), (0.05, 1), (0.3, 0)], 1.0), 0.0005) * 0.3
    return finish(place(rip, (foil, 0.12)), 300, 12000, space='shop', wet=0.06, fade=0.05)
