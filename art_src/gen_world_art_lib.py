import numpy as np
def tnoise(n, cells, seed):
    """Tileable value noise n x n."""
    r = np.random.RandomState(seed); g = r.rand(cells, cells)
    ys, xs = np.mgrid[0:n, 0:n] / n * cells
    x0, y0 = xs.astype(int) % cells, ys.astype(int) % cells; x1, y1 = (x0 + 1) % cells, (y0 + 1) % cells
    fx, fy = xs - np.floor(xs), ys - np.floor(ys); fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    return (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy

