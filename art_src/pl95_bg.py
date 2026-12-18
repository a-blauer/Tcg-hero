# 0.92.6: the card backgrounds: PixelLab landscapes per biome (day, sunset, dusk, night), the misty and golden hours tinted here.
import os
import numpy as np
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pl95', 'bg')


def _load(b, m):
    p = os.path.join(D, '%s_%s.png' % (b, m))
    if not os.path.exists(p): return None
    return np.asarray(Image.open(p).convert('RGB')).astype(float)[:, 1:135]          # 136 -> 134 wide


def pale(a):
    """A misty morning: lifted, cooled and washed out, the fog thicker toward the horizon and the distance."""
    h = a.shape[0]; y = np.arange(h)[:, None, None] / h
    fog = np.array([222, 226, 234.0])
    k = 0.42 + 0.22 * np.exp(-((y - 0.42) / 0.16) ** 2)                               # densest at the horizon
    lum = a.mean(-1, keepdims=True)
    a = a * 0.55 + lum * 0.45                                                          # less colour
    return a * (1 - k) + fog * k


def gilded(a):
    """Radiant gold: the same picture warmed and brightened, a glowing gold sky at the top."""
    h = a.shape[0]; y = np.arange(h)[:, None, None] / h
    lum = a.mean(-1, keepdims=True)
    warm = np.concatenate([lum * 1.18 + 38, lum * 0.98 + 18, lum * 0.55], -1)        # gold ramp from the picture's own light
    a = a * 0.35 + warm * 0.65
    glow = np.exp(-((y - 0.0) / 0.30) ** 2) * 0.22
    return a * (1 - glow) + np.array([255, 226, 140.0]) * glow


def unspeck(a):
    """Single bright pixels standing alone in a dusk scene (they read as white grains round the creature) take their
    neighbours' colour."""
    a = a.copy(); L = a @ np.array([0.3, 0.59, 0.11]); H, W = L.shape
    P = np.pad(L, 1, mode='edge'); nb = np.stack([P[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
    hit = (L - nb.max(0) > 28) & (L > 120)
    A = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge')
    med = np.median(np.stack([A[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]), 0)
    a[hit] = med[hit]
    return a


def background(b, m):
    """134 x 224 RGB for a biome at a form's hour (falls back to the day picture, graded)."""
    if m in ('pale', 'gilded'):
        a = _load(b, 'base'); a = pale(a) if m == 'pale' else gilded(a)
    else:
        a = _load(b, m)
        if a is None: a = _load(b, 'base')
        if m == 'dusk': a = unspeck(a)
    return Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).convert('RGBA')
