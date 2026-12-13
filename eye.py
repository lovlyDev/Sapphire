"""Sapphire — an interactive terminal eye and star flight."""

import math as m
import time

import numpy as np

from fine_lines import DOTS, curves, embellish

FPS = 45
ASPECT = 1.68
MAXROWS = 72
QL = 16
RAMP = " .,:;+ixvXZO0ohMW#@-\\|/!nQ*╱╲│─━═"
DOT_BASE = len(RAMP)
RAMP += DOTS
CIDX = {c: i for i, c in enumerate(RAMP)}


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def opening_at(t):
    phase = t % 15.7
    blink = 0.0
    for start in (4.4, 9.8, 10.26, 14.45):
        d = phase - start
        blink = max(blink, ease(d / 0.09) * ease((0.36 - d) / 0.24))
    return ease(t / 0.85) * (1 - blink)


def glyphs(chars):
    return np.array([CIDX[c] for c in chars], np.int32)


def init(rows, cols):
    global ROWS, COLS, XC, YC, HSC, NEBULA
    ROWS, COLS = rows, cols
    y, x = np.indices((rows, cols), dtype=np.float32)
    XC = (x + 0.5 - cols / 2) / (2 * rows)
    YC = (y + 0.5 - rows / 2) / rows
    HSC = np.random.default_rng(814).random((rows, cols), dtype=np.float32)
    # Cache the turbulent strands and heart silhouette for the fly-through.
    x, y = XC / 0.26, -YC / 0.26 + 0.11
    warp = 0.024 * np.sin(19 * x + 6 * np.sin(8 * y)) + 0.016 * np.sin(34 * y + 15 * x)
    field = np.hypot(x, y - 0.43 * np.sqrt(abs(x))) - 1 + warp
    dust = 0.5 + 0.27 * np.sin(17 * x + 12 * y + 6 * np.sin(8 * y - 5 * x)) + 0.23 * HSC
    NEBULA = (field, dust)


def portrait(t, gx, gy, opening, zoom):
    x, y = XC / zoom, YC / zoom
    s = x / 0.742
    upper, lower = curves(x, opening)
    scale = ROWS * zoom
    top, bottom = (y - upper) * scale, (lower - y) * scale
    dist = np.minimum(top, bottom)
    visible = (np.abs(s) < 1) & (dist > 0.24)
    idx = np.zeros_like(x, dtype=np.int32)
    rgb = np.zeros((*x.shape, 3), np.float32)

    def stroke(mask, char, color):
        idx[mask] = CIDX[char]
        rgb[mask] = color

    # Scleral shadow under the lid, blue reflections toward the corners.
    tone = ss(-0.8, 0.165 * scale, top) * (0.46 + 0.54 * ss(-0.4, 0.09 * scale, bottom))
    tone *= 0.98 - 0.74 * abs(s) ** 2
    # Curved branching reflections at the corners, fading toward the iris.
    vein = np.sin(77 * y + 7 * s + 1.4 * np.sin(23 * s + 9 * y))
    fork = np.cos(139 * y - 15 * s + 2 * np.sin(43 * s))
    tone *= 1 - 0.39 * ss(0.37, 0.85, abs(s)) * ss(0.72, 0.99, vein + 0.21 * fork)
    tone = np.clip(tone + 0.28 * (HSC - 0.5), 0, 1)
    ramp = glyphs(".,:;+ixvXZO0ohMW#@")
    idx[visible] = ramp[(tone[visible] * (len(ramp) - 1)).astype(int)]
    rgb[visible] = np.array([0.055, 0.16, 0.41]) + tone[visible, None] * [
        0.48,
        0.66,
        0.66,
    ]

    # Work in polar coordinates only inside the iris.
    dx, dy = (x - gx) * (1 + 0.12 * abs(gx)), y - gy
    radius = np.hypot(dx, dy)
    pupil = 0.107 + 0.0045 * m.sin(1.7 * t) + 0.002 * m.sin(3.2 * t) - 0.012 * abs(gx)
    iris = visible & (radius < 0.282) & (radius >= pupil)
    r = radius[iris]
    a = np.arctan2(dy[iris], dx[iris])
    u = (r - pupil) / (0.28 - pupil)
    angle = (
        a + 0.04 * np.sin(12 * a + 4 * u) + 0.036 * np.sin(9 * a + 2 * u) + 0.055 * u
    )
    fiber = (
        0.5
        + 0.26 * np.sin(31 * angle)
        + 0.16 * np.cos(67 * angle + u)
        + 0.08 * np.sin(107 * a)
    )
    corona = np.exp(-(((u - 0.24 - 0.055 * np.sin(13 * a)) / 0.082) ** 2))
    inner = np.exp(-(((u - 0.05) / 0.055) ** 2))
    sun = np.clip(0.52 + 0.39 * np.sin(a) - 0.23 * np.cos(a), 0, 1)
    energy = (0.41 + 0.58 * fiber + 0.42 * sun + 0.29 * corona) * ss(1, 0.74, u)
    iris_rgb = np.stack(
        (0.02 + 0.075 * energy, 0.045 + 0.51 * energy**2, 0.46 + 0.64 * energy), axis=1
    )
    iris_rgb += (inner + 0.48 * corona)[:, None] * [0.12, 0.34, 0.42]
    iris_rgb *= (0.62 + 0.38 * ss(0.0, 0.13 * scale, top[iris]))[:, None]
    iris_rgb *= (0.31 + 0.69 * ss(1, 0.85, u))[:, None]
    rays = glyphs("-\\|/")
    ray = rays[np.rint(a * (4 / m.pi)).astype(int) % 4]
    band = glyphs("..:;!ixnvX0Q*#W@")
    marks = band[np.minimum(energy * 12, len(band) - 1).astype(int)]
    marks = np.where((fiber < 0.41) & (u < 0.89), ray, marks)
    marks = np.where(
        u > 0.91, glyphs("|/-\\")[np.rint(a * (4 / m.pi)).astype(int) % 4], marks
    )
    # Subpixel width for the inner cyan rim and a moving caustic.
    rim = np.exp(-(((r - pupil - 0.009) / (0.43 / scale)) ** 2))
    iris_rgb += rim[:, None] * [0.17, 0.57, 0.53]
    glint = np.exp(
        -(((a - 2.28 - 0.06 * m.sin(t * 1.6)) / 0.48) ** 2) - ((u - 0.5) / 0.43) ** 2
    )
    iris_rgb += glint[:, None] * [0.49, 0.47, 0.3]
    marks = np.where((rim > 0.48) & (fiber > 0.29), CIDX["o"], marks)
    marks = np.where((glint > 0.43) & (fiber > 0.4), CIDX["*"], marks)
    idx[radius < pupil] = 0
    rgb[radius < pupil] = 0
    # Layered glass-like arcs, short radial cuts and a thin reflective edge.
    notch = np.sin(43 * a + 3 * np.sin(7 * a))
    filigree = np.cos(83 * u + 3 * np.sin(11 * a) + notch)
    etch = (u > 0.32) & (u < 0.79) & (filigree > 0.68)
    marks[etch] = glyphs("│╱─╲")[np.rint(a[etch] * (4 / m.pi)).astype(int) % 4]
    iris_rgb[etch] *= [0.55, 0.68, 0.94]
    inner_arc = (u > 0) & (u < 0.095)
    marks[inner_arc] = np.where(notch[inner_arc] > 0.14, CIDX["#"], CIDX["o"])
    iris_rgb[inner_arc] += [0.06, 0.26, 0.52]
    cut = (u > 0.12) & (u < 0.68) & (fiber > 0.73)
    marks[cut] = glyphs("━╲│╱")[np.rint(a[cut] * (4 / m.pi)).astype(int) % 4]
    iris_rgb[cut] += [0.05, 0.17, 0.25]
    marks[(glint > 0.66) & (fiber > 0.52)] = CIDX["*"]
    # Interleaved bands of shadow reveal the radial structure during zoom.
    grain = 0.5 + 0.5 * np.sin(124 * angle + np.sin(28 * u))
    iris_rgb *= 0.57 + 0.43 * grain[:, None]
    iris_rgb[inner_arc] += [0.07, 0.22, 0.33]
    idx[iris], rgb[iris] = marks, iris_rgb

    # Reflections slide more slowly than the pupil, and vanish behind the lid.
    for cx, cy, size in (
        (0.087, -0.085, 0.027),
        (0.151, -0.039, 0.012),
        (-0.143, 0.127, 0.022),
    ):
        lx = x - 0.86 * gx - cx
        ly = y - 0.84 * gy - cy
        d = np.hypot(lx, ly)
        light = np.exp(-((d / (size * 1.7)) ** 2))
        rgb[visible] += light[visible, None] * [0.40, 0.64, 0.78]
        core = visible & (d < max(size, 0.52 / scale))
        stroke(core, "@", (0.97, 1, 1))
        if size > 0.03:
            cross = (abs(lx) < 0.27 / scale) & (abs(ly) < 0.085)
            stroke(visible & cross & ~core, "|", (0.47, 0.86, 1))
            stroke(
                visible & (abs(ly) < 0.49 / scale) & (abs(lx) < 0.081) & ~core,
                "-",
                (0.57, 0.94, 1),
            )
        else:
            stroke(core, "*", (0.83, 1, 1))

    if zoom < 3:
        slope = np.where(top < bottom, s, -s) - 0.085
        strokes = glyphs("╱━╲")[(1 + np.sign(slope) * (abs(slope) > 0.36)).astype(int)]
        embellish(
            idx,
            rgb,
            DOT_BASE,
            opening,
            gx,
            gy,
            pupil,
            t,
            dist,
            zoom,
            strokes,
            CIDX["│"],
        )
        # Sparse glints along the lower waterline.
        wet = (bottom > 0.52) & (bottom < 1.38) & (abs(s) < 0.88) & (radius > 0.295)
        stroke(wet, "─", (0.12, 0.49, 0.95))
        stroke(wet & (HSC > 0.81), "═", (0.52, 0.9, 1))
    # At high magnification use one color per short horizontal span.
    # Geometry stays at full resolution while ANSI traffic stays bounded.
    blend = ease((zoom - 1.1) / 0.8)
    if blend:
        width = 4 if COLS >= 150 else 2
        end = COLS // width * width
        spans = rgb[:, :end].reshape(ROWS, -1, width, 3)
        peak = np.maximum.reduce(spans, axis=2, keepdims=True)
        if blend == 1:
            spans[:] = peak
        else:
            spans += blend * (peak - spans)
    return idx, rgb, radius / pupil, visible


# Project moving stars in depth. Their positions depend on time, not frame rate.
rng = np.random.default_rng(42)
SX, SY, DEPTH, POWER = rng.random((4, 2200), dtype=np.float32)
SX = (SX - 0.5) * 1.85
SY = (SY - 0.5) * 1.12
STAR = glyphs("..:++**@")


def space(t, idx, rgb, window):
    amount = ease((t - 0.45) / 3.3)
    if amount == 0:
        return
    if t > 6:
        field, dust = NEBULA
        wave = field - 0.023 * m.sin(t * 2.7)
        density = np.exp(-abs(wave) * 4.8) * (0.36 + 0.83 * dust) + 0.3 * ss(
            0.02, -0.64, wave
        )
        density *= ease((t - 6) / 6)
        cloud = density > 0.075
        palette = glyphs(" .:;+ixXZO*#W@")
        idx[cloud] = palette[
            np.minimum(density[cloud] * 13, len(palette) - 1).astype(int)
        ]
        rgb[cloud] = density[cloud, None] * [0.74, 0.35, 1.35] + [0.09, 0.04, 0.12]
    depth = 0.06 + (DEPTH - 0.1 * t - 0.24 * ease(t / 6)) % 0.94
    col = ((SX / depth) * 2 * ROWS + COLS / 2).astype(int)
    row = ((SY / depth) * ROWS + ROWS / 2).astype(int)
    ok = (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS)
    r, c = row[ok], col[ok]
    energy = (
        amount
        * (0.18 + 0.82 * POWER[ok] ** 3)
        * (0.86 + 0.14 * np.sin(t * 3 + 80 * DEPTH[ok]))
    )
    energy *= ss(1, 0.75, depth[ok])
    valid = window[r, c] & (energy > 0.055) & (energy > rgb[r, c, 0] * 0.63)
    r, c, e = r[valid], c[valid], energy[valid]
    idx[r, c] = STAR[(e * 7.99).astype(int)]
    rgb[r, c] = e[:, None] * [1, 0.9, 0.72] + [0.06, 0.22, 0.46]
    if t > 7:
        # A periodic shooting star with a tapered tail.
        age = (t - 7) % 4.7
        if age < 1.65:
            p = np.linspace(0.22, 0, ROWS)
            x = ((age - 0.85 - p) * 2 * ROWS + COLS / 2).astype(int)
            y = ((0.13 + 0.34 * (age - p)) * ROWS).astype(int)
            valid = (x >= 0) & (x < COLS) & (y >= 0) & (y < ROWS)
            idx[y[valid], x[valid]] = CIDX["╲"]
            rgb[y[valid], x[valid]] = (1 - p[valid, None] / 0.24) * [0.85, 0.94, 1]


def render(t, gaze, flight=None):
    if flight is None:
        idx, rgb, _, _ = portrait(t, *gaze, opening_at(t), 1)
    else:
        start, origin = flight
        age = t - start
        align = ease(age / 1.45)
        opening = opening_at(start) * (1 - align) + align
        zoom = 11 ** ease((age - 0.45) / 5.5)
        if zoom < 10.8:
            gx, gy = (v * (1 - align) for v in origin)
            idx, rgb, radius, visible = portrait(t, gx, gy, opening, zoom)
            window = visible & (radius < 1)
            # Clear invisible iris color behind stars and fade away reflections.
            rgb[window & (idx == 0)] = 0
            rgb[window] *= 1 - ease((age - 1) / 2.8)
            if age > 3.8:
                idx[window] = 0
        else:
            idx = np.zeros_like(XC, dtype=np.int32)
            rgb = np.zeros((*XC.shape, 3), np.float32)
            window = np.ones_like(XC, dtype=bool)
        space(age, idx, rgb, window)
    rgb[idx == 0] = 0
    return idx, (np.clip(rgb, 0, 1) * (QL - 0.01)).astype(np.int16)


# Lift shadow colors above charcoal backgrounds without painting any background.
def terminal_palette():
    rgb = np.indices((QL, QL, QL)).reshape(3, -1).T / (QL - 1)
    lift = (1 - rgb) * np.array([0.06, 0.10, 0.18])
    rgb = np.rint(255 * (rgb + lift)).astype(int)
    return [f"\033[38;2;{r};{g};{b}m" for r, g, b in rgb]


PALETTE = terminal_palette()


class TerminalFrame:
    def __init__(self, width, height):
        self.left = (width - COLS) // 2 + 1
        self.top = (height - ROWS) // 2 + 1
        self.previous = np.zeros(ROWS * COLS, np.int32)

    def encode(self, idx, q):
        # Pack color and character into one integer. Blanks have no color.
        colors = (q[:, :, 0] * QL + q[:, :, 1]) * QL + q[:, :, 2]
        packed = np.where(idx, colors.astype(np.int32) * len(RAMP) + idx, 0).ravel()
        changed = np.flatnonzero(packed != self.previous)
        self.previous = packed
        if not changed.size:
            return ""
        parts = []
        last_color = -1
        cursor = -1
        for pos, code in zip(changed.tolist(), packed[changed].tolist()):
            if pos != cursor or pos % COLS == 0:
                row, col = divmod(pos, COLS)
                parts.append(f"\033[{self.top + row};{self.left + col}H")
            color, glyph = divmod(code, len(RAMP))
            if glyph and color != last_color:
                parts.append(PALETTE[color])
                last_color = color
            parts.append(RAMP[glyph])
            cursor = pos + 1
        return "".join(parts)


def fit(width, height):
    # A typical terminal cell is twice as tall as it is wide.
    rows = min(MAXROWS, height, int((width - 1) / (ASPECT * 2))) // 2 * 2
    if rows < 8:
        return None
    cols = int(rows * ASPECT * 2) // 2 * 2
    init(rows, cols)
    return TerminalFrame(width, height)


def main():
    import os
    import sys

    if not sys.stdout.isatty():
        raise SystemExit("Open Start.cmd in a Windows terminal.")
    import ctypes
    import msvcrt
    from ctypes import wintypes

    from desktop_gaze import DesktopGaze

    tracker = DesktopGaze()
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = wintypes.HANDLE(msvcrt.get_osfhandle(sys.stdout.fileno()))
    mode = wintypes.DWORD()
    if not kernel.GetConsoleMode(
        handle, ctypes.byref(mode)
    ) or not kernel.SetConsoleMode(handle, mode.value | 5):
        raise SystemExit("Please open this program in Windows Terminal.")

    def emit(text):
        sys.stdout.write(text)
        sys.stdout.flush()

    try:
        emit("\033[?1049h\033[0m\033[?25l")
        flight = None
        gaze = (0.0, 0.0)
        size = None
        elapsed = 0.0
        paused = False
        last = time.perf_counter()
        while True:
            start = time.perf_counter()
            dt = min(start - last, 0.1)
            last = start
            while msvcrt.kbhit():
                key = msvcrt.getwch()
                if key in ("\x00", "\xe0"):
                    msvcrt.getwch()
                elif key in ("\x1b", "q", "Q"):
                    return
                elif key == " ":
                    paused = not paused
                elif key.lower() == "f" and flight is None:
                    flight = elapsed, gaze
                    paused = False
                elif key.lower() == "r":
                    tracker.bind_terminal()
                    flight = None
                    elapsed = dt = 0.0
                    paused = False
            current = os.get_terminal_size()
            resized = current != size
            if resized:
                size = current
                screen = fit(*size)
                emit("\033[0m\033[2J\033[H" + ("" if screen else "Enlarge window"))
            if screen and (not paused or resized):
                if not paused:
                    elapsed += dt
                step = 0 if paused else dt
                if flight is None:
                    gaze = tracker.update(step)
                frame = render(elapsed, gaze, flight)
                packet = screen.encode(*frame)
                if packet:
                    emit("\033[?2026h" + packet + "\033[?2026l")
            delay = 1 / FPS - (time.perf_counter() - start)
            if delay > 0:
                time.sleep(delay)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            emit("\033[?2026l\033[0m\033[?25h\033[?1049l")
        finally:
            kernel.SetConsoleMode(handle, mode.value)


if __name__ == "__main__":
    main()
