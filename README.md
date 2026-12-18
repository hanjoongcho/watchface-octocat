<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/preview.png" width="240" alt="Octocat Dark"><br>
      <sub><b>Octocat Dark</b></sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/preview-dev.png" width="240" alt="GitHub Dev"><br>
      <sub><b>GitHub Dev</b></sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/preview-dev-mono.png" width="240" alt="GitHub Dev Mono"><br>
      <sub><b>GitHub Dev Mono</b></sub>
    </td>
  </tr>
</table>

# 🖤 Octocat — one watch face, three styles

Three watch faces for the **Galaxy Watch 7** in a single APK, and a switch in **Customize (꾸미기)**
to pick between them:

- **Octocat Dark** — the GitHub mark turned inside out. A 450 × 450 canvas of pure `#000000`, the
  Octocat silhouette filled with `#0D1117` and traced with a 2.5 px silver hairline, the time sitting
  in the cat's head, the charge between its ears, the weather standing on its neck, the Copilot mark
  with the unread notification count at 9 o'clock, and the heart rate and the steps symmetric about
  3 o'clock. Black is the point: on an OLED the field
  around the mark switches off completely.
- **GitHub Dev** — a developer dashboard. The coding Octocat on his laptop with the year's
  contribution graph behind him, and over it a terminal-flavoured read-out: date, a clock with a
  sage colon, a small battery token, a large weather block, steps and heart rate, a snippet of
  Kotlin in four soft syntax inks, the unread notification count and `~ $ git commit`. 0.2.2 pulled
  the whole thing down one notch — GitHub sage instead of neon, `#DCE3EC` instead of pure white,
  and an artwork muted to match — so a dashboard on an AMOLED reads instead of glaring.
- **GitHub Dev Mono** — the same dashboard with every trace of hue taken out. Not a filter over the
  drawn face: the artwork ships as a monochrome copy (luminance under a cool silver tint), the two
  icons that carried colour have their own silver drawings, and the read-out keeps only a five-step
  silver ramp — `#DCE3EC`, `#C8D3E0`, `#8A96A6`, `#6E7B8B`, `#55606C`. Every box is GitHub Dev's
  own, so the two dashboards sit in exactly the same places.

All three are built with the **Watch Face Format (WFF) v2**, so the watch itself draws them: the APK
holds XML, three mark images, nine icons, a picker preview and one font — no executable code at
all. Version **0.2.12** (`versionCode 16`).

## What's on your wrist

**Octocat Dark**

| | |
|---|---|
| 📅 **Date** | `12.17 (THU)` under the ears, 25 px in `#9EAAB9` |
| 🕛 **Clock** | `12:34` across the middle of the head, 94 px white, zero-padded 24-hour |
| 🌤 **Weather** | a 52 px live icon on the neck with `21C` 26 px under it, straight from `[WEATHER.*]`; the same icon and a quiet `--` when the phone has no data to give |
| 🔋 **Battery** | a live gauge between the ears, above the head — cell 34 × 20 with its terminal on the right and a bar that follows `[BATTERY_PERCENT]` — and `64%` beside it at 26 px, in the same ink: green `#5EC27E` above 50%, amber `#E5B85C` from 21 to 50%, `#E57373` at 20% or less |
| 🤖 **Copilot** | the Copilot mark at 9 o'clock, upright at 34 px; while the watch has unread notifications a 34 px speech bubble resting on its head speaks the count in 14 px `#FFFFFF` (`#161B22` pill, `#D2DCE6` hairline) and drifts ±2 px, and with nothing unread the bubble and its number stay hidden |
| ❤️ **Heart rate** | coral heart + beats per minute, coming down from 1 o'clock — a 28 px heart at 61° and the figure on the 68–86° arc of the same r = 200 ring, 30 px in `#9EAAB9`, lined up on one centreline (r = 200); the heart pulses 1.0 ↔ 1.15 every second |
| 👣 **Steps** | 68 px footsteps + today's count with thousands separators (`4,662`), coming up from 6 o'clock, 36 px in `#9EAAB9`; the footsteps rock ±10° every second like a stride |
| 🌙 **AOD** | the outline stays as a dimmed hairline (35%); the weather, the icons and the values leave, with a dim grey clock and date on black |

**GitHub Dev**

| | |
|---|---|
| 📅 **Date** | `12.17 (THU)` in `#8A96A6` with a sage rule under it, 24 px |
| 🕛 **Clock** | `10:09`, 54 px in `#DCE3EC` with a `#4EA86E` `:` — the hour, the colon and the minute are three parts, so the colon can carry its own colour |
| 🔋 **Battery** | a small live token in the upper-left arc — cell 30 × 18, the bar inside it following the charge — with `82%` beside it at 20 px and `BATTERY` at 10 px under the cell; the bar and the figure read the same three steps as the dark style's gauge — green above 50%, `#E5B85C` from 21 to 50%, `#E57373` at 20% or less — over a silver cell |
| 🌤 **Weather** | a 48 px live icon, `21C` at 38 px, the condition name at 17 px and today's `24 / 16` at 14 px, straight from `[WEATHER.*]` (WFF v2); a quiet `--` / `No weather` when the phone has no data to give |
| 👣 **Steps / ❤️ Heart** | footprints (28 px) and a coral heart (20 px) beside `4,662` and `72`, 21 px — the icons say what the numbers are, the way they do on Octocat Dark; the footsteps rock ±10° and the heart pulses 1.0 ↔ 1.15 |
| 💻 **Code** | five 11 px lines of Kotlin over the laptop screen, in four soft syntax inks |
| 🔔 **Notifications** | bell, unread count from `[UNREAD_NOTIFICATION_COUNT]`, `Alerts` |
| ⌨️ **Terminal** | `~ $ git commit` in `#5EC27E` with a matching block cursor and the `#4EA86E` bar under it |
| 🌙 **AOD** | the artwork dims to alpha 75 (about 29%), the read-out leaves, and the date and the clock come back in `#6E7B8B` with a `#3F8E5D` colon |

**GitHub Dev Mono**

| | |
|---|---|
| 🎨 **Read-out** | GitHub Dev's, box for box, in silver instead of sage: `#DCE3EC` for the figures and words, `#C8D3E0` for the accent (colon, rule, bottom bar, battery cell), `#8A96A6` for the labels and the date, `#6E7B8B` for the quietest lines |
| 🌤 **Weather** | the same 48 px sun behind a cloud, drawn in `#6E7B8B` and `#C8D3E0` |
| 👣 **Steps / ❤️ Heart** | the same icons; the heart is `#C8D3E0` rather than coral |
| 🖼 **Artwork** | `bg_octocat_dev_mono`, the Dev artwork's luminance under a 0.94 / 0.97 / 1.02 tint, so its greys read cold |
| 🌙 **AOD** | the artwork at alpha 75, the date at `#6E7B8B` and the clock at `#8A96A6` — one step brighter than the date, the way a silver dial reads — with a `#55606C` colon |

## Switching styles on the watch

1. Long-press the current watch face → swipe to the end of the list → **Customize** (꾸미기).
2. The first row is **Style**, with **Octocat Dark**, **GitHub Dev** and **GitHub Dev Mono** in it.
3. Pick one and press **OK**. The same row appears in **Galaxy Wearable → Watch faces → Customize**
   on the phone.

The face reports itself as editable (`<Editable value="true" />` in `watch_face_info.xml`), which is
what makes the customization screen reachable at all; without it the three styles would ship but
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
   adb install -r watchface-octocat-0.2.12.apk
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
`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD` — renames the APK to
`watchface-octocat-<version>.apk`, verifies the signature, checks that the watch face XML, the font,
the Octocat mark and the preview are packaged, and publishes the APK as both a workflow artifact and
a release asset.

## How it's put together

```
app/src/main/res/raw/watchface.xml        the whole watch face: the style switch + all three styles
app/src/main/res/xml/watch_face_info.xml  picker metadata (preview, editable, multiple instances)
app/src/main/res/drawable-nodpi/          three 450 × 450 marks, nine icons, the picker preview
app/src/main/res/font/                    M PLUS Rounded 1c Bold, Latin subset
docs/preview*.png                         the three styles framed in a Galaxy Watch 7 body, for the READMEs
tools/gen_assets.py                       redraws the marks, the icons, the picker preview and the mockups
tools/check_watchface.py                  XML, resource refs, data sources, styles, layout, XSD
tools/fetch_wff_schema.sh                 pulls the official WFF v2 XSD into .wff-schema/
art/octocat-mark-source.jpg               the shared Octocat artwork the dark outline is traced from
art/octocat-dev-source.png                the GitHub Dev artwork (and the source of the mono copy)
```

### The style switch

A list configuration, declared once for the customization screen and used once in the Scene:

```xml
<UserConfigurations>
  <ListConfiguration id="style" displayName="Style" defaultValue="dark">
    <ListOption id="dark" displayName="Octocat Dark" />
    <ListOption id="dev"  displayName="GitHub Dev" />
    <ListOption id="mono" displayName="GitHub Dev Mono" />
  </ListConfiguration>
</UserConfigurations>
...
<Scene>
  <ListConfiguration id="style">
    <ListOption id="dark"> …the dark style… </ListOption>
    <ListOption id="dev">  …the GitHub Dev style… </ListOption>
    <ListOption id="mono"> …the GitHub Dev Mono style… </ListOption>
  </ListConfiguration>
</Scene>
```

Both sides have to carry the same option ids — that is how the runtime pairs a choice with the
content to draw — and `defaultValue` has to name one of them. `displayName` is a literal here rather
than a string resource, so the rows read the same on every watch. Everything that belongs to one
style lives inside its option, which is also what keeps the three AOD rules apart.

### The canvas

450 × 450 coordinate space, scaled by the system to the watch. Every text box below is exactly one
line tall (the font's ascent plus descent) and carries the alignment its own `Text` gives it.

**Octocat Dark**

| Element | Box `x / y / w / h` | What goes in |
|---|---|---|
| Mark | `0 / 0 / 450 / 450` | `bg_octocat_dark`, dimmed to alpha 90 (~35%) in ambient |
| Date | `75 / 122 / 300 / 36` | `[MONTH].[DAY] ([DAY_OF_WEEK_S])` in caps, 25 px, `#9EAAB9` |
| Clock | `75 / 148 / 300 / 134` | `hh:mm`, 94 px, `#FFFFFF`, `hourFormat="24"` |
| Weather icon | `199 / 302 / 52 / 52` | `icon_weather_large`, centred on (225, 328) |
| Temperature | `125 / 356 / 200 / 40` | `[WEATHER.TEMPERATURE]` + `C`/`F` from `[WEATHER.TEMPERATURE_UNIT]`, 26 px, `#FFFFFF`, centred on (225, 376) |
| Battery gauge | `0 / 0 / 450 / 450` `PartDraw`, upright | cell `175 / 29 / 34 / 20`, terminal `209 / 35 / 4 / 8`, live bar `179 / 33 / 26 / 12` — one copy per step, `#5EC27E` / `#E5B85C` / `#E57373` |
| Battery | `218 / 20 / 80 / 38` | `[BATTERY_PERCENT]%`, 26 px, in the ink of its step |
| Copilot | `21 / 217 / 34 / 34` | `icon_copilot`, upright, centred on (38, 234) |
| Notification bubble | `21 / 185 / 34 / 34` in `Group notification_bubble` | `icon_bubble`, `#161B22` pill with a `#D2DCE6` hairline and tail resting on the Copilot mark, drifting ±2 px; drawn only while `[UNREAD_NOTIFICATION_COUNT] > 0` |
| Notification count | `21 / 187 / 34 / 21` | `[UNREAD_NOTIFICATION_COUNT]`, 14 px `#FFFFFF`, centred in the bubble on (38, 197.5) |
| Heart icon | `386 / 114 / 28 / 28`, `angle="61"` | `icon_heart`, `#F87171`, a 56 px drawing in a 28 px box on r = 200 at 61° — the centreline its 30 px figure rides on — pulsing 1.0 ↔ 1.15 every second |
| Heart rate | `0 / 0 / 450 / 450` `PartText` | `[HEART_RATE]`, `TextCircular` r = 200, 68–86°, `CLOCKWISE`, 30 px, `#9EAAB9` |
| Steps icon | `297 / 343 / 68 / 68`, `angle="325"` | `icon_steps`, `#FFFFFF` / `#D2DCE6`, a 136 px drawing in a 68 px box on r = 185 at 145°, rocking ±10° every second |
| Steps | `0 / 0 / 450 / 450` `PartText` | `numberFormat("#,###", [STEP_COUNT])`, `TextCircular` r = 200, 133–95°, `COUNTER_CLOCKWISE`, 36 px, `#9EAAB9` |

The mark is traced, not drawn: `tools/gen_assets.py` thresholds the white cat out of the artwork,
clips the body to the ring's circle, enlarges it 1.10× around the vertical axis (x = 225, zero
horizontal shift) and lifts it 36 px so the ears and tail stay inside the bezel. It then smooths the
edge (bicubic upscale, light blur, threshold) and renders the whole thing at 4× onto an
1800 × 1800 canvas — fill, hairline and all — before averaging down to 450 × 450. That last step is
what makes the hairline clean at watch size; a plain downscale leaves it ragged. The heart (for its
22 px box) is drawn the same way at 4× and averaged down to 56 × 56 (the same 56 px drawing serves the
28 px box it grew into in 0.2.11), the footsteps to 136 × 136
for the 68 px box they grew into in 0.2.10, and the speech bubble to 68 × 68 for its 34 px box, so
the renderer fits a crisp drawing instead of enlarging a small one, and a turned icon shows no
staircase on the curved edge.

0.2.5 is the layout the wrist asked for. The charge came off the rim and went up between the ears —
the one part of the mark with nothing on it at all — as a horizontal 28 × 17 cell with its terminal
on the right and the percentage beside it, centred on x = 225 with its middle on y = 39, 30 px above
the ears' own hairline. That freed the right edge for two figures, split symmetric about 3 o'clock:
the heart rate comes down from 1 o'clock (icon at 62°, figure on the 67–81° arc) and the steps come
up from 6 o'clock (icon at 138°, 133–110° `COUNTER_CLOCKWISE`, so the number reads upright instead of
hanging off the curve). Every block on that side keeps its icon → figure order going clockwise, which
is what a wrist reads without turning. Each arc is long enough for the widest reading it carries —
three digits of heart rate (57 px at 30 px, 16.3° at r = 200; 0.2.12) and five digits of steps with their thousands
comma (127 px, 36.4°) — so nothing is squeezed. The steps icons ride at r = 185 and the heart at
r = 200, the centreline its 30 px figure centres on (0.2.12), 5 px inside the r = 222 edge the round
glass crops to at the top of its beat. 9 o'clock took the third reading: the Copilot
mark, upright at 34 px on (38, 234), with the watch's unread notification count over its head. The
charge is still a live vector gauge rather than a picture — three copies of it, one per ink — and the
mark itself is untouched: full size, 1.10×, centred on x = 225 with zero shrink.

0.2.6 adds three small motions and the Copilot's voice. The unread count sits inside a speech
bubble above the Copilot mark — a 44 × 44 `#161B22` pill with the mark's own `#D2DCE6` hairline and a
tail pointing down at the mark — and only while `[UNREAD_NOTIFICATION_COUNT] > 0`; the zero branch
draws nothing, so the mark stands alone when there is nothing to say. A `Group` carries the bubble
and its 22 px white count together and drifts both ±2 px up and down. The footsteps grew from 28 to
36 px and moved to r = 193 at 140°, which keeps the box 3.6 px inside the r = 222 glass and its ink
5 px clear of the count that starts at 133°. The hearts on all three styles swell 1.0 ↔ 1.15.

0.2.7 settles the bubble onto the mark: its box drops from y = 160 to y = 176 so the tail tip lands
on the top of the Copilot mark (y = 217) and its corners reach only r = 215 inside the r = 222
glass. It also moves every motion onto wall-clock time, because the Watch 7 runtime does not loop
an `<Animation>` on its own without a data change: each `Transform` reads
`([SECOND] + [MILLISECOND] / 1000.0)` — `-2 * cos(… * 2.513274)` for the bubble's 2.5 s float,
`1.075 - 0.075 * cos(… * 6.283185)` for the hearts' 1 s beat (`scaleX` and `scaleY`),
`320 + 10 * sin(… * 6.283185)` for the dark footsteps (and `10 * sin(…)` on the two dashboards),
±10° once a second. Every period divides 60 s (60 or 24 turns a minute), so no loop has a seam at
the minute boundary, and every moving part still drops to `alpha="0"` in ambient.

0.2.8 answers three things the wrist found tight. The heart icon steps back from 62° to 58° (same
r = 196) and the heart rate arc moves from 67–81° to 69–83°, so a heart at the top of its 1.15×
beat no longer sits in the digits' face — at 58° it still keeps 6.4 px clear of the ear's hairline.
The footsteps grow again, from 36 to 42 px, and settle on r = 190 at 141°: through the whole ±10°
rock their farthest corner reaches only r = 215 inside the r = 222 glass, and their ink keeps
16.5 px (14.3 px at the end of the rock) from the count that starts at 133°. And the bubble's count
drops from 22 to 17 px in a 25 px line at (16, 180), centred in the pill, so even two digits sit
comfortably inside it. The dark step count also gains the thousands separators the dashboards
already had — `numberFormat("#,###", [STEP_COUNT])` behind a `%s` template — and the steps arc end
moves from 110° to 108° (25°, 87 px at r = 200) so five digits and their comma (`14,662`, 83 px,
24°) still fit with a degree to spare.

0.2.9 trims what the wrist found heavy and grows what it squinted at. The speech bubble shrinks
from 44 × 44 to 34 × 34 — the same width as the Copilot mark under it — at (21, 185) with its tail
tip still on the mark's top (y = 217), and its count drops from 17 to 14 px in a 21 px line at
(21, 187), centred on (38, 197.5): two digits leave 7 px clear on each side of the 30 px pill. The
heart icon shrinks from 28 to 22 px and moves from 58° to 61° on r = 196 (still 9.3 px clear of the
ear's hairline at the top of its 1.15× beat), and the heart rate arc moves from 69–83° to 67–81°,
so the beating heart sits 12 px from its first digit instead of about 25 px. The footsteps grow
from 42 to 46 px at the same 141° / r = 190: the far corner reaches r = 217.4 at the end of the
±10° rock, inside the r = 222 glass, and the ink keeps 13.0 px from the count at the end of the
rock. The charge between the ears grows from 28 × 17 to 34 × 20, its percentage from 22 to 26 px,
and the block still centres on x = 225 with its middle on y = 39; the 26 px figure (y = 20 to 58)
ends 6 px above the ears' hairline at y = 64.

0.2.10 grows what the wrist still squinted at. The footsteps grow 1.5× from 46 to 68 px and settle
5 px further in at r = 185, now at 145° (turned 325): the drawing's ink reaches r = 217.5 at the
end of the ±10° rock, 4.5 px inside the r = 222 glass, keeps 40.7 px off the mark's hairline and
18.7 px from the count at the rock end; their source is redrawn at 136 × 136 so the 68 px box is
a clean halving rather than an enlargement. The step count grows 1.5× from 24 to 36 px on the
same r = 200 ring, and its arc extends from 108° to 95° (38°, 133 px at r = 200) so five digits
and their comma (`14,662`, 127 px, 36.4°) fit with a degree and a half to spare; the end at 95°
still leaves 14° between the count and the heart rate arc at 81°.

0.2.11 answers the wrist's "the heart sits low next to the numbers". The heart rate grows from 24 to
30 px and the heart from 22 to 28 px, and the two now share one centreline. Drawing `TextCircular`
on its baseline — the preview's model then — a 30 px figure on the shared r = 200 ring would reach
r = 222, the edge the glass crops to, with its ink centred near r = 211, beyond where a 28 px heart
can ride and stay inside the glass. The heart rate therefore curves on its own r = 192 circle
(width 384), putting the digits' ink band at r = 191–214, centred on r = 203, and the heart moves
from r = 196 to r = 203 (box at (389, 113)): the beating heart's outer corner reaches r = 219.9
(2.1 px inside the r = 222 glass) and its inner corner keeps 12 px off the right ear's hairline.
The arc moves from 67–81° to 68–86° (18°, 60 px at r = 192) so three digits (57 px, 17.0°, as in
100–199) fit with a degree to spare, and the end at 86° still leaves 9° to the steps arc at 95°.

0.2.12 answers the wrist screenshot. Wear OS 5 centres `TextCircular` glyphs on the circle
(width 400 → centreline r = 200), not on their baseline, so 0.2.11's own r = 192 circle pulled the
digits inward while the heart at r = 203 sat outside them. The heart rate is back on the r = 200
ring (width 400, the steps' ring) and the heart moves from r = 203 to r = 200 (box at (386, 114)):
the digits' ink band runs r = 187–210, centred on r = 199 — the heart's own centreline. At the top
of its 1.15× beat the heart's outer corner reaches r = 216.8 (5.2 px inside the r = 222 glass) and
its inner corner keeps 9.7 px off the right ear's hairline. The arc stays 68–86° (18°, 63 px at
r = 200) so three digits (57 px, 16.3°) fit with 1.7° to spare.

**GitHub Dev**

The palette is one table in `tools/gen_assets.py`, and the read-out draws from nothing else:
`#DCE3EC` for every figure and word, `#C8D3E0` for the cell and the
snippet's plain lines, `#8A96A6` for the labels and the date, `#6E7B8B` for the quietest lines and
the dim twins, `#4EA86E` for the colon, the rule and the bottom bar, `#5EC27E` for the terminal and
its cursor, `#3F8E5D` for the terminal's hairline border, `#7AA2F7` / `#B084EB` for the two
syntax inks, and the charge's three steps — `#5EC27E` above 50%, `#E5B85C` from 21 to 50%, and
`#E57373` at 20% or less, on the bar and on the figure beside it. The artwork and the weather icon go through the same `tone_down`: each pixel is mixed
85% toward its own luminance and then scaled to 92%, which mutes the neon greens and the sun's
yellow without touching the black field — `#060B14` stays `#060B14`, so an OLED still switches it
off. Every box below also stays inside the r = 222 circle the device crops to around (225, 225);
the mockup in `docs/` frames the whole 450 × 450 canvas in a round body, so it would happily show
what the wrist loses.

| Element | Box `x / y / w / h` | What goes in |
|---|---|---|
| Artwork | `0 / 0 / 450 / 450` | `bg_octocat_dev`, toned down, alpha 75 (~29%) in ambient |
| Battery gauge | `0 / 0 / 450 / 450` `PartDraw` | cell `96 / 60 / 30 / 18`, terminal `126 / 65 / 4 / 8`, live bar `100 / 64 / 22 / 10` |
| Battery | `136 / 54 / 60 / 30` | `[BATTERY_PERCENT]%`, 20 px, with `BATTERY` at `96 / 81 / 80 / 17`, 10 px `#6E7B8B` |
| Weather icon | `212 / 46 / 48 / 48` | `icon_weather`, sun behind a cloud, toned down |
| Temperature | `268 / 43 / 74 / 54` | `[WEATHER.TEMPERATURE]` + `C`/`F` from `[WEATHER.TEMPERATURE_UNIT]`, 38 px |
| Condition | `268 / 96 / 100 / 25` | `[WEATHER.CONDITION_NAME]`, 17 px `#8A96A6` |
| High / low | `268 / 121 / 100 / 21` | `[WEATHER.DAYS.0.TEMPERATURE_HIGH] / …_LOW`, 14 px `#6E7B8B` |
| Date | `58 / 116 / 200 / 36` | `12.17 (THU)`, 24 px `#8A96A6`, rule `58,156 → 201,156` in `#4EA86E` |
| Clock | hour `54 / 162 / 74 / 82` `align="END"`, colon `128 / 162 / 26 / 82` `align="CENTER"`, minute `154 / 162 / 78 / 82` `align="START"` | 54 px `#DCE3EC`, sage `:` |
| Steps icon | `26 / 246 / 28 / 28` | `icon_steps`, upright, centre y 260, level with the figure, rocking ±10° |
| Steps | `62 / 244 / 100 / 32` | `numberFormat("#,###", [STEP_COUNT])`, 21 px, 8 px clear of the 28 px icon |
| Heart icon | `132 / 250 / 20 / 20` | `icon_heart`, upright, centre y 260, level with the figure, pulsing 1.0 ↔ 1.15 |
| Heart | `158 / 244 / 60 / 32` | `[HEART_RATE]`, 21 px |
| Code | `250 / 158+i·15 / 150 / 18`, i = 0…4 | five 11 px lines, in four syntax inks |
| Notifications | pill `100 / 346 / 100 / 34` | `icon_bell` at `110 / 355`, `[UNREAD_NOTIFICATION_COUNT]`, `Alerts` |
| Terminal | pill `208 / 346 / 136 / 34` | `~ $ git commit`, 14 px `#5EC27E`, cursor `321 / 351 / 8 / 18`, sage bar `176 / 392 / 98 / 4` |

The battery and the weather share the top row: the cell is a token in the upper-left arc, because a
charge is glanced at, while the reading a wrist is actually after — a 48 px icon and a 38 px
temperature — sits in the open space beside it (x = 212 to x = 342) rather than out at the rim. 0.2.3
slides the token 14 px right: it was crowding the left bezel while the right of the top row stood
empty. The bottom two pills are sized to their content and centred on the canvas, so the row runs
from x = 100 to x = 344 and at y = 380 sits about 24 px inside the bezel.

**GitHub Dev Mono**

Identical coordinates, so the table above is this style's table too — only the inks and two icons
change. The palette is one silver ramp: `#DCE3EC` for every figure and word (and the terminal
prompt and its cursor), `#C8D3E0` for what the sage was — the colon, the rule, the bottom bar, the
battery cell, the snippet's plain lines — `#8A96A6` for the labels, the date, the weather condition
and the `val` line's place in the code, `#6E7B8B` for the high/low and the empty-weather copy, and
`#55606C` for the terminal's hairline border and the dim colon. The two near-black pill fills are
the ones GitHub Dev uses, since they sit on the artwork rather than on the read-out.

The artwork is not the Dev PNG with a filter applied at draw time: `bg_octocat_dev_mono.png` is the
Dev artwork's luminance scaled by 0.94 / 0.97 / 1.02 per channel, so every grey carries a little
more blue than red and the face reads cold rather than muddy. The weather icon and the heart are
drawn again in silver for the same reason — a pasted colour icon would be the one warm thing on the
face.

### Things the format makes you do

- **`hh`, not `HH`.** The WFF v2 schema spells a time pattern as `(h{1,2}):m{1,2}`, so the
  zero-padded 24-hour time is `format="hh:mm"` plus `hourFormat="24"`. The schema also accepts a
  bare `hh` or `mm`, which is what lets the GitHub Dev clock be three parts: the hour in a box it is
  right-aligned in, the colon on its own in the next, the minute left-aligned in the third. Split
  that way the colon can carry the sage without touching the digits, and the two halves stay put
  whatever the hour reads.
- **A gauge is drawn, and it moves.** There is no icon to scale, so every style's battery is a
  `PartDraw` — a stroked `RoundRectangle` for the cell, filled ones for the terminal and the bar —
  and the bar's `width` is a `Transform`:
  `clamp(22 * clamp([BATTERY_PERCENT], 0, 100) / 100.0, 2, 22)` (the cell is 30 × 18 on the
  dashboards; the dark style's head gauge is `clamp(26 * …, 2, 26)` on a 34 × 20 cell). Two
  `clamp`s: the inner one keeps a bad reading in range, the outer leaves a 2 px sliver so an empty
  battery still reads as a gauge rather than as nothing. The shapes carry absolute canvas
  coordinates and the `PartDraw` spans the canvas, so nothing depends on how a renderer offsets a
  part's own origin. The dark style's gauge sits upright between the ears, where 12 o'clock has no
  curve to follow; the two dashboards leave theirs upright in the upper-left arc as well. (0.2.4
  turned the dark one 89° on the rim with a normalized pivot; 0.2.5 lifted it off the rim.)
- **A charge reads in three steps, and each step is a Condition branch.** WFF v2 has no colour
  `Transform` for a shape's fill, so the scale is the same trick the weather uses: `<= 20` and
  `<= 50` are declared in one `<Condition>`'s `<Expressions>`, one `Compare` branch draws the gauge
  and the figure in `#E57373`, a second draws the amber `#E5B85C`, and the `Default` branch keeps the
  green `#5EC27E`. A Condition draws the first `Compare` that holds, which is why the darkest step
  is declared first. GitHub Dev Mono deliberately has no second or third branch: a hue would break
  the one thing that style is — a silver ramp with nothing warm in it at all.
- **Motion is a Transform on wall-clock time.** Each moving part carries a `<Transform>` whose value
  reads `([SECOND] + [MILLISECOND] / 1000.0)` — no `[ANIMATION_VALUE]` and no `<Animation>` child,
  because the Watch 7 runtime does not loop an animation on its own without a data change (0.2.6
  did, and the parts sat still). A cosine gives the bubble its seam-free ±2 px float every 2.5 s
  and the heart its 1.0 ↔ 1.15 beat every 1 s; a sine gives the footsteps their ±10° stride every
  1 s. Every period divides 60 s — 24 or 60 whole turns a minute — so the loop has no seam at the
  minute boundary. The same `alpha="0"` ambient `Variant` that hides a still icon hides its motion
  too.
- **The dark face reads the rim symmetric about 3 o'clock.** `TextCircular` is the only way to bend
  text, and an angle of 0° is 12 o'clock. The heart rate comes down from 1 o'clock on 67–81°
  `CLOCKWISE` (glyph tops facing out), the steps come up from 6 o'clock on 133–95°
  `COUNTER_CLOCKWISE` (tops facing in, so the count reads upright instead of hanging upside down off
  the curve), and both start with their icon the way the eye expects. 9 o'clock carries the Copilot
  mark and the notification count upright instead — there is nothing to follow there, and a count
  that small is easier to read straight. `check_watchface.py` measures every one of them against the
  mark's own ink and the r = 222 bezel.
- **Weather arrives as a condition, not a promise.** `[WEATHER.IS_AVAILABLE]` is checked in a
  `<Condition>`: the live figures are the `Compare` branch, and a `<Default>` branch draws a quiet
  placeholder for the phone that has not handed weather to the watch. Reading
  `[WEATHER.TEMPERATURE]` without that check is how a watch face ends up showing `0C` on a June
  afternoon. The high and low are today's from the daily forecast — `WEATHER.DAYS.0.*`, the form the
  v2 schema and the data source reference both spell out.
- **Ambient is a second copy.** `Variant` can only drive a handful of attributes, so each bright
  element is either dropped with `Variant target="alpha" value="0"` or given an `AMBIENT` twin at
  `alpha="0"` that swaps in with `alpha="255"` and a dim grey. The dark mark dims to 90 (~35%) and a
  dashboard's artwork to 75 (~29%); on the dark face the clock drops to `#7E8B99` and the date to
  `#55606C`, on GitHub Dev both to `#6E7B8B` with a `#3F8E5D` colon, on GitHub Dev Mono the date to
  `#6E7B8B` and the clock to `#8A96A6` with a `#55606C` colon. Nothing else stays lit, which is what
  keeps an always-on OLED from burning a dashboard into itself.

```bash
python3 tools/gen_assets.py                    # redraw the marks, the icons and the three mockups
tools/fetch_wff_schema.sh                      # once: official WFF v2 XSD into .wff-schema/
python3 tools/check_watchface.py               # refs, fonts, data sources, styles, layout, XSD
```

`check_watchface.py` also fails when a `Template` uses `%s` on a number (or `%d` on a string), when
a drawable is carried but never drawn, when the style configuration and the Scene disagree about
their option ids, when a gauge loses its `[BATTERY_PERCENT]` `Transform`, when a charge step loses
its ink or its place in the scale (or GitHub Dev Mono grows one), when the unread-notification bubble loses its `[UNREAD_NOTIFICATION_COUNT] > 0` gate or sits outside
it, when a `Transform` motion loses its continuous clock `([SECOND] + [MILLISECOND] / 1000.0)`, reads `[ANIMATION_VALUE]`, or still carries an `Animation` child, when
a bright part has no `AMBIENT` twin, when a dashboard colour is outside its own palette (or brings
back 0.2.1's white and neon), when `bg_octocat_dev.png` or `bg_octocat_dev_mono.png` stops matching
the artwork it was derived from, when a dashboard box or shape reaches past the r = 222 bezel or an
Octocat Dark figure reaches past it or onto the mark's own hairline, when the boxes, ring angles,
gauge shapes, pill shapes, alignments or font sizes in `watchface.xml` drift away from the ones each
preview is rendered from, or when a mockup in `docs/` stops being the Galaxy Watch 7 frame that
`gen_assets.py` draws around the real 450 × 450 canvas. Its layout, bezel, palette and artwork
checks each run once per dashboard, which is what keeps GitHub Dev and GitHub Dev Mono at the same
coordinates. Requires Pillow and numpy.

## Credits

- **Font:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font
  License 1.1 — see [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). The copy in the APK is subsetted to
  Latin to keep it small; a locale that asks for a non-Latin weekday falls back to the watch's own
  font, so the date always reads in the language the watch is set to.
- **Octocat** is a GitHub trademark, and this is a fan-made, non-commercial watch face
  that is not affiliated with, endorsed by or supported by GitHub. Please don't sell it.
- **Code and XML:** GPL-3.0, like the rest of this repository.
