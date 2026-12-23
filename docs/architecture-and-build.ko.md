**한국어** · [English](architecture-and-build.en.md)

# 아키텍처 및 빌드

Octocat은 보통의 안드로이드 앱이 아닙니다. **Watch Face Format(WFF) v2** 번들이라 리소스만 있고 Kotlin 코드도, 액티비티도, 서비스도 없습니다. 시스템의 워치페이스 런타임이 `res/raw/watchface.xml`을 읽어 그리고, APK 안의 나머지는 아트워크, 폰트 하나, 메타데이터뿐입니다. 이 페이지는 그 구조, 포맷이 요구하는 제약, XML과 미리보기의 어긋남을 잡는 파이썬 도구, CI에서 서명 APK를 만드는 과정을 다룹니다.

아래 내용은 모두 `hanjoongcho/watchface-octocat` `main`의 `0.2.12`(versionCode 16)를 확인한 것입니다.

## 1. 프로젝트 개요

- **단일 모듈** `:app`에 안드로이드 애플리케이션 하나 — `android:hasCode="false"`, `enableKotlin = false`. Watch Face Format은 실행 코드를 금지합니다.
- **APK 하나, 스타일 셋** — XML이 `ListConfiguration id="style"`과 세 옵션(`dark`, `dev`, `mono`)을 선언하고, 워치의 **꾸미기(Customize)** 화면이나 Galaxy Wearable에서 바꿉니다. 한 스타일의 요소는 모두 그 옵션 안에 있어 한 번에 한 스타일만 그려지고, 세 스타일의 앰비언트 규칙도 섞이지 않습니다.
- **실시간 값**은 WFF 데이터 소스만 씁니다: `[BATTERY_PERCENT]`, `[HEART_RATE]`, `[STEP_COUNT]`, `[UNREAD_NOTIFICATION_COUNT]`, `[MONTH]`, `[DAY]`, `[DAY_OF_WEEK_S]`, `[SECOND]`, `[MILLISECOND]`, `[WEATHER.*]`(`[WEATHER.IS_AVAILABLE]`, `[WEATHER.TEMPERATURE]`, `[WEATHER.TEMPERATURE_UNIT]`, `[WEATHER.CONDITION_NAME]`, `[WEATHER.DAYS.0.TEMPERATURE_HIGH]`, `[WEATHER.DAYS.0.TEMPERATURE_LOW]`). 네트워크 호출도, 서버도, 계정도 없습니다.
- **폰 앱이 필요 없습니다**: 매니페스트가 `com.google.android.wearable.standalone` = `true`로 선언합니다.

| 항목 | 실제 값 | 근거 |
| --- | --- | --- |
| 포맷 | Watch Face Format(WFF) v2 — Wear OS 5 이상 | `app/src/main/AndroidManifest.xml`, `app/src/main/res/raw/watchface.xml` |
| 빌드 | Android Gradle Plugin 9.0.0, Gradle 9.2.1, JDK 17(CI) | `gradle/libs.versions.toml`, `gradle/wrapper/gradle-wrapper.properties`, `.github/workflows/release-apk.yml` |
| SDK | `compileSdk` 35 / `targetSdk` 35 / `minSdk` 34 | `app/build.gradle.kts` |
| 네임스페이스 | `me.blog.korn123.watchface.octocat` (`applicationId` 동일) | `app/build.gradle.kts` |
| 버전 | `versionName` `0.2.12` / `versionCode` `16` (`-PversionName`·`-PversionCode`로 덮어쓰기 가능) | `app/build.gradle.kts` |
| 캔버스 | `450 × 450`, `clipShape="CIRCLE"` | `watchface.xml` |
| 포함 자산 | `watchface.xml`, `watch_face_info.xml`, 드로어블 13개(마크 3, 아이콘 9, 피커 미리보기 1), 폰트 1 | `app/src/main/res/` |
| 도구 | Python 3 + Pillow·numpy(`gen_assets.py`, `check_watchface.py`), XSD 검사용 `xmlschema`/`lxml`(선택) | `tools/` |
| CI | GitHub Actions — `v*` 태그 또는 수동 실행 시 서명 릴리스 APK | `.github/workflows/release-apk.yml` |
| 라이선스 | GPL-3.0 | `LICENSE` |

## 2. 기술 스택 메모

- **Gradle** — 루트 `build.gradle.kts`는 AGP 플러그인 별칭만 선언하고, 앱 모듈이 `enableKotlin = false`, `namespace`, `compileSdk = 35`, `minSdk = 34`, `targetSdk = 35`, 기본 `versionCode 16` / `versionName "0.2.12"`를 정합니다. 명령줄에서 덮어쓸 수 있습니다: `./gradlew assembleRelease -PversionCode=16 -PversionName=0.2.12`.
- **서명** — 릴리스 서명은 환경 변수 네 개가 모두 있을 때만 켜집니다: `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`. 없이도 로컬 `assembleRelease`는 돌고, 서명 없는 APK가 나옵니다.
- **축소 없음** — 릴리스에서 `isMinifyEnabled = false`, `isShrinkResources = false`. 드로어블·폰트·raw XML은 모두 내용물이라 절대 지우면 안 됩니다.
- **매니페스트** — `<uses-feature android:name="android.hardware.type.watch" />`, `<application android:hasCode="false" android:label="@string/watch_face_name">`(`Octocat`), standalone 메타데이터, `<property android:name="com.google.wear.watchface.format.version" android:value="2" />`, 구식 미리보기 메타데이터(`preview` / `preview_circular` → `@drawable/preview`).
- **`watch_face_info.xml`** — `<Preview value="@drawable/preview" />`, `<AvailableInRetail value="false" />`, `<Editable value="true" />`, `<MultipleInstancesAllowed value="true" />`. `Editable`이 있어야 꾸미기 화면 자체가 열립니다. 이 값이 없으면 스타일은 APK 안에 들어 있어도 아무도 고를 수 없습니다. 카테고리는 일부러 비웠습니다(기본값 `empty_category_meta`가 사이드로드 팬 워치페이스에 안전한 선택).

## 3. 저장소 구조

```text
app/src/main/res/raw/watchface.xml        워치페이스 전체: 스타일 전환 + 세 스타일
app/src/main/res/xml/watch_face_info.xml  피커 메타데이터 (미리보기, 편집 가능, 중복 인스턴스 허용)
app/src/main/res/values/strings.xml       watch_face_name = Octocat
app/src/main/res/drawable-nodpi/          450 × 450 마크 세 장, 아이콘 아홉 개, 피커 미리보기
app/src/main/res/font/                    mplus_rounded_bold.ttf — M PLUS Rounded 1c Bold, 라틴 서브셋
docs/styles-and-specs.en.md / .ko.md      스타일 사양과 배치 조정 경과 (정본)
docs/architecture-and-build.en.md / .ko.md 이 문서 (정본)
docs/watch-installation.en.md / .ko.md    워치 설치 가이드 (정본)
docs/release-history.en.md / .ko.md       릴리스 히스토리 (정본)
docs/preview.png                          갤럭시 워치7 목업 안의 Octocat Dark (540 × 540)
docs/preview-dev.png                      갤럭시 워치7 목업 안의 GitHub Dev (540 × 540)
docs/preview-dev-mono.png                 갤럭시 워치7 목업 안의 GitHub Dev Mono (540 × 540)
docs/preview-aod-dark.png                 갤럭시 워치7 목업 안의 Octocat Dark 상시 표시 (540 × 540)
docs/preview-aod-dev.png                  갤럭시 워치7 목업 안의 GitHub Dev 상시 표시 (540 × 540)
docs/preview-aod-dev-mono.png             갤럭시 워치7 목업 안의 GitHub Dev Mono 상시 표시 (540 × 540)
docs/OFL-MPLUSRounded1c.txt               폰트의 SIL OFL 1.1 라이선스
AGENTS.md                                 AI 에이전트용 저장소 안내서 (파생 문서, 정본 아님)
tools/gen_assets.py                       마크·아이콘·피커 미리보기와 목업 여섯 장을 다시 그림
tools/check_watchface.py                  XML·리소스 참조·데이터 소스·스타일·레이아웃·XSD 검사
tools/fetch_wff_schema.sh                 공식 WFF v2 XSD를 .wff-schema/로 내려받음
art/octocat-mark-source.jpg               다크 스타일 윤곽선을 따는 옥토캣 원본 (512 × 512)
art/octocat-dev-source.png                GitHub Dev 아트워크이자 흑백 사본의 원본 (450 × 450)
.github/workflows/release-apk.yml         서명 릴리스 APK 빌드와 GitHub Release
```

`app/src/main/res/drawable-nodpi/`의 드로어블 13개:

| 파일 | 크기 | 역할 |
|---|---|---|
| `bg_octocat_dark.png` | 450 × 450 | Octocat Dark 마크: `#000000` 바탕, `#0D1117` 채움, `#D2DCE6` 2.5 px 실선 |
| `bg_octocat_dev.png` | 450 × 450 | GitHub Dev 아트워크, 한 단계 죽인 톤 |
| `bg_octocat_dev_mono.png` | 450 × 450 | GitHub Dev 아트워크의 은색 흑백 사본 |
| `icon_copilot.png` | 56 × 56 | 코파일럿 마크 — `gen_assets.py`가 읽기만 하고 쓰지 않는 유일한 드로어블 |
| `icon_bubble.png` | 68 × 68 | 코파일럿 말풍선(`#161B22` / `#D2DCE6`), 34 px 상자용 |
| `icon_heart.png` | 56 × 56 | 하트 아이콘 `#F87171`, Octocat Dark와 GitHub Dev 공용 |
| `icon_heart_mono.png` | 56 × 56 | 하트 아이콘 `#C8D3E0`, GitHub Dev Mono |
| `icon_steps.png` | 136 × 136 | 발자국 아이콘(`#D2DCE6` / `#FFFFFF`), 다크 68 px 상자용(대시보드는 줄여 씀) |
| `icon_weather_large.png` | 52 × 52 | Octocat Dark 몸통의 구름 뒤 해 |
| `icon_weather.png` | 48 × 48 | 같은 해의 톤을 죽인 판, GitHub Dev |
| `icon_weather_mono.png` | 48 × 48 | 같은 해의 흑백 판, GitHub Dev Mono |
| `icon_bell.png` | 16 × 16 | 알림 종 `#DCE3EC`, GitHub Dev / Mono |
| `preview.png` | 450 × 450 | 피커 미리보기(Octocat Dark, 날것 캔버스) |

## 4. watchface.xml 구조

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

- 스타일 전환은 꾸미기 화면에 보여 줄 선언(`UserConfigurations`)과 `Scene` 안에서 실제로 쓰는 정의를 한 쌍으로 맞춥니다. 양쪽의 옵션 id가 같아야 런타임이 고른 값과 그릴 내용을 짝지을 수 있고, `defaultValue`는 그중 하나를 가리켜야 합니다. `displayName`은 문자열 리소스 대신 글자 그대로 넣어 어느 워치에서나 같은 이름으로 보이게 했습니다.
- `Scene` 안의 요소 순서는 뒤에서 앞입니다. 한 스타일에 속한 요소는 모두 그 옵션 안에 있으므로, 세 스타일의 AOD 규칙도 서로 섞이지 않습니다.
- 쓰는 파트 종류: `PartImage`(아트워크, 아이콘), `PartText`(날짜, 값, 라벨), `PartDraw`(벡터 배터리 게이지와 알약), `DigitalClock` / `TimeText`(시계), `TextCircular`(Octocat Dark의 곡선 숫자 둘), `Group`(스타일 루트와 둥실거리는 말풍선).
- 논리: `<Condition>`의 `<Expressions>`와 `<Compare>` / `<Default>` 가지(3단계 배터리, 날씨 가용 여부, 알림 말풍선 조건), 앰비언트용 `<Variant mode="AMBIENT" target="alpha" value="…" />`, 벽시계 움직임용 `<Transform>`, 값용 `<Template>` + `<Parameter expression="…" />`, 요일 대문자용 `<Upper>`, 세 스타일의 걸음수용 `numberFormat("#,###", [STEP_COUNT])`.

## 5. 도구

### `tools/gen_assets.py`

자산을 모두 생성하므로, 한 번 돌리면 아트워크와 미리보기가 레이아웃 상수와 어긋나지 않습니다.

- **입력** — `art/octocat-mark-source.jpg`, `art/octocat-dev-source.png`, `app/src/main/res/font/mplus_rounded_bold.ttf`, 그리고 사용자의 `icon_copilot.png`(읽기만 함).
- **출력** — 3절 목록의 생성 드로어블 12개(`bg_octocat_dark`, `bg_octocat_dev`, `bg_octocat_dev_mono`, `icon_bubble`, `icon_heart`, `icon_heart_mono`, `icon_steps`, `icon_weather`, `icon_weather_large`, `icon_weather_mono`, `icon_bell`, `preview`)와 `docs/preview*.png` 목업 여섯 장(대화형 얼굴 세 장과 AOD 세 장).
- **Octocat Dark 마크** — 원본 JPEG에서 흰 고양이를 임계값으로 분리하고, 몸통을 고리 원으로 자르고, 경계를 스무딩(바이큐빅 확대 → 옅은 가우시안 블러 → 임계값)한 뒤, x = 225 기준 1.10배·36 px 위로 올리고, 1800 × 1800(4배) 캔버스에 채움과 2.5 px 실선을 그린 다음 450 × 450으로 평균해 내립니다.
- **아이콘** — 채우는 상자의 2배 크기로 그립니다(하트 56, 발자국 136, 말풍선 68). 곡선 위에서 돌거나 확대돼도 계단이 보이지 않습니다.
- **GitHub Dev 아트워크** — `tone_down`: 픽셀마다 자기 휘도 쪽으로 85% 섞고 92%로 축소(`DEV_ART_SATURATION = 0.85`, `DEV_ART_BRIGHTNESS = 0.92`). 흑백 사본은 휘도에 채널별로 0.94 / 0.97 / 1.02를 곱합니다.
- **미리보기와 목업** — `docs/preview*.png` 여섯 장(대화형 얼굴 세 장과 AOD 세 장)은 540 × 540: 날것 450 × 450 캔버스를 원래 크기로 매트 다크 티타늄 갤럭시 워치7 본체(광택 링, 오른쪽 2시·4시 버튼) 안에 넣고 투명 배경으로 뺍니다. 피커 미리보기 `drawable-nodpi/preview.png`는 Galaxy Wearable이 동그랗게 자르므로 날것 450 × 450 얼굴 그대로 둡니다.

### `tools/check_watchface.py`

커밋 전에 돌립니다: `python3 tools/check_watchface.py [--schema path/to/watchface.xsd]`. 종료 코드 0이면 모두 통과이고, 통과 시 `OK  13 drawables, 1 fonts, watchface.xml + watch_face_info.xml, 3 styles, WFF v2 XSD`처럼 출력합니다.

검사 항목:

- `watchface.xml`과 `watch_face_info.xml`이 올바른 XML인지, 모든 `@drawable` / `@font` / `@string` / `@xml` 참조가 해결되는지, `Font family`마다 `.ttf`가 있는지, 모든 `[DATA_SOURCE]`가 WFF가 제공하는 값인지, 모든 `Template`의 형식 문자열이 인자 타입과 맞는지(숫자에 `%s`, 문자열에 `%d`면 실패).
- 스타일 `ListConfiguration`이 `UserConfigurations`에 선언되고 `Scene`에서 같은 옵션 id와 올바른 `defaultValue`로 쓰이는지.
- 세 스타일 모두 걸음 수에 `%s` 템플릿 뒤 `numberFormat("#,###", [STEP_COUNT])`를 쓰는지, 다크 스타일의 걸음수 호가 다섯 자리와 쉼표를 담을 만큼 긴지.
- `docs/`의 낮 미리보기 목업 세 장(`preview.png`, `preview-dev.png`, `preview-dev-mono.png`)이 `gen_assets.py`가 그리는 갤럭시 워치7 프레임인지(크기, 투명 모서리, 케이스 링, 다크 목업의 유리가 정확히 450 × 450 피커 캔버스인지; AOD 미리보기 세 장 `preview-aod-*.png`은 같은 스크립트가 함께 만들며 이 프레임 검사 대상은 아님), 마크와 피커 미리보기가 450 × 450인지, 다크 바탕 가장자리(`EDGE_RING = 6`)가 순수 검정인지, 실루엣이 정말 어두운 채움인지.
- 쓰이지 않는 드로어블이 없는지(고아 드로어블이 APK에 따라가지 않는지), 아이콘이 `gen_assets.py`가 그리는 크기의 PNG인지.
- 모든 배터리 게이지가 `[BATTERY_PERCENT]`를 따르는 `Transform` 폭을 가진 벡터 `RoundRectangle`인지, Octocat Dark와 GitHub Dev의 잔량이 한 `<Condition>` 안에서 가장 어두운 단계부터 첫 `Compare`로 20% 이하 빨강, 50%까지 노랑, 그 위 초록의 세 단계를 갖는지. GitHub Dev Mono는 은색 게이지 하나뿐이고 단계가 생기면 실패.
- 대시보드마다 자기 팔레트만 쓰는지(GitHub Dev는 0.2.2의 눌린 세트, 순백 `#FFFFFF`나 0.2.1의 형광이 돌아오면 실패. Mono는 은색 램프), 대시보드 뒤 아트워크가 톤을 죽인 원본(과 Mono는 흑백 사본)인지.
- 밝은 요소가 모두 `AMBIENT`에서 alpha 0으로 빠지는지, 다크 마크는 90, 대시보드 아트워크는 75로 어두워지고 날짜·시계의 어두운 쌍둥이가 들어오는지.
- `watchface.xml`의 상자·고리 각도·게이지/알약 도형·정렬·폰트 크기가 `gen_assets.py`의 레이아웃 상수·미리보기와 일치하는지, 모든 텍스트 상자가 자기 폰트 한 줄(어센트+디센트) 높이 이상인지.
- 대시보드의 모든 상자·도형이 r = 222 베젤 안에 있는지, Octocat Dark의 그려진 잉크(1.15배 하트, ±10° 흔들림 끝 발자국)가 r = 222 안이면서 마크 실선·호 글자 띠와 떨어져 있는지, 호 폭이 가장 긴 표기를 담는지.
- 알림 말풍선이 `[UNREAD_NOTIFICATION_COUNT] > 0` 조건을 지키는지, 모든 `Transform` 움직임이 연속 시계 `([SECOND] + [MILLISECOND] / 1000.0)`를 읽고 `[ANIMATION_VALUE]`나 `Animation` 자식을 쓰지 않는지.
- `.wff-schema/2/watchface.xsd`가 있으면(또는 `--schema` / `WFF_SCHEMA`로 지정하면) 공식 WFF v2 XSD와 대조합니다. 스키마는 XSD 1.1이라 `xmlschema` 패키지가 있으면 그것을 쓰고, 없으면 `lxml`(XSD 1.0만 지원)로 대체합니다.

Pillow와 numpy가 필요합니다.

### `tools/fetch_wff_schema.sh`

공식 Watch Face Format v2 XSD를 `.wff-schema/2/`에 내려받습니다 — `google/watchface`에서 `third_party/wff/specification/documents/2`만 sparse checkout(91개 XSD, Apache-2.0). 빌드 시점 검사에만 필요하므로 저장소에 넣지 않고 `.gitignore`에 `.wff-schema/`를 둡니다.

## 6. 포맷 때문에 해야 했던 것들

- **`hh`이지 `HH`가 아닙니다.** WFF v2 스키마는 시간 패턴을 `(h{1,2}):m{1,2}`로 받습니다. 0을 채운 24시간제는 `format="hh:mm"` + `hourFormat="24"`입니다. 스키마는 `hh`나 `mm` 하나만도 받기 때문에, GitHub Dev의 시계는 세 파트로 나눴습니다. 시는 오른쪽 정렬 상자에, 콜론은 가운데 정렬 상자에, 분은 왼쪽 정렬 상자에 둡니다. 이렇게 나누면 숫자는 그대로 두고 콜론만 세이지색으로 칠할 수 있고, 시가 몇 시든 양쪽 숫자 위치도 흔들리지 않습니다.
- **게이지는 그리는 것이고, 움직입니다.** 늘였다 줄일 아이콘이 없으니 세 스타일의 배터리는 모두 `PartDraw`입니다 — 셀은 테두리 있는 `RoundRectangle`, 단자와 막대는 채운 `RoundRectangle`이고, 막대의 `width`는 `Transform`입니다: `clamp(22 * clamp([BATTERY_PERCENT], 0, 100) / 100.0, 2, 22)` (대시보드 셀은 30 × 18, 다크 스타일의 머리 위 게이지는 34 × 20 셀에 `clamp(26 * …, 2, 26)`). `clamp`가 두 번인 이유는, 안쪽은 이상한 값을 범위 안에 가두고 바깥쪽은 2 px짜리 최소 막대를 남겨 0%에서도 게이지로 읽히게 하기 때문입니다. 도형은 캔버스 절대 좌표를 쓰고 `PartDraw`는 캔버스 전체를 덮으므로, 렌더러가 파트 원점을 어떻게 잡든 그림은 같습니다. 다크 스타일의 게이지는 두 귀 사이에 똑바로 앉고, 12시에는 따라갈 곡선이 없습니다. 두 대시보드의 게이지도 왼쪽 위 테두리에서 회전 없이 놓입니다. (0.2.4에서는 다크 스타일의 게이지를 테두리에서 89° 돌렸고, 0.2.5에서 테두리 밖으로 꺼냈습니다.)
- **잔량은 3단계로 읽고, 단계마다 조건 가지가 하나씩입니다.** WFF v2에는 도형 채움색을 바꾸는 `Transform`이 없어서, 경고는 날씨가 쓰는 것과 같은 수법을 씁니다. 한 `<Condition>`의 `<Expressions>`에 `<= 20`과 `<= 50`을 선언하고, 첫 `Compare` 가지가 게이지와 숫자를 `#E57373`로, 둘째 가지가 노랑 `#E5B85C`로, `Default` 가지가 초록 `#5EC27E`를 그립니다. Condition은 먼저 성립하는 `Compare`를 그리므로 가장 어두운 단계를 맨 앞에 선언합니다. GitHub Dev Mono에는 둘째, 셋째 가지가 일부러 없습니다. 색이 하나라도 들어오면 그 스타일의 핵심 — 따뜻한 기운이 전혀 없는 은색 램프 — 자체가 깨지기 때문입니다.
- **움직임은 벽시계 시간을 읽는 `Transform`입니다.** 움직이는 요소마다 `<Transform>` 값이 `([SECOND] + [MILLISECOND] / 1000.0)`을 읽습니다 — `[ANIMATION_VALUE]`도, `<Animation>` 자식도 쓰지 않습니다. Watch 7 런타임은 데이터가 바뀌지 않으면 애니메이션을 스스로 반복하지 않아 0.2.6의 움직임은 가만히 있었습니다. 코사인으로 말풍선의 이음매 없는 ±2 px 둥실거림(2.5초)과 하트의 1.0 ↔ 1.15 박동(1초)을, 사인으로 발자국의 ±10° 걸음 흔들림(1초)을 만듭니다. 모든 주기는 60초에 나누어떨어지는 값이라(분당 24 또는 60주기) 분 경계에 이음매가 없습니다. 정지 아이콘을 숨기는 `alpha="0"` 앰비언트 `Variant`가 움직임도 함께 숨깁니다.
- **다크 스타일은 테두리를 3시 중심으로 대칭으로 읽습니다.** 글자를 휘는 방법은 `TextCircular`뿐이고, 0°가 12시 방향입니다. 심박수는 1시에서 68–86° `CLOCKWISE`(글자 위쪽이 바깥을 향합니다)로 내려오고, 걸음수는 6시에서 133–95° `COUNTER_CLOCKWISE`(위쪽이 안을 향해, 곡선에 매달려 뒤집히지 않고 바로 서서 읽힙니다)로 올라오며, 둘 다 아이콘을 먼저 두고 숫자를 뒤에 놓습니다. Wear OS 5에서는 `TextCircular`가 기준선이 아니라 원 위에 글자 중심을 맞춥니다 — 0.2.11 → 0.2.12에서 배운 점입니다. 9시의 코파일럿 마크와 알림 수는 휘지 않고 똑바로 섭니다. 거기에는 따라갈 곡선이 없고, 그만큼 작은 숫자는 반듯할 때 더 잘 읽힙니다. `check_watchface.py`가 하나하나 마크의 실제 잉크와 r = 222 베젤에 견줘 잽니다.
- **날씨는 약속이 아니라 조건입니다.** `[WEATHER.IS_AVAILABLE]`을 `<Condition>`에서 먼저 확인하고, 살아 있는 값은 `Compare` 가지에서, 폰이 날씨를 아직 넘겨주지 않았을 때는 `<Default>` 가지에서 조용한 자리표시자를 그립니다. 이 확인 없이 `[WEATHER.TEMPERATURE]`를 읽으면 6월 오후에 `0C`가 뜨는 워치페이스가 됩니다. 최고·최저는 오늘 값인 `WEATHER.DAYS.0.*`에서 읽습니다. v2 스키마와 데이터 소스 문서가 같이 쓰는 표기입니다.
- **앰비언트는 복제본입니다.** `Variant`로 바꿀 수 있는 속성이 몇 개로 한정돼 있어서, 밝은 요소마다 `Variant target="alpha" value="0"`으로 내리거나, 처음엔 `alpha="0"`이었다가 `AMBIENT`에서 `alpha="255"`로 바뀌는 쌍둥이를 둡니다. 다크 스타일의 마크는 alpha 90(약 35%), 대시보드의 아트워크는 alpha 75(약 29%)로 어두워집니다. 다크 스타일은 시계가 `#7E8B99`, 날짜가 `#55606C`, GitHub Dev는 둘 다 `#6E7B8B`에 콜론이 `#3F8E5D`, GitHub Dev Mono는 날짜가 `#6E7B8B`, 시계가 `#8A96A6`에 콜론이 `#55606C`가 됩니다. 그 밖의 요소는 모두 꺼지므로, AOD에서 OLED에 대시보드가 타는 일이 없습니다.

## 7. 직접 빌드하기

```bash
python3 tools/gen_assets.py                    # 마크·아이콘·목업 여섯 장 다시 그리기
tools/fetch_wff_schema.sh                      # 한 번만: 공식 WFF v2 XSD를 .wff-schema/로
python3 tools/check_watchface.py               # 참조·폰트·데이터 소스·스타일·레이아웃·XSD 검사

./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

로컬 `./gradlew assembleRelease`는 서명 환경 변수 네 개를 설정하지 않으면 서명 없는 릴리스 APK를 만듭니다(2절 참고).

## 8. 릴리스 워크플로 (GitHub Actions)

`.github/workflows/release-apk.yml`(`Release APK`)은 `v*` 태그 푸시 또는 **Actions → Release APK → Run workflow**로 돌립니다(선택 입력 `release_tag`, 비워 두면 APK 아티팩트만 올림). 권한은 `contents: write`입니다.

1. 체크아웃, JDK 17(temurin), Gradle 설정, `platform-tools`와 `platforms;android-35` 설치.
2. 릴리스 태그와 버전 결정: `GITHUB_REF`가 `v*` 태그면 그것을, 아니면 `release_tag` 입력을 씁니다. `version`은 앞의 `v`를 뗀 값.
3. `secrets.KEYSTORE_BASE64`를 `$RUNNER_TEMP/release.jks`로 디코딩(시크릿이 없으면 안내 메시지와 함께 실패).
4. 네 서명 시크릿을 `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`로 넘기고 `./gradlew assembleRelease -PversionName=<version>`.
5. APK 이름을 `watchface-octocat-<version>.apk`로 바꿈(버전이 없으면 `app/build.gradle.kts`의 기본 `versionName`).
6. `apksigner verify --print-certs`로 서명 검증.
7. `aapt2 dump resources`로 APK 안에 `raw/watchface`, `font/mplus_rounded_bold`, `drawable/bg_octocat_dark`, `drawable/preview`가 들어 있는지 확인.
8. APK를 워크플로 아티팩트 `watchface-octocat-release-apk`로 업로드(보관 30일).
9. 태그가 있으면 `softprops/action-gh-release@v2`로 GitHub Release 생성: APK 자산, 자동 생성 릴리스 노트, 드래프트 아님, 프리릴리스 아님.

릴리스는 annotated 태그를 푸시하면 워크플로가 빌드·검증·첨부까지 합니다. 릴리스 본문(한국어·영어)은 Release가 만들어진 뒤 GitHub에서 직접 채웁니다. 지금까지 공개된 두 릴리스는 [릴리스 히스토리](release-history.ko.md)에 있습니다.

## 9. 로컬 확인 체크리스트

```bash
python3 tools/check_watchface.py        # OK … 3 styles, WFF v2 XSD 가 나와야 함
git status --short                      # 남은 생성 파일 없음 (docs/, res/drawable-nodpi/는 추적 대상)
```

서명 APK는 GitHub Actions 워크플로에서만 빌드합니다. `v*` 태그를 푸시하고 실행을 기다리는 것이 릴리스 경로입니다.
