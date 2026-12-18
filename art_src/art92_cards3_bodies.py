# 0.92.0 (cards3): body builders for the Drylands' card pictures, in three dimensions (see art92_cards3_kit.Sculpt).
# Model space: x forward, y up, z out of the creature's right side; units are card pixels at the camera's scale 1.
# Legs are posed by where their feet go: a two-bone reach (ik2) finds the joint between, bending the way the real joint bends:
# a front leg's elbow points back and its wrist sits low over the paw; a hind leg's stifle (knee) points forward and its hock
# (ankle) points back, high above the foot. A bird's visible backward joint is its ankle, the thigh hidden in the body.
import math
import numpy as np
from art92_cards3_kit import *


def ik2(a, b, l1, l2, pole):
    """The joint between root a and end b for two bones of lengths l1, l2, bending toward `pole` (a direction)."""
    a = V(*a); b = V(*b); d = b - a; L = np.linalg.norm(d); u = d / max(1e-6, L)
    L = min(max(L, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0.0, l1 * l1 - x * x))
    p = V(*pole); p = p - (p @ u) * u
    if np.linalg.norm(p) < 1e-6: p = V(0, 0, 1) - (V(0, 0, 1) @ u) * u
    return a + u * x + unit(p) * h


def foreleg(s, shoulder, foot, mat, lens=(7.0, 7.0, 4.0), radii=(2.6, 1.8, 1.4, 1.2), paw=('paw', 1.6), part=None, dl=0.0,
            lift=0.0, hoof=None, paint=None):
    """Shoulder -> elbow (behind) -> wrist -> paw. lift: the wrist folds forward and the paw back (a raised leg)."""
    part = part if part is not None else s.part()
    foot = V(*foot); sh = V(*shoulder)
    if lift > 0:
        wr = foot + V(1.2 * lift, lens[2] * 0.85, 0)
        foot = wr + V(-lens[2] * 0.55 * lift, -lens[2] * (1 - 0.45 * lift), 0)
    else:
        wr = foot + V(-0.5, lens[2], 0)
    el = ik2(sh, wr, lens[0], lens[1], V(-1, 0.15, 0))
    s.tube([sh, el, wr], [radii[0], radii[1], radii[2]], mat, part, paint, dl, smooth=False)
    s.tube([wr, foot], [radii[2], radii[3]], hoof or mat, part, paint, dl, smooth=False)
    if hoof is not None:
        s.ell(foot + V(0.4, 0.2, 0), (radii[3] * 1.25, radii[3] * 0.9, radii[3] * 1.15), hoof, part=part, dl=dl)
    elif paw:
        s.ell(foot + V(0.9, -0.1, 0), (paw[1] * 1.25, paw[1] * 0.75, paw[1] * 1.0), mat, part=part, dl=dl, paint=paint)
    return dict(el=el, wr=wr, foot=foot, part=part)


def hindleg(s, hip, foot, mat, lens=(8.0, 8.0, 6.0), radii=(3.6, 2.2, 1.4, 1.2), paw=('paw', 1.6), part=None, dl=0.0, lift=0.0,
            hoof=None, hock_back=1.6, paint=None):
    """Hip -> stifle (forward) -> hock (back, high) -> paw: the ankle bends backward."""
    part = part if part is not None else s.part()
    foot = V(*foot); hp = V(*hip)
    hk = foot + V(-hock_back, lens[2], 0)
    if lift > 0:
        hk = hk + V(-0.6 * lift, 1.2 * lift, 0); foot = hk + V(hock_back * 0.6 - lift * 1.4, -lens[2] * (1 - 0.25 * lift), 0)
    st = ik2(hp, hk, lens[0], lens[1], V(1, -0.2, 0))
    s.tube([hp, st, hk], [radii[0], radii[1], radii[2]], mat, part, paint, dl, smooth=False)
    s.tube([hk, foot], [radii[2], radii[3]], hoof or mat, part, paint, dl, smooth=False)
    if hoof is not None:
        s.ell(foot + V(0.4, 0.2, 0), (radii[3] * 1.25, radii[3] * 0.9, radii[3] * 1.15), hoof, part=part, dl=dl)
    elif paw:
        s.ell(foot + V(0.9, -0.1, 0), (paw[1] * 1.25, paw[1] * 0.75, paw[1] * 1.0), mat, part=part, dl=dl, paint=paint)
    return dict(st=st, hk=hk, foot=foot, part=part)


def place_head(s, since, neck_end, yaw=0.0, pitch=0.0, roll=0.0):
    """Turn and move a head built round its own origin (x along the muzzle) onto the end of the neck."""
    s.xform(rot(yaw, pitch, roll), neck_end, since)


# ------------------------------------------------------------------ a dog-shaped body (jackal, hyena)
def canid(s, Q, pose):
    """A lean canid. Q: proportions; pose: head yaw/pitch, mouth, ear set, tail angle and feet.
    Materials: body, belly, dark (saddle / spots / ear backs), tip (tail tip), muzzle, socks, mouth, spikes, horns."""
    sh = V(Q['len'] / 2, Q['back'] - Q['depth'] * 0.45, 0); hp = V(-Q['len'] / 2, Q['back'] - Q['slope'] - Q['depth'] * 0.45, 0)
    W = Q['width']
    by = lambda Pm, Nm: Pm[:, 1] < (Q['back'] - Q['depth'] * 0.78)
    sad = Q.get('saddle')
    paint_body = [(by, 'belly')]
    if sad:
        paint_body.append((lambda Pm, Nm: (Pm[:, 1] > Q['back'] - Q['depth'] * 0.32 - 0.08 * (Pm[:, 0])) & (Pm[:, 0] < Q['len'] * 0.38) & (Pm[:, 0] > -Q['len'] * 0.52), 'saddle'))
    if Q.get('spots'):
        sp = Q['spots']
        paint_body.append((lambda Pm, Nm: np.any([((Pm[:, 0] - x) ** 2 + (Pm[:, 1] - y) ** 2 < r * r) & (np.sign(Pm[:, 2]) == np.sign(z) if z else True) for x, y, z, r in sp], axis=0), 'spots'))
    if Q.get('stripes'):
        st_ = Q['stripes']
        paint_body.append((lambda Pm, Nm: np.any([(np.abs(Pm[:, 0] - x + 0.35 * (Pm[:, 1] - Q['back'])) < w) & (Pm[:, 1] > Q['back'] - Q['depth'] * 0.85) for x, w in st_], axis=0), 'spots'))
    body = s.part()
    # chest, barrel, haunch
    s.ell(sh + V(0.6, -0.4, 0), (Q['chest'][0], Q['chest'][1], W), 'body', part=body, paint=paint_body)
    s.ell((sh + hp) / 2 + V(0, 0.4, 0), (Q['len'] * 0.55, Q['depth'] * 0.5, W * 0.88), 'body', part=body, paint=paint_body)
    s.ell(hp + V(0.4, 0.4, 0), (Q['haunch'], Q['depth'] * 0.55, W * 0.92), 'body', part=body, paint=paint_body)
    if Q.get('mane'):
        for i, t in enumerate(np.linspace(0, 1, 5)):
            p = lerp(sh + V(1.0, Q['depth'] * 0.5, 0), hp + V(2.0, Q['depth'] * 0.45, 0), t * 0.7)
            s.ell(p + V(0, Q['mane'] * (1 - t * 0.6) * 0.6, 0), (1.8, Q['mane'] * (1 - t * 0.55), W * 0.35), 'mane', part=body)
    if pose.get('spikes'):
        for t in (0.2, 0.45, 0.7):
            p = lerp(sh, hp, t) + V(0, Q['depth'] * 0.5, 0)
            s.cone(p, p + V(-1.2, 3.4, 0), 1.3, 0.25, 'spikes', part=s.part())
    # tail
    tb = hp + V(-Q['haunch'] * 0.7, Q['depth'] * 0.25, 0); ta = math.radians(pose.get('tail', -60))
    tl = Q['tail_len']; tmid = tb + V(math.cos(ta) * tl * 0.5 - 0.8, math.sin(ta) * tl * 0.5, pose.get('tail_z', 0) * 0.5)
    tend = tb + V(math.cos(ta) * tl - 1.2, math.sin(ta) * tl - 0.8, pose.get('tail_z', 0))
    tp = s.part()
    s.tube([tb, tmid, tend], [Q['tail_r'][0], Q['tail_r'][1], Q['tail_r'][2]], 'body', tp,
           paint=[(lambda Pm, Nm, e=tend, r=Q['tail_tip']: np.linalg.norm(Pm - e, axis=1) < r, 'tip')])
    # legs: near side +z (toward the camera when it faces right), far side -z
    feet = pose['feet']                      # {'nf': (x, y, z), ...} offsets from the leg roots, ground at y = 0
    lens_f = Q['fore']; lens_h = Q['hind']; rf = Q['fore_r']; rh = Q['hind_r']
    legs = {}
    for key, root, front in (('ff', sh, True), ('fh', hp, False), ('nf', sh, True), ('nh', hp, False)):
        nz = pose.get('near', 1)
        z = W * 0.62 * (nz if key[0] == 'n' else -nz); r0 = root + V(0.5 if front else 0.6, -Q['depth'] * 0.15, z)
        fx, fy, fz = feet[key]; ft = V(root[0] + fx, fy, z * 0.85 + fz)
        dl = pose.get('far_dl', -0.12) if key[0] == 'f' else 0.0
        socks = [(lambda Pm, Nm, h=Q.get('sock_h', 0): Pm[:, 1] < h, 'socks')] if Q.get('sock_h') else None
        hf = 'hoof' if Q.get('hoof') else None
        if front: legs[key] = foreleg(s, r0, ft, 'body', lens_f, rf, paw=('paw', rf[3] + 0.4), dl=dl, lift=pose.get('lift', {}).get(key, 0.0), paint=socks, hoof=hf)
        else: legs[key] = hindleg(s, r0, ft, 'body', lens_h, rh, paw=('paw', rh[3] + 0.4), dl=dl, lift=pose.get('lift', {}).get(key, 0.0), hock_back=Q.get('hock_back', 1.6), paint=socks, hoof=hf)
    # neck
    ne = sh + V(Q['neck'][0], Q['neck'][1], 0) + V(*pose.get('neck_off', (0, 0, 0)))
    npart = s.part()
    s.tube([sh + V(-0.5, Q['depth'] * 0.25, 0), lerp(sh, ne, 0.55) + V(0.6, 0.4, 0), ne], [Q['neck_r'][0], Q['neck_r'][1], Q['neck_r'][2]], 'body', npart,
           paint=[(lambda Pm, Nm: (Nm[:, 0] * 0.8 - Nm[:, 1] * 0.6) > 0.25, 'belly')])
    # head, built round its own origin: skull at 0, muzzle along +x
    g = s.group(); hpart = s.part()
    sk = Q['skull']; mL, mR = Q['muzzle']; gape = pose.get('mouth', 0.0) * Q.get('gape', 3.0)
    s.ell((0, 0, 0), sk, 'body', part=hpart, paint=[(lambda Pm, Nm: (Pm[:, 1] < -sk[1] * 0.25) & (Pm[:, 0] > -sk[0] * 0.2), 'belly')])
    mz = 'muzzle' if Q.get('dark_muzzle') else 'body'
    s.ell((sk[0] * 0.55 + mL * 0.5, -sk[1] * 0.28, 0), (mL * 0.62, mR, mR * 1.05), mz, part=hpart, R=rotZ(-4),
          paint=[] if Q.get('dark_muzzle') else [(lambda Pm, Nm: Pm[:, 1] < -sk[1] * 0.55, 'belly')])
    # lower jaw, dropped by the gape
    jaw = s.part()
    jg = s.group()
    s.ell((mL * 0.45, -mR * 0.6, 0), (mL * 0.55, mR * 0.5, mR * 0.85), mz if Q.get('dark_muzzle') else 'belly', part=jaw)
    s.xform(rotZ(-gape * 7), (sk[0] * 0.4, -sk[1] * 0.4, 0), jg)
    if gape > 0.4:
        s.ell((sk[0] * 0.5 + mL * 0.42, -sk[1] * 0.55 - gape * 0.25, 0), (mL * 0.5, max(0.5, gape * 0.32), mR * 0.7), 'mouth', part=jaw)
    nose = V(sk[0] * 0.55 + mL * 1.08, -sk[1] * 0.2 + 0.2, 0)
    s.ball(nose, Q.get('nose_r', 0.9), 'nose', part=hpart)
    # ears
    for zs in (1, -1):
        er = Q['ear']; base = V(-sk[0] * 0.3, sk[1] * 0.75, zs * sk[2] * 0.55)
        tip = base + V(-er[1] * 0.25 + pose.get('ears_back', 0) * -er[1] * 0.6, er[1] * (1 - 0.45 * pose.get('ears_back', 0)), zs * er[1] * 0.18)
        ep = s.part()
        if Q.get('ear_round'):
            s.ell((base + tip) / 2, (er[0] * 0.9, er[1] * 0.55, er[0] * 0.45), 'body', part=ep, R=rotX(-zs * 12),
                  paint=[(lambda Pm, Nm, zs=zs: Nm[:, 2] * zs > 0.35, 'dark')])
        else:
            s.tube([base, lerp(base, tip, 0.5), tip], [er[0], er[0] * 0.7, 0.35], 'body', ep, dens=0.3,
                   paint=[(lambda Pm, Nm, zs=zs: Nm[:, 0] > 0.55, 'dark')])
    if pose.get('head_extra'): pose['head_extra'](s, sk)
    if pose.get('horns'):
        for zs in (1, -1):
            b = V(-sk[0] * 0.05, sk[1] * 0.85, zs * sk[2] * 0.35)
            s.cone(b, b + V(-1.4, 3.0, zs * 0.6), 1.0, 0.25, 'horns', part=s.part())
    # eyes and the head's turn
    eyes = []
    for zs in (1, -1):
        ep_ = V(sk[0] * 0.42, sk[1] * 0.32, zs * sk[2] * 0.86)
        eyes.append(ep_)
        if pose.get('eye') is not None: s.eye(ep_, pose['eye'])
    hy, hpch = pose.get('head_yaw', 0.0), pose.get('head_pitch', 0.0)
    place_head(s, g, ne + V(Q['head_off'][0], Q['head_off'][1], 0), hy, hpch)
    R_ = rot(hy, hpch); T_ = ne + V(Q['head_off'][0], Q['head_off'][1], 0)
    return dict(sh=sh, hp=hp, legs=legs, neck=ne, eyes=[R_ @ e + T_ for e in eyes], nose=R_ @ nose + T_, head=T_, Rh=R_, hpart=hpart)


def to_world(R, T, p):
    return np.asarray(R, float) @ np.asarray(p, float) + np.asarray(T, float)


def eye_stamp(col, glint=None, w=2, h=2, lid=None):
    """An eye in screen pixels: w x h of col, a glint at its top left."""
    st = [(dx, dy, col) for dy in range(h) for dx in range(w)]
    if glint is not None: st.append((0, 0, glint))
    if lid is not None: st += [(dx, -1, lid) for dx in range(w)]
    return st


def frame_from(axis, up=(0, 0, 1)):
    """A rotation whose y axis runs along `axis`."""
    yv = unit(axis); xv = np.cross(V(*up), yv)
    if np.linalg.norm(xv) < 1e-6: xv = np.cross(V(1, 0, 0), yv)
    xv = unit(xv); zv = np.cross(xv, yv); return np.stack([xv, yv, zv], 1)


def box_between(s, a, b, w, d, mat, part=None, paint=None, dl=0.0, up=(0, 0, 1), pad=0.0):
    """A hewn block spanning from a to b, w wide and d deep (a stone limb, a lintel, a bone)."""
    a = V(*a); b = V(*b); R = frame_from(b - a, up); L = np.linalg.norm(b - a)
    return s.box((a + b) / 2, (w / 2.0, L / 2.0 + pad, d / 2.0), mat, R=R, part=part, paint=paint, dl=dl)


def bird_leg(s, hip, knee, ankle, foot, mat, radii=(2.4, 1.6, 1.2), toes=((3.4, 0.0), (2.0, 0.9)), part=None, dl=0.0, toe_dir=None):
    """A bird's leg from the knee (hidden in the body feathers) down: the drumstick to the ankle (the joint that bends backward), the
    long bare foot bone to the toes. toes: (length, sideways) per toe, pointing along toe_dir (default: forward)."""
    part = part if part is not None else s.part()
    s.tube([hip, knee, ankle], [radii[0] + 0.8, radii[0], radii[1]], mat, part, dl=dl, smooth=False)
    s.tube([ankle, foot], [radii[1], radii[2]], mat, part, dl=dl, smooth=False)
    td = unit(toe_dir if toe_dir is not None else V(1, -0.1, 0))
    side = unit(np.cross(td, V(0, 1, 0)))
    for ln, sd in toes:
        tip = V(*foot) + td * ln + side * sd + V(0, -0.2, 0)
        s.tube([foot, tip], [radii[2] * 0.95, radii[2] * 0.55], mat, part, dl=dl, smooth=False)
    return part


def bone(s, a, b, r, mat='bone', part=None, knob=1.35, dl=0.0):
    """A long bone: a shaft with a knob at each end."""
    part = part if part is not None else s.part()
    s.tube([a, b], [r, r * 0.9], mat, part, dl=dl, smooth=False)
    s.ball(a, r * knob, mat, part=part, dl=dl); s.ball(b, r * knob * 0.95, mat, part=part, dl=dl)
    return part
