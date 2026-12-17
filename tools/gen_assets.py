#!/usr/bin/env python3
"""Generate every asset for the Octocat chalkboard watch face, plus the README preview.

    python3 tools/gen_assets.py

Inputs
    art/chalk-bg-source.png                  the chalkboard artwork (1254 x 1254)
    app/src/main/res/font/*.ttf              the two fonts the watch face uses

Outputs
    app/src/main/res/drawable-nodpi/bg_chalk_octocat.png   full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/*.png                   hand-drawn chalk metric icons
    app/src/main/res/drawable-nodpi/preview.png             picker preview, 450 x 450
    docs/preview.png                                        same preview, for the READMEs

The preview is drawn from the layout constants below, which hold the same numbers as
app/src/main/res/raw/watchface.xml, so the picture in the READMEs is what the watch shows.

Requires Pillow and numpy.
"""

from __future__ import annotations

from pathlib import Path

import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"
DRAWABLE = RES / "drawable-nodpi"
DOCS = ROOT / "docs"
FONT_DIR = RES / "font"

CANVAS = 450

# --- palette ---------------------------------------------------------------
# The artwork is pure black with white chalk; nothing else is added, so the OLED can
# switch off the background pixels completely. The dim grey used in always-on display
# (#9A9A9A) lives in watchface.xml, next to the AMBIENT twins it belongs to.
CHALK = (255, 255, 255, 255)

# --- layout, mirrored in app/src/main/res/raw/watchface.xml -----------------
# Every box below was measured on the artwork at 450 x 450:
#   top chalk box      x  58..161  y  54..145
#   middle chalk box   x  26.. 87  y 156..215
#   dashed chalk box   x  17..103  y 228..302
#   Octocat            x 275..432  y 225..406
# Each text box is exactly one line tall (font ascent + descent) and sits on the centre of the
# chalk box it belongs to, so the glyphs land in the same place whether the renderer centres
# the line in the box or aligns its top: the two readings coincide.
DAY_OF_WEEK_BOX = (58, 68, 103, 63)     # THU, 46 px Patrick Hand, centre (109.5, 99.5)
MONTH_BOX = (26, 165, 61, 42)           # DEC, 30 px Patrick Hand, centre (56.5, 186)
DAY_BOX = (17, 226, 86, 79)             # 17,  56 px M PLUS Rounded, centre (60, 265.5)

HOUR_BOX = (161, 19, 170, 152)          # giant hh, centred on the open black area
MINUTE_BOX = (161, 106, 170, 152)       # giant mm, stacked right under it
SECONDS_BOX = (310, 189, 60, 37)        # small ss, tucked at the minute line's lower right

# Three metric rows in the open area between the dashed box and the Octocat.
METRIC_ICON_SIZE = 26
METRIC_ROWS = [                          # (icon x, icon y, value x, value centre y)
    (126, 236, 160, 249),
    (126, 276, 160, 289),
    (126, 316, 160, 329),
]

SIZES = {
    "day_of_week": 46,
    "month": 30,
    "day": 56,
    "clock": 108,
    "seconds": 26,
    "metric": 28,
}


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"{name}.ttf"), size)


# --- background ------------------------------------------------------------
def build_background() -> Image.Image:
    """Downscale the chalkboard art to the watch canvas without letting the black drift.

    The art is white chalk on pure #000000. A plain LANCZOS resize turns the thin 1 px
    strokes into grey mush and leaves #010101 dust in the field, so the result is lifted
    with a gamma curve (keeps the strokes crisp) and anything below 6 is snapped back to
    true black, which is what the OLED actually needs.
    """
    src = Image.open(ROOT / "art/chalk-bg-source.png").convert("RGB")
    if src.size != (CANVAS, CANVAS):
        src = src.resize((CANVAS, CANVAS), Image.LANCZOS)

    pixels = np.array(src).astype(np.float32)
    pixels = np.where(pixels < 6, 0.0, pixels)
    pixels = np.clip((pixels / 255.0) ** 0.85 * 255.0, 0, 255)
    return Image.fromarray(pixels.astype(np.uint8), "RGB").convert("RGBA")


# --- chalk icons -----------------------------------------------------------
SUPERSAMPLE = 6


def _chalk_stroke(draw: ImageDraw.ImageDraw, points, width: float, colour=255, wobble: float = 0.5):
    """Draw a hand-drawn stroke: a jittered polyline with round caps and a light second pass."""
    # Seed from the path itself, so re-running the script gives the same chalk every time.
    seed = zlib.crc32(repr([(round(x, 2), round(y, 2)) for x, y in points]).encode())
    rng = np.random.default_rng(seed)
    jittered = [
        (x + rng.normal(0, wobble), y + rng.normal(0, wobble))
        for x, y in points
    ]
    draw.line(jittered, fill=colour, width=int(round(width)), joint="curve")
    radius = width / 2
    for x, y in jittered:
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=colour)
    # A fainter offset pass: chalk skips over the board instead of leaving one clean line.
    ghost = [(x + rng.normal(0, wobble * 1.6), y + rng.normal(0, wobble * 1.6)) for x, y in jittered]
    draw.line(ghost, fill=int(colour * 0.45), width=max(1, int(round(width * 0.7))), joint="curve")


def _rounded_path(x0, y0, x1, y1, radius, steps=6):
    """Points around a rounded rectangle, so the stroke wobble follows the outline."""
    points = []
    corners = [
        (x1 - radius, y0 + radius, -90, 0),
        (x1 - radius, y1 - radius, 0, 90),
        (x0 + radius, y1 - radius, 90, 180),
        (x0 + radius, y0 + radius, 180, 270),
    ]
    for cx, cy, start, end in corners:
        for i in range(steps + 1):
            angle = np.radians(start + (end - start) * i / steps)
            points.append((cx + radius * np.cos(angle), cy + radius * np.sin(angle)))
    points.append(points[0])
    return points


def _chalkify(mask: Image.Image) -> Image.Image:
    """Turn a hard white shape into chalk: a little grain in the alpha, a soft edge, nothing else."""
    grain = np.random.default_rng(7).normal(1.0, 0.10, mask.size).clip(0.72, 1.0)
    alpha = np.array(mask).astype(np.float32) * grain
    soft = Image.fromarray(np.clip(alpha, 0, 255).astype(np.uint8), "L").filter(
        ImageFilter.GaussianBlur(0.4)
    )
    out = Image.new("RGBA", mask.size, CHALK[:3] + (0,))
    out.putalpha(soft)
    return out


def build_icon(kind: str, size: int = METRIC_ICON_SIZE) -> Image.Image:
    """A chalk icon (26 px by default) drawn on a 22-unit grid."""
    side = size * SUPERSAMPLE
    mask = Image.new("L", (side, side), 0)
    d = ImageDraw.Draw(mask)
    u = side / 22.0          # one design unit
    stroke = 2.2 * u

    if kind == "battery":
        # Body, terminal nub, and a chalk bar showing the level.
        _chalk_stroke(d, _rounded_path(2.0 * u, 6.0 * u, 16.6 * u, 16.0 * u, 2.4 * u, 5), stroke)
        _chalk_stroke(d, [(16.8 * u, 9.4 * u), (19.0 * u, 9.4 * u),
                          (19.0 * u, 12.6 * u), (16.8 * u, 12.6 * u)], stroke * 0.9)
        d.polygon([(4.6 * u, 8.8 * u), (10.4 * u, 8.8 * u), (10.4 * u, 13.2 * u), (4.6 * u, 13.2 * u)],
                  fill=255)
    elif kind == "steps":
        # A chalk stick figure mid-stride: the one step icon that still reads at 22 px.
        d.ellipse([9.5 * u, 2.6 * u, 12.5 * u, 5.6 * u], fill=255)
        _chalk_stroke(d, [(11.0 * u, 6.1 * u), (11.0 * u, 12.3 * u)], stroke)
        _chalk_stroke(d, [(10.9 * u, 8.1 * u), (6.7 * u, 10.9 * u)], stroke * 0.95)
        _chalk_stroke(d, [(11.0 * u, 8.3 * u), (15.2 * u, 6.0 * u)], stroke * 0.95)
        _chalk_stroke(d, [(11.0 * u, 12.1 * u), (7.1 * u, 18.9 * u)], stroke)
        _chalk_stroke(d, [(11.0 * u, 12.1 * u), (15.0 * u, 17.4 * u), (15.1 * u, 19.3 * u)], stroke)
    elif kind == "heart":
        # Two lobes and a point, drawn as one continuous chalk line.
        path = [(x * u, y * u) for x, y in [
            (11.0, 19.0), (3.9, 11.4), (2.4, 7.9), (3.7, 4.6), (6.7, 3.4), (9.4, 4.7),
            (11.0, 7.3), (12.6, 4.7), (15.3, 3.4), (18.3, 4.6), (19.6, 7.9), (18.1, 11.4),
            (11.0, 19.0),
        ]]
        _chalk_stroke(d, path, stroke)
    else:
        raise ValueError(kind)

    return _chalkify(mask.resize((size, size), Image.LANCZOS))


# --- preview ---------------------------------------------------------------
def _centre(box, draw, text, fnt, fill=CHALK):
    x, y, w, h = box
    draw.text((x + w / 2, y + h / 2), text, font=fnt, fill=fill, anchor="mm")


def build_preview(background: Image.Image, icons: dict[str, Image.Image]) -> Image.Image:
    canvas = background.copy()
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    _centre(DAY_OF_WEEK_BOX, draw, "THU", load_font("patrick_hand", SIZES["day_of_week"]))
    _centre(MONTH_BOX, draw, "DEC", load_font("patrick_hand", SIZES["month"]))
    _centre(DAY_BOX, draw, "17", load_font("mplus_rounded_bold", SIZES["day"]))

    clock = load_font("mplus_rounded_bold", SIZES["clock"])
    _centre(HOUR_BOX, draw, "12", clock)
    _centre(MINUTE_BOX, draw, "34", clock)
    _centre(SECONDS_BOX, draw, ":45", load_font("mplus_rounded_bold", SIZES["seconds"]),
            fill=(215, 215, 215, 255))

    values = ("88%", "12345", "72")
    for (icon_x, icon_y, value_x, value_y), (kind, value) in zip(
        METRIC_ROWS, zip(("battery", "steps", "heart"), values)
    ):
        layer.alpha_composite(icons[kind], (icon_x, icon_y))
        draw.text((value_x, value_y), value, font=load_font("mplus_rounded_bold", SIZES["metric"]),
                  fill=CHALK, anchor="lm")

    canvas = Image.alpha_composite(canvas, layer)

    # Round the corners off the way the watch renders a circular face.
    mask = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, CANVAS - 1, CANVAS - 1], fill=255)
    canvas.putalpha(mask)
    return canvas


def main() -> None:
    DRAWABLE.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    background = build_background()
    background.convert("RGB").save(DRAWABLE / "bg_chalk_octocat.png")

    icons = {kind: build_icon(kind) for kind in ("battery", "steps", "heart")}
    for kind, icon in icons.items():
        icon.save(DRAWABLE / f"icon_{kind}.png")

    preview = build_preview(background, icons)
    preview.save(DRAWABLE / "preview.png")
    preview.save(DOCS / "preview.png")

    print(f"background    {background.size}")
    for kind, icon in icons.items():
        print(f"icon_{kind:<9} {icon.size}")
    print(f"preview       {preview.size}")


if __name__ == "__main__":
    main()
