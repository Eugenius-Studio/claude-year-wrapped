"""Layout blocks. Each block knows its height (`h`) after construction and
draws itself at (x, y) with an animation start time in seconds."""
from draw import cap_height, draw_lines, fit_text, fmt_number, line_width, mix

RISE = 26  # px an element travels up while fading in (before scale)


def _col(ctx, name):
    return ctx.sur[name] if isinstance(name, str) else name


class Gap:
    def __init__(self, ctx, h):
        self.h = ctx.px(h)

    def draw(self, ctx, x, y, w, start):
        pass


class Rule:
    """Short accent bar that opens a slide."""

    def __init__(self, ctx):
        self.h = ctx.px(10)

    def draw(self, ctx, x, y, w, start):
        p = ctx.p(start, 0.5)
        ctx.d.rectangle([x, y, x + int(ctx.px(84) * p), y + self.h], fill=ctx.sur["accent"])


class Text:
    def __init__(self, ctx, w, text, role="body", size=40, color="text",
                 max_lines=3, lh=1.18, count=None):
        self.count = count
        if count:
            text = self._count_text(1.0)
            max_lines = 1
        self.color = color
        self.font, self.lines, self.size = fit_text(ctx, text, role, size, w, max_lines)
        px = self.size * ctx.s
        self.line_h = int(px * lh)
        # caps of the first line + the lines under it + room for descenders
        self.h = cap_height(self.font) + self.line_h * (len(self.lines) - 1) + int(px * 0.26)

    def _count_text(self, p):
        c = self.count
        v = c["value"]
        shown = v * p if p < 1 else v
        if isinstance(v, int) or float(v).is_integer():
            shown = int(shown)
        return "%s%s%s" % (c.get("prefix", ""), fmt_number(shown, c.get("compact")),
                           c.get("suffix", ""))

    def draw(self, ctx, x, y, w, start):
        p = ctx.p(start, 0.5)
        dy = int((1 - p) * ctx.px(RISE))
        lines = self.lines
        if self.count:
            lines = [[(self._count_text(ctx.p(start, 1.3)), False)]]
        with ctx.layer(p) as d:
            draw_lines(d, lines, self.font, x, y + dy, self.line_h,
                       _col(ctx, self.color), ctx.sur["accent"])


class Bars:
    """Ranked horizontal bars: label left, value right, bar underneath."""

    def __init__(self, ctx, w, items):
        self.items = items[:6]
        self.row_h = ctx.px(104)
        self.h = self.row_h * len(self.items)
        self.f_label = ctx.font("body_bold", 36)
        self.f_val = ctx.font("body_bold", 36)

    def draw(self, ctx, x, y, w, start):
        top = max([float(i.get("value", 0)) for i in self.items] or [1]) or 1
        track = mix(ctx.base, ctx.sur["text"], 0.13)
        bar_h = ctx.px(16)
        for i, it in enumerate(self.items):
            st = start + i * 0.12
            p = ctx.p(st, 0.5)
            ry = y + i * self.row_h
            val = it.get("display") or fmt_number(it.get("value", 0), True)
            label = str(it.get("label", ""))
            max_label = w - self.f_val.getlength(val) - ctx.px(30)
            while label and self.f_label.getlength(label) > max_label:
                label = label[:-2].rstrip() + "…" if len(label) > 2 else ""
            with ctx.layer(p) as d:
                ty = ry + ctx.px(34)
                d.text((x, ty), label, font=self.f_label, fill=ctx.sur["text"], anchor="ls")
                d.text((x + w, ty), val, font=self.f_val, fill=ctx.sur["accent"], anchor="rs")
            by = ry + ctx.px(54)
            ctx.d.rounded_rectangle([x, by, x + w, by + bar_h], bar_h // 2, fill=track)
            grow = ctx.p(st + 0.1, 0.8)
            fw = int(w * float(it.get("value", 0)) / top * grow)
            if fw >= bar_h:
                ctx.d.rounded_rectangle([x, by, x + fw, by + bar_h], bar_h // 2,
                                        fill=ctx.sur["accent"])


class Columns:
    """Vertical columns (months, hours, weekdays). The highlight is in accent."""

    def __init__(self, ctx, w, values, labels=None, highlight=None):
        self.values = [float(v) for v in values]
        self.labels = labels or [""] * len(values)
        top = max(self.values or [0])
        self.hi = highlight if highlight is not None else (
            self.values.index(top) if self.values else 0)
        self.chart_h = ctx.px(360)
        self.h = self.chart_h + ctx.px(60 + 50)
        self.f_lab = ctx.font("body", 24)
        self.f_val = ctx.font("body_bold", 32)

    def draw(self, ctx, x, y, w, start):
        n = max(1, len(self.values))
        top = max(self.values or [1]) or 1
        col_w = w / (n + (n - 1) * 0.35)
        step = col_w * 1.35
        base_y = y + ctx.px(50) + self.chart_h
        quiet = mix(ctx.base, ctx.sur["text"], 0.26)
        r = int(min(col_w / 2, ctx.px(10)))
        for i, v in enumerate(self.values):
            p = ctx.p(start + i * (0.6 / n), 0.7)
            ch = max(r * 2, int(self.chart_h * v / top * p))
            cx = x + i * step
            fill = ctx.sur["accent"] if i == self.hi else quiet
            ctx.d.rounded_rectangle([cx, base_y - ch, cx + col_w, base_y], r, fill=fill)
            lab = self.labels[i] if i < len(self.labels) else ""
            if lab:
                ctx.d.text((cx + col_w / 2, base_y + ctx.px(16)), lab, font=self.f_lab,
                           fill=ctx.sur["muted"], anchor="ma")
            if i == self.hi:
                with ctx.layer(ctx.p(start + 0.9, 0.4)) as d:
                    tx = min(max(cx + col_w / 2, x + ctx.px(40)), x + w - ctx.px(40))
                    d.text((tx, base_y - ch - ctx.px(12)), fmt_number(v, True),
                           font=self.f_val, fill=ctx.sur["accent"], anchor="ms")


class ListRows:
    """Numbered rows with a title and a quieter second line."""

    def __init__(self, ctx, w, items):
        self.rows = []
        self.num_w = ctx.px(96)
        self.f_num = ctx.font("display", 46)
        self.gap = ctx.px(30)
        h = 0
        for it in items[:6]:
            tf, tl, ts = fit_text(ctx, it.get("title", ""), "body_bold", 38, w - self.num_w, 2)
            sub = it.get("sub", "")
            sf, sl, ss = fit_text(ctx, sub, "body", 28, w - self.num_w, 2) if sub else (None, [], 0)
            t_lh, s_lh = int(ts * ctx.s * 1.2), int(ss * ctx.s * 1.3)
            rh = t_lh * len(tl) + s_lh * len(sl) + ctx.px(6)
            self.rows.append((tf, tl, t_lh, sf, sl, s_lh, rh))
            h += rh + self.gap
        self.h = max(0, h - self.gap)

    def draw(self, ctx, x, y, w, start):
        cy = y
        for i, (tf, tl, t_lh, sf, sl, s_lh, rh) in enumerate(self.rows):
            p = ctx.p(start + i * 0.16, 0.5)
            dy = int((1 - p) * ctx.px(RISE))
            with ctx.layer(p) as d:
                d.text((x, cy + dy + cap_height(tf)), "%02d" % (i + 1), font=self.f_num,
                       fill=ctx.sur["accent"], anchor="ls")
                draw_lines(d, tl, tf, x + self.num_w, cy + dy, t_lh,
                           ctx.sur["text"], ctx.sur["accent"])
                if sl:
                    draw_lines(d, sl, sf, x + self.num_w, cy + dy + t_lh * len(tl) + ctx.px(6),
                               s_lh, ctx.sur["muted"], ctx.sur["accent"])
            cy += rh + self.gap


class Chips:
    """Outlined pills that wrap onto several lines."""

    def __init__(self, ctx, w, labels):
        self.font = ctx.font("body_bold", 28)
        self.pad_x, self.pad_y = ctx.px(24), ctx.px(14)
        self.chip_h = int(28 * ctx.s * 1.25) + self.pad_y * 2
        gap = ctx.px(14)
        self.pos, cx, cy = [], 0, 0
        for lab in labels[:8]:
            cw = int(self.font.getlength(lab)) + self.pad_x * 2
            if cx and cx + cw > w:
                cx, cy = 0, cy + self.chip_h + gap
            self.pos.append((lab, cx, cy, cw))
            cx += cw + gap
        self.h = cy + self.chip_h if self.pos else 0

    def draw(self, ctx, x, y, w, start):
        for i, (lab, cx, cy, cw) in enumerate(self.pos):
            p = ctx.p(start + i * 0.1, 0.4)
            with ctx.layer(p) as d:
                box = [x + cx, y + cy, x + cx + cw, y + cy + self.chip_h]
                d.rounded_rectangle(box, self.chip_h // 2, outline=ctx.sur["accent"],
                                    width=max(2, ctx.px(3)))
                d.text((x + cx + cw / 2, y + cy + self.chip_h / 2), lab, font=self.font,
                       fill=ctx.sur["text"], anchor="mm")


class StatsRow:
    """Up to three small numbers side by side."""

    def __init__(self, ctx, w, stats):
        self.stats = stats[:3]
        n = max(1, len(self.stats))
        self.col_w = (w - ctx.px(30) * (n - 1)) / n
        self.cells = []
        tallest = 0
        for st in self.stats:
            vf, vl, vs = fit_text(ctx, str(st.get("value", "")), "display", 68, self.col_w, 1)
            lf, ll, ls = fit_text(ctx, st.get("label", ""), "body", 28, self.col_w, 3)
            v_lh, l_lh = int(vs * ctx.s * 1.2), int(ls * ctx.s * 1.3)
            self.cells.append((vf, vl, v_lh, lf, ll, l_lh))
            tallest = max(tallest, v_lh + l_lh * len(ll))
        self.h = tallest

    def draw(self, ctx, x, y, w, start):
        for i, (vf, vl, v_lh, lf, ll, l_lh) in enumerate(self.cells):
            p = ctx.p(start + i * 0.14, 0.5)
            cx = x + i * (self.col_w + ctx.px(30))
            with ctx.layer(p) as d:
                draw_lines(d, vl, vf, cx, y, v_lh, ctx.sur["text"], ctx.sur["accent"])
                draw_lines(d, ll, lf, cx, y + v_lh, l_lh, ctx.sur["muted"], ctx.sur["accent"])


__all__ = ["Gap", "Rule", "Text", "Bars", "Columns", "ListRows", "Chips", "StatsRow",
           "line_width"]
