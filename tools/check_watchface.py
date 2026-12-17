#!/usr/bin/env python3
"""Sanity-check the watch face definition before committing.

    python3 tools/check_watchface.py [--schema path/to/watchface.xsd]

Checks:
  * res/raw/watchface.xml and res/xml/watch_face_info.xml are well-formed XML
  * every @drawable / @font / @string / @xml reference resolves to a file in res/
  * every Font family name resolves to a ttf in res/font/
  * every [DATA_SOURCE] used is one the Watch Face Format provides
  * every Template's format string matches the type of the parameters it is given
  * the style ListConfiguration is declared in UserConfigurations and used in the Scene, with the
    same option ids on both sides and a defaultValue that names one of them
  * both marks and both previews are 450 x 450, the outer edge of the dark canvas is still pure
    #000000 (no white ring creeping in from the artwork) and its silhouette is really the dark fill
  * the icons are the PNGs tools/gen_assets.py draws, at the sizes they are drawn at
  * every drawable is used by something, so leftovers from an older design do not ride along in
    the APK
  * both battery gauges are vector RoundRectangles whose width follows [BATTERY_PERCENT]
  * the GitHub Dev read-out uses only the softened palette of 0.2.2 — no pure #FFFFFF and none of
    the neon greens of 0.2.1 — and the artwork behind it is the toned-down version of
    art/octocat-dev-source.png, so a regenerated asset cannot quietly go back to the harsh tone
  * every bright part of each style drops to alpha 0 in AMBIENT, the dark mark dims to 90 and the
    GitHub Dev artwork to 75, and the dim twins of the date and the clock come in
  * the boxes in watchface.xml still agree with the layout tools/gen_assets.py renders each style's
    preview from, so the picture in the READMEs keeps telling the truth
  * nothing but the artwork starts above the GitHub Dev top row, so the removed header row stays
    free for the battery and the weather
  * every GitHub Dev box and shape stays inside the r = 222 bezel the device crops to, so the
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
    "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z",
}

REF_RE = re.compile(r"@(drawable|font|string|xml|raw)/([A-Za-z0-9_]+)")
SOURCE_RE = re.compile(r"\[([A-Z][A-Z0-9_]*)[.\]]")
CONVERSION_RE = re.compile(r"%(?:%|(\d+\$)?([dsf]))")
COMPLICATION_PREFIXES = {"COMPLICATION", "CONFIGURATION", "WEATHER", "PHOTOS"}

# Assets the watch draws, and the two colours the dark mark is made of.
MARK = "bg_octocat_dark"
DEV_MARK = "bg_octocat_dev"
MARK_FILL = (13, 17, 23)
EDGE_RING = 6          # the outer pixels of the canvas must stay black: no white ring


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
# never has to scale them. icon_weather is drawn at the 48 x 48 the GitHub Dev top row gives it.
ICON_SIZES = {"icon_heart": 28, "icon_steps": 32,
              "icon_weather": 48, "icon_bell": 16}

# The round glass: the device crops everything outside this circle around the canvas centre, while
# the preview in docs/ is a full square and would happily show it.
BEZEL_CENTER = (225, 225)
BEZEL_RADIUS = 222

# The style switch both sides of the document have to agree on.
STYLE_CONFIGURATION = "style"
STYLE_OPTIONS = ("dark", "dev")

# Parts of the dark style that belong to the bright face only: each must be invisible in AMBIENT.
METRIC_PARTS = ("battery_gauge", "battery", "heart_icon", "heart_rate", "steps_icon", "steps")

# Parts of GitHub Dev that belong to the bright face only.
DEV_BRIGHT_PARTS = (
    "dev_battery_gauge", "dev_battery", "dev_battery_label",
    "dev_weather_icon", "dev_weather_temp", "dev_weather_condition", "dev_weather_range",
    "dev_weather_icon_off", "dev_weather_none", "dev_weather_note",
    "dev_date", "dev_rule", "dev_steps_icon", "dev_steps", "dev_heart_icon", "dev_heart",
    "dev_code_1", "dev_code_2", "dev_code_3", "dev_code_4", "dev_code_5",
    "dev_notify_pill", "dev_bell", "dev_alerts_count", "dev_alerts_label",
    "dev_terminal", "dev_terminal_text",
)

# Parts that carry their own AMBIENT twin instead of leaving: (bright part, dim part).
DEV_AMBIENT_TWINS = (("dev_date", "dev_date_ambient"),
                     ("dev_clock_colon", "dev_clock_colon_ambient"))

# The palette the GitHub Dev read-out is allowed to use (0.2.2, one notch down). The colours live in
# tools/gen_assets.py so the picture and the wrist cannot drift apart.
DEV_PALETTE_NAMES = ("DEV_TEXT", "DEV_TEXT_SECOND", "DEV_TEXT_TERTIARY", "DEV_SAGE",
                     "DEV_SAGE_LIGHT", "DEV_SAGE_DEEP", "DEV_BLUE", "DEV_PURPLE",
                     "DEV_CODE_INK", "DEV_SILVER", "DEV_PANEL", "DEV_PANEL_EDGE")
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


def check_dev_palette(problems: list[str], watchface: Path) -> None:
    """GitHub Dev has to be drawn with the softened palette, not with 0.2.1's whites and neons."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:  # Pillow or numpy missing: nothing to compare against
        print(f"note: skipped the GitHub Dev palette check ({exc})")
        return

    allowed = {"#%02x%02x%02x" % tuple(getattr(gen_assets, name)) for name in DEV_PALETTE_NAMES}
    dev = _style_options(ET.parse(watchface).getroot()).get("dev")
    if dev is None:
        return  # reported by the layout check

    seen = 0
    for element in dev.iter():
        for attribute in ("color", "fillColor"):
            value = element.get(attribute)
            if not value:
                continue
            seen += 1
            ink = _hex_ink(value)
            name = element.get("name") or element.tag
            if ink in DEV_BANNED_INKS:
                problems.append(
                    f"watchface.xml: GitHub Dev {name} draws in {ink} — {DEV_BANNED_INKS[ink]}"
                )
            elif ink not in allowed:
                problems.append(
                    f"watchface.xml: GitHub Dev {name} draws in {ink}, which is not part of the "
                    f"softened palette {sorted(allowed)}"
                )
    if seen == 0:
        problems.append("watchface.xml: the GitHub Dev style declares no colours at all")


def check_dev_artwork(problems: list[str]) -> None:
    """The artwork in the APK has to be the toned-down source, not the raw one."""
    try:
        from PIL import Image
        import numpy as np
    except ImportError:
        return
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:
        print(f"note: skipped the GitHub Dev artwork check ({exc})")
        return

    artwork = DRAWABLE / f"{DEV_MARK}.png"
    if not artwork.exists() or not gen_assets.DEV_SOURCE.exists():
        return  # reported by the canvas check

    with Image.open(gen_assets.DEV_SOURCE) as source:
        expected = np.asarray(gen_assets.tone_down(
            source.convert("RGB").resize((450, 450), Image.Resampling.LANCZOS))).astype(int)
    with Image.open(artwork) as image:
        actual = np.asarray(image.convert("RGB")).astype(int)

    difference = float(np.abs(actual - expected).mean())
    if difference > 2.0:
        problems.append(
            f"{DEV_MARK}.png: differs from the toned-down art/octocat-dev-source.png by "
            f"{difference:.1f} levels per channel on average — regenerate it with "
            "tools/gen_assets.py so the artwork keeps its softened tone"
        )


def check_canvas_assets(problems: list[str]) -> None:
    """Both marks and both previews must be the 450 x 450 canvas, and the dark field must stay black."""
    try:
        from PIL import Image
        import numpy as np
    except ImportError:  # Pillow is only needed for this check
        return

    for relative in (f"app/src/main/res/drawable-nodpi/{MARK}.png",
                     f"app/src/main/res/drawable-nodpi/{DEV_MARK}.png",
                     "app/src/main/res/drawable-nodpi/preview.png",
                     "docs/preview.png",
                     "docs/preview-dev.png"):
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


def check_layout_matches_preview(problems: list[str], watchface: Path) -> None:
    """The preview in the READMEs is only honest while it uses the same boxes as the XML."""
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

    parts = {}
    elements = {}
    for element in dark.iter():
        if element.tag in {"PartText", "PartImage", "PartDraw"} and element.get("name"):
            parts[element.get("name")] = tuple(
                int(element.get(attribute, 0)) for attribute in ("x", "y", "width", "height")
            )
            elements[element.get("name")] = element

    expected = {
        "date": gen_assets.DATE_BOX,
        "battery_gauge": gen_assets.GAUGE_BOX,
        "battery": gen_assets.BATTERY_BOX,
        "heart_icon": gen_assets.HEART_ICON_BOX,
        "steps_icon": gen_assets.STEPS_ICON_BOX,
        "heart_rate": gen_assets.CIRCULAR_PART_BOX,
        "steps": gen_assets.CIRCULAR_PART_BOX,
    }
    for name, box in expected.items():
        actual = parts.get(name)
        if actual is None:
            problems.append(f"watchface.xml: no {name} part, so the preview cannot match it")
        elif actual != box:
            problems.append(
                f"watchface.xml: {name} is at {actual}, but tools/gen_assets.py draws the "
                f"preview from {box}"
            )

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
    # the center, the size of the circle and the two arcs have to be the same numbers.
    arcs = {
        "heart_rate": (gen_assets.HEART_ARC, "CLOCKWISE"),
        "steps": (gen_assets.STEPS_ARC, "COUNTER_CLOCKWISE"),
    }
    for name, (arc, direction) in arcs.items():
        element = elements.get(name)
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
        wanted_size = (float(gen_assets.RING_BOX[2]), float(gen_assets.RING_BOX[3]))
        if size != wanted_size:
            problems.append(
                f"watchface.xml: {name} has a TextCircular of {size}, but the ring the preview "
                f"uses is {wanted_size} (r = {gen_assets.RING_RADIUS})"
            )

    # The gauge: the cell, its terminal and the bar the preview fills from the same three boxes,
    # and the icon boxes have to be the ones the ring angles put them in.
    gauge = elements.get("battery_gauge")
    if gauge is not None:
        shapes = [
            tuple(int(shape.get(attribute, 0)) for attribute in ("x", "y", "width", "height"))
            for shape in gauge.iter("RoundRectangle")
        ]
        wanted = [
            gen_assets.GAUGE_BODY,
            gen_assets.GAUGE_NUB,
            (gen_assets.GAUGE_FILL[0], gen_assets.GAUGE_FILL[1],
             gen_assets.GAUGE_FILL[2], gen_assets.GAUGE_FILL[3]),
        ]
        if shapes != wanted:
            problems.append(
                f"watchface.xml: the battery gauge draws {shapes}, but tools/gen_assets.py draws "
                f"the preview from {wanted}"
            )

    if parts.get("octocat") is not None and parts["octocat"] != (0, 0, 450, 450):
        problems.append(f"watchface.xml: the mark should cover the whole canvas, not {parts['octocat']}")

    # The icons also have to be turned by the angle their ring position puts them at, or the
    # picture on the wrist and the picture in the READMEs face different ways.
    icon_angles = {"heart_icon": gen_assets.HEART_ICON_TURN,
                   "steps_icon": gen_assets.STEPS_ICON_TURN}
    for name, angle in icon_angles.items():
        element = elements.get(name)
        if element is None:
            continue
        actual = float(element.get("angle", 0)) % 360
        if abs(actual - angle % 360) > 0.01:
            problems.append(
                f"watchface.xml: {name} is turned {actual:g} degrees, but tools/gen_assets.py "
                f"turns the preview icon {angle % 360:g} degrees"
            )

    # Sizes too: the preview is only true while it draws each figure at the size the XML asks for.
    preview_sizes = {float(gen_assets.SIZES[key]) for key in gen_assets.SIZES}
    for element in dark.iter("Font"):
        size = float(element.get("size", 0))
        if size not in preview_sizes:
            problems.append(
                f"watchface.xml: a Font is set to {size:g} px, which tools/gen_assets.py does not "
                f"draw the preview with {sorted(preview_sizes)}"
            )

    # One line of a font is ascent + descent; a shorter box clips the glyphs on some renderers.
    try:
        from PIL import ImageFont
    except ImportError:
        ImageFont = None
    if ImageFont is not None:
        for element in dark.iter():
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
                line_height = ascent + descent
                height = int(element.get("height", 0))
                if height < line_height:
                    problems.append(
                        f"watchface.xml: {element.tag} {element.get('name') or element.get('format')} "
                        f"is {height} px tall but one line of {family} at {size} px needs {line_height} px"
                    )
                break


def check_dev_layout(problems: list[str], watchface: Path) -> None:
    """The GitHub Dev style: every box, shape, angle and size is the one its preview is drawn from."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import gen_assets
    except Exception as exc:  # Pillow or numpy missing: nothing to compare against
        print(f"note: skipped the GitHub Dev layout check ({exc})")
        return

    tree = ET.parse(watchface)
    dev = _style_options(tree.getroot()).get("dev")
    if dev is None:
        problems.append("watchface.xml: no ListOption id=\"dev\", so the GitHub Dev style is missing")
        return

    parts = _named_parts(dev)
    # There is no header row any more. Only the artwork may start above the battery and the
    # weather; a text or icon part up there means something crept back into the freed space.
    for name, element in parts.items():
        # PartDraw parts span the canvas and carry absolute shape coordinates, so their own box
        # says nothing about where the ink is; the artwork is the canvas itself.
        if name == "dev_bg" or element.tag == "PartDraw":
            continue
        top = _box(element)[1]
        if top < gen_assets.DEV_TOP_ROW_Y:
            problems.append(
                f"watchface.xml: GitHub Dev {name} starts at y = {top}, above the top row "
                f"(y = {gen_assets.DEV_TOP_ROW_Y}); the header was removed, so nothing but the "
                "artwork belongs there"
            )

    _compare_boxes(problems, parts, {
        "dev_bg": (0, 0, 450, 450),
        "dev_battery_gauge": gen_assets.DEV_GAUGE_BOX,
        "dev_battery": gen_assets.DEV_BATTERY_BOX,
        "dev_battery_label": gen_assets.DEV_BATTERY_LABEL_BOX,
        "dev_weather_icon": gen_assets.DEV_WEATHER_ICON_BOX,
        "dev_weather_temp": gen_assets.DEV_WEATHER_TEMP_BOX,
        "dev_weather_condition": gen_assets.DEV_WEATHER_COND_BOX,
        "dev_weather_range": gen_assets.DEV_WEATHER_RANGE_BOX,
        "dev_weather_icon_off": gen_assets.DEV_WEATHER_ICON_BOX,
        "dev_weather_none": gen_assets.DEV_WEATHER_TEMP_BOX,
        "dev_weather_note": gen_assets.DEV_WEATHER_COND_BOX,
        "dev_date": gen_assets.DEV_DATE_BOX,
        "dev_date_ambient": gen_assets.DEV_DATE_BOX,
        "dev_rule": gen_assets.DEV_GAUGE_BOX,
        "dev_clock_colon": gen_assets.DEV_CLOCK_COLON_BOX,
        "dev_clock_colon_ambient": gen_assets.DEV_CLOCK_COLON_BOX,
        "dev_steps_icon": gen_assets.DEV_STEPS_ICON_BOX,
        "dev_steps": gen_assets.DEV_STEPS_BOX,
        "dev_heart_icon": gen_assets.DEV_HEART_ICON_BOX,
        "dev_heart": gen_assets.DEV_HEART_BOX,
        "dev_notify_pill": gen_assets.DEV_GAUGE_BOX,
        "dev_bell": gen_assets.DEV_BELL_BOX,
        "dev_alerts_count": gen_assets.DEV_NOTIFY_COUNT_BOX,
        "dev_alerts_label": gen_assets.DEV_NOTIFY_LABEL_BOX,
        "dev_terminal": gen_assets.DEV_GAUGE_BOX,
        "dev_terminal_text": gen_assets.DEV_TERMINAL_BOX,
    }, "GitHub Dev")
    for index, box in enumerate(gen_assets.DEV_CODE_LINE_BOXES, start=1):
        _compare_boxes(problems, parts, {f"dev_code_{index}": box}, "GitHub Dev")

    # The clock: the hour and the minute, each with its AMBIENT twin, in the boxes the preview
    # draws them in and turned the way the preview aligns them.
    time_texts = [(t.get("format"), t.get("align"), _box(t), t.get("alpha"))
                  for t in dev.iter("TimeText")]
    wanted = [
        ("hh", gen_assets.DEV_CLOCK_ALIGN[0], tuple(gen_assets.DEV_CLOCK_HOUR_BOX), "255"),
        ("hh", gen_assets.DEV_CLOCK_ALIGN[0], tuple(gen_assets.DEV_CLOCK_HOUR_BOX), "0"),
        ("mm", gen_assets.DEV_CLOCK_ALIGN[1], tuple(gen_assets.DEV_CLOCK_MINUTE_BOX), "255"),
        ("mm", gen_assets.DEV_CLOCK_ALIGN[1], tuple(gen_assets.DEV_CLOCK_MINUTE_BOX), "0"),
    ]
    if time_texts != wanted:
        problems.append(
            f"watchface.xml: the GitHub Dev clock draws {time_texts}, but the preview is drawn "
            f"from {wanted}"
        )
    for text in dev.iter("TimeText"):
        if text.get("hourFormat") != "24":
            problems.append("watchface.xml: a GitHub Dev TimeText does not say hourFormat=\"24\"")

    # The dashboards: the gauge, the rule under the date, the two pills and the bar.
    gauge = parts.get("dev_battery_gauge")
    if gauge is not None:
        shapes = [_box(shape) for shape in gauge.iter("RoundRectangle")]
        wanted_shapes = [gen_assets.DEV_BATTERY_BODY, gen_assets.DEV_BATTERY_NUB,
                         gen_assets.DEV_BATTERY_FILL]
        if [tuple(shape) for shape in shapes] != [tuple(shape) for shape in wanted_shapes]:
            problems.append(
                f"watchface.xml: the GitHub Dev gauge draws {shapes}, but tools/gen_assets.py "
                f"draws the preview from {wanted_shapes}"
            )

    rule = parts.get("dev_rule")
    if rule is not None:
        lines = [[float(line.get(attribute, -1))
                  for attribute in ("startX", "startY", "endX", "endY")]
                 for line in rule.iter("Line")]
        if lines != [[float(value) for value in gen_assets.DEV_RULE]]:
            problems.append(
                f"watchface.xml: the date rule runs {lines}, but tools/gen_assets.py draws it "
                f"from {gen_assets.DEV_RULE}"
            )

    if parts.get("dev_notify_pill") is not None:
        shapes = [_box(shape) for shape in parts["dev_notify_pill"].iter("RoundRectangle")]
        if [tuple(shape) for shape in shapes] != [tuple(gen_assets.DEV_NOTIFY_PILL)]:
            problems.append(
                f"watchface.xml: the notification pill is {shapes}, but tools/gen_assets.py "
                f"draws it from {gen_assets.DEV_NOTIFY_PILL}"
            )

    if parts.get("dev_terminal") is not None:
        shapes = [_box(shape) for shape in parts["dev_terminal"].iter("RoundRectangle")]
        wanted_shapes = [gen_assets.DEV_TERMINAL_PILL, gen_assets.DEV_CURSOR, gen_assets.DEV_BAR]
        if [tuple(shape) for shape in shapes] != [tuple(shape) for shape in wanted_shapes]:
            problems.append(
                f"watchface.xml: the terminal draws {shapes}, but tools/gen_assets.py draws the "
                f"preview from {wanted_shapes}"
            )

    # Alignment and colour belong to the layout too: the preview draws each line from the edge its
    # Text declares, so a mismatch here would make the picture lie about where the words sit.
    preview_sizes = {float(value) for value in gen_assets.DEV_SIZES.values()}
    for element in dev.iter("Font"):
        size = float(element.get("size", 0))
        if size not in preview_sizes:
            problems.append(
                f"watchface.xml: a GitHub Dev Font is set to {size:g} px, which "
                f"tools/gen_assets.py does not draw the preview with {sorted(preview_sizes)}"
            )

    for name, align in gen_assets.DEV_ALIGN.items():
        element = parts.get(name)
        if element is None:
            continue
        text = element.find("Text")
        actual = text.get("align", "START") if text is not None else None
        if actual != align:
            problems.append(
                f"watchface.xml: {name} aligns {actual}, but tools/gen_assets.py draws the "
                f"preview {align}"
            )

    # One line of a font is ascent + descent; a shorter box clips the glyphs on some renderers.
    try:
        from PIL import ImageFont
    except ImportError:
        ImageFont = None
    if ImageFont is not None:
        for element in dev.iter():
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
                        f"watchface.xml: GitHub Dev {element.tag} "
                        f"{element.get('name') or element.get('format')} is {height} px tall but "
                        f"one line of {family} at {size} px needs {ascent + descent} px"
                    )
                text = "".join(font.itertext())
                break


def _bezel_excess(point: tuple[float, float]) -> float:
    """How far past the round bezel a point sits (negative when it is still on the glass)."""
    dx = point[0] - BEZEL_CENTER[0]
    dy = point[1] - BEZEL_CENTER[1]
    return (dx * dx + dy * dy) ** 0.5 - BEZEL_RADIUS


def check_dev_bezel(problems: list[str], watchface: Path) -> None:
    """The GitHub Dev read-out has to stay on the glass, not just in the square preview.

    The wrist crops to a circle of r = 222 around (225, 225) while docs/preview-dev.png is a full
    square, so a box that pokes past the rim looks fine in the READMEs and loses its last glyphs on
    the watch. The battery cell already sits about 4 px inside it; the weather's 38 px temperature
    box is the tightest part of the top row, which is exactly the kind of nudge this catches.
    """
    dev = _style_options(ET.parse(watchface).getroot()).get("dev")
    if dev is None:
        return  # reported by the layout check

    for element in dev.iter():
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
                    f"watchface.xml: GitHub Dev {name} reaches {point}, {excess:.1f} px outside the "
                    f"r = {BEZEL_RADIUS} bezel around {BEZEL_CENTER}, so the device would crop it"
                )


def check_battery_gauge(problems: list[str], watchface: Path) -> None:
    """Every gauge has to be live: a bar whose width is driven by [BATTERY_PERCENT]."""
    tree = ET.parse(watchface)
    gauges = [element for element in tree.getroot().iter("PartDraw")
              if element.get("name") in {"battery_gauge", "dev_battery_gauge"}]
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


def check_ambient(problems: list[str], watchface: Path) -> None:
    """Each style keeps only what is safe for always-on display.

    Octocat Dark leaves the dimmed mark, the date and the clock. GitHub Dev leaves the artwork at
    alpha 75 and the date and clock, and drops the whole read-out: a green dashboard glowing
    through the night would burn in.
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

    dev = options.get("dev")
    if dev is not None:
        dev_parts = _named_parts(dev)
        for name in DEV_BRIGHT_PARTS:
            element = dev_parts.get(name)
            if element is not None and not hidden(element):
                problems.append(
                    f"watchface.xml: {name} has no AMBIENT Variant dropping alpha to 0, so the "
                    "GitHub Dev read-out would glow in always-on display"
                )
        art = dev_parts.get("dev_bg")
        if art is not None and not dimmed_to(art, "75"):
            problems.append(
                "watchface.xml: the GitHub Dev artwork has no AMBIENT Variant at alpha 75, so it "
                "would stay at full brightness in always-on display"
            )
        for bright, dim in DEV_AMBIENT_TWINS:
            bright_part = dev_parts.get(bright)
            dim_part = dev_parts.get(dim)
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
    check_no_orphans(problems, texts)
    check_user_configurations(problems, watchface)
    check_battery_gauge(problems, watchface)
    check_ambient(problems, watchface)
    check_layout_matches_preview(problems, watchface)
    check_dev_layout(problems, watchface)
    check_dev_bezel(problems, watchface)
    check_dev_palette(problems, watchface)
    check_dev_artwork(problems)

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
