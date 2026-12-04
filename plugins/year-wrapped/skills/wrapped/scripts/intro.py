"""Opening clip for the stories: the person's own photo, full screen, with a
hook line on colour blocks. The photo is only cropped and slowly pushed in;
its colours are never touched.
"""
from PIL import Image, ImageDraw, ImageOps

from draw import ease

RISE_END = 0.38  # seconds at the end where the next slide's colour wipes up


class Intro:
    def __init__(self, photo_path, lines, theme, size, next_bg, seconds=2.6,
                 focus=(0.5, 0.5), zoom=0.07):
        self.w, self.h = size
        self.theme, self.lines, self.seconds = theme, lines, seconds
        self.next_bg, self.focus, self.zoom = next_bg, focus, zoom
        img = ImageOps.exif_transpose(Image.open(photo_path)).convert("RGB")
        # Scale so the photo covers the frame at the largest zoom, keep it sharp.
        cover = max(self.w / img.width, self.h / img.height) * (1 + zoom)
        self.photo = img.resize((int(img.width * cover) + 2, int(img.height * cover) + 2),
                                Image.LANCZOS)
        sur = theme.surfaces[0]
        shapes = sur.get("shapes") or [sur["accent"], sur["text"]]
        self.block_colors = [sur["accent"], shapes[0]]  # both readable under dark ink
        self.ink = sur["bg"]

    def _photo_frame(self, p):
        """Crop a window that shrinks as p goes 0..1 (a slow push in), kept around the focus."""
        full_w, full_h = self.photo.size
        k = (1 + self.zoom) / (1 + self.zoom * p)
        win_w, win_h = self.w * k, self.h * k
        cx = min(max(full_w * self.focus[0], win_w / 2), full_w - win_w / 2)
        cy = min(max(full_h * self.focus[1], win_h / 2), full_h - win_h / 2)
        box = (cx - win_w / 2, cy - win_h / 2, cx + win_w / 2, cy + win_h / 2)
        return self.photo.resize((self.w, self.h), Image.BICUBIC, box=box)

    def frame(self, t):
        img = self._photo_frame(min(1.0, t / self.seconds)).convert("RGBA")
        d = ImageDraw.Draw(img)
        safe = self.theme.safe
        x = safe["left"] + 10
        y = safe["top"] + 30
        max_w = self.w - safe["left"] - safe["right"] - 20
        for i, line in enumerate(self.lines):
            size = 104
            font = self.theme.font("display", size)
            while font.getlength(line) > max_w - 56 and size > 40:
                size -= 4
                font = self.theme.font("display", size)
            pad_x, pad_y = 28, 20
            cap = -font.getbbox("H", anchor="ls")[1]
            bw, bh = int(font.getlength(line)) + pad_x * 2, cap + pad_y * 2
            p = ease((t - 0.12 - i * 0.22) / 0.32)
            if p > 0:
                grow = int(bw * p)
                d.rectangle([x, y, x + grow, y + bh],
                            fill=self.block_colors[i % len(self.block_colors)])
                if p > 0.55:
                    d.text((x + pad_x, y + pad_y + cap), line, font=font, fill=self.ink,
                           anchor="ls")
            y += bh + 14
        left = self.seconds - t
        if left < RISE_END:
            rise = int(self.h * ease(1 - left / RISE_END))
            d.rectangle([0, self.h - rise, self.w, self.h], fill=self.next_bg)
        return img
