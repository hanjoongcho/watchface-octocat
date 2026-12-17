#!/usr/bin/env python3
"""Generate the artwork for the Dark Inverted Octocat watch face, plus the README preview.

    python3 tools/gen_assets.py

Inputs
    art/octocat-mark-source.jpg              the shared Octocat mark (512 x 512)
    app/src/main/res/font/mplus_rounded_bold.ttf

Outputs
    app/src/main/res/drawable-nodpi/bg_octocat_dark.png   full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/preview.png           picker preview, 450 x 450
    docs/preview.png                                      same preview, for the READMEs

The watch face is the GitHub mark turned inside out: the canvas is pure #000000, the Octocat
silhouette is filled with #0D1117 and traced with a 2.5 px #D2DCE6 hairline, and the clock sits
inside the head. On an OLED the black field switches off completely and only the hairline and the
figures are lit.

The silhouette is traced from the JPEG: the white cat inside the black ring is thresholded out,
its bottom edge is cut straight (the artwork runs the body off the crop), the outline is smoothed
along its own tangent so the 1 px stair-steps of the raster disappear, and the whole drawing is
rendered at 4x and averaged down, which is what gives the hairline its clean anti-aliasing.

The preview is drawn from the layout constants below, which hold the same numbers as
app/src/main/res/raw/watchface.xml, so the picture in the READMEs is what the watch shows.

Requires Pillow, numpy and OpenCV (the contour tracing).
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"
DRAWABLE = RES / "drawable-nodpi"
DOCS = ROOT / "docs"
FONT_DIR = RES / "font"
SOURCE = ROOT / "art/octocat-mark-source.jpg"

CANVAS = 450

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

# --- silhouette rendering --------------------------------------------------
SUPERSAMPLE = 4                # draw at 1800 x 1800, average down to 450 x 450
OUTLINE_PX = 2.5               # hairline width on the 450 canvas
CONTOUR_SIGMA = 3.0            # smoothing along the contour, in source pixels (512 square)

# --- layout, mirrored in app/src/main/res/raw/watchface.xml -----------------
# Every text box is exactly one line tall (font ascent + descent) and centred on the point where
# the figure belongs, so the glyphs land in the same place whether the renderer centres the line
# in its box or aligns the box's top: the two readings coincide.
DATE_BOX = (125, 146, 200, 33)         # THU DEC 17, 23 px, centre (225, 162.5)
TIME_BOX = (75, 172, 300, 121)         # 12:34,      86 px, centre (225, 232.5)
BATTERY_BOX = (165, 326, 120, 32)      # 88%,        22 px, centre (225, 342)
STEPS_BOX = (165, 360, 120, 32)        # 12345,      22 px, centre (225, 376)

SIZES = {
    "date": 23,
    "time": 86,
    "battery": 22,
    "steps": 22,
}

# What the preview shows. The clock reads 12:34 so the picker image matches PREVIEW_TIME.
PREVIEW_TEXT = {
    "date": "THU DEC 17",
    "time": "12:34",
    "battery": "88%",
    "steps": "12345",
}


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / "mplus_rounded_bold.ttf"), size)


# --- silhouette ------------------------------------------------------------
def _smooth_closed(points: np.ndarray, sigma: float) -> np.ndarray:
    """Low-pass a closed contour along its own tangent, wrapping around the seam.

    Smoothing along the path — not across it — irons out the one-pixel stair-steps a thresholded
    raster edge is made of while leaving the shape where it was. Corners come out slightly rounded,
    which is how the mark is drawn anyway.
    """
    radius = int(3 * sigma)
    if radius < 1:
        return points.astype(np.float64)
    offsets = np.arange(-radius, radius + 1)
    kernel = np.exp(-0.5 * (offsets / sigma) ** 2)
    kernel /= kernel.sum()

    count = len(points)
    out = np.empty((count, 2), dtype=np.float64)
    for axis in range(2):
        column = points[:, axis].astype(np.float64)
        wrapped = np.concatenate([column[-radius:], column, column[:radius]])
        out[:, axis] = np.convolve(wrapped, kernel, mode="same")[radius:radius + count]
    return out


def _silhouette_mask() -> np.ndarray:
    """The white Octocat inside the black ring, cut straight where the body leaves the crop."""
    gray = np.asarray(Image.open(SOURCE).convert("L"))
    white = gray > 128

    # The body runs off the bottom of the artwork into the white margin around the ring; cutting
    # at the last row that is not a solid white band leaves the body with a straight bottom edge.
    rows = white.mean(axis=1)
    last = len(rows) - 1
    while last > 0 and rows[last] > 0.99:
        last -= 1
    white[max(last - 1, 1):, :] = False

    _, labels = cv2.connectedComponents(white.astype(np.uint8), connectivity=8)
    middle = labels[labels.shape[0] // 2, labels.shape[1] // 2]
    return (labels == middle).astype(np.uint8)


def build_background() -> Image.Image:
    """Black canvas, slate cat, silver hairline — drawn big and averaged down for the anti-aliasing."""
    mask = _silhouette_mask()
    scale = CANVAS / mask.shape[1]

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    side = CANVAS * SUPERSAMPLE
    canvas = Image.new("RGB", (side, side), BLACK)
    draw = ImageDraw.Draw(canvas)

    for contour in contours:
        if cv2.contourArea(contour) < 100:
            continue
        points = _smooth_closed(contour[:, 0, :], CONTOUR_SIGMA)
        path = [(float(x) * scale * SUPERSAMPLE, float(y) * scale * SUPERSAMPLE) for x, y in points]
        draw.polygon(path, fill=FILL)
        # The stroke straddles the edge: half of it sits inside the fill, half on the black.
        draw.line(path + [path[0]], fill=OUTLINE,
                  width=int(round(OUTLINE_PX * SUPERSAMPLE)), joint="curve")

    return canvas.resize((CANVAS, CANVAS), Image.BOX)


# --- preview ---------------------------------------------------------------
def build_preview(background: Image.Image) -> Image.Image:
    canvas = background.copy()
    draw = ImageDraw.Draw(canvas)

    def line(box, key, ink):
        x, y, width, height = box
        draw.text((x + width / 2, y + height / 2), PREVIEW_TEXT[key],
                  font=load_font(SIZES[key]), fill=ink, anchor="mm")

    line(DATE_BOX, "date", DATE_INK)
    line(TIME_BOX, "time", TIME_INK)
    line(BATTERY_BOX, "battery", BATTERY_INK)
    line(STEPS_BOX, "steps", STEPS_INK)
    return canvas


def main() -> None:
    DRAWABLE.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    background = build_background()
    background.save(DRAWABLE / "bg_octocat_dark.png")

    preview = build_preview(background)
    preview.save(DRAWABLE / "preview.png")
    preview.save(DOCS / "preview.png")

    print(f"bg_octocat_dark {background.size}")
    print(f"preview          {preview.size}")


if __name__ == "__main__":
    main()
