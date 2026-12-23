**한국어** · [English](watch-installation.en.md)

# 워치 설치 가이드

갤럭시 워치 7(또는 Wear OS 5 이상 워치)에 Octocat을 올리는 방법입니다: 무선 ADB 설정, APK 설치, 워치페이스 추가와 스타일 선택, 폰만 있을 때의 방법, 직접 빌드까지 다룹니다.

## 1. 필요한 것

- **갤럭시 워치 7**, 또는 **Wear OS 5 이상** 아무 워치 — Watch Face Format v2, `minSdk 34`.
- 무선 ADB를 쓰려면 `adb`가 있는 PC(또는 ADB 도구를 설치한 폰), 그리고 워치와 **같은 Wi-Fi**.
- APK: [GitHub Releases](https://github.com/hanjoongcho/watchface-octocat/releases/latest)의 `watchface-octocat-<version>.apk` (최신: `watchface-octocat-0.2.12.apk`, [v0.2.12](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.12)).

## 2. 무선 ADB로 설치하기 (단계별)

### 워치에서

1. **개발자 모드 켜기**: `설정 → 워치 정보 → 소프트웨어 정보`에서 **소프트웨어 버전**을 다섯 번 탭합니다.
2. `설정 → 개발자 옵션 → 무선 디버깅`을 **켭니다**.
3. **새 기기와 페어링**을 누릅니다. 그 화면을 닫지 마세요: **페어링 IP:포트**와 6자리 코드가 나옵니다. 무선 디버깅 기본 화면에는 연결용 **IP:포트**가 따로 보입니다.

### PC에서

```bash
adb pair 192.168.0.42:37251      # 페어링 IP:포트, 이어서 6자리 코드 입력
adb connect 192.168.0.42:40001   # 무선 디버깅 기본 화면의 IP:포트
adb install -r watchface-octocat-0.2.12.apk
```

- **페어링 포트**(*새 기기와 페어링* 화면)와 **연결 포트**(무선 디버깅 기본 화면)는 서로 다릅니다. 각 명령에 맞는 포트를 쓰세요.
- 페어링 화면의 코드는 그 화면이 열려 있는 동안만 유효합니다. 페어링이 실패하면 **새 기기와 페어링**을 다시 열어 새 코드와 포트를 쓰세요.
- 무선 디버깅을 껐다 켜면 연결 포트가 바뀝니다. 그때마다 워치에서 다시 읽으세요.
- PC가 워치에 닿지 않으면 둘이 같은 Wi-Fi 네트워크·서브넷에 있는지 확인합니다.

### 워치에서 적용하기

현재 워치페이스를 길게 누르고 목록 끝까지 스와이프 → **워치페이스 추가** → **Octocat**을 고릅니다. 이어서 **꾸미기 → Style**에서 **Octocat Dark**, **GitHub Dev**, **GitHub Dev Mono** 중 하나를 고릅니다.

## 3. 워치페이스 추가와 스타일 전환

1. 현재 워치페이스를 길게 누르고 목록 끝까지 스와이프 → **꾸미기**.
2. 첫 줄이 **Style**이고, 그 안에 **Octocat Dark**, **GitHub Dev**, **GitHub Dev Mono**가 있습니다.
3. 하나를 고르고 **확인**. 폰의 **Galaxy Wearable → 워치페이스 → 꾸미기**에도 같은 줄이 나옵니다.

워치페이스가 편집 가능(`watch_face_info.xml`의 `<Editable value="true" />`)으로 선언되어 있어야 꾸미기 화면 자체가 열립니다. 이 값이 없으면 스타일은 APK 안에 들어 있어도 아무도 고를 수 없습니다.

## 4. 폰만 있을 때

폰에 APK를 설치해도 워치에 자동으로 설치되지는 않습니다. 워치는 자기 몫의 APK를 따로 받아야 하고, 폰에서 돌리는 ADB 도구로 무선 디버깅을 거쳐 보냅니다. 이 워치페이스에 써 본 방법들:

- **Bugjaeger** — 무선 디버깅으로 워치에 연결해 **Packages** 탭에서 APK를 보냅니다. 무료판은 전면 광고가 미디어 음량으로 재생되므로, 쓰는 동안 폰의 미디어 음량을 0으로 두는 편이 낫습니다.
- **aShell You** (`DP-Hridayan/aShellYou`, GPL-3.0, F-Droid 제공) — 광고·트래킹 없는 오픈소스 폰용 ADB 셸.
- **WatchPush** (`GPTmadeit/WatchPush`) — Wear OS로 APK를 밀어 넣는 작은 유틸리티.
- **Termux** — `pkg install android-tools`로 안드로이드 도구를 설치하고 폰에서 같은 `adb pair` / `adb connect` / `adb install -r` 명령을 실행합니다. Termux는 F-Droid(`com.termux`)나 프로젝트 GitHub 릴리스(`termux/termux-app`)에서 받는 것을 권합니다.

**폰 핫스팟**(공유기 없이)에서는 폰이 Wi-Fi 클라이언트가 아니라 핫스팟으로 동작하기 때문에 aShell You가 "와이파이가 꺼져 있다"고 막을 수 있습니다. 그때는 Termux로 ADB 명령을 실행하거나 Bugjaeger의 음량을 0으로 두고 쓰세요.

APK가 워치에 올라가면 워치의 목록에서 적용합니다: 워치페이스를 길게 누르기 → **+** → **다운로드됨**(또는 **Galaxy Wearable → 워치페이스 → 다운로드됨**).

## 5. 업데이트와 삭제

- **업데이트**: 새 릴리스를 `adb install -r watchface-octocat-<version>.apk`로 설치합니다. 버전마다 `versionCode`가 올라가므로(`0.2.12`는 16) 예전 버전 위에 덮어쓰면 깔끔하게 바뀝니다.
- **삭제**: `adb uninstall me.blog.korn123.watchface.octocat` (표준 ADB 명령, 워치에서 워치페이스를 지웁니다).

## 6. 직접 빌드해서 설치하기

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

서명된 릴리스는 `v*` 태그를 푸시하면 GitHub Actions가 만들고, **Actions → Release APK → Run workflow**로 필요할 때 직접 돌릴 수도 있습니다. 워크플로는 APK 이름을 `watchface-octocat-<version>.apk`로 바꾸고, 서명을 검증하고, 워치페이스 XML·폰트·옥토캣 마크·미리보기가 모두 들어 있는지 확인한 뒤 APK를 워크플로 아티팩트와 릴리스 자산으로 함께 올립니다. 워크플로 전체는 [아키텍처 및 빌드](architecture-and-build.ko.md#8-릴리스-워크플로-github-actions)에 있습니다.

## 7. 빠른 체크리스트

- [ ] 워치: 개발자 모드 켬, **무선 디버깅** 켬, PC와 워치가 같은 Wi-Fi.
- [ ] `adb pair <페어링 IP:포트>` + 6자리 코드(페어링 화면 열어 둔 채로).
- [ ] `adb connect <연결 IP:포트>` → `adb install -r watchface-octocat-0.2.12.apk`.
- [ ] 워치: 워치페이스 길게 누르기 → 끝까지 스와이프 → **워치페이스 추가** → **Octocat**.
- [ ] 워치: **꾸미기 → Style** → Octocat Dark / GitHub Dev / GitHub Dev Mono → **확인**.
