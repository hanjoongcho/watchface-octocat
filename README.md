<img src="docs/preview.png" width="320" alt="Octocat Dark watch face">

# 🖤 Octocat Dark

The GitHub mark turned inside out, for the **Galaxy Watch 7**. A 450 × 450 canvas of pure
`#000000`, the Octocat silhouette filled with `#0D1117` and traced with a 2.5 px silver hairline,
and the time sitting in the cat's head. Built with the **Watch Face Format (WFF) v2**, so the watch
itself draws it: the APK holds XML, two PNGs and one font, nothing executable.

Black is the point. On an OLED the field around the mark switches off completely — the only lit
pixels are the hairline, the date, the clock and two figures on the neck. Nothing glows, nothing
burns in, and at night the face is a thin outline on a dark screen.

## What's on your wrist

| | |
|---|---|
| 📅 **Date** | `THU DEC 17` under the ears, 23 px in `#9EAAB9` |
| 🕛 **Clock** | `12:34` across the middle of the head, 86 px white, zero-padded 24-hour |
| 🔋 **Battery** | `88%` on the neck, 22 px white |
| 👣 **Steps** | Today's count right under it, 22 px in `#9EAAB9` |
| 🌙 **AOD** | The mark, the battery and the steps leave; a dim grey clock and date stay on black |

## Requirements

- Galaxy Watch 7, or any watch on **Wear OS 5+** (WFF version 2, `minSdk 34`)
- For sideloading: a PC with `adb`, the watch and the PC on the same Wi-Fi

## Install over wireless ADB

1. **On the watch**, enable developer mode: `Settings → About watch → Software information`,
   then tap **Software version** five times.
2. `Settings → Developer options → Wireless debugging` → turn it **on**.
3. Tap **Pair new device**. Keep that screen open: it shows a **pairing IP:port** and a 6-digit code.
   The main screen shows a separate **IP:port** for connecting.
4. **On the PC:**

   ```bash
   adb pair 192.168.0.42:37251      # type the 6-digit code when asked
   adb connect 192.168.0.42:40001   # the port from the wireless debugging screen
   adb install -r watchface-octocat-0.1.0.apk
   ```

5. **On the watch**, long-press the current watch face → swipe to the end → **Add watch face**
   → pick **Octocat Dark**.

## Build it yourself

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Signed releases are built by GitHub Actions when a `v*` tag is pushed, or on demand from the
**Actions → Release APK → Run workflow** button. The workflow expects four repository secrets —
`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD` — and publishes the APK as both
a workflow artifact and a release asset.

## How it's put together

```
app/src/main/res/raw/watchface.xml        the whole watch face: mark, date, clock, metrics
app/src/main/res/xml/watch_face_info.xml  picker metadata (preview image, multiple instances)
app/src/main/res/drawable-nodpi/          the 450 x 450 mark and the picker preview
app/src/main/res/font/                    M PLUS Rounded 1c Bold, Latin subset
tools/gen_assets.py                       redraws the mark and both previews
tools/check_watchface.py                  XML, resource refs, data sources, layout, XSD
tools/fetch_wff_schema.sh                 pulls the official WFF v2 XSD into .wff-schema/
art/octocat-mark-source.jpg               the shared Octocat artwork the outline is traced from
```

The canvas is a **450 × 450** coordinate space and the system scales it to the watch. Every box
below is exactly one line tall (the font's ascent plus descent) and centred on the point it belongs
to, so the glyphs land in the same place whether the renderer centres the line in its box or aligns
the box's top:

| Element | Box `x / y / w / h` | What goes in |
|---|---|---|
| Mark | `0 / 0 / 450 / 450` | `bg_octocat_dark`, hidden in ambient |
| Date | `125 / 146 / 200 / 33` | `[DAY_OF_WEEK_S] [MONTH_S] [DAY]` in caps, 23 px, `#9EAAB9` |
| Clock | `75 / 172 / 300 / 121` | `hh:mm`, 86 px, `#FFFFFF`, `hourFormat="24"` |
| Battery | `165 / 326 / 120 / 32` | `[BATTERY_PERCENT]%`, 22 px, `#FFFFFF` |
| Steps | `165 / 360 / 120 / 32` | `[STEP_COUNT]`, 22 px, `#9EAAB9` |

The mark itself is traced, not drawn: `tools/gen_assets.py` thresholds the white cat out of the
artwork, cuts the body straight where the artwork runs it off the crop, smooths the outline along
its own tangent so the raster's one-pixel stair-steps disappear, and renders the whole thing at 4×
onto an 1800 × 1800 canvas — fill, hairline and all — before averaging down to 450 × 450. That last
step is what makes the hairline clean at watch size; a plain downscale leaves it ragged.

### Two things the format makes you do

- **`hh`, not `HH`.** The WFF v2 schema spells a time pattern as `(h{1,2}):m{1,2}`, so the
  zero-padded 24-hour time is `format="hh:mm"` plus `hourFormat="24"`.
- **Ambient is a second copy.** `Variant` can only drive a handful of attributes, so each bright
  element has an `AMBIENT` twin at `alpha="0"` that swaps in with `alpha="255"` and a dim grey in
  always-on display: the clock drops to `#7E8B99`, the date to `#55606C`, and the mark, the battery
  and the steps fade out with `Variant target="alpha"`.

```bash
python3 tools/gen_assets.py                    # redraw the mark and both previews
tools/fetch_wff_schema.sh                      # once: official WFF v2 XSD into .wff-schema/
python3 tools/check_watchface.py               # refs, fonts, data sources, layout, XSD
```

`check_watchface.py` also fails when a `Template` uses `%s` on a number (or `%d` on a string),
when a drawable is carried but never drawn, and when the boxes in `watchface.xml` drift away from
the ones the preview is rendered from. Requires Pillow, numpy and OpenCV (contour tracing).

## Credits

- **Font:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font
  License 1.1 — see [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). It ships subset
  to Latin to keep the APK small; a locale that asks for a non-Latin weekday falls back to the
  watch's own font, so the date always reads in the language the watch is set to.
- **Octocat** is a GitHub trademark, and this is a fan-made, non-commercial watch face
  that is not affiliated with, endorsed by or supported by GitHub. Please don't sell it.
- **Code and XML:** GPL-3.0, like the rest of this repository.
