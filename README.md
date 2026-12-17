<p align="center">
  <img src="docs/preview.png" width="300" alt="Octocat Dark">
  <img src="docs/preview-dev.png" width="300" alt="GitHub Dev">
</p>

# 🖤 Octocat — one watch face, two styles

Two watch faces for the **Galaxy Watch 7** in a single APK, and a switch in **Customize (꾸미기)** to
pick between them:

- **Octocat Dark** — the GitHub mark turned inside out. A 450 × 450 canvas of pure `#000000`, the
  Octocat silhouette filled with `#0D1117` and traced with a 2.5 px silver hairline, the time sitting
  in the cat's head. Black is the point: on an OLED the field around the mark switches off completely.
- **GitHub Dev** — a developer dashboard. The coding Octocat on his laptop with the year's
  contribution graph behind him, and over it a terminal-flavoured read-out: date, a clock with a
  sage colon, a small battery token, a large weather block, steps and heart rate, a snippet of
  Kotlin in four soft syntax inks, the unread notification count and `~ $ git commit`. 0.2.2 pulls
  the whole thing down one notch — GitHub sage instead of neon, `#DCE3EC` instead of pure white,
  and an artwork muted to match — so a dashboard on an AMOLED reads instead of glaring.

Both are built with the **Watch Face Format (WFF) v2**, so the watch itself draws them: the APK holds
XML, two mark images, four icons and one font — no executable code at all. Version **0.2.2**
(`versionCode 6`).

## What's on your wrist

**Octocat Dark**

| | |
|---|---|
| 📅 **Date** | `12.17 (THU)` under the ears, 25 px in `#9EAAB9` |
| 🕛 **Clock** | `12:34` across the middle of the head, 94 px white, zero-padded 24-hour |
| 🔋 **Battery** | a live vector gauge on the neck — the bar inside the cell follows the charge — with `64%` stacked under it, 28 px white |
| ❤️ **Heart rate** | coral heart + beats per minute curving up the top-left bezel, 24 px in `#9EAAB9` |
| 👣 **Steps** | footsteps + today's count curving along the bottom-right bezel, 24 px in `#9EAAB9` |
| 🌙 **AOD** | the outline stays as a dimmed hairline (35%); the gauge, icons and values leave, with a dim grey clock and date on black |

**GitHub Dev**

| | |
|---|---|
| 📅 **Date** | `12.17 (THU)` in `#8A96A6` with a sage rule under it, 24 px |
| 🕛 **Clock** | `10:09`, 54 px in `#DCE3EC` with a `#4EA86E` `:` — the hour, the colon and the minute are three parts, so the colon can carry its own colour |
| 🔋 **Battery** | a small live token in the upper-left arc — cell 30 × 18, the bar inside it following the charge — with `82%` beside it at 20 px and `BATTERY` at 10 px under the cell |
| 🌤 **Weather** | a 48 px live icon, `21C` at 38 px, the condition name at 17 px and today's `24 / 16` at 14 px, straight from `[WEATHER.*]` (WFF v2); a quiet `--` / `No weather` when the phone has no data to give |
| 👣 **Steps / ❤️ Heart** | footprints (24 px) and a coral heart (20 px) beside `4,662` and `72`, 21 px — the icons say what the numbers are, the way they do on Octocat Dark |
| 💻 **Code** | five 11 px lines of Kotlin over the laptop screen, in four soft syntax inks |
| 🔔 **Notifications** | bell, unread count from `[UNREAD_NOTIFICATION_COUNT]`, `Alerts` |
| ⌨️ **Terminal** | `~ $ git commit` in `#5EC27E` with a matching block cursor and the `#4EA86E` bar under it |
| 🌙 **AOD** | the artwork dims to alpha 75 (about 29%), the read-out leaves, and the date and the clock come back in `#6E7B8B` with a `#3F8E5D` colon |

## Switching styles on the watch

1. Long-press the current watch face → swipe to the end of the list → **Customize** (꾸미기).
2. The first row is **Style**, with **Octocat Dark** and **GitHub Dev** in it.
3. Pick one and press **OK**. The same row appears in **Galaxy Wearable → Watch faces → Customize**
   on the phone.

The face reports itself as editable (`<Editable value="true" />` in `watch_face_info.xml`), which is
what makes the customization screen reachable at all; without it the two styles would ship but
nothing would offer them.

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
   adb install -r watchface-octocat-0.2.2.apk
   ```

5. **On the watch**, long-press the current watch face → swipe to the end → **Add watch face**
   → pick **Octocat**, then **Customize** to choose the style.

## Build it yourself

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Signed releases are built by GitHub Actions when a `v*` tag is pushed, or on demand from the
**Actions → Release APK → Run workflow** button. The workflow expects four repository secrets —
`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD` — prints the package name and
version it built, verifies the signature, checks that both marks, the icons, the font and the
preview are packaged, and publishes the APK as both a workflow artifact and a release asset.

## How it's put together

```
app/src/main/res/raw/watchface.xml        the whole watch face: the style switch + both styles
app/src/main/res/xml/watch_face_info.xml  picker metadata (preview, editable, multiple instances)
app/src/main/res/drawable-nodpi/          both 450 x 450 marks, four icons, the picker preview
app/src/main/res/font/                    M PLUS Rounded 1c Bold, Latin subset
tools/gen_assets.py                       redraws the marks, the icons and both previews
tools/check_watchface.py                  XML, resource refs, data sources, layout, XSD
tools/fetch_wff_schema.sh                 pulls the official WFF v2 XSD into .wff-schema/
art/octocat-mark-source.jpg               the shared Octocat artwork the dark outline is traced from
art/octocat-dev-source.png                the GitHub Dev artwork
```

### The style switch

A list configuration, declared once for the customization screen and used once in the Scene:

```xml
<UserConfigurations>
  <ListConfiguration id="style" displayName="Style" defaultValue="dark">
    <ListOption id="dark" displayName="Octocat Dark" />
    <ListOption id="dev"  displayName="GitHub Dev" />
  </ListConfiguration>
</UserConfigurations>
...
<Scene>
  <ListConfiguration id="style">
    <ListOption id="dark"> …the dark style… </ListOption>
    <ListOption id="dev">  …the GitHub Dev style… </ListOption>
  </ListConfiguration>
</Scene>
```

Both sides have to carry the same option ids — that is how the runtime pairs a choice with the
content to draw — and `defaultValue` has to name one of them. `displayName` is a literal here
rather than a string resource, so the rows read the same on every watch. Everything that belongs to
one style lives inside its option, which is also what keeps the two AOD rules apart.

### The canvas

450 × 450 coordinate space, scaled by the system to the watch. Every text box below is exactly one
line tall (the font's ascent plus descent) and aligned the way its `Text` says.

**Octocat Dark**

| Element | Box `x / y / w / h` | What goes in |
|---|---|---|
| Mark | `0 / 0 / 450 / 450` | `bg_octocat_dark`, dimmed to alpha 90 (~35%) in ambient |
| Date | `75 / 122 / 300 / 36` | `[MONTH].[DAY] ([DAY_OF_WEEK_S])` in caps, 25 px, `#9EAAB9` |
| Clock | `75 / 148 / 300 / 134` | `hh:mm`, 94 px, `#FFFFFF`, `hourFormat="24"` |
| Battery gauge | `0 / 0 / 450 / 450` `PartDraw` | cell `205 / 324 / 34 / 24`, terminal `241 / 331 / 4 / 10`, live bar `209 / 328 / 26 / 16` in `#FFFFFF` |
| Battery | `150 / 352 / 150 / 40` | `[BATTERY_PERCENT]%`, 28 px, `#FFFFFF`, centred on (225, 372) |
| Heart icon | `15 / 162 / 28 / 28`, `angle="284"` | `icon_heart`, `#F87171`, on the ring at r = 202 |
| Heart rate | `0 / 0 / 450 / 450` `PartText` | `[HEART_RATE]`, `TextCircular` r = 202, 289–310°, `CLOCKWISE`, 24 px, `#9EAAB9` |
| Steps icon | `304 / 387 / 32 / 32`, `angle="332"` | `icon_steps`, `#FFFFFF` / `#D2DCE6`, on the ring at r = 202 |
| Steps | `0 / 0 / 450 / 450` `PartText` | `[STEP_COUNT]`, `TextCircular` r = 202, 145–110°, `COUNTER_CLOCKWISE`, 24 px, `#9EAAB9` |

The mark is traced, not drawn: `tools/gen_assets.py` thresholds the white cat out of the artwork,
clips the body to the ring's circle, enlarges it 1.10× around the vertical axis (x = 225, zero
horizontal shift) and lifts it 36 px so the ears and tail stay inside the bezel. It then smooths the
edge (bicubic upscale, light blur, threshold) and renders the whole thing at 4× onto an
1800 × 1800 canvas — fill, hairline and all — before averaging down to 450 × 450. That last step is
what makes the hairline clean at watch size; a plain downscale leaves it ragged. The two bezel icons
are drawn the same way at 4× and averaged down to their native size, 28 × 28 and 32 × 32, so the
renderer never scales them.

**GitHub Dev**

The palette is one table in `tools/gen_assets.py`, and the read-out draws from nothing else:
`#DCE3EC` for every figure and word (and for the battery bar), `#C8D3E0` for the cell and the
snippet's plain lines, `#8A96A6` for the labels and the date, `#6E7B8B` for the quietest lines and
the dim twins, `#4EA86E` for the colon, the rule and the bottom bar, `#5EC27E` for the terminal and
its cursor, `#3F8E5D` for the terminal's hairline border, and `#7AA2F7` / `#B084EB` for the two
syntax inks. The artwork and the weather icon go through the same `tone_down`: each pixel is mixed
85% toward its own luminance and then scaled to 92%, which mutes the neon greens and the sun's
yellow without touching the black field — `#060B14` stays `#060B14`, so an OLED still switches it
off. Every box below also stays inside the r = 222 circle the device crops to around (225, 225);
the square preview in `docs/` would happily show what the wrist loses.

| Element | Box `x / y / w / h` | What goes in |
|---|---|---|
| Artwork | `0 / 0 / 450 / 450` | `bg_octocat_dev`, toned down, alpha 75 (~29%) in ambient |
| Battery gauge | `0 / 0 / 450 / 450` `PartDraw` | cell `82 / 60 / 30 / 18`, terminal `112 / 65 / 4 / 8`, live bar `86 / 64 / 22 / 10` |
| Battery | `122 / 54 / 60 / 30` | `[BATTERY_PERCENT]%`, 20 px, with `BATTERY` at `82 / 81 / 80 / 17`, 10 px `#6E7B8B` |
| Weather icon | `212 / 46 / 48 / 48` | `icon_weather`, sun behind a cloud, toned down |
| Temperature | `268 / 43 / 74 / 54` | `[WEATHER.TEMPERATURE]` + `C`/`F` from `[WEATHER.TEMPERATURE_UNIT]`, 38 px |
| Condition | `268 / 96 / 100 / 25` | `[WEATHER.CONDITION_NAME]`, 17 px `#8A96A6` |
| High / low | `268 / 121 / 100 / 21` | `[WEATHER.DAYS.0.TEMPERATURE_HIGH] / …_LOW`, 14 px `#6E7B8B` |
| Date | `58 / 116 / 200 / 36` | `12.17 (THU)`, 24 px `#8A96A6`, rule `58,156 → 201,156` in `#4EA86E` |
| Clock | hour `54 / 162 / 74 / 82` `align="END"`, colon `128 / 162 / 26 / 82` `align="CENTER"`, minute `154 / 162 / 78 / 82` `align="START"` | 54 px `#DCE3EC`, sage `:` |
| Steps icon | `28 / 248 / 24 / 24` | `icon_steps`, upright, centre y 260, level with the figure |
| Steps | `58 / 244 / 100 / 32` | `numberFormat("#,###", [STEP_COUNT])`, 21 px |
| Heart icon | `132 / 250 / 20 / 20` | `icon_heart`, upright, centre y 260, level with the figure |
| Heart | `158 / 244 / 60 / 32` | `[HEART_RATE]`, 21 px |
| Code | `250 / 158+i·15 / 150 / 18`, i = 0…4 | five 11 px lines, in four syntax inks |
| Notifications | pill `100 / 346 / 100 / 34` | `icon_bell` at `110 / 355`, `[UNREAD_NOTIFICATION_COUNT]`, `Alerts` |
| Terminal | pill `208 / 346 / 136 / 34` | `~ $ git commit`, 14 px `#5EC27E`, cursor `321 / 351 / 8 / 18`, sage bar `176 / 392 / 98 / 4` |

The battery and the weather share the top row: the cell is a token in the upper-left arc, because a
charge is glanced at, while the block a wrist is asked for — a 48 px icon over a 38 px temperature —
sits in the open space beside it (x = 212 to x = 342) rather than out at the rim. The bottom two
pills are sized to their content and centred on the canvas, so the row runs from x = 100 to x = 344
and at y = 380 sits 24 px inside the bezel.

### Things the format makes you do

- **`hh`, not `HH`.** The WFF v2 schema spells a time pattern as `(h{1,2}):m{1,2}`, so the
  zero-padded 24-hour time is `format="hh:mm"` plus `hourFormat="24"`. The schema also accepts a
  bare `hh` or `mm`, which is what lets the GitHub Dev clock be three parts: the hour in a box it is
  right-aligned in, the colon on its own in the next, the minute left-aligned in the third. Split
  that way the colon can carry the sage without touching the digits, and the two halves stay put
  whatever the hour reads.
- **The battery is drawn, and it moves.** There is no icon to scale, so each gauge is a `PartDraw`
  — a stroked `RoundRectangle` for the cell, a filled one for the terminal and one for the bar —
  and the bar's `width` is a `Transform`:
  `clamp(26 * clamp([BATTERY_PERCENT], 0, 100) / 100.0, 2, 26)` (`22` and `2, 22` on GitHub Dev,
  whose cell is 30 × 18). Two `clamp`s: the inner one keeps a bad reading in range, the outer
  leaves a 2 px sliver so an empty battery still reads as a gauge rather than as nothing. The
  shapes carry absolute canvas coordinates and the `PartDraw`
  spans the canvas, so nothing depends on how a renderer offsets a part's own origin.
- **The dark face bends two figures round the rim.** `TextCircular` is the only way to bend text, and
  an angle of 0° is 12 o'clock. The heart rate rides 289–310° `CLOCKWISE` (glyph tops facing out,
  the number reading upward) and the steps ride 145–110° `COUNTER_CLOCKWISE` (tops facing in, so the
  number reads upright instead of hanging upside down off the curve). Both stop short of the ears:
  the mark is 1.10× and its hairline reaches r = 200 around 315°, which would run through the digits.
- **Weather arrives as a condition, not a promise.** `[WEATHER.IS_AVAILABLE]` is checked in a
  `<Condition>`: the live figures are the `Compare` branch, and a `<Default>` branch draws a dim
  `--` and `No weather` for the phone that has not handed weather to the watch. Reading
  `[WEATHER.TEMPERATURE]` without that check is how a watch face ends up showing `0C` on a June
  afternoon. The high and low are today's from the daily forecast — `WEATHER.DAYS.0.*`, the form the
  v2 schema and the data source reference both spell out.
- **Ambient is a second copy.** `Variant` can only drive a handful of attributes, so each bright
  element is either dropped with `Variant target="alpha" value="0"` or given an `AMBIENT` twin at
  `alpha="0"` that swaps in with `alpha="255"` and a dim grey. The dark mark dims to 90 (~35%) and
  the GitHub Dev artwork to 75 (~29%); on the dark face the clock drops to `#7E8B99` and the date to
  `#55606C`, on GitHub Dev both to `#6E7B8B` with a `#3F8E5D` colon. Nothing else stays lit, which
  is what keeps an always-on OLED from burning a dashboard into itself.

```bash
python3 tools/gen_assets.py                    # redraw the marks, the icons and both previews
tools/fetch_wff_schema.sh                      # once: official WFF v2 XSD into .wff-schema/
python3 tools/check_watchface.py               # refs, fonts, data sources, styles, layout, XSD
```

`check_watchface.py` also fails when a `Template` uses `%s` on a number (or `%d` on a string), when
a drawable is carried but never drawn, when the style configuration and the Scene disagree about
their option ids, when a gauge loses its `[BATTERY_PERCENT]` `Transform`, when a bright part has no
`AMBIENT` twin, when a GitHub Dev colour is outside the softened palette (or brings back 0.2.1's
white and neon), when `bg_octocat_dev.png` drifts from the toned-down artwork, when a GitHub Dev
box or shape reaches past the r = 222 bezel, and when the boxes, ring angles, gauge shapes, pill
shapes, alignments or font sizes in `watchface.xml` drift away from the ones each preview is
rendered from. Requires Pillow and numpy.

## Credits

- **Font:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font
  License 1.1 — see [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). It ships subset
  to Latin to keep the APK small; a locale that asks for a non-Latin weekday falls back to the
  watch's own font, so the date always reads in the language the watch is set to.
- **Octocat** is a GitHub trademark, and this is a fan-made, non-commercial watch face
  that is not affiliated with, endorsed by or supported by GitHub. Please don't sell it.
- **Code and XML:** GPL-3.0, like the rest of this repository.
