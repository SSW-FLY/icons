"""Draw candidate app icons for OpenCode (Rune) at 1024x1024 (macOS icon grid)."""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
K = 4                      # supersampling factor
S = 1024 * K               # working canvas
BODY = (100, 100, 924, 924)  # macOS body rect inside the 1024 canvas
RADIUS = 186


def k(v):
    return int(round(v * K))


def body_mask():
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([k(c) for c in BODY], radius=k(RADIUS), fill=255)
    return m


def lin_gradient(c1, c2, diagonal=True):
    """Linear gradient from c1 (top/top-left) to c2 (bottom/bottom-right)."""
    small = Image.new("RGB", (256, 256))
    px = small.load()
    for y in range(256):
        for x in range(256):
            t = ((x + y) / 510) if diagonal else (y / 255)
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))
    return small.resize((S, S), Image.BICUBIC)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def stroke(draw, pts, width, fill):
    pts = [(k(x), k(y)) for x, y in pts]
    w = k(width)
    draw.line(pts, fill=fill, width=w, joint="curve")
    r = w / 2
    for x, y in (pts[0], pts[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def base(c1, c2, diagonal=True):
    mask = body_mask()
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # drop shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh_mask = mask.filter(ImageFilter.GaussianBlur(k(14)))
    sh.putalpha(sh_mask.point(lambda a: int(a * 0.38)))
    canvas.alpha_composite(sh, (0, k(10)))
    # gradient body
    body = lin_gradient(hexc(c1), hexc(c2), diagonal).convert("RGBA")
    body.putalpha(mask)
    canvas.alpha_composite(body)
    # soft top sheen
    sheen = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(sheen)
    for i in range(0, k(420)):
        sd.line([(0, k(100) + i), (S, k(100) + i)], fill=int(34 * (1 - i / k(420))))
    sheen = ImageChops.multiply(sheen, mask)
    white = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    white.putalpha(sheen)
    canvas.alpha_composite(white)
    # hairline inner border
    edge = Image.new("L", (S, S), 0)
    ed = ImageDraw.Draw(edge)
    ed.rounded_rectangle([k(c) for c in BODY], radius=k(RADIUS), outline=40, width=k(3))
    rim = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    rim.putalpha(edge)
    canvas.alpha_composite(rim)
    return canvas


def glyph_layer(draw_fn, color, glow=None, glow_radius=26, glow_alpha=0.7):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), color)
    if glow is None:
        return layer
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(g), glow)
    g = g.filter(ImageFilter.GaussianBlur(k(glow_radius)))
    a = g.getchannel("A").point(lambda v: int(v * glow_alpha))
    g.putalpha(a)
    g.alpha_composite(layer)
    return g


def finish(canvas, name):
    img = canvas.resize((1024, 1024), Image.LANCZOS)
    img.save(os.path.join(OUT, f"{name}.png"))
    return img


# --- A: Prompt — dark slate, mint terminal prompt ---------------------------
def icon_prompt():
    c = base("#222B3D", "#0A0E16")

    def g(d, col):
        stroke(d, [(330, 392), (468, 512), (330, 632)], 70, col)
        stroke(d, [(540, 632), (694, 632)], 70, col)

    c.alpha_composite(glyph_layer(g, (110, 240, 200, 255), glow=(70, 230, 190, 255)))
    return finish(c, "A_prompt")


# --- B: Rune — violet gradient, runic R (ᚱ) ---------------------------------
def icon_rune():
    c = base("#8B5CF6", "#2E1065")

    def g(d, col):
        stroke(d, [(408, 300), (408, 724)], 74, col)
        stroke(d, [(408, 300), (624, 412), (408, 524)], 74, col)
        stroke(d, [(408, 524), (636, 724)], 74, col)

    c.alpha_composite(glyph_layer(g, (255, 255, 255, 255), glow=(216, 190, 255, 255), glow_alpha=0.55))
    return finish(c, "B_rune")


# --- C: Open block — refined brand orange, open frame + cursor -------------
def icon_open():
    c = base("#FF8A4C", "#E2361C")

    def g(d, col):
        stroke(d, [(560, 312), (332, 312), (332, 712), (712, 712), (712, 470)], 72, col)
        x0, y0, x1, y1 = 612, 266, 758, 412
        d.rounded_rectangle([k(x0), k(y0), k(x1), k(y1)], radius=k(26), fill=col)

    c.alpha_composite(glyph_layer(g, (255, 255, 255, 255), glow=(120, 20, 0, 255), glow_radius=18, glow_alpha=0.35))
    return finish(c, "C_open")


# --- D: Mono — light card, "oc" monogram with accent cursor ----------------
def icon_mono():
    c = base("#FFFFFF", "#DCE0E7", diagonal=False)

    def g(d, col):
        w = k(70)
        cx, cy, r = 402, 512, 118
        d.ellipse([k(cx - r), k(cy - r), k(cx + r), k(cy + r)], outline=col, width=w)
        cx2 = 650
        d.arc([k(cx2 - r), k(cy - r), k(cx2 + r), k(cy + r)], start=48, end=312, fill=col, width=w)

    c.alpha_composite(glyph_layer(g, (17, 24, 39, 255)))
    acc = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(acc).rounded_rectangle([k(746), k(600), k(806), k(640)], radius=k(10), fill=(255, 106, 52, 255))
    c.alpha_composite(acc)
    return finish(c, "D_mono")


def rune_glyph(d, col):
    stroke(d, [(408, 300), (408, 724)], 74, col)
    stroke(d, [(408, 300), (624, 412), (408, 524)], 74, col)
    stroke(d, [(408, 524), (636, 724)], 74, col)


def gradient_glyph(draw_fn, c1, c2):
    """Glyph filled with a vertical gradient (c1 top -> c2 bottom)."""
    m = Image.new("L", (S, S), 0)
    draw_fn(ImageDraw.Draw(m), 255)
    g = lin_gradient(hexc(c1), hexc(c2), diagonal=False).convert("RGBA")
    g.putalpha(m)
    return g


# --- E1: A colours + rune, solid mint --------------------------------------
def icon_e1():
    c = base("#222B3D", "#0A0E16")
    c.alpha_composite(glyph_layer(rune_glyph, (110, 240, 200, 255), glow=(70, 230, 190, 255)))
    return finish(c, "E1_rune_mint")


# --- E2: A colours + rune, mint -> cyan gradient ---------------------------
def icon_e2():
    c = base("#222B3D", "#0A0E16")
    glow = glyph_layer(rune_glyph, (0, 0, 0, 0), glow=(70, 230, 200, 255), glow_alpha=0.8)
    c.alpha_composite(glow)
    c.alpha_composite(gradient_glyph(rune_glyph, "#8CF5D2", "#3BB8E8"))
    return finish(c, "E2_rune_gradient")


# --- E3: A colours + rune, mint, no glow (flat) ----------------------------
def icon_e3():
    c = base("#222B3D", "#0A0E16")
    c.alpha_composite(glyph_layer(rune_glyph, (110, 240, 200, 255)))
    return finish(c, "E3_rune_flat")


def preview_e(icons, names, path):
    cell, pad = 300, 40
    w = len(icons) * (cell + pad) + pad
    h = 2 * (cell + 90) + 20
    sheet = Image.new("RGB", (w, h), (245, 245, 247))
    ImageDraw.Draw(sheet).rectangle([0, h // 2, w, h], fill=(30, 30, 32))
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
    d = ImageDraw.Draw(sheet)
    for i, (img, n) in enumerate(zip(icons, names)):
        x = pad + i * (cell + pad)
        small = img.resize((cell, cell), Image.LANCZOS)
        sheet.paste(small, (x, 20), small)
        d.text((x + cell // 2, cell + 40), n, fill=(40, 40, 40), font=font, anchor="mm")
        sheet.paste(small, (x, h // 2 + 10), small)
        tiny = img.resize((64, 64), Image.LANCZOS)
        sheet.paste(tiny, (x + cell // 2 - 32, h - 70), tiny)
    sheet.save(os.path.join(OUT, path))


def preview(icons):
    names = ["A  Prompt", "B  Rune", "C  Open", "D  Mono"]
    cell, pad = 300, 40
    w = len(icons) * (cell + pad) + pad
    h = 2 * (cell + 90) + 20
    sheet = Image.new("RGB", (w, h), (245, 245, 247))
    ImageDraw.Draw(sheet).rectangle([0, h // 2, w, h], fill=(30, 30, 32))
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
    except OSError:
        font = ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for i, (img, n) in enumerate(zip(icons, names)):
        x = pad + i * (cell + pad)
        small = img.resize((cell, cell), Image.LANCZOS)
        sheet.paste(small, (x, 20), small)
        d.text((x + cell // 2, cell + 40), n, fill=(40, 40, 40), font=font, anchor="mm")
        # dark row: large + dock-size
        sheet.paste(small, (x, h // 2 + 10), small)
        tiny = img.resize((64, 64), Image.LANCZOS)
        sheet.paste(tiny, (x + cell // 2 - 32, h - 70), tiny)
    sheet.save(os.path.join(OUT, "preview.png"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    if "e" in which:
        preview_e([icon_e1(), icon_e2(), icon_e3()],
                  ["E1  Mint glow", "E2  Gradient", "E3  Flat"], "preview_e.png")
    else:
        icons = [icon_prompt(), icon_rune(), icon_open(), icon_mono()]
        preview(icons)
    print("done")
