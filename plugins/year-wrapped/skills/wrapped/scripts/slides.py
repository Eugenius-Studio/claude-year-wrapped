"""Slide types -> blocks, and the function that draws one slide at time t."""
from PIL import Image, ImageDraw

from blocks import Bars, Chips, Columns, Gap, ListRows, Rule, StatsRow, Text
from draw import Ctx

STEP = 0.22          # seconds between blocks appearing
ANIM_END = 3.4       # after this every slide is at rest
DEFAULT_SURFACES = [0, 1, 0, 2, 0, 1, 0, 2, 0, 1, 0, 2]


def _kicker(ctx, w, slide):
    out = [Rule(ctx), Gap(ctx, 26)]
    if slide.get("kicker"):
        out += [Text(ctx, w, slide["kicker"].upper(), "body_bold", 28, "muted", 2), Gap(ctx, 34)]
    return out


def _tail(ctx, w, slide):
    out = []
    if slide.get("sub"):
        out += [Gap(ctx, 30), Text(ctx, w, slide["sub"], "body", 36, "text", 5, lh=1.3)]
    if slide.get("footnote"):
        out += [Gap(ctx, 28), Text(ctx, w, slide["footnote"], "body", 24, "muted", 3, lh=1.3)]
    return out


def _title(ctx, w, slide, size=80, lines=3):
    if not slide.get("title"):
        return []
    return [Text(ctx, w, slide["title"], "display", size, "text", lines, lh=1.08), Gap(ctx, 44)]


def build(ctx, slide, w):
    kind = slide.get("type", "number")
    b = []
    if kind == "cover":
        b += _kicker(ctx, w, slide)
        b += [Text(ctx, w, slide.get("title", ""), "display", 300, "text", 2, lh=1.0)]
        b += _tail(ctx, w, slide)
    elif kind == "number":
        b += _kicker(ctx, w, slide)
        if slide.get("lead"):
            b += [Text(ctx, w, slide["lead"], "body", 40, "text", 2), Gap(ctx, 56)]
        v = slide.get("value", 0)
        count = None if isinstance(v, str) else {
            "value": v, "prefix": slide.get("prefix", ""), "suffix": slide.get("suffix", ""),
            "compact": slide.get("compact", False)}
        b += [Text(ctx, w, str(v), "display", 250, "accent", 1, lh=1.08, count=count)]
        if slide.get("label"):
            b += [Gap(ctx, 10), Text(ctx, w, slide["label"], "body_bold", 50, "text", 3)]
        if slide.get("stats"):
            b += [Gap(ctx, 50), StatsRow(ctx, w, slide["stats"])]
        b += _tail(ctx, w, slide)
    elif kind == "bars":
        b += _kicker(ctx, w, slide) + _title(ctx, w, slide)
        b += [Bars(ctx, w, slide.get("items", []))]
        b += _tail(ctx, w, slide)
    elif kind == "columns":
        b += _kicker(ctx, w, slide) + _title(ctx, w, slide)
        b += [Columns(ctx, w, slide.get("values", []), slide.get("labels"),
                      slide.get("highlight"))]
        b += _tail(ctx, w, slide)
    elif kind == "list":
        b += _kicker(ctx, w, slide) + _title(ctx, w, slide)
        b += [ListRows(ctx, w, slide.get("items", []))]
        b += _tail(ctx, w, slide)
    elif kind == "persona":
        b += _kicker(ctx, w, slide)
        b += [Text(ctx, w, slide.get("title", ""), "display", 130, "accent", 3, lh=1.05)]
        if slide.get("body"):
            b += [Gap(ctx, 36), Text(ctx, w, slide["body"], "body", 38, "text", 7, lh=1.32)]
        if slide.get("traits"):
            b += [Gap(ctx, 44), Chips(ctx, w, slide["traits"])]
        b += _tail(ctx, w, slide)
    elif kind == "quote":
        b += _kicker(ctx, w, slide)
        b += [Text(ctx, w, slide.get("text", ""), "display", 92, "text", 8, lh=1.14)]
        if slide.get("attribution"):
            b += [Gap(ctx, 40), Text(ctx, w, slide["attribution"], "body_bold", 30, "muted", 2)]
    elif kind == "closing":
        b += _kicker(ctx, w, slide)
        b += [Text(ctx, w, slide.get("title", ""), "display", 120, "text", 4, lh=1.06)]
        if slide.get("cta"):
            b += [Gap(ctx, 44), Text(ctx, w, slide["cta"], "body_bold", 42, "accent", 4, lh=1.25)]
        b += _tail(ctx, w, slide)
    else:
        raise SystemExit("Unknown slide type: %s" % kind)
    return b


def surface_for(theme, slide, index):
    i = slide.get("surface")
    if i is None:
        order = theme.rotation or DEFAULT_SURFACES
        i = order[index % len(order)]
    return theme.surfaces[i % len(theme.surfaces)]


class SlideRenderer:
    """Fits a slide to a box once, then draws it at any time t.

    size  -- (W, H) of the frame
    box   -- (x0, y0, x1, y1) area the content may use
    card  -- True: transparent frame with a rounded panel behind the content
             (for laying over footage). False: full-bleed background.
    """

    def __init__(self, deck, index, theme, size, box, card=False):
        self.deck, self.index, self.theme = deck, index, theme
        self.slide = deck["slides"][index]
        self.size, self.card = size, card
        self.sur = surface_for(theme, self.slide, index)
        self.italic = theme.italic_for(index, len(deck["slides"]))
        if card:
            pad = 44
            self.panel = box
            box = (box[0] + pad, box[1] + pad, box[2] - pad, box[3] - pad)
        self.box = box
        self.w = box[2] - box[0]
        self.footer_h = 70
        self.scale = self.w / 920.0
        avail = box[3] - box[1] - int(self.footer_h * self.scale)
        for _ in range(8):
            total = self._measure()
            if total <= avail:
                break
            self.scale *= max(0.75, avail / float(total)) * 0.985
        # A slide with little on it would float in empty space: grow it to use the room.
        base, tries = self.scale, 0
        while total < avail * 0.74 and self.scale < base * 1.45 and tries < 12:
            prev = (self.scale, total)
            self.scale *= 1.05
            total = self._measure()
            tries += 1
            if total > avail * 0.86:
                self.scale, total = prev
                break
        self.avail, self.total = avail, total

    def _measure(self):
        return sum(b.h for b in build(self._ctx(None, self._blank()), self.slide, self.w))

    def _blank(self):
        return Image.new("RGBA", self.size, (0, 0, 0, 0))

    def _ctx(self, t, img):
        ctx = Ctx(img, self.theme, self.sur, self.box, self.scale, t, self.italic)
        ctx.base = self.sur["panel"] if self.card else self.sur["bg"]
        return ctx

    def frame(self, t=None):
        if self.card:
            img = self._blank()
            ImageDraw.Draw(img).rounded_rectangle(
                list(self.panel), 40, fill=self.sur["panel"] + (238,))
        else:
            img = Image.new("RGBA", self.size, self.sur["bg"] + (255,))
        ctx = self._ctx(t, img)
        blocks = build(ctx, self.slide, self.w)
        x, y0 = self.box[0], self.box[1]
        y = y0 + int((self.avail - self.total) * (0.5 if self.card else 0.42))
        for i, blk in enumerate(blocks):
            blk.draw(ctx, x, y, self.w, 0.15 + i * STEP * 0.5)
            y += blk.h
        self._footer(ctx)
        return img

    def _footer(self, ctx):
        f = ctx.font("body_bold", 24)
        y = self.box[3]
        handle = self.deck.get("handle") or self.theme.handle
        tag = self.deck.get("tag", "Claude Wrapped %s" % self.deck.get("year", ""))
        if handle:
            ctx.d.text((self.box[0], y), handle, font=f, fill=ctx.sur["muted"], anchor="ls")
        ctx.d.text((self.box[2], y), tag.strip(), font=f, fill=ctx.sur["muted"], anchor="rs")
