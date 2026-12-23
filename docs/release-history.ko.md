**한국어** · [English](release-history.en.md)

# 릴리스 히스토리

`hanjoongcho/watchface-octocat`은 SemVer `v*` 태그로 배포합니다. `versionName`과 `versionCode`는 `app/build.gradle.kts`에 있고 버전마다 올라갑니다(`0.1.0` = 1 … `0.2.12` = 16). 지금까지 태그와 GitHub Release는 둘입니다: 첫 정식 릴리스 **v0.2.5**, 최신 **v0.2.12**. 앞선 `0.1.0` – `0.2.4`는 각자 `versionName`/`versionCode`를 가진 개발 커밋(과 CI로 만든 테스트 APK)으로 남아 있고, GitHub Release나 태그는 공개하지 않았습니다.

아래 날짜·시각은 커밋 메타데이터와 GitHub Release 공개 시각을 한국 시간(Asia/Seoul)으로 옮긴 값입니다. versionCode와 커밋은 각 커밋의 `app/build.gradle.kts`와 git 이력에서 확인했습니다.

| 버전 | versionCode | 커밋 시각 (KST) | 커밋 | 주요 변경 |
| --- | --- | --- | --- | --- |
| 0.1.0 | 1 | 2026-12-17 12:24 | `f4b7f09` … `0f2c778` | 프로젝트를 **Octocat Pixel**로 시작: 갤럭시 워치 7용 리소스 전용 WFF v2 워치페이스(`hasCode="false"`, 포맷 버전 2, `minSdk 34`) — 픽셀 시계, 날짜, 옥토캣 + 코파일럿 마스코트, 배터리·걸음·심박 32 × 32 픽셀 아이콘, 어두운 AOD 시계·날짜. 같은 날 **Chalkboard** 디자인을 거쳐 **Octocat Dark**가 됨: 반전 마크(`#000000` 위 `#0D1117` 채움, 2.5 px `#D2DCE6` 실선), 머리 안 시계, `check_watchface.py`의 WFF v2 XSD 검사. |
| 0.1.1 | 2 | 2026-12-17 16:26 | `a2a2442` | 1.10배 마크를 x = 225 중심에; 목 부분 3줄에 배터리·걸음·심박 아이콘. |
| 0.1.2 | 3 | 2026-12-17 17:14 | `1c660ef` | AOD에서 마크 윤곽선을 alpha 90(약 35%)으로 은은하게 유지. |
| 0.2.0 | 4 | 2026-12-17 18:39 | `6868edc` | **APK 하나에 두 스타일**, 꾸미기에서 선택: `UserConfigurations`와 Scene에 `style` `ListConfiguration`(`dark`, `dev`), `watch_face_info.xml`에 `Editable=true`. 코딩 옥토캣 아트워크 위에 새 **GitHub Dev** 대시보드: 헤더, 배터리, 대체 문구가 있는 실시간 `[WEATHER.*]`, 시·콜론·분 세 파트 시계, 걸음수, 심박수, 코틀린 코드, 알림 수, `~ $ git commit`. |
| 0.2.1 | 5 | 2026-12-17 19:13 | `ebfe025` | GitHub Dev: 헤더 제거, 배터리·날씨 확대, 지표 아이콘 추가. |
| 0.2.2 | 6 | 2026-12-17 20:01 | `69e11bd` | GitHub Dev 팔레트를 한 단계 낮춤(형광 대신 세이지, 흰색 대신 `#DCE3EC`, `tone_down` 아트워크), 위젯 비율 재조정, 날씨 확대. |
| 0.2.3 | 7 | 2026-12-17 21:42 | `a0a1502` | **세 번째 스타일 GitHub Dev Mono** (`mono` 옵션, 은색 램프, 흑백 아트워크와 아이콘). Octocat Dark: 날씨를 몸통으로 옮기고 배터리 게이지를 오른쪽 위 테두리로. GitHub Dev: 배터리 토큰을 오른쪽으로 14 px 이동. |
| 0.2.4 | 8 | 2026-12-17 22:30 | `7dc26e8` | Octocat Dark: 오른쪽 외곽에 세 숫자, 마크는 원래 크기로. 실시간 벡터 배터리 게이지(`PartDraw` + `[BATTERY_PERCENT]` `Transform`), 회전 테두리가 선명하도록 아이콘을 2배로, `Condition`으로 20% 이하 빨강 `#E57373`. |
| [v0.2.5](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.5) | 9 | 2026-12-17 23:00 | `2cc2780` | **첫 정식 릴리스**(태그 `v0.2.5`, 23:11 KST 공개). Octocat Dark: 잔량을 두 귀 사이로, 9시에 코파일럿 마크와 알림 수, 1시 심박수와 6시 걸음수가 3시 중심 대칭. Octocat Dark와 GitHub Dev 배터리가 3색(`#5EC27E` / `#E5B85C` / `#E57373`)으로, Mono는 은색 하나 유지. 피커 미리보기, 갤럭시 워치7 목업 세 장, 검사기도 함께. |
| 0.2.6 | 10 | 2026-12-19 00:47 | `df8b9c2` | 알림 수를 담은 코파일럿 말풍선(`[UNREAD_NOTIFICATION_COUNT] > 0` 조건), 커진 흔들리는 발자국, 두근거리는 하트. 움직임은 처음엔 `<Animation>` + `[ANIMATION_VALUE]`로 썼고 0.2.7에서 교체. |
| 0.2.7 | 11 | 2026-12-19 01:09 | `75967ab` | 말풍선을 코파일럿 마크 위에 앉힘(꼬리 끝 y = 217). **벽시계 움직임**: Watch 7 런타임이 데이터 변화 없이는 애니메이션을 반복하지 않아 모든 `Transform`이 `([SECOND] + [MILLISECOND] / 1000.0)`을 읽고 `<Animation>` 자식을 버림; 주기는 60초에 나누어떨어짐. |
| 0.2.8 | 12 | 2026-12-19 01:25 | `e981332`, `0478d52` | 하트 간격을 넓히고(하트 58°, 호 69–83°), 발자국 42 px·141°·r = 190, 말풍선 숫자 17 px. Octocat Dark 걸음수에 천 단위 쉼표(`4,662`), 호를 133–108°로 확장. |
| 0.2.9 | 13 | 2026-12-19 01:45 | `76ee18a` | 말풍선 34 × 34·하트 22 px로 축소, 발자국 46 px, 머리 위 배터리 게이지 34 × 20과 숫자 26 px. |
| 0.2.10 | 14 | 2026-12-19 02:21 | `57bae7f` | Octocat Dark: 발자국 1.5배 68 px·r = 185·145°, 걸음수 1.5배 36 px와 호 133–95°, `icon_steps.png` 136 × 136 재출력. |
| 0.2.11 | 15 | 2026-12-19 03:04 | `86296bb` | 심박수 30 px·하트 28 px; 심박수를 자체 r = 192 원으로, 하트를 r = 203으로 옮겨 하나의 중심선에 정렬(호 68–86°). |
| [v0.2.12](https://github.com/hanjoongcho/watchface-octocat/releases/tag/v0.2.12) | 16 | 2026-12-19 03:12 | `60f4243` | **최신 릴리스**(태그 `v0.2.12`, 2026-12-19 03:57 KST / 2026-12-18 18:57 UTC 공개). Wear OS 5가 `TextCircular` 글자를 원 위에 중심 맞추므로 심박수를 걸음수와 같은 r = 200 고리로 되돌리고 하트도 r = 200(상자 `386 / 114`, 호 68–86°)으로; 숫자 잉크 띠 r = 187–210, 중심 r = 199. 0.2.6 ~ 0.2.12(말풍선, 벽시계 움직임, 커진 발자국, 심박수 배치) 전부를 모음. |

`0.2.12` 뒤의 PR [#1](https://github.com/hanjoongcho/watchface-octocat/pull/1)은 한국어 README만 다듬었고(`081032a`, `b7a6edd`, 머지 `888ec88`, 2026-12-19 20:47 KST) 버전 변경은 없습니다. PR [#2](https://github.com/hanjoongcho/watchface-octocat/pull/2)는 두 README를 경량화하고 위키를 연결했으며(`b3f13e8`, 머지 `d700b82`, 2026-12-19 21:13 KST), PR [#3](https://github.com/hanjoongcho/watchface-octocat/pull/3)은 README에 AOD 미리보기 세 장을 더했습니다(`cebc3d9`, 머지 `f146e91`, 2026-12-23 12:59 KST). 셋 다 버전은 바꾸지 않았습니다.

## 흐름 요약

- **2026-12-17** — 하루 만에 첫 픽셀 화면(`0.1.0`)에서 칠판·Octocat Dark 디자인을 거쳐 첫 정식 릴리스 `v0.2.5`까지 갔습니다: APK 하나에 두 스타일(`0.2.0`), GitHub Dev 팔레트 톤 다운(`0.2.2`), 세 번째 은색 스타일(`0.2.3`), 실시간 배터리 게이지(`0.2.4`), 대칭 Octocat Dark 배치(`0.2.5`).
- **2026-12-19** — 이른 새벽(00:47 – 03:12 KST)에 손목 피드백을 다듬은 일곱 버전 `0.2.6` → `0.2.12`가 이어졌고 `v0.2.12` 릴리스로 묶였습니다: 코파일럿 말풍선, 벽시계 움직임, 커지는 발자국, 그리고 두 번 고친 심박수 크기와 중심선(`0.2.11`에서 r = 192, `0.2.12`에서 r = 200으로 복귀).
- **GitHub Release 두 개, 태그 두 개** — `v0.2.5`(annotated 태그)와 `v0.2.12`. 수치 뒤의 상세 배치 경과는 [스타일 및 세부 사양](styles-and-specs.ko.md#6-배치-조정-025--0212)에 있습니다.

## 릴리스 자산

| | v0.2.5 | v0.2.12 |
| --- | --- | --- |
| APK | `watchface-octocat-0.2.5.apk` | `watchface-octocat-0.2.12.apk` |
| 크기 | 217,956 바이트 (212.8 KiB) | 234,112 바이트 (228.6 KiB) |
| versionName / versionCode | `0.2.5` / 9 | `0.2.12` / 16 |
| SHA-256 | `e08f87982ce4f3c456e778200605f8f6cf57fdedb179463e1ea6cc41ffa99128` | `43088aa339bae11fb0e87e2830d1783418bb2d07f00cfdb03eaf57fe649ce49d` |
| 서명 | `CN=Hanjoong Cho, O=Gugudan, C=KR` — 인증서 SHA-256 `15e0de962440da1cd5c36c383d058d82f9378d721fec085409f8a432c1e9666c` | 같은 서명자 / 인증서 |
| 공개 시각 (KST) | 2026-12-17 23:11 (14:11 UTC) | 2026-12-19 03:57 (2026-12-18 18:57 UTC) |
| 커밋 | `2cc2780` | `60f4243` |
| GitHub Actions 실행 | [50072264984](https://github.com/hanjoongcho/watchface-octocat/actions/runs/50072264984) | [50365868574](https://github.com/hanjoongcho/watchface-octocat/actions/runs/50365868574) |

두 릴리스 모두 APK 서명을 검증(`apksigner verify`)하고, 워치페이스 XML·폰트·옥토캣 마크·미리보기가 들어 있는지(`aapt2 dump resources`) 확인한 뒤 공개했습니다.

## 릴리스 만들기

```bash
git tag v0.2.13
git push origin v0.2.13
```

1. GitHub Actions(**Release APK**)가 태그와 버전을 읽고, `KEYSTORE_BASE64`를 키스토어로 디코딩한 뒤 네 서명 시크릿으로 `./gradlew assembleRelease -PversionName=<version>`을 실행합니다.
2. APK를 `watchface-octocat-<version>.apk`로 바꾸고 서명과 포함 리소스를 검증한 뒤, 워크플로 아티팩트 `watchface-octocat-release-apk`(30일 보관)로 올리고 태그에서 자동 생성된 릴리스 노트와 함께 GitHub Release에 첨부합니다.
3. 릴리스 본문(한국어·영어)은 GitHub에서 직접 채웁니다.

**Actions → Release APK → Run workflow**로 직접 실행할 수도 있습니다. 선택 입력 `release_tag`를 비워 두면 APK 아티팩트만 올립니다. 워크플로 전체는 [아키텍처 및 빌드](architecture-and-build.ko.md#8-릴리스-워크플로-github-actions)에 있습니다.
