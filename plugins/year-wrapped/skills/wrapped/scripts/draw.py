"""Drawing base for Claude Wrapped: theme loading, fonts, and the frame context.

A frame is drawn at time `t` (seconds). `t=None` means the finished state,
which is what the carousel uses. The same code draws both formats.
"""
import json
import os
from contextlib import contextmanager

from PIL import Image, ImageDraw, ImageFont

from fonts import DEFAULT_FONTS

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FONT_CACHE = {}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    """Blend colour a toward colour b by k (0..1)."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * k)) for i in range(3))


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


class Theme:
    def __init__(self, name_or_path):
        path = name_or_path
        if not os.path.isfile(path):
            path = os.path.join(SKILL_DIR, "themes", name_or_path + ".json")
        if not os.path.isfile(path):
            raise SystemExit("Theme not found: %s" % name_or_path)
        with open(path) as f:
            self.raw = json.load(f)
        self.surfaces = [
            {k: ([hex_rgb(c) for c in v] if isinstance(v, list) else hex_rgb(v))
             for k, v in s.items()} for s in self.raw["surfaces"]
        ]
        self.graphics = self.raw.get("graphics", "none")
        self.rotation = self.raw.get("rotation")
        self.safe = self.raw.get(
            "safe", {"top": 250, "bottom": 460, "left": 60, "right": 150})
        self.italic_on = self.raw.get("italic_on", "edges")
        self.handle = self.raw.get("handle", "")

    def font(self, role, size):
        size = max(8, int(round(size)))
        fonts = self.raw.get("fonts") or {}
        specs = fonts.get(role) or DEFAULT_FONTS.get(role) or DEFAULT_FONTS["body"]
        for spec in specs:
            path = os.path.expanduser(spec["file"])
            if not os.path.isabs(path):
                path = os.path.join(SKILL_DIR, path)
            if not os.path.isfile(path):
                continue
            key = (path, size, spec.get("weight"), spec.get("index", 0))
            if key in _FONT_CACHE:
                return _FONT_CACHE[key]
            try:
                f = ImageFont.truetype(path, size, index=spec.get("index", 0))
                if spec.get("weight"):
                    try:
                        f.set_variation_by_axes([spec["weight"]])
                    except Exception:
                        pass
                _FONT_CACHE[key] = f
                return f
            except Exception:
                continue
        try:
            return ImageFont.load_default(size)   # Pillow's built-in face, last resort
        except TypeError:
            return ImageFont.load_default()

    def italic_for(self, index, total):
        if self.italic_on == "all":
            return True
        if self.italic_on == "none":
            return False
        return index in (0, total // 2, total - 1)


class Ctx:
    """One frame being drawn."""

    def __init__(self, img, theme, surface, box, scale, t, italic):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.theme = theme
        self.sur = surface
        self.box = box            # (x0, y0, x1, y1) content area
        self.s = scale
        self.t = t
        self.italic = italic

    def p(self, start, dur=0.5):
        """Eased progress 0..1 of an element that starts at `start` seconds."""
        if self.t is None:
            return 1.0
        return ease((self.t - start) / dur)

    def font(self, role, size):
        if role == "display" and self.italic:
            role = "display_italic"
        return self.theme.font(role, size * self.s)

    def px(self, v):
        return int(round(v * self.s))

    @contextmanager
    def layer(self, alpha):
        """Draw with an overall opacity. Yields an ImageDraw."""
        if alpha >= 0.999:
            yield self.d
            return
        tmp = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        yield ImageDraw.Draw(tmp)
        if alpha <= 0.001:
            return
        a = tmp.getchannel("A").point(lambda v: int(v * alpha))
        tmp.putalpha(a)
        self.img.alpha_composite(tmp)


def parse_markup(text):
    """'I typed *2,324* prompts' -> [(word, is_accent), ...]. Newlines kept as '\\n'."""
    out, accent = [], False
    for line_i, line in enumerate(str(text).split("\n")):
        if line_i:
            out.append(("\n", False))
        for raw in line.split(" "):
            if not raw:
                continue
            word, starts, ends = raw, False, False
            if word.startswith("*"):
                starts, word = True, word[1:]
            stripped = word.rstrip(".,!?:;")
            tail = word[len(stripped):]
            if stripped.endswith("*"):
                ends, word = True, stripped[:-1] + tail
            if starts:
                accent = True
            out.append((word, accent))
            if ends:
                accent = False
    return out


def wrap(tokens, font, max_w):
    """Greedy wrap of (word, accent) tokens -> list of lines (each a token list)."""
    space = font.getlength(" ")
    lines, cur, cur_w = [], [], 0.0
    for word, acc in tokens:
        if word == "\n":
            lines.append(cur)
            cur, cur_w = [], 0.0
            continue
        w = font.getlength(word)
        if cur and cur_w + space + w > max_w:
            lines.append(cur)
            cur, cur_w = [], 0.0
        cur_w += (space if cur else 0) + w
        cur.append((word, acc))
    if cur:
        lines.append(cur)
    return lines


def line_width(line, font):
    if not line:
        return 0
    return sum(font.getlength(w) for w, _ in line) + font.getlength(" ") * (len(line) - 1)


def fit_text(ctx, text, role, size, max_w, max_lines, min_size=None):
    """Shrink until the text fits in max_lines. Returns (font, lines, size)."""
    tokens = parse_markup(text)
    min_size = min_size or size * 0.45
    while True:
        font = ctx.font(role, size)
        lines = wrap(tokens, font, max_w)
        widest = max([line_width(l, font) for l in lines] or [0])
        if (len(lines) <= max_lines and widest <= max_w) or size <= min_size:
            return font, lines, size
        size *= 0.94


def cap_height(font):
    """Height of a capital letter. Text is placed by its cap top, not the font's
    ascender line, so big serif type does not drift down into the next block."""
    return -font.getbbox("H", anchor="ls")[1]


def draw_lines(d, lines, font, x, y, line_h, color, accent):
    """Draw wrapped lines; y is the top of the first line's capitals."""
    space = font.getlength(" ")
    base = y + cap_height(font)
    for i, line in enumerate(lines):
        cx = x
        for word, acc in line:
            d.text((cx, base + i * line_h), word, font=font,
                   fill=accent if acc else color, anchor="ls")
            cx += font.getlength(word) + space


def fmt_number(v, compact=False):
    if isinstance(v, str):
        return v
    if compact:
        for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
            if abs(v) >= div:
                x = v / div
                return ("%.1f" % x).rstrip("0").rstrip(".") + suf
    if isinstance(v, float) and not float(v).is_integer():
        return "{:,.1f}".format(v)
    return "{:,}".format(int(round(v)))
