#!/usr/bin/env python3
"""Render the OpenIdea icons to 1024px PNGs with a transparent background,
then rebuild OpenIdea.iconset, OpenIdea.icns, OpenIdea.ico and preview.png.

The drawing matches the SVG sources in icons/. qlmanage was used before but
paints the area outside the rounded square opaque white, so we draw with
Pillow instead (4x supersampled for smooth edges).

Usage: python3 render.py   (needs Pillow; macOS for sips/iconutil)
"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ICONS = HERE / "icons"
SS = 4                      # supersampling factor
W = 1024 * SS

NAVY = (0x13, 0x1A, 0x2A, 255)
ORANGE = (0xFF, 0x6B, 0x35, 255)
LIGHT = ((0xF9, 0xFA, 0xFB), (0xE2, 0xE5, 0xEB))
DARK = ((0x23, 0x2C, 0x40), (0x12, 0x18, 0x26))


def s(*v):
    return [x * SS for x in v]


def plate(bg, shadow_opacity):
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    box = s(100, 100, 924, 924)
    r = 185 * SS

    # drop shadow: #0B1020, dy 14, blur 18
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [box[0], box[1] + 14 * SS, box[2], box[3] + 14 * SS], r,
        fill=(0x0B, 0x10, 0x20, int(255 * shadow_opacity)))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18 * SS)))

    # vertical gradient clipped to the rounded square
    top, bot = bg
    grad = Image.new("RGBA", (W, W))
    gd = ImageDraw.Draw(grad)
    for y in range(W):
        t = min(max((y - box[1]) / (box[3] - box[1]), 0), 1)
        gd.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)) + (255,))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, r, fill=255)
    img.paste(grad, (0, 0), mask)

    # hairline border, 6% #0B1020
    line = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(line).rounded_rectangle(box, r, outline=(0x0B, 0x10, 0x20, 15), width=SS)
    return Image.alpha_composite(img, line)


def ring(d, cx, cy, mid_r, width, color):
    o = mid_r + width / 2
    d.ellipse(s(cx - o, cy - o, cx + o, cy + o), outline=color, width=int(width * SS))


def oi(d, glyph):
    ring(d, 455, 560, 83, 70, glyph)
    d.rectangle(s(615, 442, 615 + 72, 442 + 236), fill=glyph)
    d.rounded_rectangle(s(609, 346, 609 + 84, 346 + 56), 12 * SS, fill=ORANGE)


def open_o(d, glyph):
    cx, cy, o = 512 - 22, 512 + 22, 210        # outer radius 210, stroke 120
    d.arc(s(cx - o, cy - o, cx + o, cy + o), -15, 285, fill=glyph, width=120 * SS)
    d.rounded_rectangle(s(608, 340, 608 + 84, 340 + 84), 14 * SS, fill=ORANGE)


def bulb(d, glyph):
    ring(d, 512, 450, 140, 76, glyph)
    d.rectangle(s(432, 652, 432 + 160, 652 + 44), fill=glyph)
    d.rectangle(s(462, 716, 462 + 100, 716 + 44), fill=glyph)
    d.rounded_rectangle(s(474, 425, 474 + 76, 425 + 50), 10 * SS, fill=ORANGE)


VARIANTS = [
    ("openidea-1-oi", LIGHT, 0.22, oi, NAVY),
    ("openidea-2-open-o", LIGHT, 0.22, open_o, NAVY),
    ("openidea-3-bulb", LIGHT, 0.22, bulb, NAVY),
    ("openidea-4-oi-dark", DARK, 0.30, oi, (0xF3, 0xF4, 0xF6, 255)),
]


def main():
    (ICONS / "png").mkdir(exist_ok=True)
    out = {}
    for name, bg, shadow, draw_glyph, glyph in VARIANTS:
        img = plate(bg, shadow)
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        draw_glyph(ImageDraw.Draw(layer), glyph)
        img = Image.alpha_composite(img, layer).resize((1024, 1024), Image.LANCZOS)
        img.save(ICONS / "png" / f"{name}.png")
        out[name] = img

    final = ICONS / "png" / "openidea-1-oi.png"
    iconset = ICONS / "OpenIdea.iconset"
    iconset.mkdir(exist_ok=True)
    for n in (16, 32, 128, 256, 512):
        for size, suffix in ((n, ""), (n * 2, "@2x")):
            subprocess.run(["sips", "-z", str(size), str(size), str(final),
                            "--out", str(iconset / f"icon_{n}x{n}{suffix}.png")],
                           check=True, capture_output=True)
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(ICONS / "OpenIdea.icns")], check=True)
    out["openidea-1-oi"].save(ICONS / "OpenIdea.ico",
                              sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])

    sheet = Image.new("RGB", (2048, 530), "white")
    for i, (name, *_rest) in enumerate(VARIANTS):
        im = out[name].resize((512, 512), Image.LANCZOS)
        sheet.paste(im, (i * 512, 6), im)
    sheet.save(ICONS / "preview.png")


if __name__ == "__main__":
    main()
