**English** · [한국어](release-history.ko.md)

# Release History

`hanjoongcho/watchface-octocat` ships as SemVer `v*` tags; the `versionName` and `versionCode` live in `app/build.gradle.kts` and rise with every version (`0.1.0` = 1 … `0.2.12` = 16). Two tags and two GitHub Releases exist so far: **v0.2.5**, the first official release, and **v0.2.12**, the latest. The earlier versions `0.1.0` – `0.2.4` were development milestones recorded as commits (with their own `versionName`/`versionCode` and CI-built test APKs); no GitHub Release or tag was published for them.

Dates and times below are Korea time (Asia/Seoul) from the commit metadata and the GitHub Release publication timestamps. versionCode and commit were checked at each commit's `app/build.gradle.kts` and git history.

| Version | versionCode | Committed (KST) | Commit | Highlights |
| --- | --- | --- | --- | --- |
| 0.1.0 | 1 | 2026-12-17 12:24 | `f4b7f09` … `0f2c778` | Project started as **Octocat Pixel**, a resource-only WFF v2 face for Galaxy Watch 7 (`hasCode="false"`, format version 2, `minSdk 34`): pixel clock, date, Octocat + Copilot mascot, 32 × 32 pixel icons for battery, steps and heart rate, dim AOD clock/date. Same day it became the **Chalkboard** design, then **Octocat Dark**: inverted mark (`#0D1117` fill, 2.5 px `#D2DCE6` hairline on `#000000`), clock in the head, WFF v2 XSD validation in `check_watchface.py`. |
| 0.1.1 | 2 | 2026-12-17 16:26 | `a2a2442` | Centered 1.10× mark; 3-row neck with battery / steps / heart icons. |
| 0.1.2 | 3 | 2026-12-17 17:14 | `1c660ef` | AOD keeps the mark outline softly visible at alpha 90 (~35%). |
| 0.2.0 | 4 | 2026-12-17 18:39 | `6868edc` | **Two styles in one APK**, chosen in Customize (꾸미기): `style` `ListConfiguration` (`dark`, `dev`) in `UserConfigurations` and the Scene; `Editable=true` in `watch_face_info.xml`. New **GitHub Dev** dashboard over the coding-Octocat artwork: header, battery, live `[WEATHER.*]` with fallback, split hour/colon/minute clock, steps, heart rate, Kotlin snippet, unread count, `~ $ git commit`. |
| 0.2.1 | 5 | 2026-12-17 19:13 | `ebfe025` | GitHub Dev: dropped the header, enlarged battery and weather, added metric icons. |
| 0.2.2 | 6 | 2026-12-17 20:01 | `69e11bd` | GitHub Dev palette softened (sage instead of neon, `#DCE3EC` instead of white, `tone_down` artwork), widgets rebalanced, weather enlarged. |
| 0.2.3 | 7 | 2026-12-17 21:42 | `a0a1502` | **Third style GitHub Dev Mono** (`mono` option, silver ramp, monochrome artwork and icons). Octocat Dark: weather moved into the body, battery gauge moved to the top-right bezel. GitHub Dev: battery token slid 14 px right. |
| 0.2.4 | 8 | 2026-12-17 22:30 | `7dc26e8` | Octocat Dark: three figures down the right edge; mark back to full size. Live vector battery gauge (`PartDraw` + `Transform` on `[BATTERY_PERCENT]`), icons drawn at 2× for crisp rotated edges, low-battery red `#E57373` via `Condition`. |
| [v0.2.5](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.5) | 9 | 2026-12-17 23:00 | `2cc2780` | **First official release** (tag `v0.2.5`, published 23:11 KST). Octocat Dark: charge between the ears, Copilot mark at 9 o'clock with the unread count, heart rate from 1 o'clock and steps from 6 o'clock symmetric about 3. Battery reads in three inks (`#5EC27E` / `#E5B85C` / `#E57373`) on Octocat Dark and GitHub Dev; Mono keeps one silver gauge. Picker preview, the three Galaxy Watch 7 mockups and the checkers follow. |
| 0.2.6 | 10 | 2026-12-19 00:47 | `df8b9c2` | Copilot speech bubble with the unread count (`[UNREAD_NOTIFICATION_COUNT] > 0` gate), larger rocking steps, pulsing hearts. Motion first written as `<Animation>` + `[ANIMATION_VALUE]` — later replaced in 0.2.7. |
| 0.2.7 | 11 | 2026-12-19 01:09 | `75967ab` | Bubble settled onto the Copilot mark (tail tip at y = 217). **Wall-clock motion**: every `Transform` reads `([SECOND] + [MILLISECOND] / 1000.0)` with no `<Animation>` child, because the Watch 7 runtime does not loop an animation without a data change; periods divide 60 s. |
| 0.2.8 | 12 | 2026-12-19 01:25 | `e981332`, `0478d52` | Wider heart gap (heart 58°, arc 69–83°), steps 42 px at 141° / r = 190, bubble count 17 px. Octocat Dark step count gains thousands separators (`4,662`) and its arc widens to 133–108°. |
| 0.2.9 | 13 | 2026-12-19 01:45 | `76ee18a` | Smaller bubble 34 × 34 and heart 22 px; steps 46 px; head battery gauge 34 × 20 with its figure at 26 px. |
| 0.2.10 | 14 | 2026-12-19 02:21 | `57bae7f` | Octocat Dark: footsteps 1.5× to 68 px at r = 185 / 145°; step count 1.5× to 36 px with its arc widened to 133–95°; `icon_steps.png` redrawn at 136 × 136. |
| 0.2.11 | 15 | 2026-12-19 03:04 | `86296bb` | Heart rate 30 px, heart 28 px; heart rate moved onto its own r = 192 circle and the heart to r = 203 so the two share a centreline (arc 68–86°). |
| [v0.2.12](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.12) | 16 | 2026-12-19 03:12 | `60f4243` | **Latest release** (tag `v0.2.12`, published 2026-12-19 03:57 KST / 2026-12-18 18:57 UTC). Wear OS 5 centres `TextCircular` glyphs on the circle, so the heart rate is back on the shared r = 200 ring with the heart at r = 200 (box `386 / 114`, arc 68–86°); digits' ink band r = 187–210, centred on r = 199. Gathers all of 0.2.6 – 0.2.12 (speech bubble, wall-clock motion, bigger steps, heart rate layout). |

After `0.2.12`, PR [#1](https://github.com/hanjoongcho/watchface-octocat/pull/1) only polished the Korean README (`081032a`, `b7a6edd`, merge `888ec88`, 2026-12-19 20:47 KST) with no version change. PR [#2](https://github.com/hanjoongcho/watchface-octocat/pull/2) streamlined both READMEs and linked the wiki (`b3f13e8`, merge `d700b82`, 2026-12-19 21:13 KST), and PR [#3](https://github.com/hanjoongcho/watchface-octocat/pull/3) added the three AOD previews to the READMEs (`cebc3d9`, merge `f146e91`, 2026-12-23 12:59 KST). None of them changed the version.

## The shape of it

- **2026-12-17** — In one day the project went from the first pixel face (`0.1.0`) through the chalkboard and Octocat Dark redesigns to the first official release `v0.2.5`: two styles in one APK (`0.2.0`), softened GitHub Dev palette (`0.2.2`), the third silver style (`0.2.3`), the live battery gauge (`0.2.4`), and the symmetric Octocat Dark layout (`0.2.5`).
- **2026-12-19** — In the early hours (00:47 – 03:12 KST) seven wrist-tuning versions followed, from `0.2.6` to `0.2.12`, gathered into the `v0.2.12` release: the Copilot speech bubble, wall-clock motion, the growing steps, and the heart rate size and centreline corrected twice (r = 192 in `0.2.11`, back to r = 200 in `0.2.12`).
- **Two GitHub Releases, two tags** — `v0.2.5` (annotated tag) and `v0.2.12`. The detailed layout history behind the numbers is in [Styles & Specs](styles-and-specs.en.md#6-layout-tuning-025--0212).

## Release assets

| | v0.2.5 | v0.2.12 |
| --- | --- | --- |
| APK | `watchface-octocat-0.2.5.apk` | `watchface-octocat-0.2.12.apk` |
| Size | 217,956 bytes (212.8 KiB) | 234,112 bytes (228.6 KiB) |
| versionName / versionCode | `0.2.5` / 9 | `0.2.12` / 16 |
| SHA-256 | `e08f87982ce4f3c456e778200605f8f6cf57fdedb179463e1ea6cc41ffa99128` | `43088aa339bae11fb0e87e2830d1783418bb2d07f00cfdb03eaf57fe649ce49d` |
| Signer | `CN=Hanjoong Cho, O=Gugudan, C=KR` — cert SHA-256 `15e0de962440da1cd5c36c383d058d82f9378d721fec085409f8a432c1e9666c` | same signer / cert |
| Published (KST) | 2026-12-17 23:11 (14:11 UTC) | 2026-12-19 03:57 (2026-12-18 18:57 UTC) |
| Commit | `2cc2780` | `60f4243` |
| GitHub Actions run | [50072264984](https://github.com/hanjoongcho/watchface-octocat/actions/runs/50072264984) | [50365868574](https://github.com/hanjoongcho/watchface-octocat/actions/runs/50365868574) |

Each release verifies the APK signature (`apksigner verify`) and confirms the packaged watch face XML, the font, the Octocat mark and the preview (`aapt2 dump resources`) before publishing.

## Publishing a release

```bash
git tag v0.2.13
git push origin v0.2.13
```

1. GitHub Actions (**Release APK**) resolves the tag and its version, decodes `KEYSTORE_BASE64` into a keystore, and runs `./gradlew assembleRelease -PversionName=<version>` with the four signing secrets.
2. The APK is renamed `watchface-octocat-<version>.apk`, its signature verified, its packaged resources checked, and it is uploaded as the workflow artifact `watchface-octocat-release-apk` (30 days) and attached to a GitHub Release created from the tag with generated release notes.
3. The release body (Korean and English) is edited on GitHub afterwards.

A release can also be dispatched by hand: **Actions → Release APK → Run workflow**, with the optional `release_tag` input; leave it empty to upload the APK artifact only. The workflow is described in full in [Architecture & Build](architecture-and-build.en.md#8-release-workflow-github-actions).
