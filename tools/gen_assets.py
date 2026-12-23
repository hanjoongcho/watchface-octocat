#!/usr/bin/env python3
"""Generate the artwork for both Octocat watch face styles, plus the README previews.

    python3 tools/gen_assets.py

Inputs
    art/octocat-mark-source.jpg              the shared Octocat mark (512 x 512)
    art/octocat-dev-source.png               the GitHub Dev artwork (450 x 450)
    app/src/main/res/font/mplus_rounded_bold.ttf

Outputs
    app/src/main/res/drawable-nodpi/bg_octocat_dark.png       style 1, full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/bg_octocat_dev.png        style 2, full-screen 450 x 450 background
    app/src/main/res/drawable-nodpi/bg_octocat_dev_mono.png   style 3, the same artwork in monochrome
    app/src/main/res/drawable-nodpi/icon_heart.png           56 x 56 heart icon (#F87171), shared by all styles
    app/src/main/res/drawable-nodpi/icon_heart_mono.png      56 x 56 heart icon (#C8D3E0), style 3
    app/src/main/res/drawable-nodpi/icon_steps.png           136 x 136 footsteps icon (#D2DCE6 / #FFFFFF)
    app/src/main/res/drawable-nodpi/icon_weather.png         48 x 48 sun behind a cloud, toned down
    app/src/main/res/drawable-nodpi/icon_weather_large.png   52 x 52 the same sun, for style 1's body
    app/src/main/res/drawable-nodpi/icon_weather_mono.png    48 x 48 the same sun, in monochrome
    app/src/main/res/drawable-nodpi/icon_bell.png            16 x 16 notification bell (#DCE3EC)
    app/src/main/res/drawable-nodpi/icon_bubble.png          68 x 68 Copilot speech bubble (#161B22 / #D2DCE6)
    app/src/main/res/drawable-nodpi/preview.png               picker preview of style 1, 450 x 450

icon_copilot.png is the one drawable this script does not draw: it is the user's own Copilot mark,
cropped to 56 x 56 into drawable-nodpi. The script only reads it, so re-running it never touches
that file; the preview pastes it into its 34 px box the way the face does.
    docs/preview.png                                          style 1, in a Galaxy Watch 7 mockup
    docs/preview-dev.png                                      style 2, in a Galaxy Watch 7 mockup
    docs/preview-dev-mono.png                                 style 3, in a Galaxy Watch 7 mockup
    docs/preview-aod-dark.png                                 style 1 always-on display, Galaxy Watch 7 mockup
    docs/preview-aod-dev.png                                  style 2 always-on display, Galaxy Watch 7 mockup
    docs/preview-aod-dev-mono.png                             style 3 always-on display, Galaxy Watch 7 mockup

The previews in docs/ are the README's picture of the watch, not the face the system draws. The
picker takes the raw 450 x 450 canvas from drawable-nodpi, which Galaxy Wearable clips to its own
circle; the docs images take that same canvas at native size and frame it in a Galaxy Watch 7 body
— a matte dark-titanium case, a polished rim around the glass and the two physical buttons on the
right side — so the READMEs and GitHub Pages show the face on a watch instead of a floating square.

The watch face is the GitHub mark turned inside out: the canvas is pure #000000, the Octocat
silhouette is filled with #0D1117 and traced with a 2.5 px #D2DCE6 hairline, and the clock sits
inside the head. On an OLED the black field switches off completely and only the hairline and the
figures are lit.

The silhouette is traced from the JPEG: the white cat inside the black ring is thresholded out,
the body that runs off the bottom of the crop is clipped by the ring's own circle, the edge is
smoothed (bicubic upscale, light Gaussian blur, threshold), and the whole drawing is rendered at
4x and averaged down, which is what gives the hairline its clean anti-aliasing.

The composition is centered on the vertical axis (x = 225). On the body it carries the date, the
clock and the weather — a 52 px icon with the temperature under it — at full size; between the ears,
above the head, it carries the charge as a small horizontal gauge with its percentage beside it; and
on the round bezel it holds three more readings: the Copilot mark with the unread notification count
above it at 9 o'clock, the heart rate coming down from 1 o'clock and today's steps coming up from 6
o'clock, symmetric about 3 o'clock. The steps curve on the r = 200 ring with their 68 px footsteps 15 px
in at r = 185 (0.2.10). The heart rate curves on that same r = 200 ring (0.2.12) — the Watch 7
renderer centres TextCircular glyphs on their circle, which puts the 30 px digits' ink band at
r = 187-210, centred on r = 199 — and its 28 px heart rides at r = 200 on the same centreline
(0.2.12 moves it back in from 203: the beating heart's outer corner stays 5.2 px inside the r = 222
glass and its inner corner keeps 9.7 px clear of the right ear's hairline). Each icon is turned to
sit on the curve the way the digits beside it do.

The charge is the one reading with three inks: green (#5EC27E) at 51 % and above, amber (#E5B85C)
at 21 to 50 %, and the soft red (#E57373) at 20 % or below, on the gauge and on its figure together.

The heart icon is drawn at 56 x 56 and the footsteps at 136 x 136 — twice the 68 px box they grew
into in 0.2.10 — so the renderer fits a crisp, anti-aliased drawing instead of enlarging a small
one, and a rotated icon shows no staircase on the curved edge.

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
ALERT_INK = (229, 115, 115)        # #E57373, the low-battery warning red

# The charge speaks in three inks, from 0.2.5 on: a soft red at 20 % or below, a warm amber through
# the middle, and green once there is more than half a battery left. Both Octocat Dark and GitHub Dev
# read the charge this way; GitHub Dev Mono keeps its silver, because a single hue would break the one
# thing that style is.
BATTERY_GREEN = (94, 194, 126)     # #5EC27E, 51 % and above
BATTERY_AMBER = (229, 184, 92)     # #E5B85C, 21 - 50 %
BATTERY_RED = ALERT_INK            # #E57373, 20 % and below
BATTERY_STEPS = ((20, BATTERY_RED), (50, BATTERY_AMBER), (100, BATTERY_GREEN))


def battery_ink(percent: int) -> tuple[int, int, int]:
    """The ink a charge is drawn in: the first step it fits under, red first, green last."""
    for limit, ink in BATTERY_STEPS:
        if percent <= limit:
            return ink
    return BATTERY_GREEN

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

# Weather in the body: the icon stands on the neck where the battery gauge used to be, with the
# temperature under it on the same vertical axis as the date and the clock. The icon box is
# centred on (225, 328), the temperature line on (225, 376) — the two rows the gauge and its
# percentage held, so nothing else on the body had to move.
WEATHER_ICON_SIZE = 52
WEATHER_ICON_BOX = (CENTER_X - WEATHER_ICON_SIZE // 2, 302, WEATHER_ICON_SIZE, WEATHER_ICON_SIZE)
WEATHER_TEMP_Y = 376
WEATHER_TEMP_BOX = (125, WEATHER_TEMP_Y - 20, 200, 40)   # "21C", 26 px, centred on (225, 376)


# Bezel ring. 0.2.5 splits the rim in two, symmetric about 3 o'clock: the heart rate comes down from
# 1 o'clock, the steps come up from 6 o'clock, and 9 o'clock carries the Copilot mark with the unread
# notification count above it. The charge left the rim altogether and sits between the ears at 12.
# Angles are degrees clockwise from 12 o'clock, the way TextCircular reads them.
#
#   heart    icon at 61 deg,   [HEART_RATE]      68 -> 86  CLOCKWISE (reads downward)
#   steps    icon at 145 deg,  numberFormat     133 -> 95  COUNTER_CLOCKWISE (reads upward,
#                              ("#,###")                                  upright)
#
# Each arc is long enough for the widest reading it can carry: three digits of heart rate (57 px at
# 30 px, 16.3 deg at r = 200; 0.2.12) and five digits of steps with their thousands comma (127 px at
# 36 px, 36.4 deg at r = 200, as in 14,662; 0.2.10 extends the arc from 108 to 95 deg, 38 deg /
# 133 px).
# 0.2.11 grows the heart icon to 28 px and the heart rate to 30 px. The wrist then caught 0.2.11
# putting its figure on its own r = 192 circle (width 384) with the heart out at r = 203: Wear OS 5
# centres TextCircular glyphs on the circle, not on their baseline, so the digits moved in while the
# heart stood out past them (the preview's baseline model had hidden that). 0.2.12 puts the heart
# rate back on the shared r = 200 ring (width 400 = RING_BOX): its 30 px ink band runs r = 187-210,
# centred on r = 199, and the heart returns to r = 200 and pulses 1.0 <-> 1.15 every second — its
# outer box corner reaches r = 216.8 at the beat (5.2 px inside the r = 222 glass) and its inner
# corner keeps 9.7 px clear of the right ear's hairline near r = 175. The arc stays 68 -> 86 (18
# deg, 63 px at r = 200) and starts 2 degrees after the beating heart's edge at 66; it ends at 86,
# 9 degrees above the steps arc at 95.
RING_RADIUS = 200
RING_BOX = (CENTER_X - RING_RADIUS, CENTER_Y - RING_RADIUS, 2 * RING_RADIUS, 2 * RING_RADIUS)
HEART_RING_RADIUS = RING_RADIUS        # 0.2.12: the heart rate shares the r = 200 ring with the steps
HEART_RING_BOX = RING_BOX
CIRCULAR_PART_BOX = (0, 0, 450, 450)   # the PartText wrapper; TextCircular places the glyphs

# The heart icon is drawn at 56 px (ICON_PIXEL_SIZE) and the footsteps at 136 px (STEPS_PIXEL_SIZE,
# twice the 68 px box 0.2.10 grew them into): the renderer fits a crisp drawing into a box instead
# of enlarging a small one, so the turned icon on the rim has no jagged edge. The heart's 28 px box
# (0.2.11, back up from the 22 px of 0.2.9) rides at r = 200 — the ring its 30 px digits centre on
# since 0.2.12, when it moved back in from 203 to sit on the same centreline again. 0.2.6 grew the
# footsteps icon to 36 x 36 and pulled the box 7 px inside the ring;
# 0.2.8 grew it to 42 x 42 and pulled it 10 px inside (r = 190) at 141 deg; 0.2.9 grew it to 46 x 46
# at the same centre. 0.2.10 grows it 1.5x to 68 x 68 and moves it 5 px further in (r = 185) and
# 4 deg round (145) so the drawing stays inside the r = 222 glass through the whole ±10 degree
# rock: its ink reaches r = 217.5 at the rock end (4.5 px inside the glass), keeps 40.7 px off the
# mark's hairline and 18.7 px from the count that starts at 133 deg. The box is much larger than the
# ink it holds — the two prints stay inside a circle of radius 34 px, while the box corner is 48 px
# out — which is what check_watchface.py measures against the glass and the mark.
METRIC_ICON_SIZE = 28
METRIC_ICON_RADIUS = RING_RADIUS       # 0.2.12: the heart shares the digits' r = 200 ring
ICON_PIXEL_SIZE = 56                    # the heart drawings, fitted into their box
STEPS_PIXEL_SIZE = 136                  # the footsteps drawing, twice the 68 px box it fills

HEART_ARC = (68, 86)                   # startAngle, endAngle, CLOCKWISE (reads downward)
STEPS_ARC = (133, 95)                  # startAngle, endAngle, COUNTER_CLOCKWISE (reads upward)

HEART_ICON_ANGLE = 61.0                # the heart sits at the top of its block, on the ring
STEPS_ICON_ANGLE = 145.0
# How far each icon is turned on the ring, in degrees clockwise (the PartImage angle). A CLOCKWISE
# block has its icon's top facing out; a COUNTER_CLOCKWISE one faces in, the way its digits do.
HEART_ICON_TURN = HEART_ICON_ANGLE % 360                  # 61
STEPS_ICON_TURN = (STEPS_ICON_ANGLE + 180) % 360          # 325

HEART_ICON_SIZE = METRIC_ICON_SIZE
STEPS_ICON_SIZE = 68
STEPS_ICON_RADIUS = RING_RADIUS - 15

# --- style 1: the charge between the ears -----------------------------------
# 0.2.5 lifts the charge off the rim and puts it where the mark has nothing: the gap between the two
# ears, above the head, at 12 o'clock. It is the same live gauge the dashboards draw, laid on its
# side and left upright — with the percentage beside it in the same ink. 0.2.9 grows the cell to
# 34 x 20 and its figure to 26 px: the whole block runs from x = 175 to x = 275 for a two-digit
# charge (centred on x = 225) and its middle sits on y = 39, still well above the ears' hairline
# (r = 161 at 12 o'clock, y = 64) and 15 px inside the r = 222 glass at the bottom of the figure.
HEAD_BATTERY_CELL = (175, 29, 34, 20)      # x, y, width, height, on the 450 x 450 canvas
HEAD_BATTERY_CELL_RADIUS = 4
HEAD_BATTERY_NUB = (209, 35, 4, 8)
HEAD_BATTERY_NUB_RADIUS = 1
HEAD_BATTERY_FILL = (179, 33, 26, 12)      # the bar at its full width
HEAD_BATTERY_FILL_RADIUS = 2
HEAD_BATTERY_STROKE = 2
HEAD_BATTERY_TEXT_BOX = (218, 20, 80, 38)  # "82%", 26 px, ink from x = 218, centre y 39
HEAD_BATTERY_BAR = "clamp(26 * clamp([BATTERY_PERCENT], 0, 100) / 100.0, 2, 26)"

# --- style 1: the Copilot mark at 9 o'clock ---------------------------------
# The left of the mark is the tail, so the room there is at 9 o'clock rather than beside the cheek:
# a 34 px Copilot mark, upright, centred on (38, 234). icon_copilot.png is the user's own drawing,
# cropped to 56 x 56 and pasted into the 34 px box, so the renderer halves it and the line stays
# clean.
COPILOT_ICON_SIZE = 34
COPILOT_ICON_BOX = (38 - COPILOT_ICON_SIZE // 2, 234 - COPILOT_ICON_SIZE // 2,
                    COPILOT_ICON_SIZE, COPILOT_ICON_SIZE)

# 0.2.6: when the watch has unread notifications, the Copilot mark speaks in a bubble above its
# head — a dark pill (#161B22) traced with the mark's own #D2DCE6 hairline, a short tail pointing
# down at the mark, and the count in pure white. With nothing unread the bubble and its figure stay
# off the face, leaving the mark alone. 0.2.9 shrinks the bubble from 44 x 44 to 34 x 34 — the same
# width as the Copilot mark below it, centred on the same x = 38 — and lowers its box to (21, 185,
# 34, 34) so the tail tip still lands on the top of the mark (box y = 217). Its top corners reach
# r = 208 inside the r = 222 glass. The pill fills the top 25 units and carries the count at 14 px
# (down from 17) in a 21 px line at (21, 187), centred on (38, 197.5), the pill's middle: even two
# digits (18 px) sit with 7 px to spare on each side.
BUBBLE_SIZE = 34
BUBBLE_ICON_BOX = (21, 185, BUBBLE_SIZE, BUBBLE_SIZE)
BUBBLE_BODY_HEIGHT = 25
BUBBLE_RADIUS = 9.5
BUBBLE_STROKE = 2
BUBBLE_PIXEL_SIZE = BUBBLE_SIZE * 2        # 68 px PNG, halved into the 34 px box
BUBBLE_TAIL_TIP = 32                       # grid unit where the tail tip lands: box y 185 + 32 = 217
BUBBLE_FILL = (22, 27, 34)                 # #161B22, GitHub's raised dark surface
BUBBLE_EDGE = OUTLINE                      # #D2DCE6, the mark's own hairline
BUBBLE_INK = (255, 255, 255)               # #FFFFFF, the count
NOTIFICATIONS_BOX = (21, 187, BUBBLE_SIZE, 21)  # "3", 14 px, centred on (38, 197.5)

SIZES = {
    "date": 25,
    "time": 94,
    "weather": 26,
    "battery_head": 26,
    "notifications": 14,
    "heart_bezel": 30,
    "steps_bezel": 36,
}

# What the preview shows. The clock reads 12:34 so the picker image matches PREVIEW_TIME.
PREVIEW_TEXT = {
    "date": "12.17 (THU)",
    "time": "12:34",
    "weather": "21C",
    "battery": "64%",
    "notifications": "3",
    "steps": "4,662",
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
# A charge at or below 20 % is the one warm ink either dashboard is allowed: the bar and the figure
# beside it turn #E57373, so a low battery reads before the number is read. GitHub Dev Mono has no
# such ink — its silver ramp is the point of that style.
DEV_ALERT = ALERT_INK                # #E57373
# From 0.2.5 the charge speaks in three inks here too: the bar and its figure are green above 50 %,
# #E5B85C through the middle and DEV_ALERT at 20 % or below. The cell keeps its silver in all three —
# the last two colors are also what the dark style's head gauge uses.
DEV_AMBER = BATTERY_AMBER            # #E5B85C

DEV_GAUGE_BOX = (0, 0, 450, 450)             # the PartDraw spans the canvas
# 0.2.1 spent the freed header row on a 44 x 30 gauge and a 30 px temperature. 0.2.2 hands the row
# back: the battery is now a small token in the upper-left arc (a 30 x 18 cell, the charge at
# 20 px, BATTERY at 10 px), while the weather grew into the upper-right one (a 48 px icon, the
# temperature at 38 px, the condition at 17 and the high/low at 14). The weather also moved left,
# out of the far corner: the battery is only glanced at, so the block that a wrist is asked for
# sits in the open space between the cell and the right bezel instead of hugging the rim.
DEV_BATTERY_BODY = (96, 60, 30, 18)
DEV_BATTERY_RADIUS = 4
DEV_BATTERY_NUB = (126, 65, 4, 8)
DEV_BATTERY_FILL = (100, 64, 22, 10)
DEV_BATTERY_BOX = (136, 54, 60, 30)          # "82%", 20 px, ink from x = 136 (cell centre y 69)
DEV_BATTERY_LABEL_BOX = (96, 81, 80, 17)     # "BATTERY", 10 px, under the cell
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
DEV_STEPS_ICON_BOX = (26, 246, 28, 28)       # icon_steps at 28 x 28 (0.2.6), upright, centre y 260
DEV_STEPS_BOX = (62, 244, 100, 32)           # "4,662", 21 px, 8 px clear of the larger icon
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
# minute off the left of the next, so the green colon between them stays where it belongs. The keys
# are the part's role without its style prefix, so GitHub Dev (dev_) and GitHub Dev Mono (mono_)
# share one table: the two styles are the same layout in different inks.
ALIGN = {
    "battery": "START",
    "battery_label": "START",
    "weather_temp": "START",
    "weather_condition": "START",
    "weather_range": "START",
    "weather_none": "START",
    "weather_note": "START",
    "date": "START",
    "date_ambient": "START",
    "clock_colon": "CENTER",
    "clock_colon_ambient": "CENTER",
    "steps": "START",
    "heart": "START",
    "code_1": "START",
    "code_2": "START",
    "code_3": "START",
    "code_4": "START",
    "code_5": "START",
    "alerts_count": "START",
    "alerts_label": "START",
    "terminal_text": "START",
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
# The inks each style-2 layout (GitHub Dev and its monochrome twin) draws with. The preview and
# the wrist share them: a colour that is not in one of these tables fails tools/check_watchface.py.
DEV_PREVIEW_PERCENT = 82

DEV_INKS = {
    "text": DEV_TEXT,
    "second": DEV_TEXT_SECOND,
    "tertiary": DEV_TEXT_TERTIARY,
    "sage": DEV_SAGE,
    "sage_light": DEV_SAGE_LIGHT,
    "sage_deep": DEV_SAGE_DEEP,
    "silver": DEV_SILVER,
    "battery": battery_ink(DEV_PREVIEW_PERCENT),
    "panel": DEV_PANEL,
    "panel_edge": DEV_PANEL_EDGE,
    "code_inks": DEV_CODE_INKS,
}


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / "mplus_rounded_bold.ttf"), size)


def one_line_height(size: int) -> int:
    ascent, descent = load_font(size).getmetrics()
    return ascent + descent


def ring_point(angle: float, radius: float = RING_RADIUS) -> tuple[float, float]:
    """A point on the bezel ring: angle in degrees clockwise from 12 o'clock."""
    radians = math.radians(angle)
    return CENTER_X + radius * math.sin(radians), CENTER_Y - radius * math.cos(radians)


def icon_box(angle: float, size: int,
             radius: float = RING_RADIUS) -> tuple[int, int, int, int]:
    """The PartImage box for an icon centered on the ring at `angle`."""
    x, y = ring_point(angle, radius)
    return (int(round(x - size / 2)), int(round(y - size / 2)), size, size)


HEART_ICON_BOX = icon_box(HEART_ICON_ANGLE, HEART_ICON_SIZE, METRIC_ICON_RADIUS)
STEPS_ICON_BOX = icon_box(STEPS_ICON_ANGLE, STEPS_ICON_SIZE, STEPS_ICON_RADIUS)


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
    """A solid heart, drawn at 4x and averaged down; the ink stays inside a ~0.5 x size radius.

    Every coordinate is a fraction of `size`, so the same drawing comes out at 56 px for the bezel
    as it did at 28 — only with twice the pixels to average, which is what kills the staircase when
    the renderer turns it on the rim.
    """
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


def _draw_bubble(size: int = BUBBLE_PIXEL_SIZE, grid: int = BUBBLE_SIZE) -> Image.Image:
    """The Copilot speech bubble: a dark pill with a hairline, a tail and rounded corners.

    Laid out on the 34-unit grid the face gives the part, drawn at 4x and averaged down to twice
    that (68 x 68), so the hairline stays smooth when the renderer halves it into the 34 px box.
    The pill fills the top 25 units; the tail opens out of its bottom edge at the centre and points
    down at the Copilot mark (the tip lands on unit 32 = y 217). The count itself is a PartText on
    the face, not part of this picture.
    """
    side = size * SUPERSAMPLE
    scale = side / grid
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    stroke = max(1, int(round(BUBBLE_STROKE * scale)))
    fill = (*BUBBLE_FILL, 255)
    edge = (*BUBBLE_EDGE, 255)
    inset = 1.0
    right, bottom = grid - inset, BUBBLE_BODY_HEIGHT - inset
    draw.rounded_rectangle([inset * scale, inset * scale, right * scale, bottom * scale],
                           radius=BUBBLE_RADIUS * scale, fill=fill, outline=edge, width=stroke)

    # The tail: its fill reaches a little way up into the pill so the pill's bottom hairline opens
    # where the tail leaves it, and then the two sloping sides are traced back up to that edge.
    tip_x, tip_y = grid / 2.0, 32.0
    half_base = 5.8
    base_y = BUBBLE_BODY_HEIGHT - 3.0
    draw.polygon([((tip_x - half_base) * scale, base_y * scale),
                  ((tip_x + half_base) * scale, base_y * scale),
                  (tip_x * scale, tip_y * scale)], fill=fill)
    shoulder_y = BUBBLE_BODY_HEIGHT - 2.2
    shoulder = half_base * (tip_y - shoulder_y) / (tip_y - base_y)
    draw.line([((tip_x - shoulder) * scale, shoulder_y * scale),
               (tip_x * scale, (tip_y - 1.0) * scale),
               ((tip_x + shoulder) * scale, shoulder_y * scale)],
              fill=edge, width=stroke, joint="curve")
    draw.ellipse([(tip_x * scale - stroke / 2), ((tip_y - 1.0) * scale - stroke / 2),
                  (tip_x * scale + stroke / 2), ((tip_y - 1.0) * scale + stroke / 2)], fill=edge)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def _draw_steps(size: int = STEPS_PIXEL_SIZE, grid: int = 32) -> Image.Image:
    """Two bold footprints mid-stride, drawn at 4x and averaged down.

    Each print is a long oval sole and a short round heel with a 2 px gap between them — white
    sole, silver heel on both feet — so the shapes say "footprints" at 68 x 68 on the dark face
    (28 on the dashboards) instead of dissolving into the four soft blobs a smaller pair did. Each
    print is splayed 14 degrees
    outward about its own centre, which is what makes the two of them read as a stride rather
    than as a column of dots. The ink stays inside a circle of about 0.5 x size, so the corners
    of the PNG never clip against the round bezel.

    The coordinates below are on a 32-unit design grid; `size` is how many pixels the drawing is
    rendered at (136 for the APK, fitted into the 68 px dark box and the 28 px dashboard boxes).
    """
    side = size * SUPERSAMPLE
    scale = side / grid
    image = Image.new("RGBA", (side, side), (0, 0, 0, 0))

    def footprint(center, sole, heel, splay):
        layer = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        def shape(box, radius, color):
            """A lozenge for the sole, a round pad for the heel: at 28 px a plain oval reads as a
            dot, while the straight-sided sole keeps the shape of a footprint."""
            draw.rounded_rectangle([value * scale for value in box[:4]],
                                   radius=radius * scale, fill=(*color, 255))

        shape(sole, sole[4], STEPS_LIGHT)
        shape(heel, heel[4], STEPS_DARK)
        return layer.rotate(splay, resample=Image.Resampling.BICUBIC,
                            center=(center[0] * scale, center[1] * scale))

    # Front foot (upper right), then the back foot (lower left) half a step behind it. Their
    # boxes stay in separate corners so the two prints never run into each other.
    image.alpha_composite(footprint((21.4, 10.0), (17.5, 2.0, 25.5, 12.0, 3.4),
                                    (18.4, 13.5, 24.6, 18.5, 2.2), -12))
    image.alpha_composite(footprint((10.4, 22.0), (6.5, 14.0, 14.5, 24.0, 3.4),
                                    (7.4, 25.5, 13.6, 30.5, 2.2), 12))

    return image.resize((size, size), Image.Resampling.LANCZOS)


def draw_head_battery(canvas: Image.Image, percent: int = PREVIEW_PERCENT) -> None:
    """Style 1's charge between the ears, drawn as the live gauge the face draws.

    Same vectors as the XML: a 28 x 17 cell with its terminal on the right and a bar inside it at
    `percent` of 18 px. It stands upright at 12 o'clock now, so nothing is turned and the shapes are
    plain canvas coordinates — the ink is the step the charge falls in, red, amber or green, and the
    percentage beside it is drawn in the same one.
    """
    ink = battery_ink(percent)
    draw_gauge(canvas, percent, body=HEAD_BATTERY_CELL, nub=HEAD_BATTERY_NUB,
               fill=HEAD_BATTERY_FILL, ink=ink, body_radius=HEAD_BATTERY_CELL_RADIUS,
               nub_radius=HEAD_BATTERY_NUB_RADIUS, fill_radius=HEAD_BATTERY_FILL_RADIUS,
               stroke=HEAD_BATTERY_STROKE, fill_ink=ink)


def load_copilot_icon() -> Image.Image:
    """The user's Copilot mark, straight out of drawable-nodpi — this script never writes it."""
    with Image.open(DRAWABLE / "icon_copilot.png") as image:
        return image.convert("RGBA")


def build_icons() -> dict[str, Image.Image]:
    return {
        "icon_heart": _draw_heart(ICON_PIXEL_SIZE, HEART_ICON_INK),
        "icon_steps": _draw_steps(STEPS_PIXEL_SIZE),
        "icon_bubble": _draw_bubble(BUBBLE_PIXEL_SIZE),
        "icon_weather_large": _draw_weather(WEATHER_ICON_SIZE),
    }


# --- preview ---------------------------------------------------------------
def _arc_glyph(text: str, font: ImageFont.FreeTypeFont, color, angle: float,
               direction: str) -> Image.Image:
    """One glyph, rotated so its top faces the way the curved text's tops do at `angle`."""
    size = int(font.size * 2.4)
    glyph = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    # Wear OS 5 centres TextCircular glyphs vertically on the circle (0.2.12), so the line's
    # middle — anchor "mm" — is the point that rides the ring; a baseline anchor ("ms") drew the
    # whole figure about 11 px further out than the wrist shows it.
    ImageDraw.Draw(glyph).text((size / 2, size / 2), text, font=font, fill=(*color, 255),
                               anchor="mm")
    if direction == "CLOCKWISE":
        rotation = -angle               # tops face outward, away from the center
    else:
        rotation = 180 - angle          # tops face inward, toward the center
    return glyph.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=False)


def draw_arc_text(canvas: Image.Image, text: str, font: ImageFont.FreeTypeFont, color,
                  arc: tuple[float, float], direction: str,
                  radius: float = RING_RADIUS) -> None:
    """Draw `text` along the bezel from arc[0] — TextCircular with align="START".

    `radius` is half the TextCircular's width: r = 200 for both the steps and the heart rate since
    0.2.12. The glyphs' vertical middle rides on that circle, the way the wrist renderer centres a
    TextCircular's glyphs.
    """
    start = arc[0]
    step = -1 if direction == "COUNTER_CLOCKWISE" else 1
    angle = start
    for character in text:
        advance = math.degrees(font.getlength(character) / radius)
        center_angle = angle + step * advance / 2
        glyph = _arc_glyph(character, font, color, center_angle, direction)
        x, y = ring_point(center_angle, radius)
        canvas.alpha_composite(glyph, (int(round(x - glyph.width / 2)),
                                       int(round(y - glyph.height / 2))))
        angle += step * advance


def draw_gauge(canvas: Image.Image, percent: int,
               body: tuple[int, int, int, int],
               nub: tuple[int, int, int, int],
               fill: tuple[int, int, int, int],
               ink: tuple[int, int, int],
               body_radius: float,
               nub_radius: float,
               fill_radius: float,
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
    # The bar never disappears: a 2 px sliver keeps an empty battery reading as a gauge.
    fill_width = max(2, round(fill_max * max(0, min(100, percent)) / 100))
    draw.rounded_rectangle([fill_left, fill_top, fill_left + fill_width, fill_top + fill_height],
                           radius=fill_radius, fill=(*fill_ink, 255))


def build_preview(background: Image.Image, icons: dict[str, Image.Image],
                  copilot: Image.Image) -> Image.Image:
    canvas = background.copy().convert("RGBA")

    def line(box, key, ink, anchor: str = "mm", size: int | None = None):
        x, y, width, height = box
        point = {"mm": (x + width / 2, y + height / 2), "lm": (x, y + height / 2)}[anchor]
        ImageDraw.Draw(canvas).text(point, PREVIEW_TEXT[key], font=load_font(size or SIZES[key]),
                                    fill=ink, anchor=anchor)

    line(DATE_BOX, "date", DATE_INK)
    line(TIME_BOX, "time", TIME_INK)

    # Weather on the body: the icon over the temperature, both centred on x = 225.
    _paste_icon(canvas, icons["icon_weather_large"], WEATHER_ICON_BOX)
    line(WEATHER_TEMP_BOX, "weather", TIME_INK)

    # The charge between the ears: the live gauge with its percentage beside it, both in the step
    # the charge falls in — green from 51 %, amber through the middle, red at 20 % or below.
    draw_head_battery(canvas, PREVIEW_PERCENT)
    line(HEAD_BATTERY_TEXT_BOX, "battery", battery_ink(PREVIEW_PERCENT), "lm",
         SIZES["battery_head"])

    # The Copilot mark at 9 o'clock, upright, speaking its unread notification count in a bubble
    # above its head (0.2.6). The preview shows the count, so the bubble is drawn.
    _paste_icon(canvas, copilot, COPILOT_ICON_BOX)
    _paste_icon(canvas, icons["icon_bubble"], BUBBLE_ICON_BOX)
    line(NOTIFICATIONS_BOX, "notifications", BUBBLE_INK)

    # Bezel icons, placed and turned the way the XML turns their PartImage: the 56 px heart drawing
    # and the 136 px footsteps drawing are turned first, then fitted into their boxes (28 px heart,
    # 68 px steps).
    _bezel_icon(canvas, icons["icon_heart"], HEART_ICON_BOX, HEART_ICON_TURN)
    _bezel_icon(canvas, icons["icon_steps"], STEPS_ICON_BOX, STEPS_ICON_TURN)

    draw_arc_text(canvas, PREVIEW_TEXT["heart"], load_font(SIZES["heart_bezel"]), BEZEL_INK,
                  HEART_ARC, "CLOCKWISE", HEART_RING_RADIUS)
    draw_arc_text(canvas, PREVIEW_TEXT["steps"], load_font(SIZES["steps_bezel"]), BEZEL_INK,
                  STEPS_ARC, "COUNTER_CLOCKWISE")

    return canvas.convert("RGB")


def _bezel_icon(canvas: Image.Image, icon: Image.Image, box, turn: float) -> None:
    """An icon on the rim: turned by its PartImage `angle`, then drawn into its box.

    The icon is a larger drawing than its box (56 px heart, 136 px footsteps), so turning first
    and fitting second keeps the edges clean — the same order the renderer sees, a rotated image
    scaled to fit its part.
    """
    _paste_icon(canvas, icon.rotate(-turn, resample=Image.Resampling.BICUBIC), box)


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
def _draw_weather(size: int = 48, sun_ink: tuple[int, int, int] | None = None,
                  cloud_ink: tuple[int, int, int] | None = None) -> Image.Image:
    """A sun behind a cloud: a warm disc with eight rays, and a soft cloud across its foot.

    The drawing is laid out on a 32-unit grid and scaled to whatever `size` asks for, so the same
    artwork stays crisp at 48 px, the size the upper-right arc gives it. The two inks are the
    palette's own sun and cloud pulled down by `tone_down`, so the icon sits in the same light as
    the artwork behind it instead of glowing over it.
    """
    if sun_ink is None:
        sun_ink = tuple(tone_down(Image.new("RGB", (1, 1), (251, 191, 36))).getpixel((0, 0)))
    if cloud_ink is None:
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


def _dev_part(canvas: Image.Image, role: str, box, text: str, size: int, color) -> None:
    """A named part, drawn with the alignment its Text declares."""
    _dev_line(canvas, box, text, size, color, ANCHORS[ALIGN[role]])


def _paste_icon(canvas: Image.Image, icon: Image.Image, box) -> None:
    """Drop an icon into its PartImage box, scaled when the box is smaller than the PNG."""
    x, y, width, height = box
    if icon.size != (width, height):
        icon = icon.resize((width, height), Image.Resampling.LANCZOS)
    canvas.alpha_composite(icon, (x, y))


def build_style2_preview(background: Image.Image, icons: dict[str, Image.Image],
                         inks: dict) -> Image.Image:
    """Draw a style-2 layout (GitHub Dev or its monochrome twin) from the boxes both XML blocks use.

    The two styles are the same dashboard in different inks, so they share one drawing routine:
    `inks` picks the palette, and the caller hands in the weather and heart icons that belong to
    it. Everything else — the boxes, the sizes, the alignments — is one table.
    """
    canvas = background.copy().convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    _dev_part(canvas, "date", DEV_DATE_BOX, DEV_PREVIEW["date"], DEV_SIZES["date"], inks["second"])
    draw.line([DEV_RULE[0], DEV_RULE[1], DEV_RULE[2], DEV_RULE[3]], fill=(*inks["sage"], 255),
              width=3, joint="curve")

    _dev_line(canvas, DEV_CLOCK_HOUR_BOX, DEV_PREVIEW["hour"], DEV_SIZES["clock"], inks["text"],
              ANCHORS[DEV_CLOCK_ALIGN[0]])
    _dev_part(canvas, "clock_colon", DEV_CLOCK_COLON_BOX, ":", DEV_SIZES["clock"], inks["sage"])
    _dev_line(canvas, DEV_CLOCK_MINUTE_BOX, DEV_PREVIEW["minute"], DEV_SIZES["clock"], inks["text"],
              ANCHORS[DEV_CLOCK_ALIGN[1]])

    draw_gauge(canvas, DEV_PREVIEW_PERCENT, body=DEV_BATTERY_BODY, nub=DEV_BATTERY_NUB,
               fill=DEV_BATTERY_FILL, ink=inks["silver"], body_radius=DEV_BATTERY_RADIUS,
               nub_radius=1, fill_radius=2, stroke=2, fill_ink=inks["battery"])
    _dev_part(canvas, "battery", DEV_BATTERY_BOX, DEV_PREVIEW["battery"],
              DEV_SIZES["battery"], inks["battery"])
    _dev_part(canvas, "battery_label", DEV_BATTERY_LABEL_BOX, "BATTERY", DEV_SIZES["label"],
              inks["tertiary"])

    _paste_icon(canvas, icons["icon_weather"], DEV_WEATHER_ICON_BOX)
    _dev_part(canvas, "weather_temp", DEV_WEATHER_TEMP_BOX, DEV_PREVIEW["temperature"],
              DEV_SIZES["weather_temp"], inks["text"])
    _dev_part(canvas, "weather_condition", DEV_WEATHER_COND_BOX, DEV_PREVIEW["condition"],
              DEV_SIZES["weather_cond"], inks["second"])
    _dev_part(canvas, "weather_range", DEV_WEATHER_RANGE_BOX, DEV_PREVIEW["range"],
              DEV_SIZES["weather_range"], inks["tertiary"])

    _paste_icon(canvas, icons["icon_steps"], DEV_STEPS_ICON_BOX)
    _dev_part(canvas, "steps", DEV_STEPS_BOX, DEV_PREVIEW["steps"], DEV_SIZES["steps"],
              inks["text"])
    _paste_icon(canvas, icons["icon_heart"], DEV_HEART_ICON_BOX)
    _dev_part(canvas, "heart", DEV_HEART_BOX, DEV_PREVIEW["heart"], DEV_SIZES["steps"],
              inks["text"])

    for box, text, ink, role in zip(DEV_CODE_LINE_BOXES, DEV_CODE_LINES, inks["code_inks"],
                                    ("code_1", "code_2", "code_3", "code_4", "code_5")):
        _dev_part(canvas, role, box, text, DEV_SIZES["code"], ink)

    draw.rounded_rectangle([DEV_NOTIFY_PILL[0], DEV_NOTIFY_PILL[1],
                            DEV_NOTIFY_PILL[0] + DEV_NOTIFY_PILL[2],
                            DEV_NOTIFY_PILL[1] + DEV_NOTIFY_PILL[3]],
                           radius=DEV_PILL_RADIUS, fill=(*inks["panel"], 255),
                           outline=(*inks["panel_edge"], 255), width=1)
    _paste_icon(canvas, icons["icon_bell"], DEV_BELL_BOX)
    _dev_part(canvas, "alerts_count", DEV_NOTIFY_COUNT_BOX, DEV_PREVIEW["alerts"],
              DEV_SIZES["alert"], inks["text"])
    _dev_part(canvas, "alerts_label", DEV_NOTIFY_LABEL_BOX, "Alerts", DEV_SIZES["label"],
              inks["second"])

    draw.rounded_rectangle([DEV_TERMINAL_PILL[0], DEV_TERMINAL_PILL[1],
                            DEV_TERMINAL_PILL[0] + DEV_TERMINAL_PILL[2],
                            DEV_TERMINAL_PILL[1] + DEV_TERMINAL_PILL[3]],
                           radius=DEV_TERMINAL_RADIUS, fill=(*inks["panel"], 255),
                           outline=(*inks["sage_deep"], 255), width=1)
    _dev_part(canvas, "terminal_text", DEV_TERMINAL_BOX, DEV_PREVIEW["terminal"],
              DEV_SIZES["terminal"], inks["sage_light"])
    draw.rounded_rectangle([DEV_CURSOR[0], DEV_CURSOR[1], DEV_CURSOR[0] + DEV_CURSOR[2],
                            DEV_CURSOR[1] + DEV_CURSOR[3]], radius=2,
                           fill=(*inks["sage_light"], 255))
    draw.rounded_rectangle([DEV_BAR[0], DEV_BAR[1], DEV_BAR[0] + DEV_BAR[2],
                            DEV_BAR[1] + DEV_BAR[3]], radius=2, fill=(*inks["sage"], 255))

    return canvas.convert("RGB")


# --- style 3: GitHub Dev Mono ----------------------------------------------
# The same dashboard with every trace of hue taken out: the artwork, the icons and the read-out are
# all one cool silver. It is not a filter over the rendered face — the background is a monochrome
# copy of bg_octocat_dev.png (luminance, with a hair of blue in the tint so the greys read cold
# rather than muddy), and the two icons that carried colour get monochrome twins. The boxes, the
# sizes and the alignments are GitHub Dev's own, so everything is where 0.2.3 put it.
MONO_BG = "bg_octocat_dev_mono"
MONO_TINT = (0.94, 0.97, 1.02)       # cool silver: red down a little, blue up a little

MONO_TEXT = (220, 227, 236)          # #DCE3EC, every figure and word
MONO_TEXT_SECOND = (138, 150, 166)   # #8A96A6, labels, the date, the condition, the dim clock
MONO_TEXT_TERTIARY = (110, 123, 139) # #6E7B8B, the high/low, the empty-weather copy, the dim date
MONO_SILVER = (200, 211, 224)        # #C8D3E0, the accent the sage was: colon, rule, cursor
MONO_DIM = (85, 96, 108)             # #55606C, the terminal's hairline and the dim colon

# One ink per code line, the way GitHub Dev's four syntax inks fold into silver: the two that were
# coloured (the declaration and the return) become the brightest step, the plain lines the accent,
# the call the label grey.
MONO_CODE_INKS = (MONO_SILVER, MONO_TEXT, MONO_TEXT_SECOND, MONO_TEXT, MONO_SILVER)

MONO_INKS = {
    "text": MONO_TEXT,
    "second": MONO_TEXT_SECOND,
    "tertiary": MONO_TEXT_TERTIARY,
    "sage": MONO_SILVER,
    "sage_light": MONO_TEXT,
    "sage_deep": MONO_DIM,
    "silver": MONO_SILVER,
    "battery": MONO_TEXT,           # no hue at all: the charge stays in the silver ramp
    "panel": DEV_PANEL,              # the near-black pill fills are the same two dark surfaces
    "panel_edge": DEV_PANEL_EDGE,
    "code_inks": MONO_CODE_INKS,
}


def mono_tone(image: Image.Image) -> Image.Image:
    """The monochrome copy of an artwork: its luminance under a cool silver tint."""
    gray = np.asarray(image.convert("L")).astype(np.float32)
    channels = [np.clip(gray * factor, 0.0, 255.0).round().astype(np.uint8)
                for factor in MONO_TINT]
    return Image.fromarray(np.dstack(channels), "RGB")


def build_mono_background() -> Image.Image:
    """GitHub Dev's artwork with the colour drained out of it."""
    return mono_tone(build_dev_background())


def build_mono_icons() -> dict[str, Image.Image]:
    """The two icons that carried colour, in silver. The bell and the steps are already mono."""
    return {
        "icon_weather_mono": _draw_weather(DEV_WEATHER_ICON_BOX[2], sun_ink=MONO_TEXT_TERTIARY,
                                           cloud_ink=MONO_SILVER),
        "icon_heart_mono": _draw_heart(ICON_PIXEL_SIZE, MONO_SILVER),
    }


# --- always-on display (AMBIENT) previews ---------------------------------
# What the watch shows when the wrist is down: every live reading leaves the face, the artwork dims
# under its AMBIENT alpha Variant, and the clock and the date swap to their AMBIENT twins in
# watchface.xml. The inks and alphas below are those Variants' own values — the same numbers the
# XML uses — and the boxes are the daylight previews' boxes, so the two states line up exactly.
DARK_AOD_BG_ALPHA = 90                # <Variant mode="AMBIENT" target="alpha" value="90" />
DARK_AOD_DATE_INK = (85, 96, 108)     # #55606C, date_ambient
DARK_AOD_TIME_INK = (126, 139, 153)   # #7E8B99, the AMBIENT clock
DEV_AOD_BG_ALPHA = 75                 # both dashboards dim their artwork to alpha 75
DEV_AOD_DATE_INK = (110, 123, 139)    # #6E7B8B, dev_date_ambient
DEV_AOD_CLOCK_INK = (110, 123, 139)   # #6E7B8B, the AMBIENT hour and minute
DEV_AOD_COLON_INK = (63, 142, 93)     # #3F8E5D, dev_clock_colon_ambient
MONO_AOD_DATE_INK = (110, 123, 139)   # #6E7B8B, mono_date_ambient
MONO_AOD_CLOCK_INK = (138, 150, 166)  # #8A96A6, the AMBIENT hour and minute
MONO_AOD_COLON_INK = (85, 96, 108)    # #55606C, mono_clock_colon_ambient


def _dim_under_black(background: Image.Image, alpha: int) -> Image.Image:
    """The scene's pure black with an artwork composited over it at an AMBIENT alpha.

    The Scene background is #FF000000 and the artwork's AMBIENT Variant sets the part's alpha, so
    the pixel that reaches the glass is the artwork scaled by alpha / 255 over black.
    """
    canvas = Image.new("RGBA", (background.width, background.height), (*BLACK, 255))
    layer = background.convert("RGBA")
    layer.putalpha(alpha)
    canvas.alpha_composite(layer)
    return canvas


def build_dark_aod_preview(background: Image.Image) -> Image.Image:
    """Octocat Dark in always-on display: the hairline at alpha 90, dim clock and date only."""
    canvas = _dim_under_black(background, DARK_AOD_BG_ALPHA)
    draw = ImageDraw.Draw(canvas)
    x, y, width, height = DATE_BOX
    draw.text((x + width / 2, y + height / 2), PREVIEW_TEXT["date"], font=load_font(SIZES["date"]),
              fill=(*DARK_AOD_DATE_INK, 255), anchor="mm")
    x, y, width, height = TIME_BOX
    draw.text((x + width / 2, y + height / 2), PREVIEW_TEXT["time"], font=load_font(SIZES["time"]),
              fill=(*DARK_AOD_TIME_INK, 255), anchor="mm")
    return canvas.convert("RGB")


def build_style2_aod_preview(background: Image.Image, date_ink, clock_ink, colon_ink) -> Image.Image:
    """GitHub Dev / GitHub Dev Mono in always-on display: dim artwork, dim date and clock only.

    The sage rule, the battery, weather, steps, heart, code, pills and terminal all carry their
    own AMBIENT alpha 0 in the XML and are absent here; the date box and the three clock boxes are
    the daylight previews' own, with the colon swapped to its ambient ink.
    """
    canvas = _dim_under_black(background, DEV_AOD_BG_ALPHA)
    _dev_line(canvas, DEV_DATE_BOX, DEV_PREVIEW["date"], DEV_SIZES["date"], date_ink,
              ANCHORS[ALIGN["date_ambient"]])
    _dev_line(canvas, DEV_CLOCK_HOUR_BOX, DEV_PREVIEW["hour"], DEV_SIZES["clock"], clock_ink,
              ANCHORS[DEV_CLOCK_ALIGN[0]])
    _dev_line(canvas, DEV_CLOCK_COLON_BOX, ":", DEV_SIZES["clock"], colon_ink,
              ANCHORS[ALIGN["clock_colon_ambient"]])
    _dev_line(canvas, DEV_CLOCK_MINUTE_BOX, DEV_PREVIEW["minute"], DEV_SIZES["clock"], clock_ink,
              ANCHORS[DEV_CLOCK_ALIGN[1]])
    return canvas.convert("RGB")


# --- Galaxy Watch 7 mockup -------------------------------------------------
# docs/preview*.png frame the finished 450 x 450 canvas in a watch body. Nothing of the face is
# rescaled: it is pasted at native size, 45 px in from each edge of a 540 x 540 canvas, and the case
# is built around it — a matte dark-titanium ring 33 px wide with a lit bevel, a recessed step where
# the metal meets the glass, a hairline of polished metal around the display, and the two physical
# buttons on the right side at 2 and 4 o'clock. The background is transparent, so the mockup sits on
# GitHub's light theme and on its dark one without a white card around it.
MOCKUP = 540                       # the canvas the READMEs and GitHub Pages show
MOCKUP_SS = 4                      # drawn at 2160 x 2160 and averaged down, like the mark
MOCKUP_BODY_RADIUS = 258           # the case ends 12 px inside the canvas
MOCKUP_SCREEN_RADIUS = CANVAS / 2  # 225: the glass edge, exactly the face's own edge
MOCKUP_SCREEN_OFFSET = (MOCKUP - CANVAS) // 2     # 45: where the face is pasted

# Matte dark titanium. The case is lit from the upper left: the same three inks go from the lit top
# surface around to the shadowed lower-right edge, and the bevel at the outer edge catches the most
# light of all.
CASE_LIT = (100, 107, 116)         # #646B74, the upper-left face of the titanium
CASE_MID = (72, 78, 86)            # #484E56, the flat top surface
CASE_DARK = (38, 42, 47)           # #262A2F, the lower-right shade
CASE_BEVEL = (204, 214, 226)       # #CCD6E2, the polished outer bevel, on the lit side
CASE_EDGE = (16, 18, 21)           # #101215, the last pixel of the case
SCREEN_STEP = (9, 10, 12)          # the shadowed step between the metal and the glass
SCREEN_RIM = (214, 223, 234)       # #D6DFEA, the polished hairline around the display
BUTTON_LIGHT = (140, 149, 160)     # #8C95A0, the exposed outer cap
BUTTON_DARK = (40, 44, 50)         # #282C32, where it meets the case

# The case profile, as (position, brightness) pairs: `position` runs from 0 at the outer edge of the
# case to 1 at the edge of the glass. The metal turns away at the edge, brightens along the bevel,
# settles onto the flat top surface, and then drops into the shadowed step at the glass. The groove
# itself is drawn in SCREEN_STEP rather than mixed out of these three inks.
CASE_PROFILE = (
    (0.000, 0.10),   # the outermost pixel, already in shade
    (0.012, 0.55),   # the bevel
    (0.060, 1.14),   # the top of the bevel, where the light lands
    (0.150, 1.00),   # the flat top surface
    (0.780, 0.94),
    (0.900, 0.72),   # the surface starts to curve down toward the glass
    (0.960, 0.38),
    (1.000, 0.20),   # the lip right at the glass
)
# How strongly the upper-left light reaches around the case: 1 fully lit, 0 in shade.
CASE_LIGHT_DIR = (-0.58, -0.82)    # pointing up and to the left, in canvas coordinates

# The two buttons: angles in degrees clockwise from 12 o'clock, the way the face reads them, plus
# the pill's tangential width and radial length and how far its outer end clears the case.
# The two buttons: the angle in degrees clockwise from 12 o'clock, the way the face reads it, the
# pill's width across the case, and the inner and outer radius it spans. Each one reaches 12 px into
# the case and 14 px out of it, which is how a Galaxy Watch button sits.
MOCKUP_BUTTONS = ((60.0, 19.0, 240.0, 274.0), (122.0, 20.0, 242.0, 272.0))
BUTTON_GAP = 4.0                   # the shadowed recess the button comes out of


def _smoothstep(edge0: float, edge1: float, values: np.ndarray) -> np.ndarray:
    """0 below edge0, 1 above edge1, an S-curve in between — the anti-aliasing of every edge here."""
    ramp = np.clip((values - edge0) / (edge1 - edge0), 0.0, 1.0)
    return ramp * ramp * (3.0 - 2.0 * ramp)


def _case_pixels(side: int) -> tuple[np.ndarray, np.ndarray]:
    """The case's colour and its alpha at the supersampled size, as float arrays.

    Everything is computed from one number per pixel, `position`: how far out along the 33 px the
    case spans, from 0 at its outer edge to 1 at the glass. The titanium ink, the light around it and
    the groove at the glass all hang off that, which is what keeps the mockup a single shape rather
    than a stack of rings drawn one over another.
    """
    yy, xx = np.mgrid[0:side, 0:side].astype(np.float32)
    centre = side / 2.0
    scale = side / MOCKUP
    radius = np.hypot(xx - centre, yy - centre) / scale      # in canvas pixels
    span = MOCKUP_BODY_RADIUS - MOCKUP_SCREEN_RADIUS
    position = np.clip((MOCKUP_BODY_RADIUS - radius) / span, 0.0, 1.0)

    brightness = np.interp(position, [pair[0] for pair in CASE_PROFILE],
                           [pair[1] for pair in CASE_PROFILE]).astype(np.float32)

    # The light comes from the upper left: the lit side of the case is a full step brighter than the
    # shadowed one, and the bevel is polished enough to flare where it faces the light.
    norm = np.maximum(radius, 1e-6)
    facing = np.clip((CASE_LIGHT_DIR[0] * (xx - centre)
                      + CASE_LIGHT_DIR[1] * (yy - centre)) / norm, -1.0, 1.0)
    light = 0.88 + 0.14 * facing
    sheen = (_smoothstep(0.30, 0.05, position) * np.clip(facing, 0.0, 1.0) ** 1.5)

    dark = np.array(CASE_DARK, dtype=np.float32)
    mid = np.array(CASE_MID, dtype=np.float32)
    lit = np.array(CASE_LIT, dtype=np.float32)
    colour = dark + (mid - dark) * np.clip(brightness, 0.0, 1.0)[..., None]
    colour = colour + (lit - mid) * np.clip(brightness - 1.0, 0.0, 0.4)[..., None]
    colour = colour * light[..., None]

    bevel = np.array(CASE_BEVEL, dtype=np.float32)
    colour = colour + (bevel - colour) * np.clip(sheen * 1.5, 0.0, 0.78)[..., None]

    # The step between the metal and the glass: no light reaches down into it, so it reads as a
    # groove rather than as another surface.
    groove = _smoothstep(0.975, 0.998, position)[..., None]
    colour = colour * (1.0 - groove) + np.array(SCREEN_STEP, dtype=np.float32) * groove

    # The outermost pixel turns away from the light and ends on a dark hairline, which is what stops
    # the case from looking pasted onto a white page.
    colour = np.clip(colour, 0, 255)
    colour = colour * (1.0 - _smoothstep(0.010, 0.0, position)[..., None]) \
        + np.array(CASE_EDGE, dtype=np.float32) * _smoothstep(0.010, 0.0, position)[..., None]

    alpha = _smoothstep(0.0, 1.4, (MOCKUP_BODY_RADIUS - radius) * scale)
    return colour, alpha


def _button_layer(side: int, spec: tuple[float, float, float, float]) -> tuple[Image.Image, tuple[int, int]]:
    """One button, drawn upright in its own layer, and where its centre goes on the canvas.

    The layer's long axis is the button's own length: the pill is filled with a gradient across it
    so its upper edge catches the light and its lower edge falls away, ringed by a soft shadow that
    reads as the recess it comes out of, and then turned so that axis points out along `angle`.
    """
    scale = side / MOCKUP
    angle, width, inner, outer = spec
    w = int(round(width * scale))
    l = int(round((outer - inner) * scale))
    pad = int(round(BUTTON_GAP * scale)) + max(1, int(scale))
    layer = Image.new("RGBA", (l + 2 * pad, w + 2 * pad), (0, 0, 0, 0))
    pill = [pad, pad, pad + l - 1, pad + w - 1]
    radius = w / 2.0

    # The shadow the button casts into the recess it sits in: a slightly larger capsule, soft and
    # dark, so the metal around it is not swallowed by a hard outline.
    halo = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).rounded_rectangle([pill[0] - 2.6 * scale, pill[1] - 2.6 * scale,
                                            pill[2] + 2.6 * scale, pill[3] + 2.6 * scale],
                                           radius=radius + 2.6 * scale, fill=(0, 0, 0, 170))
    layer.alpha_composite(halo.filter(ImageFilter.GaussianBlur(1.8 * scale)))

    gradient = np.linspace(0.0, 1.0, l, dtype=np.float32)[None, :, None]
    light = np.array(BUTTON_LIGHT, dtype=np.float32)
    dark = np.array(BUTTON_DARK, dtype=np.float32)
    tone = dark + (light - dark) * gradient
    bar = Image.fromarray(np.repeat(tone, w, axis=0).astype(np.uint8), "RGB")
    mask = Image.new("L", layer.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(pill, radius=radius, fill=255)
    layer.paste(bar, (pill[0], pill[1]), mask.crop((pill[0], pill[1], pill[0] + l, pill[1] + w)))
    # Only the seam at the base gets a line: the exposed cap has to stay bright metal, or the button
    # reads as a pebble resting on the case instead of a part of it.
    seam = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(seam).line([pill[0] + 1, pill[1] + radius, pill[0] + 1, pill[3] - radius],
                              fill=(*CASE_EDGE, 200), width=max(1, int(1.4 * scale)))
    layer.alpha_composite(seam.filter(ImageFilter.GaussianBlur(0.7 * scale)))

    button = layer.rotate(-(angle - 90.0), resample=Image.Resampling.BICUBIC, expand=True)
    distance = (inner + outer) / 2.0 * scale
    centre_x = side / 2.0 + distance * math.sin(math.radians(angle))
    centre_y = side / 2.0 - distance * math.cos(math.radians(angle))
    return button, (int(round(centre_x - button.width / 2)),
                    int(round(centre_y - button.height / 2)))


def build_watch_mockup(face: Image.Image) -> Image.Image:
    """Frame a finished 450 x 450 face in a Galaxy Watch 7 body, on a transparent canvas."""
    side = MOCKUP * MOCKUP_SS
    scale = MOCKUP_SS

    colour, alpha = _case_pixels(side)
    case = Image.fromarray(np.dstack([colour.astype(np.uint8),
                                      (alpha * 255).round().astype(np.uint8)]), "RGBA")

    buttons = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    for spec in MOCKUP_BUTTONS:
        button, origin = _button_layer(side, spec)
        buttons.alpha_composite(button, origin)

    # The buttons sit in the same room as the case, so they take the same upper-left light: their
    # own fill only gives each pill its rounded fall-off, and this scales that by the light the
    # position faces.
    yy, xx = np.mgrid[0:side, 0:side].astype(np.float32)
    distance = np.hypot(xx - side / 2.0, yy - side / 2.0)
    facing = np.clip((CASE_LIGHT_DIR[0] * (xx - side / 2.0)
                      + CASE_LIGHT_DIR[1] * (yy - side / 2.0)) / np.maximum(distance, 1e-6),
                     -1.0, 1.0)
    button_pixels = np.asarray(buttons, dtype=np.float32)
    button_pixels[..., :3] = np.clip(button_pixels[..., :3] * (0.96 + 0.06 * facing)[..., None],
                                     0, 255)
    buttons = Image.fromarray(button_pixels.round().astype(np.uint8), "RGBA")

    # The shadow the watch would cast on whatever it sits on, taken from the silhouette of the case
    # and the buttons together so the buttons are not left floating without one.
    silhouette = Image.alpha_composite(buttons, case).getchannel("A")
    shadow = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 105), (0, int(9 * scale)), silhouette.filter(
        ImageFilter.GaussianBlur(7 * scale)))

    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(case)
    canvas.alpha_composite(buttons)          # they come out of the case, shadowed at their base

    # The glass: the face at native size, clipped to the circle the watch draws it in.
    radius = distance / scale
    glass = _smoothstep(MOCKUP_SCREEN_RADIUS + 0.7, MOCKUP_SCREEN_RADIUS - 0.7, radius)
    screen = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    face_layer = face.convert("RGB").resize((CANVAS * scale, CANVAS * scale),
                                            Image.Resampling.NEAREST)
    screen.paste(face_layer, (MOCKUP_SCREEN_OFFSET * scale, MOCKUP_SCREEN_OFFSET * scale))
    screen.putalpha(Image.fromarray((glass * 255).round().astype(np.uint8), "L"))
    canvas.alpha_composite(screen)

    # The polished hairline around the display: 2 px of bright metal, brightest where the light is.
    rim_radius = MOCKUP_SCREEN_RADIUS + 2.0
    rim_width = 1.7
    rim = _smoothstep(rim_radius - rim_width / 2 - 0.6, rim_radius - rim_width / 2, radius) \
        * _smoothstep(rim_radius + rim_width / 2 + 0.6, rim_radius + rim_width / 2, radius)
    rim_alpha = rim * (0.30 + 0.45 * np.clip(facing, 0.0, 1.0))
    rim_layer = Image.new("RGBA", (side, side), (*SCREEN_RIM, 0))
    rim_layer.putalpha(Image.fromarray((np.clip(rim_alpha, 0.0, 1.0) * 255).round()
                                       .astype(np.uint8), "L"))
    canvas.alpha_composite(rim_layer)

    # A last, very faint sheen across the upper left of the glass, the way a domed crystal picks up
    # a window: 6% white at most, so the face underneath still reads exactly as it does on the watch.
    toward_light = (CASE_LIGHT_DIR[0] * (xx - side / 2.0)
                    + CASE_LIGHT_DIR[1] * (yy - side / 2.0)) / (MOCKUP_SCREEN_RADIUS * scale)
    sheen = (np.clip(toward_light, 0.0, 1.0) ** 2
             * (1.0 - _smoothstep(0.55, 1.05, radius / MOCKUP_SCREEN_RADIUS)) * 0.06)
    sheen_layer = Image.new("RGBA", (side, side), (255, 255, 255, 0))
    sheen_layer.putalpha(Image.fromarray((np.clip(sheen, 0.0, 1.0) * 255).round()
                                         .astype(np.uint8), "L"))
    canvas.alpha_composite(sheen_layer)

    return canvas.resize((MOCKUP, MOCKUP), Image.Resampling.LANCZOS)


def main() -> None:
    DRAWABLE.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    background = build_background()
    background.save(DRAWABLE / "bg_octocat_dark.png")

    icons = build_icons()
    for name, icon in icons.items():
        icon.save(DRAWABLE / f"{name}.png")

    # icon_copilot.png is read, never written: it is the user's own drawing, sitting in drawable-nodpi
    # at the 56 px it was cropped to. The preview pastes it into its 34 px box like the face does.
    copilot = load_copilot_icon()

    preview = build_preview(background, icons, copilot)
    preview.save(DRAWABLE / "preview.png")
    dark_mockup = build_watch_mockup(preview)
    dark_mockup.save(DOCS / "preview.png")

    dark_aod = build_dark_aod_preview(background)
    dark_aod_mockup = build_watch_mockup(dark_aod)
    dark_aod_mockup.save(DOCS / "preview-aod-dark.png")

    dev_background = build_dev_background()
    dev_background.save(DRAWABLE / f"{DEV_BG}.png")

    dev_icons = build_dev_icons()
    for name, icon in dev_icons.items():
        icon.save(DRAWABLE / f"{name}.png")

    dev_preview = build_style2_preview(dev_background, {**icons, **dev_icons}, DEV_INKS)
    dev_mockup = build_watch_mockup(dev_preview)
    dev_mockup.save(DOCS / "preview-dev.png")

    dev_aod = build_style2_aod_preview(dev_background, DEV_AOD_DATE_INK, DEV_AOD_CLOCK_INK,
                                       DEV_AOD_COLON_INK)
    dev_aod_mockup = build_watch_mockup(dev_aod)
    dev_aod_mockup.save(DOCS / "preview-aod-dev.png")

    mono_background = build_mono_background()
    mono_background.save(DRAWABLE / f"{MONO_BG}.png")

    mono_icons = build_mono_icons()
    for name, icon in mono_icons.items():
        icon.save(DRAWABLE / f"{name}.png")

    # Style 3 swaps in the monochrome weather and heart; the bell and the footsteps it shares with
    # the other two styles are already grey.
    mono_preview = build_style2_preview(mono_background, {
        "icon_weather": mono_icons["icon_weather_mono"],
        "icon_heart": mono_icons["icon_heart_mono"],
        "icon_steps": icons["icon_steps"],
        "icon_bell": dev_icons["icon_bell"],
    }, MONO_INKS)
    mono_mockup = build_watch_mockup(mono_preview)
    mono_mockup.save(DOCS / "preview-dev-mono.png")

    mono_aod = build_style2_aod_preview(mono_background, MONO_AOD_DATE_INK, MONO_AOD_CLOCK_INK,
                                        MONO_AOD_COLON_INK)
    mono_aod_mockup = build_watch_mockup(mono_aod)
    mono_aod_mockup.save(DOCS / "preview-aod-dev-mono.png")

    print(f"bg_octocat_dark {background.size}")
    for name, icon in icons.items():
        print(f"{name:20s} {icon.size}")
    print(f"{'icon_copilot':20s} {copilot.size} (read from drawable-nodpi, not written)")
    print(f"preview             {preview.size} (picker), {dark_mockup.size} (README) {dark_mockup.mode}")
    print(f"{DEV_BG} {dev_background.size}")
    for name, icon in dev_icons.items():
        print(f"{name:20s} {icon.size}")
    print(f"preview-dev         {dev_preview.size} -> {dev_mockup.size}")
    print(f"preview-aod-dark    {dark_aod.size} -> {dark_aod_mockup.size}")
    print(f"preview-aod-dev     {dev_aod.size} -> {dev_aod_mockup.size}")
    print(f"{MONO_BG} {mono_background.size}")
    for name, icon in mono_icons.items():
        print(f"{name:20s} {icon.size}")
    print(f"preview-dev-mono    {mono_preview.size} -> {mono_mockup.size}")
    print(f"preview-aod-dev-mono {mono_aod.size} -> {mono_aod_mockup.size}")


if __name__ == "__main__":
    main()
