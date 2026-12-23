[한국어](README_ko.md) | **English** | [Wiki](https://github.com/hanjoongcho/watchface-octocat/wiki)

# 🖤 Octocat — one watch face, three styles

[![GitHub Release](https://img.shields.io/github/v/release/hanjoongcho/watchface-octocat?sort=semver&label=release)](https://github.com/hanjoongcho/watchface-octocat/releases)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](./LICENSE)
[![Wiki](https://img.shields.io/badge/docs-wiki-blue)](https://github.com/hanjoongcho/watchface-octocat/wiki)

Three watch faces for the **Galaxy Watch 7** in one APK — **Octocat Dark**, **GitHub Dev** and **GitHub Dev Mono** — picked on the watch in **Customize (꾸미기)**. All three are built with the **Watch Face Format (WFF) v2** for **Wear OS 5+**, so the watch itself draws them: the APK holds XML, three mark images, nine icons, a picker preview and one font — no executable code at all. Live date, clock, weather, battery, steps, heart rate and unread notifications, with an ambient layer that keeps only a dim clock and date.

Current version: **0.2.12** (`versionCode 16`).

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

## The three styles

- **Octocat Dark** — the GitHub mark turned inside out on a pure-black OLED field: the clock in the cat's head, the charge between its ears, the weather on its neck, the Copilot mark with the unread notification count at 9 o'clock, and the heart rate and the steps symmetric about 3 o'clock. The hairline outline stays softly visible in ambient.
- **GitHub Dev** — a developer dashboard: the coding Octocat on his laptop with the year's contribution graph behind him, and over it a terminal-flavoured read-out — date, a clock with a sage colon, battery, live weather with the day's high and low, steps and heart rate, a snippet of Kotlin, the unread notification count and `~ $ git commit`.
- **GitHub Dev Mono** — the same dashboard with every trace of hue taken out: monochrome artwork, silver icons and a five-step silver ramp in exactly GitHub Dev's boxes.

## Always-on display

When the wrist is down the watch drops to its ambient layer: every live reading leaves the face, the artwork dims, and only the clock and the date stay in a dim grey.

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/preview-aod-dark.png" width="240" alt="Octocat Dark always-on display"><br>
      <sub><b>Octocat Dark</b> — hairline at 35 %, clock and date in dim grey</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/preview-aod-dev.png" width="240" alt="GitHub Dev always-on display"><br>
      <sub><b>GitHub Dev</b> — artwork at 29 %, dim clock with a sage colon and date</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/preview-aod-dev-mono.png" width="240" alt="GitHub Dev Mono always-on display"><br>
      <sub><b>GitHub Dev Mono</b> — artwork at 29 %, dim silver clock and date</sub>
    </td>
  </tr>
</table>

## Download

[![Download APK](https://img.shields.io/badge/Download-APK-FF6B35)](https://github.com/hanjoongcho/watchface-octocat/releases/latest)

- The latest APK is `watchface-octocat-0.2.12.apk` on [GitHub Releases](https://github.com/hanjoongcho/watchface-octocat/releases/latest). The latest release is [v0.2.12](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.12); the first official release is [v0.2.5](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.5).
- Releases ship as SemVer `v*` tags; pushing a tag makes GitHub Actions build a signed release APK and attach it to the GitHub Release. A release can also be run by hand from **Actions → Release APK → Run workflow**.
- Requirements: a Galaxy Watch 7, or any watch on **Wear OS 5+** (WFF version 2, `minSdk 34`).

## Install on the watch

1. **On the watch**: `Settings → About watch → Software information`, tap **Software version** five times, then `Settings → Developer options → Wireless debugging` → on → **Pair new device** (keep that screen open for the code).
2. **On a PC** on the same Wi-Fi:

   ```bash
   adb pair 192.168.0.42:37251      # pairing IP:port, then the 6-digit code
   adb connect 192.168.0.42:40001   # the IP:port on the wireless debugging screen
   adb install -r watchface-octocat-0.2.12.apk
   ```

3. **On the watch**: long-press the current watch face → swipe to the end → **Add watch face** → **Octocat**, then **Customize → Style** to pick a style.

Full steps — including phone-only installs, the pairing and connect ports, and updates — are in [Watch Installation](https://github.com/hanjoongcho/watchface-octocat/wiki/Watch-Installation).

## Documentation

More detail lives in the [wiki](https://github.com/hanjoongcho/watchface-octocat/wiki): every coordinate, ink and arc, the WFF v2 XML and its format rules, the asset and check tools, and the version-by-version history. This README keeps the overview, download and install.

| Page | What it covers |
| --- | --- |
| [Styles & Specs](https://github.com/hanjoongcho/watchface-octocat/wiki/Styles-and-Specs) | All three styles on the wrist: element tables with px sizes and hex inks, 450 × 450 canvas coordinates, ring arcs, palettes, the mark and icon pipeline, AOD, and the layout tuning of 0.2.5 – 0.2.12 |
| [Architecture & Build](https://github.com/hanjoongcho/watchface-octocat/wiki/Architecture-and-Build) | WFF v2 XML structure and the style switch, format constraints, `tools/gen_assets.py`, `tools/check_watchface.py`, the official XSD, local builds and the GitHub Actions release workflow |
| [Watch Installation](https://github.com/hanjoongcho/watchface-octocat/wiki/Watch-Installation) | Wireless ADB pairing and install, adding the face and switching styles, phone-only options, updates and building from source |
| [Release History](https://github.com/hanjoongcho/watchface-octocat/wiki/Release-History) | `0.1.0` → `0.2.12` version by version — date, versionCode, commit and highlights — plus the release assets |

## Build it yourself

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

## Credits

- **Font:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font License 1.1 — see [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). The copy in the APK is subsetted to Latin, so a non-Latin weekday falls back to the watch's own font.
- **Octocat** is a GitHub trademark, and this is a fan-made, non-commercial watch face that is not affiliated with, endorsed by or supported by GitHub. Please don't sell it.
- **Code and XML:** GPL-3.0, like the rest of this repository.
