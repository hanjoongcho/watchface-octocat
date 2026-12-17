<img src="docs/preview.png" width="320" alt="Octocat Pixel watch face">

# 👾 Octocat Pixel

A pixel-art watch face for the **Galaxy Watch 7** — no code, no battery drain, just 450 × 450 of
deliberately blocky love. Built with the **Watch Face Format (WFF) v2**, so the watch itself draws
it: the APK contains XML, PNGs and a font, and not a single line of executable code.

## What's on your wrist

| | |
|---|---|
| 🕛 **Clock** | 24-hour, Silkscreen pixel font. Seconds tick in green beside it |
| 📅 **Date** | `THU DEC 17`, uppercase and unbothered |
| 🐙 **Mascot** | The coding Octocat, typing at his laptop in a GitHub-dark card on the left |
| 🔋 **Battery** | Top of the right-hand stack. Amber under 50 %, red under 15 % |
| 👣 **Steps** | Middle of the stack, straight from the Wear OS sensors |
| ❤️ **Heart rate** | Bottom of the stack, live bpm, `--` when the sensor hasn't caught up |
| 🌙 **AOD** | Card, mascot, the three rows and seconds leave; a dim clock and the date stay |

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
   → pick **Octocat Pixel**.

## Build it yourself

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Signed releases are built by GitHub Actions when a `v*` tag is pushed. The workflow expects four
repository secrets — `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD` — and
publishes the APK as a release asset.

## How it's put together

```
app/src/main/res/raw/watchface.xml        the whole watch face: scene, clock, mascot card, metrics
app/src/main/res/xml/watch_face_info.xml  picker metadata (preview image, multiple instances)
app/src/main/res/drawable-nodpi/          mascot and 32 × 32 pixel icons, no density scaling
app/src/main/res/font/                    Silkscreen regular + bold
tools/gen_assets.py                       regenerates every PNG + docs/preview.png
tools/check_watchface.py                  validates XML, resource refs and data source names
art/mascot-source.png                     the mascot artwork the assets are cut from
```

The canvas is a **450 × 450** coordinate space; the system scales it to the watch. Coordinates that
matter if you want to move things:

| Element | x / y / w / h |
|---|---|
| Date | `0 / 40 / 450 / 32`, 26 px |
| Clock | `0 / 70 / 450 / 95`, 64 px bold |
| Seconds | `352 / 140 / 48 / 32`, 22 px |
| Mascot card (left) | `54 / 184 / 196 / 176` (3 px `#30363D` stroke) |
| Mascot image | `68 / 188 / 168 / 168` |
| Battery row | icon 32 × 32 at `264 / 198`, value from `304` |
| Steps row | icon 32 × 32 at `264 / 262`, value from `304` |
| Heart rate row | icon 32 × 32 at `264 / 326`, value from `304` |

Palette: `#0D1117` canvas · `#04070D` panel · `#30363D` hairline · `#F0F6FC` text ·
`#8B949E` muted · `#3FB950` green · `#D29922` amber · `#F85149` red · `#58A6FF` blue.

Assets are generated at their native pixel grid and upscaled with **NEAREST**, so nothing on the
watch is ever resampled into a blur:

```bash
python3 tools/gen_assets.py                    # mascot, icons, preview
python3 tools/check_watchface.py               # refs, fonts, data sources
python3 tools/check_watchface.py --schema …    # plus the official WFF XSD, if you have it
```

## Credits

- **Font:** [Silkscreen](https://github.com/googlefonts/silkscreen) by Jason Kottke, SIL Open Font
  License 1.1 — see [`docs/OFL-Silkscreen.txt`](docs/OFL-Silkscreen.txt).
- **Octocat** is a GitHub trademark, and this is a fan-made, non-commercial watch face
  that is not affiliated with, endorsed by or supported by GitHub. Please don't sell it.
- **Code and XML:** GPL-3.0, like the rest of this repository.
