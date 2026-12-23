**English** · [한국어](styles-and-specs.ko.md)

# Styles & Specs

This page is the detailed reference for what the three styles draw: every element, its px size and hex ink, the 450 × 450 canvas coordinates, the ring arcs, the palettes, the artwork pipeline and the ambient rules. It is also where the version-by-version layout tuning of `0.2.5` – `0.2.12` lives. The repository READMEs keep only the summary.

All numbers below were checked against `app/src/main/res/raw/watchface.xml`, the layout constants in `tools/gen_assets.py` and the checks in `tools/check_watchface.py` on `main` at `0.2.12` (versionCode 16).

## 1. The three styles

- **Octocat Dark** — the GitHub mark turned inside out. A 450 × 450 canvas of pure `#000000`, the Octocat silhouette filled with `#0D1117` and traced with a 2.5 px silver hairline; the time sits in the cat's head, the charge between its ears, the weather on its neck, the Copilot mark with the unread notification count at 9 o'clock, and the heart rate and the steps symmetric about 3 o'clock. Black is the point: on an OLED the field around the mark switches off completely.
- **GitHub Dev** — a developer dashboard. The coding Octocat on his laptop with the year's contribution graph behind him, and over it a terminal-flavoured read-out: date, a clock with a sage colon, a small battery token, a large weather block, steps and heart rate, a snippet of Kotlin in four soft syntax inks, the unread notification count and `~ $ git commit`. `0.2.2` pulled the whole thing down one notch — GitHub sage instead of neon, `#DCE3EC` instead of pure white, and an artwork muted to match — so a dashboard on an AMOLED reads instead of glaring.
- **GitHub Dev Mono** — the same dashboard with every trace of hue taken out. Not a filter over the drawn face: the artwork ships as a monochrome copy (luminance under a cool silver tint), the two icons that carried colour have their own silver drawings, and the read-out keeps only a five-step silver ramp — `#DCE3EC`, `#C8D3E0`, `#8A96A6`, `#6E7B8B`, `#55606C`. Every box is GitHub Dev's own, so the two dashboards sit in exactly the same places.

## 2. What's on your wrist

### Octocat Dark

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

### GitHub Dev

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

### GitHub Dev Mono

| | |
|---|---|
| 🎨 **Read-out** | GitHub Dev's, box for box, in silver instead of sage: `#DCE3EC` for the figures and words, `#C8D3E0` for the accent (colon, rule, bottom bar, battery cell), `#8A96A6` for the labels and the date, `#6E7B8B` for the quietest lines |
| 🌤 **Weather** | the same 48 px sun behind a cloud, drawn in `#6E7B8B` and `#C8D3E0` |
| 👣 **Steps / ❤️ Heart** | the same icons; the heart is `#C8D3E0` rather than coral |
| 🖼 **Artwork** | `bg_octocat_dev_mono`, the Dev artwork's luminance under a 0.94 / 0.97 / 1.02 tint, so its greys read cold |
| 🌙 **AOD** | the artwork at alpha 75, the date at `#6E7B8B` and the clock at `#8A96A6` — one step brighter than the date, the way a silver dial reads — with a `#55606C` colon |

## 3. The 450 × 450 canvas

Every style lives in a 450 × 450 coordinate space, scaled by the system to the watch. Every text box below is exactly one line tall (the font's ascent plus descent) and carries the alignment its own `Text` gives it. The device crops the square to a circle of radius 222 around (225, 225); every box and shape below stays inside that r = 222 glass (see [section 8](#8-where-the-numbers-live)).

### Octocat Dark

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

### GitHub Dev

The palette is one table in `tools/gen_assets.py`, and the read-out draws from nothing else: `#DCE3EC` for every figure and word, `#C8D3E0` for the cell and the snippet's plain lines, `#8A96A6` for the labels and the date, `#6E7B8B` for the quietest lines and the dim twins, `#4EA86E` for the colon, the rule and the bottom bar, `#5EC27E` for the terminal and its cursor, `#3F8E5D` for the terminal's hairline border, `#7AA2F7` / `#B084EB` for the two syntax inks, and the charge's three steps — `#5EC27E` above 50%, `#E5B85C` from 21 to 50%, and `#E57373` at 20% or less, on the bar and on the figure beside it. The artwork and the weather icon go through the same `tone_down`: each pixel is mixed 85% toward its own luminance and then scaled to 92%, which mutes the neon greens and the sun's yellow without touching the black field — `#060B14` stays `#060B14`, so an OLED still switches it off. Every box below also stays inside the r = 222 circle the device crops to around (225, 225); the mockup in `docs/` frames the whole 450 × 450 canvas in a round body, so it would happily show what the wrist loses.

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

The battery and the weather share the top row: the cell is a token in the upper-left arc, because a charge is glanced at, while the reading a wrist is actually after — a 48 px icon and a 38 px temperature — sits in the open space beside it (x = 212 to x = 342) rather than out at the rim. `0.2.3` slides the token 14 px right: it was crowding the left bezel while the right of the top row stood empty. The bottom two pills are sized to their content and centred on the canvas, so the row runs from x = 100 to x = 344 and at y = 380 sits about 24 px inside the bezel.

### GitHub Dev Mono

Identical coordinates, so the GitHub Dev table above is this style's table too — only the inks and two icons change. The palette is one silver ramp: `#DCE3EC` for every figure and word (and the terminal prompt and its cursor), `#C8D3E0` for what the sage was — the colon, the rule, the bottom bar, the battery cell, the snippet's plain lines — `#8A96A6` for the labels, the date, the weather condition and the `val` line's place in the code, `#6E7B8B` for the high/low and the empty-weather copy, and `#55606C` for the terminal's hairline border and the dim colon. The two near-black pill fills are the ones GitHub Dev uses, since they sit on the artwork rather than on the read-out.

The artwork is not the Dev PNG with a filter applied at draw time: `bg_octocat_dev_mono.png` is the Dev artwork's luminance scaled by 0.94 / 0.97 / 1.02 per channel, so every grey carries a little more blue than red and the face reads cold rather than muddy. The weather icon and the heart are drawn again in silver for the same reason — a pasted colour icon would be the one warm thing on the face.

## 4. Inks and palettes at a glance

### Octocat Dark

| Ink | Where |
|---|---|
| `#000000` | the field around the mark (switches off on OLED) |
| `#0D1117` | the Octocat silhouette fill |
| `#D2DCE6` | the 2.5 px hairline, the bubble hairline, the steps icon's dark line |
| `#9EAAB9` | date, heart rate, steps count |
| `#FFFFFF` | clock, temperature, battery figure, notification count, steps icon |
| `#5EC27E` | battery above 50% (bar + figure) |
| `#E5B85C` | battery 21–50% (bar + figure) |
| `#E57373` | battery 20% or less (bar + figure) |
| `#161B22` | notification speech-bubble pill fill |
| `#F87171` | heart icon |
| `#7E8B99` | ambient clock |
| `#55606C` | ambient date |

### GitHub Dev

| Ink | Where |
|---|---|
| `#DCE3EC` | every figure and word; the `BATTERY` label is `#6E7B8B` |
| `#C8D3E0` | battery cell, the snippet's plain lines |
| `#8A96A6` | labels, date, weather condition |
| `#6E7B8B` | high/low, empty-weather copy, dim ambient twins |
| `#4EA86E` | the colon, the date's rule, the bottom bar |
| `#5EC27E` | terminal text and cursor |
| `#3F8E5D` | terminal hairline border; ambient colon |
| `#7AA2F7` / `#B084EB` | the snippet's two syntax inks |
| `#5EC27E` / `#E5B85C` / `#E57373` | battery three steps (bar + figure) |

### GitHub Dev Mono

| Ink | Where |
|---|---|
| `#DCE3EC` | every figure and word, the terminal prompt and cursor |
| `#C8D3E0` | colon, rule, bottom bar, battery cell, snippet's plain lines, heart icon, weather accent |
| `#8A96A6` | labels, date, weather condition, ambient clock |
| `#6E7B8B` | high/low, empty-weather copy, ambient date, weather icon |
| `#55606C` | terminal hairline border, ambient colon |

## 5. Marks, artwork and icons

### Octocat Dark mark

The mark is traced, not drawn: `tools/gen_assets.py` thresholds the white cat out of `art/octocat-mark-source.jpg`, clips the body to the ring's circle, enlarges it 1.10× around the vertical axis (x = 225, zero horizontal shift) and lifts it 36 px so the ears and tail stay inside the bezel. It then smooths the edge (bicubic upscale, light blur, threshold) and renders the whole thing at 4× onto an 1800 × 1800 canvas — fill, hairline and all — before averaging down to 450 × 450. That last step is what makes the hairline clean at watch size; a plain downscale leaves it ragged.

### Icons

The heart (for its 28 px box) is drawn the same way at 4× and averaged down to 56 × 56 (the same 56 px drawing serves the 28 px box it grew into in `0.2.11`), the footsteps to 136 × 136 for the 68 px box they grew into in `0.2.10`, and the speech bubble to 68 × 68 for its 34 px box — so the renderer fits a crisp drawing instead of enlarging a small one, and a turned icon shows no staircase on the curved edge. The full list of generated assets is in [Architecture & Build](architecture-and-build.en.md#3-repository-layout).

### GitHub Dev artwork and mono copy

`bg_octocat_dev.png` is derived from `art/octocat-dev-source.png` (the coding Octocat on his laptop with the contribution graph) through `tone_down` (85% toward luminance, scaled to 92%). `bg_octocat_dev_mono.png` is the Dev artwork's luminance scaled by 0.94 / 0.97 / 1.02 per channel. The repository's `check_watchface.py` verifies both against the source artwork so a regenerated asset cannot quietly go back to a hue.

## 6. Layout tuning: 0.2.5 → 0.2.12

The READMEs used to carry this history in full; it lives here now.

**0.2.5** is the layout the wrist asked for. The charge came off the rim and went up between the ears — the one part of the mark with nothing on it at all — as a horizontal 28 × 17 cell with its terminal on the right and the percentage beside it, centred on x = 225 with its middle on y = 39, 30 px above the ears' own hairline. That freed the right edge for two figures, split symmetric about 3 o'clock: the heart rate comes down from 1 o'clock (icon at 62°, figure on the 67–81° arc) and the steps come up from 6 o'clock (icon at 138°, 133–110° `COUNTER_CLOCKWISE`, so the number reads upright instead of hanging off the curve). Every block on that side keeps its icon → figure order going clockwise, which is what a wrist reads without turning. Each arc is long enough for the widest reading it carries — three digits of heart rate (57 px at 30 px, 16.3° at r = 200; 0.2.12) and five digits of steps with their thousands comma (127 px, 36.4°) — so nothing is squeezed. The steps icons ride at r = 185 and the heart at r = 200, the centreline its 30 px figure centres on (0.2.12), 5 px inside the r = 222 edge the round glass crops to at the top of its beat. 9 o'clock took the third reading: the Copilot mark, upright at 34 px on (38, 234), with the watch's unread notification count over its head. The charge is still a live vector gauge rather than a picture — three copies of it, one per ink — and the mark itself is untouched: full size, 1.10×, centred on x = 225 with zero shrink.

**0.2.6** adds three small motions and the Copilot's voice. The unread count sits inside a speech bubble above the Copilot mark — a 44 × 44 `#161B22` pill with the mark's own `#D2DCE6` hairline and a tail pointing down at the mark — and only while `[UNREAD_NOTIFICATION_COUNT] > 0`; the zero branch draws nothing, so the mark stands alone when there is nothing to say. A `Group` carries the bubble and its 22 px white count together and drifts both ±2 px up and down. The footsteps grew from 28 to 36 px and moved to r = 193 at 140°, which keeps the box 3.6 px inside the r = 222 glass and its ink 5 px clear of the count that starts at 133°. The hearts on all three styles swell 1.0 ↔ 1.15.

**0.2.7** settles the bubble onto the mark: its box drops from y = 160 to y = 176 so the tail tip lands on the top of the Copilot mark (y = 217) and its corners reach only r = 215 inside the r = 222 glass. It also moves every motion onto wall-clock time, because the Watch 7 runtime does not loop an `<Animation>` on its own without a data change: each `Transform` reads `([SECOND] + [MILLISECOND] / 1000.0)` — `-2 * cos(… * 2.513274)` for the bubble's 2.5 s float, `1.075 - 0.075 * cos(… * 6.283185)` for the hearts' 1 s beat (`scaleX` and `scaleY`), `320 + 10 * sin(… * 6.283185)` for the dark footsteps (and `10 * sin(…)` on the two dashboards), ±10° once a second. Every period divides 60 s (60 or 24 turns a minute), so no loop has a seam at the minute boundary, and every moving part still drops to `alpha="0"` in ambient.

**0.2.8** answers three things the wrist found tight. The heart icon steps back from 62° to 58° (same r = 196) and the heart rate arc moves from 67–81° to 69–83°, so a heart at the top of its 1.15× beat no longer sits in the digits' face — at 58° it still keeps 6.4 px clear of the ear's hairline. The footsteps grow again, from 36 to 42 px, and settle on r = 190 at 141°: through the whole ±10° rock their farthest corner reaches only r = 215 inside the r = 222 glass, and their ink keeps 16.5 px (14.3 px at the end of the rock) from the count that starts at 133°. And the bubble's count drops from 22 to 17 px in a 25 px line at (16, 180), centred in the pill, so even two digits sit comfortably inside it. The dark step count also gains the thousands separators the dashboards already had — `numberFormat("#,###", [STEP_COUNT])` behind a `%s` template — and the steps arc end moves from 110° to 108° (25°, 87 px at r = 200) so five digits and their comma (`14,662`, 83 px, 24°) still fit with a degree to spare.

**0.2.9** trims what the wrist found heavy and grows what it squinted at. The speech bubble shrinks from 44 × 44 to 34 × 34 — the same width as the Copilot mark under it — at (21, 185) with its tail tip still on the mark's top (y = 217), and its count drops from 17 to 14 px in a 21 px line at (21, 187), centred on (38, 197.5): two digits leave 7 px clear on each side of the 30 px pill. The heart icon shrinks from 28 to 22 px and moves from 58° to 61° on r = 196 (still 9.3 px clear of the ear's hairline at the top of its 1.15× beat), and the heart rate arc moves from 69–83° to 67–81°, so the beating heart sits 12 px from its first digit instead of about 25 px. The footsteps grow from 42 to 46 px at the same 141° / r = 190: the far corner reaches r = 217.4 at the end of the ±10° rock, inside the r = 222 glass, and the ink keeps 13.0 px from the count at the end of the rock. The charge between the ears grows from 28 × 17 to 34 × 20, its percentage from 22 to 26 px, and the block still centres on x = 225 with its middle on y = 39; the 26 px figure (y = 20 to 58) ends 6 px above the ears' hairline at y = 64.

**0.2.10** grows what the wrist still squinted at. The footsteps grow 1.5× from 46 to 68 px and settle 5 px further in at r = 185, now at 145° (turned 325): the drawing's ink reaches r = 217.5 at the end of the ±10° rock, 4.5 px inside the r = 222 glass, keeps 40.7 px off the mark's hairline and 18.7 px from the count at the rock end; their source is redrawn at 136 × 136 so the 68 px box is a clean halving rather than an enlargement. The step count grows 1.5× from 24 to 36 px on the same r = 200 ring, and its arc extends from 108° to 95° (38°, 133 px at r = 200) so five digits and their comma (`14,662`, 127 px, 36.4°) fit with a degree and a half to spare; the end at 95° still leaves 14° between the count and the heart rate arc at 81°.

**0.2.11** answers the wrist's "the heart sits low next to the numbers". The heart rate grows from 24 to 30 px and the heart from 22 to 28 px, and the two now share one centreline. Drawing `TextCircular` on its baseline — the preview's model then — a 30 px figure on the shared r = 200 ring would reach r = 222, the edge the glass crops to, with its ink centred near r = 211, beyond where a 28 px heart can ride and stay inside the glass. The heart rate therefore curves on its own r = 192 circle (width 384), putting the digits' ink band at r = 191–214, centred on r = 203, and the heart moves from r = 196 to r = 203 (box at (389, 113)): the beating heart's outer corner reaches r = 219.9 (2.1 px inside the r = 222 glass) and its inner corner keeps 12 px off the right ear's hairline. The arc moves from 67–81° to 68–86° (18°, 60 px at r = 192) so three digits (57 px, 17.0°, as in 100–199) fit with a degree to spare, and the end at 86° still leaves 9° to the steps arc at 95°.

**0.2.12** answers the wrist screenshot. Wear OS 5 centres `TextCircular` glyphs on the circle (width 400 → centreline r = 200), not on their baseline, so 0.2.11's own r = 192 circle pulled the digits inward while the heart at r = 203 sat outside them. The heart rate is back on the r = 200 ring (width 400, the steps' ring) and the heart moves from r = 203 to r = 200 (box at (386, 114)): the digits' ink band runs r = 187–210, centred on r = 199 — the heart's own centreline. At the top of its 1.15× beat the heart's outer corner reaches r = 216.8 (5.2 px inside the r = 222 glass) and its inner corner keeps 9.7 px off the right ear's hairline. The arc stays 68–86° (18°, 63 px at r = 200) so three digits (57 px, 16.3°) fit with 1.7° to spare.

## 7. Ambient (AOD)

`Variant` can only drive a handful of attributes, so each bright element is either dropped with `Variant target="alpha" value="0"` or given an `AMBIENT` twin at `alpha="0"` that swaps in with `alpha="255"` and a dim grey.

| Style | Artwork / mark in ambient | What stays | Inks |
|---|---|---|---|
| Octocat Dark | mark at alpha 90 (~35%) | clock, date (dim twins) | clock `#7E8B99`, date `#55606C` |
| GitHub Dev | artwork at alpha 75 (~29%) | date, clock (three parts) | both `#6E7B8B`, colon `#3F8E5D` |
| GitHub Dev Mono | artwork at alpha 75 (~29%) | date, clock (three parts) | date `#6E7B8B`, clock `#8A96A6`, colon `#55606C` |

Everything else — weather, icons, figures, the Copilot mark, the bubble and its count, all motion — drops to `alpha="0"` in ambient. That is what keeps an always-on OLED from burning a dashboard into itself.

## 8. Where the numbers live

- `app/src/main/res/raw/watchface.xml` — the actual watch face: all boxes, fonts, colours, conditions, transforms and ambient variants.
- `tools/gen_assets.py` — the layout constants the previews and the six README mockups are drawn from, plus the generators for the marks, icons and previews. Its constants must equal the XML; `check_watchface.py` compares them.
- `tools/check_watchface.py` — measures the drawn figures against the mark's own ink and the r = 222 glass (heart at its 1.15× beat, steps at the end of the ±10° rock, arc text bands), checks the three-ink battery steps and their order, the bubble's `[UNREAD_NOTIFICATION_COUNT] > 0` gate, the wall-clock motion, the ambient twins, the palettes and the artwork derivations. See [Architecture & Build](architecture-and-build.en.md#5-tools).
