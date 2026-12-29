"""1.28.0: every creature and enemy, drawn from the models.

  python3 art400_wild.py look <names> [anim n sides scale]     draws them to /tmp/clay/wild.png: from the side, the front, behind, and three quarters; or an animation's pictures
"""
import sys, os
from art400_wild_defs import *
import art400_folk as FO, art400_foes as FE, art400_moves as MV, art400_great as GR, art400_lords as LO, art400_chiefs as CH, art400_acts as AC
# ==================================================================== drawing
for n_, (o_, c_) in FO.FOLK.items(): CREATURES[n_] = ({**dict(side=24), **o_, **dict(build=WA.Walker, moves=WA.Walker.pose)}, {**FO.IRON, **c_})
for n_, (o_, c_) in FE.FOES.items(): CREATURES[n_] = (o_, c_)
for n_, (o_, c_) in GR.GREAT.items(): CREATURES[n_] = ({**o_, 'name': n_}, c_)
for n_, (o_, c_) in CH.CHIEFS_.items(): CREATURES[n_] = ({'side': 24, **o_, 'name': n_}, c_)
# How large each is drawn against its measures, so that a line of them next to a person is right: a goblin comes up to his chest, a troll looks him in the eye though it stoops, a
# golem is a head taller than he is, a bee is as long as his forearm.
SCALE = {'sandstone_golem': 1.42, 'ice_golem': 1.35, 'crystal_golem': 1.42, 'lava_golem': 1.38, 'stone_sentinel': 1.38, 'gourd_golem': 1.2, 'bone_colossus': 1.55, 'elder_bear': 1.2, 'plains_bison': 1.14, 'woolly_yak': 1.1, 'rust_knight': 1.2, 'gargoyle': 1.12, 'bloom_shambler': 1.2,
         'foe_troll': 1.5, 'foe_troll_chief': 1.56, 'foe_yeti': 1.36, 'foe_slaggolem': 1.36, 'foe_sporehulk': 1.4, 'foe_cinder': 1.32, 'foe_marauder': 1.2, 'foe_howler': 1.2, 'foe_khan': 1.24, 'foe_stump': 1.2, 'foe_gourd': 1.15, 'foe_rotter': 1.2, 'foe_goblin': 1.22, 'foe_cutter': 1.2,
         'foe_mauler': 1.06, 'foe_hornet': 1.0, 'foe_gulper': 1.1, 'foe_chillwraith': 1.18, 'foe_prismeye': 1.15, 'foe_lurker': 1.1, 'foe_vulture': 1.15}
def opened(o, spot, **k):
    """The same creature with its guard knocked away: how it hangs, and the soft place that shows."""
    o = dict(o); before = o.get('more_pose'); more = o.get('more')
    def poses(p, anim, i, n):
        if before: before(p, anim, i, n)
        for a, v in k.items(): p[a] = p.get(a, 0.) + v
    def draws(b): more and more(b); b.m.on(None); spot(b)
    o.update(more_pose=poses, more=draws); return o
def crab_spot(b): b.m.paint(b.g, b.T.p(5.8, -.6, 0), (3.6, 3.0, 5.2), 'flesh', only='hide'); [b.m.paintlimb(b.g, b.T.p(1.0, 4.8, z), b.T.p(4.6, 3.0, z * 1.6 + .8), .45, .3, 'flesh', only='hide') for z in (-2.4, .4, 2.8)]
def shell_spot(b):
    c, r = b.sc, b.sr; on = lambda x, z: c + b.R @ V(x * r[0], r[1] * math.sqrt(max(0., 1 - x * x - z * z)) * 1.0, z * r[2])
    for e in (1, -1):
        for L in (((-.62, .10), (-.30, .34), (.02, .18), (.34, .46), (.66, .40)), ((-.30, .34), (-.34, .66), (-.10, .84)), ((.34, .46), (.22, .78)), ((.02, .18), (.10, -.02))): [b.m.paintlimb(b.sg, on(x0, z0 * e), on(x1, z1 * e), .85, .7, 'flesh') for (x0, z0), (x1, z1) in zip(L, L[1:])]
def sting_spot(b): b.m.paint(b.g, b.T.p(.4, 1.0, 0), (5.2, 1.9, 4.6), 'flesh', only='hide')
for n_, spot_, k_ in (('foe_snapper', crab_spot, dict(claw=1.1, rear=-.5, pitch=7., bob=-.6, jaw=.7)), ('foe_gulper', shell_spot, dict(neck=-14., head=8., jaw=.8, bob=-1.4, pitch=-3.)), ('foe_shardstalker', sting_spot, dict(tail=46., claw=1.0, pitch=6., bob=-.6))):
    CREATURES[n_ + '_open'] = (opened(CREATURES[n_][0], spot_, **k_), {**CREATURES[n_][1], 'flesh': 'cloth_pink'}); SCALE[n_ + '_open'] = SCALE.get(n_, 1.)
for n_ in CREATURES: CREATURES[n_][0].setdefault('scale', SCALE.get(n_, 1.25 if n_ in FO.FOLK else 1.))
def turns(o): s = o.get('side', 0) * .75; return {'s': s, 'q': 45 + s * .25, 'f': 90, 'r': -45, 'b': -90}
def shot(name, view='s', anim='idle', i=0, n=6, k=1.0, w=88, h=84, tilt=16, ss=3, turn=None):
    """One picture of it, still without color. view: s from the side, q coming at a slant, f coming, r going at a slant, b going. k: how many times its size."""
    sh, o, dx = seen(name, view, anim, i, n, k, tilt, ss, turn, w, h); return sh, o
def body(name, anim, i, n):
    """A figure in one of its poses: (it, its table, how large, how it is turned over, how far off the ground, how far it has spun round, how high it is raised)."""
    o, c = CREATURES[name]; spin = rise = 0.
    if anim in o.get('does', {}): p, spin, rise, lie, size = AC.pose(o, anim, i, n, bool(o['does'][anim].get('loop'))); K = MV.kind(o); pre = None if lie < .02 else (rot(0, 0, -84. * lie) if K in ('quad', 'bug', 'bird') else rot(80. * lie)); down = 0. if pre is not None else None
    else: p, size, pre, down = MV.pose(o, anim, i, n)
    return (o['build'] if 'build' in o else o.get('make', Quad))(o, p), o, size, pre, down, spin, rise
def seen(name, view, anim, i, n, k=1.0, tilt=16, ss=3, turn=None, w=None, h=None):
    """What the camera sees of it: (the Shot, its table, how far to the side it is set). As large as it has to be, unless w and h say."""
    b, o, size, pre, down, spin, rise = body(name, anim, i, n); kk = k * size * o.get('scale', 1.); tilt = o.get('tilt', tilt); turn = (turns(o)[view] if turn is None else turn) + spin; dx = int(round(o.get('cx', 0) * kk)) if view == 's' else 0; up = int(round(rise * kk))
    if w is not None: return b.m.look(w, h, turn=turn, tilt=tilt, foot=h - 8 - up, ss=ss, cx=w / 2 + dx, k=kk, pre=pre, down=down), o, 0
    Q, T, to, _ = b.m.rows(turn, tilt, kk, pre, down); A = Q[Q[:, 1] == ADD]; e = A[:, 23] + 2.; x0 = int(math.floor((A[:, 24] - e).min())) - 3; x1 = int(math.ceil((A[:, 24] + e).max())) + 3; y0 = int(math.floor((A[:, 25] - e).min())) - 3; y1 = int(math.ceil((A[:, 25] + e).max())) + 3
    s = b.m.look(x1 - x0, y1 - y0, turn=turn, tilt=tilt, cx=-x0, foot=y1, ss=ss, k=kk, pre=pre, down=down); s.corner = (x0 + dx, -y1 - up); s.b = b; return s, o, dx
def draw(name, look=0, **k): sh, o = shot(name, **k); return paint(sh, coat(name, look, **CREATURES[name][1]), o.get('style', S_), more=(lambda q: grain(q, *o['grain'])) if 'grain' in o else None)[0]
def tight(imgs, cols, k=4, bg=(96, 132, 78, 255), gap=5):
    """Pictures side by side, cut to the box that holds them all (so a walk still shows how it rises and falls)."""
    bs = [i.getbbox() or (0, 0, 1, 1) for i in imgs]; b = (min(q[0] for q in bs), min(q[1] for q in bs), max(q[2] for q in bs), max(q[3] for q in bs)); return sheet([i.crop(b) for i in imgs], cols, k=k, bg=bg, pad=gap)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'look':
        names = [n for n in a[1].split(',')] if len(a) > 1 else list(CREATURES); names = [n for n in names if n in CREATURES] or [n for n in CREATURES if any(q in n for q in names)]
        if len(a) > 2:
            n = int(a[3]) if len(a) > 3 else 8; v = a[4] if len(a) > 4 else 's'; out = [draw(q, view=w, anim=a[2], i=i, n=n) for q in names for w in v for i in range(n)]; tight(out, n, k=int(a[5]) if len(a) > 5 else 3).convert('RGB').save('/tmp/clay/wild.png')
        else:                                                        # a block for each: its side, front, back and three quarters
            K = 4; blocks = [tight([draw(q, view=v) for v in 'sfbq'], 4, k=1) for q in names]; w = max(b.width for b in blocks); h = max(b.height for b in blocks); cols = 2 if len(names) > 2 else 1; o = Image.new('RGBA', (cols * w, -(-len(blocks) // cols) * h), (96, 132, 78, 255))
            for i, b in enumerate(blocks): o.alpha_composite(b, (i % cols * w, i // cols * h + h - b.height))
            o.resize((o.width * K, o.height * K), Image.NEAREST).convert('RGB').save('/tmp/clay/wild.png')
        print(Image.open('/tmp/clay/wild.png').size)
