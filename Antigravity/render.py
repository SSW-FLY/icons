#!/usr/bin/env python3
"""Round one (rejected) of the Antigravity icon: draws the four variants
from one set of shapes, writing both the SVG sources and 1024px PNGs
(transparent outside the rounded square) plus preview.png. The exported
.icns / .ico come from render_round2.py now.

Same visual language as ../OpenCode (D) and ../OpenIdea: light plate, navy
geometric glyph, one orange block. Don't convert the SVGs with qlmanage: it
fills the transparent corners with white (see ../OpenIdea/README.md).

Usage: python3 render.py   (needs Pillow; macOS for sips/iconutil)
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ICONS = HERE / "icons"
SS = 4                      # supersampling factor
W = 1024 * SS

NAVY = "#131A2A"
WHITE = "#F3F4F6"
ORANGE = "#FF6B35"
LIGHT = ("#F9FAFB", "#E2E5EB", 0.22)
DARK = ("#232C40", "#121826", 0.30)


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


# ---- shapes: each knows how to draw itself in Pillow and in SVG ----------

class Poly:
    def __init__(self, pts, color):
        self.pts, self.color = pts, color

    def pil(self, d):
        d.polygon([(x * SS, y * SS) for x, y in self.pts], fill=rgb(self.color))

    def svg(self):
        p = " ".join(f"{x:g},{y:g}" for x, y in self.pts)
        return f'<polygon points="{p}" fill="{self.color}"/>'


class Rect:
    def __init__(self, x, y, w, h, color, rx=0):
        self.x, self.y, self.w, self.h, self.color, self.rx = x, y, w, h, color, rx

    def pil(self, d):
        box = [self.x * SS, self.y * SS, (self.x + self.w) * SS, (self.y + self.h) * SS]
        if self.rx:
            d.rounded_rectangle(box, self.rx * SS, fill=rgb(self.color))
        else:
            d.rectangle(box, fill=rgb(self.color))

    def svg(self):
        rx = f' rx="{self.rx}"' if self.rx else ""
        return (f'<rect x="{self.x:g}" y="{self.y:g}" width="{self.w:g}" '
                f'height="{self.h:g}"{rx} fill="{self.color}"/>')


class Arc:
    """Stroke of width w along a circle of radius r (centre line), from angle
    a0 to a1 in degrees, clockwise on screen, 0 = 3 o'clock. Butt ends."""

    def __init__(self, cx, cy, r, w, a0, a1, color):
        self.cx, self.cy, self.r, self.w, self.a0, self.a1, self.color = cx, cy, r, w, a0, a1, color

    def pil(self, d):
        # Pillow's thick arc is ragged at the ends, so fill a polygon instead.
        n = 720
        ro, ri = self.r + self.w / 2, self.r - self.w / 2
        angs = [math.radians(self.a0 + (self.a1 - self.a0) * i / n) for i in range(n + 1)]
        outer = [(self.cx + ro * math.cos(a), self.cy + ro * math.sin(a)) for a in angs]
        inner = [(self.cx + ri * math.cos(a), self.cy + ri * math.sin(a)) for a in reversed(angs)]
        d.polygon([(x * SS, y * SS) for x, y in outer + inner], fill=rgb(self.color))

    def svg(self):
        if (self.a1 - self.a0) % 360 == 0:
            return (f'<circle cx="{self.cx:g}" cy="{self.cy:g}" r="{self.r:g}" fill="none" '
                    f'stroke="{self.color}" stroke-width="{self.w:g}"/>')
        p = lambda a: (self.cx + self.r * math.cos(math.radians(a)),
                       self.cy + self.r * math.sin(math.radians(a)))
        (x0, y0), (x1, y1) = p(self.a0), p(self.a1)
        large = 1 if self.a1 - self.a0 > 180 else 0
        return (f'<path d="M{x0:.2f} {y0:.2f}A{self.r:g} {self.r:g} 0 {large} 1 {x1:.2f} {y1:.2f}" '
                f'fill="none" stroke="{self.color}" stroke-width="{self.w:g}"/>')


def ring(cx, cy, r, w, color):
    return Arc(cx, cy, r, w, 0, 360, color)


# ---- variants --------------------------------------------------------------

STROKE = 72                 # same weight as OpenCode / OpenIdea
BLOCK_W, BLOCK_H, BLOCK_R = 84, 56, 12


def lift(glyph):
    """Λ without its crossbar; the crossbar (orange) floats above the apex."""
    apex, base, half, w = 400, 726, 206, 86     # outer apex y, baseline y, half-width at base, stroke
    # inner Λ is the outer one offset by STROKE perpendicular to each leg
    slope = half / (base - apex)                 # dx per dy along a leg
    off = w * math.hypot(1, slope) / slope       # vertical shift of inner apex
    inner_apex = apex + off
    ih = (base - inner_apex) * slope
    shape = Poly([(512, apex), (512 + half, base), (512 + ih, base),
                  (512, inner_apex), (512 - ih, base), (512 - half, base)], glyph)
    block = Rect(512 - 60, 290, 120, BLOCK_H, ORANGE, BLOCK_R)
    return [shape, block]


def arch(glyph):
    """∩ arch, a nod to the original icon's silhouette; the block floats inside."""
    cx, cy, r = 512, 468, 128
    legs_to = 720
    return [
        Arc(cx, cy, r, STROKE, 180, 360, glyph),
        Rect(cx - r - STROKE / 2, cy, STROKE, legs_to - cy, glyph),
        Rect(cx + r - STROKE / 2, cy, STROKE, legs_to - cy, glyph),
        Rect(cx - BLOCK_W / 2, 470, BLOCK_W, BLOCK_H, ORANGE, BLOCK_R),
    ]


def ag(glyph):
    """Lower-case ag lettermark; the orange cursor block floats up to the x-height."""
    r, top, base = 82, 330, 566                  # x-height 236, like oi / oc
    cy = (top + base) / 2
    ax, gx = 340, 608                            # ring centres
    shapes = [
        ring(ax, cy, r, STROKE, glyph),
        Rect(ax + r + STROKE / 2 - STROKE, top, STROKE, base - top, glyph),
        ring(gx, cy, r, STROKE, glyph),
    ]
    hook_cy = base + 24
    stem_x = gx + r + STROKE / 2 - STROKE
    shapes += [
        Rect(stem_x, top, STROKE, hook_cy - top, glyph),
        Arc(gx, hook_cy, r, STROKE, 0, 155, glyph),
        Rect(gx + r + STROKE / 2 + 24, top, 56, 40, ORANGE, 10),
    ]
    return shapes


VARIANTS = [
    ("antigravity-1-lift", LIGHT, lift, NAVY),
    ("antigravity-2-arch", LIGHT, arch, NAVY),
    ("antigravity-3-ag", LIGHT, ag, NAVY),
    ("antigravity-4-lift-dark", DARK, lift, WHITE),
]


# ---- plate + output --------------------------------------------------------

def svg_doc(bg, shapes):
    top, bot, shadow = bg
    body = "".join(s.svg() for s in shapes)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
        f'<stop offset="1" stop-color="{bot}"/></linearGradient>'
        '<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" '
        f'stdDeviation="18" flood-color="#0B1020" flood-opacity="{shadow}"/></filter></defs>'
        '<rect x="100" y="100" width="824" height="824" rx="185" fill="url(#bg)" filter="url(#sh)"/>'
        '<rect x="100.5" y="100.5" width="823" height="823" rx="185" fill="none" stroke="#0B1020" '
        f'stroke-opacity="0.06"/>{body}</svg>\n')


def plate(bg):
    top, bot, shadow = bg
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    box = [100 * SS, 100 * SS, 924 * SS, 924 * SS]
    r = 185 * SS

    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [box[0], box[1] + 14 * SS, box[2], box[3] + 14 * SS], r,
        fill=rgb("#0B1020", int(255 * shadow)))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18 * SS)))

    t0, t1 = rgb(top), rgb(bot)
    grad = Image.new("RGBA", (W, W))
    gd = ImageDraw.Draw(grad)
    for y in range(W):
        t = min(max((y - box[1]) / (box[3] - box[1]), 0), 1)
        gd.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(t0[:3], t1[:3])) + (255,))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, r, fill=255)
    img.paste(grad, (0, 0), mask)

    line = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(line).rounded_rectangle(box, r, outline=rgb("#0B1020", 15), width=SS)
    return Image.alpha_composite(img, line)


def main():
    (ICONS / "png").mkdir(parents=True, exist_ok=True)
    out = {}
    for name, bg, build, glyph in VARIANTS:
        shapes = build(glyph)
        (ICONS / f"{name}.svg").write_text(svg_doc(bg, shapes))
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for s in shapes:
            s.pil(d)
        img = Image.alpha_composite(plate(bg), layer).resize((1024, 1024), Image.LANCZOS)
        img.save(ICONS / "png" / f"{name}.png")
        out[name] = img

    # comparison sheet: light row, dark row, and a Dock-size strip
    n = len(VARIANTS)
    sheet = Image.new("RGB", (n * 512, 512 * 2 + 140), "white")
    ImageDraw.Draw(sheet).rectangle([0, 512, n * 512, 512 * 2 + 140], fill=(0x1E, 0x1F, 0x24))
    for i, (name, *_rest) in enumerate(VARIANTS):
        big = out[name].resize((480, 480), Image.LANCZOS)
        sheet.paste(big, (i * 512 + 16, 16), big)
        sheet.paste(big, (i * 512 + 16, 528), big)
        small = out[name].resize((64, 64), Image.LANCZOS)
        sheet.paste(small, (i * 512 + 224, 512 * 2 + 38), small)
    sheet.save(ICONS / "preview.png")


if __name__ == "__main__":
    main()
