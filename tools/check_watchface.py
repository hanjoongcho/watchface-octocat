#!/usr/bin/env python3
"""Sanity-check the watch face definition before committing.

    python3 tools/check_watchface.py [--schema path/to/watchface.xsd]

Checks:
  * res/raw/watchface.xml and res/xml/watch_face_info.xml are well-formed XML
  * every @drawable / @font / @string / @xml reference resolves to a file in res/
  * every Font family name resolves to a ttf in res/font/
  * every [DATA_SOURCE] used is one the Watch Face Format provides
  * every Template's format string matches the type of the parameters it is given
  * the mark and the preview are 450 x 450, the outer edge of the canvas is still pure #000000
    (no white ring creeping in from the artwork) and the silhouette is really the dark fill
  * the three metric icons are the 18 x 18 PNGs tools/gen_assets.py draws
  * every drawable is used by something, so leftovers from an older design do not ride along in
    the APK
  * the boxes in watchface.xml still agree with the layout tools/gen_assets.py renders the
    preview from, so the picture in the READMEs keeps telling the truth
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
    "NOTIFICATIONS_COUNT", "ACCELEROMETER_ANGLE_X", "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z",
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
    "FLOORS", "BATTERY_PERCENT", "NOTIFICATIONS_COUNT", "ACCELEROMETER_ANGLE_X",
    "ACCELEROMETER_ANGLE_Y", "ACCELEROMETER_ANGLE_Z",
}

REF_RE = re.compile(r"@(drawable|font|string|xml|raw)/([A-Za-z0-9_]+)")
SOURCE_RE = re.compile(r"\[([A-Z][A-Z0-9_]*)[.\]]")
CONVERSION_RE = re.compile(r"%(?:%|(\d+\$)?([dsf]))")
COMPLICATION_PREFIXES = {"COMPLICATION", "CONFIGURATION", "WEATHER", "PHOTOS"}

# Assets the watch draws, and the two colours the mark is made of.
MARK = "bg_octocat_dark"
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


def check_canvas_assets(problems: list[str]) -> None:
    """The mark and the previews must be the 450 x 450 canvas, and the field must stay black."""
    try:
        from PIL import Image
        import numpy as np
    except ImportError:  # Pillow is only needed for this check
        return

    for relative in (f"app/src/main/res/drawable-nodpi/{MARK}.png",
                     "app/src/main/res/drawable-nodpi/preview.png",
                     "docs/preview.png"):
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

    for name in ("icon_battery", "icon_steps", "icon_heart"):
        icon = DRAWABLE / f"{name}.png"
        if not icon.exists():
            problems.append(f"{rel(icon)}: missing")
            continue
        with Image.open(icon) as image:
            if image.size != (18, 18):
                problems.append(f"{rel(icon)}: {image.size[0]} x {image.size[1]}, not 18 x 18")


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
        "date": gen_assets.DATE_BOX,
        "battery": gen_assets.BATTERY_BOX,
        "steps": gen_assets.STEPS_BOX,
        "heart_rate": gen_assets.HEART_BOX,
        "battery_icon": gen_assets.ICON_BATTERY_BOX,
        "steps_icon": gen_assets.ICON_STEPS_BOX,
        "heart_icon": gen_assets.ICON_HEART_BOX,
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
        for t in tree.getroot().iter("TimeText")
    ]
    if gen_assets.TIME_BOX not in clock_boxes:
        problems.append(
            f"watchface.xml: no TimeText at the clock box {gen_assets.TIME_BOX} the preview uses"
        )

    # Sizes too: the preview is only true while it draws each figure at the size the XML asks for.
    preview_sizes = {float(gen_assets.SIZES[key])
                     for key in ("date", "battery", "steps", "heart", "time")}
    for element in tree.getroot().iter("Font"):
        size = float(element.get("size", 0))
        if size not in preview_sizes:
            problems.append(
                f"watchface.xml: a Font is set to {size:g} px, which tools/gen_assets.py does not "
                f"draw the preview with {sorted(preview_sizes)}"
            )

    mark_part = parts.get("octocat")
    if mark_part is not None and mark_part != (0, 0, 450, 450):
        problems.append(f"watchface.xml: the mark should cover the whole canvas, not {mark_part}")

    # One line of a font is ascent + descent; a shorter box clips the glyphs on some renderers.
    try:
        from PIL import ImageFont
    except ImportError:
        ImageFont = None
    if ImageFont is not None:
        for element in tree.getroot().iter():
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
    check_layout_matches_preview(problems, watchface)

    if problems:
        print("FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print(f"OK  {len(list(DRAWABLE.glob('*.png')))} drawables, "
          f"{len(list(RES.glob('font/*.ttf')))} fonts, watchface.xml + watch_face_info.xml"
          f"{', WFF v2 XSD' if schema is not None else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
