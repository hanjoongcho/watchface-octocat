**English** · [한국어](architecture-and-build.ko.md)

# Architecture & Build

Octocat is not an Android app in the usual sense: it is a **Watch Face Format (WFF) v2** bundle, resource-only, with no Kotlin code, no activity and no service. The system's watch face runtime reads `res/raw/watchface.xml` and draws it; everything else in the APK is artwork, one font and metadata. This page describes that structure, the constraints the format imposes, the Python tools that keep the XML and the previews in step, and how the signed APK is built in CI.

Everything here was checked against `hanjoongcho/watchface-octocat` `main` at `0.2.12` (versionCode 16).

## 1. Project overview

- **Single module** `:app`, one Android application with `android:hasCode="false"` and `enableKotlin = false` — the Watch Face Format forbids executable code.
- **One APK, three styles** — the XML declares a `ListConfiguration id="style"` with three options (`dark`, `dev`, `mono`); the watch's **Customize (꾸미기)** screen or Galaxy Wearable switches between them. Every element of a style lives inside its own option, so only one style is ever drawn and each style's ambient rules stay separate.
- **Live data** comes from WFF data sources only: `[BATTERY_PERCENT]`, `[HEART_RATE]`, `[STEP_COUNT]`, `[UNREAD_NOTIFICATION_COUNT]`, `[MONTH]`, `[DAY]`, `[DAY_OF_WEEK_S]`, `[SECOND]`, `[MILLISECOND]`, and `[WEATHER.*]` (`[WEATHER.IS_AVAILABLE]`, `[WEATHER.TEMPERATURE]`, `[WEATHER.TEMPERATURE_UNIT]`, `[WEATHER.CONDITION_NAME]`, `[WEATHER.DAYS.0.TEMPERATURE_HIGH]`, `[WEATHER.DAYS.0.TEMPERATURE_LOW]`). There is no network call, no server and no account.
- **No phone app is required**: the manifest marks the face `com.google.android.wearable.standalone` = `true`.

| Item | Actual value | Source |
| --- | --- | --- |
| Format | Watch Face Format (WFF) v2 — Wear OS 5+ | `app/src/main/AndroidManifest.xml`, `app/src/main/res/raw/watchface.xml` |
| Build | Android Gradle Plugin 9.0.0, Gradle 9.2.1, JDK 17 (CI) | `gradle/libs.versions.toml`, `gradle/wrapper/gradle-wrapper.properties`, `.github/workflows/release-apk.yml` |
| SDK | `compileSdk` 35 / `targetSdk` 35 / `minSdk` 34 | `app/build.gradle.kts` |
| Namespace | `me.blog.korn123.watchface.octocat` (same `applicationId`) | `app/build.gradle.kts` |
| Version | `versionName` `0.2.12` / `versionCode` `16` (overridable with `-PversionName` / `-PversionCode`) | `app/build.gradle.kts` |
| Canvas | `450 × 450`, `clipShape="CIRCLE"` | `watchface.xml` |
| Packaged assets | `watchface.xml`, `watch_face_info.xml`, 13 drawables (3 marks, 9 icons, 1 picker preview), 1 font | `app/src/main/res/` |
| Tools | Python 3 with Pillow + numpy (`gen_assets.py`, `check_watchface.py`); optional `xmlschema`/`lxml` for the XSD | `tools/` |
| CI | GitHub Actions — signed release APK on `v*` tags or manual dispatch | `.github/workflows/release-apk.yml` |
| License | GPL-3.0 | `LICENSE` |

## 2. Tech stack notes

- **Gradle** — `build.gradle.kts` only declares the AGP plugin alias; the app module sets `enableKotlin = false`, `namespace`, `compileSdk = 35`, `minSdk = 34`, `targetSdk = 35`, and the default `versionCode 16` / `versionName "0.2.12"`. Both can be overridden from the command line: `./gradlew assembleRelease -PversionCode=16 -PversionName=0.2.12`.
- **Signing** — release signing is enabled only when all four environment variables are present: `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`. Without them a local `assembleRelease` still works, producing an unsigned APK.
- **No shrinking** — `isMinifyEnabled = false` and `isShrinkResources = false` on release: every drawable, font and raw XML here is content, never to be stripped.
- **Manifest** — `<uses-feature android:name="android.hardware.type.watch" />`, `<application android:hasCode="false" android:label="@string/watch_face_name">` (`Octocat`), the standalone meta-data, `<property android:name="com.google.wear.watchface.format.version" android:value="2" />`, and legacy preview meta-data (`preview` / `preview_circular` → `@drawable/preview`).
- **`watch_face_info.xml`** — `<Preview value="@drawable/preview" />`, `<AvailableInRetail value="false" />`, `<Editable value="true" />`, `<MultipleInstancesAllowed value="true" />`. `Editable` is what makes the customization screen reachable at all; without it the three styles would ship but nothing would offer them. The category is deliberately left out (the default `empty_category_meta` is the safe choice for a side-loaded fan watch face).

## 3. Repository layout

```text
app/src/main/res/raw/watchface.xml        the whole watch face: the style switch + all three styles
app/src/main/res/xml/watch_face_info.xml  picker metadata (preview, editable, multiple instances)
app/src/main/res/values/strings.xml       watch_face_name = Octocat
app/src/main/res/drawable-nodpi/          three 450 × 450 marks, nine icons, the picker preview
app/src/main/res/font/                    mplus_rounded_bold.ttf — M PLUS Rounded 1c Bold, Latin subset
docs/styles-and-specs.en.md / .ko.md      style specs and layout history (source of truth)
docs/architecture-and-build.en.md / .ko.md this document (source of truth)
docs/watch-installation.en.md / .ko.md    installation guide (source of truth)
docs/release-history.en.md / .ko.md       release history (source of truth)
docs/preview.png                          Octocat Dark in a Galaxy Watch 7 mockup (540 × 540)
docs/preview-dev.png                      GitHub Dev in a Galaxy Watch 7 mockup (540 × 540)
docs/preview-dev-mono.png                 GitHub Dev Mono in a Galaxy Watch 7 mockup (540 × 540)
docs/preview-aod-dark.png                 Octocat Dark always-on display in a Galaxy Watch 7 mockup (540 × 540)
docs/preview-aod-dev.png                  GitHub Dev always-on display in a Galaxy Watch 7 mockup (540 × 540)
docs/preview-aod-dev-mono.png             GitHub Dev Mono always-on display in a Galaxy Watch 7 mockup (540 × 540)
docs/OFL-MPLUSRounded1c.txt               the font's SIL OFL 1.1 licence
AGENTS.md                                 the repository map for AI agents (guidance, not source)
tools/gen_assets.py                       redraws the marks, the icons, the picker preview and the mockups
tools/check_watchface.py                  XML, resource refs, data sources, styles, layout, XSD
tools/fetch_wff_schema.sh                 pulls the official WFF v2 XSD into .wff-schema/
art/octocat-mark-source.jpg               the shared Octocat artwork the dark outline is traced from (512 × 512)
art/octocat-dev-source.png                the GitHub Dev artwork and the source of the mono copy (450 × 450)
.github/workflows/release-apk.yml         signed release APK build and GitHub Release
```

The 13 drawables in `app/src/main/res/drawable-nodpi/`:

| File | Size | Role |
|---|---|---|
| `bg_octocat_dark.png` | 450 × 450 | Octocat Dark mark: `#000000` field, `#0D1117` fill, `#D2DCE6` 2.5 px hairline |
| `bg_octocat_dev.png` | 450 × 450 | GitHub Dev artwork, toned down |
| `bg_octocat_dev_mono.png` | 450 × 450 | GitHub Dev artwork, monochrome silver copy |
| `icon_copilot.png` | 56 × 56 | the Copilot mark — the one drawable `gen_assets.py` reads but never writes |
| `icon_bubble.png` | 68 × 68 | Copilot speech bubble (`#161B22` / `#D2DCE6`), for its 34 px box |
| `icon_heart.png` | 56 × 56 | heart icon `#F87171`, shared by Octocat Dark and GitHub Dev |
| `icon_heart_mono.png` | 56 × 56 | heart icon `#C8D3E0`, GitHub Dev Mono |
| `icon_steps.png` | 136 × 136 | footsteps icon (`#D2DCE6` / `#FFFFFF`), for the 68 px dark box (the dashboards shrink it) |
| `icon_weather_large.png` | 52 × 52 | the sun-behind-a-cloud for Octocat Dark's body |
| `icon_weather.png` | 48 × 48 | the same sun, toned down, for GitHub Dev |
| `icon_weather_mono.png` | 48 × 48 | the same sun in monochrome, GitHub Dev Mono |
| `icon_bell.png` | 16 × 16 | notification bell `#DCE3EC`, GitHub Dev / Mono |
| `preview.png` | 450 × 450 | the picker preview (Octocat Dark, the raw canvas) |

## 4. watchface.xml structure

```xml
<WatchFace width="450" height="450" clipShape="CIRCLE">
  <Metadata key="CLOCK_TYPE" value="DIGITAL" />
  <Metadata key="PREVIEW_TIME" value="12:34:45" />
  <UserConfigurations>
    <ListConfiguration id="style" displayName="Style" defaultValue="dark">
      <ListOption id="dark" displayName="Octocat Dark" />
      <ListOption id="dev"  displayName="GitHub Dev" />
      <ListOption id="mono" displayName="GitHub Dev Mono" />
    </ListConfiguration>
  </UserConfigurations>
  <Scene backgroundColor="#ff000000">
    <ListConfiguration id="style">
      <ListOption id="dark">  <Group name="octocat_dark"> … </Group> </ListOption>
      <ListOption id="dev">   <Group name="github_dev"> … </Group> </ListOption>
      <ListOption id="mono">  <Group name="github_dev_mono"> … </Group> </ListOption>
    </ListConfiguration>
  </Scene>
</WatchFace>
```

- The style switch is a list configuration declared once for the customization screen (`UserConfigurations`) and used once in the `Scene`. Both sides have to carry the same option ids — that is how the runtime pairs a choice with the content to draw — and `defaultValue` has to name one of them. `displayName` is a literal here rather than a string resource, so the rows read the same on every watch.
- Element order in a `Scene` is back to front. Everything that belongs to one style lives inside its option, which is also what keeps the three AOD rules apart.
- Part types used: `PartImage` (artwork, icons), `PartText` (date, values, labels), `PartDraw` (vector battery gauges and pills), `DigitalClock` / `TimeText` (the clock), `TextCircular` (the two curved figures on Octocat Dark), `Group` (a style root and the drifting bubble).
- Logic: `<Condition>` with `<Expressions>` and `<Compare>` / `<Default>` branches (three-step battery, weather availability, notification bubble gate); `<Variant mode="AMBIENT" target="alpha" value="…" />` for ambient; `<Transform>` on wall-clock time for motion; `<Template>` with `<Parameter expression="…" />` for values; `<Upper>` for the uppercase weekday; `numberFormat("#,###", [STEP_COUNT])` for the steps on all three styles.

## 5. Tools

### `tools/gen_assets.py`

Generates every asset, so one run keeps the artwork and the previews in step with the layout constants.

- **Inputs** — `art/octocat-mark-source.jpg`, `art/octocat-dev-source.png`, `app/src/main/res/font/mplus_rounded_bold.ttf`, and the user's `icon_copilot.png` (read only).
- **Outputs** — the 12 generated drawables listed in section 3 (`bg_octocat_dark`, `bg_octocat_dev`, `bg_octocat_dev_mono`, `icon_bubble`, `icon_heart`, `icon_heart_mono`, `icon_steps`, `icon_weather`, `icon_weather_large`, `icon_weather_mono`, `icon_bell`, `preview`) and the six `docs/preview*.png` mockups (three interactive faces and their three AOD previews).
- **Octocat Dark mark** — the white cat is thresholded out of the source JPEG, the body is clipped to the ring's circle, the edge is smoothed (bicubic upscale, light Gaussian blur, threshold), the silhouette is enlarged 1.10× around x = 225 and lifted 36 px, and the whole thing is rendered at 4× onto an 1800 × 1800 canvas (fill, 2.5 px hairline) before averaging down to 450 × 450.
- **Icons** — drawn at 2× the box they fill (heart 56, steps 136, bubble 68) so a rotated or scaled icon has no staircase.
- **GitHub Dev artwork** — `tone_down`: each pixel mixed 85% toward its own luminance, then scaled to 92% (`DEV_ART_SATURATION = 0.85`, `DEV_ART_BRIGHTNESS = 0.92`). The mono copy multiplies the luminance by 0.94 / 0.97 / 1.02 per channel.
- **Previews and mockups** — the six `docs/preview*.png` (three interactive faces and three AOD previews) are 540 × 540: the raw 450 × 450 canvas pasted at native size inside a matte dark-titanium Galaxy Watch 7 case with a polished rim and the two buttons on the right at 2 and 4 o'clock, on a transparent background. The picker preview `drawable-nodpi/preview.png` stays the raw 450 × 450 face because Galaxy Wearable clips it to its own circle.

### `tools/check_watchface.py`

Run before committing: `python3 tools/check_watchface.py [--schema path/to/watchface.xsd]`. Exit code 0 means everything checked out; a passing run prints e.g. `OK  13 drawables, 1 fonts, watchface.xml + watch_face_info.xml, 3 styles, WFF v2 XSD`.

It checks, among other things:

- `watchface.xml` and `watch_face_info.xml` are well-formed; every `@drawable` / `@font` / `@string` / `@xml` reference resolves; every `Font family` has its `.ttf`; every `[DATA_SOURCE]` is one the Watch Face Format provides; every `Template` format string matches the type of its parameters (`%s` on a number or `%d` on a string fails).
- The style `ListConfiguration` is declared in `UserConfigurations` and used in the `Scene` with the same option ids and a valid `defaultValue`.
- Every step count uses `numberFormat("#,###", [STEP_COUNT])` behind a `%s` template, on all three styles, and the dark style's steps arc is long enough for five digits and a comma.
- The three daylight `docs/` mockups (`preview.png`, `preview-dev.png`, `preview-dev-mono.png`) are the Galaxy Watch 7 frame `gen_assets.py` draws (size, transparent corners, case ring, and the dark mockup's glass being exactly the 450 × 450 picker canvas); the three `preview-aod-*.png` previews are generated alongside them by `gen_assets.py` and are not part of this frame check; the marks and picker preview are 450 × 450; the dark field stays pure black at the edge (`EDGE_RING = 6`); the silhouette is really the dark fill.
- Every drawable is used by something (no orphan drawable rides along in the APK); icons are the PNGs `gen_assets.py` draws at the sizes they are drawn at.
- Every battery gauge is vector `RoundRectangle`s whose width follows `[BATTERY_PERCENT]` via `Transform`; a charge reads in three steps on Octocat Dark and GitHub Dev — red at 20 % or below, amber to 50 %, green above — one `Compare` per step in one `Condition`, darkest first; GitHub Dev Mono keeps its single silver gauge and must not grow a step.
- Each dashboard draws only from its own palette (GitHub Dev from the softened 0.2.2 set, no pure `#FFFFFF` or 0.2.1 neon; Mono from the silver ramp); the artwork behind each dashboard is the toned-down source (and its monochrome copy for mono).
- Every bright part drops to alpha 0 in `AMBIENT`, the dark mark dims to 90 and a dashboard's artwork to 75, and the dim twins of the date and the clock come in.
- The boxes, ring angles, gauge shapes, pill shapes, alignments and font sizes in `watchface.xml` agree with the layout constants and previews in `gen_assets.py`; every text box is tall enough for one line of its own font (ascent + descent).
- Every dashboard box and shape stays inside the r = 222 bezel; on Octocat Dark the drawn ink of the heart (at its 1.15× beat) and the steps (at the end of the ±10° rock) stays inside r = 222 and clear of the mark's own hairline and of the arc text bands; arc widths fit the widest readings.
- The notification bubble keeps its `[UNREAD_NOTIFICATION_COUNT] > 0` gate; each `Transform` motion reads the continuous clock `([SECOND] + [MILLISECOND] / 1000.0)`, does not read `[ANIMATION_VALUE]` and has no `Animation` child.
- Optionally validates against the official WFF v2 XSD when `.wff-schema/2/watchface.xsd` exists (or `--schema` / `WFF_SCHEMA` points to it). The schema is XSD 1.1, so the check uses the `xmlschema` package when installed and falls back to `lxml` (XSD 1.0 only).

Requires Pillow and numpy.

### `tools/fetch_wff_schema.sh`

Fetches the official Watch Face Format v2 XSD into `.wff-schema/2/` — a sparse checkout of `third_party/wff/specification/documents/2` from `google/watchface` (91 XSD files, Apache-2.0). It is deliberately not vendored: only the compile-time check needs it, and `.wff-schema/` is in `.gitignore`.

## 6. Things the format makes you do

- **`hh`, not `HH`.** The WFF v2 schema spells a time pattern as `(h{1,2}):m{1,2}`, so the zero-padded 24-hour time is `format="hh:mm"` plus `hourFormat="24"`. The schema also accepts a bare `hh` or `mm`, which is what lets the GitHub Dev clock be three parts: the hour in a box it is right-aligned in, the colon on its own in the next, the minute left-aligned in the third. Split that way the colon can carry the sage without touching the digits, and the two halves stay put whatever the hour reads.
- **A gauge is drawn, and it moves.** There is no icon to scale, so every style's battery is a `PartDraw` — a stroked `RoundRectangle` for the cell, filled ones for the terminal and the bar — and the bar's `width` is a `Transform`: `clamp(22 * clamp([BATTERY_PERCENT], 0, 100) / 100.0, 2, 22)` (the cell is 30 × 18 on the dashboards; the dark style's head gauge is `clamp(26 * …, 2, 26)` on a 34 × 20 cell). Two `clamp`s: the inner one keeps a bad reading in range, the outer leaves a 2 px sliver so an empty battery still reads as a gauge rather than as nothing. The shapes carry absolute canvas coordinates and the `PartDraw` spans the canvas, so nothing depends on how a renderer offsets a part's own origin. The dark style's gauge sits upright between the ears, where 12 o'clock has no curve to follow; the two dashboards leave theirs upright in the upper-left arc as well. (0.2.4 turned the dark one 89° on the rim with a normalized pivot; 0.2.5 lifted it off the rim.)
- **A charge reads in three steps, and each step is a Condition branch.** WFF v2 has no colour `Transform` for a shape's fill, so the scale is the same trick the weather uses: `<= 20` and `<= 50` are declared in one `<Condition>`'s `<Expressions>`, one `Compare` branch draws the gauge and the figure in `#E57373`, a second draws the amber `#E5B85C`, and the `Default` branch keeps the green `#5EC27E`. A Condition draws the first `Compare` that holds, which is why the darkest step is declared first. GitHub Dev Mono deliberately has no second or third branch: a hue would break the one thing that style is — a silver ramp with nothing warm in it at all.
- **Motion is a Transform on wall-clock time.** Each moving part carries a `<Transform>` whose value reads `([SECOND] + [MILLISECOND] / 1000.0)` — no `[ANIMATION_VALUE]` and no `<Animation>` child, because the Watch 7 runtime does not loop an animation on its own without a data change (0.2.6 did, and the parts sat still). A cosine gives the bubble its seam-free ±2 px float every 2.5 s and the heart its 1.0 ↔ 1.15 beat every 1 s; a sine gives the footsteps their ±10° stride every 1 s. Every period divides 60 s — 24 or 60 whole turns a minute — so the loop has no seam at the minute boundary. The same `alpha="0"` ambient `Variant` that hides a still icon hides its motion too.
- **The dark face reads the rim symmetric about 3 o'clock.** `TextCircular` is the only way to bend text, and an angle of 0° is 12 o'clock. The heart rate comes down from 1 o'clock on 68–86° `CLOCKWISE` (glyph tops facing out), the steps come up from 6 o'clock on 133–95° `COUNTER_CLOCKWISE` (tops facing in, so the count reads upright instead of hanging upside down off the curve), and both start with their icon the way the eye expects. On Wear OS 5, `TextCircular` centres glyphs on the circle (not on their baseline) — the 0.2.11 → 0.2.12 lesson. 9 o'clock carries the Copilot mark and the notification count upright instead — there is nothing to follow there, and a count that small is easier to read straight. `check_watchface.py` measures every one of them against the mark's own ink and the r = 222 bezel.
- **Weather arrives as a condition, not a promise.** `[WEATHER.IS_AVAILABLE]` is checked in a `<Condition>`: the live figures are the `Compare` branch, and a `<Default>` branch draws a quiet placeholder for the phone that has not handed weather to the watch. Reading `[WEATHER.TEMPERATURE]` without that check is how a watch face ends up showing `0C` on a June afternoon. The high and low are today's from the daily forecast — `WEATHER.DAYS.0.*`, the form the v2 schema and the data source reference both spell out.
- **Ambient is a second copy.** `Variant` can only drive a handful of attributes, so each bright element is either dropped with `Variant target="alpha" value="0"` or given an `AMBIENT` twin at `alpha="0"` that swaps in with `alpha="255"` and a dim grey. The dark mark dims to 90 (~35%) and a dashboard's artwork to 75 (~29%); on the dark face the clock drops to `#7E8B99` and the date to `#55606C`, on GitHub Dev both to `#6E7B8B` with a `#3F8E5D` colon, on GitHub Dev Mono the date to `#6E7B8B` and the clock to `#8A96A6` with a `#55606C` colon. Nothing else stays lit, which is what keeps an always-on OLED from burning a dashboard into itself.

## 7. Build it yourself

```bash
python3 tools/gen_assets.py                    # redraw the marks, the icons and the three mockups
tools/fetch_wff_schema.sh                      # once: official WFF v2 XSD into .wff-schema/
python3 tools/check_watchface.py               # refs, fonts, data sources, styles, layout, XSD

./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

A local `./gradlew assembleRelease` produces an unsigned release APK unless the four signing environment variables are set (see section 2).

## 8. Release workflow (GitHub Actions)

`.github/workflows/release-apk.yml` (`Release APK`) runs on a push of any `v*` tag or by hand from **Actions → Release APK → Run workflow** (optional `release_tag` input; empty means upload the APK artifact only). It has `contents: write`.

1. Checkout, JDK 17 (temurin), Gradle setup, install `platform-tools` and `platforms;android-35`.
2. Resolve the release tag and version: `GITHUB_REF` if it is a `v*` tag, else the `release_tag` input; `version` is the tag without the leading `v`.
3. Decode `secrets.KEYSTORE_BASE64` into `$RUNNER_TEMP/release.jks` (fails with a clear message if the secret is missing).
4. `./gradlew assembleRelease -PversionName=<version>` with the four signing secrets mapped to `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`.
5. Rename the APK to `watchface-octocat-<version>.apk` (falling back to the default `versionName` in `app/build.gradle.kts`).
6. `apksigner verify --print-certs` on the APK.
7. `aapt2 dump resources` and assert that the APK contains `raw/watchface`, `font/mplus_rounded_bold`, `drawable/bg_octocat_dark` and `drawable/preview`.
8. Upload the APK as the workflow artifact `watchface-octocat-release-apk` (retention 30 days).
9. When a tag is present, create the GitHub Release with `softprops/action-gh-release@v2`: the APK as an asset, generated release notes, not a draft, not a prerelease.

To publish a release, push an annotated tag; the workflow builds, verifies and attaches the APK. The release body (Korean and English) is edited on GitHub after the release is created. See [Release History](release-history.en.md) for the two releases published so far.

## 9. Local verification checklist

```bash
python3 tools/check_watchface.py        # must print OK … 3 styles, WFF v2 XSD
git status --short                      # no stray generated files (docs/, res/drawable-nodpi/ are tracked)
```

The GitHub Actions workflow is the only place the signed APK is built; pushing a `v*` tag and waiting for the run is the release path.
