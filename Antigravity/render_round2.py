#!/usr/bin/env python3
"""Round two of the Antigravity icon: four new directions, drawn with Pillow
(4x supersampled, transparent outside the rounded square).

Writes icons/round2/*.png and icons/round2/preview.png, then exports the
final variant (FINAL) as antigravity-final.svg, Antigravity.iconset,
Antigravity.icns and Antigravity.ico in icons/.
Usage: python3 render_round2.py   (needs Pillow; macOS for sips/iconutil)
"""
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = Path(__file__).resolve().parent
ICONS = HERE / "icons"
OUT = ICONS / "round2"
FINAL = "antigravity-7-bell-light"
SS = 4
W = 1024 * SS
BOX = (100, 100, 924, 924)
RADIUS = 185

NAVY = "#131A2A"
ORANGE = "#FF6B35"


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def s(*v):
    return [x * SS for x in v]


def blank():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def mask():
    m = Image.new("L", (W, W), 0)
    return m, ImageDraw.Draw(m)


def gradient(stops, p0=(512, 0), p1=(512, 1024)):
    """Full-canvas linear gradient from p0 (t=0) to p1 (t=1), in 1024 units;
    colours are held flat beyond both ends. stops: [(t, '#hex'), ...]."""
    (x0, y0), (x1, y1) = [(x * SS, y * SS) for x, y in (p0, p1)]
    length = max(1, round(math.hypot(x1 - x0, y1 - y0)))
    big = 2 * W
    g = Image.new("L", (big, big), 0)
    ramp = Image.linear_gradient("L").resize((big, length), Image.BILINEAR)
    g.paste(ramp, (0, W))
    g.paste(255, (0, W + length, big, big))
    g = g.rotate(math.degrees(math.atan2(x1 - x0, y1 - y0)), resample=Image.BICUBIC)
    g = g.crop((W - x0, W - y0, 2 * W - x0, 2 * W - y0))
    luts = [[], [], []]
    for i in range(256):
        t = i / 255
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0) if t1 > t0 else 0
                a, b = rgb(c0), rgb(c1)
                for ch in range(3):
                    luts[ch].append(round(a[ch] + (b[ch] - a[ch]) * k))
                break
    return Image.merge("RGB", [g.point(l) for l in luts]).convert("RGBA")


def stroke(pts, w):
    """Mask of a polyline of width w with round caps and joins: a disc stamped
    at every step along the line, so tight bends stay clean."""
    m, d = mask()
    half = w / 2
    step = max(0.5, half / 12)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, math.ceil(math.hypot(bx - ax, by - ay) / step))
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            d.ellipse(s(x - half, y - half, x + half, y + half), fill=255)
    return m


def bell_curve(x0, x1, base, height, sigma, n=240):
    return [(x, base - height * math.exp(-((x - 512) / sigma) ** 2 / 2))
            for x in (x0 + (x1 - x0) * i / n for i in range(n + 1))]


def fill(m, paint, p0=(512, 0), p1=(512, 1024), opacity=1.0):
    if isinstance(paint, str):
        layer = Image.new("RGBA", (W, W), rgb(paint))
    else:
        layer = gradient(paint, p0, p1)
    a = m if opacity == 1 else m.point(lambda v: int(v * opacity))
    layer.putalpha(a)
    return layer


def glow(m, color, radius, opacity):
    return fill(m.filter(ImageFilter.GaussianBlur(radius * SS)), color, opacity=opacity)


def over(*layers):
    img = layers[0]
    for l in layers[1:]:
        img = Image.alpha_composite(img, l)
    return img


def plate(top, bot, shadow):
    sh, d = mask()
    d.rounded_rectangle(s(BOX[0], BOX[1] + 14, BOX[2], BOX[3] + 14), RADIUS * SS, fill=255)
    pm, d = mask()
    d.rounded_rectangle(s(*BOX), RADIUS * SS, fill=255)
    bm, d = mask()
    d.rounded_rectangle(s(*BOX), RADIUS * SS, outline=255, width=SS)
    return over(blank(),
                glow(sh, "#0B1020", 18, shadow),
                fill(pm, [(0, top), (1, bot)], (512, BOX[1]), (512, BOX[3])),
                fill(bm, "#0B1020" if top.upper() > "#8" else "#FFFFFF", opacity=0.06))


def clip_mask(m):
    pm, d = mask()
    d.rounded_rectangle(s(*BOX), RADIUS * SS, fill=255)
    return ImageChops.multiply(m, pm)


def clip(layer):
    """Keep a layer inside the plate."""
    pm, d = mask()
    d.rounded_rectangle(s(*BOX), RADIUS * SS, fill=255)
    a = ImageChops.multiply(layer.getchannel("A"), pm)
    layer.putalpha(a)
    return layer


# ---- A · Levitate: an isometric cube hovering over its own shadow ---------

def levitate():
    img = plate("#F9FAFB", "#E2E5EB", 0.22)
    cx, ty, e = 512, 236, 196                   # top vertex, edge length
    dx, dy = e * math.cos(math.radians(30)), e * math.sin(math.radians(30))
    top = [(cx, ty), (cx + dx, ty + dy), (cx, ty + 2 * dy), (cx - dx, ty + dy)]
    left = [(cx - dx, ty + dy), (cx, ty + 2 * dy), (cx, ty + 2 * dy + e), (cx - dx, ty + dy + e)]
    right = [(cx, ty + 2 * dy), (cx + dx, ty + dy), (cx + dx, ty + dy + e), (cx, ty + 2 * dy + e)]

    shadow, d = mask()
    d.ellipse(s(cx - 150, 748, cx + 150, 792), fill=255)
    img = over(img, glow(shadow, NAVY, 12, 0.30))

    for pts, paint in ((left, [(0, "#2C3754"), (1, "#1C2438")]),
                       (right, [(0, "#161D2E"), (1, "#0E1320")]),
                       (top, [(0, "#FFA477"), (1, ORANGE)])):
        m, d = mask()
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        ys = [y for _, y in pts]
        img = over(img, fill(m, paint, (512, min(ys)), (512, max(ys))))
    return img


# ---- B · Field: a gravity well turned inside out — the grid bulges up ------

def field():
    img = plate("#1E2638", "#0C1019", 0.32)
    stops = [(0, "#2DD4FF"), (1, "#7C5CFF")]
    rows = 7
    for k in range(rows):
        f = k / (rows - 1)                       # 0 = back row, 1 = front row
        base = 500 + 290 * f ** 1.15
        pts = bell_curve(196, 828, base, 210 - 60 * f, 70 + 50 * f)
        m = clip_mask(stroke(pts, 12 + 10 * f))
        img = over(img, fill(m, stops, (512, 280), (512, 800), opacity=0.35 + 0.65 * f))
    dot, d = mask()
    d.ellipse(s(512 - 30, 200, 512 + 30, 260), fill=255)
    return over(img, glow(dot, ORANGE, 22, 0.7), fill(dot, [(0, "#FFC07A"), (1, ORANGE)], (512, 200), (512, 260)))


# ---- C · Bell: the original A's silhouette, as a glowing gradient stroke ---

BELL_DARK = dict(plate=("#1E2638", "#0C1019", 0.32),
                 stops=[(0, "#2DD4FF"), (0.55, "#7C5CFF"), (1, "#FF6B35")],
                 glow=("#7C5CFF", 40, 0.45, 0), dot_glow=0.6)
BELL_LIGHT = dict(plate=("#F9FAFB", "#E2E5EB", 0.22),
                  stops=[(0, "#1EA7F2"), (0.55, "#7255F5"), (1, "#FF6B35")],
                  glow=("#5B3FD9", 26, 0.28, 18), dot_glow=0.35)


def bell(style=BELL_DARK):
    img = plate(*style["plate"])
    m = stroke(bell_curve(300, 724, 724, 400, 102), 104)
    color, radius, opacity, dy = style["glow"]
    halo = m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy * SS)) if dy else m
    img = over(img, clip(glow(halo, color, radius, opacity)), fill(m, style["stops"], (512, 780), (512, 270)))
    dot, d = mask()
    d.ellipse(s(512 - 34, 170, 512 + 34, 238), fill=255)
    return over(img, glow(dot, ORANGE, 22, style["dot_glow"]),
                fill(dot, [(0, "#FFC07A"), (1, ORANGE)], (512, 170), (512, 238)))


# ---- D · Orbit: a planet in a tilted ring, a small moon drifting off ------

def orbit():
    img = plate("#1A2236", "#0A0E18", 0.32)
    cx, cy, r = 512, 548, 172
    tilt = -16
    ring, d = mask()
    d.ellipse(s(cx - 318, cy - 84, cx + 318, cy + 84), outline=255, width=34 * SS)
    front, d = mask()
    d.rectangle(s(0, cy, 1024, 1024), fill=255)
    front = ImageChops.multiply(ring, front)
    ring = ring.rotate(tilt, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    front = front.rotate(tilt, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    ring_paint = [(0, "#FFC07A"), (1, ORANGE)]
    rp = ((cx - 330, cy), (cx + 330, cy))

    planet, d = mask()
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=255)
    shade, d = mask()                            # night side, lower right
    d.ellipse(s(cx - r + 70, cy - r + 70, cx + r + 150, cy + r + 150), fill=255)
    shade = ImageChops.multiply(shade.filter(ImageFilter.GaussianBlur(40 * SS)), planet)

    moon, d = mask()
    d.ellipse(s(300 - 30, 256 - 30, 300 + 30, 256 + 30), fill=255)

    return over(img,
                clip(glow(planet, "#5B6BFF", 50, 0.35)),
                fill(ring, ring_paint, *rp),
                fill(planet, [(0, "#9AA8FF"), (0.55, "#5B6BFF"), (1, "#3341C9")], (cx - r, cy - r), (cx + r, cy + r)),
                fill(shade, "#0A0E18", opacity=0.45),
                fill(front, ring_paint, *rp),
                glow(moon, "#E6E9F2", 16, 0.35),
                fill(moon, [(0, "#FFFFFF"), (1, "#C9CEDC")], (270, 226), (330, 286)))


VARIANTS = [
    ("antigravity-5-levitate", levitate),
    ("antigravity-6-field", field),
    ("antigravity-7-bell", bell),
    ("antigravity-7-bell-light", lambda: bell(BELL_LIGHT)),
    ("antigravity-8-orbit", orbit),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, draw in VARIANTS:
        img = draw().resize((1024, 1024), Image.LANCZOS)
        img.save(OUT / f"{name}.png")
        out[name] = img

    n = len(VARIANTS)
    sheet = Image.new("RGB", (n * 512, 512 * 2 + 140), "white")
    ImageDraw.Draw(sheet).rectangle([0, 512, n * 512, 512 * 2 + 140], fill=(0x1E, 0x1F, 0x24))
    for i, (name, _) in enumerate(VARIANTS):
        big = out[name].resize((480, 480), Image.LANCZOS)
        sheet.paste(big, (i * 512 + 16, 16), big)
        sheet.paste(big, (i * 512 + 16, 528), big)
        small = out[name].resize((64, 64), Image.LANCZOS)
        sheet.paste(small, (i * 512 + 224, 512 * 2 + 38), small)
    sheet.save(OUT / "preview.png")

    export(out[FINAL])


def bell_svg(style):
    """SVG source matching bell(style)."""
    top, bot, shadow = style["plate"]
    color, radius, opacity, dy = style["glow"]
    pts = bell_curve(300, 724, 724, 400, 102, n=96)
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    stops = "".join(f'<stop offset="{t:g}" stop-color="{c}"/>' for t, c in style["stops"])
    border = "#0B1020" if top.upper() > "#8" else "#FFFFFF"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">'
        '<defs>'
        f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
        f'<stop offset="1" stop-color="{bot}"/></linearGradient>'
        f'<linearGradient id="arch" gradientUnits="userSpaceOnUse" x1="512" y1="780" x2="512" y2="270">{stops}</linearGradient>'
        '<linearGradient id="dot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFC07A"/>'
        f'<stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
        '<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" '
        f'stdDeviation="18" flood-color="#0B1020" flood-opacity="{shadow}"/></filter>'
        f'<filter id="halo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{radius}"/></filter>'
        '<filter id="dotglow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="22"/></filter>'
        '<clipPath id="plate"><rect x="100" y="100" width="824" height="824" rx="185"/></clipPath>'
        '</defs>'
        '<rect x="100" y="100" width="824" height="824" rx="185" fill="url(#bg)" filter="url(#sh)"/>'
        f'<rect x="100.5" y="100.5" width="823" height="823" rx="185" fill="none" stroke="{border}" stroke-opacity="0.06"/>'
        f'<g clip-path="url(#plate)"><path d="{path}" transform="translate(0 {dy})" fill="none" stroke="{color}" '
        f'stroke-opacity="{opacity}" stroke-width="104" stroke-linecap="round" stroke-linejoin="round" filter="url(#halo)"/></g>'
        f'<path d="{path}" fill="none" stroke="url(#arch)" stroke-width="104" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="512" cy="204" r="34" fill="{ORANGE}" fill-opacity="{style["dot_glow"]}" filter="url(#dotglow)"/>'
        '<circle cx="512" cy="204" r="34" fill="url(#dot)"/>'
        '</svg>\n')


def export(img):
    (ICONS / "antigravity-final.svg").write_text(bell_svg(BELL_LIGHT))
    final = OUT / f"{FINAL}.png"
    iconset = ICONS / "Antigravity.iconset"
    iconset.mkdir(exist_ok=True)
    for n in (16, 32, 128, 256, 512):
        for size, suffix in ((n, ""), (n * 2, "@2x")):
            subprocess.run(["sips", "-z", str(size), str(size), str(final),
                            "--out", str(iconset / f"icon_{n}x{n}{suffix}.png")],
                           check=True, capture_output=True)
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(ICONS / "Antigravity.icns")], check=True)
    img.save(ICONS / "Antigravity.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])


if __name__ == "__main__":
    main()
