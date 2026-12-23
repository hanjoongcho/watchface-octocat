**한국어** | [English](README.md) | [위키](https://github.com/hanjoongcho/watchface-octocat/wiki/Home-ko)

# 🖤 옥토캣 — 워치페이스 하나, 스타일 셋

[![GitHub Release](https://img.shields.io/github/v/release/hanjoongcho/watchface-octocat?sort=semver&label=release)](https://github.com/hanjoongcho/watchface-octocat/releases)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](./LICENSE)
[![Wiki](https://img.shields.io/badge/docs-wiki-blue)](https://github.com/hanjoongcho/watchface-octocat/wiki/Home-ko)

**갤럭시 워치 7**을 위한 워치페이스 세 개를 APK 하나에 담았습니다 — **Octocat Dark**, **GitHub Dev**, **GitHub Dev Mono** — 워치의 **꾸미기(Customize)** 에서 고릅니다. 셋 다 **Wear OS 5 이상**을 위한 **Watch Face Format(WFF) v2**로 만들었고, 그림은 워치가 직접 그립니다. APK 안에는 XML과 마크 이미지 세 장, 아이콘 아홉 개, 피커 미리보기 한 장, 폰트 하나가 전부이고 실행 코드는 없습니다. 날짜·시계·날씨·배터리·걸음수·심박수·읽지 않은 알림을 실시간으로 보여 주고, AOD에서는 어두운 시계와 날짜만 남습니다.

현재 버전은 **0.2.12** (`versionCode 16`)입니다.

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

## 세 가지 스타일

- **Octocat Dark** — GitHub 마크를 뒤집어 그린 시계. 순수 검정 OLED 바탕에 시계는 고양이 머리 안에, 잔량은 두 귀 사이에, 날씨는 목 위에 앉습니다. 9시 방향에는 코파일럿 마크와 읽지 않은 알림 수, 3시 방향을 중심으로 위아래에는 심박수와 걸음수가 대칭으로 놓입니다. 윤곽선은 AOD에서도 은은하게 남습니다.
- **GitHub Dev** — 개발자 대시보드. 노트북을 켜고 앉은 코딩 옥토캣과 한 해의 잔디(커밋 그래프) 위에 터미널 느낌의 정보를 얹었습니다 — 날짜, 세이지색 콜론이 들어간 시계, 배터리, 오늘의 최고·최저까지 보여 주는 실시간 날씨, 걸음수와 심박수, 코틀린 코드 한 토막, 읽지 않은 알림 수, `~ $ git commit`.
- **GitHub Dev Mono** — 같은 대시보드에서 색을 모두 뺀 스타일. 아트워크는 흑백 사본, 아이콘은 은색, 정보는 다섯 단계 은색 램프만 쓰며 좌표는 GitHub Dev와 상자 하나까지 똑같습니다.

## AOD(상시 표시)

손목을 내리면 워치는 상시 표시층으로 전환됩니다. 실시간 정보는 사라지고, 아트워크는 어두워지며, 시계와 날짜만 흐린 회색으로 남습니다.

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/preview-aod-dark.png" width="240" alt="Octocat Dark 상시 표시"><br>
      <sub><b>Octocat Dark</b> — 윤곽선 35 %, 흐린 회색 시계와 날짜</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/preview-aod-dev.png" width="240" alt="GitHub Dev 상시 표시"><br>
      <sub><b>GitHub Dev</b> — 아트워크 29 %, 세이지색 콜론과 흐린 시계·날짜</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/preview-aod-dev-mono.png" width="240" alt="GitHub Dev Mono 상시 표시"><br>
      <sub><b>GitHub Dev Mono</b> — 아트워크 29 %, 흐린 은색 시계와 날짜</sub>
    </td>
  </tr>
</table>

## 다운로드

[![Download APK](https://img.shields.io/badge/Download-APK-FF6B35)](https://github.com/hanjoongcho/watchface-octocat/releases/latest)

- 최신 APK는 [GitHub Releases](https://github.com/hanjoongcho/watchface-octocat/releases/latest)의 `watchface-octocat-0.2.12.apk`입니다. 최신 릴리스는 [v0.2.12](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.12), 첫 정식 릴리스는 [v0.2.5](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.5)입니다.
- 릴리스는 SemVer `v*` 태그로 배포합니다. 태그를 푸시하면 GitHub Actions가 서명된 릴리스 APK를 빌드해 GitHub Release에 첨부하고, **Actions → Release APK → Run workflow**로 직접 실행할 수도 있습니다.
- 필요한 것: 갤럭시 워치 7, 또는 **Wear OS 5 이상** 아무 워치 (WFF 버전 2, `minSdk 34`).

## 워치에 설치하기

1. **워치에서**: `설정 → 워치 정보 → 소프트웨어 정보`에서 **소프트웨어 버전**을 다섯 번 탭한 뒤, `설정 → 개발자 옵션 → 무선 디버깅`을 켜고 **새 기기와 페어링**(코드가 나오는 화면은 열어 둡니다).
2. **같은 Wi-Fi의 PC에서**:

   ```bash
   adb pair 192.168.0.42:37251      # 페어링 IP:포트, 이어서 6자리 코드 입력
   adb connect 192.168.0.42:40001   # 무선 디버깅 화면의 IP:포트
   adb install -r watchface-octocat-0.2.12.apk
   ```

3. **워치에서**: 현재 워치페이스를 길게 누르고 끝까지 스와이프 → **워치페이스 추가** → **Octocat**을 고르고, **꾸미기 → Style**에서 스타일을 고릅니다.

폰만 있을 때의 설치 방법, 페어링 포트와 연결 포트의 차이, 업데이트까지 전체 절차는 [워치 설치 가이드](https://github.com/hanjoongcho/watchface-octocat/wiki/워치-설치-가이드)에 있습니다.

## 문서

자세한 내용은 [위키](https://github.com/hanjoongcho/watchface-octocat/wiki/Home-ko)에 있습니다: 모든 좌표·색·호 각도, WFF v2 XML과 포맷 규칙, 자산·검사 도구, 버전별 변경 히스토리. 이 README는 소개와 다운로드·설치만 담습니다.

| 페이지 | 내용 |
| --- | --- |
| [스타일 및 세부 사양](https://github.com/hanjoongcho/watchface-octocat/wiki/스타일-및-세부-사양) | 세 스타일의 손목 위 구성 전부: px 크기·hex 색을 담은 요소 표, 450 × 450 캔버스 좌표, 고리 호 각도, 팔레트, 마크·아이콘 파이프라인, AOD, 0.2.5 – 0.2.12 배치 조정 경과 |
| [아키텍처 및 빌드](https://github.com/hanjoongcho/watchface-octocat/wiki/아키텍처-및-빌드) | WFF v2 XML 구조와 스타일 전환, 포맷 제약, `tools/gen_assets.py`, `tools/check_watchface.py`, 공식 XSD, 로컬 빌드와 GitHub Actions 릴리스 워크플로 |
| [워치 설치 가이드](https://github.com/hanjoongcho/watchface-octocat/wiki/워치-설치-가이드) | 무선 ADB 페어링과 설치, 워치페이스 추가와 스타일 전환, 폰만 있을 때의 방법, 업데이트, 직접 빌드 |
| [릴리스 히스토리](https://github.com/hanjoongcho/watchface-octocat/wiki/릴리스-히스토리) | `0.1.0` → `0.2.12` 버전별 날짜·versionCode·커밋·주요 변경과 릴리스 자산 |

## 직접 빌드하기

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

## 크레딧

- **폰트:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font License 1.1 — [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). APK의 사본은 라틴 문자로 서브셋해, 한글 요일처럼 라틴 밖 글자는 워치 기본 폰트로 대체됩니다.
- **옥토캣**은 GitHub의 상표입니다. 이 워치페이스는 비상업적 팬메이드이며 GitHub와 제휴·후원·보증 관계가 없습니다. 판매하지 마세요.
- **코드와 XML:** 이 저장소와 같은 GPL-3.0.
