#!/usr/bin/env python3
"""Sanity-check the watch face definition before committing.

    python3 tools/check_watchface.py [--schema path/to/watchface.xsd]

Checks:
  * res/raw/watchface.xml and res/xml/watch_face_info.xml are well-formed XML
  * every @drawable / @font / @string reference resolves to a file in res/
  * every Font family name resolves to a ttf in res/font/
  * every [DATA_SOURCE] used is one the Watch Face Format provides
  * the chalkboard background and the preview are 450 x 450, and the background is still
    mostly pure #000000 (the watch draws it on an OLED, so off-black dust shows up as haze)
  * the boxes in watchface.xml still agree with the layout tools/gen_assets.py renders the
    preview from, so the picture in the READMEs keeps telling the truth
  * optional: validate against the official Watch Face Format XSD when one is supplied
    (that schema is XSD 1.1, so the check uses the 'xmlschema' package when it is installed
    and falls back to lxml, which can only read XSD 1.0)

Exit code 0 means everything checked out.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "app/src/main/res"

# Data sources documented for the Watch Face Format. Anything else fails the check.
SOURCES = {
    "HOUR", "HOUR_0_23", "HOUR_0_23_Z", "HOUR_1_24", "HOUR_1_24_Z", "HOUR_Z", "HOUR_0_11", "HOUR_0_11_Z",
    "HOUR_MIN_1_12", "HOUR_MIN_1_12_Z", "HOUR_MIN_0_11", "HOUR_MIN_0_11_Z", "HOUR_MIN_1_24", "HOUR_MIN_1_24_Z",
    "HOUR_MIN_0_23", "HOUR_MIN_0_23_Z", "HOUR_MIN_AM_PM", "MINUTE", "MINUTE_Z", "SECOND", "SECOND_Z",
    "MILLISECOND", "DAY", "DAY_Z", "DAY_0_30", "DAY_0_30_Z", "DAY_OF_WEEK", "DAY_OF_WEEK_S", "MONTH",
    "MONTH_Z", "MONTH_S", "YEAR", "YEAR_S", "YEAR_2_DIGIT", "DAY_OF_YEAR", "DAY_OF_YEAR_Z", "WEEK_OF_YEAR",
    "AM_PM", "AMPM_STATE", "IS_24_HOUR_MODE", "SECOND_Z" "TIMEZONE", "UTC_TIMESTAMP", "SECONDS_IN_DAY",
    "SECONDS_IN_DAY_Z", "STEP_COUNT", "STEP_GOAL", "STEP_PERCENT", "HEART_RATE", "HEART_RATE_Z",
    "CALORIES", "DISTANCE", "FLOORS", "BATTERY_PERCENT", "BATTERY_CHARGING_STATUS", "BATTERY_IS_LOW",
    "NOTIFICATIONS_COUNT", "ACCELEROMETER_ANGLE_X", "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z",
    "IS_AMBIENT", "IS_LOW_BIT_AMBIENT", "IS_TICKING", "IS_CHARGING", "IS_TOUCH", "IS_HEADLESS",
    "COMPLICATION", "CONFIGURATION", "WEATHER", "TEXT", "PHOTOS",
}

REF_RE = re.compile(r"@(drawable|font|string|xml|raw)/([A-Za-z0-9_]+)")
SOURCE_RE = re.compile(r"\[([A-Z][A-Z0-9_]*)[.\]]")
COMPLICATION_PREFIXES = {"COMPLICATION", "CONFIGURATION", "WEATHER", "PHOTOS"}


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


def check_canvas_assets(problems: list[str]) -> None:
    """The artwork and the preview must be the 450 x 450 canvas, and the field must stay black."""
    try:
        from PIL import Image
        import numpy as np
    except ImportError:  # Pillow is only needed for this check
        return

    for relative in ("app/src/main/res/drawable-nodpi/bg_chalk_octocat.png",
                     "app/src/main/res/drawable-nodpi/preview.png",
                     "docs/preview.png"):
        path = ROOT / relative
        if not path.exists():
            problems.append(f"{relative}: missing")
            continue
        with Image.open(path) as image:
            if image.size != (450, 450):
                problems.append(f"{relative}: {image.size[0]} x {image.size[1]}, not 450 x 450")

    background = ROOT / "app/src/main/res/drawable-nodpi/bg_chalk_octocat.png"
    if background.exists():
        with Image.open(background) as image:
            pixels = np.array(image.convert("RGB"))
        black = float(((pixels == 0).all(axis=2)).mean())
        if black < 0.75:
            problems.append(
                f"bg_chalk_octocat.png: only {black:.0%} of the canvas is pure #000000; "
                "the chalk field should stay black on an OLED"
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
    parts = {}
    for element in tree.getroot().iter():
        if element.tag in {"PartText", "PartImage"} and element.get("name"):
            parts[element.get("name")] = tuple(
                int(element.get(attribute, 0)) for attribute in ("x", "y", "width", "height")
            )

    expected = {
        "day_of_week": gen_assets.DAY_OF_WEEK_BOX,
        "month": gen_assets.MONTH_BOX,
        "day": gen_assets.DAY_BOX,
        "battery_icon": (gen_assets.METRIC_ROWS[0][0], gen_assets.METRIC_ROWS[0][1],
                         gen_assets.METRIC_ICON_SIZE, gen_assets.METRIC_ICON_SIZE),
        "steps_icon": (gen_assets.METRIC_ROWS[1][0], gen_assets.METRIC_ROWS[1][1],
                       gen_assets.METRIC_ICON_SIZE, gen_assets.METRIC_ICON_SIZE),
        "heart_icon": (gen_assets.METRIC_ROWS[2][0], gen_assets.METRIC_ROWS[2][1],
                       gen_assets.METRIC_ICON_SIZE, gen_assets.METRIC_ICON_SIZE),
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

    # The clock lines are TimeText children, which carry no name: compare them by order.
    clock_boxes = [
        tuple(int(t.get(attribute, 0)) for attribute in ("x", "y", "width", "height"))
        for t in tree.getroot().iter("TimeText")
    ]
    for label, box in (("hour", gen_assets.HOUR_BOX), ("minute", gen_assets.MINUTE_BOX)):
        if box not in clock_boxes:
            problems.append(f"watchface.xml: no TimeText at the {label} box {box} the preview uses")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", type=Path, help="Watch Face Format watchface.xsd to validate against")
    args = parser.parse_args()

    problems: list[str] = []
    watchface = RES / "raw/watchface.xml"
    info = RES / "xml/watch_face_info.xml"

    trees = {}
    for path in (watchface, info):
        try:
            trees[path] = ET.parse(path)
        except ET.ParseError as exc:
            problems.append(f"{path.relative_to(ROOT)}: not well-formed XML ({exc})")

    for path, tree in trees.items():
        text = path.read_text(encoding="utf-8")
        for kind, name in REF_RE.findall(text):
            if not find_resource(kind, name):
                problems.append(f"{path.relative_to(ROOT)}: missing @{kind}/{name}")

        for family in tree.getroot().iter("Font"):
            name = family.get("family")
            if name and name != "SYNC_TO_DEVICE" and not (RES / f"font/{name}.ttf").exists():
                problems.append(f"{path.relative_to(ROOT)}: Font family '{name}' has no res/font/{name}.ttf")

        # The format takes drawable names without a prefix: <Image resource="mascot"/>
        for image in tree.getroot().iter("Image"):
            name = image.get("resource")
            if name and "[" not in name and "@" not in name and not find_resource("drawable", name):
                problems.append(f"{path.relative_to(ROOT)}: missing drawable '{name}'")

        for source in set(SOURCE_RE.findall(text)):
            if source not in SOURCES and source not in COMPLICATION_PREFIXES:
                problems.append(f"{path.relative_to(ROOT)}: unknown data source [{source}]")

    if args.schema:
        problems.extend(validate_schema(args.schema, watchface))

    check_canvas_assets(problems)
    check_layout_matches_preview(problems, watchface)

    if problems:
        print("FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print(f"OK  {len(list(RES.glob('drawable-nodpi/*.png')))} drawables, "
          f"{len(list(RES.glob('font/*.ttf')))} fonts, watchface.xml + watch_face_info.xml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
