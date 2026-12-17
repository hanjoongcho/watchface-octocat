#!/usr/bin/env python3
"""Generate every pixel-art asset for the Octocat watch face, plus the README preview.

Everything is drawn at a native pixel grid and upscaled with NEAREST so no asset ever
lands on the watch with a blurred edge.

    python3 tools/gen_assets.py

Inputs
    art/mascot-source.png                    the coding Octocat artwork
    app/src/main/res/font/silkscreen_*.ttf   the pixel font (SIL OFL 1.1)

Outputs
    app/src/main/res/drawable-nodpi/*.png    mascot, pixel icons, preview
    docs/preview.png                          same preview, for the READMEs

Requires Pillow and OpenCV (cv2).
"""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"
DRAWABLE = RES / "drawable-nodpi"
DOCS = ROOT / "docs"

# --- palette (GitHub dark) -------------------------------------------------
BG = (13, 17, 23, 255)        # #0D1117 canvas
PANEL = (4, 7, 13, 255)       # #04070D card the mascot sits on
BORDER = (48, 54, 61, 255)    # #30363D hairline
PRIMARY = (240, 246, 252, 255)  # #F0F6FC
MUTED = (139, 148, 158, 255)  # #8B949E
GREEN = (63, 185, 80, 255)    # #3FB950
AMBER = (210, 153, 34, 255)   # #D29922
RED = (248, 81, 73, 255)      # #F85149
BLUE = (88, 166, 255, 255)    # #58A6FF

# --- layout shared with watchface.xml (450 x 450 virtual canvas) -----------
DATE_CENTER = (225, 56)
CLOCK_CENTER = (225, 117)
SECONDS_CENTER = (376, 156)
PANEL_RECT = (54, 184, 250, 360)                 # mascot card, left/top/right/bottom
MASCOT_BOX = (68, 188, 168)                      # x, y, side (square, drawn as-is)
ROWS = [  # (icon x, icon y, value left x, value)
    (264, 198, 304, "88%"),
    (264, 262, 304, "12345"),
    (264, 326, 304, "72"),
]


def load_font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(RES / f"font/silkscreen_{weight}.ttf"), size)


# --- mascot ---------------------------------------------------------------
# The source is 1254 px square but was drawn on a coarse grid: one art pixel is ~7.9 px
# wide there, so sampling one value per art pixel recovers exactly what the artist drew.
ART_PIXEL = 7.87
# The backdrop is #010306-ish and the cat's body is only slightly brighter, so the flood
# tolerance has to sit between the two: 9 clears the backdrop but still stops at the body,
# the tentacles and the laptop's near-black screen.
BG_TOLERANCE = 9
MASCOT_SCALE = 2


def build_mascot() -> Image.Image:
    """Cut the flat dark background out, snap to the artwork's own pixel grid, upscale x2."""
    bgr = cv2.imread(str(ROOT / "art/mascot-source.png"), cv2.IMREAD_COLOR)
    h, w = bgr.shape[:2]

    # The artwork sits on a near-black backdrop that touches the border; flood it away from
    # every edge so the mascot keeps a clean transparent silhouette instead of a hard square.
    mask = np.zeros((h + 2, w + 2), np.uint8)
    seeds = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
             (w // 2, 0), (0, h // 2), (w - 1, h // 2), (w // 2, h - 1)]
    tol = (BG_TOLERANCE,) * 3
    for seed in seeds:
        cv2.floodFill(bgr, mask, seed, 0, tol, tol, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
    rgba = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    rgba[mask[1:-1, 1:-1] > 0, 3] = 0

    ys, xs = np.nonzero(rgba[:, :, 3] > 0)
    core = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    # One sample per art pixel. INTER_AREA averages the block instead of point-sampling it,
    # which keeps the original colours without picking up the artwork's soft edges.
    native = round(core.shape[1] / ART_PIXEL)
    small = cv2.resize(core, (native, native), interpolation=cv2.INTER_AREA)
    small[:, :, 3] = np.where(small[:, :, 3] >= 128, 255, 0).astype(np.uint8)

    # The cat's body is a very dark grey on purpose; lift only those pixels so it still reads
    # as a silhouette against the dark panel on an OLED watch.
    px = small.astype(int)
    peak = px[:, :, :3].max(axis=2, keepdims=True)
    lift = np.where(peak < 58, 22, np.where(peak < 90, 8, 0))
    core = np.concatenate(
        [np.clip(px[:, :, :3] + lift, 0, 255), px[:, :, 3:]], axis=2
    ).astype(np.uint8)

    art = Image.fromarray(core, "RGBA")
    return art.resize((art.width * MASCOT_SCALE, art.height * MASCOT_SCALE), Image.NEAREST)


def scaled(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resample an RGBA image with area averaging (PIL's premultiplied filters can blow up)."""
    out = cv2.resize(np.array(image), size, interpolation=cv2.INTER_AREA)
    return Image.fromarray(out, "RGBA")


# --- pixel icons ----------------------------------------------------------
def render_glyph(rows: list[str], colors: dict[str, tuple], scale: int = 2) -> Image.Image:
    width = max(len(r) for r in rows)
    canvas = np.zeros((16, width, 4), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colors:
                canvas[y, x] = colors[ch]
    img = Image.fromarray(canvas, "RGBA")
    return img.resize((width * scale, 16 * scale), Image.NEAREST)


BATTERY_ROWS = [
    "................",
    "................",
    "................",
    ".BBBBBBBBBBB....",
    ".BFFFFFFFFFB....",
    ".BFFFFFFFFFB....",
    ".BFFFFFFFFFBTT..",
    ".BFFFFFFFFFBTT..",
    ".BFFFFFFFFFBTT..",
    ".BFFFFFFFFFB....",
    ".BFFFFFFFFFB....",
    ".BBBBBBBBBBB....",
    "................",
    "................",
    "................",
    "................",
]

FOOT = [
    ".#.#.#.",
    ".......",
    ".#####.",
    "#######",
    "#######",
    "#######",
    ".#####.",
    "..###..",
    "..###..",
]


def _footprint_pair() -> list[str]:
    """Two footprints walking down to the right, each 7x9 inside the 16x16 grid."""
    grid = [["."] * 16 for _ in range(16)]
    for origin_x, origin_y in ((0, 0), (9, 7)):
        for y, row in enumerate(FOOT):
            for x, ch in enumerate(row):
                if ch == "#":
                    grid[origin_y + y][origin_x + x] = "#"
    return ["".join(row) for row in grid]


STEPS_ROWS = _footprint_pair()

HEART_ROWS = [
    "................",
    "................",
    "...##.....##....",
    "..####...####...",
    ".############...",
    ".############...",
    "..##########....",
    "...########.....",
    "....######......",
    ".....####.......",
    "......##........",
    "................",
    "................",
    "................",
    "................",
    "................",
]


def build_icons() -> dict[str, Image.Image]:
    icons = {}
    for name, fill in (
        ("battery_full", GREEN),
        ("battery_mid", AMBER),
        ("battery_low", RED),
    ):
        icons[name] = render_glyph(BATTERY_ROWS, {"B": MUTED, "F": fill, "T": MUTED})
    # Rebuilt as a symmetric heart: Silkscreen-adjacent pixel look, 14 px wide.
    heart = [list(r) for r in HEART_ROWS]
    for y, half in enumerate([0, 0, 2, 3, 6, 6, 5, 4, 3, 2, 1, 0, 0, 0, 0, 0]):
        for x in range(7 - half, 7 + half):
            heart[y][x] = "#"
    icons["heart"] = render_glyph(["".join(r) for r in heart], {"#": RED})
    icons["steps"] = render_glyph(STEPS_ROWS, {"#": BLUE})
    return icons


# --- preview --------------------------------------------------------------
def build_preview(mascot: Image.Image, icons: dict[str, Image.Image]) -> Image.Image:
    canvas = Image.new("RGBA", (450, 450), BG)
    draw = ImageDraw.Draw(canvas)

    draw.text(DATE_CENTER, "THU DEC 17", font=load_font("regular", 26),
              fill=MUTED, anchor="mm")
    draw.text(CLOCK_CENTER, "12:34", font=load_font("bold", 64),
              fill=PRIMARY, anchor="mm")
    draw.text(SECONDS_CENTER, "00", font=load_font("regular", 22),
              fill=GREEN, anchor="mm")

    x0, y0, x1, y1 = PANEL_RECT
    draw.rectangle((x0, y0, x1 - 1, y1 - 1), fill=PANEL, outline=BORDER, width=3)

    # The system scales the drawable to MASCOT_BOX, so shrink it here the same way.
    side = MASCOT_BOX[2]
    canvas.alpha_composite(scaled(mascot, (side, side)), (MASCOT_BOX[0], MASCOT_BOX[1]))

    for (icon_x, icon_y, text_x, value), icon in zip(
        ROWS, (icons["battery_full"], icons["steps"], icons["heart"])
    ):
        canvas.alpha_composite(icon, (icon_x, icon_y))
        draw.text((text_x, icon_y + 16), value, font=load_font("bold", 20),
                  fill=PRIMARY, anchor="lm")

    # Round the corners off the way the watch renders it, and hint the case edge.
    mask = Image.new("L", (450, 450), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 449, 449], fill=255)
    canvas.putalpha(mask)
    ImageDraw.Draw(canvas).ellipse([1, 1, 448, 448], outline=(48, 54, 61, 120), width=2)
    return canvas


def main() -> None:
    DRAWABLE.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    mascot = build_mascot()
    mascot.save(DRAWABLE / "mascot_octocat_coding.png")

    icons = build_icons()
    for name, icon in icons.items():
        icon.save(DRAWABLE / f"{name}.png")

    preview = build_preview(mascot, icons)
    preview.save(DRAWABLE / "preview.png")
    preview.save(DOCS / "preview.png")

    print(f"mascot        {mascot.size}")
    for name, icon in icons.items():
        print(f"{name:13s} {icon.size}")
    print(f"preview       {preview.size}")


if __name__ == "__main__":
    main()
