"""Fine linework packed into 2 by 4 Unicode dot cells."""

from functools import lru_cache

import numpy as np

BITS = np.array([[1, 8], [2, 16], [4, 32], [64, 128]], dtype=np.uint8)
DOTS = "".join(chr(0x2800 + n) for n in range(256))


def curves(x, opening):
    s = x / 0.742
    shape = np.maximum(0, 1 - s * s)
    bottom = -0.052 * s + (0.094 + 0.142 * opening) * shape**1.18
    return bottom - opening * (0.526 - 0.043 * s) * shape**1.06, bottom


class Pen:
    def __init__(self, rows, cols, zoom=1):
        self.zoom = zoom
        self.rows, self.cols = rows, cols
        self.mask = np.zeros((rows, cols), np.uint8)

    def trace(self, x, y, clip=None):
        x, y = np.broadcast_arrays(x, y)
        good = (abs(x) < self.cols / (4 * self.rows * self.zoom)) & (
            abs(y) < 0.5 / self.zoom
        )
        if clip is not None:
            top, bottom = curves(x, clip)
            good &= (y > top) & (y < bottom)
        col = ((x[good] * self.zoom * 4 * self.rows) + self.cols).astype(int)
        row = ((y[good] * self.zoom + 0.5) * 4 * self.rows).astype(int)
        np.bitwise_or.at(self.mask, (row // 4, col // 2), BITS[row % 4, col % 2])


@lru_cache(maxsize=3)
def lids(rows, cols, opening, zoom):
    pen = Pen(rows, cols, zoom)
    x = np.linspace(-0.742, 0.742, rows * 13)
    top, bottom = curves(x, opening)
    arch = 1 - (x / 0.742) ** 2
    for shift in (0, 0.005, 0.012):
        pen.trace(x, top - shift * arch)
    pen.trace(x, bottom)
    pen.trace(x, bottom + 0.013 * arch)
    pen.trace(x, top - 0.084 * arch)
    pen.trace(x[::4], bottom[::4] + 0.058 * arch[::4])
    pen.trace(x[::3], top[::3] - 0.105 * arch[::3])

    rng = np.random.default_rng(42)
    for count, sign in ((37, -1), (20, 1)):
        f = np.linspace(-0.975, 0.975, count)[:, None] + rng.uniform(
            -0.017, 0.017, (count, 1)
        )
        root = f * 0.742
        start = curves(root, opening)[int(sign > 0)]
        p = np.linspace(0, 1, rows + 3)[None, :]
        length = rng.uniform(0.049, 0.158, (count, 1)) * (1 if sign < 0 else 0.44)
        bend = (f + 0.24) * length * 1.1
        for offset in (0, 0.012):
            pen.trace(
                root + bend * (0.35 * p + 0.82 * p * p) + offset * (1 - p) ** 3,
                start + sign * length * (p - 0.21 * p * p),
            )
    return pen.mask


@lru_cache(maxsize=3)
def fibers(rows):
    rng = np.random.default_rng(119)
    n = min(158, rows * 3)
    angle = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]
    p = np.linspace(0, 1, rows // 2 + 2)[None, :]
    u = rng.uniform(0.03, 0.46, (n, 1)) + p * rng.uniform(0.25, 0.68, (n, 1))
    u = np.minimum(0.92, u)
    a = angle + 0.037 * np.sin(7 * angle + 3 * u) + 0.011 * np.sin(27 * angle + 12 * u)
    return u, np.cos(a), np.sin(a)


def embellish(idx, rgb, base, opening, gx, gy, pupil, t, dist, zoom, strokes, vertical):
    rows, cols = idx.shape
    pen = Pen(rows, cols, zoom)
    u, c, s = fibers(rows)
    radius = pupil + u * (0.275 - pupil)
    stretch = 1 + 0.12 * abs(gx)
    pen.trace(gx + radius * c / stretch, gy + radius * s, opening)
    a = np.linspace(0, 2 * np.pi, rows * 15)
    for radius in (
        0.279,
        0.266,
        pupil + 0.004,
        pupil + 0.037 + 0.008 * np.sin(19 * a + 0.6 * np.cos(11 * a)),
    ):
        pen.trace(gx + radius * np.cos(a) / stretch, gy + radius * np.sin(a), opening)
    # Retain dense ASCII texture between the fine filaments.
    dots = pen.mask
    keep = (dots != 0) & (idx != 0) & (rgb[:, :, 0] < 0.35) & (dist > 0.65)
    # Alternate dense glyphs with individual etched lines.
    keep &= ((dots & 7) == 1) | ((dots & 15) == 6)
    idx[keep] = base + dots[keep].astype(np.int32)
    rgb[keep] *= [1, 1.14, 1.18]

    outline = lids(rows, cols, round(opening, 2), zoom)
    edge = outline != 0
    # Strong strokes form the lid and lash roots, dot cells taper the tips.
    idx[edge] = base + outline[edge].astype(np.int32)
    ridge = edge & (abs(dist) < 0.6)
    idx[ridge] = strokes[ridge]
    # Vertical and diagonal lash segments, with finer tips left in dot cells.
    shaft = edge & (dist < -0.65) & (dist > -rows * 0.089)
    bold = shaft & (((outline & 7) == 7) | ((outline & 56) == 56))
    idx[bold] = vertical
    strength = np.exp(-abs(dist[edge]) / (rows * 0.045))
    rgb[edge] = [0.08, 0.32, 0.68] + strength[:, None] * [0.28, 0.54, 0.52]

    # Four pointed highlights on the moving cornea.
    for cx, cy, r in ((0.087, -0.085, 0.076), (-0.143, 0.127, 0.047)):
        pen.mask.fill(0)
        p = np.linspace(-1, 1, rows * 2)
        extent = r * (1 + 0.11 * np.sin(t * 2.7))
        for slant in (0.22, 1.79):
            pen.trace(
                0.86 * gx + cx + p * extent * np.cos(slant),
                0.84 * gy + cy + p * extent * np.sin(slant),
                opening,
            )
        shine = (pen.mask != 0) & (dist > 0.58) & (rgb[:, :, 0] < 0.87)
        idx[shine] = base + pen.mask[shine].astype(np.int32)
        rgb[shine] = [0.68, 0.96, 1]
