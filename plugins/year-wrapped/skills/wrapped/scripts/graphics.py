"""Bold pattern bands for themes with "graphics": "bands".

A band is a loud strip of repeating shapes that sits outside the content area
(top and bottom of a story, bottom of a carousel slide). It is drawn once as a
tile wider than the frame, then cropped at a moving offset so it scrolls in the
video at almost no cost per frame.
"""
import math

from PIL import Image, ImageDraw

KINDS = ["stripes", "moons", "checker", "waves", "zigzag", "discs", "rays"]
SPEED = 46  # px per second


def _stripes(d, w, h, c):
    step = max(2, int(h * 0.34) // 2 * 2)
    for k in range(-h // step - 2, w // step + 2):
        x = k * step
        d.polygon([(x, h), (x + step, h), (x + step + h, 0), (x + h, 0)], fill=c[k % 3])
    return step * 3


def _moons(d, w, h, c):
    r = max(2, int(h / 2) // 2 * 2)
    d.rectangle([0, 0, w, h], fill=c[0])
    for k in range(w // (2 * r) + 2):
        x = k * 2 * r
        if k % 2:
            d.pieslice([x, -r, x + 2 * r, r], 0, 180, fill=c[1])
        else:
            d.pieslice([x, h - r, x + 2 * r, h + r], 180, 360, fill=c[2])
    return 4 * r


def _checker(d, w, h, c):
    cell = max(2, int(h / 3) // 2 * 2)
    d.rectangle([0, 0, w, h], fill=c[0])
    for row in range(h // cell + 1):
        for col in range(w // cell + 2):
            if (row + col) % 2:
                d.rectangle([col * cell, row * cell, (col + 1) * cell, (row + 1) * cell],
                            fill=c[1] if row % 2 else c[2])
    return cell * 2


def _waves(d, w, h, c):
    period = max(2, int(h * 1.8) // 2 * 2)
    d.rectangle([0, 0, w, h], fill=c[0])
    for i, (col, mid, phase) in enumerate(((c[1], 0.38, 0.0), (c[2], 0.68, math.pi))):
        pts = [(x, h * mid + h * 0.16 * math.sin(2 * math.pi * x / period + phase))
               for x in range(0, w + 8, 4)]
        d.polygon(pts + [(w, h), (0, h)], fill=col)
    return period


def _zigzag(d, w, h, c):
    step = max(2, int(h * 0.6) // 2 * 2)
    d.rectangle([0, 0, w, h], fill=c[0])
    for k in range(w // step + 2):
        x = k * step
        d.polygon([(x, h), (x + step / 2, h * 0.12), (x + step, h)], fill=c[1 + k % 2])
    return step * 2


def _discs(d, w, h, c):
    r = max(2, int(h * 0.36) // 2 * 2)
    gap = max(2, int(h * 0.9) // 2 * 2)
    d.rectangle([0, 0, w, h], fill=c[0])
    for k in range(w // gap + 2):
        cx, cy = k * gap + r, h // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c[1 + k % 2])
        rr = r // 2
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c[0])
    return gap * 2


def _rays(d, w, h, c):
    step = max(2, int(h * 0.44) // 2 * 2)
    d.rectangle([0, 0, w, h], fill=c[0])
    for k in range(-2, w // step + 3):
        x = k * step
        d.polygon([(x, 0), (x + step / 2, 0), (x + step * 1.5, h), (x + step * 0.6, h)],
                  fill=c[1 + k % 2])
    return step * 2


_DRAW = {"stripes": _stripes, "moons": _moons, "checker": _checker, "waves": _waves,
         "zigzag": _zigzag, "discs": _discs, "rays": _rays}


class Band:
    """One strip. rect = (x0, y0, x1, y1); direction +1 scrolls right, -1 left;
    enters_from 'top' or 'bottom' is the edge it slides in from."""

    def __init__(self, kind, rect, colors, direction=1, enters_from="bottom"):
        self.rect, self.direction, self.enters_from = rect, direction, enters_from
        self.w, self.h = rect[2] - rect[0], rect[3] - rect[1]
        big_h = self.h * 2  # draw at double size, shrink once: smooth edges
        probe = Image.new("RGB", (8, 8))
        period2 = _DRAW[kind](ImageDraw.Draw(probe), 8, big_h, colors)
        big = Image.new("RGB", (self.w * 2 + period2, big_h), colors[0])
        _DRAW[kind](ImageDraw.Draw(big), big.size[0], big_h, colors)
        self.tile = big.resize((big.size[0] // 2, self.h), Image.LANCZOS)
        self.period = period2 // 2

    def paste(self, img, t):
        """t=None: resting position. Otherwise seconds since the slide began."""
        shift, slide = 0, 0
        if t is not None:
            shift = int(t * SPEED) % self.period
            if self.direction > 0:
                shift = (self.period - shift) % self.period
            p = min(1.0, t / 0.5)
            slide = int((1 - p) ** 3 * self.h)
        strip = self.tile.crop((shift, 0, shift + self.w, self.h))
        y = self.rect[1] + (slide if self.enters_from == "bottom" else -slide)
        img.paste(strip, (self.rect[0], y))


def bands_for(index, rects, surface):
    """rects: list of (rect, direction, enters_from). Picks a different pattern
    for each band and each slide, in the surface's shape colours."""
    shapes = surface.get("shapes") or [surface["accent"], surface["text"]]
    out = []
    for n, (rect, direction, enters) in enumerate(rects):
        kind = KINDS[(index * 2 + n * 3) % len(KINDS)]
        colors = [shapes[n % len(shapes)], shapes[(n + 1) % len(shapes)], surface["bg"]]
        out.append(Band(kind, rect, colors, direction, enters))
    return out
