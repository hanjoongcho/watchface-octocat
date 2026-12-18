#!/usr/bin/env python3
"""Sanity-check the watch face definition before committing.

    python3 tools/check_watchface.py [--schema path/to/watchface.xsd]

Checks:
  * res/raw/watchface.xml and res/xml/watch_face_info.xml are well-formed XML
  * every @drawable / @font / @string / @xml reference resolves to a file in res/
  * every Font family name resolves to a ttf in res/font/
  * every [DATA_SOURCE] used is one the Watch Face Format provides
  * every Template's format string matches the type of the parameters it is given
  * every step count is formatted with thousands separators, numberFormat("#,###", [STEP_COUNT]) behind
    a %s template — on the two dashboards and, since 0.2.8, on the dark style's curved count, whose
    arc has to be long enough for five digits and a comma (14,662) at the 36 px it is drawn in
    since 0.2.10
  * the style ListConfiguration is declared in UserConfigurations and used in the Scene, with the
    same option ids on both sides and a defaultValue that names one of them
  * the marks and the picker preview are 450 x 450, the outer edge of the dark canvas is still pure
    #000000 (no white ring creeping in from the artwork) and its silhouette is really the dark fill
  * the three README mockups in docs/ are the Galaxy Watch 7 frame tools/gen_assets.py draws —
    MOCKUP x MOCKUP, transparent outside the case, and, for the dark style, the very same 450 x 450
    canvas the picker gets inside the glass, so the picture in the READMEs is the face on the wrist
  * the icons are the PNGs tools/gen_assets.py draws, at the sizes they are drawn at — plus the
    user's own icon_copilot.png, which the script reads but never writes
  * every drawable is used by something, so leftovers from an older design do not ride along in
    the APK
  * every dashboard battery gauge is vector RoundRectangles whose width follows [BATTERY_PERCENT],
    and so is the dark style's head gauge at 12 o'clock
  * a charge reads in three steps on Octocat Dark and GitHub Dev — red at 20 % or below, amber to
    50 %, green above — one Compare per step in one Condition, darkest first; GitHub Dev Mono still
    has its single silver gauge
  * each dashboard draws only from its own palette: GitHub Dev from the softened set of 0.2.2 (no
    pure #FFFFFF, none of the neon greens of 0.2.1), GitHub Dev Mono from the silver ramp
  * the artwork behind each dashboard is the toned-down art/octocat-dev-source.png — and, for mono,
    its monochrome copy — so a regenerated asset cannot quietly go back to a hue
  * every bright part of each style drops to alpha 0 in AMBIENT, the dark mark dims to 90 and a
    dashboard's artwork to 75, and the dim twins of the date and the clock come in
  * the boxes in watchface.xml still agree with the layout tools/gen_assets.py renders each style's
    preview from, so the picture in the READMEs keeps telling the truth
  * nothing but the artwork starts above the top row, so the removed header row stays free for the
    battery and the weather
  * every dashboard box and shape stays inside the r = 222 bezel the device crops to, so the
    square preview cannot show a figure the wrist would lose
  * every text box is tall enough for one line of its own font (ascent + descent)
  * optional: validate against the official Watch Face Format v2 XSD. The schema is XSD 1.1, so
    the check uses the 'xmlschema' package when it is installed and falls back to lxml, which can
    only read XSD 1.0. Without --schema it looks for the tree that tools/fetch_wff_schema.sh
    downloads (.wff-schema/2/watchface.xsd) and skips the step if it is not there.

Exit code 0 means everything checked out.
"""

from __future__ import annotations

import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"
DRAWABLE = RES / "drawable-nodpi"
SCHEMA_CACHE = ROOT / ".wff-schema/2/watchface.xsd"

def rel(path: Path) -> str:
    """A short name for messages, even when the file sits outside the repository."""
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


# Data sources documented for the Watch Face Format. Anything else fails the check.
SOURCES = {
    "HOUR", "HOUR_0_23", "HOUR_0_23_Z", "HOUR_1_24", "HOUR_1_24_Z", "HOUR_Z", "HOUR_0_11", "HOUR_0_11_Z",
    "HOUR_MIN_1_12", "HOUR_MIN_1_12_Z", "HOUR_MIN_0_11", "HOUR_MIN_0_11_Z", "HOUR_MIN_1_24", "HOUR_MIN_1_24_Z",
    "HOUR_MIN_0_23", "HOUR_MIN_0_23_Z", "HOUR_MIN_AM_PM", "MINUTE", "MINUTE_Z", "SECOND", "SECOND_Z",
    "MILLISECOND", "DAY", "DAY_Z", "DAY_0_30", "DAY_0_30_Z", "DAY_OF_WEEK", "DAY_OF_WEEK_S", "MONTH",
    "MONTH_Z", "MONTH_S", "YEAR", "YEAR_S", "YEAR_2_DIGIT", "DAY_OF_YEAR", "DAY_OF_YEAR_Z", "WEEK_OF_YEAR",
    "AM_PM", "AMPM_STATE", "IS_24_HOUR_MODE", "TIMEZONE", "UTC_TIMESTAMP", "SECONDS_IN_DAY",
    "SECONDS_IN_DAY_Z", "STEP_COUNT", "STEP_GOAL", "STEP_PERCENT", "HEART_RATE", "HEART_RATE_Z",
    "CALORIES", "DISTANCE", "FLOORS", "BATTERY_PERCENT", "BATTERY_CHARGING_STATUS", "BATTERY_IS_LOW",
    "UNREAD_NOTIFICATION_COUNT",
    "ACCELEROMETER_ANGLE_X", "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z",
    "IS_AMBIENT", "IS_LOW_BIT_AMBIENT", "IS_TICKING", "IS_CHARGING", "IS_TOUCH", "IS_HEADLESS",
    "COMPLICATION", "CONFIGURATION", "WEATHER", "TEXT", "PHOTOS",
    "ANIMATION_VALUE",
}

# The ones that hand a Template a number rather than a string, so %d is what they take.
NUMERIC_SOURCES = {
    "HOUR", "HOUR_0_23", "HOUR_0_23_Z", "HOUR_1_24", "HOUR_1_24_Z", "HOUR_Z", "HOUR_0_11", "HOUR_0_11_Z",
    "HOUR_MIN_1_12", "HOUR_MIN_1_12_Z", "HOUR_MIN_0_11", "HOUR_MIN_0_11_Z", "HOUR_MIN_1_24", "HOUR_MIN_1_24_Z",
    "HOUR_MIN_0_23", "HOUR_MIN_0_23_Z", "MINUTE", "MINUTE_Z", "SECOND", "SECOND_Z", "MILLISECOND",
    "DAY", "DAY_Z", "DAY_0_30", "DAY_0_30_Z", "DAY_OF_WEEK", "MONTH", "MONTH_Z", "YEAR", "YEAR_2_DIGIT",
    "DAY_OF_YEAR", "DAY_OF_YEAR_Z", "WEEK_OF_YEAR", "SECONDS_IN_DAY", "SECONDS_IN_DAY_Z",
    "STEP_COUNT", "STEP_GOAL", "STEP_PERCENT", "HEART_RATE", "HEART_RATE_Z", "CALORIES", "DISTANCE",
    "FLOORS", "BATTERY_PERCENT", "UNREAD_NOTIFICATION_COUNT", "ACCELEROMETER_ANGLE_X",
    "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z", "ANIMATION_VALUE",
}

REF_RE = re.compile(r"@(drawable|font|string|xml|raw)/([A-Za-z0-9_]+)")
SOURCE_RE = re.compile(r"\[([A-Z][A-Z0-9_]*)[.\]]")
CONVERSION_RE = re.compile(r"%(?:%|(\d+\$)?([dsf]))")
COMPLICATION_PREFIXES = {"COMPLICATION", "CONFIGURATION", "WEATHER", "PHOTOS"}

# Assets the watch draws, and the two colours the dark mark is made of.
MARK = "bg_octocat_dark"
DEV_MARK = "bg_octocat_dev"
MONO_MARK = "bg_octocat_dev_mono"
MARK_FILL = (13, 17, 23)
EDGE_RING = 6          # the outer pixels of the canvas must stay black: no white ring

# The three images the READMEs and GitHub Pages show: the finished face framed in a Galaxy Watch 7
# body. They are not the 450 x 450 canvas the watch draws — that one stays in drawable-nodpi, where
# Galaxy Wearable clips it — so they are checked against the mockup geometry in tools/gen_assets.py
# rather than against the face's own size.
README_PREVIEWS = ("docs/preview.png", "docs/preview-dev.png", "docs/preview-dev-mono.png")


def res_dirs(kind: str) -> list[Path]:
    return sorted(p for p in RES.glob(f"{kind}*") if p.is_dir())


def find_resource(kind: str, name: str) -> bool:
    suffixes = {
        "drawable": {".png", ".webp", ".jpg", ".xml"},
        "font": {".ttf", ".otf", ".ttc", ".xml"},
        "string": set(),
        "xml": {".xml"},
        "raw": {".xml", ".png"},
    }[kind]
    if kind == "string":
        return name in (RES / "values/strings.xml").read_text(encoding="utf-8")
    for directory in res_dirs(kind):
        for entry in directory.iterdir():
            if entry.stem == name and entry.suffix in suffixes:
                return True
    return False


def validate_schema(schema_path: Path, document: Path) -> list[str]:
    """Validate watchface.xml against the official WFF XSD, reporting each error it finds."""
    try:
        import xmlschema  # XSD 1.1, which is what the Watch Face Format schema needs
    except ImportError:
        xmlschema = None

    if xmlschema is not None:
        try:
            xmlschema.XMLSchema11(str(schema_path)).validate(str(document))
            return []
        except xmlschema.XMLSchemaValidationError as exc:
            return [f"watchface.xml: {exc.reason} ({exc.path})"]
        except Exception as exc:  # not well-formed XML at all: the parse check says so already
            return [f"watchface.xml: could not be validated against the WFF schema ({exc})"]

    try:
        from lxml import etree
    except ImportError:
        return ["--schema needs lxml or xmlschema (pip install xmlschema)"]

    try:
        schema = etree.XMLSchema(etree.parse(str(schema_path)))
    except etree.XMLSchemaParseError as exc:
        return [f"--schema: this schema is XSD 1.1 and lxml cannot compile it "
                f"(pip install xmlschema): {exc}"]

    if schema.validate(etree.parse(str(document))):
        return []
    return [f"watchface.xml line {error.line}: {error.message}" for error in schema.error_log]


def check_templates(problems: list[str], path: Path, tree: ET.ElementTree) -> None:
    """A Template's %d/%s has to match the data source handed to it, or the watch shows nothing."""
    for template in tree.getroot().iter("Template"):
        text = template.text or ""
        conversions = [match[1] for match in CONVERSION_RE.findall(text) if match[1]]
        parameters = [parameter.get("expression", "") for parameter in template.findall("Parameter")]
        if len(conversions) != len(parameters):
            problems.append(
                f"{rel(path)}: Template {text!r} has {len(conversions)} conversion(s) "
                f"but {len(parameters)} Parameter(s)"
            )
            continue
        for conversion, expression in zip(conversions, parameters):
            match = re.fullmatch(r"\[([A-Z][A-Z0-9_]*)\]", expression)
            if not match:
                continue
            source = match[1]
            if conversion in {"d", "f"} and source not in NUMERIC_SOURCES and source in SOURCES:
                problems.append(
                    f"{rel(path)}: Template {text!r} uses %{conversion} for [{source}], "
                    f"which is not a number"
                )
            if conversion == "s" and source in NUMERIC_SOURCES:
                problems.append(
                    f"{rel(path)}: Template {text!r} uses %s for [{source}], "
                    f"which is a number — use %d"
                )


# The icons, and the sizes tools/gen_assets.py draws them at: native resolution, so the renderer
# never has to scale them up. The heart is a 56 px drawing for its 28 px box (0.2.11) and the footsteps a
# 136 px drawing for their 68 px box (0.2.10) — twice the box, so the renderer shrinks a crisp
# image and a turned edge has no staircase;
# icon_weather_large is the 52 px copy the dark style's body uses, icon_weather_mono and
# icon_heart_mono are the monochrome twins style 3 draws with, icon_copilot is the user's own
# mark, cropped to 56 px and halved into the 34 px box at 9 o'clock, and icon_bubble is the 68 px
# speech bubble halved into its 34 px box (0.2.9). Twelve drawables in all.
ICON_SIZES = {"icon_heart": 56, "icon_steps": 136, "icon_heart_mono": 56,
              "icon_weather": 48, "icon_weather_large": 52,
              "icon_weather_mono": 48, "icon_bell": 16, "icon_copilot": 56,
              "icon_bubble": 68}

# The round glass: the device crops everything outside this circle around the canvas centre, while
# the preview in docs/ is a full square and would happily show it. CANVAS is the square the face is
# laid out on, which is also the box a full-canvas PartDraw spans — and so the size its normalized
# pivot is scaled by.
CANVAS = 450
BEZEL_CENTER = (225, 225)
BEZEL_RADIUS = 222

# The style switch both sides of the document have to agree on.
STYLE_CONFIGURATION = "style"
STYLE_OPTIONS = ("dark", "dev", "mono")

# The two dashboard styles share one layout and differ only in ink. Their parts carry a prefix, so
# the same checks can run against both: "dev_" for GitHub Dev, "mono_" for GitHub Dev Mono.
STYLE2_PREFIXES = {"dev": "GitHub Dev", "mono": "GitHub Dev Mono"}

# Parts of the dark style that belong to the bright face only: each must be invisible in AMBIENT.
METRIC_PARTS = ("battery_gauge", "battery_gauge_mid", "battery_gauge_low",
                "battery", "battery_mid", "battery_low",
                "copilot_icon", "bubble_icon", "notifications",
                "heart_icon", "heart_rate", "steps_icon", "steps",
                "weather_icon", "weather_temp", "weather_icon_off", "weather_none")

# The motions 0.2.6 added (0.2.7 moved them onto wall-clock time), per style: (style id, part
# name, tag, Transform targets). Each one is a Transform whose value reads the continuous clock
# ([SECOND] + [MILLISECOND] / 1000.0) — the Copilot bubble drifting ±2 px, the footsteps rocking
# ±10 degrees, the hearts pulsing 1.0 <-> 1.15. The Watch 7 runtime does not loop an <Animation>
# on its own without a data change, so none of them may carry one.
#
# The far end of the two bezel motions is what check_dark_bezel holds against the r = 222 glass and
# the mark's hairline: a heart swells to 1.15x about its box centre, and the footsteps turn to
# 141 + 180 ± 10 degrees about theirs.
HEART_PULSE_SCALE = 1.15
STEPS_ROCK_DEGREES = 10.0
MOTIONS = (
    ("dark", "notification_bubble", "Group", ("y",)),
    ("dark", "steps_icon", "PartImage", ("angle",)),
    ("dark", "heart_icon", "PartImage", ("scaleX", "scaleY")),
    ("dev", "dev_steps_icon", "PartImage", ("angle",)),
    ("dev", "dev_heart_icon", "PartImage", ("scaleX", "scaleY")),
    ("mono", "mono_steps_icon", "PartImage", ("angle",)),
    ("mono", "mono_heart_icon", "PartImage", ("scaleX", "scaleY")),
)

# Every live charge on the face. Each one has to carry a [BATTERY_PERCENT] Transform on its bar;
# mono has a single gauge — its silver ramp leaves no room for a warning ink — so the amber and low
# copies exist only for Octocat Dark and GitHub Dev.
BATTERY_GAUGES = ("battery_gauge", "battery_gauge_mid", "battery_gauge_low",
                  "dev_battery_gauge", "dev_battery_gauge_mid", "dev_battery_gauge_low",
                  "mono_battery_gauge")

# The three steps a charge is read in, and the ink each one draws with: the darkest first, because a
# Condition picks the first Compare that holds. GitHub Dev Mono is not in this table: one hue would
# break the only thing that style is.
BATTERY_STEPS = (("#e57373", "[BATTERY_PERCENT] <= 20"),
                 ("#e5b85c", "[BATTERY_PERCENT] <= 50"),
                 ("#5ec27e", None))            # None: the Default branch, everything above 50 %

# Parts of a dashboard (by role, without its prefix) that belong to the bright face only.
STYLE2_BRIGHT_ROLES = (
    "battery_gauge", "battery_gauge_mid", "battery_gauge_low",
    "battery", "battery_mid", "battery_low", "battery_label",
    "weather_icon", "weather_temp", "weather_condition", "weather_range",
    "weather_icon_off", "weather_none", "weather_note",
    "date", "rule", "steps_icon", "steps", "heart_icon", "heart",
    "code_1", "code_2", "code_3", "code_4", "code_5",
    "notify_pill", "bell", "alerts_count", "alerts_label",
    "terminal", "terminal_text",
)

# Parts that carry their own AMBIENT twin instead of leaving, by role: (bright, dim).
STYLE2_AMBIENT_TWINS = (("date", "date_ambient"), ("clock_colon", "clock_colon_ambient"))

# The palette each dashboard is allowed to use. The colours live in tools/gen_assets.py so the
# picture and the wrist cannot drift apart: GitHub Dev draws with 0.2.2's softened sage set, GitHub
# Dev Mono with the silver ramp that replaced every hue.
STYLE2_PALETTES = {
    "dev": ("DEV_TEXT", "DEV_TEXT_SECOND", "DEV_TEXT_TERTIARY", "DEV_SAGE", "DEV_SAGE_LIGHT",
            "DEV_SAGE_DEEP", "DEV_BLUE", "DEV_PURPLE", "DEV_CODE_INK", "DEV_SILVER", "DEV_PANEL",
            "DEV_PANEL_EDGE", "DEV_ALERT", "DEV_AMBER"),
    "mono": ("MONO_TEXT", "MONO_TEXT_SECOND", "MONO_TEXT_TERTIARY", "MONO_SILVER", "MONO_DIM",
             "DEV_PANEL", "DEV_PANEL_EDGE"),
}
# Colours 0.2.1 used that must not come back: they glare on an AMOLED.
DEV_BANNED_INKS = {
    "#ffffff": "pure white is the harsh tone 0.2.2 replaced with #DCE3EC",
    "#22c55e": "the neon green 0.2.2 replaced with #4EA86E / #5EC27E",
    "#34d399": "the neon green 0.2.2 replaced with #4EA86E / #5EC27E",
    "#5eead4": "the mint 0.2.2 replaced with the sage greens",
}


def _hex_ink(value: str) -> str:
    """#FFRRGGBB (the form the watch face XML uses) as #rrggbb."""
    digits = value.strip().lower().lstrip("#")
    return "#" + (digits[2:] if len(digits) == 8 else digits)


def check_style2_palette(problems: list[str], watchface: Path, style: str) -> None:
    """Each dashboard has to be drawn with its own palette, and nothing else.

    GitHub Dev draws with 0.2.2's softened sage set — no pure white, none of 0.2.1's neons. GitHub
    Dev Mono draws with the silver ramp, so any colour that survives there is a hue that should
    have been taken out.
    """
    label = STYLE2_PREFIXES[style]
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:  # Pillow or numpy missing: nothing to compare against
        print(f"note: skipped the {label} palette check ({exc})")
        return

    allowed = {"#%02x%02x%02x" % tuple(getattr(gen_assets, name))
               for name in STYLE2_PALETTES[style]}
    option = _style_options(ET.parse(watchface).getroot()).get(style)
    if option is None:
        return  # reported by the layout check

    seen = 0
    for element in option.iter():
        for attribute in ("color", "fillColor"):
            value = element.get(attribute)
            if not value:
                continue
            seen += 1
            ink = _hex_ink(value)
            name = element.get("name") or element.tag
            if ink in DEV_BANNED_INKS:
                problems.append(
                    f"watchface.xml: {label} {name} draws in {ink} — {DEV_BANNED_INKS[ink]}"
                )
            elif ink not in allowed:
                problems.append(
                    f"watchface.xml: {label} {name} draws in {ink}, which is not part of its "
                    f"palette {sorted(allowed)}"
                )
    if seen == 0:
        problems.append(f"watchface.xml: the {label} style declares no colours at all")

    if style == "mono":
        # A monochrome face cannot borrow the colour artwork or the colour icons: pasting one back
        # in would leave a single warm shape on an otherwise silver wrist.
        silver_assets = {"bg_octocat_dev_mono", "icon_weather_mono", "icon_heart_mono",
                         "icon_steps", "icon_bell"}
        for image in option.iter("Image"):
            name = image.get("resource", "")
            if name and name not in silver_assets:
                problems.append(
                    f"watchface.xml: GitHub Dev Mono draws {name}, which is not one of its "
                    f"monochrome assets {sorted(silver_assets)}"
                )


def check_style2_artwork(problems: list[str], style: str) -> None:
    """The artwork in the APK has to be the toned-down source — and, for mono, its silver copy."""
    try:
        from PIL import Image
        import numpy as np
    except ImportError:
        return
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:
        print(f"note: skipped the {STYLE2_PREFIXES[style]} artwork check ({exc})")
        return

    name = MONO_MARK if style == "mono" else DEV_MARK
    artwork = DRAWABLE / f"{name}.png"
    if not artwork.exists() or not gen_assets.DEV_SOURCE.exists():
        return  # reported by the canvas check

    with Image.open(gen_assets.DEV_SOURCE) as source:
        toned = gen_assets.tone_down(
            source.convert("RGB").resize((450, 450), Image.Resampling.LANCZOS))
    expected = np.asarray(gen_assets.mono_tone(toned) if style == "mono" else toned).astype(int)
    with Image.open(artwork) as image:
        actual = np.asarray(image.convert("RGB")).astype(int)

    difference = float(np.abs(actual - expected).mean())
    if difference > 2.0:
        source_note = ("the monochrome copy of the toned-down art/octocat-dev-source.png"
                       if style == "mono" else "the toned-down art/octocat-dev-source.png")
        problems.append(
            f"{name}.png: differs from {source_note} by {difference:.1f} levels per channel on "
            "average — regenerate it with tools/gen_assets.py so the artwork keeps its tone"
        )

    if style == "mono":
        # True monochrome: the two colour channels that were scaled apart must not be able to
        # reintroduce a hue. Red is the dimmest of the three factors, blue the brightest.
        with Image.open(artwork) as image:
            pixels = np.asarray(image.convert("RGB")).astype(int)
        if not (pixels[..., 2] >= pixels[..., 0]).all():
            problems.append(
                f"{name}.png: has pixels where blue sits below red, so it is not the cool silver "
                "copy of the artwork"
            )


def check_canvas_assets(problems: list[str]) -> None:
    """The marks must be the 450 x 450 canvas, the dark field must stay black, and the README
    mockups must be the Galaxy Watch 7 frame tools/gen_assets.py draws around those canvases."""
    try:
        from PIL import Image
        import numpy as np
    except ImportError:  # Pillow is only needed for this check
        return

    for relative in (f"app/src/main/res/drawable-nodpi/{MARK}.png",
                     f"app/src/main/res/drawable-nodpi/{DEV_MARK}.png",
                     f"app/src/main/res/drawable-nodpi/{MONO_MARK}.png",
                     "app/src/main/res/drawable-nodpi/preview.png"):
        path = ROOT / relative
        if not path.exists():
            problems.append(f"{relative}: missing")
            continue
        with Image.open(path) as image:
            if image.size != (450, 450):
                problems.append(f"{relative}: {image.size[0]} x {image.size[1]}, not 450 x 450")

    mark = DRAWABLE / f"{MARK}.png"
    if not mark.exists():
        return

    with Image.open(mark) as image:
        pixels = np.array(image.convert("RGB"))

    black = float(((pixels == 0).all(axis=2)).mean())
    if black < 0.5:
        problems.append(
            f"{MARK}.png: only {black:.0%} of the canvas is pure #000000; "
            "the field around the mark should stay black on an OLED"
        )

    ring = np.concatenate([
        pixels[:EDGE_RING].reshape(-1, 3), pixels[-EDGE_RING:].reshape(-1, 3),
        pixels[:, :EDGE_RING].reshape(-1, 3), pixels[:, -EDGE_RING:].reshape(-1, 3),
    ])
    if not (ring == 0).all():
        problems.append(
            f"{MARK}.png: the outer {EDGE_RING} px are not pure #000000 — a light ring from the "
            "source artwork is showing at the edge of the watch face"
        )

    fill = int((np.abs(pixels.astype(int) - np.array(MARK_FILL)).sum(axis=2) == 0).sum())
    if fill < 20000:
        problems.append(
            f"{MARK}.png: only {fill} px of the #{MARK_FILL[0]:02X}{MARK_FILL[1]:02X}"
            f"{MARK_FILL[2]:02X} silhouette fill — the mark looks incomplete"
        )

    for name, side in ICON_SIZES.items():
        icon = DRAWABLE / f"{name}.png"
        if not icon.exists():
            problems.append(f"{rel(icon)}: missing")
            continue
        with Image.open(icon) as image:
            if image.size != (side, side):
                problems.append(f"{rel(icon)}: {image.size[0]} x {image.size[1]}, not {side} x {side}")


def check_readme_mockups(problems: list[str]) -> None:
    """docs/preview*.png have to be the Galaxy Watch 7 frame, with the real face behind its glass.

    These are the pictures the READMEs and GitHub Pages show, and they are not what the watch draws
    — so the check is about the frame: the mockup's size and transparent background come from
    tools/gen_assets.py, the same 450 x 450 canvas the picker gets sits inside the glass, and the
    case ring is really there. A hand-edited or stale README picture fails here, which is what keeps
    the front page honest about the face.
    """
    try:
        from PIL import Image
        import numpy as np
    except ImportError:
        return
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:
        print(f"note: skipped the README mockup check ({exc})")
        return

    side = gen_assets.MOCKUP
    centre = side / 2.0
    offset = gen_assets.MOCKUP_SCREEN_OFFSET
    # A few pixels inside the glass edge, clear of the polished rim the mockup draws over it.
    glass = gen_assets.MOCKUP_SCREEN_RADIUS - 6
    yy, xx = np.mgrid[0:side, 0:side]
    inside = (xx - centre) ** 2 + (yy - centre) ** 2 <= glass ** 2
    box = (slice(offset, offset + 450), slice(offset, offset + 450))
    inside_screen = inside[box]

    with Image.open(DRAWABLE / "preview.png") as image:
        face = np.asarray(image.convert("RGB")).astype(int)

    for relative in README_PREVIEWS:
        path = ROOT / relative
        if not path.exists():
            problems.append(f"{relative}: missing")
            continue
        with Image.open(path) as image:
            if image.size != (side, side):
                problems.append(
                    f"{relative}: {image.size[0]} x {image.size[1]}, not the {side} x {side} Galaxy "
                    "Watch 7 mockup tools/gen_assets.py draws"
                )
                continue
            if image.mode != "RGBA":
                problems.append(
                    f"{relative}: {image.mode}, not RGBA — the mockup has to sit on a transparent "
                    "background so it works on GitHub's light theme and on its dark one"
                )
            mockup = np.asarray(image.convert("RGBA")).astype(int)

        if mockup[..., 3][[0, 0, -1, -1], [0, -1, 0, -1]].any():
            problems.append(f"{relative}: the corners are not transparent, so the round case is "
                            "sitting on a filled square")

        # The case has to be there: a ring of metal between the glass and the transparent background.
        samples = [(int(round(centre + r * math.sin(math.radians(a)))),
                    int(round(centre - r * math.cos(math.radians(a)))))
                   for r in (gen_assets.MOCKUP_SCREEN_RADIUS + 14,) for a in (0, 90, 180, 270)]
        if not all(mockup[y, x, 3] == 255 for x, y in samples):
            problems.append(
                f"{relative}: the case is not drawn around the glass, so the mockup is the bare face "
                "on a transparent canvas"
            )

        if not (mockup[box][..., 3][inside_screen] == 255).all():
            problems.append(f"{relative}: part of the glass is transparent, so the face behind it "
                            "is not drawn")

        # docs/preview.png frames the dark style, the one face that also exists as a PNG in the APK:
        # what shows through its glass has to be exactly that canvas, or the picture lies.
        if relative == "docs/preview.png":
            screen = mockup[box][..., :3]
            difference = float(np.abs(screen[inside_screen] - face[inside_screen]).mean())
            if difference > 3.0:
                problems.append(
                    f"{relative}: the face inside the glass differs from "
                    f"drawable-nodpi/preview.png by {difference:.1f} levels per channel on average — "
                    "regenerate the mockups with tools/gen_assets.py"
                )


def check_no_orphans(problems: list[str], texts: dict[Path, str]) -> None:
    """Every drawable the APK carries should be something the watch face actually draws."""
    used = set()
    for text in texts.values():
        used.update(name for name in re.findall(r'resource="([^"@\[]+)"', text))
        used.update(name for kind, name in REF_RE.findall(text) if kind == "drawable")
    for entry in sorted(p for p in DRAWABLE.iterdir() if p.is_file()):
        if entry.stem not in used:
            problems.append(
                f"{rel(entry)}: not referenced by any resource attribute; "
                "delete it or wire it in"
            )


def _style_options(root: ET.Element) -> dict[str, ET.Element]:
    """The ListOption the Scene draws for each style id."""
    options: dict[str, ET.Element] = {}
    for configuration in root.iter("ListConfiguration"):
        if configuration.get("id") != STYLE_CONFIGURATION:
            continue
        for option in configuration.findall("ListOption"):
            options[option.get("id", "")] = option
    return options


def _named_parts(option: ET.Element) -> dict[str, ET.Element]:
    """Every named part inside one style, by name."""
    return {element.get("name", ""): element for element in option.iter()
            if element.tag in {"PartText", "PartImage", "PartDraw"} and element.get("name")}


def _box(element: ET.Element) -> tuple[int, int, int, int]:
    return tuple(int(round(float(element.get(attribute, 0))))
                 for attribute in ("x", "y", "width", "height"))  # type: ignore[return-value]


def _compare_boxes(problems: list[str], parts: dict[str, ET.Element],
                   expected: dict[str, tuple[int, int, int, int]], label: str) -> None:
    for name, box in expected.items():
        element = parts.get(name)
        if element is None:
            problems.append(f"watchface.xml: the {label} style has no {name} part, "
                            "so the preview cannot match it")
            continue
        actual = _box(element)
        if actual != tuple(box):
            problems.append(
                f"watchface.xml: {label} {name} is at {actual}, but tools/gen_assets.py draws "
                f"the preview from {tuple(box)}"
            )


def check_step_format(problems: list[str], watchface: Path) -> None:
    """Every step count reads with thousands separators, and the dark arc has room for them.

    GitHub Dev and GitHub Dev Mono have always formatted [STEP_COUNT] as numberFormat("#,###", ...)
    behind a %s template; 0.2.8 brings the dark style's curved count into line, so 4662 reads
    4,662. The dark steps arc then has to be long enough for the widest reading it is sized for —
    five digits and a comma (14,662). 0.2.10 draws the dark count at 36 px (was 24), so the arc is
    measured against the steps font size. The width comes from the same font the face ships, at
    the size the preview draws, so a narrower arc or a smaller font is caught here.
    """
    options = _style_options(ET.parse(watchface).getroot())
    wanted = 'numberFormat("#,###",[STEP_COUNT])'
    for style, label, part in (("dark", "Octocat Dark", "steps"),
                               ("dev", "GitHub Dev", "dev_steps"),
                               ("mono", "GitHub Dev Mono", "mono_steps")):
        option = options.get(style)
        if option is None:
            continue  # reported by the layout check
        element = _named_parts(option).get(part)
        if element is None:
            continue  # reported by the layout check
        template = next(element.iter("Template"), None)
        if template is None:
            problems.append(f"watchface.xml: the {label} {part} has no Template, so no count is drawn")
            continue
        text = (template.text or "").strip()
        parameters = [parameter.get("expression", "").replace(" ", "")
                      for parameter in template.findall("Parameter")]
        if text != "%s" or parameters != [wanted]:
            problems.append(
                f"watchface.xml: the {label} {part} draws {text!r} with {parameters}, expected "
                "'%s' with numberFormat(\"#,###\", [STEP_COUNT]) so the count carries its "
                "thousands separators"
            )

    dark = options.get("dark")
    if dark is None:
        return
    if _named_parts(dark).get("steps") is None:
        return
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        import gen_assets
        from PIL import ImageFont
    except Exception as exc:  # Pillow missing: nothing to measure with
        print(f"note: skipped the Octocat Dark steps arc check ({exc})")
        return
    font = ImageFont.truetype(str(RES / "font/mplus_rounded_bold.ttf"), gen_assets.SIZES["steps_bezel"])
    start, end = gen_assets.STEPS_ARC
    span = abs(end - start)
    widest = "14,662"          # five digits with a thousands comma
    degrees = math.degrees(font.getlength(widest) / gen_assets.RING_RADIUS)
    if degrees > span:
        problems.append(
            f"watchface.xml: the Octocat Dark steps arc {start}-{end} degrees spans {span} deg at "
            f"r = {gen_assets.RING_RADIUS}, but {widest} needs {degrees:.1f} deg at "
            f"{gen_assets.SIZES['steps_bezel']} px — the last digits would be cut off"
        )


def check_heart_arc(problems: list[str], watchface: Path) -> None:
    """The dark heart rate arc has to hold three digits and line up with the heart beside it.

    0.2.12 puts the 30 px heart rate back on the shared r = 200 TextCircular (width 400) and the
    heart at r = 200 (width 384 of 0.2.11 had pulled the digits inward on the wrist). Two numbers
    make that work: the arc spans enough degrees for the widest three-digit reading (100-199,
    57 px, 16.3 deg at r = 200), and the ink band the glyphs fill is centred on the radius the
    heart icon rides at (r = 200) — the preview's line middle sits about 1.5 px inside the digit
    ink centre, so a drift of more than 2 px means the two would read off one another again, the
    way the user caught in 0.2.10 and 0.2.11. The band and the font are measured from the same
    drawing tools/gen_assets.py previews.
    """
    options = _style_options(ET.parse(watchface).getroot())
    dark = options.get("dark")
    if dark is None:
        return
    if _named_parts(dark).get("heart_rate") is None:
        return
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        import gen_assets
        from PIL import ImageFont
    except Exception as exc:
        print(f"note: skipped the Octocat Dark heart rate arc check ({exc})")
        return
    font = ImageFont.truetype(str(RES / "font/mplus_rounded_bold.ttf"),
                              gen_assets.SIZES["heart_bezel"])
    start, end = gen_assets.HEART_ARC
    span = abs(end - start)
    widest = "100"          # 100-199: the digits are tabular, so 100 is the widest reading
    degrees = math.degrees(font.getlength(widest) / gen_assets.HEART_RING_RADIUS)
    if degrees > span:
        problems.append(
            f"watchface.xml: the Octocat Dark heart rate arc {start}-{end} degrees spans {span} deg "
            f"at r = {gen_assets.HEART_RING_RADIUS}, but {widest} needs {degrees:.1f} deg at "
            f"{gen_assets.SIZES['heart_bezel']} px — the last digits would be cut off"
        )
    try:
        inner_radius, outer_radius = _arc_ink_band(
            widest, gen_assets.SIZES["heart_bezel"], "CLOCKWISE", gen_assets.HEART_ARC,
            gen_assets.HEART_RING_RADIUS)
    except Exception as exc:
        print(f"note: skipped the Octocat Dark heart rate alignment check ({exc})")
        return
    centreline = (inner_radius + outer_radius) / 2.0
    if abs(centreline - gen_assets.METRIC_ICON_RADIUS) > 2.0:
        problems.append(
            f"watchface.xml: Octocat Dark heart_rate glyphs fill r = {inner_radius:.1f} to "
            f"{outer_radius:.1f} (centre r = {centreline:.1f}), but heart_icon rides at "
            f"r = {gen_assets.METRIC_ICON_RADIUS} — the heart and its figure would sit on "
            "different centrelines"
        )


def check_user_configurations(problems: list[str], watchface: Path) -> None:
    """The style switch is only offered when both sides of the document agree on it."""
    tree = ET.parse(watchface)
    root = tree.getroot()

    declared = [element for element in root.findall("UserConfigurations/ListConfiguration")
                if element.get("id") == STYLE_CONFIGURATION]
    if not declared:
        problems.append(
            f"watchface.xml: no UserConfigurations/ListConfiguration id=\"{STYLE_CONFIGURATION}\", "
            "so the watch would offer no style to pick"
        )
        return

    declaration = declared[0]
    option_ids = [option.get("id", "") for option in declaration.findall("ListOption")]
    if sorted(option_ids) != sorted(STYLE_OPTIONS):
        problems.append(
            f"watchface.xml: the style configuration offers {option_ids}, expected "
            f"{list(STYLE_OPTIONS)}"
        )
    if declaration.get("defaultValue") not in option_ids:
        problems.append(
            f"watchface.xml: the style defaultValue {declaration.get('defaultValue')!r} is not "
            f"one of {option_ids}"
        )
    if not declaration.get("displayName"):
        problems.append("watchface.xml: the style configuration has no displayName")
    for option in declaration.findall("ListOption"):
        if not option.get("displayName"):
            problems.append(
                f"watchface.xml: style option {option.get('id')!r} has no displayName, so the "
                "customization screen would show an empty row"
            )

    drawn = _style_options(root)
    if sorted(drawn) != sorted(option_ids):
        problems.append(
            f"watchface.xml: the Scene draws options {sorted(drawn)}, but UserConfigurations "
            f"declares {sorted(option_ids)} — they have to be the same ids"
        )


def check_dark_layout(problems: list[str], watchface: Path) -> None:
    """The dark style: the preview is only honest while it uses the same boxes as the XML."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets  # the layout constants the preview is drawn from
    except Exception as exc:  # Pillow or numpy missing: nothing to compare against
        print(f"note: skipped the preview/layout check ({exc})")
        return

    tree = ET.parse(watchface)
    options = _style_options(tree.getroot())
    dark = options.get("dark")
    if dark is None:
        problems.append("watchface.xml: no ListOption id=\"dark\", so the Octocat Dark style "
                        "is missing")
        return

    parts = _named_parts(dark)

    # The charge left the rim in 0.2.5: the static battery icon the style carried up to 0.2.3 would
    # draw a second, dead battery beside the live gauge between the ears.
    for image in dark.iter("Image"):
        if image.get("resource") == "icon_battery":
            problems.append("watchface.xml: the dark style still draws icon_battery; 0.2.5 makes the "
                            "charge a live PartDraw gauge between the ears")

    _compare_boxes(problems, parts, {
        "octocat": (0, 0, 450, 450),
        "date": gen_assets.DATE_BOX,
        "weather_icon": gen_assets.WEATHER_ICON_BOX,
        "weather_icon_off": gen_assets.WEATHER_ICON_BOX,
        "weather_temp": gen_assets.WEATHER_TEMP_BOX,
        "weather_none": gen_assets.WEATHER_TEMP_BOX,
        "battery_gauge": gen_assets.CIRCULAR_PART_BOX,
        "battery_gauge_mid": gen_assets.CIRCULAR_PART_BOX,
        "battery_gauge_low": gen_assets.CIRCULAR_PART_BOX,
        "battery": gen_assets.HEAD_BATTERY_TEXT_BOX,
        "battery_mid": gen_assets.HEAD_BATTERY_TEXT_BOX,
        "battery_low": gen_assets.HEAD_BATTERY_TEXT_BOX,
        "copilot_icon": gen_assets.COPILOT_ICON_BOX,
        "bubble_icon": gen_assets.BUBBLE_ICON_BOX,
        "notifications": gen_assets.NOTIFICATIONS_BOX,
        "heart_icon": gen_assets.HEART_ICON_BOX,
        "steps_icon": gen_assets.STEPS_ICON_BOX,
        "heart_rate": gen_assets.CIRCULAR_PART_BOX,
        "steps": gen_assets.CIRCULAR_PART_BOX,
    }, "Octocat Dark")

    # The clock line is a TimeText child, which carries no name: compare it by its box.
    clock_boxes = [
        tuple(int(t.get(attribute, 0)) for attribute in ("x", "y", "width", "height"))
        for t in dark.iter("TimeText")
    ]
    if gen_assets.TIME_BOX not in clock_boxes:
        problems.append(
            f"watchface.xml: no TimeText at the clock box {gen_assets.TIME_BOX} the preview uses"
        )

    # The curved values: the preview bends them on the ring tools/gen_assets.py draws them on, so
    # the centre, the size of the circle and each arc have to be the same numbers. Since 0.2.5 only
    # the heart rate and the steps curve — the charge and the Copilot count sit upright.
    arcs = {
        "heart_rate": (gen_assets.HEART_ARC, "CLOCKWISE", gen_assets.HEART_RING_BOX),
        "steps": (gen_assets.STEPS_ARC, "COUNTER_CLOCKWISE", gen_assets.RING_BOX),
    }
    curved = {name for name, element in parts.items() if list(element.iter("TextCircular"))}
    if curved != set(arcs):
        problems.append(
            f"watchface.xml: the dark style curves {sorted(curved)}, but only {sorted(arcs)} "
            "belong on the ring — the charge and the notification count stand upright"
        )
    for name, (arc, direction, ring_box) in arcs.items():
        element = parts.get(name)
        if element is None:
            continue
        circulars = list(element.iter("TextCircular"))
        if not circulars:
            problems.append(f"watchface.xml: {name} has no TextCircular, so its value would not curve")
            continue
        circular = circulars[0]
        actual = (
            float(circular.get("centerX", -1)), float(circular.get("centerY", -1)),
            float(circular.get("startAngle", -1)), float(circular.get("endAngle", -1)),
            circular.get("direction"),
        )
        wanted = (float(gen_assets.CENTER_X), float(gen_assets.CENTER_Y),
                  float(arc[0]), float(arc[1]), direction)
        if actual != wanted:
            problems.append(
                f"watchface.xml: {name} curves at centerX/centerY/startAngle/endAngle/direction "
                f"{actual}, but tools/gen_assets.py draws the preview from {wanted}"
            )
        size = (float(circular.get("width", -1)), float(circular.get("height", -1)))
        wanted_size = (float(ring_box[2]), float(ring_box[3]))
        if size != wanted_size:
            problems.append(
                f"watchface.xml: {name} has a TextCircular of {size}, but the ring the preview "
                f"uses is {wanted_size} (r = {ring_box[2] / 2:g})"
            )

    # The two arcs carry different sizes since 0.2.10 (30 px heart rate, 36 px steps) on the same
    # r = 200 ring since 0.2.12, so each one is held to the size the preview draws its own text in.
    for name, wanted in (("heart_rate", gen_assets.SIZES["heart_bezel"]),
                         ("steps", gen_assets.SIZES["steps_bezel"])):
        element = parts.get(name)
        if element is None:
            continue
        font = next(element.iter("Font"), None)
        if font is None:
            continue
        actual = float(font.get("size", 0))
        if actual != float(wanted):
            problems.append(
                f"watchface.xml: {name} is set to {actual:g} px, but tools/gen_assets.py draws "
                f"its preview at {wanted} px"
            )

    # The heart and the footsteps have to be turned by the angle their ring position puts them at,
    # or the picture on the wrist and the picture in the READMEs face different ways.
    icon_angles = {"heart_icon": gen_assets.HEART_ICON_TURN,
                   "steps_icon": gen_assets.STEPS_ICON_TURN}
    for name, angle in icon_angles.items():
        element = parts.get(name)
        if element is None:
            continue
        actual = float(element.get("angle", 0)) % 360
        if abs(actual - angle % 360) > 0.01:
            problems.append(
                f"watchface.xml: {name} is turned {actual:g} degrees, but tools/gen_assets.py "
                f"turns the preview icon {angle % 360:g} degrees"
            )

    # The charge is a gauge between the ears: a cell, a terminal and a bar that follows
    # [BATTERY_PERCENT], drawn three times — green above 50 %, amber through the middle, red at
    # 20 % or below. At 12 o'clock there is no curve to follow, so none of the three is turned.
    for name in ("battery_gauge", "battery_gauge_mid", "battery_gauge_low"):
        gauge = [element for element in dark.iter("PartDraw")
                 if element.get("name") == name]
        if not gauge:
            problems.append(f"watchface.xml: the dark style has no {name} PartDraw, so its charge "
                            "would not be a live gauge")
            continue
        element = gauge[0]
        turn = float(element.get("angle", 0)) % 360
        if turn != 0.0:
            problems.append(
                f"watchface.xml: {name} is turned {turn:g} degrees, but the charge sits at "
                "12 o'clock between the ears, where there is no curve to follow"
            )
        shapes = [_box(shape) for shape in element.iter("RoundRectangle")]
        wanted_shapes = [gen_assets.HEAD_BATTERY_CELL, gen_assets.HEAD_BATTERY_NUB,
                         gen_assets.HEAD_BATTERY_FILL]
        if [tuple(round(float(value), 2) for value in shape) for shape in shapes] != \
                [tuple(round(float(value), 2) for value in shape) for shape in wanted_shapes]:
            problems.append(
                f"watchface.xml: {name} draws {shapes}, but tools/gen_assets.py draws the preview "
                f"gauge from {wanted_shapes}"
            )

    check_line_heights(problems, dark, "Octocat Dark", gen_assets.SIZES)


def check_line_heights(problems: list[str], option: ET.Element, label: str,
                       preview_sizes: dict) -> None:
    """Every font has to be one the preview draws with, and every box one line tall for it."""
    sizes = {float(value) for value in preview_sizes.values()}
    for element in option.iter("Font"):
        size = float(element.get("size", 0))
        if size not in sizes:
            problems.append(
                f"watchface.xml: a {label} Font is set to {size:g} px, which tools/gen_assets.py "
                f"does not draw the preview with {sorted(sizes)}"
            )

    try:
        from PIL import ImageFont
    except ImportError:
        return
    for element in option.iter():
        if element.tag not in {"PartText", "TimeText"}:
            continue
        for font in element.iter("Font"):
            family = font.get("family")
            size = int(float(font.get("size", 0)))
            if not family or size <= 0:
                continue
            ttf = RES / f"font/{family}.ttf"
            if not ttf.exists():
                continue
            ascent, descent = ImageFont.truetype(str(ttf), size).getmetrics()
            height = int(float(element.get("height", 0)))
            if height < ascent + descent:
                problems.append(
                    f"watchface.xml: {label} {element.tag} "
                    f"{element.get('name') or element.get('format')} is {height} px tall but one "
                    f"line of {family} at {size} px needs {ascent + descent} px"
                )
            break


def check_style2_layout(problems: list[str], watchface: Path, style: str) -> None:
    """A dashboard style: every box, shape, angle, size and alignment is the preview's own.

    GitHub Dev and GitHub Dev Mono are one layout in two inks, so this runs twice: `style` picks
    the ListOption and its part prefix, and every number is compared with the same tables in
    tools/gen_assets.py — which is what keeps the two styles at identical coordinates.
    """
    label = STYLE2_PREFIXES[style]
    prefix = style + "_"
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:  # Pillow or numpy missing: nothing to compare against
        print(f"note: skipped the {label} layout check ({exc})")
        return

    tree = ET.parse(watchface)
    option = _style_options(tree.getroot()).get(style)
    if option is None:
        problems.append(f"watchface.xml: no ListOption id=\"{style}\", so the {label} style is "
                        "missing")
        return

    parts = _named_parts(option)

    # There is no header row any more. Only the artwork may start above the battery and the
    # weather; a text or icon part up there means something crept back into the freed space.
    for name, element in parts.items():
        # PartDraw parts span the canvas and carry absolute shape coordinates, so their own box
        # says nothing about where the ink is; the artwork is the canvas itself.
        if name == f"{prefix}bg" or element.tag == "PartDraw":
            continue
        top = _box(element)[1]
        if top < gen_assets.DEV_TOP_ROW_Y:
            problems.append(
                f"watchface.xml: {label} {name} starts at y = {top}, above the top row "
                f"(y = {gen_assets.DEV_TOP_ROW_Y}); the header was removed, so nothing but the "
                "artwork belongs there"
            )

    canvas_part = gen_assets.DEV_GAUGE_BOX   # a PartDraw's box: the whole canvas
    boxes = {
        "bg": (0, 0, 450, 450),
        "battery_gauge": canvas_part,
        "battery": gen_assets.DEV_BATTERY_BOX,
        "battery_label": gen_assets.DEV_BATTERY_LABEL_BOX,
        "weather_icon": gen_assets.DEV_WEATHER_ICON_BOX,
        "weather_temp": gen_assets.DEV_WEATHER_TEMP_BOX,
        "weather_condition": gen_assets.DEV_WEATHER_COND_BOX,
        "weather_range": gen_assets.DEV_WEATHER_RANGE_BOX,
        "weather_icon_off": gen_assets.DEV_WEATHER_ICON_BOX,
        "weather_none": gen_assets.DEV_WEATHER_TEMP_BOX,
        "weather_note": gen_assets.DEV_WEATHER_COND_BOX,
        "date": gen_assets.DEV_DATE_BOX,
        "date_ambient": gen_assets.DEV_DATE_BOX,
        "rule": canvas_part,
        "clock_colon": gen_assets.DEV_CLOCK_COLON_BOX,
        "clock_colon_ambient": gen_assets.DEV_CLOCK_COLON_BOX,
        "steps_icon": gen_assets.DEV_STEPS_ICON_BOX,
        "steps": gen_assets.DEV_STEPS_BOX,
        "heart_icon": gen_assets.DEV_HEART_ICON_BOX,
        "heart": gen_assets.DEV_HEART_BOX,
        "notify_pill": canvas_part,
        "bell": gen_assets.DEV_BELL_BOX,
        "alerts_count": gen_assets.DEV_NOTIFY_COUNT_BOX,
        "alerts_label": gen_assets.DEV_NOTIFY_LABEL_BOX,
        "terminal": canvas_part,
        "terminal_text": gen_assets.DEV_TERMINAL_BOX,
    }
    for index, box in enumerate(gen_assets.DEV_CODE_LINE_BOXES, start=1):
        boxes[f"code_{index}"] = box
    if style == "dev":
        # A charge at or below 20 % swaps the gauge and its figure for an #E57373 pair. GitHub Dev
        # Mono keeps its one silver gauge: that style has no hue to warn with.
        boxes["battery_gauge_low"] = canvas_part
        boxes["battery_low"] = gen_assets.DEV_BATTERY_BOX
    _compare_boxes(problems, parts, {f"{prefix}{role}": box for role, box in boxes.items()}, label)

    # The clock: the hour and the minute, each with its AMBIENT twin, in the boxes the preview
    # draws them in and turned the way the preview aligns them.
    time_texts = [(t.get("format"), t.get("align"), _box(t), t.get("alpha"))
                  for t in option.iter("TimeText")]
    wanted = [
        ("hh", gen_assets.DEV_CLOCK_ALIGN[0], tuple(gen_assets.DEV_CLOCK_HOUR_BOX), "255"),
        ("hh", gen_assets.DEV_CLOCK_ALIGN[0], tuple(gen_assets.DEV_CLOCK_HOUR_BOX), "0"),
        ("mm", gen_assets.DEV_CLOCK_ALIGN[1], tuple(gen_assets.DEV_CLOCK_MINUTE_BOX), "255"),
        ("mm", gen_assets.DEV_CLOCK_ALIGN[1], tuple(gen_assets.DEV_CLOCK_MINUTE_BOX), "0"),
    ]
    if time_texts != wanted:
        problems.append(
            f"watchface.xml: the {label} clock draws {time_texts}, but the preview is drawn "
            f"from {wanted}"
        )
    for text in option.iter("TimeText"):
        if text.get("hourFormat") != "24":
            problems.append(f"watchface.xml: a {label} TimeText does not say hourFormat=\"24\"")

    # The dashboards: the gauge, the rule under the date, the two pills and the bar.
    for role in ("battery_gauge", "battery_gauge_low"):
        gauge = parts.get(f"{prefix}{role}")
        if gauge is None:
            continue
        shapes = [_box(shape) for shape in gauge.iter("RoundRectangle")]
        wanted_shapes = [gen_assets.DEV_BATTERY_BODY, gen_assets.DEV_BATTERY_NUB,
                         gen_assets.DEV_BATTERY_FILL]
        if [tuple(shape) for shape in shapes] != [tuple(shape) for shape in wanted_shapes]:
            problems.append(
                f"watchface.xml: the {label} {role} draws {shapes}, but tools/gen_assets.py "
                f"draws the preview from {wanted_shapes}"
            )

    rule = parts.get(f"{prefix}rule")
    if rule is not None:
        lines = [[float(line.get(attribute, -1))
                  for attribute in ("startX", "startY", "endX", "endY")]
                 for line in rule.iter("Line")]
        if lines != [[float(value) for value in gen_assets.DEV_RULE]]:
            problems.append(
                f"watchface.xml: the {label} date rule runs {lines}, but tools/gen_assets.py "
                f"draws it from {gen_assets.DEV_RULE}"
            )

    if parts.get(f"{prefix}notify_pill") is not None:
        shapes = [_box(shape) for shape in parts[f"{prefix}notify_pill"].iter("RoundRectangle")]
        if [tuple(shape) for shape in shapes] != [tuple(gen_assets.DEV_NOTIFY_PILL)]:
            problems.append(
                f"watchface.xml: the {label} notification pill is {shapes}, but "
                f"tools/gen_assets.py draws it from {gen_assets.DEV_NOTIFY_PILL}"
            )

    if parts.get(f"{prefix}terminal") is not None:
        shapes = [_box(shape) for shape in parts[f"{prefix}terminal"].iter("RoundRectangle")]
        wanted_shapes = [gen_assets.DEV_TERMINAL_PILL, gen_assets.DEV_CURSOR, gen_assets.DEV_BAR]
        if [tuple(shape) for shape in shapes] != [tuple(shape) for shape in wanted_shapes]:
            problems.append(
                f"watchface.xml: the {label} terminal draws {shapes}, but tools/gen_assets.py "
                f"draws the preview from {wanted_shapes}"
            )

    # Alignment belongs to the layout too: the preview draws each line from the edge its Text
    # declares, so a mismatch here would make the picture lie about where the words sit.
    for role, align in gen_assets.ALIGN.items():
        element = parts.get(f"{prefix}{role}")
        if element is None:
            continue
        text = element.find("Text")
        actual = text.get("align", "START") if text is not None else None
        if actual != align:
            problems.append(
                f"watchface.xml: {prefix}{role} aligns {actual}, but tools/gen_assets.py draws "
                f"the preview {align}"
            )

    check_line_heights(problems, option, label, gen_assets.DEV_SIZES)


def _rotate(point: tuple[float, float], degrees: float,
            pivot: tuple[float, float]) -> tuple[float, float]:
    """A point turned clockwise by `degrees` about `pivot`, the way PartDraw's `angle` turns one."""
    radians = math.radians(degrees)
    dx, dy = point[0] - pivot[0], point[1] - pivot[1]
    return (pivot[0] + dx * math.cos(radians) - dy * math.sin(radians),
            pivot[1] + dx * math.sin(radians) + dy * math.cos(radians))


def _bezel_excess(point: tuple[float, float]) -> float:
    """How far past the round bezel a point sits (negative when it is still on the glass)."""
    dx = point[0] - BEZEL_CENTER[0]
    dy = point[1] - BEZEL_CENTER[1]
    return (dx * dx + dy * dy) ** 0.5 - BEZEL_RADIUS


def _mark_profile(name: str = MARK) -> dict[int, float]:
    """How far the mark's own ink reaches from the centre, per degree clockwise from 12.

    The dark style's read-out shares the rim with the mark, so a figure is only really clear of the
    ear or the arm when its inner edge sits outside the hairline at that angle. The profile is read
    from the PNG the watch draws rather than from a number in the layout, so a regenerated mark
    cannot quietly grow into the figures.
    """
    import numpy as np
    from PIL import Image

    with Image.open(DRAWABLE / f"{name}.png") as image:
        pixels = np.asarray(image.convert("RGB")).astype(int)
    ink = np.abs(pixels).sum(axis=2) > 6
    yy, xx = np.mgrid[0:pixels.shape[0], 0:pixels.shape[1]]
    radius = np.hypot(xx - BEZEL_CENTER[0], yy - BEZEL_CENTER[1])
    angle = np.degrees(np.arctan2(xx - BEZEL_CENTER[0], -(yy - BEZEL_CENTER[1]))) % 360

    profile: dict[int, float] = {}
    bins = np.floor(angle).astype(int) % 360
    for degree in range(360):
        selected = (bins == degree) & ink
        profile[degree] = float(radius[selected].max()) if selected.any() else 0.0
    return profile


def _steps_ink_extremes(x: int, y: int, width: int, height: int, turn: float,
                        profile: dict[int, float]) -> tuple[float, tuple[float, float],
                                                             tuple[float, float] | None]:
    """Turn icon_steps.png into its box the way the part is drawn, and find its worst points.

    The 68 px box of 0.2.10 is much larger than the drawing it holds: the two prints stay inside a
    circle of radius 34 px while the box corner sits 48 px out, so testing the empty corners would
    fail a placement the wrist actually shows well inside the glass. Instead this turns the very
    PNG the face draws by the part's `angle` and measures its ink pixels: how far the furthest
    reaches past the bezel (with that point) and which pixel comes closest to the mark's hairline
    (None when every ink pixel keeps at least 2 px clear).
    """
    from PIL import Image
    import numpy as np

    with Image.open(DRAWABLE / "icon_steps.png") as image:
        icon = image.convert("RGBA")
    turned = icon.rotate(-turn, resample=Image.Resampling.BICUBIC)
    if turned.size != (width, height):
        turned = turned.resize((width, height), Image.Resampling.LANCZOS)
    alpha = np.asarray(turned)[..., 3] > 16
    ys, xs = np.nonzero(alpha)
    if xs.size == 0:
        return -BEZEL_RADIUS, (float(x), float(y)), None
    px = x + xs.astype(float)
    py = y + ys.astype(float)
    dx = px - BEZEL_CENTER[0]
    dy = py - BEZEL_CENTER[1]
    radii = np.hypot(dx, dy)
    excess = radii - BEZEL_RADIUS
    furthest = int(excess.argmax())
    worst_bezel = (float(px[furthest]), float(py[furthest]))
    angles = (np.degrees(np.arctan2(dx, -dy)) % 360).astype(int)
    inks = np.array([profile.get(int(value), 0.0) for value in angles])
    candidates = np.nonzero(inks > 0)[0]
    if candidates.size == 0:
        return float(excess[furthest]), worst_bezel, None
    clearances = radii - inks
    closest = int(candidates[clearances[candidates].argmin()])
    worst_mark = (float(px[closest]), float(py[closest])) if clearances[closest] < 2.0 else None
    return float(excess[furthest]), worst_bezel, worst_mark


def _arc_ink_band(sample: str, size: int, direction: str,
                  arc: tuple[float, float], radius: float | None = None) -> tuple[float, float]:
    """The radial range a curved figure occupies, measured from the string the preview draws.

    Uses the same font and draw_arc_text the preview is built with, so the band widens or
    narrows with the font size instead of the fixed ±12 px guess the 24 px figures allowed.
    """
    from PIL import Image, ImageFont
    import numpy as np

    sys.path.insert(0, str(ROOT / "tools"))
    import gen_assets

    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    font = ImageFont.truetype(str(RES / "font/mplus_rounded_bold.ttf"), size)
    gen_assets.draw_arc_text(canvas, sample, font, (255, 255, 255), arc, direction,
                             radius if radius is not None else gen_assets.RING_RADIUS)
    alpha = np.asarray(canvas)[..., 3] > 16
    ys, xs = np.nonzero(alpha)
    radii = np.hypot(xs - BEZEL_CENTER[0], ys - BEZEL_CENTER[1])
    return float(radii.min()), float(radii.max())


def check_dark_bezel(problems: list[str], watchface: Path) -> None:
    """The dark style's figures have to sit on the glass and off the mark.

    The rim is split in two now — the heart rate coming down from 1 o'clock, the steps coming up
    from 6 — and 9 o'clock carries the Copilot mark, whose 34 px box gets close to the left ear and
    the tail. So each icon's box, each gauge shape and each arc's ink band is checked twice: inside
    the r = 222 circle the device crops to, and outside the mark's own hairline at the angles it
    covers. An icon's box is turned by its PartImage `angle` about its centre before its corners
    are tested — the way the wrist sees it — and at the far end of its motion: the heart at its
    1.15x beat and the steps at the 145 + 180 ± 10 degree end of their rock (0.2.12: 68 px steps,
    28 px heart at 61 degrees on r = 200; the 30 px heart rate curves on the same r = 200 ring). The
    steps' 68 px box is far larger than the drawing it holds, so
    its check turns the icon_steps.png the face draws and measures that ink against the glass
    and the mark instead of the empty corners of the box.
    """
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:
        print(f"note: skipped the Octocat Dark bezel check ({exc})")
        return

    option = _style_options(ET.parse(watchface).getroot()).get("dark")
    if option is None:
        return  # reported by the layout check
    parts = _named_parts(option)

    try:
        profile = _mark_profile()
    except Exception as exc:
        print(f"note: skipped the Octocat Dark bezel check ({exc})")
        return

    def clearance(name: str, point: tuple[float, float]) -> None:
        excess = _bezel_excess(point)
        if excess > 0:
            problems.append(
                f"watchface.xml: Octocat Dark {name} reaches {point}, {excess:.1f} px outside the "
                f"r = {BEZEL_RADIUS} bezel around {BEZEL_CENTER}, so the device would crop it"
            )
            return
        dx = point[0] - BEZEL_CENTER[0]
        dy = point[1] - BEZEL_CENTER[1]
        angle = int(math.degrees(math.atan2(dx, -dy)) % 360)
        ink = profile.get(angle, 0.0)
        if (dx * dx + dy * dy) ** 0.5 - ink < 2.0 and ink > 0:
            problems.append(
                f"watchface.xml: Octocat Dark {name} reaches {point}, which sits on the mark's "
                f"hairline — the ink reaches r = {ink:.0f} at {angle} degrees"
            )

    icons = {"heart_icon": gen_assets.HEART_ICON_BOX,
             "steps_icon": gen_assets.STEPS_ICON_BOX,
             "copilot_icon": gen_assets.COPILOT_ICON_BOX,
             "bubble_icon": gen_assets.BUBBLE_ICON_BOX}
    for name, box in icons.items():
        if name not in parts:
            continue  # reported by the layout check
        element = parts[name]
        x, y, width, height = _box(element)
        centre = (x + width / 2.0, y + height / 2.0)
        angle = float(element.get("angle", 0))
        # The corners of the box as the part turns it; the heart also swells on its beat, and the
        # footsteps rock ±10 degrees around their base angle.
        poses = [(angle, 1.0)]
        if name == "heart_icon":
            poses = [(angle, HEART_PULSE_SCALE)]
        elif name == "steps_icon":
            poses = [(angle + delta, 1.0)
                     for delta in (-STEPS_ROCK_DEGREES, 0.0, STEPS_ROCK_DEGREES)]
        for turn, scale in poses:
            if name == "steps_icon":
                # 0.2.10: measure the footsteps' own ink, not the corners of a box that is mostly
                # empty transparency.
                excess, worst_bezel, worst_mark = _steps_ink_extremes(x, y, width, height, turn,
                                                                      profile)
                if excess > 0:
                    clearance(name, worst_bezel)
                if worst_mark is not None:
                    clearance(name, worst_mark)
                continue
            half_w, half_h = width / 2.0 * scale, height / 2.0 * scale
            for corner in ((centre[0] - half_w, centre[1] - half_h),
                           (centre[0] + half_w, centre[1] - half_h),
                           (centre[0] - half_w, centre[1] + half_h),
                           (centre[0] + half_w, centre[1] + half_h)):
                clearance(name, _rotate(corner, turn, centre))

    # The charge's shapes are canvas coordinates, and at 12 o'clock nothing turns them; they are
    # still put through the same turn so a future `angle` cannot slip past unchecked.
    for gauge in option.iter("PartDraw"):
        name = gauge.get("name") or ""
        if not name.startswith("battery_gauge"):
            continue
        angle = float(gauge.get("angle", 0))
        pivot = (float(gauge.get("pivotX", 0.5)) * CANVAS,
                 float(gauge.get("pivotY", 0.5)) * CANVAS)
        for shape in gauge.iter("RoundRectangle"):
            x, y, width, height = _box(shape)
            for point in ((x, y), (x + width, y), (x, y + height), (x + width, y + height)):
                clearance(name, _rotate(point, angle, pivot))

    # The figures themselves: an arc's glyphs fill a band measured from the string the preview
    # draws — at 0.2.12 the 30 px heart rate digits on r = 200 reach r = 187 to 210 and the 36 px
    # steps digits reach r = 186 to 217 (tops facing in). Sampling the annulus between those radii
    # at 0.5 degree steps is enough to catch a digit running into an ear or past the glass.
    for name, arc, sample, size, direction, radius in (
            ("heart_rate", gen_assets.HEART_ARC, "100", gen_assets.SIZES["heart_bezel"], "CLOCKWISE",
             gen_assets.HEART_RING_RADIUS),
            ("steps", gen_assets.STEPS_ARC, "14,662", gen_assets.SIZES["steps_bezel"],
             "COUNTER_CLOCKWISE", gen_assets.RING_RADIUS)):
        if name not in parts:
            continue
        try:
            inner_radius, outer_radius = _arc_ink_band(sample, size, direction, arc, radius)
        except Exception as exc:
            print(f"note: skipped the Octocat Dark {name} arc band check ({exc})")
            continue
        low, high = min(arc), max(arc)
        angle = low
        while angle <= high + 1e-9:
            for radius in (inner_radius, (inner_radius + outer_radius) / 2.0, outer_radius):
                radians = math.radians(angle)
                clearance(name, (BEZEL_CENTER[0] + radius * math.sin(radians),
                                 BEZEL_CENTER[1] - radius * math.cos(radians)))
            angle += 0.5


def check_style2_bezel(problems: list[str], watchface: Path, style: str) -> None:
    """A dashboard read-out has to stay on the glass, not just in the square preview.

    The wrist crops to a circle of r = 222 around (225, 225) while docs/preview-dev*.png is a full
    square, so a box that pokes past the rim looks fine in the READMEs and loses its last glyphs on
    the watch. The battery cell already sits about 4 px inside it; the weather's 38 px temperature
    box is the tightest part of the top row, which is exactly the kind of nudge this catches.
    """
    label = STYLE2_PREFIXES[style]
    option = _style_options(ET.parse(watchface).getroot()).get(style)
    if option is None:
        return  # reported by the layout check

    for element in option.iter():
        name = element.get("name")
        if not name or element.tag not in {"PartText", "PartImage", "PartDraw"}:
            continue
        if element.tag == "PartDraw":
            # A PartDraw spans the canvas and places its ink with absolute coordinates, so what has
            # to stay on the glass is the shapes inside it, not the box around them.
            points: list[tuple[float, float]] = []
            for shape in element.iter():
                if shape.tag in {"RoundRectangle", "Rectangle"}:
                    x, y, width, height = _box(shape)
                    points += [(x, y), (x + width, y), (x, y + height), (x + width, y + height)]
                elif shape.tag == "Line":
                    points += [(float(shape.get("startX", 0)), float(shape.get("startY", 0))),
                               (float(shape.get("endX", 0)), float(shape.get("endY", 0)))]
        else:
            x, y, width, height = _box(element)
            if (x, y, width, height) == (0, 0, 450, 450):
                continue  # the artwork covers the canvas by design
            points = [(x, y), (x + width, y), (x, y + height), (x + width, y + height)]

        for point in points:
            excess = _bezel_excess(point)
            if excess > 0:
                problems.append(
                    f"watchface.xml: {label} {name} reaches {point}, {excess:.1f} px outside the "
                    f"r = {BEZEL_RADIUS} bezel around {BEZEL_CENTER}, so the device would crop it"
                )


def check_battery_gauge(problems: list[str], watchface: Path) -> None:
    """Every charge on the face has to be live: a bar driven by [BATTERY_PERCENT].

    The dark style's gauge sits between the ears, GitHub Dev draws one in the upper-left arc and
    GitHub Dev Mono one in the same place; each of them, and each colour copy of them, has to carry
    a Transform on the bar's width that really reads the charge.
    """
    tree = ET.parse(watchface)
    gauges = [element for element in tree.getroot().iter("PartDraw")
              if element.get("name") in BATTERY_GAUGES]
    if not gauges:
        return  # reported by the layout check

    for gauge in gauges:
        name = gauge.get("name")
        drivers = [transform.get("value", "") for transform in gauge.iter("Transform")
                   if transform.get("target") == "width"]
        if not drivers:
            problems.append(
                f"watchface.xml: {name} has no Transform on width, so the bar would sit at "
                "one fixed size and never follow the charge"
            )
            continue
        for value in drivers:
            if "[BATTERY_PERCENT]" not in value:
                problems.append(
                    f"watchface.xml: {name} drives its width with {value!r}, which does not "
                    "read [BATTERY_PERCENT]"
                )
            if "clamp(" not in value:
                problems.append(
                    f"watchface.xml: {name} width {value!r} has no clamp(), so an "
                    "out-of-range reading would draw outside the cell"
                )
                continue
            # clamp(value, min, max): the charge has to be the value, not one of the bounds, or the
            # bar would simply sit at a fixed width right next to a perfectly plausible number.
            first = _first_clamp_argument(value)
            if first is not None and "[BATTERY_PERCENT]" not in first:
                problems.append(
                    f"watchface.xml: {name} width {value!r} passes {first.strip()!r} as "
                    "clamp's value and the charge only as a bound — the bar would never move"
                )


def _first_clamp_argument(expression: str) -> str | None:
    """The value argument of the outermost clamp(), or None if the expression is not one."""
    start = expression.find("clamp(")
    if start < 0:
        return None
    depth = 0
    for index in range(start + "clamp(".__len__() - 1, len(expression)):
        character = expression[index]
        if character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth == 0:
                return None          # the clamp closes before any comma: not value/min/max
        elif character == "," and depth == 1:
            return expression[start + len("clamp("):index]
    return None


def check_battery_steps(problems: list[str], watchface: Path) -> None:
    """A charge has to read in three steps, and each step in its own ink.

    0.2.5 gave the charge a scale: red at 20 % or below, amber from 21 to 50 %, green above that, on
    the gauge's bar and on the figure beside it. WFF v2 has no colour Transform, so each step is a
    copy of the gauge inside one Condition, one Compare per step, and the Condition draws the first
    Compare that holds — which is why the darkest has to come first. This checks the branches, their
    order, the ink each one draws with, and that every branch carries both the live bar and the
    figure. GitHub Dev Mono is checked the other way round: it must have no such Condition at all.
    """
    options = _style_options(ET.parse(watchface).getroot())

    for style, label in (("dark", "Octocat Dark"), ("dev", "GitHub Dev")):
        option = options.get(style)
        if option is None:
            continue  # reported by the layout check

        found = []
        for condition in option.iter("Condition"):
            expressions = {element.get("name"): (element.text or "")
                           for element in condition.findall("Expressions/Expression")}
            compares = [compare for compare in condition.findall("Compare")]
            if any("[BATTERY_PERCENT]" in expressions.get(compare.get("expression", ""), "")
                   for compare in compares):
                found.append((condition, expressions, compares))

        if not found:
            problems.append(f"watchface.xml: {label} has no battery Condition, so its charge would "
                            "be a single ink and no warning at all")
            continue
        if len(found) > 1:
            problems.append(f"watchface.xml: {label} has {len(found)} battery Conditions; the three "
                            "steps belong in one, with one Compare each")
        condition, expressions, compares = found[0]

        wanted = [step for step in BATTERY_STEPS if step[1] is not None]
        if len(compares) != len(wanted):
            problems.append(
                f"watchface.xml: {label} compares the charge {len(compares)} time(s) "
                f"{[compare.get('expression') for compare in compares]}, but {len(wanted)} steps "
                "come before the Default (20 % and 50 %)"
            )
        for index, (compare, (ink, expression)) in enumerate(zip(compares, wanted)):
            name = compare.get("expression", "")
            if expressions.get(name, "").replace(" ", "") != expression.replace(" ", ""):
                problems.append(
                    f"watchface.xml: {label} battery Compare {index + 1} tests "
                    f"{expressions.get(name, '(nothing)')!r}, expected {expression!r} — the steps "
                    "are tried in order, darkest first"
                )

        branches = list(zip(compares, [step[0] for step in wanted]))
        default = condition.find("Default")
        if default is None:
            problems.append(f"watchface.xml: {label} has no Default branch, so a charge above "
                            "50 % would draw nothing at all")
        else:
            branches.append((default, BATTERY_STEPS[-1][0]))

        for branch, ink in branches:
            # The bar and the figure carry the step's ink. On Octocat Dark so does the rest of the
            # gauge — cell, terminal and all — while a dashboard keeps its silver cell, so there only
            # the bar and the figure are read.
            bar_inks = set()
            live_bars = []
            for element in branch.iter("RoundRectangle"):
                if any(transform.get("target") == "width" for transform in element.iter("Transform")):
                    live_bars.append(element)
                    bar_inks.update(_hex_ink(fill.get("color", ""))
                                    for fill in element.iter("Fill") if fill.get("color"))
            figure_inks = {_hex_ink(font.get("color", ""))
                           for font in branch.iter("Font") if font.get("color")}
            if not live_bars:
                problems.append(f"watchface.xml: a {label} charge step has no live bar")
            if style == "dark":
                bar_inks.update(_hex_ink(stroke.get("color", ""))
                                for element in branch.iter("RoundRectangle")
                                for stroke in element.iter("Stroke") if stroke.get("color"))
                bar_inks.update(_hex_ink(fill.get("color", ""))
                                for element in branch.iter("RoundRectangle")
                                for fill in element.iter("Fill") if fill.get("color"))
            if bar_inks | figure_inks != {ink}:
                problems.append(
                    f"watchface.xml: {label} draws the bar and figure of a charge step in "
                    f"{sorted(bar_inks | figure_inks) or ['(nothing)']}, expected {ink} only"
                )
            figures = [parameter for parameter in branch.iter("Parameter")
                       if parameter.get("expression") == "[BATTERY_PERCENT]"]
            if not figures:
                problems.append(f"watchface.xml: a {label} charge step has no percentage figure")

    mono = options.get("mono")
    if mono is not None:
        for condition in mono.iter("Condition"):
            if "BATTERY_PERCENT" in ET.tostring(condition, encoding="unicode"):
                problems.append("watchface.xml: GitHub Dev Mono branches its charge; that style has "
                                "one silver gauge and no hue to warn with")


def check_dark_notification_bubble(problems: list[str], watchface: Path) -> None:
    """The Copilot bubble speaks only for unread notifications.

    0.2.6 puts the bubble over the Copilot mark's head only while [UNREAD_NOTIFICATION_COUNT] is
    above zero. The Group notification_bubble therefore has to sit inside a Condition whose Compare
    tests `[UNREAD_NOTIFICATION_COUNT] > 0`, the Default branch (if any) must not draw it again, and
    both the bubble picture and its count have to live inside the Group — a stray copy outside would
    sit on the face with zero notifications and nothing to say.
    """
    dark = _style_options(ET.parse(watchface).getroot()).get("dark")
    if dark is None:
        return  # reported by the layout check

    groups = [group for group in dark.iter("Group")
              if group.get("name") == "notification_bubble"]
    if not groups:
        problems.append("watchface.xml: the dark style has no Group notification_bubble, so the "
                        "unread count has no bubble to sit in")
        return
    group = groups[0]

    inside = {id(element) for element in group.iter()}
    names_inside = {element.get("name") for element in group.iter()}
    for name in ("bubble_icon", "notifications"):
        if name not in names_inside:
            problems.append(f"watchface.xml: notification_bubble does not contain {name}, so the "
                            "bubble or its figure would not move with it")
    for element in dark.iter():
        if element.get("name") in ("bubble_icon", "notifications") and id(element) not in inside:
            problems.append(f"watchface.xml: {element.get('name')} sits outside notification_bubble, "
                            "so it would show even with zero notifications")
            break

    parents = {child: parent for parent in dark.iter() for child in parent}
    node, gate = group, None
    while node in parents:
        node = parents[node]
        if node.tag == "Condition":
            gate = node
            break
    if gate is None:
        problems.append("watchface.xml: notification_bubble is not inside a Condition, so it "
                        "would show even with zero notifications")
        return

    expressions = {element.get("name"): (element.text or "")
                   for element in gate.findall("Expressions/Expression")}
    gates = [compare for compare in gate.findall("Compare") if id(group) in
             {id(element) for element in compare.iter()}]
    if not gates:
        problems.append("watchface.xml: notification_bubble is not in a Compare branch of its "
                        "Condition, so the condition could not switch it on")
    else:
        expression = expressions.get(gates[0].get("expression", ""), "").replace(" ", "")
        if expression != "[UNREAD_NOTIFICATION_COUNT]>0":
            problems.append(
                "watchface.xml: notification_bubble is gated by "
                f"{expression or '(nothing)'!r}, expected '[UNREAD_NOTIFICATION_COUNT] > 0'"
            )
    default = gate.find("Default")
    if default is not None and id(group) in {id(element) for element in default.iter()}:
        problems.append("watchface.xml: notification_bubble is also drawn in the Condition's "
                        "Default, so it would sit on the face with zero notifications")

    # 0.2.9 shrinks the bubble to the Copilot mark's own 34 px width and the count to 14 px: the
    # bubble has to stay centred on the mark with its tail tip on the mark's top, and two digits
    # have to fit inside the pill with room to spare.
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
        from PIL import ImageFont
    except Exception as exc:
        print(f"note: skipped the Octocat Dark bubble size check ({exc})")
        return
    parts = _named_parts(dark)
    copilot = parts.get("copilot_icon")
    icon = parts.get("bubble_icon")
    if copilot is not None and icon is not None:
        copilot_box, bubble_box = _box(copilot), _box(icon)
        if bubble_box[2] != copilot_box[2]:
            problems.append(
                f"watchface.xml: bubble_icon is {bubble_box[2]} px wide, but copilot_icon is "
                f"{copilot_box[2]} px — 0.2.9 makes the bubble the mark's own width"
            )
        if abs((bubble_box[0] + bubble_box[2] / 2) - (copilot_box[0] + copilot_box[2] / 2)) > 0.5:
            problems.append(
                f"watchface.xml: bubble_icon is centred on x = "
                f"{bubble_box[0] + bubble_box[2] / 2:g}, not on the Copilot mark's centre x = "
                f"{copilot_box[0] + copilot_box[2] / 2:g}"
            )
        tail_tip = bubble_box[1] + gen_assets.BUBBLE_TAIL_TIP
        if abs(tail_tip - copilot_box[1]) > 1:
            problems.append(
                f"watchface.xml: the bubble tail tip lands at y = {tail_tip:g}, not on the top of "
                f"the Copilot mark at y = {copilot_box[1]}"
            )
    count = parts.get("notifications")
    if count is not None and icon is not None:
        font = count.find("Text/Font")
        size = int(float(font.get("size", 0))) if font is not None else 0
        if size > 0:
            width = ImageFont.truetype(str(RES / "font/mplus_rounded_bold.ttf"),
                                       size).getlength("12")
            interior = _box(icon)[2] - 2 * gen_assets.BUBBLE_STROKE
            if width > interior - 4:
                problems.append(
                    f"watchface.xml: two digits at {size} px are {width:g} px wide, but the pill's "
                    f"interior is only {interior} px — 0.2.9 keeps at least 2 px clear on each side"
                )


def check_motion(problems: list[str], watchface: Path) -> None:
    """Every motion the face carries has to run on wall-clock time, not on an Animation.

    0.2.6 drove its motions with a Transform sweeping [ANIMATION_VALUE] under a looping Animation,
    but the Watch 7 runtime does not loop that on its own without a data change, so the parts sat
    still. Since 0.2.7 each motion's Transform value has to read the continuous clock
    [SECOND] + [MILLISECOND] / 1000.0, and no <Animation> child may be left behind. Each of the
    motions is checked on every style that carries it.
    """
    tree = ET.parse(watchface)
    if next(tree.getroot().iter("Animation"), None) is not None:
        problems.append(
            "watchface.xml: an <Animation> child is still present; the Watch 7 runtime does not "
            "loop it on its own, so the motion has to read [SECOND] + [MILLISECOND] instead"
        )

    options = _style_options(tree.getroot())
    for style, name, tag, targets in MOTIONS:
        option = options.get(style)
        if option is None:
            continue  # reported by the layout check
        element = next((element for element in option.iter()
                        if element.tag == tag and element.get("name") == name), None)
        if element is None:
            problems.append(f"watchface.xml: the {style} style has no {name} {tag}, so its motion "
                            "is missing")
            continue
        transforms: dict[str, list[ET.Element]] = {}
        for transform in element.findall("Transform"):
            transforms.setdefault(transform.get("target", ""), []).append(transform)
        for target in targets:
            found = transforms.get(target)
            if not found:
                problems.append(f"watchface.xml: {name} has no Transform on {target}, so it does "
                                "not move")
                continue
            transform = found[0]
            value = transform.get("value", "")
            if "[ANIMATION_VALUE]" in value:
                problems.append(
                    f"watchface.xml: {name} {target} reads {value!r}, which sweeps "
                    "[ANIMATION_VALUE] — the runtime does not loop it on its own; read "
                    "([SECOND] + [MILLISECOND] / 1000.0) instead"
                )
            if "([SECOND]+[MILLISECOND]/1000.0)" not in value.replace(" ", ""):
                problems.append(
                    f"watchface.xml: {name} {target} reads {value!r}, which does not use the "
                    "continuous clock ([SECOND] + [MILLISECOND] / 1000.0), so it would stand still"
                )
            if list(transform):
                problems.append(
                    f"watchface.xml: {name} {target} Transform still has a child element; "
                    "0.2.7 motions read wall-clock time and must not carry <Animation>"
                )
            # An angle motion turns about the base the part already sits at (325 on the dark
            # footsteps, 0 on the two upright dashboards). A Transform that offsets from another
            # number would rock the icon around the wrong angle without the box check noticing.
            if target == "angle":
                element_angle = float(element.get("angle", 0)) % 360
                literal = re.match(r"\s*(-?\d+(?:\.\d+)?)\s*[+-]", value)
                base = float(literal.group(1)) % 360 if literal else 0.0
                if abs(base - element_angle) > 0.01:
                    problems.append(
                        f"watchface.xml: {name} angle Transform starts at {base:g} degrees, but "
                        f"the part is placed at angle {element_angle:g}"
                    )


def check_ambient(problems: list[str], watchface: Path) -> None:
    """Each style keeps only what is safe for always-on display.

    Octocat Dark leaves the dimmed mark, the date and the clock. A dashboard leaves the artwork at
    alpha 75 and the date and clock, and drops the whole read-out: a dashboard glowing through the
    night would burn in. The dim twins are per style — GitHub Dev keeps its sage colon, GitHub Dev
    Mono its silver ones.
    """
    tree = ET.parse(watchface)
    options = _style_options(tree.getroot())

    def hidden(element: ET.Element) -> bool:
        return any(variant.get("mode") == "AMBIENT" and variant.get("target") == "alpha"
                   and variant.get("value") == "0" for variant in element.findall("Variant"))

    def dimmed_to(element: ET.Element, value: str) -> bool:
        return any(variant.get("mode") == "AMBIENT" and variant.get("target") == "alpha"
                   and variant.get("value") == value for variant in element.findall("Variant"))

    dark = options.get("dark")
    if dark is not None:
        for element in dark.iter():
            if element.get("name") in METRIC_PARTS and not hidden(element):
                problems.append(
                    f"watchface.xml: {element.get('name')} has no AMBIENT Variant dropping alpha "
                    "to 0, so it would glow in always-on display"
                )
        mark = _named_parts(dark).get("octocat")
        if mark is not None and not dimmed_to(mark, "90"):
            problems.append(
                "watchface.xml: the Octocat Dark mark has no AMBIENT Variant at alpha 90, so the "
                "hairline would either glare or vanish in always-on display"
            )
        bubble = next((group for group in dark.iter("Group")
                       if group.get("name") == "notification_bubble"), None)
        if bubble is not None and not hidden(bubble):
            problems.append(
                "watchface.xml: notification_bubble has no AMBIENT Variant dropping alpha to 0, "
                "so the bubble would glow in always-on display"
            )

    for style, label in STYLE2_PREFIXES.items():
        option = options.get(style)
        if option is None:
            continue
        prefix = style + "_"
        parts = _named_parts(option)
        for role in STYLE2_BRIGHT_ROLES:
            name = f"{prefix}{role}"
            element = parts.get(name)
            if element is not None and not hidden(element):
                problems.append(
                    f"watchface.xml: {name} has no AMBIENT Variant dropping alpha to 0, so the "
                    f"{label} read-out would glow in always-on display"
                )
        art = parts.get(f"{prefix}bg")
        if art is not None and not dimmed_to(art, "75"):
            problems.append(
                f"watchface.xml: the {label} artwork has no AMBIENT Variant at alpha 75, so it "
                "would stay at full brightness in always-on display"
            )
        for bright_role, dim_role in STYLE2_AMBIENT_TWINS:
            bright, dim = f"{prefix}{bright_role}", f"{prefix}{dim_role}"
            bright_part = parts.get(bright)
            dim_part = parts.get(dim)
            if dim_part is None:
                problems.append(f"watchface.xml: no {dim} part, so {bright} has no dim twin")
                continue
            if bright_part is not None and not hidden(bright_part):
                problems.append(
                    f"watchface.xml: {bright} has no AMBIENT Variant dropping alpha to 0, so it "
                    f"would sit on top of {dim}"
                )
            if not dimmed_to(dim_part, "255") or dim_part.get("alpha") != "0":
                problems.append(
                    f"watchface.xml: {dim} has to start at alpha 0 and come in at 255 in AMBIENT"
                )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", type=Path,
                        help="Watch Face Format v2 watchface.xsd to validate against")
    args = parser.parse_args()

    problems: list[str] = []
    watchface = RES / "raw/watchface.xml"
    info = RES / "xml/watch_face_info.xml"

    trees = {}
    for path in (watchface, info):
        try:
            trees[path] = ET.parse(path)
        except ET.ParseError as exc:
            problems.append(f"{rel(path)}: not well-formed XML ({exc})")

    texts = {}
    for path, tree in trees.items():
        text = path.read_text(encoding="utf-8")
        texts[path] = text
        for kind, name in REF_RE.findall(text):
            if not find_resource(kind, name):
                problems.append(f"{rel(path)}: missing @{kind}/{name}")

        for family in tree.getroot().iter("Font"):
            name = family.get("family")
            if name and name != "SYNC_TO_DEVICE" and not (RES / f"font/{name}.ttf").exists():
                problems.append(f"{rel(path)}: Font family '{name}' has no res/font/{name}.ttf")

        # The format takes drawable names without a prefix: <Image resource="mascot"/>
        for image in tree.getroot().iter("Image"):
            name = image.get("resource")
            if name and "[" not in name and "@" not in name and not find_resource("drawable", name):
                problems.append(f"{rel(path)}: missing drawable '{name}'")

        for source in set(SOURCE_RE.findall(text)):
            if source not in SOURCES and source not in COMPLICATION_PREFIXES:
                problems.append(f"{rel(path)}: unknown data source [{source}]")

        check_templates(problems, path, tree)

    schema = args.schema or (SCHEMA_CACHE if SCHEMA_CACHE.exists() else None)
    if schema is None and os.environ.get("WFF_SCHEMA"):
        schema = Path(os.environ["WFF_SCHEMA"])
    if schema is not None:
        if Path(schema).exists():
            problems.extend(validate_schema(Path(schema), watchface))
        else:
            problems.append(f"--schema {schema}: no such file")
    else:
        print("note: no WFF schema found; run tools/fetch_wff_schema.sh to add the XSD check")

    check_canvas_assets(problems)
    check_readme_mockups(problems)
    check_no_orphans(problems, texts)
    check_user_configurations(problems, watchface)
    check_battery_gauge(problems, watchface)
    check_battery_steps(problems, watchface)
    check_ambient(problems, watchface)
    check_step_format(problems, watchface)
    check_heart_arc(problems, watchface)
    check_dark_layout(problems, watchface)
    check_dark_bezel(problems, watchface)
    check_dark_notification_bubble(problems, watchface)
    check_motion(problems, watchface)
    for style in STYLE2_PREFIXES:
        check_style2_layout(problems, watchface, style)
        check_style2_bezel(problems, watchface, style)
        check_style2_palette(problems, watchface, style)
        check_style2_artwork(problems, style)

    if problems:
        print("FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print(f"OK  {len(list(DRAWABLE.glob('*.png')))} drawables, "
          f"{len(list(RES.glob('font/*.ttf')))} fonts, watchface.xml + watch_face_info.xml,"
          f" {len(STYLE_OPTIONS)} styles"
          f"{', WFF v2 XSD' if schema is not None else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
