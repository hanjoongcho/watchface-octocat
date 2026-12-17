#!/usr/bin/env python3
"""Generate the artwork for both Octocat watch face styles, plus the README previews.

    python3 tools/gen_assets.py

Inputs
    art/octocat-mark-source.jpg              the shared Octocat mark (512 x 512)
    art/octocat-dev-source.png               the GitHub Dev artwork (450 x 450)
    app/src/main/res/font/mplus_rounded_bold.ttf

Outputs
    app/src/main/res/drawable-nodpi/bg_octocat_dark.png   style 1, full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/bg_octocat_dev.png    style 2, full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/icon_heart.png        28 x 28 heart icon (#F87171)
    app/src/main/res/drawable-nodpi/icon_steps.png        32 x 32 footsteps icon (#D2DCE6 / #FFFFFF)
    app/src/main/res/drawable-nodpi/icon_weather.png      48 x 48 sun behind a cloud, toned down
    app/src/main/res/drawable-nodpi/icon_bell.png         16 x 16 notification bell (#DCE3EC)
    app/src/main/res/drawable-nodpi/preview.png           picker preview of style 1, 450 x 450
    docs/preview.png                                      same preview, for the READMEs
    docs/preview-dev.png                                  style 2 preview, for the READMEs

The watch face is the GitHub mark turned inside out: the canvas is pure #000000, the Octocat
silhouette is filled with #0D1117 and traced with a 2.5 px #D2DCE6 hairline, and the clock sits
inside the head. On an OLED the black field switches off completely and only the hairline and the
figures are lit.

The silhouette is traced from the JPEG: the white cat inside the black ring is thresholded out,
the body that runs off the bottom of the crop is clipped by the ring's own circle, the edge is
smoothed (bicubic upscale, light Gaussian blur, threshold), and the whole drawing is rendered at
4x and averaged down, which is what gives the hairline its clean anti-aliasing.

The composition is centered on the vertical axis (x = 225). On the body it carries the date, the
clock and a live battery gauge with its percentage stacked under it; on the round bezel, outside
the cat, it curves the heart rate up the top-left edge and today's steps down the bottom-right
one. Those two figures follow the rim at RADIUS = 202, with their icons on the same ring, rotated
to sit on the curve the way the digits beside them do.

The preview is drawn from the layout constants below, which hold the same numbers as
app/src/main/res/raw/watchface.xml, so the picture in the READMEs is what the watch shows.

Requires Pillow and numpy.
"""

from __future__ import annotations

import math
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
CENTER_Y = 225

# --- palette ---------------------------------------------------------------
# Pure black outside, a barely-there slate inside the cat, and one silver hairline. The dim greys
# used in always-on display live in watchface.xml, next to the AMBIENT twins they belong to.
BLACK = (0, 0, 0)
FILL = (13, 17, 23)            # #0D1117, GitHub's own dark canvas
OUTLINE = (210, 220, 230)      # #D2DCE6
DATE_INK = (158, 170, 185)     # #9EAAB9
TIME_INK = (255, 255, 255)
BATTERY_INK = (255, 255, 255)
BEZEL_INK = (158, 170, 185)    # #9EAAB9, the curved heart rate and steps
STEPS_LIGHT = (255, 255, 255)
STEPS_DARK = (210, 220, 230)   # #D2DCE6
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
DATE_BOX = (75, 122, 300, 36)          # 12.17 (THU), 25 px, centre (225, 140)
TIME_BOX = (75, 148, 300, 134)         # 12:34,      94 px, centre (225, 215)

# Battery: a vector gauge (PartDraw) on the body, centred on (225, 336), with the percentage
# stacked 36 px under it. The gauge PartDraw covers the canvas and the shapes carry the absolute
# coordinates, so the picture does not depend on how a renderer offsets a part's own origin.
GAUGE_BOX = (0, 0, 450, 450)
GAUGE_CENTER = (225, 336)
GAUGE_BODY = (205, 324, 34, 24)        # rounded cell, 2 px stroke, corner radius 5
GAUGE_BODY_RADIUS = 5
GAUGE_NUB = (241, 331, 4, 10)          # right-hand terminal, corner radius 1
GAUGE_NUB_RADIUS = 1
GAUGE_FILL = (209, 328, 26, 16)        # inner bar: x, y, width at 100 %, height; radius 2
GAUGE_FILL_RADIUS = 2
GAUGE_FILL_MIN = 2                     # the bar never disappears, so the gauge still reads empty
BATTERY_ROW_Y = 372
BATTERY_BOX = (150, BATTERY_ROW_Y - 20, 150, 40)   # 64%, 28 px, centred on (225, 372)

# Bezel ring: the heart rate up the top-left edge, the steps down the bottom-right one. Angles
# are degrees clockwise from 12 o'clock, the way TextCircular reads them. The arcs stop short of
# 310 and 160 degrees because the ears are there: the mark is 1.10x and its outline reaches
# r = 200 around 315 degrees, which would sit on top of the digits.
RING_RADIUS = 202
RING_BOX = (CENTER_X - RING_RADIUS, CENTER_Y - RING_RADIUS, 2 * RING_RADIUS, 2 * RING_RADIUS)
CIRCULAR_PART_BOX = (0, 0, 450, 450)   # the PartText wrapper; TextCircular places the glyphs
HEART_ARC = (289, 310)                 # startAngle, endAngle, CLOCKWISE (reads upward)
STEPS_ARC = (145, 110)                 # startAngle, endAngle, COUNTER_CLOCKWISE (reads upward)
HEART_ICON_ANGLE = 284.0               # the heart sits at the start of its arc, on the same ring
STEPS_ICON_ANGLE = 152.0
# How far each icon is turned on the ring, in degrees clockwise (the PartImage angle). A CLOCKWISE
# value has its top facing out; a COUNTER_CLOCKWISE one faces in, the way its digits do.
HEART_ICON_TURN = HEART_ICON_ANGLE % 360                  # 280
STEPS_ICON_TURN = (STEPS_ICON_ANGLE + 180) % 360          # 332
HEART_ICON_SIZE = 28
STEPS_ICON_SIZE = 32

SIZES = {
    "date": 25,
    "time": 94,
    "battery": 28,
    "bezel": 24,
}

# What the preview shows. The clock reads 12:34 so the picker image matches PREVIEW_TIME.
PREVIEW_TEXT = {
    "date": "12.17 (THU)",
    "time": "12:34",
    "battery": "64%",
    "steps": "4662",
    "heart": "72",
}
PREVIEW_PERCENT = 64


# --- style 2: GitHub Dev ----------------------------------------------------
# A developer dashboard on the wrist: the coding Octocat sits in the corner of the artwork, and the
# face layers a terminal-flavoured read-out over it. 0.2.2 pulls the whole palette down one notch
# so nothing glares on an AMOLED: no pure #FFFFFF anywhere (the words and figures are #DCE3EC), the
# neon oranges and greens are now GitHub sage (#4EA86E for the colon, the rule and the bar, #5EC27E
# for the terminal, #3F8E5D for its hairline border), the labels and the date are #8A96A6, and the
# quietest lines #6E7B8B. The artwork is desaturated and dimmed by the same one notch, so the
# contribution graph and the 3D Octocat sit under the read-out instead of shouting over it. The
# boxes below hold the same numbers as the ListOption id="dev" block in
# app/src/main/res/raw/watchface.xml.
DEV_BG = "bg_octocat_dev"
DEV_SOURCE = ROOT / "art/octocat-dev-source.png"

# How far the artwork and the weather icon are pulled back. One factor for both keeps the sun's
# yellow and the graph's green in the same family as the sage in the read-out.
DEV_ART_SATURATION = 0.85
DEV_ART_BRIGHTNESS = 0.92

DEV_TEXT = (220, 227, 236)           # #DCE3EC, every figure and word (was #FFFFFF)
DEV_TEXT_SECOND = (138, 150, 166)    # #8A96A6, labels, the date, the weather condition
DEV_TEXT_TERTIARY = (110, 123, 139)  # #6E7B8B, the high/low and the empty-weather copy
DEV_SAGE = (78, 168, 110)            # #4EA86E, the colon, the rule, the bottom bar
DEV_SAGE_LIGHT = (94, 194, 126)      # #5EC27E, the terminal prompt and its cursor
DEV_SAGE_DEEP = (63, 142, 93)        # #3F8E5D, the terminal's hairline border
DEV_BLUE = (122, 162, 247)           # #7AA2F7, the snippet's `val` line
DEV_PURPLE = (176, 132, 235)         # #B084EB, the commit call
DEV_CODE_INK = (200, 211, 224)       # #C8D3E0, the snippet's plain lines
DEV_SILVER = (200, 211, 224)         # #C8D3E0, the battery cell (was #D2DCE6)
DEV_PANEL = (10, 16, 24)             # the pill fill, dark enough to sit on the artwork
DEV_PANEL_EDGE = (31, 41, 55)        # #1F2937

DEV_GAUGE_BOX = (0, 0, 450, 450)             # the PartDraw spans the canvas
# 0.2.1 spent the freed header row on a 44 x 30 gauge and a 30 px temperature. 0.2.2 hands the row
# back: the battery is now a small token in the upper-left arc (a 30 x 18 cell, the charge at
# 20 px, BATTERY at 10 px), while the weather grew into the upper-right one (a 48 px icon, the
# temperature at 38 px, the condition at 17 and the high/low at 14). The weather also moved left,
# out of the far corner: the battery is only glanced at, so the block that a wrist is asked for
# sits in the open space between the cell and the right bezel instead of hugging the rim.
DEV_BATTERY_BODY = (82, 60, 30, 18)
DEV_BATTERY_RADIUS = 4
DEV_BATTERY_NUB = (112, 65, 4, 8)
DEV_BATTERY_FILL = (86, 64, 22, 10)
DEV_BATTERY_BOX = (122, 54, 60, 30)          # "82%", 20 px, ink from x = 122 (cell centre y 69)
DEV_BATTERY_LABEL_BOX = (82, 81, 80, 17)     # "BATTERY", 10 px, under the cell
# Nothing but the artwork may start above this line: the header row belongs to the battery and
# the weather now, and check_watchface.py keeps it that way. The line is the top of the temperature
# box, whose 38 px line reaches higher than the other boxes even though its glyphs do not.
DEV_TOP_ROW_Y = 43
DEV_WEATHER_ICON_BOX = (212, 46, 48, 48)     # 50 px clear of the BATTERY label, 39 px off the rim
DEV_WEATHER_TEMP_BOX = (268, 43, 74, 54)     # "21C", 38 px, ink 55-85, level with the icon's middle
DEV_WEATHER_COND_BOX = (268, 96, 100, 25)    # "Clear", 17 px
DEV_WEATHER_RANGE_BOX = (268, 121, 100, 21)  # "24 / 16", 14 px
DEV_DATE_BOX = (58, 116, 200, 36)            # "12.17 (THU)", 24 px, centre y 134
DEV_RULE = (58, 156, 201, 156)               # the sage underline, as long as the date's ink
DEV_CLOCK_HOUR_BOX = (54, 162, 74, 82)       # right-aligned "10", ink 58-128
DEV_CLOCK_COLON_BOX = (128, 162, 26, 82)     # the sage ":", centred on x = 141
DEV_CLOCK_MINUTE_BOX = (154, 162, 78, 82)    # left-aligned "09", ink 154-224
# Steps and heart rate keep the icons style 1 uses, one step to the left of each number and level
# with it (centre y = 260). The row ends at y = 275, above the artwork's "1,248 contributions"
# caption (y ~ 288-302), so the two never touch. At 21 px the figures no longer compete with the
# clock, and the footprints at 24 are the smallest size that still reads as a stride.
DEV_STEPS_ICON_BOX = (28, 248, 24, 24)       # icon_steps at 24 x 24, upright, centre y 260
DEV_STEPS_BOX = (58, 244, 100, 32)           # "4,662", 21 px
DEV_HEART_ICON_BOX = (132, 250, 20, 20)      # icon_heart at 20 x 20, upright, centre y 260
DEV_HEART_BOX = (158, 244, 60, 32)           # "72", 21 px
DEV_CODE_X = 250                             # 26 px clear of the minute's ink, not 7
DEV_CODE_Y = 158
DEV_CODE_STEP = 15
DEV_CODE_BOX = (DEV_CODE_X, DEV_CODE_Y, 150, 18)
DEV_CODE_LINES = (
    "fun main() {",
    "  val octocat = GitHub",
    "  octocat.commit(today)",
    "  return openSource",
    "}",
)
# One ink per line, in the order a Kotlin highlighter would use them: plain, the declaration in
# blue, the call in purple, the return in sage, and the closing brace plain again.
DEV_CODE_INKS = (DEV_CODE_INK, DEV_BLUE, DEV_PURPLE, DEV_SAGE_LIGHT, DEV_CODE_INK)
DEV_CODE_LINE_BOXES = tuple((DEV_CODE_X, DEV_CODE_Y + index * DEV_CODE_STEP, 150, 18)
                            for index in range(len(DEV_CODE_LINES)))
# The bottom row, sized to its content and centred on the canvas: the two pills together run from
# x = 100 to x = 344, which at y = 380 (r = 195 from the centre) is still 24 px inside the bezel.
DEV_NOTIFY_PILL = (100, 346, 100, 34)
DEV_BELL_BOX = (110, 355, 16, 16)
DEV_NOTIFY_COUNT_BOX = (130, 350, 20, 24)    # "3", 15 px
DEV_NOTIFY_LABEL_BOX = (148, 355, 60, 16)    # "Alerts", 11 px
DEV_TERMINAL_PILL = (208, 346, 136, 34)
DEV_TERMINAL_BOX = (220, 350, 110, 21)       # "~ $ git commit", 14 px
DEV_CURSOR = (321, 351, 8, 18)
DEV_BAR = (176, 392, 98, 4)
DEV_PILL_RADIUS = 17
DEV_TERMINAL_RADIUS = 8

DEV_SIZES = {
    "battery": 20,
    "label": 10,
    "weather_temp": 38,
    "weather_cond": 17,
    "weather_range": 14,
    "date": 24,
    "clock": 54,
    "steps": 21,
    "alert": 15,
    "terminal": 14,
    "code": 11,
}

# How each part aligns inside its box — the `align` attribute of its Text in watchface.xml, which
# is what decides whether the preview draws the line from the box's left edge, its middle or its
# right edge. The clock is the reason this matters: the hour hangs off the right of its box, the
# minute off the left of the next, so the green colon between them stays where it belongs.
DEV_ALIGN = {
    "dev_battery": "START",
    "dev_battery_label": "START",
    "dev_weather_temp": "START",
    "dev_weather_condition": "START",
    "dev_weather_range": "START",
    "dev_weather_none": "START",
    "dev_weather_note": "START",
    "dev_date": "START",
    "dev_date_ambient": "START",
    "dev_clock_colon": "CENTER",
    "dev_clock_colon_ambient": "CENTER",
    "dev_steps": "START",
    "dev_heart": "START",
    "dev_code_1": "START",
    "dev_code_2": "START",
    "dev_code_3": "START",
    "dev_code_4": "START",
    "dev_code_5": "START",
    "dev_alerts_count": "START",
    "dev_alerts_label": "START",
    "dev_terminal_text": "START",
}
DEV_CLOCK_ALIGN = ("END", "START")   # the hour's box, the minute's box

ANCHORS = {"START": "lm", "CENTER": "mm", "END": "rm"}

# What the style 2 preview shows. The clock reads 10:09 as in the design the style was drawn from.
DEV_PREVIEW = {
    "date": "12.17 (THU)",
    "hour": "10",
    "minute": "09",
    "battery": "82%",
    "steps": "4,662",
    "heart": "72",
    "temperature": "21C",
    "condition": "Clear",
    "range": "24 / 16",
    "alerts": "3",
    "terminal": "~ $ git commit",
}
DEV_PREVIEW_PERCENT = 82


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / "mplus_rounded_bold.ttf"), size)


def one_line_height(size: int) -> int:
    ascent, descent = load_font(size).getmetrics()
    return ascent + descent


def ring_point(angle: float, radius: float = RING_RADIUS) -> tuple[float, float]:
    """A point on the bezel ring: angle in degrees clockwise from 12 o'clock."""
    radians = math.radians(angle)
    return CENTER_X + radius * math.sin(radians), CENTER_Y - radius * math.cos(radians)


def icon_box(angle: float, size: int) -> tuple[int, int, int, int]:
    """The PartImage box for an icon centered on the ring at `angle`."""
    x, y = ring_point(angle)
    return (int(round(x - size / 2)), int(round(y - size / 2)), size, size)


HEART_ICON_BOX = icon_box(HEART_ICON_ANGLE, HEART_ICON_SIZE)
STEPS_ICON_BOX = icon_box(STEPS_ICON_ANGLE, STEPS_ICON_SIZE)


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


# --- bezel icons -----------------------------------------------------------
def _draw_heart(size: int, color: tuple[int, int, int]) -> Image.Image:
    """A solid heart, drawn at 4x and averaged down; the ink stays inside a ~0.5 x size radius."""
    side = size * SUPERSAMPLE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    ink = (*color, 255)
    unit = side / size

    def box(left: float, top: float, right: float, bottom: float) -> list[float]:
        return [left * unit, top * unit, right * unit, bottom * unit]

    # Two lobes and a point: at 28 px the shape needs to be as wide as the cell to read.
    draw.ellipse(box(3.2, 6.4, size / 2 + 0.4, size / 2 + 3.0), fill=ink)
    draw.ellipse(box(size / 2 - 0.4, 6.4, size - 3.2, size / 2 + 3.0), fill=ink)
    draw.polygon([(3.6 * unit, size * 0.44 * unit), (size * 0.964 * unit, size * 0.44 * unit),
                  (size / 2 * unit, size * 0.93 * unit)], fill=ink)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def _draw_steps(size: int) -> Image.Image:
    """Two bold footprints mid-stride, drawn at 4x and averaged down.

    Each print is a long oval sole and a short round heel with a 2 px gap between them — white
    sole, silver heel on both feet — so the shapes say "footprints" at 32 x 32 on a watch instead
    of dissolving into the four soft blobs a smaller pair did. Each print is splayed 14 degrees
    outward about its own centre, which is what makes the two of them read as a stride rather
    than as a column of dots. The ink stays inside a circle of about 0.5 x size, so the corners
    of the PNG never clip against the round bezel.
    """
    side = size * SUPERSAMPLE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))

    def footprint(center, sole, heel, splay):
        layer = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        def shape(box, radius, color):
            """A lozenge for the sole, a round pad for the heel: at 32 px a plain oval reads as a
            dot, while the straight-sided sole keeps the shape of a footprint."""
            draw.rounded_rectangle([value * SUPERSAMPLE for value in box[:4]],
                                   radius=radius * SUPERSAMPLE, fill=(*color, 255))

        shape(sole, sole[4], STEPS_LIGHT)
        shape(heel, heel[4], STEPS_DARK)
        return layer.rotate(splay, resample=Image.Resampling.BICUBIC,
                            center=(center[0] * SUPERSAMPLE, center[1] * SUPERSAMPLE))

    # Front foot (upper right), then the back foot (lower left) half a step behind it. Their
    # boxes stay in separate corners so the two prints never run into each other.
    image.alpha_composite(footprint((21.4, 10.0), (17.5, 2.0, 25.5, 12.0, 3.4),
                                    (18.4, 13.5, 24.6, 18.5, 2.2), -12))
    image.alpha_composite(footprint((10.4, 22.0), (6.5, 14.0, 14.5, 24.0, 3.4),
                                    (7.4, 25.5, 13.6, 30.5, 2.2), 12))

    return image.resize((size, size), Image.Resampling.LANCZOS)


def build_icons() -> dict[str, Image.Image]:
    return {
        "icon_heart": _draw_heart(HEART_ICON_SIZE, HEART_ICON_INK),
        "icon_steps": _draw_steps(STEPS_ICON_SIZE),
    }


# --- preview ---------------------------------------------------------------
def _arc_glyph(text: str, font: ImageFont.FreeTypeFont, color, angle: float,
               direction: str) -> Image.Image:
    """One glyph, rotated so its top faces the way the curved text's tops do at `angle`."""
    size = int(font.size * 2.4)
    glyph = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glyph).text((size / 2, size / 2), text, font=font, fill=(*color, 255),
                               anchor="ms")
    if direction == "CLOCKWISE":
        rotation = -angle               # tops face outward, away from the center
    else:
        rotation = 180 - angle          # tops face inward, toward the center
    return glyph.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=False)


def draw_arc_text(canvas: Image.Image, text: str, font: ImageFont.FreeTypeFont, color,
                  arc: tuple[float, float], direction: str) -> None:
    """Draw `text` along the bezel from arc[0] — TextCircular with align="START"."""
    start = arc[0]
    step = -1 if direction == "COUNTER_CLOCKWISE" else 1
    angle = start
    for character in text:
        advance = math.degrees(font.getlength(character) / RING_RADIUS)
        center_angle = angle + step * advance / 2
        glyph = _arc_glyph(character, font, color, center_angle, direction)
        x, y = ring_point(center_angle)
        canvas.alpha_composite(glyph, (int(round(x - glyph.width / 2)),
                                       int(round(y - glyph.height / 2))))
        angle += step * advance


def draw_gauge(canvas: Image.Image, percent: int,
               body: tuple[int, int, int, int] = GAUGE_BODY,
               nub: tuple[int, int, int, int] = GAUGE_NUB,
               fill: tuple[int, int, int, int] = GAUGE_FILL,
               ink: tuple[int, int, int] = OUTLINE,
               body_radius: float = GAUGE_BODY_RADIUS,
               nub_radius: float = GAUGE_NUB_RADIUS,
               fill_radius: float = GAUGE_FILL_RADIUS,
               stroke: int = 2,
               fill_ink: tuple[int, int, int] = (255, 255, 255)) -> None:
    """The vector battery from watchface.xml: cell, terminal, and the bar that follows the charge."""
    draw = ImageDraw.Draw(canvas)
    left, top, width, height = body
    draw.rounded_rectangle([left, top, left + width, top + height], radius=body_radius,
                           outline=(*ink, 255), width=stroke)
    nub_left, nub_top, nub_width, nub_height = nub
    draw.rounded_rectangle([nub_left, nub_top, nub_left + nub_width, nub_top + nub_height],
                           radius=nub_radius, fill=(*ink, 255))
    fill_left, fill_top, fill_max, fill_height = fill
    fill_width = max(GAUGE_FILL_MIN,
                     round(fill_max * max(0, min(100, percent)) / 100))
    draw.rounded_rectangle([fill_left, fill_top, fill_left + fill_width, fill_top + fill_height],
                           radius=fill_radius, fill=(*fill_ink, 255))


def build_preview(background: Image.Image, icons: dict[str, Image.Image]) -> Image.Image:
    canvas = background.copy().convert("RGBA")

    def line(box, key, ink, size_key=None):
        x, y, width, height = box
        ImageDraw.Draw(canvas).text((x + width / 2, y + height / 2), PREVIEW_TEXT[key],
                                    font=load_font(SIZES[size_key or key]), fill=ink, anchor="mm")

    line(DATE_BOX, "date", DATE_INK)
    line(TIME_BOX, "time", TIME_INK)

    draw_gauge(canvas, PREVIEW_PERCENT)
    line(BATTERY_BOX, "battery", BATTERY_INK)

    # Bezel icons, placed and turned the way the XML turns their PartImage.
    canvas.alpha_composite(icons["icon_heart"].rotate(-HEART_ICON_TURN,
                                                      resample=Image.Resampling.BICUBIC),
                           HEART_ICON_BOX[:2])
    canvas.alpha_composite(icons["icon_steps"].rotate(-STEPS_ICON_TURN,
                                                      resample=Image.Resampling.BICUBIC),
                           STEPS_ICON_BOX[:2])

    bezel_font = load_font(SIZES["bezel"])
    draw_arc_text(canvas, PREVIEW_TEXT["heart"], bezel_font, BEZEL_INK, HEART_ARC, "CLOCKWISE")
    draw_arc_text(canvas, PREVIEW_TEXT["steps"], bezel_font, BEZEL_INK, STEPS_ARC,
                  "COUNTER_CLOCKWISE")

    return canvas.convert("RGB")


def tone_down(image: Image.Image, saturation: float = DEV_ART_SATURATION,
              brightness: float = DEV_ART_BRIGHTNESS) -> Image.Image:
    """Pull an artwork's saturation and brightness down a notch, leaving its alpha alone.

    Each pixel is mixed toward its own luminance (0 = grey, 1 = untouched) and then scaled, which
    mutes the neon greens and the sun's yellow without touching the black field: #060B14 stays
    #060B14 to the eye, so the AMOLED still switches it off.
    """
    has_alpha = image.mode == "RGBA"
    alpha = image.getchannel("A") if has_alpha else None
    pixels = np.asarray(image.convert("RGB")).astype(np.float32) / 255.0
    luminance = pixels @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    muted = luminance[..., None] + (pixels - luminance[..., None]) * saturation
    muted = np.clip(muted * brightness, 0.0, 1.0)
    result = Image.fromarray((muted * 255.0).round().astype(np.uint8), "RGB")
    if alpha is not None:
        result.putalpha(alpha)
    return result


def build_dev_background() -> Image.Image:
    """The GitHub Dev artwork, one notch down: a 450 x 450 canvas of near-black #060B14."""
    with Image.open(DEV_SOURCE) as source:
        background = source.convert("RGB")
    if background.size != (CANVAS, CANVAS):
        background = background.resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
    return tone_down(background)


# --- style 2 icons ---------------------------------------------------------
def _draw_weather(size: int = 48) -> Image.Image:
    """A sun behind a cloud: a warm disc with eight rays, and a soft cloud across its foot.

    The drawing is laid out on a 32-unit grid and scaled to whatever `size` asks for, so the same
    artwork stays crisp at 48 px, the size the upper-right arc gives it. The two inks are the
    palette's own sun and cloud pulled down by `tone_down`, so the icon sits in the same light as
    the artwork behind it instead of glowing over it.
    """
    sun_ink = tuple(tone_down(Image.new("RGB", (1, 1), (251, 191, 36))).getpixel((0, 0)))
    cloud_ink = tuple(tone_down(Image.new("RGB", (1, 1), (229, 231, 235))).getpixel((0, 0)))
    side = size * SUPERSAMPLE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    unit = side / 32

    def box(*values: float) -> list[float]:
        return [value * unit for value in values]

    sun = (*sun_ink, 255)              # #FBBF24, one notch down
    draw.ellipse(box(4.0, 4.0, 18.0, 18.0), fill=sun)
    for angle in range(0, 360, 45):
        radians = math.radians(angle)
        inner, outer = 7.0, 9.4
        draw.line(box(11.0 + inner * math.cos(radians), 11.0 + inner * math.sin(radians),
                      11.0 + outer * math.cos(radians), 11.0 + outer * math.sin(radians)),
                  fill=sun, width=int(1.6 * unit))

    cloud = (*cloud_ink, 255)          # #E5E7EB, one notch down
    draw.ellipse(box(9.0, 15.0, 21.0, 27.0), fill=cloud)
    draw.ellipse(box(17.0, 13.0, 29.0, 25.0), fill=cloud)
    draw.rounded_rectangle(box(10.0, 19.0, 30.0, 27.0), radius=4 * unit, fill=cloud)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def _draw_bell(size: int = 16) -> Image.Image:
    """A notification bell: a dome, a flat lip and the clapper under it."""
    side = size * SUPERSAMPLE
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    unit = side / size
    ink = (*DEV_TEXT, 255)             # #DCE3EC, the palette's off-white rather than pure white

    def box(*values: float) -> list[float]:
        return [value * unit for value in values]

    draw.pieslice(box(3.4, 2.4, 12.6, 12.4), 180, 360, fill=ink)
    draw.rectangle(box(3.4, 7.4, 12.6, 11.2), fill=ink)
    draw.rounded_rectangle(box(2.0, 10.4, 14.0, 12.2), radius=0.9 * unit, fill=ink)
    draw.ellipse(box(6.6, 12.6, 9.4, 15.0), fill=ink)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def build_dev_icons() -> dict[str, Image.Image]:
    return {
        "icon_weather": _draw_weather(DEV_WEATHER_ICON_BOX[2]),
        "icon_bell": _draw_bell(16),
    }


# --- style 2 preview -------------------------------------------------------
def _dev_line(canvas: Image.Image, box, text: str, size: int, color, anchor: str = "mm") -> None:
    """One line in the box the XML gives it, aligned the way the part's `align` puts it."""
    x, y, width, height = box
    point = {
        "mm": (x + width / 2, y + height / 2),
        "lm": (x, y + height / 2),
        "rm": (x + width, y + height / 2),
    }[anchor]
    ImageDraw.Draw(canvas).text(point, text, font=load_font(size), fill=(*color, 255), anchor=anchor)


def _dev_part(canvas: Image.Image, name: str, box, text: str, size: int, color) -> None:
    """A named part, drawn with the alignment its Text declares."""
    _dev_line(canvas, box, text, size, color, ANCHORS[DEV_ALIGN[name]])


def _paste_icon(canvas: Image.Image, icon: Image.Image, box) -> None:
    """Drop an icon into its PartImage box, scaled when the box is smaller than the PNG."""
    x, y, width, height = box
    if icon.size != (width, height):
        icon = icon.resize((width, height), Image.Resampling.LANCZOS)
    canvas.alpha_composite(icon, (x, y))


def build_dev_preview(background: Image.Image, icons: dict[str, Image.Image]) -> Image.Image:
    """Draw style 2 from the same boxes the ListOption id="dev" block uses."""
    canvas = background.copy().convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    _dev_part(canvas, "dev_date", DEV_DATE_BOX, DEV_PREVIEW["date"], DEV_SIZES["date"],
              DEV_TEXT_SECOND)
    draw.line([DEV_RULE[0], DEV_RULE[1], DEV_RULE[2], DEV_RULE[3]], fill=(*DEV_SAGE, 255),
              width=3, joint="curve")

    _dev_line(canvas, DEV_CLOCK_HOUR_BOX, DEV_PREVIEW["hour"], DEV_SIZES["clock"], DEV_TEXT,
              ANCHORS[DEV_CLOCK_ALIGN[0]])
    _dev_part(canvas, "dev_clock_colon", DEV_CLOCK_COLON_BOX, ":", DEV_SIZES["clock"], DEV_SAGE)
    _dev_line(canvas, DEV_CLOCK_MINUTE_BOX, DEV_PREVIEW["minute"], DEV_SIZES["clock"], DEV_TEXT,
              ANCHORS[DEV_CLOCK_ALIGN[1]])

    draw_gauge(canvas, DEV_PREVIEW_PERCENT, body=DEV_BATTERY_BODY, nub=DEV_BATTERY_NUB,
               fill=DEV_BATTERY_FILL, ink=DEV_SILVER, body_radius=DEV_BATTERY_RADIUS,
               nub_radius=1, fill_radius=2, stroke=2, fill_ink=DEV_TEXT)
    _dev_part(canvas, "dev_battery", DEV_BATTERY_BOX, DEV_PREVIEW["battery"],
              DEV_SIZES["battery"], DEV_TEXT)
    _dev_part(canvas, "dev_battery_label", DEV_BATTERY_LABEL_BOX, "BATTERY", DEV_SIZES["label"],
              DEV_TEXT_TERTIARY)

    _paste_icon(canvas, icons["icon_weather"], DEV_WEATHER_ICON_BOX)
    _dev_part(canvas, "dev_weather_temp", DEV_WEATHER_TEMP_BOX, DEV_PREVIEW["temperature"],
              DEV_SIZES["weather_temp"], DEV_TEXT)
    _dev_part(canvas, "dev_weather_condition", DEV_WEATHER_COND_BOX, DEV_PREVIEW["condition"],
              DEV_SIZES["weather_cond"], DEV_TEXT_SECOND)
    _dev_part(canvas, "dev_weather_range", DEV_WEATHER_RANGE_BOX, DEV_PREVIEW["range"],
              DEV_SIZES["weather_range"], DEV_TEXT_TERTIARY)

    _paste_icon(canvas, icons["icon_steps"], DEV_STEPS_ICON_BOX)
    _dev_part(canvas, "dev_steps", DEV_STEPS_BOX, DEV_PREVIEW["steps"], DEV_SIZES["steps"],
              DEV_TEXT)
    _paste_icon(canvas, icons["icon_heart"], DEV_HEART_ICON_BOX)
    _dev_part(canvas, "dev_heart", DEV_HEART_BOX, DEV_PREVIEW["heart"], DEV_SIZES["steps"],
              DEV_TEXT)

    for box, text, ink, line in zip(DEV_CODE_LINE_BOXES, DEV_CODE_LINES, DEV_CODE_INKS,
                                    ("dev_code_1", "dev_code_2", "dev_code_3", "dev_code_4",
                                     "dev_code_5")):
        _dev_part(canvas, line, box, text, DEV_SIZES["code"], ink)

    draw.rounded_rectangle([DEV_NOTIFY_PILL[0], DEV_NOTIFY_PILL[1],
                            DEV_NOTIFY_PILL[0] + DEV_NOTIFY_PILL[2],
                            DEV_NOTIFY_PILL[1] + DEV_NOTIFY_PILL[3]],
                           radius=DEV_PILL_RADIUS, fill=(*DEV_PANEL, 255),
                           outline=(*DEV_PANEL_EDGE, 255), width=1)
    _paste_icon(canvas, icons["icon_bell"], DEV_BELL_BOX)
    _dev_part(canvas, "dev_alerts_count", DEV_NOTIFY_COUNT_BOX, DEV_PREVIEW["alerts"],
              DEV_SIZES["alert"], DEV_TEXT)
    _dev_part(canvas, "dev_alerts_label", DEV_NOTIFY_LABEL_BOX, "Alerts", DEV_SIZES["label"],
              DEV_TEXT_SECOND)

    draw.rounded_rectangle([DEV_TERMINAL_PILL[0], DEV_TERMINAL_PILL[1],
                            DEV_TERMINAL_PILL[0] + DEV_TERMINAL_PILL[2],
                            DEV_TERMINAL_PILL[1] + DEV_TERMINAL_PILL[3]],
                           radius=DEV_TERMINAL_RADIUS, fill=(*DEV_PANEL, 255),
                           outline=(*DEV_SAGE_DEEP, 255), width=1)
    _dev_part(canvas, "dev_terminal_text", DEV_TERMINAL_BOX, DEV_PREVIEW["terminal"],
              DEV_SIZES["terminal"], DEV_SAGE_LIGHT)
    draw.rounded_rectangle([DEV_CURSOR[0], DEV_CURSOR[1], DEV_CURSOR[0] + DEV_CURSOR[2],
                            DEV_CURSOR[1] + DEV_CURSOR[3]], radius=2, fill=(*DEV_SAGE_LIGHT, 255))
    draw.rounded_rectangle([DEV_BAR[0], DEV_BAR[1], DEV_BAR[0] + DEV_BAR[2],
                            DEV_BAR[1] + DEV_BAR[3]], radius=2, fill=(*DEV_SAGE, 255))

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

    dev_background = build_dev_background()
    dev_background.save(DRAWABLE / f"{DEV_BG}.png")

    dev_icons = build_dev_icons()
    for name, icon in dev_icons.items():
        icon.save(DRAWABLE / f"{name}.png")

    dev_preview = build_dev_preview(dev_background, {**icons, **dev_icons})
    dev_preview.save(DOCS / "preview-dev.png")

    print(f"bg_octocat_dark {background.size}")
    for name, icon in icons.items():
        print(f"{name:16s} {icon.size}")
    print(f"preview          {preview.size}")
    print(f"{DEV_BG}  {dev_background.size}")
    for name, icon in dev_icons.items():
        print(f"{name:16s} {icon.size}")
    print(f"preview-dev      {dev_preview.size}")


if __name__ == "__main__":
    main()
