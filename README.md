<img src="docs/preview.png" width="320" alt="Octocat Chalkboard watch face">

# 🖍️ Octocat Chalkboard

A chalkboard-doodle watch face for the **Galaxy Watch 7** — one hand-drawn picture, a clock you
can read from across the room, and not a single line of code. Built with the **Watch Face Format
(WFF) v2**, so the watch itself draws it: the APK holds XML, PNGs and two fonts, nothing executable.

White chalk on pure `#000000`: the Octocat nurses a coffee at his laptop in the bottom-right
corner, three wobbly boxes stack down the left edge for the date, and footprints, stars and a
commit graph wander around the bezel. The black really is black — on an OLED the background pixels
switch off completely.

## What's on your wrist

| | |
|---|---|
| 🕛 **Clock** | Two giant lines, hour over minute, zero-padded 24-hour in M PLUS Rounded 1c Bold at 108 px, with the seconds at the minute's baseline |
| 📅 **Date** | Chalk-written into the artwork: `THU` in the top box, `DEC` in the middle box, and the day in the dashed box below |
| 🔋 **Battery** | Top of the column between the date boxes and the Octocat, with a chalk battery icon |
| 👣 **Steps** | Middle of the column, straight from the Wear OS sensors |
| ❤️ **Heart rate** | Bottom of the column, live bpm, `--` until the sensor catches up |
| 🌙 **AOD** | The chalkboard, the seconds and the three metrics leave; a dim grey clock and the date stay on black |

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
   → pick **Octocat Chalkboard**.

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
app/src/main/res/raw/watchface.xml        the whole watch face: chalkboard, date, clock, metrics
app/src/main/res/xml/watch_face_info.xml  picker metadata (preview image, multiple instances)
app/src/main/res/drawable-nodpi/          the 450 x 450 chalkboard, the three chalk icons, preview
app/src/main/res/font/                    M PLUS Rounded 1c Bold + Patrick Hand, Latin subset
tools/gen_assets.py                       regenerates the background, icons and both previews
tools/check_watchface.py                  validates XML, resource refs, data sources, canvas size
art/chalk-bg-source.png                   the chalk artwork everything is measured from
```

The canvas is a **450 × 450** coordinate space and the system scales it to the watch. Every box
below was measured on the artwork so that text sits dead-centre in a drawn box and never lands on
a chalk line:

| Element | Box in the artwork | What goes in |
|---|---|---|
| Day of week | `58 / 54 / 103 / 91` | `THU`, Patrick Hand 46 px |
| Month | `26 / 156 / 61 / 59` | `DEC`, Patrick Hand 30 px |
| Day | `17 / 228 / 86 / 74` | `17`, M PLUS Rounded 56 px |
| Hour | `161 / 19 / 170 / 152` | `hh`, M PLUS Rounded 108 px, `hourFormat="24"` |
| Minute | `161 / 106 / 170 / 152` | `mm`, M PLUS Rounded 108 px |
| Seconds | `310 / 188 / 60 / 40` | `:ss`, M PLUS Rounded 26 px |
| Battery row | icon 26 × 26 at `126 / 236`, value from `160` | `[BATTERY_PERCENT]%`, 28 px |
| Steps row | icon 26 × 26 at `126 / 276`, value from `160` | `[STEP_COUNT]`, 28 px |
| Heart rate row | icon 26 × 26 at `126 / 316`, value from `160` | `round([HEART_RATE])`, or `--`, 28 px |

Left alone by design: the Octocat occupies `x 275..432, y 225..406`, so the clock block stops at
`y 224`, the seconds end at `y 218` and the metric column at `x 248`.

### Two things the format makes you do

- **`hh`, not `HH`.** The WFF v2 schema accepts only `h`/`m`/`s` in `TimeText/@format`, so the
  zero-padded 24-hour hour that `[HOUR_0_23_Z]` gives you is spelled `format="hh"` plus
  `hourFormat="24"`.
- **Ambient is a second copy.** `Variant` can only drive a handful of attributes, so each bright
  element has an `AMBIENT` twin at `alpha="0"` that swaps in with `alpha="255"` and a dim `#9A9A9A`
  in always-on display. The chalkboard, the seconds and the metrics simply fade out:
  `Variant target="alpha"`.

```bash
python3 tools/gen_assets.py                    # chalkboard, icons, preview
python3 tools/check_watchface.py               # refs, fonts, data sources, canvas
python3 tools/check_watchface.py --schema path/to/watchface.xsd   # plus the official WFF XSD
```

## Credits

- **Fonts:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS) and
  [Patrick Hand](https://fonts.google.com/specimen/Patrick+Hand), both SIL Open Font License 1.1 —
  see [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt) and
  [`docs/OFL-PatrickHand.txt`](docs/OFL-PatrickHand.txt). Both ship subset to Latin to keep the APK
  small; a locale that asks for a non-Latin weekday falls back to the watch's own font.
- **Octocat** is a GitHub trademark, and this is a fan-made, non-commercial watch face
  that is not affiliated with, endorsed by or supported by GitHub. Please don't sell it.
- **Code and XML:** GPL-3.0, like the rest of this repository.
