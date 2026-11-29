#!/usr/bin/env python3
"""Draws the Scroll of Wisdom logo (a papyrus scroll bearing the Eye of Horus) and writes every
icon format the apps need. The drawing is described once, in a 1024-unit square, and rendered both
as SVG and, through Pillow, as PNG/ICO.

    python3 make_logo.py        # writes into this folder
"""
import pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
NIGHT, PAPYRUS, FIBRE = "#0D1424", "#EBD9A4", "#DCC688"
ROLL, ROLL_END, SHADE = "#D2B36A", "#A9843F", "#C9AE6C"
INK, IRIS = "#1A2440", "#B4460F"

# --- the drawing ------------------------------------------------------------------------------
# ("rect", x, y, w, h, radius, fill) | ("ellipse", cx, cy, rx, ry, fill)
# ("stroke", [segments], width, colour) with segments ("M",x,y) ("L",x,y) ("Q",cx,cy,x,y) ("C",...)
# ("fill", [segments], colour)
SCROLL = [
    ("rect", 262, 236, 500, 552, 0, PAPYRUS),                      # the sheet
    *[("rect", 262, y, 500, 5, 0, FIBRE) for y in range(322, 760, 46)],  # papyrus fibres
    ("rect", 262, 290, 500, 16, 0, SHADE),                         # shadow under the top roll
    ("rect", 214, 196, 596, 96, 48, ROLL),                         # top roll
    ("ellipse", 232, 244, 22, 48, ROLL_END),
    ("ellipse", 792, 244, 22, 48, ROLL_END),
    ("rect", 214, 732, 596, 96, 48, ROLL),                         # bottom roll
    ("ellipse", 232, 780, 22, 48, ROLL_END),
    ("ellipse", 792, 780, 22, 48, ROLL_END),
]
ALMOND = [("M", 338, 492), ("Q", 505, 398, 690, 492), ("Q", 505, 578, 338, 492)]
EYE = [
    ("stroke", [("M", 330, 408), ("Q", 520, 318, 716, 420)], 30, INK),               # brow
    ("fill", ALMOND, "#F6EAC4"),
    ("clipped", 508, 484, 52, 52, IRIS, ALMOND),      # iris and pupil sit behind the lids:
    ("clipped", 508, 484, 23, 23, INK, ALMOND),       # cut to the eye opening, lids drawn over them
    ("stroke", ALMOND, 24, INK),
    ("stroke", [("M", 690, 492), ("L", 742, 486)], 24, INK),                          # outer corner line
    ("stroke", [("M", 476, 552), ("L", 452, 672)], 24, INK),                          # the falcon's tear mark
    ("stroke", [("M", 546, 548), ("C", 590, 650, 668, 690, 716, 652),
                ("C", 748, 626, 730, 586, 700, 596), ("C", 682, 603, 684, 626, 700, 630)], 22, INK),  # curl
]


def flatten(segments, steps=48):
    pts, cur = [], (0, 0)
    for s in segments:
        if s[0] in "ML":
            cur = (s[1], s[2]); pts.append(cur)
        elif s[0] == "Q":
            (x0, y0), (cx, cy, x1, y1) = cur, s[1:]
            for i in range(1, steps + 1):
                t = i / steps; u = 1 - t
                pts.append((u*u*x0 + 2*u*t*cx + t*t*x1, u*u*y0 + 2*u*t*cy + t*t*y1))
            cur = (x1, y1)
        elif s[0] == "C":
            (x0, y0), (ax, ay, bx, by, x1, y1) = cur, s[1:]
            for i in range(1, steps + 1):
                t = i / steps; u = 1 - t
                pts.append((u**3*x0 + 3*u*u*t*ax + 3*u*t*t*bx + t**3*x1, u**3*y0 + 3*u*u*t*ay + 3*u*t*t*by + t**3*y1))
            cur = (x1, y1)
    return pts


def render(size, ops, zoom=1.0, background=None, corner=0, inset=0):
    """Rasterise at 4x and scale down. `zoom` scales the drawing about the centre of the square."""
    S = size * 4; k = S / 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if background:
        d.rounded_rectangle([inset*k, inset*k, S - inset*k, S - inset*k], radius=corner*k, fill=background)
    T = lambda x, y: (((x - 512) * zoom + 512) * k, ((y - 512) * zoom + 512) * k)
    z = zoom * k
    for op in ops:
        if op[0] == "rect":
            _, x, y, w, h, r, fill = op
            d.rounded_rectangle([*T(x, y), *T(x + w, y + h)], radius=r * z, fill=fill)
        elif op[0] == "ellipse":
            _, cx, cy, rx, ry, fill = op
            d.ellipse([*T(cx - rx, cy - ry), *T(cx + rx, cy + ry)], fill=fill)
        elif op[0] == "fill":
            d.polygon([T(*p) for p in flatten(op[1])], fill=op[2])
        elif op[0] == "clipped":                  # an ellipse visible only inside a shape
            _, cx, cy, rx, ry, fill, shape = op
            layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            ImageDraw.Draw(layer).ellipse([*T(cx - rx, cy - ry), *T(cx + rx, cy + ry)], fill=fill)
            mask = Image.new("L", (S, S), 0)
            ImageDraw.Draw(mask).polygon([T(*p) for p in flatten(shape)], fill=255)
            img.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), mask, mask))
            d = ImageDraw.Draw(img)
        elif op[0] == "stroke":
            pts = [T(*p) for p in flatten(op[1])]; r = op[2] * z / 2
            d.line(pts, fill=op[3], width=int(round(2 * r)), joint="curve")
            for x, y in pts:                      # round joints and caps
                d.ellipse([x - r, y - r, x + r, y + r], fill=op[3])
    return img.resize((size, size), Image.LANCZOS)


def svg(ops, background=True):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">']
    clips = 0
    if background:
        out.append(f'<rect width="1024" height="1024" rx="228" fill="{NIGHT}"/>')
    path = lambda segs: " ".join(f"{s[0]}{' '.join(str(v) for v in s[1:])}" for s in segs)
    for op in ops:
        if op[0] == "rect":
            out.append(f'<rect x="{op[1]}" y="{op[2]}" width="{op[3]}" height="{op[4]}" rx="{op[5]}" fill="{op[6]}"/>')
        elif op[0] == "ellipse":
            out.append(f'<ellipse cx="{op[1]}" cy="{op[2]}" rx="{op[3]}" ry="{op[4]}" fill="{op[5]}"/>')
        elif op[0] == "fill":
            out.append(f'<path d="{path(op[1])}Z" fill="{op[2]}"/>')
        elif op[0] == "clipped":
            clips += 1
            out.append(f'<clipPath id="eye{clips}"><path d="{path(op[6])}Z"/></clipPath>')
            out.append(f'<ellipse cx="{op[1]}" cy="{op[2]}" rx="{op[3]}" ry="{op[4]}" fill="{op[5]}" clip-path="url(#eye{clips})"/>')
        elif op[0] == "stroke":
            out.append(f'<path d="{path(op[1])}" fill="none" stroke="{op[3]}" stroke-width="{op[2]}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "\n".join(out + ["</svg>"]) + "\n"


if __name__ == "__main__":
    art = SCROLL + EYE
    (HERE / "logo.svg").write_text(svg(art))
    (HERE / "logo-plain.svg").write_text(svg(art, background=False))
    render(1024, art, background=NIGHT, corner=228).save(HERE / "logo-1024.png")

    # Windows: one .ico holding every size Explorer and the tray ask for
    render(256, art, zoom=1.12, background=NIGHT, corner=56).save(
        HERE / "logo.ico", sizes=[(16, 16), (20, 20), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    # macOS: icons sit on a rounded square that leaves a margin inside the 1024 canvas
    iconset = HERE / "AppIcon.iconset"; iconset.mkdir(exist_ok=True)
    for pt in (16, 32, 128, 256, 512):
        for mult in (1, 2):
            px = pt * mult
            name = f"icon_{pt}x{pt}{'@2x' if mult == 2 else ''}.png"
            render(px, art, zoom=0.80, background=NIGHT, corner=185, inset=100).save(iconset / name)

    # Android adaptive icon: foreground only, drawing kept inside the central safe zone
    render(432, art, zoom=0.74).save(HERE / "android-foreground.png")
    print("written:", ", ".join(sorted(p.name for p in HERE.iterdir())))
