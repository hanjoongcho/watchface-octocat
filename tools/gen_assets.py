#!/usr/bin/env python3
"""Generate the artwork for the centered Octocat Dark watch face, plus the README preview.

    python3 tools/gen_assets.py

Inputs
    art/octocat-mark-source.jpg              the shared Octocat mark (512 x 512)
    app/src/main/res/font/mplus_rounded_bold.ttf

Outputs
    app/src/main/res/drawable-nodpi/bg_octocat_dark.png   full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/icon_battery.png      18 x 18 battery line icon (#D2DCE6)
    app/src/main/res/drawable-nodpi/icon_steps.png        18 x 18 steps icon (#9EAAB9)
    app/src/main/res/drawable-nodpi/icon_heart.png        18 x 18 heart icon (#F87171)
    app/src/main/res/drawable-nodpi/preview.png           picker preview, 450 x 450
    docs/preview.png                                      same preview, for the READMEs

The watch face is the GitHub mark turned inside out: the canvas is pure #000000, the Octocat
silhouette is filled with #0D1117 and traced with a 2.5 px #D2DCE6 hairline, and the clock sits
inside the head. On an OLED the black field switches off completely and only the hairline and the
figures are lit.

The silhouette is traced from the JPEG: the white cat inside the black ring is thresholded out,
the body that runs off the bottom of the crop is clipped by the ring's own circle, the edge is
smoothed (bicubic upscale, light Gaussian blur, threshold), and the whole drawing is rendered at
4x and averaged down, which is what gives the hairline its clean anti-aliasing.

The composition is centered on the vertical axis (x = 225): the mark is enlarged 1.10x around
that axis and lifted 36 px (dy = -36) so the ears and tail stay inside the round bezel, with the
date, clock and the three metric rows (battery, steps, heart rate) on the same center line.

The preview is drawn from the layout constants below, which hold the same numbers as
app/src/main/res/raw/watchface.xml, so the picture in the READMEs is what the watch shows.

Requires Pillow and numpy.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"
DRAWABLE = RES / "drawable-nodpi"
DOCS = ROOT / "docs"
FONT_DIR = RES / "font"
SOURCE = ROOT / "art/octocat-mark-source.jpg"

CANVAS = 450
CENTER_X = 225

# --- palette ---------------------------------------------------------------
# Pure black outside, a barely-there slate inside the cat, and one silver hairline. The dim greys
# used in always-on display live in watchface.xml, next to the AMBIENT twins they belong to.
BLACK = (0, 0, 0)
FILL = (13, 17, 23)            # #0D1117, GitHub's own dark canvas
OUTLINE = (210, 220, 230)      # #D2DCE6
DATE_INK = (158, 170, 185)     # #9EAAB9
TIME_INK = (255, 255, 255)
BATTERY_INK = (255, 255, 255)
STEPS_INK = (158, 170, 185)    # #9EAAB9
HEART_INK = (158, 170, 185)    # #9EAAB9
HEART_ICON_INK = (248, 113, 113)  # #F87171 soft coral

# --- silhouette rendering --------------------------------------------------
SUPERSAMPLE = 4                # draw at 1800 x 1800, average down to 450 x 450
MARK_SCALE = 1.10              # 1.10x around the center, ears and tail inside the bezel
MARK_SHIFT_Y = -36             # lifted 36 px; zero horizontal shift (x = 225 is fixed)
SILHOUETTE_BLUR = 2.5          # Gaussian blur radius on the 4x mask, before the threshold
OUTLINE_DILATE = 21            # MaxFilter size on the 4x mask: 20/4 = 2.5 px hairline outside

# --- layout, mirrored in app/src/main/res/raw/watchface.xml -----------------
# Every text box is exactly one line tall (font ascent + descent) and centred on the point where
# the figure belongs, so the glyphs land in the same place whether the renderer centres the line
# in its box or aligns the box's top: the two readings coincide.
DATE_BOX = (75, 122, 300, 36)          # THU DEC 17, 25 px, centre (225, 140)
TIME_BOX = (75, 148, 300, 134)         # 12:34,      94 px, centre (225, 215)
# Neck rows: icon centered on x = 192, value left-aligned at x = 207.
ICON_SIZE = 18
ICON_CENTER_X = 192
VALUE_X = 207
VALUE_WIDTH = 120
ROW_HEIGHT = 30                        # 21 px font: ascent 23 + descent 7 = 30
BATTERY_ROW_Y = 326
STEPS_ROW_Y = 358
HEART_ROW_Y = 390
BATTERY_BOX = (VALUE_X, BATTERY_ROW_Y - ROW_HEIGHT // 2, VALUE_WIDTH, ROW_HEIGHT)
STEPS_BOX = (VALUE_X, STEPS_ROW_Y - ROW_HEIGHT // 2, VALUE_WIDTH, ROW_HEIGHT)
HEART_BOX = (VALUE_X, HEART_ROW_Y - ROW_HEIGHT // 2, VALUE_WIDTH, ROW_HEIGHT)
ICON_BATTERY_BOX = (ICON_CENTER_X - ICON_SIZE // 2, BATTERY_ROW_Y - ICON_SIZE // 2,
                    ICON_SIZE, ICON_SIZE)
ICON_STEPS_BOX = (ICON_CENTER_X - ICON_SIZE // 2, STEPS_ROW_Y - ICON_SIZE // 2,
                  ICON_SIZE, ICON_SIZE)
ICON_HEART_BOX = (ICON_CENTER_X - ICON_SIZE // 2, HEART_ROW_Y - ICON_SIZE // 2,
                  ICON_SIZE, ICON_SIZE)

SIZES = {
    "date": 25,
    "time": 94,
    "battery": 21,
    "steps": 21,
    "heart": 21,
}

# What the preview shows. The clock reads 12:34 so the picker image matches PREVIEW_TIME.
PREVIEW_TEXT = {
    "date": "THU DEC 17",
    "time": "12:34",
    "battery": "64%",
    "steps": "4662",
    "heart": "72",
}


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / "mplus_rounded_bold.ttf"), size)


# --- silhouette ------------------------------------------------------------
def _silhouette_mask() -> np.ndarray:
    """The white Octocat inside the black ring, clipped to the ring's own circle.

    The body runs off the bottom of the artwork into the white margin around the ring; the
    circle mask (radius 240 around the 512 x 512 centre) keeps the cat inside the ring so the
    body ends on a gentle arc instead of picking up the white margin.
    """
    gray = np.asarray(Image.open(SOURCE).convert("L"))
    yy, xx = np.ogrid[:gray.shape[0], :gray.shape[1]]
    in_circle = (xx - 256) ** 2 + (yy - 256) ** 2 <= 240 ** 2
    return ((gray > 128) & in_circle).astype(np.uint8) * 255


def build_background() -> Image.Image:
    """Black canvas, slate cat, silver hairline — drawn big and averaged down for the anti-aliasing."""
    mask = _silhouette_mask()
    side = CANVAS * SUPERSAMPLE

    scaled_side = int(round(side * MARK_SCALE))
    resized = Image.fromarray(mask).resize((scaled_side, scaled_side), Image.Resampling.BICUBIC)
    resized = resized.filter(ImageFilter.GaussianBlur(SILHOUETTE_BLUR))
    resized = resized.point(lambda p: 255 if p > 127 else 0)

    silhouette = Image.new("L", (side, side), 0)
    offset_x = side // 2 - scaled_side // 2          # horizontal center fixed at x = 225
    offset_y = side // 2 - scaled_side // 2 + MARK_SHIFT_Y * SUPERSAMPLE
    silhouette.paste(resized, (offset_x, offset_y))

    # The hairline sits just outside the fill (2.5 px at 450 x 450 -> 10 px at 4x, 21 px kernel).
    dilated = silhouette.filter(ImageFilter.MaxFilter(OUTLINE_DILATE))
    outline = Image.composite(Image.new("L", (side, side), 255),
                              Image.new("L", (side, side), 0), dilated)
    outline = Image.composite(outline, Image.new("L", (side, side), 0),
                              Image.eval(silhouette, lambda p: 255 - p))

    canvas = Image.new("RGB", (side, side), BLACK)
    canvas.paste(Image.new("RGB", (side, side), FILL), (0, 0), silhouette)
    canvas.paste(Image.new("RGB", (side, side), OUTLINE), (0, 0), outline)
    return canvas.resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)


# --- metric icons ----------------------------------------------------------
def _draw_icon(kind: str, color: tuple[int, int, int]) -> Image.Image:
    """A crisp 18 x 18 icon drawn at 4x and averaged down, transparent outside the strokes."""
    side = ICON_SIZE * SUPERSAMPLE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    ink = (*color, 255)

    def box(left: float, top: float, right: float, bottom: float) -> list[int]:
        return [int(round(left * SUPERSAMPLE)), int(round(top * SUPERSAMPLE)),
                int(round(right * SUPERSAMPLE)), int(round(bottom * SUPERSAMPLE))]

    if kind == "battery":
        # Rounded cell with a terminal nub and a half-filled bar; center (9, 9).
        draw.rounded_rectangle(box(2, 4, 14, 14), radius=2 * SUPERSAMPLE,
                               outline=ink, width=2 * SUPERSAMPLE)
        draw.rectangle(box(14, 7, 16, 11), fill=ink)
        draw.rectangle(box(5, 7, 10, 11), fill=ink)
    elif kind == "steps":
        # Two little shoe prints stepping down to the right.
        draw.ellipse(box(3, 3, 8, 10), fill=ink)
        draw.ellipse(box(10, 7, 15, 14), fill=ink)
    elif kind == "heart":
        draw.ellipse(box(3, 4, 9, 10), fill=ink)
        draw.ellipse(box(9, 4, 15, 10), fill=ink)
        draw.polygon([tuple(v * SUPERSAMPLE for v in point)
                      for point in ((3, 8), (15, 8), (9, 15))], fill=ink)
    else:
        raise ValueError(f"unknown icon: {kind}")

    return image.resize((ICON_SIZE, ICON_SIZE), Image.Resampling.LANCZOS)


def build_icons() -> dict[str, Image.Image]:
    return {
        "icon_battery": _draw_icon("battery", OUTLINE),
        "icon_steps": _draw_icon("steps", STEPS_INK),
        "icon_heart": _draw_icon("heart", HEART_ICON_INK),
    }


# --- preview ---------------------------------------------------------------
def build_preview(background: Image.Image, icons: dict[str, Image.Image]) -> Image.Image:
    canvas = background.copy().convert("RGBA")

    def line(box, key, ink):
        x, y, width, height = box
        ImageDraw.Draw(canvas).text((x + width / 2, y + height / 2), PREVIEW_TEXT[key],
                                    font=load_font(SIZES[key]), fill=ink, anchor="mm")

    line(DATE_BOX, "date", DATE_INK)
    line(TIME_BOX, "time", TIME_INK)

    # Neck rows: icon centered on x = 192, value left-aligned at x = 207, line centered on the row.
    rows = (
        (BATTERY_BOX, "battery", BATTERY_INK, ICON_BATTERY_BOX, "icon_battery"),
        (STEPS_BOX, "steps", STEPS_INK, ICON_STEPS_BOX, "icon_steps"),
        (HEART_BOX, "heart", HEART_INK, ICON_HEART_BOX, "icon_heart"),
    )
    draw = ImageDraw.Draw(canvas)
    for box, key, ink, icon_box, icon_name in rows:
        icon_x, icon_y, _, _ = icon_box
        canvas.alpha_composite(icons[icon_name], (icon_x, icon_y))
        draw.text((box[0], box[1] + box[3] / 2), PREVIEW_TEXT[key],
                  font=load_font(SIZES[key]), fill=ink, anchor="lm")

    return canvas.convert("RGB")


def main() -> None:
    DRAWABLE.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    background = build_background()
    background.save(DRAWABLE / "bg_octocat_dark.png")

    icons = build_icons()
    for name, icon in icons.items():
        icon.save(DRAWABLE / f"{name}.png")

    preview = build_preview(background, icons)
    preview.save(DRAWABLE / "preview.png")
    preview.save(DOCS / "preview.png")

    print(f"bg_octocat_dark {background.size}")
    for name, icon in icons.items():
        print(f"{name:12s} {icon.size}")
    print(f"preview          {preview.size}")


if __name__ == "__main__":
    main()
