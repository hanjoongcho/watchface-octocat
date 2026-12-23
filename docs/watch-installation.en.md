**English** · [한국어](watch-installation.ko.md)

# Watch Installation

This page walks through getting Octocat onto a Galaxy Watch 7 (or any Wear OS 5+ watch): wiring up wireless ADB, installing the APK, adding the watch face and picking a style, plus the phone-only routes and building from source.

## 1. Requirements

- A **Galaxy Watch 7**, or any watch on **Wear OS 5+** — Watch Face Format v2, `minSdk 34`.
- For wireless ADB: a PC (or a phone with an ADB tool) with `adb`, on the **same Wi-Fi** as the watch.
- The APK: `watchface-octocat-<version>.apk` from [GitHub Releases](https://github.com/hanjoongcho/watchface-octocat/releases/latest) (latest: `watchface-octocat-0.2.12.apk`, [v0.2.12](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.12)).

## 2. Install over wireless ADB (step by step)

### On the watch

1. **Enable developer mode**: `Settings → About watch → Software information`, then tap **Software version** five times.
2. `Settings → Developer options → Wireless debugging` → turn it **on**.
3. Tap **Pair new device**. Keep that screen open: it shows a **pairing IP:port** and a 6-digit code. The main wireless-debugging screen shows a separate **IP:port** for connecting.

### On the PC

```bash
adb pair 192.168.0.42:37251      # the pairing IP:port, then type the 6-digit code when asked
adb connect 192.168.0.42:40001   # the IP:port on the main wireless-debugging screen
adb install -r watchface-octocat-0.2.12.apk
```

- The **pairing port** (shown on the *Pair new device* screen) and the **connect port** (shown on the main wireless-debugging screen) are different — use each in its own command.
- The code on the pairing screen is only valid while that screen stays open. If pairing fails, reopen **Pair new device** and use the new code and port.
- The connect port changes whenever wireless debugging is turned off and on again; read it from the watch each time.
- If the PC cannot reach the watch, check that both are on the same Wi-Fi network and subnet.

### On the watch, apply it

Long-press the current watch face → swipe to the end → **Add watch face** → pick **Octocat**. Then **Customize → Style** to choose **Octocat Dark**, **GitHub Dev** or **GitHub Dev Mono**.

## 3. Adding the watch face and switching styles

1. Long-press the current watch face → swipe to the end of the list → **Customize** (꾸미기).
2. The first row is **Style**, with **Octocat Dark**, **GitHub Dev** and **GitHub Dev Mono** in it.
3. Pick one and press **OK**. The same row appears in **Galaxy Wearable → Watch faces → Customize** on the phone.

The face reports itself as editable (`<Editable value="true" />` in `watch_face_info.xml`), which is what makes the customization screen reachable at all; without it the three styles would ship but nothing would offer them.

## 4. If you only have the phone

Installing the APK on the phone does **not** install it on the watch by itself. The watch needs its own copy, sent over wireless ADB from a phone-side tool. Options that have been used with this face:

- **Bugjaeger** — connect to the watch over wireless debugging and send the APK from the **Packages** tab. The free tier plays full-screen ads at media volume, so you may want to keep the phone's media volume at 0 while using it.
- **aShell You** (`DP-Hridayan/aShellYou`, GPL-3.0, available on F-Droid) — an ad-free, open-source ADB shell for the phone.
- **WatchPush** (`GPTmadeit/WatchPush`) — a small utility to push APKs to Wear OS.
- **Termux** — install the Android tools with `pkg install android-tools` and run the same `adb pair` / `adb connect` / `adb install -r` commands from the phone. Get Termux from F-Droid (`com.termux`) or the project's GitHub releases (`termux/termux-app`).

On a **phone hotspot** (no Wi-Fi router), aShell You may refuse with "Wi-Fi is off" because the phone is acting as the hotspot rather than a Wi-Fi client. In that case use Termux for the ADB commands, or run Bugjaeger with the media volume at 0.

Once the APK has landed on the watch, apply it from the watch's own list: long-press the watch face → **+** → **Downloaded** (or **Galaxy Wearable → Watch faces → Downloaded**).

## 5. Updating and removing

- **Update**: install the newer release with `adb install -r watchface-octocat-<version>.apk`. The `versionCode` rises with every version (16 for `0.2.12`), so an install over the older copy replaces it cleanly.
- **Remove**: `adb uninstall me.blog.korn123.watchface.octocat` (standard ADB; removes the face from the watch).

## 6. Building and installing from source

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Signed releases are built by GitHub Actions when a `v*` tag is pushed, or on demand from **Actions → Release APK → Run workflow**. The workflow renames the APK to `watchface-octocat-<version>.apk`, verifies the signature, checks that the watch face XML, the font, the Octocat mark and the preview are packaged, and publishes the APK as both a workflow artifact and a release asset. The full workflow is described in [Architecture & Build](architecture-and-build.en.md#8-release-workflow-github-actions).

## 7. Quick checklist

- [ ] Watch: developer mode on, **Wireless debugging** on, PC and watch on the same Wi-Fi.
- [ ] `adb pair <pairing IP:port>` with the 6-digit code (pairing screen still open).
- [ ] `adb connect <connect IP:port>` → `adb install -r watchface-octocat-0.2.12.apk`.
- [ ] Watch: long-press face → swipe to end → **Add watch face** → **Octocat**.
- [ ] Watch: **Customize → Style** → Octocat Dark / GitHub Dev / GitHub Dev Mono → **OK**.
