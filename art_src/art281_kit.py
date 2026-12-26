"""1.18.0: what the lords of the zones act with. Their painters (art101_*.py) draw them at any pose; here they get a larger cell to do it in (208 px, their
feet on its row 205, as the Slime King's), legs that bend like legs, and a gait that steps: a foot is set down in front, carried back under the body, and
swung forward through the air.

A lord's acts are written in art281_lords.py. Each is a list of poses as it is seen from the side (s), coming (f) and going (b), with either a time for
each picture (t), or a speed to go round them at (loop), or nothing: then they are spread over as long as the act lasts."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import art101_kit as K
from art101_rig import Canvas, R, shift, rot, add, lerp, ik
CELL = 208; OX, OY = 32, 64


class Wide(Canvas):
    """The same canvas with more room round it: (x, y) is still a place in the 144 px frame, whose corner stands at (OX, OY) of the cell."""
    def __init__(s, S):
        super().__init__(CELL); s.S = S; s.N = CELL; s.xx = s.xx - OX; s.yy = s.yy - OY
    def poly(s, pts):
        im = Image.new('L', (s.N, s.N), 0); ImageDraw.Draw(im).polygon([(float(x) + OX, float(y) + OY) for x, y in pts], fill=255); return np.array(im) > 0
    def limb(s, pts, rs):
        m = np.zeros((s.N, s.N), bool)
        for i in range(len(pts) - 1): m |= s.cap(pts[i], pts[i + 1], rs[i], rs[i + 1])
        return m
    def rgb(s): k, s.S = s.S, s.N; o = super().rgb(); s.S = k; return o
    def image(s, outline=True): s.op &= s.yy < s.S - 2; k, s.S = s.S, s.N; o = super().image(outline); s.S = k; return o      # nothing goes below the ground


def step(u, A, st=0.6, H=6.0):
    """Where a foot is, u of the way through its stride (0 to 1): (how far ahead, how high). st: the share of it spent on the ground."""
    u = u % 1.0
    if u < st: return A * (1 - 2 * u / st), 0.0
    k = (u - st) / (1 - st); e = k * k * (3 - 2 * k); return A * (2 * e - 1), H * math.sin(math.pi * k) ** 0.8


WALK4 = (0.75, 0.5, 0.25, 0.0)            # when each foot of four is set down in a walk: far fore, far hind, near fore, near hind
TROT4 = (0.5, 0.0, 0.0, 0.5)
GALLOP4 = (0.58, 0.12, 0.44, 0.0)


def leg4(C, ramp, top, foot, front, L, r, far=False, steps=None, hoof=None, fold=0.0, bend=1, cut=True):
    """A four-legged beast's leg, its bones as long at every step. L: their lengths, r: how thick at the top, the joint, the fetlock (and hock). fold: how far
    the foot is folded back, in the air."""
    fx, fy = foot
    if front:
        an = add(foot, rot((-1.5 + fold * 6.0, -L[2] + abs(fold) * 2.5), 0)); kn = ik(top, an, L[0], L[1], bend); pts = [top, kn, an, foot]; rs = [r[0], r[1], r[2], r[2] * .95]
    else:
        hk = add(foot, rot((-L[2] * .32 - fold * 5.0, -L[2] * .95 + abs(fold) * 3.0), 0)); st = ik(top, hk, L[0], L[1], bend); pts = [top, st, hk, foot]; rs = [r[0], r[1], r[2], r[2] * .9]
    m = C.limb(pts, rs)
    if cut: m &= (C.yy < C.S - 3)
    C.paint(m, ramp, steps=steps or ([1, 1, 2] if far else [1, 2, 3]), mix=0.3)
    if hoof is not None:
        a = fold * .9; h = C.blob([add(foot, rot(p, a)) for p in ((-3.5, 2.5), (-3, -2.5), (3, -2.5), (4.5, 2.5))], 0)
        if cut: h &= (C.yy < C.S - 3)
        C.paint(h, hoof, steps=[1, 2], mix=0.0)
    return pts


def flip(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
